# P1 proposal — generics introducer, part A: generic `data` + forms-level mono

Staged for substrate audit. **Nothing is built until the audit clears this.**
Parent: `tier23-frozen` @ f088713. Builds on `talma_tier23/src/compiler.talma`
(9031 LOC). Arc context: `talma_p1/ARC-PROPOSAL.md` (cleared 2026-06-11);
Probe-0 GREEN and audit-re-fired (`PROBE0_HEADER_CONSUMER_FINDING.md`).

## 0. The claim, and where the P1a/P1b line is drawn

**P1a (this tier): generic `data`.** Type parameters on data declarations
(`(data (Lst A) (Nil) (Cons (h A) (t (Lst A))))`), explicit type arguments at
every use site (annotations, constructor calls, pattern heads — the I1
discipline, ratified), and a **forms-level monomorphization pass** (`monoForms`)
that discovers every instantiation, mints specialized concrete declarations
under `$`-mangled nominal names, rewrites all use sites, and drops the
templates — so every pass downstream of `parseUnit` sees only the concrete
nominal forms it sees today.

**P1b (next): generic `defn`.** Template functions, call-site type arguments,
whole-defn specialization, the cross-defn instantiation fixpoint, and the
polymorphic-recursion-on-defns rejection. Sketched in §6; its PROPOSAL stages
after P1a freezes.

**The line, argued from substrate (the audit asked me to draw it):** the two
halves have disjoint discovery problems and disjoint failure modes. P1a's
instantiations are all syntactically present in annotations/ctor-calls/patterns
(no call-graph reasoning); its hazard surface is the synthesis/vt/RC machinery
under minted names — exactly the §1.6/coherence-set risk the freeze fixtures
pin. P1b's discovery is call-graph-transitive (the fixpoint, the
mono-minted-instantiations obligation in full) and its hazard is template-body
substitution interacting with the name-keyed RC passes. Landing P1a first
exercises 100% of the representation-level risk with 0% of the
body-substitution risk — the T10b/T11 precondition-split shape. P1a is also
self-sufficiently testable (two-instantiation programs with hand-written
per-instantiation functions).

**One feature** ([[feedback-feature-not-mechanism]]): "generic data
declarations exist and lower to today's concrete machinery." The mono pass,
the mangling, and the use-site rewriting are one feature's mechanism, not
three features.

---

## 1. Substrate findings (verified against source 2026-06-11)

### 1a. The `$` separator needs a one-line assembler extension — spiked, verified end-to-end, reverted

The ratified separator condition (un-mintable by the user lexer: `$` is
outside `isIdentStart`/`isIdentChar`, :1076/:1081) has a second leg the
arc-shape audit didn't have: the **assembler's** CLIF ident class
(`assembler/src/main.rs:361-363`, `is_ident_char`) is
`[a-zA-Z0-9_-]` — **exactly the user lexer's class**. Fired: a
`helper`→`helper$Long` rename in a known-good .clif fails to assemble
("expected function signature"). Candidate alternates `. : ' @ #` all
rejected too. **No character is both un-user-lexable and assemblable today.**

Two ways out:

- **(recommended, spiked green) extend the assembler ident class by `$`** —
  one line (`|| c == '$'`). Fired end-to-end 2026-06-11: `helper$Long`
  assembles, links (ELF symbol `helper$Long` — `$` is legal in ELF), runs
  (exit 5); the tier23 frozen seed builds and its self-emit is
  **byte-identical** under the extended assembler (additive change, no
  existing CLIF reparses differently). The spike is REVERTED in the working
  tree; it ships as P1a's first commit if cleared. This is a **toolchain
  change, flagged explicitly for the audit**: the assembler is host-side
  bootstrap tooling (in the implementer's lane per the handover), and the
  extension is additive-only, but it changes what every tier's build accepts.
- **(rejected) a lexable separator with a reservation rule** (e.g. `__`):
  collision prevention would depend on a new user-source restriction instead
  of impossibility-by-construction, and the existing synth names
  (`talmaDrop<T>`, `__closure`) show lexable-name minting is precisely the
  pre-existing exposure the audit wanted to improve on.

### 1b. The parser machinery FORCES the forms-level design

`expandDataDecl` (:1885-1899) `expectIdent`s the name position and
`collectHeaderGo` (:2627-2639) lexDies on any top-level form head that isn't
extern/externdata/bytes/defn. A generic template (`(data (Lst A) …)` — SList
in name position) is **unrepresentable downstream of the forms level**: it
cannot reach expandDataDecls or elaborate at all. So "forms-level data-mono,
accepted candidate-first" (ARC-PROPOSAL §3.2) is not just the cheaper
candidate — for P1a it is substrate-forced. The pipeline insertion is ONE
site, `main` :9018:

```
(let (forms0 vt) (expandDataDecls (monoForms (parseUnit toks))))
```

`monoForms` consumes templates, emits concrete forms; everything from
expandDataDecls on — walker synthesis, elaborate, unroll, RC, typeCheck,
emit — is **byte-untouched**. P1a's compiler diff is `monoForms` + that one
insertion (+ the assembler line).

### 1c. Minted names are valid everywhere they flow

- `isPascal` (:1771) checks only the FIRST byte → `Lst$i64`, `Cons$i64` pass
  the data-name and variant-name checks (:1889, :1834).
- `isHeapTypeName` (:1530) is not-one-of-five-prims → minted names classify
  heap automatically (sites 8/9/10 of the ARC-PROPOSAL coherence set).
- Name-concat machinery exists and is precedented: `synthDropName` (:1508)
  already builds `"talmaDrop"+T` via `bufPushCstr`/`bufPushBytes`;
  `synthCtorName`/`synthAccessorName` (:1517/:1540) lowercase/uppercase
  first bytes. `monoForms` mints with the same buf tools.
- Emit passes name bytes through opaquely (cwCstr/cwDec); only the assembler
  lexes them (§1a).

### 1d. Constructor-name collision forces variant renaming — and that decides the use-site surface

`synthCtorName` mints the ctor defn as lowercase-first(variant): two
instantiations of `Lst` would BOTH mint `cons`/`nil` into the flat fn-table —
a hard collision. So specialization renames **variants** per instantiation
(`Cons$i64`, `Nil$i64`), which cascades:

- ctor defns mint as `cons$i64`/`nil$i64` (synthCtorName of the renamed
  variant) — unique;
- accessors mint as `cons$i64T` etc. (synthAccessorName) — unique;
- walkers mint as `talmaDropLst$i64` — unique, and resolvable per
  instantiation (each instantiation gets its own drop chain with the
  SUBSTITUTED field types — `Cons$i64`'s `h` field is `i64` → not in the
  drop chain; a `(Lst Box)`'s `h` field is `Box` → `talmaDropBox` in the
  chain. The per-instantiation walker is exactly what mono is FOR);
- **user source must disambiguate ctor calls and patterns** — bare `(cons …)`
  cannot resolve when two instantiations exist, and the user CANNOT write the
  mangled name (`$` un-lexable — by design). Hence the I1 rule generalizes:
  every reference to a generic type's machinery carries leading type
  arguments, which `monoForms` consumes and erases:
  - ctor call: `(cons i64 h t)` → `(cons$i64 h t)`; `(nil i64)` → `(nil$i64)`
  - pattern head: `((Cons i64 h t) body)` → `((Cons$i64 h t) body)`
  - annotation: `(t (Lst i64))` → `(t Lst$i64)`
  The type-arg count K is known from the template, so "first K items are type
  exprs" is deterministic — no parse ambiguity, no new parser syntax (forms
  are generic S-exprs until elaborate).

**Coherence by construction (the §1.6 obligation):** `dataDeclIsRecursive`
(def :1589, threaded :1895) runs on the MINTED decl, whose recursive field
was substituted to the minted name (`(t (Lst A))` at A=i64 → `(t Lst$i64)` in
decl `Lst$i64`) → recursive ✓ nullary ✓ → `Nil$i64` is an immediate;
`typeHasImmediateVariant` (:3958) reads the same substituted names from the
vt → agrees. Both levels see one substitution, performed once, at the forms
level. The freeze fixture (§5-F2) pins it anyway — coherence-by-construction
is the argument, the fired fixture is the gate.

### 1e. The annotation-position enumeration (recognizer-mirror rule applied)

Every Surface position where a type expression can appear — the positions
`monoForms`' scan must cover (this is the PROPOSAL's load-bearing
enumeration):

1. defn param types — `((xs (Lst i64)))` (parseOneParam :2487 consumes the
   post-mono ident)
2. defn return type
3. data field types (template and concrete decls)
4. `FnType` annotation forms (:2373 — param-type list + ret, RECURSIVE: a
   generic-applied type can sit inside `(FnType ((Lst i64)) i64)`; the scan
   recurses exactly as parseFnTypeForm does)
5. lambda `fn` / `fn-rec` param + return annotations (same shape as defn
   params — the lambda forms are expression-position, so the scan walks defn
   BODIES too, not just headers)
6. extern param/return types (degenerate today — prims/ptr — but the scan
   covers the position rather than assuming)
7. ctor-call leading type args (§1d)
8. pattern-head leading type args (§1d; the scan's match-form grammar must
   mirror `elabMatch`'s arm shape EXACTLY — scrutinee at item 1, arms from
   item 2, each arm `(pattern body)`, default head `_`, :3123-3151)

**Mirror hunt (the standing rule, applied):** downstream readers of these
positions — parseTypeIdent (:2351), parseFnTypeForm (:2373), parseOneParam
(:2487), elabMatchArms — see only post-mono concrete idents, unchanged. The
vt-derived recognizers (`isImmediateTagExpr`/`scrIsTagReadOnly`,
`accessorSlotInVariant` :4967, `synthVariantDropChain` :2005, accessor synth
:1743) re-derive their facts from the SPECIALIZED vt and the SUBSTITUTED
bodies — one source of names, so the coherence sets move together. The one
NEW recognizer-mirror pair P1a itself creates: `monoForms`' match-form
grammar mirrors `elabMatch`'s (position 8) — if elabMatch's arm shape ever
changes, the scan must move with it; recorded here as the pair to re-check.

### 1f. Mangling is injective given fixed arities

`Lst$i64`, `Pair$Lst$i64$i64` — flat `$`-join. Decodable left-to-right
because every template's type-param arity is fixed and known (Lst takes 1,
Pair takes 2), so the flat form parses unambiguously (prefix-decodable) —
two distinct instantiations cannot collide. Nested applied args
(`(Lst (Lst i64))` → `Lst$Lst$i64`) are allowed; they cost only recursion in
the substituter and are covered by the fixpoint (§2).

### 1g. Tag determinism

`vtTypeTag` ordinals follow vt order = specialized-decl mint order.
`monoForms` mints in DISCOVERY ORDER over a deterministic scan (forms in
file order, positions in form order, fixpoint rounds in queue order), so
tags are stable across re-emit. Probe-0 fired the baseline semantics
(100/101/102 by first occurrence); §5-F3 gates it on minted types.

### 1h. The dogfood finding (named honestly, the T12-anticipated case)

The compiler's own source is an i64-monoculture: every container is a raw
headerless tuple (listNew/bufNew/tEnv cons-cells), no `(data ...)` type is a
specialization of a generic shape, and converting one would change RC
tracking semantics inside the introducer tier. **There is no honest
compiler-source dogfood site for P1a.** Consequence: `monoForms` is a no-op
on self-compile, the fixed point is R1-shaped BLIND to the feature, and the
freeze is carried by external fixtures + the gate-too-loose backstop — the
R1/T23 precedent, named per §5.1 tradition rather than smuggled. (P1b's
substrate audit re-asks the dogfood question for generic defns; if the
answer is again no-honest-site, that is again a finding, not a failure.)

---

## 2. The mechanism — `monoForms` (Surface → Surface)

Single pass family, inserted at :9018 (§1b):

1. **Collect templates.** A `(data …)` whose name position is an SList is a
   template: `(data (Lst A) (Nil) (Cons (h A) (t (Lst A))))` — params are the
   idents after the type name; param names must be single uppercase-start
   idents distinct from known type names. Templates are removed from the
   output forms.
2. **Scan + rewrite concrete forms** over the §1e positions. An applied type
   `(Lst i64)` in an annotation → record the instantiation, rewrite the
   annotation to the mangled ident `Lst$i64`. A ctor call/pattern head naming
   a template's variant → consume its K leading type args, record, rewrite to
   the mangled ctor/variant name. A bare reference to a template's name or
   variants without type args → lexDie (explicitness is the I1 contract; the
   error names the template and its arity).
3. **Mint.** For each newly recorded instantiation, substitute the template:
   every occurrence of a type-param ident in a TYPE POSITION of the template
   body is replaced by the (already-mangled-if-applied) concrete type expr;
   the decl name and every variant name get the `$`-suffix. Push the minted
   concrete `(data Lst$i64 (Nil$i64) (Cons$i64 (h i64) (t Lst$i64)))` onto
   the output forms (deterministic order, §1g).
4. **Fixpoint over minted forms** (the audit's obligation, P1a-scale): a
   minted decl's substituted field types can themselves be applied types
   written nowhere in user source — `(data (Pair A) (P2 (x A) (y (Lst A))))`
   at `A=i64` mints `(y (Lst i64))` → mints `Lst$i64`. The scan re-runs over
   minted forms until no new instantiation appears.
5. **Termination guard.** Polymorphic-recursive DATA
   (`(data (Inf A) (I (x (Inf (Lst A)))))`) makes the fixpoint diverge —
   each round mints a deeper instantiation. Guard: a hard cap on type-expr
   nesting depth (mangled-name `$`-segment count, e.g. 16); exceeding it is
   a compile-time error naming the offending template ("polymorphic recursion
   in data parameters not supported — deferred"). Gated CAGED (§5-F6): the
   error must fire, never an OOM/hang (the A4-trap lesson — non-termination
   is diagnosed by reading + cages, and never shipped where a fixture can
   reach it).
6. Output: all-concrete forms; templates gone; downstream byte-untouched.

Diff estimate: ~350-450 LOC, all in one new section of compiler.talma plus
the one-line main insertion (soft bound, informational).

---

## 3. What P1a does NOT touch (the byte-untouched claim, falsifiable)

expandDataDecls, appendDropWalkers, elaborate, unrollDefns,
captureRewriteDefns (all RC), liftLambdas, typeCheck, emitProgram: **zero
edits.** The freeze diff against tier23-frozen must show changes only in (a)
the new monoForms section, (b) the :9018 insertion, (c) `assembler/src/main.rs`
is_ident_char. Any edit outside those three is scope creep the audit should
bounce.

---

## 4. RC / value-representation obligations

- **The §1.6 coherence fixture** (audit-added freeze gate): a
  `(data (Lst A) …)` instantiated at `i64`; assert `(nil i64)` lowers to the
  immediate 1 (zero-alloc under the interposer) AND the divergence backstop:
  under the segfault-catcher, an induced immediate-deref faults at exactly
  `0xfffffffffffffff9` (the 21d address-assert pattern) — pinning that ctor
  synthesis and match lowering agree about `Nil$i64`'s representation.
- **vtTypeTag ordinal-stability gate** (audit condition 2): minted types'
  tags asserted at runtime Probe-0-style (`(loadI32 (isub p 12))` against the
  expected ordinals), and stable across the fixed-point re-emit (same fixture
  compiled by A and B → identical clif, subsumed by the chain).
- **Per-instantiation walkers**: a `(Lst Box)` fixture must show
  `talmaDropLst$Box`'s chain dropping the `Box` head field (heap) while
  `talmaDropLst$i64`'s chain skips its `i64` head — the substituted-field
  drop-chain divergence that IS the point of per-instantiation specialization.
  Fired flat under the interposer (churn shape, MFL exact).
- The T15 single-gate invariant is untouched: minted types are ordinary
  DataTypes; inc and drop join via the existing gate.

---

## 5. Freeze bar (§4.2 — measured, fired, full-suite)

Standard chain from the **parent baseline** (`tier23-frozen` seed, never a
cached/working-tree seed), full inherited gate suite (the T23 check-step
gates repurposed as regression guards), watched to completion. Plus:

- **F0 (assembler extension regression):** tier23 frozen seed builds under
  the extended assembler and its self-emit is byte-identical (spiked green
  2026-06-11; becomes a standing gate).
- **F1 (two-instantiation feature fixture):** `(Lst i64)` + `(Lst Box)` live
  in one program — ctors, matches, per-instantiation accessors, RC churn
  flat (MFL exact counts), walkers divergence per §4.
- **F2 (§1.6 coherence / Nil-immediate fixture)** with the 21d UAF
  address-assert divergence backstop, per §4.
- **F3 (vtTypeTag ordinal gate)** per §4.
- **F4 (hand-mono equivalence):** the F1 fixture's hand-monomorphized twin
  (same shapes, lexable names) compiles to a .clif that is byte-identical to
  the generic fixture's .clif after name normalization (sed the mangled
  names to the twin's names in both) — the "mono output == what you would
  have written by hand" claim, byte-checked.
- **F5 (mono-minted-instantiation fixture):** a nested-applied template
  (`Pair`-shaped, §2.4) whose instantiation mints a decl written nowhere in
  user source; assert the minted type exists, is RC-sound (churn flat), and
  its tag is stable.
- **F6 (termination guard, fire-on-fault, CAGED):** the polymorphic-recursive
  data fixture must produce the named compile-time error under a hard
  `ulimit -v` cage — exit with the error, no hang, no OOM.
- **F7 (explicitness errors):** bare un-type-arg'd ctor call / pattern /
  annotation on a template → the named lexDie, not silence or misparse.
- **Fixed point:** expected blind (§1h) — clif_A == clif_B is the
  gate-too-loose backstop, named as such; the freeze is carried by F1-F7.

---

## 6. P1b sketch (not this tier; its PROPOSAL stages after P1a freezes)

Generic `defn` templates (`(defn (mapIncL A) ((xs (Lst A))) (Lst A) body)` —
SList name position, symmetric with data), call-site leading type args
(`(mapIncL i64 xs)`), whole-defn specialization (closed-scope duplication —
the no-counter hazard does NOT bite, ARC-PROPOSAL §3.3), the cross-defn
transitive fixpoint (a specialized body's calls mint further defn AND data
instantiations — the full mono-minted obligation), polymorphic-recursion-on-
defns rejection (same depth-cap shape as §2.5), and the first
mono-output-meets-GATE-A fixture (does the transmute fire on a specialized
`mapId$i64` — the pre-P4 signal). P1b's substrate audit re-asks the dogfood
question (§1h).

---

## 7. Scope boundaries

- **No type inference** (I2, deferred-not-precluded, ratified).
- **No generic defns** (P1b), **no GADT/existential anything** (P2+), no
  constraints/variance/HKTs (off-arc).
- **No bare-type-param fields restriction yet**: P1a templates may use `A`
  bare in field positions (`(h A)`) — that is GENERIC bare (mono resolves
  it), distinct from EXISTENTIAL bare (Grade-2, P2's surface rejection).
  The distinction is §1.5 of the ARC-PROPOSAL; P1a is all-Grade-0 (no hidden
  types exist).
- **Templates are dropped, not checked**: an uninstantiated template gets no
  validation beyond the scan's structural needs (Fungal-conformant: templates
  aren't codegen'd; deeper template checking arrives with I2-era inference).
  Named as a limitation, not a bug.
- Multi-param templates allowed (`(data (Pair A B) …)` — arity from the
  param list); higher-kinded params (a param applied to args inside the
  template) are NOT (lexDie, off-arc).

## 8. Firm vs extrapolated

**Firm (verified/fired):** the assembler rejection of `$` and the green
spike (§1a); the parser's structural rejection of template forms (§1b);
isPascal/isHeapTypeName/buf-machinery behavior on minted names (§1c); the
ctor-name collision (§1d, from synthCtorName's mechanism); the annotation
positions (§1e, from the cited parse/elab sites); Probe-0's tag baseline
(§1g).

**Extrapolated (the audit should push here):** that the §1e enumeration is
CLOSED (the recognizer-mirror rule was applied, but this is exactly the
enumeration class that has missed a mirror three arcs running); that
substitution-in-type-positions-only is the complete substitution obligation
for data templates (no term-position type-param occurrence exists in a data
decl — believed structural, worth an adversarial read); that discovery-order
minting is deterministic under the fixpoint (queue discipline, §1g/§2.4);
the LOC estimate.
