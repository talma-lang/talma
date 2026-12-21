# T16J reuse-pairing pre-flight (round 2) — the pairs are empty even on the destination workload

**Status: pre-flight on the re-scoped T16J (report-only reuse-pairing analysis),
before scoping the PROPOSAL.** The re-scoped prompt asks T16J to *detect and
report reorder-safe reuse pairs* — owned-dead-rc1 dropped value paired with a
same-shape construct on the same forward path — promising "reports the reuse
sites on a constructed rumil-shaped program." Applying the discipline the first
round taught (verify existence before building detection; don't trust an intuited
shape), I probed whether such pairs **exist** in any reachable shape. **Finding:
they do not — not on the self-compile (expected), and not on the canonical
FBIP/rumil pattern either.** T16J as scoped would report the empty set. This is
deeper than round 1's ordering re-scope; it questions whether T16J is well-formed
without a prerequisite tier. Surfacing before scoping.

**Confidence note.** Round 1 I over-claimed a clean verdict ~5 probes deep and was
corrected by pushing to verify. So this round I pressure-tested the *counter*-
hypotheses (FBIP makes the value owned; the owner reconstructs inline; change the
convention) and report where the claim is firm vs. where it rests on "no shape I
could construct," which is strong evidence but not a proof of impossibility.

## The pair T16J must report, and why it doesn't form

A reuse pair needs an **owned** (`calleeParamEscapes==1`), **rc1-eligible**,
**actually-dropped** value that is **dead before a same-shape construct on the
same forward path**. Probed across every shape (programs in `probe/`):

| shape | the candidate value | what happens | pair? |
|---|---|---|---|
| `fbip_map` (match xs → cons (h+1) t) — the canonical FBIP pattern | scrutinee `xs` | **borrow** (read via `consH`/`consT` accessor calls) → never dropped | no |
| `rebuild` / `best_case` (fresh local, read, reconstruct) | local `old` | drop **suppressed** (tail-position body, inTail=1) → leaks undropped | no |
| `branch_pair` (param dead on a branch w/ a same-shape construct) | param `old` | **borrow-classified** → param-drop excludes it → no drop | no |
| `owner_reconstruct` (owner sequences consume(old) then mk(new)) | `old` | drop is **inside `consume`**, malloc **inside `mk`** — both buried in separate callees | no |
| `pd_fires2` (T16i — owned param, value-emittable dead branch) | param `b` | **drops** (the one fired param-drop) — but dead exactly where **no construct uses it** (placeDeadDrop = total absence) | no |

## Two independent structural blockers (each verified, neither yields)

**Blocker 1 — Locality: drops and constructions are always in separate functions.**
Both a drop (`talmaDrop<T>` call) and a construction (`mk`/`cons` call — the
`malloc` lives *inside* the constructor function) are **function calls**. A
caller only ever sequences `call drop; call ctor`; the freed cell and the new
allocation are buried in two different callees the caller can't fuse. Verified in
`owner_reconstruct`: `old`'s drop is inside `consume`, `new`'s malloc inside `mk`,
the owner sees neither. (This is round 1's ordering/locality finding, confirmed
to hold universally, not just at scope-end.)

**Blocker 2 — Borrow-default: the values that would be reuse tokens are
borrow-classified, never owned-dropped.** This is the deeper one, and it's the
*inverse of FBIP*. Koka/Lean make params **owned by default** (passed by value,
consumed) — so a matched `Cons` is owned, dropped, and its cell reused. Talma
chose **borrow by default** (scheme a: arg-inc + the borrow-inference fixpoint,
T16d–T16h — whose entire *purpose* is to PROVE borrow so it can ELIDE incs). So a
matched/read value (`fbip_map`'s `xs`) is borrow-classified — the callee never
owns or drops it (the caller does), so it can never be a reuse token *in the
callee that reconstructs*. The mechanism that makes reuse fire in FBIP (callee
owns its arg) is precisely the convention Talma's borrow-inference works to avoid.

**The two compound:** even where a value IS owned-and-dropped (`pd_fires2`), it's
dropped on a *totally-absent* branch (placeDeadDrop's condition) — i.e. exactly
where no construct uses it — so it can't pair with a construct; and the construct
would be a separate ctor call anyway (blocker 1).

## Why this wasn't visible at round 1

Round 1 found the *ordering* problem (scope-end drop vs drop-then-construct) and
concluded "fusion pass needed." That's true but assumed the *inputs* to fusion —
owned-dropped values co-located-ish with same-shape constructs — exist to be
fused. This round checked that assumption and it fails: the inputs don't exist,
for the two structural reasons above. The fusion pass would have nothing to fuse.
(Same category as round 1's own over-claim, one level up: I'd scoped a *mechanism*
without verifying its *inputs* exist. The discipline applies recursively.)

## What this means: Perceus needs a prerequisite tier (one of two routes)

Reuse pairs can be made to exist, but only by adding a capability that doesn't
exist yet — a **prerequisite tier before any Perceus reuse**:

- **Route A — constructor inlining.** Inline `(data)` constructors at call sites
  so the `malloc` lands in the caller, where a drop can co-locate. Talma has no
  inliner (every ctor is `return_call`'d — verified), and ctor-inlining fights
  the Day-1 TCO (`return_call` constructors). A substantial new capability.
- **Route B — an owned-args (FBIP) convention for the reuse path.** Let a
  function be *given* ownership of an arg (caller transfers, doesn't drop) so it
  can drop-and-reuse in-body. But scheme (a) is borrow-default and frozen
  (T16d–T16i); the borrow-inference fixpoint *proves borrow to elide incs* — the
  opposite of owned-default. Adding owned-args (even opt-in, FBIP-style) re-opens
  the convention the back half of the arc built, and partially inverts
  borrow-inference's result.

Either route is **its own tier (or arc)**, a prerequisite Perceus reuse sits on —
not part of T16J's report-only analysis. **Without one of them, T16J reports the
empty set: there are no reorder-safe owned-drop/same-shape-construct pairs to
report, because the pairs structurally cannot form.**

## Honest calibration of the claim

- **Firm (fired, multiple shapes):** match scrutinees and accessor-read values are
  borrow-classified and never dropped; drops and constructions are always in
  separate functions; the one fired param-drop is on a total-absence branch with
  no paired construct. So *in the current substrate*, no reuse pair forms.
- **Strong but not a proof:** "no shape can produce a pair." I tested the
  canonical FBIP pattern, fresh-local reconstruct, branch-dead params, and
  owner-sequenced reconstruct — the natural reuse shapes — and none yields. I
  cannot *prove* no exotic shape exists, but the two structural blockers are
  general (they're about how all drops and all constructions are emitted), so the
  burden is now on exhibiting a counterexample shape, which I could not.

## Recommendation

**Do not scope T16J as report-only reuse-pairing yet — it would report empty.**
Surface to the user/auditor that Perceus reuse needs a prerequisite (Route A
ctor-inlining or Route B owned-args), each a tier/arc of its own, and the choice
is a real design decision touching either TCO (A) or the frozen borrow-default
convention (B). This is above the implementer lane: it re-prioritizes the
rumil-critical-path (Perceus is no longer "the next tier" but "after a
prerequisite"), and Route B in particular interacts with an arc-foundational
decision. Options for the user:

1. **Pick a route and scope the prerequisite tier first** (then T16J/T16K reuse
   becomes well-formed on top of it).
2. **Re-examine whether Perceus-via-reuse is the right "fast immutable"
   mechanism for Talma at all**, given borrow-default — perhaps the borrow
   elision (already landed, T16f/h: 785→124 incs) is a large part of the "fast"
   win, and reuse-on-rc-1 is a smaller marginal gain than assumed here, OR the
   destination wants owned-default and the borrow-inference arc was optimizing
   the wrong convention. (This is a thesis-level question, not mine to rule.)
3. **Defer Perceus**, bank the RC lifecycle + borrow-elision as the "fast
   immutable" story for now, and proceed to generics/GADTs (the other
   rumil-critical-path pillars) — revisiting reuse when a route is chosen.

I have written no Perceus code; `talma_tier16j` source is a clean T16i copy; no
tag. Probes in `probe/` (round 1: layout_check, reuse_token, explicit_pair;
round 2: fbip_map, rebuild, best_case, branch_pair, owner_reconstruct,
local_owned). Round 1's finding (`PREFLIGHT_FINDING.md`) stands as the
ordering/locality layer; this (`PREFLIGHT_FINDING_2.md`) is the
do-the-pairs-even-exist layer beneath it.
