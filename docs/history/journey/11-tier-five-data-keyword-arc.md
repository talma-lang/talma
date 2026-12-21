# Chapter 11. Tier five, the `data` keyword arc, plus tier six

The chain so far has had two shapes of tier: introducer (T1, T3) and dogfood (T2, T4). Each tier was the smallest coherent thing it could be. Each tier added or spread one feature.

T5 is what happens when the smallest coherent thing turns out to be three things stacked. It is the first arc in the chain, and the first time the implementer had to split a tier mid-design because the original framing did not survive contact with the work. T6 is the dogfood that follows. Together they take a single keyword (`data`) and walk it through a rename, a vocabulary migration, a reintroduction in a new role, and a bulk sweep across the compiler.

The shape of the arc is the chapter's substance. The features themselves are smaller than the meta-story.

## What `data` was, and why it had to move

T1's surface had a top-level form `(data <name> <bytes>)` for declaring a static block of bytes at a named address. Talma had no string primitive (DESIGN.md §7.4), and `data` was how the compiler emitted message strings, error prefixes, and the like. The keyword had been there since T0.

Calling that form `data` was misnamed. In every related language the implementer was thinking about, including the reference project, `data` carries the meaning *"a tagged sum-type declaration"* (the ML-family `data Foo = ... | ...` shape). T1's `data` was a static byte block, which is a different thing. Two readings of the keyword could not coexist; the byte-block reading was load-bearing for T1 through T4 but had to step aside for the type-declaration reading to land.

The arc's job, in three sub-tiers and a polish commit:

1. Move `(data ...)` aside. Rename it to `(bytes ...)` so the keyword is free.
2. Re-spell the compiler's source convention to match where the language is going. This part was discovered during the rename audit, not pre-planned, and produced T5b.
3. Reintroduce `(data ...)` in its new role: declaring tagged sum types.
4. Polish the carry-forwards that accumulated.
5. Bulk-dogfood the new form across all the hand-rolled types that should now be declarations. (This is T6.)

Reading the arc top-down, that ordering looks designed. It was not. It was excavated.

## T5a: rename the keyword, even though no language feature is added

T5a is structurally an introducer tier even though it adds no language feature. The reason is that the rename is *not additive*: a T5a binary cannot accept the old keyword, and a T4 binary cannot accept the new one. The two languages are nearly identical but disjoint at exactly one point.

Why this matters for the methodology: every tier from T1 onward has been, until now, a strict superset of the previous tier's accepted language. T5a breaks that pattern, in a small and contained way, and the framing has to be honest. The chapter on tier discipline (Chapter 5) said tiers were diffs, with each tier accepting a strict superset. T5a is the first tier where "strict superset" is not the right description. The accurate version is *each tier's surface evolves under its own rules; usually that evolution is additive, but sometimes a rename is structurally needed and the bridge pattern handles it*.

The bridge pattern: T4 cannot parse T5a's source because `(bytes ...)` is unknown to T4's top-level dispatcher. T5a ships a one-shot bridge in `talma_tier5a/bootstrap/compiler.talma`, which is T4's compiler with two added lines so it accepts both `(data ...)` and `(bytes ...)` at top level. T4.A compiles the bridge; the bridge compiles T5a's real source; from there T5a self-hosts. The bridge runs once. The fixed-point check is on T5a alone: T5a.A compiles its own source and produces the same CLIF as T5a.B (built from T5a.A's output) compiling the same source.

This is the first time the chain has needed a bootstrap bridge after T1's deletion of T0. It will not be the last. T5b and T5c will both need their own bridges, for reasons specific to each. Bridges are bounded, debuggable, and live in the tier directory under `bootstrap/` so the distinction between bridge and tier source is visible.

What T5a does *not* do, and the discipline behind it: leave the `errPrefix` data symbol's content `"tier1: \0"` alone, even though the tier identity has been wrong since T2. Leave the file-header comment saying `talma_tier1`. Leave the unused `errNoInput` declaration in place. These are *carry-forwards*, things that should be cleaned up but are not part of T5a's scope. The arc has explicit policy: tier-identity strings and similar cosmetic carry-forwards are batched into a single polish commit between T5c freeze and T6 work, alongside any other nits surfaced during the arc. T5a, T5b, and T5c all run on inherited tier-identity strings.

The discipline matters because it is small. Cleaning up `errPrefix` would have been three lines of work. Cleaning it up *inside T5a* would have mixed a cosmetic change into a tier whose scope is a keyword rename, and the next time someone wanted to know what T5a actually changed, the cosmetic delta would obscure the actual delta. Polish commits are how the arc keeps each tier's diff legible.

## T5b: when a rename audit turns into a vocabulary migration

T5b is the kebab-case to camelCase migration across `compiler.talma`. It is the largest tier in the arc and the one that surprised its implementer into existence.

What happened, in honest order: T5a's rename involved touching every site that mentioned the old keyword, which meant reading every section of `compiler.talma` carefully. While doing that read, the implementer noticed two things at once:

- The compiler's source convention was kebab-case (`addr-of`, `parse-list-go`, `bi-icmp-eq`). the reference project's surface convention is camelCase (`compileModule`, `buildSymbolTable`). If Talma was going to converge on the reference project-shaped code over time, the kebab-case identifiers would all have to migrate eventually.
- The kebab-to-camelCase migration was best done as its own tier, before T5c introduced the `(data ...)` declaration form. Reason: T5c's variant-name rule (PascalCase initial letter) reads naturally next to camelCase identifiers (`tagTLitInt` against an identifier convention that already handles `cwiIconst`) but does not read naturally next to kebab-case (`tag-tlitint` would be a confused mix of the two regimes, neither correctly kebab nor correctly camel).

The choice that emerged: split the original T5 in two. The keyword rename (T5a) and the convention migration (T5b) are independent enough to each be their own tier under the smallest-coherent-diff rule. Combining them would have been a tier that does *both* things, which is the failure mode the methodology guards against.

The split was a real decision against new conditions, not a smoothing of a pre-known plan. Before T5a started, the plan was "T5: introduce `(data ...)` as type declaration, rename byte-data form first." After T5a's rename audit, the plan was "T5a/b/c: keyword move, convention sweep, type-declaration introduction, in that order, three sub-tiers." The original framing did not survive the work, and the arc is smaller and more legible for the split.

T5b is structurally an introducer tier in the same sense as T5a: the lexer accepts both kebab and camelCase identifiers (it always has, `is-ident-start` matches `[a-zA-Z_]`), but the elaborator dispatches keywords and builtins by string-match against kebab data symbols. So a T5a binary cannot recognize the keyword `getField` in T5b's source; it would treat it as an unknown function. The bridge in `talma_tier5b/bootstrap/compiler.talma` is T5a's compiler with parallel data symbols added for the seventeen multi-segment surface forms that change under the migration (`kw-extern-d-c` next to `kw-extern-d`, holding `"externData\0"` next to `"extern-data\0"`, and so on). The bridge runs once; T5b self-hosts after.

The migration itself is documented in `talma_tier5b/MIGRATION.md`, which records the rules (including roughly thirty hand-overrides for tag-accessor families like `tagTLitInt`) and the rationale for each override. The mechanical rule is simple (hyphen as word boundary, lowercase-first-segment, capitalize-first-letter-of-subsequent-segments); the overrides are where the editorial judgment lives. The rule of thumb that survived: identifiers whose kebab form encoded a structure smaller than a hyphen can express (`tag-tlitint` is really `tag-T-LitInt`, not `tag-tlitint`) get hand-camelized to match the printed-form convention. About thirty identifiers fell under this; the other four hundred or so followed the mechanical rule.

A note on what T5b *does not* migrate. Cranelift IR mnemonics in the `cl-*` constants stay unchanged. Those are external IR text format, consumed by Cranelift's reader, not Talma's surface. The compiler holds two parallel constant tables: `bi-*` for Talma surface names (which migrate to camelCase), and `cl-*` for Cranelift mnemonics (which stay as Cranelift wrote them). The two tables had been visually identical because the surface convention happened to match Cranelift's; T5b breaks that coincidence cleanly. The surface and the IR are now visibly different artifacts in the source.

## T5c: introduce `(data ...)` as a type declaration, with one design audit

T5c is the arc-completing tier and the one that earns the keyword its new meaning. The form:

```talma
(data Token
  (TLParen   (line i64) (col i64))
  (TRParen   (line i64) (col i64))
  ...
  (TInt      (line i64) (col i64) (value i64))
  (TString   (line i64) (col i64) (ptr i64) (len i64))
  (TIdent    (line i64) (col i64) (ptr i64) (len i64))
  (TEof      (line i64) (col i64)))
```

A type declaration with N variants; each variant has zero or more typed fields; the desugarer synthesizes per variant a tag accessor (`tagTLParen`), a constructor (`tLParen`), and per-field accessors (`tLParenLine`, `tLParenCol`, ...). The synthesis is a pure Surface-level rewrite, run between `parseUnit` and `elaborate`. Both elab passes walk the expanded form list with no further changes.

T5c is the first tier in the chain whose design was fully audited before implementation. The PROPOSAL document (`talma_tier5c/PROPOSAL.md`) is in the tier directory and is worth reading for its own sake. The tier discipline previously meant *implement the smallest coherent diff*; T5c's surface form had enough genuine design surface that the implementer wrote a proposal, the auditor walked it, and four findings were folded in before any code landed. The findings are recorded in the proposal under "Audit findings folded in":

- Whether to generate per-field accessors at all, given that they make the dogfood site bigger in source size than the hand-rolled equivalent. The audit's conclusion was *generate them*: per-variant per-field accessors carry variant identity in the name (`tStringPtr` is unambiguously the ptr field of TString), which a future T9+ type-checker can use; the hand-rolled aliased accessors (`tokStrPtr` reads slot 3 of either TString or TIdent) cannot. The dogfood is lossy on source size and wins on information density. The trade-off is documented; the loss is acknowledged.
- Whether `(data Foo (Foo (x noreturn)))` should be a parse error. The audit found that T5b already accepts `(defn foo ((x noreturn)) i64 0)` because `parseCoretype` is reused for parameters and return types, and `noreturn` is legal as a return type. The Rust assembler rejects the resulting CLIF later, so the bug is real and surfaces eventually, just not in Talma. T5c inherits the gap on the `(data ...)` field path. The fix is small (a parameter-type validation step) and is deferred to the polish commit. Out of scope for T5c.
- Where the desugaring runs. The natural-fit alternative was inside `collectHeaderGo`, but that pass and `elaboratePass2` walk the form list independently. Side-channel coupling between them would have been structural complexity. The decision: a pre-pass `expandDataDecls` between `parseUnit` and `elaborate`. One function takes parsed forms in, returns parsed forms out. Literally the "pure Surface-level rewrite" the proposal claimed.
- Two specific call-site rewrites in the lexer's `tokParenLike` shape and the parser's `tokStrPtr`/`tokStrLen` accesses, both verified against T5b source as part of the audit.

What is worth flagging about this audit is not its specific conclusions but its existence. The chain has reached a tier where the cost of getting the design wrong is higher than the cost of writing the design down first. T1, T2, T3, T4 did not need this; their features were small enough that "implement and see" was the cheapest path. T5c's `(data ...)` form has consequences that ripple into T6, T7 (match), T9 (type checking), and onward. The audit cost was paid because skipping it would have meant either a worse design surviving into later tiers, or a rework cycle that the implementer already saw coming.

The dogfood site at T5c is exactly one type: `Token`, with eight variants. The PROPOSAL walks the trade-off: replacing nineteen hand-rolled defns (eight tag accessors, five constructors with the `tokParenLike` indirection, six aliased accessors) with one `(data Token ...)` declaration that synthesizes thirty-seven defns (eight tag accessors, eight constructors with no indirection, twenty-one per-field accessors). The dogfood is *source-shorter* by a handful of lines (the declaration is about thirteen lines; what it replaces was about nineteen) but *expansion-larger*: the synthesized form has more total defns. The PROPOSAL's framing on this is the right pedagogical move: this is the trade. The win is not source size but information density.

## DESIGN.md picks up invariant 7 during T5c

While T5c was being designed, DESIGN.md picked up a new invariant: strong typing as eventual endpoint (T9+), with an option-preservation discipline at every juncture. The commit landed mid-design, between T5b freeze and T5c freeze.

Invariant 7's specific text matters less than its meaning for the arc. Strong typing as endpoint is the formal commitment that the chain is heading somewhere specific: a sound type system, no escape hatches, eventually. Option preservation is the corollary: every tier between here and there should leave open the path to that endpoint, rather than foreclosing it. Decisions that made local sense but precluded the endpoint would be the failure mode.

For T5c specifically, invariant 7 confirmed the choice to generate per-field accessors. The information-density argument was already made on its own merits; invariant 7 made it formal. A T9+ type-checker can use `tStringPtr`'s parameter type unambiguously; the hand-rolled `tokStrPtr` cannot, because it carries no variant identity. Generating per-field accessors at T5c preserves the option of a sound checker at T9+; not generating them would have been a small foreclosure.

The invariant is also worth flagging for what it does *not* do. It does not say what kind of type system. It does not commit to bidirectional checking, or to System F, or to GADTs, or to dependent types. The featureset is discovered or rejected by the ladder, not pre-committed. The endpoint is the property *the type system is sound and has no escape hatches*; the path is open.

## The polish commit

After T5c freeze, before T6 work, one polish commit landed. Its scope was the carry-forward backlog accumulated across T5a, T5b, and T5c, plus two T5c-surfaced limitations newly classified as polish-sized.

What polish covers: the `errPrefix` data symbol's content gets updated from `"tier1: \0"` to the current tier identity. The file-header comment updates. The unused `errNoInput` declaration goes. Error-message text mentioning old kebab surface gets updated. Tooling-side cosmetic items get fixed. The two T5c-surfaced limitations: the `parseOneParam` gap that accepts `noreturn` as a parameter type, and one more carry-forward that the T5c proposal had bumped to polish.

What polish does *not* cover: anything that would change the language T5c accepted. The polish commit does not add features; it only fixes things that should have been fixed and were deferred to keep tier diffs scoped. The commit happens once, between T5c freeze and T6 work, and is named in the README.

This is a piece of the methodology that did not exist before T5. T1, T2, T3, T4 each had cosmetic items that could have been polished; in practice each tier's diff included or excluded them by ad-hoc judgment. T5 made the polish commit explicit because the arc accumulated more carry-forwards than ad-hoc judgment could absorb cleanly. The polish-commit pattern is now available to later tiers when they need it.

## T6: the bulk `(data ...)` dogfood

T6 introduces nothing new. Same shape as T2 and T4: the previous tier added a feature, this tier exercises it across the rest of the codebase.

T6 walks the seven hand-rolled types still in the compiler after T5c's Token dogfood (`Surface` with five variants, `Term` with eleven variants, and the five product-shape types `FnSig`, `FnEntry`, `DataEntry`, `DefnEntry`, `Unit`) and converts each to a `(data ...)` declaration. The desugarer is unchanged from T5c. T5c's binary already accepts the form, so T6 has no bridge.

The interesting bit at T6 is the per-type alias decision. T5c's PROPOSAL explicitly deferred this:

> Aliased accessors are NOT generated. The compiler.talma pattern of having one accessor name reach the same slot across multiple variants (e.g. `sIdentPtr`, `sStrPtr`, `sBytePtr` all read slot 3 because Surface's variants share a layout) is a convention, not a feature of `(data ...)`. The desugaring generates per-variant per-field accessors; if the source wants aliases, those stay hand-written. T6's dogfood will preserve any aliases that earn their keep.

T6 has to make the call per type. The rule that emerged, recorded in T6's commit message: *keep an alias when the slot's meaning is variant-independent (every variant uses that slot for the same conceptual thing); drop it when the slot is shared only by accident of layout.*

Surviving aliases:
- `sTag`/`sLine`/`sCol` on `Surface` (every variant has tag and source position by design).
- `termTag` on `Term` (slot 0 is the tag for every Term).

Dropped aliases:
- `sStrPtr`/`sStrLen` and `sBytePtr`/`sByteLen`, which pretended `SString` and `SByteList` shared a payload abstraction. Variant identity at the call site says otherwise: every read of `sStrPtr` is in a context where the static tag is `SString`, every read of `sBytePtr` where the static tag is `SByteList`. The aliasing was concealing that fact.

The naming collision worth flagging: at one site, the synthesized accessor name `dataEntryIsExtern` collides with an existing hand-written helper that takes `(tbl np nl)` and does a table lookup. The synthesized accessor reads slot 4 of a single entry; the helper looks the entry up first. Different things. The resolution: rename the helper to `isDataExtern` (predicate-shaped, returning the extern-ness of a name in a table). T6 did this in the same commit. It is the kind of thing that surfaces only during a bulk sweep, where the synthesizer's naming convention runs into actual prior art in the source. T6 caught it and resolved it cleanly; the chapter records the collision because *the resolution is a piece of design judgment*, not a mechanical rewrite.

T6 also includes hand-rolled types that *stay* hand-rolled. The internal aggregates `Param`, `caseCell`, and the emit-internal types `pp`, `nameref`, `emitCtx`, `cwriter`, `eenv` were not in T6's enumerated scope. Two reasons: their conversion would manufacture churn for no information win (their fields are not type-relevant in the way variant-bearing types are), and the synthesized per-field accessors would be dead weight (the existing field accesses are already used at exactly one site each). The rule of thumb: convert types where variant identity is load-bearing for future passes; leave product types whose fields are mechanical bookkeeping.

T6 freezes by the standard protocol. The fixed-point check passes, the smoke tests pass, the tier is read-only. No new feature, but a much larger fraction of the compiler's source now comes from declarations rather than from hand-rolled defns.

## What the arc taught the project

Five things came out of T5/T6 that were not in DESIGN.md before, and are now load-bearing for the rest of the chain:

- **A tier can split mid-design.** When the original framing does not survive contact with the work, the right move is to split into sub-tiers (T5a/T5b/T5c) rather than to widen the diff. The arc is the first instance of this pattern; every later arc that splits will follow the same shape.
- **Bootstrap bridges are sometimes necessary.** T5a, T5b, and T5c each needed one. Bridges live in `bootstrap/` under the tier directory, run once, and produce a self-hosting tier from there. The pattern handles non-additive transitions without breaking the chain's overall shape.
- **Polish commits are explicit.** Carry-forwards that should be cleaned up but are not part of any tier's scope go into a single polish commit between arc-completing tiers, named in the README, with a defined scope. The pattern is now available to later tiers.
- **Some tiers earn a written design proposal.** T5c was the first; later tiers (notably T13's closure capture and T14b's TCO-through-variable-callees) follow the same pattern. The proposal is a tier-directory artifact (`PROPOSAL.md`) that records the audit findings, the rejected alternatives, and the resolved decisions before any code lands.
- **DESIGN.md grows during work.** Invariant 7 (strong typing endpoint, option preservation) landed mid-arc. The directional commitment was not part of the original DESIGN.md and is now load-bearing for every later tier. The journey records the moment it landed because the moment is real; pretending the invariant was always there would erase a real decision point.

The next chapter is T7 (`match`) and T8 (`match` bulk dogfood). The introducer-then-dogfood rhythm continues, with one new wrinkle: `match` is the first surface feature whose introducer is *not* small. Pattern matching has consequences across the IR that destructuring did not, and the T7 design audit is correspondingly thicker.
