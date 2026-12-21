# P1b freeze-readiness — generic `defn` (closes the generics introducer)

Built, self-hosting, full suite green to completion from the `tier-p1a-frozen`
seed, the soundness gates (F4b per-function, F8 GATE-A) fired by hand. Routing
for independent re-fire + freeze clearance. The cleared shape is
`talma_p1b/PROPOSAL.md` (cleared no-conditions, two refinements folded — §below);
this doc is the as-built record.

Parent: `tier-p1a-frozen` @ 5ce50a5. +202 LOC, all additive within the
`monoForms` section (8945-9795) plus one additive `errMonoDepth` string edit. NO
downstream pass touched; NO toolchain change (the `$` separator was extended by
P1a). `frozen.clif` 803260 → 822138 bytes. Converged seed installed at
`talma_p1b/frozen.clif` and self-reproducing (1-step fixed point verified from
the current source).

## What landed

P1b extends `monoForms` (the P1a Surface→Surface pass) with the generic-defn
half. No new pipeline insertion — `monoForms` is already at the head, and a
`(defn (Name A …) …)` template is forms-forced exactly like a data template
(`collectDefnSig:2612` `expectIdent`s the name, rejecting an SList before any
signature is built). The data-template machinery (mangling, depth guard,
`rwTypeArgs`/`rwChildrenRange`, the fixpoint) is reused verbatim.

- **`collectDefnTemplates`** — a `(defn (Name A ...) (params) ret body)` (arity
  5, SList name) is a generic defn template; type params are the trailing idents
  (the P1a `errMonoTplParam` uppercase rule); the verbatim param/ret/body Surface
  forms are kept for substitution. Dropped from the output (like data templates).
- **`rwGenericCall`** (the new `rwList` head arm) — a call `(gdefn Targs..
  valueArgs..)` whose head names a defn template. **Recognizer-mirror of
  `rwCtorCall`** (audit refinement #2, recorded as the standing-rule pair): same
  exact-K+A-count discipline (`rwTypeArgs` over the K type args, then
  **`rwChildrenRange` over the value args**, audit refinement #1 — so a nested
  generic call in argument position `(mapIncL i64 (helper i64 x))` is discovered
  by `rwNode`ing each value arg); wrong count → `errMonoBareRef`. Records the
  defn instantiation (kind=1); rewrites the head to the mangled name.
- A **bare generic-defn reference** (not a call) → `errMonoBareRef` — generic
  defns are not first-class values (§7).
- **`mintDefnDecl`** — substitutes the template's type params through the param
  list (`substDefnParams`), return type (`substType`), and body
  (`substBodyTypeParams`), mangles the defn name, then **`rwNode`s the minted
  defn** — which rewrites its body's call/ctor/pattern heads to mangled names AND
  records the transitive defn+data instantiations its calls name (§2.3, the
  cross-defn fixpoint discovery step).
- **`substBodyTypeParams`** — substitutes type params in a defn BODY (a term
  tree). A type-param name is uppercase-start and distinct from any value
  variable, so a bare SIdent in a body matching a param name is unambiguously a
  type reference (a leading type-arg of a generic call/ctor/pattern, or a lambda
  annotation); replace with the concrete targ, recurse structurally.
- The worklist (`mctxInsts`) now holds BOTH data (kind 0) and defn (kind 1)
  instantiations; `mintInstDecl` dispatches; `fixpointMint` drains both kinds in
  discovery order until no new instantiation appears.

## The two refinements folded from the audit clearance

1. **§2.2 value-arg mechanism named.** `rwGenericCall` does NOT hand-roll a
   value-arg walk — it uses `rwChildrenRange` (the same helper `rwCtorCall`
   uses), which `rwNode`s each value arg. This is what makes a nested generic
   call in argument position discoverable. Verified: F2b's `process` body passes
   a built list through `helper`, and the transitive `helper$i64` is minted.
2. **Recognizer-mirror recorded.** `rwGenericCall` is documented in-source as a
   recognizer-mirror of `rwCtorCall`/`rwPatternHead` (the count-check +
   `rwTypeArgs`/`rwChildrenRange` split). The standing note: if `rwCtorCall`'s
   arg discipline changes, `rwGenericCall` must move with it — the P1a
   `rwMatch↔elabMatch` rule applied to the new pair.

## Freeze bar — every criterion fired, full suite to completion

Reaches "all checks passed (.clif size: 822138 bytes)", not a halt.

- **Strong fixed point** (gate 8) GREEN — `clif_B == clif_C`. Blind to the
  feature (§1f — the compiler's containers are raw-i64, no generic defn, so the
  defn arm is a no-op on self-compile; `clif_A == clif_B` SAME). The freeze is
  carried by F1b-F8, NOT the fixed point — the same basis P1a/R1/T23 froze on.
  Confirmed at build: a survey of `listGet`/`listPush`/`vtFind`/`fnFind` found
  them raw-i64; converting one to generic would mint `listGet$i64` = today's
  `listGet`. No honest dogfood site, named per §5.1, not papered over.
- **Inherited 1-24** all GREEN (regression guards — every RC/closure/dead-path/
  borrow/reuse/immediate/header/loop gate holds under the P1b-built compiler).
- **Inherited P1a F0-F7** all GREEN — P1b keeps the generic-DATA feature working
  (the data half of `monoForms` is reused by the defn half). The one harness
  change: F6's grep updated for the generalized `errMonoDepth` wording.
- **F1b** two-instantiation generic defn: `lenL` at `(Lst i64)` and `(Lst Box)`;
  both `lenL$i64`/`lenL$Box` mint, each self-call mangled to its own
  instantiation, run exit 0.
- **F2b** cross-defn transitive fixpoint: `main` calls only `(process i64)`;
  `helper$i64`, `mkList$i64`, AND `Lst$i64` all minted transitively (none written
  at top level) by re-`rwNode`ing the substituted defn bodies; runs exit 0. This
  is the genuinely-new-over-P1a obligation (§2.3) fired.
- **F3b** defn-mint determinism: the F2b fixture compiled by child A and child B
  → byte-identical CLIF (mint order deterministic; defn + data tag ordinals
  stable).
- **F4b** hand-mono equivalence, DEFN side, **PER-FUNCTION** (the P1a lesson —
  emit order differs, per-function compare is the real test): `mapId$Box`'s
  minted defn (incl RC injection — incs, drops, transmute, borrow
  classification) is byte-identical to a hand-written `mapIdB` after `$`-name
  normalization + per-function sort. All 24 function bodies identical. **Mono
  introduces ZERO RC divergence on the defn side** — the load-bearing soundness
  gate, fired per-function.
- **F6b** termination guard on DEFN polymorphic recursion, CAGED: `(loop A)`
  recursing at `(loop (Lst A) …)` → `errMonoDepth` under `ulimit -v 2GB`, no
  hang, no OOM. Defn polymorphic recursion is rejected, the depth-cap shape.
- **F7b** explicitness: a generic-defn call with the wrong type-arg count, and a
  bare generic-defn reference → `errMonoBareRef`.
- **F8 (the deliberate fixture, §4.1)** mono-meets-GATE-A: `mapId$i64`'s
  `Cons$i64` reconstruct **TRANSMUTES** to in-place stores (`store.i64` into the
  scrutinee cell, `return v1`, NO `cons$i64` constructor call), churn LIVE=0.
  **The §4.1 expectation, named before firing, is CONFIRMED:** GATE-A fires on
  the specialized defn because `resultIsCtorOf` keys on the ctor `cons$i64`
  (invariant under mono), not the renamed self-call. **The reuse recipe survives
  monomorphization — the pre-P4 reuse signal is POSITIVE.**

## Diff confinement (the audit verifies this)

Changes vs `tier-p1a-frozen` source, all additive or within `monoForms`:

1. `282c282` — the `errMonoDepth` string generalized ("data parameters" → "type
   parameters", applies to both generic data and generic defn). Additive string
   content, not logic — flagged the way P1a flagged its error decls.
2. `8978-9791` — entirely within the `monoForms` section (8945 → 9795 section-11
   boundary): the defn-template data model + collector, `dtplFind`, the
   `rwGenericCall` arm, `mintDefnDecl`/`substDefnParams`/`substBodyTypeParams`,
   the mctx + inst-kind + `mintInstDecl` dispatch generalization.

**Zero edits** to `collectHeader`/`collectDefnSig`, `expandDataDecls`,
`appendDropWalkers`, `elaborate`, `unrollDefns`, `captureRewriteDefns`,
`liftLambdas`, `typeCheck`, `emitProgram`. **No toolchain change** (the `$`
separator was extended by P1a's committed assembler change). The pipeline
insertion is unchanged from P1a (`monoForms` already wraps `parseUnit`). The
byte-untouched-downstream claim (§3) holds, falsifiable from this diff.

## For your re-fire (you fire, don't accept my runs)

- Re-run `talma_p1b/check-step.sh` watched to completion from the
  `tier-p1a-frozen` seed (never cached). It bootstraps P (p1a.A) from
  `talma_p1a/frozen.clif`, builds A/B from P's emit, gates the fixed point, then
  the inherited + P1a-F + P1b-F gates.
- **Re-fire F4b independently** (the load-bearing soundness gate): per-function
  compare `gen_defn.talma` vs `hand_defn.talma` — confirm every minted defn body
  (incl RC injection) is byte-identical to the hand-written twin after name
  normalization. Mono = zero RC divergence on the defn side.
- **Re-fire F8 independently** (the pre-P4 signal): confirm `mapId$i64`'s
  reconstruct block has in-place `store.i64` to the scrutinee and NO `cons$i64`
  call, and the churn is LIVE=0. The §4.1 expectation was named before firing;
  verify it held.
- Confirm F2b genuinely forces transitive mints: `helper$i64`/`mkList$i64`/
  `Lst$i64` appear in the CLIF though none is written at top level — the
  cross-defn fixpoint discovered them from `process$i64`'s substituted body.
- Confirm the fixed point is genuinely blind (no generic defn in compiler
  source) — the freeze rests on F1b-F8, per §1f.

At freeze: tag `tier-p1b-frozen` (seed installed at `talma_p1b/frozen.clif`).
This closes the generics introducer (data + defn). The arc continues to P2 (GADT
slice), P3 (existential RC closure), P4 (the re-probe — which F8 gives the first
positive signal toward).
