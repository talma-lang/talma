# R2 benchmark — value-representation arc, post-packed-header (Talma vs C)

> **VERDICT (2026-06-09, corrects this doc's first draft): R2/A5 is a memory
> REGRESSION, not the predicted neutral-or-win.** R1 held peak at C-parity
> (3,200 B — immediates killed the Nil cell). A5 gave it back (4,000 B / +8B per
> node) to carry the byte-12 reserved slot + `type_tag`, a field with no consumer,
> in a layout heavier than BOTH Fungal's design (32B, tag-in-header) and Talma's
> own pre-arc cell (32B). The arc's stated memory goal ("R1+R2 push peak below C")
> was met at R1 and surrendered at A5. The first draft of the read below spun this
> as "exactly as predicted, the conscious A5 trade" — that was defending a number,
> not reading it. **Recovery: A4-done-right (ctor_id packed u32 in the header, 32B
> byte-exact, tag-read routed through a type-aware `tagOf` accessor) — R2 is being
> re-opened for it.** A5 was the correctness-safe retreat after A4 failed the build
> (45 hand-written tag-reads); it should not have been frozen as the destination.

**Captured 2026-06-09 at `tier20-frozen` (5809f50).** Same machine (Ryzen 9
9950X3D), same canonical fixture as the T17/T18 baseline (`talma_tier17/
BENCHMARK_BASELINE.md`): non-tail `buildLA` 100-node immutable list → `mapInc`
to a fresh same-length list → `sumList` fold → discard, ×1,000,000, accumulator
threaded. Talma rcDebug=0 (release config, rc-guard/poison instruments off via
CLIF patch of `talmaRcDebug`→0), opt=speed. Wall = best-of-3, machine verified
quiet before timing (no CPU spinner; the hygiene rule). Memory via the
malloc/free interposer (`talma_probe_churn/instrument/heaptrack.c`) — contention-
insensitive.

**Scope: Talma-vs-C only.** C is the floor and the R2-relevant peer (the cross-
language table — Rust/Java/Scala/Python — is in the T18 baseline doc and is
fixture-independent on the memory axis; R2 changed cell size, which only moves
the Talma-vs-C memory comparison).

## Results (same fixture, 1M iters, rcDebug=0)

| config            | wall(s) | mallocs       | peak heap | cell | vs C peak |
|-------------------|--------:|--------------:|----------:|-----:|----------:|
| C (recorded)      | 1.91    | 200,000,000   | 3,200 B   | 16 B | 1.00×     |
| T18 (recorded)    | 3.19    | 101,000,000   | 3,216 B   | 32 B | 1.005×    |
| **R1** (measured) | ~3.2    | 100,000,000   | **3,200 B** | 32 B | **1.00×** |
| **R2/A5** (measured) | **3.27** | **100,000,000** | **4,000 B** | **40 B** | **1.25×** |

All flat (mallocs=frees, live_final=0, no GC). Completeness verified: single-shot
`buildLA 100 → mapInc → sumList` exits 0 on the checksum (sum=5150); the 1M run
executes 100M mallocs + 100M frees (full churn ran; the nonzero 1M-run exit is i32
checksum truncation, not early termination).

## The read (corrected)

**The R1 row is the one that matters: R1 hit C-parity (3,200 B) by killing the Nil
cell, and A5 gave it straight back (4,000 B).** Read the peak column top to bottom —
the arc was reducing peak, and A5 reversed the direction.

- **Allocations: 100M, half of C's 200M, unchanged from T18.** R1's immediates
  killed the per-iter Nil cell; T18 reuse fires intact under both R1 and A5 (mapInc
  reconstructs in-place into buildLA's dying cells — 100 mallocs/iter = build only,
  map allocates zero). This win is solid and untouched by the A5 problem. The
  ergonomic thesis holds: immutable source, in-place mutation, half of idiomatic C.
- **Peak: R1 3,200 (= C) → A5 4,000 (1.25× C). This is the regression.** The +784 B
  is ~+8 B/node × ~98 live nodes = the 32 B → 40 B cell. And 40 B is heavier than
  *both* peers it was meant to conform to: Fungal's recursive cell is **32 B**
  (`[rc|type_tag|size|ctor_id]` 16 B header, tag IN the header) and Talma's pre-arc
  cell was **32 B**. A5 takes Fungal's full 16 B header but then keeps a *separate*
  8 B tag at payload slot 0 and leaves the header's ctor_id slot reserved-empty — so
  it pays Fungal's header cost AND Talma's separate-tag cost. The +8 B buys nothing
  a consumer reads: it carries `type_tag` (no Talma runtime type dispatch reads it)
  and a reserved slot. The Size field — the one field the polymorphism arc needs —
  would fit in the rc word's alignment slack at 32 B; it did not require the growth.
- **Wall-clock: 3.27 s vs T18 3.19 s (+2.5%, ~1.7× C), at the noise floor.** R2
  touched no hot-path call structure, so this is "no change." The throughput gap to
  C is unchanged (uninlined calls + RC inc/dec, not the representation).

## Why A5 instead of the 32 B layout (the honest chain)

The arc wanted **A4**: ctor_id packed as u32 in the header, byte-exact Fungal, 32 B,
peak at C-parity — both the memory goal and the recipe-1:1 conformance. A4 was built
and **failed the self-host fixed point**: moving the tag off payload-slot-0 broke ~45
hand-written `(getField x 0)` tag-reads in `tEq`/`tyIsDropTracked`/the RC walkers
(silent mis-dispatch; see `TAG_READ_SCOPE_FINDING.md`). A5 was the correctness-safe
retreat — keep the tag at slot 0, widen only the header — and it froze sound. **But
A5 should not have been the destination:** it surrenders the memory goal for vacuous
conformance. The recovery is **A4-done-right** — route the tag-reads through one
type-aware `tagOf` accessor as a verified no-op first (the hazard: not every
`getField-0` is a tag-read — `bufCap`:829 reads field-0 of a raw tuple — so the
routing must be DataType-typed, not syntactic), *then* move the tag into the header.
R2 is being re-opened for it.

## One-line takeaway (corrected)

**R1 reached C-parity peak (3,200 B) on the reuse shape — the arc's memory goal,
met. R2/A5 regressed it to 4,000 B (1.25× C) to carry a consumer-free `type_tag` in
a layout heavier than both Fungal (32 B) and pre-arc Talma (32 B). The allocation
win (half of C, reuse intact) and flat/no-GC property stand; the peak regression is
real and is being recovered via A4-done-right (32 B, byte-exact, tag-in-header).**
What survives unchanged: the T18
reuse win + R1's allocate-less-than-C property both intact, and the flat/no-GC
property. What does NOT stand: the peak number, which A4-done-right recovers.

## Honest caveats

- Talma-vs-C only this run; the cross-language peers (Rust 1.25× / Java-Scala
  ~1000× memory) are in the T18 baseline and unchanged by R2 (R2 moved Talma's
  per-cell bytes, not the others'). The Java/Scala ~1.3 GB vs Talma ~4 KB peak
  differentiator is fixture-independent and stands.
- Monomorphic, bounded-depth, S-expr shape (the rumil churn pattern). The
  polymorphic shape awaits generics.
- The ±2.5% T18→R2 *wall-clock* delta is at the noise floor and is not a real time
  regression. The *peak* regression (3,200 → 4,000 B), by contrast, IS real and
  structural (the 40 B cell), not noise — do not conflate the two.
- Peak figures (R1 3,200 / A5 4,000) are exact byte counts from the malloc
  interposer, not timing — deterministic and contention-insensitive, so they are the
  trustworthy axis here regardless of machine state.
