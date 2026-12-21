# R2′ (tier21) — the A4 bootstrap trap, and the safe-bootstrap remediation

**Status: A4 NOT frozen. The working tree is a build-trap. Diagnosis complete (read-only,
verified 2026-06-10). Remediation designed, not yet executed. tier20-frozen (A5, 40B) is the
live, sound state. Nothing tier21 is committed or tagged — the repo is safe; the hazard exists
ONLY for someone building the untracked tier21 working tree from the A5 baseline.**

## The trap (what OOM'd the machine — 170GB in seconds, at COMPILE time)

The committed/working tier21 source is **stage-3**: `emitLayout()==readLayout()==A4` (compiler.talma
:3443-3444). A binary built from the **A5 baseline** (`tier20-frozen`) is the auditor's freeze-re-fire
path, and it is a **non-terminating compiler**:

- A binary's *cells* are laid out by its **parent's** emitLayout. Parent = A5 → cells are A5
  (tag at payload slot 0).
- But the stage-3 source sets `readLayout=A4` → the binary reads tags at **p−4** (header).
- A5 cells have no ctor_id at p−4; the tag is at slot 0. So **every tag-read returns garbage** →
  loop terminators (e.g. `tagTEof` in tokenize/parseUnit) **never fire** → **infinite recursion**
  on *any* input, even `(defn main () i32 42)` → unbounded stack/heap growth → 170GB.

Verified caged (`/tmp/r21diag`, hard ulimit): gen0(A5)→gen1 compiles clean (85MB, exit 0); gen1→gen2
blows up (5.8GB at the cap, exit 139, 0 bytes out); gen1 SIGSEGVs under an 8MB stack cap = the
infinite-recursion signature. gen1's own clif is clean (668951, 1 ireduce.i8) — NOT structurally
degenerate; it's a runtime non-termination from the layout mismatch, exactly the
`readLayout(binary)==emitLayout(parent)` invariant violated.

## Why the green suite was hollow (the audit hole — fix this too)

`check-step.sh:49` bootstraps from `talma_tier21/frozen.clif`, which IS ALREADY A4 (verified: its
`tagOf` reads `isub v0,4; load.i32` = p−4; ctors store ctor_id@+12, fields@+16 — self-consistent A4).
So the suite builds P from a cached converged-A4 seed and self-compiles all-A4. **It never exercises
the A5→A4 transition** — the one path that traps. "Suite green ×2 deterministic" was true for the
all-A4 path and structurally blind to the failure. The freeze re-fire (building from the real A5
baseline) is what surfaced it — via OOM, not via the gate. **The suite must bootstrap from the A5
baseline so the transition is IN the gate, or it can mask this again.**

## The structural fact that shapes the fix

A multi-stage layout migration whose **final-stage source is left in the tree** is inherently a trap:
the stage-3 source only self-hosts from an *already-A4* parent. The migration is only sound when driven
through the skew sequence:

```
A5 baseline (tier20-frozen)
  --[stage1 source: emit=A5,read=A5]-->  gen converges A5/A5  (no-op parameterization)
  --[stage2 source: emit=A4,read=A5]-->  SKEW: writes A4 cells, reads A5 (its own cells are A5) ✓
  --[stage3 source: emit=A4,read=A4]-->  reads A4 (its cells, made by stage2, ARE A4) ✓  → 32B
```

Each step's `readLayout` must equal its parent's `emitLayout`. The committed bare stage-3 source
violates this from an A5 parent. **All layout is gated by the two constants** (`emitLayout`/`readLayout`
:3443-3444) and their derived helpers (`readFieldBase`/`emitFieldBase`/`tagOf`/`emitTagReadTerm`/
`synthCtorIdReadP`) — verified no ungated hardcoded A4 — so a stage is selected by flipping exactly
those two constants. The driver is a 2-line sed per stage; fully reproducible, no hand-editing.

## The remediation (chosen direction — design, not yet executed)

**Goal: A4 ships only when the A5→A4 transition is itself exercised by the suite, and the committed
source can never be built into a bomb from the baseline.**

1. **Drive the skew sequence once, from the A5 baseline, to produce the converged A4 seed.**
   - Stage 1: source with `(emit=A5,read=A5)`; build from `tier20-frozen`; confirm self-host fixed
     point (it's a no-op parameterization — must be byte-equiv-modulo-the-constant-defns).
   - Stage 2: flip to `(emit=A4,read=A5)`; build from stage-1 binary; this is the skew (writes A4,
     reads A5-its-own-cells). Its freeze gate is **the stage-2→stage-3 chain**, NOT stage-2 alone.
   - Stage 3: flip to `(emit=A4,read=A4)`; build from stage-2 binary; its cells (stage-2-made) are
     A4, reads A4 → self-consistent. Self-host fixed point here (s_n==s_{n+1}) = the converged A4.
   - Freeze `tier21/frozen.clif` := this converged A4 seed.

2. **Make check-step bootstrap from the A5 baseline, driving the stages — so the transition is gated.**
   The suite must NOT seed from a cached A4 frozen.clif. It should: build P from `tier20-frozen`
   (A5), drive stage1→2→3 (the 2-line-sed flips), and assert the chain converges AND every standing
   gate passes on the final A4. This makes the A5→A4 trap a thing the suite EXERCISES; if the
   transition ever breaks, the suite fails instead of a fresh builder OOMing.

3. **The committed source can stay stage-3 ONLY IF the build path is the driven sequence, never a raw
   A5→stage3 compile.** Equivalent and safer: the committed artifact is the converged A4 `frozen.clif`
   PLUS the stage-3 source, with a documented invariant "build only from the A4 seed; to rebuild from
   A5, run the staged driver." The README/check-step must make the bare `A5-parent compiles stage3-source`
   path impossible-by-construction (the driver is the only entry point).

## Immediate safety (do first, before any rebuild)

- The working tree is a trap for anyone who builds it from A5. It is untracked, so the cheap safety
  is: do not build tier21 from the A5 baseline uncaged. Any diagnostic compile of this tree runs under
  a hard `ulimit -v` cap (the diagnosis used 2–6GB caps; they work — the blowup reports instead of
  OOMs). **Never an uncapped compile of the A5→stage3 path.**
- `tier20-frozen` (A5, 40B) remains the live sound state. If A4 is deferred, A5 ships as-is.

## Process lessons banked (this episode)

- **Freeze re-fire must bootstrap from the committed PARENT baseline, never a working-tree-cached
  seed.** A suite that seeds from the implementer's converged binary cannot validate the transition
  the freeze depends on. (This is the audit hole that let "complete" be claimed.)
- **A suspected unbounded leak / non-termination is diagnosed by READING and by CAGED runs (hard
  ulimit), never by an uncapped re-run.** The auditor OOM'd the machine repeatedly by re-running the
  trap to "measure" it. Reading the layout constants + one caged gen-step found it.
- **"Suite green" is only as strong as what the suite structurally exercises.** Gate 8 (self-host)
  passing proved the all-A4 path; it could not prove the A5→A4 path, which wasn't in the suite.
- **The hard part (the skew migration) genuinely works** — the converged A4 chain (Ps1→S2→S3, s4==s5)
  is real, 32B byte-exact verified. The defect is purely that the END-STATE source left in the tree
  is not safe to build from the baseline, and the suite seeded around that. The remediation makes the
  transition reproducible and gated; it does not redo the migration design.
