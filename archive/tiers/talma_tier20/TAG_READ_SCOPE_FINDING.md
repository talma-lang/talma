# R2 mid-build finding — the recursive-cell tag-read move is ~45 hand-written sites, not "R1's machinery"

**Surfaced by building A4 and firing the self-host fixed point, 2026-06-09.** R2.A builds and
self-hosts one generation (A works, emits clifB), but **R2.B segfaults / corrupts its type env**
("name not in type env" on every input). Root-caused below. This changes the cost basis of the
A4 decision materially, so I'm pausing the build and routing it back rather than grinding ~45
edits on my own read.

## Root cause (fired, not guessed)

A4 moves ctor_id to the header (p−4) for **recursive** cells. The recursion discriminator
(`vtTypeIsRecursive`, R1's direct-self-reference test) flags exactly two compiler types as
recursive: **`Term`** (TLet.val : Term) and **`Type`** (FnType.ret : Type) — verified against the
data-decl enumeration.

The §4 scope (audit-ratified) was "re-walk R1's recursive-cell **match-lowering** machinery"
(`immediateTagExpr` + the two borrow recognizers). That set is done and correct. **But it is not
the whole set.** The compiler reads Term/Type tags through **~45 hand-written `(getField x 0)`
tag-reads** — NOT through synthesized accessors or the match lowering. Examples (all fired-broken
under A4):
- `tEq` (:3468–3476): `(getField a 0) == tagPrim/tagDataType/tagFnType` — the type-equality core.
- `tIsLong`/`tIsNoreturn` (:3423/3429): `(getField ty 0) == tagPrim`.
- `tyIsDropTracked` (:4597), `buildDropCall` (:4612): `(getField ty 0) == tagDataType/tagFnType`.
- `paramEscapesFix`/`crwTerm`/transmute detector (:3680, :3990, :4047, :4209, :4409, …):
  `(getField a 0) == tagTVar/tagTLet/tagTCall/…` — the Term-dispatch in every RC/rewrite walker.
- tcExpr/emit (:5320, :6020, :7807, :8098): `(getField cTy 0) == tagFnType`, `(getField callee 0) == tagTFnRef`.

Under A4, Term/Type cells put ctor_id at p−4, so `(getField x 0)` reads **payload slot 0 (the
first field)** instead of the tag. Every one of these mis-dispatches. R2.A still works because its
OWN cells are R1-layout (it was built by the R1 parent); R2.B is the first binary whose cells are
A4-layout AND whose code reads them with `(getField 0)` → systemic corruption. The fixed point
can't close because A emits a B that can't run.

## Why the PROPOSAL/§4 undercounted it (honest)

The §4 framing said "the 13 hand-read CoreType/CallConv sites stay frozen — that's A4's win over
A1." True, but it framed the hand-read-sites problem as *only* the non-recursive types. The
symmetric fact was missed: the **recursive** types (Term, Type) ALSO have hand-written tag-reads,
far more of them (~45 vs 13), and those are exactly the sites A4 *moves*. A4 didn't shrink the
hand-read lockstep set — it swapped the small frozen set (13 non-recursive) for a large moving set
(~45 on the two recursive types). The "match-lowering machinery only" scope was the
synthesized-accessor view; the hand-written Term/Type dispatch is a whole second population the
trace only surfaced at build time. This is the same class of miss as R1's paramEscapesFix finding
(a tag-read-shape dependency in code the scope didn't enumerate), now at larger scale.

## The decision this forces (why I'm routing back, not just editing)

The ~45 edits are mechanical (rewrite each `(getField x 0)` tag-read on a Term/Type to a
ctor_id-read helper `(loadI32 (isub x 4))`), but they touch the type-checker core (`tEq`,
`tyIsDropTracked`) and every RC walker — the highest-stakes frozen surface in the compiler, and
exactly where a wrong edit is a silent mis-dispatch, not a crash. Before I make 45 edits there,
the layout decision deserves reconsideration with this cost visible, because **a cleaner option
just became available that the A1/A2/A3/A4 analysis didn't have:**

- **A4-as-ratified (proceed):** rewrite all ~45 Term/Type hand-read tag sites to the ctor_id-read
  helper. Mechanical but large, in the type-checker core. The win stands (byte-exact 32B recursive
  cells). Risk: 45 hand-edits in `tEq`/RC-walkers; each must be exact.

- **A5 — keep the tag at payload slot 0 for ALL types (recursive included); header carries
  rc/type_tag/size only, ctor_id STAYS a duplicate/authoritative copy at slot 0.** I.e. don't move
  ctor_id off slot 0 at all; widen the header (rc/type_tag/size at p−16..p−4) but leave the
  payload exactly as today (tag at slot 0, fields at slot 1+) for every headered type. Then ALL
  hand-read `(getField x 0)` sites — recursive AND non-recursive — stay frozen (zero tag-read
  edits, R1 machinery included), and the only R2 work is the header widening + the rc-offset move
  (which is done). Cost: NOT byte-exact on ctor_id (it's at slot 0 = payload byte 0 = cell byte
  16, where Fungal has it at cell byte 12); Cons = 16 header + 8 tag + 16 fields = **40B** (same as
  the old A2). This is essentially **A2, re-derived** — and A2's only flaw was "+8B and not
  ctor_id-conformant," which is now weighed against "~45 edits in the type-checker core." With the
  true edit cost visible, A2/A5 looks materially better than when I dismissed it.

The header — rc/type_tag/size, the fields the polymorphism arc consumes — is byte-exact under BOTH
A4 and A5. The whole disagreement is ctor_id's position (header byte 12 vs payload byte 0) and
whether it's worth ~45 type-checker-core edits to save 8 bytes/cell on Term/Type.

## My recommendation (revised, honestly)

**Reconsider A5 (= A2 re-derived).** When I dismissed A2 it was "+8B/cell for no reason"; the
reason is now visible — it saves ~45 exact edits in `tEq`/`tyIsDropTracked`/every RC walker, the
most dangerous frozen surface in the compiler. Byte-exactness on *ctor_id specifically* (8 bytes
on Term/Type cells) is not obviously worth that. The header conformance — which is what the recipe
and the polymorphism arc actually need — is identical either way.

But this reverses a ratified decision on new information, so it's the auditor's/user's call. If
A4 byte-exactness on ctor_id is a hard requirement, I'll do the ~45 edits carefully with a
ctor_id-read helper and lean hard on the freeze instruments. **Build is paused at the fixed-point
failure; the A4 emit work (header widen, fork, closure, prelude) is in place and correct — only
the hand-read tag sites remain, and which way to resolve them is the decision.**

## State of the tree (so nothing is lost)

R2/A4 built so far (all verified by inspection of A's emit, correct under A4): packed header
(`emitTuple`/`emitHeaderStores`, fork on `vtTypeIsRecursive`, 32B tLet confirmed), rc-offset move
(prelude p−16/u32, `tokAt` inline), closure widening (Resolution 1, CLOSURE type_tag), the
match-lowering tag-read move (`immediateTagExpr` → `(loadI32 (isub t 4))`) + recognizers, transmute
field-offset shift, P-emit-vt threading. The ONLY thing making the fixed point fail is the ~45
hand-written Term/Type tag-reads still using `(getField 0)`. Under A5 those revert to "no change"
and the header-widen work stands; under A4 they each get the helper.
