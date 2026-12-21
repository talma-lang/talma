# R2′ (tier21) — Stage 2 checkpoint v2: loadI32→Long fix applied & CORRECT, but S3 regresses one generation in

## The auditor's root-cause was right and the fix is applied

The loadI32 tag-read width diagnosis is confirmed and the fix is in: `tcBuiltin` now types `loadI32`
as `(tLong)` (matching its emit, which always `sextend.i64`s the loaded i32). This is correct and
necessary. Verified by a probe `(defn rd ((p i64)) i64 (loadI32 p))`:

- **Ps1 (stage-1) emits `rd` CLEAN:** `load.i32; sextend.i64; return` — loadI32 types Long. ✓
- **S2 (skew) emits `rd` CLEAN:** same. ✓ The fix took effect at S2.
- **S3 emits `rd` NARROWED:** `load.i32; sextend.i64; sextend.i64; ireduce.i8 v3; return v4` —
  S3 truncates the i64 result to i8 before returning from an i64 function. ✗

So the fix works in Ps1 and S2, then **S3 regresses** — S3's running `tcBuiltin` narrows loadI32
again. This is the same one-generation lag pattern, but it's now a lag in the FIX itself.

## The precise isolation (Ps1/S2 clean, S3 broken — a generation deeper than expected)

- The cascade is **i8, not i32** (9167 spurious `ireduce.i8`, e.g. `tagTLParen` returning
  `iconst.i64 0; ireduce.i8; return` from an i64 fn). The i8 width comes from `loadI8`/Byte
  unifying with the tag literals once the tag-read is mistyped.
- S3 = S2's emit of stage-3 source. S2 types loadI32 as Long (probe-confirmed). stage-3 source has
  the fix. Yet S3's compiled `tcBuiltin` narrows loadI32. So S2-emitting-S3 produced an S3 whose
  `tcBuiltin` does NOT carry the fix's effect — even though both S2 and stage-3-source have it.
- **The only thing that changed between S2 and S3 is readLayout: A5→A4** (stage 3 flips it). So the
  A4 *read* generation is where the fix stops propagating. S3 is the first binary that READS A4
  (its cells are A4 from S2's emit). Something about S3 reading its own A4 cells, while running the
  fixed tcBuiltin, still emits narrowed loadI32 — the fix's `(tLong)` Type value isn't surviving
  into S3's behavior.

## Why I'm routing back rather than chasing further (and it's the standing rule)

I've gone many generations and several model-corrections deep on this. The pattern that keeps
holding: **dump it, don't reason it** — every time I've reasoned about cross-generation behavior in
this migration I've been wrong and the emit-dump corrected me. I now have a clean, reproducible
isolation (the `rd` probe: Ps1/S2 emit it correctly, S3 narrows it) that is far more useful to fire
against than more solo reasoning. The specific question for the re-fire:

**Why does S3 (the first read=A4 generation, built by the fix-carrying S2) emit a narrowed loadI32,
when S2 emits it clean and stage-3 source has the loadI32→Long fix?** Candidates the dump can settle:
- Does the `(tLong)`/`(prim (int))` Type-value construction itself read a field whose slot shifted
  under A4-read, so S3's `tcBuiltin` returns the wrong Type *constructor* (reads `(prim int)` where
  it should read Long) because the Type cell it inspects is mis-read? (i.e. the fix is correct but
  S3 can't READ its own Type values correctly under A4 — a layout-read bug in the type checker's
  Type inspection, NOT in tcBuiltin's logic).
- This would mean: there's still an A4-read site in the type-checker's Type handling (tcExpr/the
  primKind/tEq Type-interior reads) that I converted to readFieldBase but that's mis-shifting, so
  S3 reads `(prim int)` vs `(prim long)` wrong — exactly the kind of field-read the classification
  table covered but might have a residual.

**Sharper isolation — the bug is a RUNTIME mistype in S3, not a codegen difference:** `s3.clif`
(S2's emit of stage-3) is CLEAN (1 ireduce.i8; `tagTLParen` returns v0 cleanly). The 9168-ireduce.i8
bloat is ONLY in `s4.clif` (S3's emit). So S2 type-checks stage-3 correctly → S3's CLIF is correct →
but **S3, executing, type-checks stage-3 wrong** (narrows loadI32). S3's compiled `tcBuiltin` is
correct CLIF that computes the wrong Type *at runtime* — a runtime data difference under A4-read.

**Three hypotheses dumped and DISPROVEN** (recorded because the dump has corrected me at every turn
— the reason I'm handing the reproduction back, not guessing a fourth time):
- primKind/CoreType read mis-shift — DISPROVEN (S3 prim ctor kind@+16, primKind reads +0=+16 ✓).
- TBuiltin np/nl field-read mis-shift (would mis-dispatch the loadI32 branch) — DISPROVEN (S3
  TBuiltin ctor np@+16, tBuiltinNp reads +0=+16 ✓).
- s3.clif itself narrowed — DISPROVEN (s3.clif clean; only s4.clif bloated).

So: S3's `tcBuiltin` has correct CLIF but returns the wrong Type at runtime when checking loadI32,
only under readLayout=A4, and NOT via the obvious Prim/TBuiltin field reads. The remaining candidate
is a Type-cell VALUE that `tcBuiltin`/`tcBuiltinUnary` reads or compares whose A4-read still mis-lands
— or a Type constructed by `(tLong)`/`(prim (int))` that S3 reads back wrong. The `rd` probe is the
minimal reproduction: `(defn rd ((p i64)) i64 (loadI32 p))` — clean through S2, narrowed by S3.

## State of the tree

- `src/compiler.talma` = stage-2 source (EMIT=A4, READ=A5) + the loadI32→Long tcBuiltin fix.
- The probe (`/tmp/r21chain2/probe.talma`) + per-generation emits (`pr_Ps1/pr_S2/pr_S3.clif`) are the
  clean reproduction; chain clifs (s2/s3/s4) there too.
- Stage-1 (A5) verified converging; reconstructable by flipping `emitLayout` to `(layoutA5)`.

## Honest status

Skew mechanism proven (stage 1-2). loadI32→Long fix applied and confirmed correct (Ps1/S2 clean).
Remaining: S3 (read=A4 generation) regresses the loadI32 typing — most likely a residual A4-read
mis-shift in the type checker's Prim/CoreType inspection, not a tcBuiltin logic bug. Reproducible via
the `rd` probe. Routing back for the emit-fire on "why does S3 narrow loadI32 when S2 doesn't" rather
than reasoning further — the dump has corrected me at every prior step here.
