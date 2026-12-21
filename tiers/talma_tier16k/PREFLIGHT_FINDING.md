# T16K drop-completion pre-flight — the leak is construction-time over-inc, not (only) a missing frame-end drop

**Status: pre-flight, before scoping the PROPOSAL.** Per the arc discipline
(`feedback-verify-inc-before-drop`) and the prompt's explicit instruction to
*derive the mechanism from substrate and verify with fired instruments before
scoping* — and its named warning that "drop the owned value at frame end" is the
*intuited* shape that the arc's history says is wrong until fired-verified — I
probed the exact rc lifecycle of the leak shapes against `tier16i-frozen` before
writing any analysis. **The intuited shape is indeed insufficient**, and the real
accounting reframes the tier. Surfacing before scoping.

## What I verified (all fired against tier16i-frozen, via the churn probe's heaptrack instrument + inline non-perturbing rc reads)

### Finding 1 — a naive frame-end `talmaDrop<T>` call is self-cancelling (the arg-inc trap)

Hand-injecting `(talmaDropLst xs)` in *source* at frame end frees **nothing**
(`frees=0`). The emitted CLIF shows why: `v8 = talmaIncRc(v2); v9 =
talmaDropLst(v8)` — `talmaDropLst`'s param is **escape-classified**, so passing
`xs` to it triggers **arg-inc first**, which exactly cancels the drop's dec. A
frame-end drop written as an ordinary call is prose-true / accounting-false: it
*reads* like a drop, it *nets* to zero. The compiler's own injected drops
(`wrapScopeEndDrop` → `buildDropCall`) avoid this because they are emitted
*post-crwTerm-walk* (not re-walked by the arg-inc pass) — so any T16K frame-end
drop MUST use that injection path, never a source-level call. (Lesson banked: the
injection mechanism is load-bearing, not incidental.)

### Finding 2 — the dominant leak is construction-time over-inc of *every interior node*, not the frame binding

Non-perturbing inline rc reads (`loadI64 (isub p 8)`, a builtin — no arg-inc):

- A freshly-built 3-node list: **head rc=1, every interior node rc=2.** (`build`
  emits `v7 = talmaIncRc(v1); v8 = cons(v0, v7)` — the accumulator/tail is
  arg-inc'd at every `cons`, because `cons`'s tail param is escape-classified, it
  is stored into the new node.) So the structure is over-counted by **+1 per
  interior node at construction**, before any consumer runs.
- Build a 5-node list, no consumer, drop it via the scope-end walker → **only 1
  free** (the head), `live_final` = the other 4 nodes. The walker *does* recurse
  (CLIF block4 → `talmaDropLst(p+16)`), but each interior node's dec is 2→1, so
  it never reaches 0, never frees, never recurses further. **The walker isn't
  broken — it's starved by construction-time over-incs.**

### Finding 3 — a consumer adds *two* more unbalanced incs per node, both currently unbalanced

Passing a list through one consumer call (`sumList`/`mapInc`/even a head reader)
bumps the head's rc by **+2**:
- **+1 caller arg-inc** (escape-classified param → inc at the call site), and
- **+1 callee scrutinee-inc** — `match` incs its scrutinee at entry
  (`v2 = talmaIncRc(v0)` in `sumList`), and that inc's matching drop is
  **tail-suppressed** (the match body is in tail position) so it never fires.

Forcing the consumer's `match` into a non-tail position balances the
scrutinee-inc (rc 3→2 confirmed), leaving the caller arg-inc as the remaining +1.

### Finding 4 — even with consumer-match-non-tail AND caller-binding-non-tail (both existing drops firing), the list still leaks

`frees=0`. The caller frame emits `v3 = talmaIncRc(v2); … v6 = talmaDropLst(v2)`
— the frame-end drop is present but again preceded by the arg-inc into the
consumer, so it nets to a no-op on the head; and the interior nodes are still at
the construction-time rc=2. **Closing the frame-end drop alone (Condition B as
the prompt frames it) does not free the list** — the construction over-inc
(Finding 2) and the scrutinee-inc (Finding 3) are independent leak sources that
also have to balance.

### Finding 5 — the no-double-free baseline (transfer) is sound but *also* leaks today

A tail-transferred heap box (`passer` → tail-call `sink`) is correctly NOT
dropped in `passer` (the callee owns it) — sound, no double-free. But it is never
dropped anywhere: `frees=0`. So "transfer" is sound-by-leaking, and the
discard-escape-vs-transfer distinction the tier must draw is real (transfer must
stay no-drop) — but note that today *both* sides leak, so the distinction is
currently masked by universal leaking.

## What this means for the tier (the reframe)

The prompt's model — "drive an owned-escaping-consumed value to rc 0 at the frame
that owns it" — is correct in *spirit* but the leak is **not localized to the
frame binding.** Fired accounting says the immutable structure is over-counted at
**three** independent sites, none of which a single frame-end drop closes:

| # | over-inc site | who incs | matching drop today | leak |
|---|---|---|---|---|
| 1 | **construction** — `cons`/ctor arg-inc of the stored tail | caller of `cons` (inside `build`) | only via head's walker cascade, which stalls at rc 2→1 | **+1 per interior node** |
| 2 | **caller arg-pass** — passing the list to an escape-classified consumer | the caller frame | a frame-end drop *would* close it — IF it bypassed arg-inc (Finding 1) | +1 at the head |
| 3 | **callee scrutinee** — `match` incs its scrutinee | the consumer | tail-suppressed (Condition A inside the consumer) | +1 per consumer frame |

A frame-end drop (the tier's named mechanism) closes **only site 2**, and only if
injected correctly (Finding 1). Sites 1 and 3 are independent and dominant (site
1 scales with structure size; site 3 with consumer recursion depth).

**The honest question this raises (above the implementer lane, per the prompt's
"convention fork is not yours to settle"):** is the right fix
- **(i) drop-completion as scoped** (close site 2 with a correctly-injected
  frame-end drop) — which alone will NOT make `churn_list.talma` flat, because
  sites 1 and 3 remain; or
- **(ii) a broader inc-balancing** — close the scrutinee-inc (site 3, a
  tail-suppressed drop inside consumers, a Condition-A instance) and the
  construction-inc (site 1) — which is closer to "complete the lifecycle" but is
  more than one frame-end-drop feature; or
- **(iii) reconsider arg-inc itself** — sites 1/2/3 are *all* the arg-inc scheme
  (escape-classified pass → inc) firing without a balancing drop. The borrow
  fixpoint elided 785→124 incs but the *survivors* are pervasively unbalanced.
  This is the borrow-default/owned-default convention question the two T16J
  pre-flights raised, now showing as "the incs that survived elision don't have
  drops."

My reading: **the tier as scoped (frame-end drop, site 2 only) is sound and
self-hosts but will NOT close the probe's leak** — re-running `churn_list.talma`
at 1M would still bloat (sites 1+3 dominate). The freeze-verification the prompt
sets (1M goes flat/frame-limited) therefore cannot be met by site-2 drop-
completion alone. Either the tier's scope expands to sites 1+3 (a last-use /
tail-suppressed-drop completion that is bigger than "frame-end drop"), or the
freeze bar is restated. I recommend the user/auditor see this accounting before I
scope a PROPOSAL, because it changes what "drop-completion" has to mean to hit the
stated gate.

## Calibration (firm vs extrapolated)

- **Firm (fired, multiple shapes, CLIF-confirmed):** interior nodes are born
  rc=2 at construction; the walker stalls at rc 2→1 on them; a consumer adds
  caller-arg-inc + tail-suppressed scrutinee-inc; a source-level frame-end drop
  self-cancels via arg-inc; with all *existing* drops firing the list still
  leaks. These are measurements, not reasoning.
- **Strong but not proof:** "sites 1+3 dominate site 2 at scale." Site 1 scales
  with structure size and site 3 with recursion depth, so for large structures
  they dominate — but I have not swept the relative magnitudes; the claim rests
  on the per-node accounting being representative.
- **Not yet probed (owed before any scope is final):** whether closing site 1
  (construction-inc) is even sound — the `cons` tail-inc may be a *correct*
  ownership inc (the node genuinely holds the reference) whose only missing half
  is the walker reaching it, i.e. site 1 might be a walker-reachability problem
  not an over-inc. I lean toward "the inc is correct, the dec is starved" but
  have NOT fired the instrument that distinguishes "remove the construction-inc"
  from "ensure the walker dec reaches it." That distinction decides whether site
  1 is a drop-placement fix or an inc-removal fix, and it is the next thing to
  verify — but it is also the thing that may push this past a one-feature tier.

## Recommendation

**Do not scope T16K as site-2-only frame-end drop-completion yet — it will not
meet the 1M-flat freeze gate**, because the dominant leak is construction-time
(site 1) and consumer-scrutinee (site 3) over-inc, fired-verified independent of
the frame binding. Surface to the user/auditor:

1. The leak is three independent unbalanced-inc sites, not one missing frame-end
   drop; only site 2 is what "frame-end drop" addresses.
2. Sites 1 and 3 are themselves drop-suppression/starvation (Condition-A-flavored
   and walker-starvation), so "drop-completion" that hits the freeze gate is
   *bigger* than the prompt's frame-end-drop framing — it is completing the dec
   side for every surviving arg-inc.
3. The unifying view (site 1+2+3 = surviving-arg-inc-without-matching-drop) is the
   borrow-default convention question the T16J pre-flights flagged; the
   "complete the lifecycle" fix and the "reconsider the convention" fix may be the
   same decision seen from two sides.

Whether to (i) expand the tier to all three sites, (ii) split it (closures-arc /
borrow-inference→fixpoint precedent: site 3 scrutinee-drop as one tier, site 1
construction-balance as another, site 2 frame-end-drop as a third), or (iii) treat
this as evidence for the convention fork *now* rather than post-tier — is above
the implementer lane. I have written no T16K injection code; `talma_tier16k`
source is a clean T16i copy; no tag.

Probes used: `talma_probe_churn/` (the headline leak) plus the pre-flight probes
in `/tmp` (handdrop, min2 inline-rc, buildonly, twonode, nodeproc, full_close,
transfer) — I will persist the load-bearing ones into `talma_tier16k/probe/` once
the scope is decided so they don't bit-rot.
