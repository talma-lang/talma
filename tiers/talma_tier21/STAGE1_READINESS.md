# R2′ (tier21) — Stage 1 readiness: two-constant parameterization (no-op checkpoint)

**The clean checkpoint the auditor clears independently before stage 2 flips anything.**

## What stage 1 did

Introduced the two-constant skew-migration scaffolding, both constants set to **A5** so it is a
semantic no-op:

- `emitLayout` / `readLayout` (0-arg constants, both `(layoutA5)`). `layoutA5`=0, `layoutA4`=1.
- `readFieldBase` (gated `readLayout`) and `emitFieldBase` (gated `emitLayout`) — first-field payload
  slot (A5→1, A4→0). **Two separate helpers** because the emit/read distinction is load-bearing:
  - **READ-side (gated readLayout)** — hand-written reads in THIS binary's body that read THIS
    binary's own cells (written by the PARENT's emit): `tagOf`, `sLine`/`sCol`, `tEq` np/nl,
    `buildDropCall` np/nl, `parseByteListGo` line/col, `emitTuple`'s retTy np/nl read.
  - **EMIT-side (gated emitLayout)** — code this binary GENERATES FOR ITS CHILD, traveling with the
    cells it emits: `emitTuple`/`emitHeaderStores` ctor layout, the synthesized field accessors
    (`expandVariant` slot base), the synthesized drop-walker (`synthDropCases` field-chain base +
    `synthDropSwitch` tag-read), the transmute in-place stores (`buildTransmuteStores`).
- `tagOf` (the single tag-read accessor, ~36 sites route through it) gated on `readLayout`:
  A5 `(getField x 0)`, A4 `(loadI32 (isub x 4))`.

The emit/read split is **the** correction to the single-constant plan (the read must lag the emit by
one generation; a single constant can't hold emit-ahead + read-behind during the stage-2 skew).
Which population each layout-bearing site belongs to was derived from the bootstrap invariant
**readLayout(binary) == emitLayout(parent)** and verified against the binary-A skew dump.

## Stage-1 gate — what it is and isn't

**Byte-identity is NOT the gate** (and isn't achievable): routing layout through `readLayout()`/
`emitFieldBase()` calls changes the emitted instructions (call+branch vs inline load), exactly as
step-1's `tagOf` did. The operative gate is **semantic-no-op + fixed point + full gate suite**:

- ✅ **Self-host strong fixed point** (clif_B == clif_C). Parameterized compiler stable on itself.
- ✅ **Full check-step suite green** (gates 1–22b: all standing RC/reuse, R1 immediate + backstops,
  R2/A5 header gates). Proves behaviour preserved — same A5 layout, same RC, all backstops live.
- ✅ **Semantic no-op by construction**: both constants `(layoutA5)`, so every gated helper returns
  the A5 value; behaviour is identical to the pre-parameterization (step-1) compiler.

clif size 664016 (vs step-1 646477 — the +17.5K is the constant defns + the call-routing at the
gated sites; all inert at A5, no semantic change).

## What stage 1 does NOT yet test (and why stage 2's gate is special)

Stage 1 has emit==read==A5, so `emitFieldBase`==`readFieldBase` everywhere — **the emit/read
distinction is invisible at stage 1.** It first bites at stage 2 (EMIT=A4, READ=A5), where they
diverge. Critically (the lesson that bit step-3-direct): **stage 2's correctness is NOT provable by
stage 2's own fixed point** — a stage-2 binary (emit A4, read A5) is self-consistent only because
its own cells are A5 (parent-made); its A4 *emit* is only validated when **stage 3 builds on it and
self-hosts with A4 cells + A4 reads.** So:

- **Stage 2 freeze gate = the stage-2 → stage-3 CHAIN self-hosts** (not stage 2 in isolation).
- I will verify the invariant **readLayout(binary) == emitLayout(parent)** explicitly at each stage
  (per the auditor's carry-in #1), not just lean on a single generation's fixed point.

## Routing

Stage 1 is the independent checkpoint — fixed point + full gates + semantic-no-op confirmed. Clearing
it confirms the parameterization plumbing and the emit/read population split before stage 2 flips
EMIT to A4. Tree: `src/compiler.talma` is the stage-1 compiler; `compiler.step3-attempt.talma` retained
as reference for the stage-3 read-shift content.
