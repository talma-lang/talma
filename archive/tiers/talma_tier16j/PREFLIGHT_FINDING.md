# T16J Perceus pre-flight finding — re-scope, not a wall; the foundation holds

**Status: pre-flight, before scoping the PROPOSAL.** Per the arc discipline
([[feedback-verify-inc-before-drop]]) and the prompt's mandate to verify reuse
with fired instruments before scoping, I probed the latest frozen compiler
(`tier16i-frozen`, 96a07b5 — verified it carries param-drop AND the borrow
fixpoint, §0). The prompt scoped Perceus as "add an rc==1 check at the
construction site, reusing the predecessor's allocation." **That scoping assumes
a reuse-pair shape — `drop(predecessor)` adjacent to `malloc(same-shape)` in one
function — that does not exist in Talma's IR.** The real mechanism (reuse-token
threading, as in Koka/Lean) is tractable and the layout supports it, but it is a
**borrow-inference-sized fusion tier**, not a param-drop-sized rider. Surfacing
before scoping, with the cost worked out so the *next* surprise doesn't land
mid-implementation.

This is a re-scope of the same shape the arc absorbed repeatedly (param-drop's
seven re-scopes) — **not a write-off.** Every T15–T16i artifact is exactly the
substrate Perceus consumes. The first probe ("no site to fire on") over-claimed;
pushed to verify, the honest verdict is "the mechanism needs a fusion pass the
prompt didn't scope, and the foundation is right for it."

## 0. Verified the probe is the latest compiler

`tier16i-frozen` (96a07b5, param-drop) is the newest frozen tier; `talma_tier16j`
is a clean T16i copy (source byte-identical, no Perceus code written). The probe
binary `P` was built from `talma_tier16i/frozen.clif` (byte-matches the tag) and
**carries the full arc**: param-drops the owned dead param (T16i) and elides
borrow-through-a-call (T16h fixpoint). The finding rests on the real current
compiler with arg-inc, borrow-inference, the fixpoint, and param-drop all live.

## 1. What I verified, in order of how fatal each would have been (all fired)

| # | Question | Verdict | Probe |
|---|---|---|---|
| 1 | Does the single-allocation **layout** support in-place reuse? | **YES** | `layout_check` → exit 99 |
| 2 | Does **reuse-token-through-constructor** work on this layout? | **YES** | `reuse_token` → exit 8, skips malloc |
| 3 | Does the constructor **ABI change** ripple into closures (T13)/indirect (T14b)? | **NO** (additive variant) | structural |
| 4 | Is the reuse **pair** (drop adjacent to construct) even present? | **NO — opposite order** | `explicit_pair`/`bump`/`map1` |

### 1.1 Layout supports in-place reuse (not a dead end)

`layout_check.talma`: make `(mk 7)`, overwrite its field in place via
`(storeI64 99 (iadd b 8))`, read back → **99**. The `[refcount | tag | field…]`
single-allocation layout is writable in place with the rc header intact. The
design is **not** a Perceus dead-end (this was the most fatal possibility).

### 1.2 Reuse-token-through-constructor works (the real Perceus mechanism)

`reuse_token.talma`: a hand-written `mkBoxReuse(tok, fieldval)` that writes fields
into `tok`'s cell when `tok != 0` (reuse) and calls `mk` fresh when `tok == 0`.
A `bump` that owns its arg passes the arg as the token → **exit 8, no malloc in
the reuse path**. This is exactly how Koka/Lean Perceus works — allocation and
deallocation are never textually adjacent *anywhere*; the **token is the bridge**.
My first probe looked for an adjacent `drop;malloc` pair, which is a shape no
Perceus implementation has — that was the over-claim.

### 1.3 The constructor ABI change is additive (no T13/T14b ripple)

The reuse-aware constructor is a **separate synthesized variant** `CReuse(token,
fields)` alongside the existing `C(fields)`. `C`'s ABI is unchanged → existing
call sites, the T13 R1 `__closure` prepend, and T14b indirect-dispatch are all
untouched. Reuse fires only at **statically-known direct ctor calls** (an
indirect/unknown callee can't be matched to a same-shape construct), so the
closure/indirect dispatch path is irrelevant to reuse by construction.

### 1.4 THE re-scope (and the next-surprise averted): drop/construct ordering

This is the piece that would have bitten *next* had I built §1.2/§1.3 first.

**Talma's drops are scope-END.** `wrapScopeEndDrop` (the shape param-drop, C's
dead-path, and the T15 scope-end drop all use) emits:
```
(let __t  BODY                      ; BODY (which contains the construction) runs FIRST
  (let _ (drop p)                   ; p dropped AFTER
    (tVar __t)))                    ; yields BODY's already-built result
```
So the order is **construct-then-drop**.

**Perceus reuse needs drop-THEN-construct** — free `p`'s cell to a token, then
build the new value *into that token*. The cell must be dropped-to-rc1 *before*
the allocation it feeds. **These are opposite orders.** A reuse token from a
scope-end drop has nothing forward to flow into; the construct already happened.

Confirmed against emit: in `explicit_pair`/`bump`/`map1` the construction is a
`return_call` to a separate constructor function (`mk`/`cons`), and any drop is
either absent (the value borrows — `map1`'s scrutinee, `bump`'s input) or at
scope-end. There is no path where an owned drop precedes a same-shape construct
in one function.

**So reuse requires a FUSION PASS** that detects an owned-dropped value paired
with a same-shape construct on the same forward path, and *reorders* it into
drop-to-token-then-construct-into-token. This fusion **is** the Perceus "reuse
analysis" (Koka generates exactly this at `match x { C(..) => D(..) }`
reconstruct sites). It is the substantive new work, and the prompt's "rc==1 check
at the construction site" presumed it was already there in adjacent form.

## 2. The concrete scope (three coordinated pieces — borrow-inference-sized)

| piece | what | substrate | size |
|---|---|---|---|
| (1) **pairing analysis** | find an owned-dropped value matched to a same-shape construct on the same forward path | NEW; *inputs* reused: `placeDeadDrop` (dead spots), `calleeParamEscapes` (ownership), `minArityOf` (size class) | medium |
| (2) **reorder + token thread** | rewrite scope-end-drop + later-construct → drop-to-token (rc1? cell : dec+0) BEFORE construct, thread token as a ctor arg through TLet | NEW crwTerm rewrite; token is a TLet-threaded value | medium |
| (3) **`CReuse` ctor variant** | synthesized `CReuse(token, fields)`: if token≠0 write-in-place + rc=1 else malloc | `synthCtorDefn` exists to extend; ABI-additive | small-medium |

**Same-shape predicate:** the dropped value's DataType `(tNp,tNl)` is known at the
drop site; its size class is `(2 + minArity)` (already computed for the poison
size). Same-shape = same `(tNp,tNl)` between the drop-type and the construct-type
(R-r-narrow, per Koka/Lean — NOT cross-size-class slab reuse).

**None of the three breaks an ABI**; all sit on existing substrate; but (1) and
(2) are genuinely new analysis+rewrite, not "a check on emitTuple." **Size:
comparable to borrow-inference (T16h), not to param-drop (T16i).**

## 3. The dogfood is still a constructed program (unchanged from the pre-flight)

The self-compile has no owned-drop-paired-with-same-shape-construct: the
compiler's rewrites borrow their inputs (verified across the arc), and its drops
are scope-end. So Perceus fires on nothing in the self-compile — the dogfood is a
constructed rumil-shaped program (build-and-discard-many-small-nodes), where the
fusion pass produces the reuse pair. Same vacuous-on-self-compile character as C
and param-drop; the value shows on the constructed program.

## 4. What is NOT wasted (the honest reassurance)

The foundation is exactly right for Perceus:
- **Layout** (single-allocation headered): supports in-place reuse (§1.1).
- **Ownership fixpoint** (T16h `calleeParamEscapes`): pinpoints which dropped
  values are uniquely owned (rc-1-eligible) — the reuse precondition.
- **param-drop / dead-path placement** (T16i/C): locates the owned dead values
  that become reuse tokens.
- **rc header + dec-below-zero/poison instruments**: the rc==1 dynamic check and
  the soundness gates Perceus reuse needs.

Perceus consumes all of it. Nothing in T15–T16i was a detour. What changed is the
*scope of the Perceus tier itself*: it is the fusion-pass tier, not an emit-check
rider — and the scope-end-drop ordering is a design constraint to build around,
not a blocker.

## 5. Recommendation

Scope Perceus as a **borrow-inference-sized fusion tier** with the three pieces
in §2, designed around the drop-then-construct reordering (§1.4). The prompt's
"rc==1 check at the construction site" framing should be replaced — it assumed an
adjacent reuse-pair that doesn't exist in this IR. Possible split (surface if the
PROPOSAL wants it): (3) `CReuse` synth + (1) pairing could land as a first tier
that *detects and reports* reuse opportunities (no reorder, no behavior change,
proves the analysis), then (2) the reorder+token as the tier that actually
reuses. That mirrors the borrow-inference→fixpoint staging and keeps each tier
fired-instrument-verifiable.

I have NOT scoped a PROPOSAL or written Perceus code — surfacing this first, per
the discipline. Probes in `probe/` (layout_check, reuse_token, explicit_pair,
reuse_shape, match_reconstruct + run.sh); source is a clean T16i copy; nothing
committed, no tag.
