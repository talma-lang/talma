# Probe-0 finding — the header-consumer probe (polymorphism arc, pre-P1)

**Status:** GREEN, 2026-06-11. Implementer-fired; awaiting the auditor's
independent re-fire before anything builds on it. Compiler source
byte-identical to `tier23-frozen` (the probe is fixtures + a runner; no
tier, no tag — the reuse-fork-probe lineage). Artifacts:
`talma_p1/probe0/` (three fixtures + `run-probe0.sh`, self-contained,
builds the committed T23.A from `talma_tier23/frozen.clif`).

## THE CLAIM BOUNDARY (read first)

**Green means the MECHANISM is validated — not that existential RC is
proven.** What ran is hand-erased cells under the current monomorphic
compiler: no skolem exists, no generics-produced shape exists, no static
gate (GATE-A, borrow classification, E4) was exercised, and the dispatch
is a hand-written fixture defn, not compiler-injected machinery. The probe
de-risks P3's terminal mechanism (the `talmaDropAny` shape) and gives
type_tag and Size their first-ever fired consumers. The existential proof
remains P4's, on compiler-produced cells, after P1–P3.

## What was probed and why

Per ARC-PROPOSAL §1.3/§5: the blindness the arc must close lands on
drop-walker SELECTION for hidden-typed fields, whose runtime replacement
is the cell's own `type_tag` header — a field that, before this probe,
had ZERO runtime readers anywhere (written at emitTuple :7752 and the
closure emit :8110-region; never read). The R2 lesson
("conformance-carried-untested is where wrongness hides") put the burden
on firing it before the arc leans on it. Size was in the same untested
state and got its first consumer in the same pass.

Erasure shape: values stored into a raw malloc'd i64 array via `storeI64`
and read back via `loadI64` — the tEq Long-bridge shape (:3531). Erased
loads are Long-typed, so the RC injector adds no inc/drop on them; the
hand-written dispatch performs the only reclamation. Constructed cells are
stored directly as `storeI64` args (owned producers, donation regime), so
no scope-end drop competes with the probe's drops.

The dispatch under test (fixture source, the P3 prototype shape):

```
(defn talmaDropAny ((v i64)) i64
  (if (icmpEq (iand v 1) 1)
      1                                   ; LSB set -> immediate, skip
      (switch (loadI32 (isub v 12))       ; type_tag at p-12 (A4 header)
        ((100 (let _ (talmaDropLst v) 2))
         (101 (let _ (talmaDropBox v) 3))
         (102 (let _ (talmaDropPair v) 4)))
        0)))                              ; unknown tag -> default leg
```

## Results (all caged, `ulimit -v` 512 MB; interposer = the R1 MFL pattern)

| Gate | Observable | Expected | Got |
|------|-----------|----------|-----|
| P0-1a | type_tag VALUES vs the ordinal scheme (:3995): Lst/Box/Pair in decl order | 100/101/102 | exact (exit 42 path) |
| P0-1a | `(nil)` is the R1 immediate | value 1 | exact |
| P0-1a | Size values (A4: fields×8): Cons/Mk/Mk2 | 16/8/16 | exact |
| P0-1a | LSB-skip leg on the erased immediate | leg 1 | exact |
| P0-1a | tag dispatch reclaims each erased cell via its walker (Lst walker recursively frees the 3-cell chain) | legs 2/3/4 | exact |
| P0-1b | interposer accounting | mallocs 6 / frees 5 / live 1 | exact — the 6 includes ZERO for the two Nils (zero-alloc immediate confirmed under erasure); live 1 = the raw buf |
| P0-2 | fire-on-fault: dec-below-zero THROUGH the dispatch entry (live cell driven to rc 0, then dispatched drop computes −1) | exit 135 | 135 |
| P0-3a | default leg on a LIVE non-ADT headered cell: closure record, builtin-range tag CLOSURE=1 (:8123) | leg 0, exit 66 | exact; closure Size=(1+nCaps)×8=8 also asserted |
| P0-3b | closure fixture accounting (record intentionally leaked) | live 2 | exact |

**Assert-discrimination falsification (the gate-is-live check turned on
the probe's own asserts):** three mutated-expectation builds each hit
their distinct failure exit — expected-tag 100→99 ⇒ exit 81;
expected-Size 16→17 ⇒ exit 85; expected-LSB-leg 1→2 ⇒ exit 91. The
asserts discriminate; the green is not vacuous.

## Substrate observations banked for P1–P3

1. **The ordinal tag scheme holds at runtime.** First-occurrence-order
   tags (100+) read back exactly as `vtTypeTag` computes them — the
   P1 freeze-bar ordinal-stability gate has a now-verified baseline
   semantics to hold.
2. **The builtin-range/user-range split is load-bearing and works.**
   CLOSURE=1 lands in the dispatch default deterministically on a live
   cell. P3's injected `talmaDropAny` gets the same structure: user tags
   dispatch to walkers, builtin-range tags are not ADTs. (P3 must decide
   the default-leg policy for injected code: unknown tag = hard exit, vs
   fixture-style return code. The probe's return-code shape is for
   observability only.)
3. **Synthesized walkers are name-callable from program source**
   (`talmaDropLst` etc. resolve via the fn-table like any defn; Long
   bridges into the walker's ptr param per the :1957 comment). P3's
   injected TCalls resolve the same way — no new resolution machinery.
4. **`talmaDecRc` never frees** (the walkers free) — fixture 2 leans on
   this to induce the −1 deterministically on a live cell. Any P3 design
   that calls `talmaDecRc` outside a walker inherits this asymmetry.
5. **The LSB guard composes with dispatch at both levels:** the erased
   immediate is skipped by the probe's own LSB test, AND the Lst walker's
   interior `talmaDecRc` skips the immediate Nil tail during the
   recursive chain free (frees=3 for the 3-cell chain, no fault) — the
   R1 machinery and the tag dispatch don't interfere.
6. **Zero-alloc Nil survives erasure** (mallocs=6 with two Nils in
   play) — consistent with §1.6's stake that the immediate rep is worth
   guarding per-instantiation in P1.

## What this does NOT validate (the simulated half, explicit)

- No existential/skolem-typed value existed; the cells' types were erased
  by hand, not hidden by the type system.
- No compiler-injected dispatch: `talmaDropAny` is fixture source. P3
  builds and injects the real one.
- No static-gate interaction: GATE-A, borrow classification, E4, and the
  inc sites never saw an opaque type — §1.1's blindness analysis is
  untouched by this green.
- No reuse: nothing here bears on whether the transmute fires on
  existential reconstructs (P4's question).
- Single-threaded, debug-guard build (`talmaRcDebug` 1), one platform.

## Disposition

Probe-0's pre-P1 mandate (ARC-PROPOSAL §5, audit-approved with the two
added observables — both fired above) is discharged GREEN on the
implementer's side. Next: auditor re-fire via
`talma_p1/probe0/run-probe0.sh` (self-contained against the committed
`tier23-frozen` seed), then the P1 PROPOSAL stages.
