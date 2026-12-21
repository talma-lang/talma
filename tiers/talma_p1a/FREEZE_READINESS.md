# P1a freeze-readiness — generic `data` + forms-level monomorphization

Built, self-hosting, full suite green to completion, the RC-soundness and
coherence fire-tests fired by hand. Routing for independent re-fire + freeze
clearance. The cleared shape is `talma_p1/PROPOSAL.md`; this doc is the
as-built record with the findings that surfaced during build.

Parent: `tier23-frozen` @ f088713. +655 LOC, all in one new `monoForms`
section + the one-line pipeline insertion + 7 additive error-string decls (no
existing pass touched). `frozen.clif` 732906 → 803260 bytes (the monoForms
defns; the compiler's own emit is byte-unchanged — no compiler type is generic,
§1h). Converged seed installed at `talma_p1a/frozen.clif` and self-reproducing
(1-step fixed point verified).

The assembler `$`-extension shipped as the first commit (`8544b4e`), gated
byte-identical against the tier23 frozen seed before any compiler-source change
(F0, re-fired in the suite).

## What landed

`monoForms` (Surface → Surface), inserted at the pipeline head per cleared §1b:

```
(let (forms0 vt) (expandDataDecls (monoForms (parseUnit toks)))
```

- **Pass 1 `collectTemplates`** — a `(data (Name A ...) ...)` whose name
  position is an SList is a template; params are the trailing idents (each must
  be uppercase-start, `errMonoTplParam`). Variants kept verbatim. Templates
  dropped from output.
- **Pass 2 `scanAndRewriteForms` / `rwNode`** — a uniform Surface→Surface walk
  over every non-template form, threading a mono ctx (templates + dedup'd
  instantiation list). Dispatches on SList heads:
  - applied type `(Lst i64)` → record inst, rewrite to mangled SIdent `Lst$i64`
    (covers §1e positions 1-6 automatically — applied types are self-identifying
    by head wherever they appear, incl. recursively inside `FnType` and lambda
    annotation forms, because `rwChildren` recurses).
  - ctor call `(cons i64 h t)` → consume K type args, record, rewrite head to
    `cons$i64`; value args rewritten generically (§1e position 7).
  - pattern head `(Cons i64 h t)` inside a match arm (`inMatchPat=1`, set by
    `rwMatch` mirroring `elabMatch`'s arm grammar) → rewrite head to `Cons$i64`,
    binders pass through (§1e position 8).
  - bare template type / bare ctor / wrong-count head → `errMonoBareRef`
    (the I1 explicitness contract).
- **Pass 3 `fixpointMint`** — mints one concrete `(data Lst$i64 (Nil$i64)
  (Cons$i64 (h i64) (t Lst$i64)))` per recorded instantiation by substituting
  params→targs in variant field types (`substType`) and `$`-suffixing the decl
  + variant names (`mangleName`/`mangleCtor`). Each minted decl is itself
  `rwNode`'d, so its substituted field types record further instantiations →
  the worklist drains in discovery order (deterministic, §1g).
- **Termination guard** — `recordInst` caps mangled-name `$`-segment count at
  16; exceeding it is `errMonoDepth` (no hang/OOM — F6 cages it).
- **Fast path** — zero templates → `forms` returned unchanged (the self-compile
  no-op; the source is generic-free).

Mangling is flat `$`-join, prefix-decodable given fixed arities: `Lst$i64`,
`Pair$Lst$i64$i64`. Minted names classify heap via `isHeapTypeName` (not-one-of-
five-prims) and pass `isPascal` (first byte only) — valid everywhere they flow,
opaque to emit, lexed only by the `$`-extended assembler.

## Findings that surfaced during build (named for re-fire)

1. **(implementer finding) pattern/ctor explicitness needs an EXACT trailing-
   count check, not a `< K` check.** The first cut validated only
   `(items - 1) >= K`. That misparses a bare `(Cons h t)` [2 binders] as a typed
   `(Cons <T> ..)` — it consumed the binder `h` as a type arg → confusing
   `errUnknownType`. Fixed: a pattern head must carry exactly `K + F` trailing
   items (K type args + F field-binders, F from `variantFieldCount`); a ctor call
   exactly `K + F` (K type args + F value args, F from `ctorFieldCount`). Wrong
   count → `errMonoBareRef`. This is the explicitness contract enforced precisely.
   Fired: F7 (all three bare forms → `errMonoBareRef`).

2. **(soundness finding, NOT a mono bug — the verify-inc-before-drop discipline
   working) the `(Lst Box)` churn leak is a pre-existing T16M residual, identical
   for hand-written code.** My first churn fixture used the accumulator-passing
   build shape and leaked; so did the hand-written non-generic twin. The
   recurse-then-cons shape (the tier21 `churn_consume` shape) is flat for BOTH.
   And the `(Lst Box)` arm (heap head field) leaks `LIVE=40000` for BOTH the
   generic and a hand-written `LstB` twin — the deferred T16M inner-heap-field
   residual (the head accessor-inc not balanced consume-side). **Proven by F4:
   the generic `(Lst Box)` CLIF is byte-identical to the hand-written twin after
   name normalization + canonical function sort.** So mono introduces ZERO RC
   divergence; the leak is a property of the underlying RC tier, not the feature.
   The F1' flatness gate therefore uses the i64 arm (whose RC IS fully balanced,
   `LIVE=0`); the Box divergence is demonstrated structurally (F1: `cons$BoxH`
   incs the heap head, `cons$i64H` does not) and run-correct, not flatness-gated.

## Freeze bar — every criterion fired, full suite to completion

Reaches "all checks passed (.clif size: 803260 bytes)", not a halt. Run twice,
deterministic.

- **Strong fixed point** (gate 8) GREEN — `clif_B == clif_C`. R1-SHAPED BLIND to
  the feature (§1h — the compiler's own source is an i64-monoculture, no `(data
  ...)` is a generic template, so `monoForms` is a no-op on self-compile and (5)
  `clif_A == clif_B` is SAME). Its role is the gate-too-loose backstop: if the
  scan/mint wrongly perturbed a non-generic program it would break the fixed
  point. It holds. The freeze is carried by F1-F7, NOT the fixed point.
- **F0** assembler `$`-extension: tier23 frozen self-emit byte-identical.
- **F1** two-instantiation `(Lst i64)`+`(Lst Box)`: exit 0; per-instantiation
  drop walkers DIVERGE — `talmaDropLst$Box`'s chain drops the Box head via
  `talmaDropBox`, `talmaDropLst$i64`'s skips its i64 head; `cons$BoxH` incs,
  `cons$i64H` does not.
- **F1'** i64-instantiation churn `LIVE=0` (minted `talmaDropLst$i64` balances).
- **F2** `Nil$i64` immediate coherence: `nil$i64` is `(0<<1)|1` (pure `bor`, NO
  malloc — asserted structurally), ctor synth + match lowering agree, exit 42.
- **F3** minted tag ordinals Box=100 / `Lst$i64`=101 / `Lst$Box`=102 (Probe-0
  consumer pattern, `loadI32 (isub v 12)`), exit 42; + stable across compiler
  generations (child-A emit == child-B emit).
- **F4** hand-mono equivalence: generic `(Lst Box)` CLIF byte-identical to the
  hand-written `LstB` twin after name normalization + canonical sort.
- **F5** fixpoint mint: `(Pair i64)`'s `(Lst A)` field forces `Lst$i64` (written
  nowhere in user source) in a second round; `talmaDropPair$i64` drops the rest
  field via the fixpoint-minted `talmaDropLst$i64`; exit 0.
- **F6** termination guard CAGED (`ulimit -v 2GB`): polymorphic-recursive
  `(Inf A)` → `errMonoDepth`, no hang, no OOM.
- **F7** explicitness: bare ctor / annotation / pattern → `errMonoBareRef`.
- **Inherited 9-24** all GREEN (regression guards — every RC/closure/dead-path/
  borrow/reuse/immediate/header/loop gate holds under the P1a-built compiler;
  24f/24h reframed from T23 positive-fire/timing to byte-identity regression,
  since P1a leaves unrolling untouched: parent==child fib emit).

## Diff confinement (the audit verifies this)

Three regions vs `tier23-frozen` source, all additive or the single insertion —
NO edit to any existing pass:

1. `277a278,284` — 7 new `(bytes errMono*)` error-string decls (additive data
   the monoForms section references). **This is a FOURTH region beyond the
   PROPOSAL §3 three — flagged explicitly: strictly additive string constants,
   not an edit to existing logic.**
2. `8937a8945,9592` — the entire new `monoForms` section (before section 11).
3. `9018c9673` — the one-line pipeline insertion (`monoForms` wrapping
   `parseUnit`). The ONLY changed (not added) line in the file.

Zero edits to `expandDataDecls`, `appendDropWalkers`, `elaborate`,
`unrollDefns`, `captureRewriteDefns`, `liftLambdas`, `typeCheck`,
`emitProgram`. The byte-untouched-downstream claim (§3) holds, falsifiable from
this diff. The assembler change is the separate committed `8544b4e`.

## For your re-fire (you fire, don't accept my runs)

- Re-run `talma_p1a/check-step.sh` watched to completion from the tier23-frozen
  seed (never a cached/working-tree seed). It bootstraps P (tier23.A) from
  `talma_tier23/frozen.clif`, builds A/B from P's emit, gates the fixed point,
  then runs the inherited + F0-F7 gates.
- Independently confirm finding 2 (the F4 byte-identity): the `(Lst Box)` leak is
  the hand-written T16M residual, not mono — re-fire `test_eq/gen_box.talma` vs
  `test_eq/hand_box.talma` under the interposer, and confirm the normalized CLIF
  is byte-identical. This is the load-bearing soundness claim (mono = zero RC
  divergence).
- Re-fire F2's coherence structurally: confirm `nil$i64`'s body is pure `bor`
  (no malloc) AND that a match on a `Lst$i64` scrutinee takes the immediate-aware
  tag path (the `Nil$i64`-is-still-an-immediate obligation the §1.6 enumeration
  flagged). The address-assert UAF backstop (faulting at `0xfffffffffffffff9` on
  an induced immediate-deref) is the inherited 21d gate, which fires on the R1
  machinery `Nil$i64` reuses unchanged — confirm 21d is still live.
- Confirm the §1e enumeration is closed against the as-built scan: the new
  recognizer-mirror pair (`rwMatch`'s arm grammar ↔ `elabMatch`'s) moves together
  — if `elabMatch`'s arm shape changes, `rwMatch` must too (recorded as the pair
  to re-check, per the standing rule).
- Confirm the fixed point is genuinely blind (no compiler type is generic) — the
  freeze rests on F1-F7, per §1h.

At freeze: tag `tier-p1a-frozen` (seed installed at `talma_p1a/frozen.clif`).
