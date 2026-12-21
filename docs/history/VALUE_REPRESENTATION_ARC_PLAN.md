# Talma arc plan — adopt the reference project's value representation (the three-rep scheme)

**Status:** strategic scoping, 2026-06-07. Reframes "shrink the RC header" (which began
as a micro-optimization) into what it actually is: **conforming Talma's value
representation to the reference project's settled three-representation design** — a multi-tier arc, not
a single optimization. This is high-value for a specific reason (below), not header polish.

## Why this is the right next arc (the value, not the bytes)

It began as "Talma's Cons is 32B (4×8-byte words: rc, tag, head, tail) vs C's 16B — can
we shrink the header?" Investigation (cell anatomy + reading the reference project's `docs/adt_heap_layout.md`
+ `adt_research_best_practices.md`) showed: (1) naive shrinks (rc i64→u32) are no-ops
(alignment padding eats them); (2) the real answer is **adopt the reference project's representation**,
which the reference project has already designed, grounded in OCaml/Rust/Swift/Scala/MLton best practice.
Doing so delivers FOUR aligned wins at once:

1. **NPE-safe Nil with zero allocation.** the reference project's no-field constructors are tagged
   immediates `(id<<1)|1` (Nil = `1`), NOT heap cells and NOT null. This is the
   established best practice (OCaml/Rust/Swift/Scala all do it). It eliminates Talma's
   per-list `malloc(16)` Nil cell entirely — an allocation-count win — **while keeping the
   no-NPE promise** (Nil is a distinguished non-null immediate, not `0x0`). The user's
   instinct to protect the NPE promise led exactly to this correct design.
2. **The Size field arrives.** the reference project's header is `[ref_count:u32][type_tag:u32][size:u32]`
   + `[constructor_id:u32]`. The `size` field is what enables the **dynamic-size reuse
   fallback** for existential cells — i.e. it sets up the polymorphism arc's "last proof"
   re-probe (does static reuse survive existentials, or fall back to a runtime size-checked
   reuse — the header now CARRIES the size to check). Adopting this layout is a prerequisite
   for the existential reuse story landing cleanly.
3. **The RC recipe transfers 1:1.** Talma proves borrow-default RC + reuse on the reference project's
   ACTUAL layout (immediates + packed-u32 header + ctor-id-in-cell + the alloc/get_field/
   clone/release ABI), not a Talma-divergent one. The `codegen_rc_wiring` recipe becomes
   drop-in rather than "adapt from a different representation."
4. **Talma fired-instrument-tests the immediate-vs-heap dispatch UNDER RC** — the thing
   the reference project hasn't run yet (its RC codegen is unwired). Catches the immediate/pointer
   hazards before the reference project hits them.

## The settled design Talma conforms to (from the reference project source)

THREE representations, selected by value-shape (NOT one uniform scheme):
- **No-field ctor** (Nil/None/True): tagged immediate `(ctor_id << 1) | 1`. No heap, no RC.
  Pattern-match: test `(v & 1) == 1` → immediate; id = `(v >> 1)`.
- **Non-recursive + fields** (Some 42): stack-allocated `[ctor_id:i32][fields]`. No RC.
- **Recursive + fields** (Cons): heap, RcPtr-managed:
  `[ref_count:u32 | type_tag:u32 | size:u32]` (12B ObjectHeader) `[ctor_id:u32][field0:i64][field1:i64]...`
  Pattern-match: pointer (LSB=0) → load ctor_id from cell → compare.
- ABI: `the reference project_adt_alloc(type_tag,ctor_id,num_fields) -> ptr`, `_get_field(ptr,idx)`,
  `_clone(ptr)` (=inc), `_release(ptr)` (=dec/free). Type tags: builtins 1-99, user 100+.

**The core architectural change for Talma:** today EVERY drop-tracked value is a pointer
(`tyIsDropTracked` gates RC ops, which treat the value as a pointer unconditionally).
Under the three-rep scheme a value of a tracked type is **sometimes an immediate,
sometimes a pointer** — so EVERY RC op, drop walker, accessor, and the reuse transmute
must first do the **immediate-vs-pointer LSB test** (immediate → skip RC / extract id by
shift; pointer → do RC / load from cell). This ripples through exactly the T15–T18
machinery. That ripple is why it is an ARC, not a tier.

## The arc, decomposed (tier numbering decided when it opens, per §13)

Each tier is one coherent representation change, self-hosting + fired-instrument-verified.
Ordered so each is shippable and the riskiest (the RC-immediate-guard ripple) lands on
proven ground:

1. **Tier R1 — tagged immediates for no-field constructors (the headline win).**
   No-field ctors emit `(id<<1)|1` instead of `malloc`+header+store. Pattern-match learns
   the LSB test. RC ops + drop walkers learn to **skip immediates** (an immediate is not
   heap, never inc'd/dropped/freed — and CANNOT be null, preserving no-NPE). This alone:
   kills the per-list Nil allocation, is the allocation-count win, and is the NPE-safe
   nullary representation. **It also forces the immediate-vs-pointer guard into the RC
   machinery — the load-bearing ripple — so it's first and it's the hard one.** Freeze bar:
   the fired RC instruments (poison/dec-below-zero) must stay green with mixed immediate/
   pointer values; self-host; allocation-count drop measured.
   - SUBTLETY (the OCaml lesson): tagging steals a low bit. Talma's i64 integers are
     untagged today. the reference project's scheme tags *ADT immediates*, not raw ints (raw ints stay
     full-width; only constructor-immediates carry the LSB tag, distinguished because
     they flow as ADT-typed values not i64). Confirm Talma's type info keeps ADT-immediate
     and raw-i64 paths distinct so the LSB test is only applied where the static type says
     "this is an ADT value" — NOT on raw integers. This is the soundness crux of R1.

2. **Tier R2 — packed u32 header + Size field.** Replace Talma's `[rc:i64][tag:i64]`
   (two 8-byte words) with the reference project's `[rc:u32|type_tag:u32|size:u32][ctor_id:u32]` packed
   header. Carries the **Size field** (the existential-reuse-fallback enabler). RC ops
   read/write the u32 rc (masked); accessors read ctor_id; field offsets shift to match
   the reference project's `[header][ctorid][fields]`. Freeze: self-host, RC instruments green, layout
   matches the reference project's `adt_heap_layout.md` exactly (recipe-transfer conformance).

3. **Tier R3 (optional / maybe-defer) — stack allocation for non-recursive ADTs.** The
   third representation: non-recursive-with-fields ADTs on the stack, no RC. Talma's
   compiler may have few/no such types (most are recursive: Term, Lst, etc.), so this may
   be vacuous-on-self and deferable until a real non-recursive type needs it. Decide at R2
   freeze whether R3 earns its tier or waits.

## What this does to the polymorphism arc (sequencing)

This arc should likely come BEFORE the polymorphism/"last-proof" arc, because: (a) R2's
Size field is the existential-reuse-fallback enabler — the last proof wants it present;
(b) proving the immediate-vs-heap dispatch under RC (R1) is cleaner before generics pile
polymorphic cells on top; (c) it makes the RC recipe transfer 1:1 NOW, while the reference project's
codegen_rc_wiring charter is open. So the revised Talma roadmap:
**value-representation arc (R1→R2[→R3]) → polymorphism/existential arc (on the new layout).**

## Honest scoping notes

- R1 is the hard, load-bearing tier (the immediate-vs-pointer guard ripples through all RC
  machinery + the i64-vs-ADT-immediate distinction is the soundness crux). NOT a quick win
  despite "Nil becomes an immediate" sounding simple.
- This is DE-RISKED design work: the reference project designed the scheme (grounded in 5 reference
  languages), Talma implements + fired-proves it. Talma is NOT inventing a representation;
  it is conforming to a settled one and stress-testing it under RC.
- Memory caveat stays honest: on the REUSE-friendly churn shape, R1+R2 push Talma's peak
  BELOW C (kill the Nil cell + immediates). On non-reuse shapes the heap-cell header is
  still ~the reference project's 16B-metadata (more than C's 0), but that's the price of RC+the size field,
  and it's the SAME as the reference project's — which is the point (conformance, not divergence).
- The user's framing: "a wonderful opportunity for Talma to improve and provide more value"
  — exactly right. This converts Talma from "proved RC on a divergent toy layout" to
  "proved RC on the reference project's real layout, and caught the immediate-vs-heap-under-RC hazards
  first." That is the lab delivering maximal transfer value.
