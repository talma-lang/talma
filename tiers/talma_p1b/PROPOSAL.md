# P1b proposal — generics introducer, part B: generic `defn`

Staged for substrate audit. **Nothing is built until the audit clears this.**
Parent: `tier-p1a-frozen` @ 5ce50a5. Builds on `talma_p1a/src/compiler.talma`
(9686 LOC). Arc context: `talma_p1/ARC-PROPOSAL.md` (cleared 2026-06-11) and
`talma_p1/PROPOSAL.md` §6 (the P1b sketch). P1a froze the data half; P1b is the
defn half, the second and final tier of the generics introducer.

## 0. The claim, and what P1b adds over P1a

**P1b: generic `defn`.** Type parameters on function declarations
(`(defn (mapIncL A) ((xs (Lst A))) (Lst A) body)` — SList name position,
symmetric with P1a's generic data), explicit type arguments at every call site
(`(mapIncL i64 xs)` — the I1 discipline, generalized from P1a with the same
exact-K-trailing-count rule P1a's findings forced), and **whole-defn
specialization** inside the existing `monoForms` pass: each call-site
instantiation mints a concrete `mapIncL$i64` defn by substituting the type
params through the whole defn (header + body), rewrites the call site to the
mangled name, and drops the template. Everything downstream of `monoForms`
(collectHeader, elaborate, RC, typeCheck, emit) sees only concrete nominal
defns, exactly as it sees only concrete data today.

**One feature** ([[feedback-feature-not-mechanism]]): "generic function
declarations exist and lower to today's concrete machinery." The defn-template
collection, the specialization, the call-site rewrite, and the cross-defn
fixpoint extension are one feature's mechanism.

**The genuinely new thing over P1a — discovery is call-graph transitive, not
syntactically local.** P1a's instantiations were all present in
annotations/ctor-calls/patterns: a single scan over the source forms found them
all, and the only fixpoint was re-scanning minted DATA decls (whose substituted
field types could name further data instantiations). P1b breaks that locality:
a specialized defn BODY contains calls, and those calls — once the body is
substituted — name further instantiations of both defns AND data types that
appear nowhere in the original source. So the `monoForms` fixpoint must now
drain a **cross-defn worklist**: minting `mapIncL$i64` enqueues whatever
`mapIncL$i64`'s substituted body calls. This is the full
mono-minted-instantiation obligation the ARC-PROPOSAL flagged. §2.3 and §2.4
owe the discovery mechanism, its termination, and its determinism.

---

## 1. Substrate findings (verified against source 2026-06-12)

### 1a. The parser FORCES the forms-level design, identically to P1a

`collectDefnSig` (:2609) `expectIdent`s the defn name position (:2612), and
`collectHeaderGo` (:2633-2646) lexDies on any top-level head that isn't
extern/externData/bytes/defn. A generic template
(`(defn (mapIncL A) …)` — SList in name position) is **unrepresentable
downstream of the forms level**: `collectDefnSig`'s `expectIdent` rejects the
SList name before any signature is built, and `elabDefnBody` (:3329) does the
same `expectIdent`. So, exactly as P1a's data templates were forms-forced, P1b's
defn templates must be consumed inside `monoForms` (which runs before
`expandDataDecls`, hence before `collectHeader`/`elaborate`). **No new pipeline
insertion is needed** — `monoForms` is already at the pipeline head (`:9673`,
the P1a `(expandDataDecls (monoForms (parseUnit toks)))`). P1b's compiler diff
is entirely additive WITHIN the `monoForms` section.

### 1b. `monoForms`' `rwNode` walk ALREADY descends defn bodies

P1a's `rwNode`/`rwList`/`rwChildren` is a uniform Surface→Surface walk over every
form. A `(defn …)` form is not a template/ctor/match head, so it falls to
`rwChildren` (`rwList`'s default arm, :9216), which recurses into every child —
including the param list, return type, and body. This is HOW P1a rewrote
`(cons i64 n acc)` ctor calls sitting inside `buildI`'s body (F1, fired). So
P1b's call-site discovery (`(mapIncL i64 xs)` in a body) rides on traversal that
already exists; the new work is one more SList-head case in `rwList` (recognise
a generic-defn-template call) plus the defn-specialization mint.

### 1c. Whole-defn specialization does NOT trip the no-fresh-name-counter hazard — verified against `crwDefns`

The constraint that shaped T23 ([[reference-name-minting-no-counter]]: names
mint from (line,col); the RC passes are name-keyed; binder-DUPLICATING transforms
within ONE body conflate the name-keyed counts) does **not** bite whole-defn
specialization, and this is checkable against current source, not just cited:

`crwDefns` (:4619-4623) iterates the program's defns and processes **each defn's
body independently** — `crwTerm` (:4635) runs over `(defnEntryBody de)` with an
`env` freshly seeded from THAT defn's params (:4626), and the borrow env
(:4630), `countVarUses`, `paramEscapesFix`, `paramDropOwned` (:4641) all operate
within that single body. So two specialized defns `mapIncL$i64` and
`mapIncL$Box` — separate `DefnEntry`s, each carrying the SAME internal binder
names (the source body's (line,col)-derived names, copied verbatim) — are
processed in SEPARATE iterations with SEPARATE envs. The shared binder names
NEVER meet in one name-keyed pass. The conflation T23 fought was two copies of a
binder in ONE body; whole-defn specialization makes N copies across N bodies,
which is exactly what the per-defn iteration is built to handle. **This is the
substrate argument FOR whole-defn duplication and AGAINST any inline-style defn
specialization.** Fresh names are DEFN names only, deterministically minted from
`name + type-arg mangle` (the P1a `mangleName` machinery, reused) — no
alpha-renaming, no counter.

### 1d. Call sites are recognised by head name, the same dispatch P1a uses

A call `(mapIncL i64 xs)` is, at the forms level, an SList whose head is the
SIdent `mapIncL`. P1a's `rwList` already dispatches on whether the head names a
template (data) / a template ctor / a template variant. P1b adds one arm: head
names a generic-DEFN template → consume K leading type args, record the defn
instantiation, rewrite the head to `mapIncL$i64`, rewrite the value args
generically. The K-trailing-count discipline is P1a's exact rule (the finding-1
fix): a generic-defn call must carry exactly `K + A` trailing items (K type args
+ A value args, A = the template's parameter count); wrong count → the named
explicitness lexDie. This reuses `templateArity`-shaped logic over the defn
template's param list.

### 1e. The minted-defn shape is collectDefnSig-legal by construction

A minted `(defn mapIncL$i64 ((xs Lst$i64)) Lst$i64 <subst-body>)` has: an SIdent
name (`isPascal`/`expectIdent`-clean — `mapIncL$i64` first byte is lowercase,
which `collectDefnSig` accepts, defn names are not Pascal-constrained); concrete
param types (substituted, then P1a-mangled if applied); a concrete return type;
and a body that is the template body with type params substituted in
annotation positions and call/ctor/pattern heads. Every minted name flows
through emit opaquely (the P1a finding — only the `$`-extended assembler lexes
them). So the minted defn is byte-identical in KIND to a hand-written
monomorphic defn — the F4-equivalence claim generalizes to defns (§5-F4b).

### 1f. The dogfood question, re-asked (the §1h tradition) — likely no-site again, to be verified at build

P1a found the compiler's own source is an i64-monoculture with no generic DATA
type. P1b re-asks for generic DEFNS. Surveyed at proposal time: the compiler's
containers (`listGet`/`listPush` :1003/:1008, `bufPush`, `vtFind`, `fnFind`) are
all **raw i64-keyed** — they store/return untyped `i64` slots, never a type
parameter. Converting `listGet` to a generic `(listGet A)` would change nothing:
the slots are already i64-erased, so the only instantiation would be
`listGet$i64`, byte-identical to today's `listGet`. There is no honest
compiler-source dogfood site for generic defns either. **Consequence (named per
§5.1 tradition, not papered over):** `monoForms`' defn arm is a no-op on
self-compile, the fixed point is R1-shaped BLIND to the feature, and the freeze
is carried by external fixtures + the gate-too-loose backstop — the same basis
P1a/R1/T23 froze on. This is a finding to STATE, and the build must re-verify it
(a generic defn over the compiler's containers is *more plausible* than a
generic data type was, so the survey is owed a confirming read at build time,
not assumed).

---

## 2. The mechanism — extending `monoForms`

The pass family is P1a's, extended. The insertion point, the `rwNode` walk, the
mangling (`mangleName`/`mangleCtor`), the depth guard, and the data-template
collection are all reused unchanged. P1b adds:

### 2.1 Defn-template collection

A new pass alongside `collectTemplates`: walk the source forms; a `(defn …)`
whose name position (item 1) is an SList is a defn template. Extract the name
(item 0 of the SList) and the type params (the trailing idents, each
uppercase-start, the P1a `errMonoTplParam` rule). Keep the whole defn form
(params, ret, body) verbatim for later substitution. Defn templates are removed
from the output forms (like data templates).

A defn-template entry: `(name-ptr, name-len, params-list, paramForm, retForm,
bodyForm, arity)` — the params-list is the type-parameter names (for
substitution lookup); paramForm/retForm/bodyForm are the verbatim Surface
sub-trees to substitute and re-emit.

### 2.2 Call-site recognition and rewrite (the new `rwList` arm)

In `rwList`'s head dispatch, after the data-template / ctor / variant cases, add:
head SIdent names a generic-defn template → `rwGenericCall`. It checks the
exact trailing count (`K + A`, §1d), consumes the K leading type-arg Surface
nodes (rewriting each via the existing `rwTypeArg`, which records any nested
data instantiations and mangles applied types), records the defn instantiation
(mangled name `mapIncL$i64`, the template, the concrete targs), rewrites the
call head to the mangled SIdent, and rewrites the value args generically. Wrong
count → `errMonoBareRef` (the explicitness contract). A bare `mapIncL` reference
(no call, e.g. as a value) → the same lexDie (generic defns are not first-class
values in P1b — taking a generic function's address is off-arc; named in §7).

### 2.3 Defn instantiation discovery from specialized bodies (the cross-defn worklist)

This is the new fixpoint obligation. P1a's `fixpointMint` drained a worklist of
DATA instantiations, minting each by substituting a data template and re-scanning
the minted decl (so substituted field types recorded further DATA insts). P1b
GENERALIZES the worklist to hold BOTH data and defn instantiations:

- Minting a defn instantiation `mapIncL$i64` = substitute the template's params
  through paramForm/retForm/bodyForm (the P1a `substType` for type positions;
  the body additionally has its call/ctor/pattern heads rewritten by the same
  `rwNode` walk), producing a concrete defn form.
- **Crucially, the minted body is then `rwNode`'d** (exactly as P1a `rwNode`s a
  minted data decl). This is what discovers the transitive instantiations: the
  substituted body `(cons i64 (f h) (mapIncL i64 t))` names `cons$i64` (a data
  inst) AND `mapIncL$i64` (a defn inst, the self-recursive call) — both get
  recorded onto the SAME worklist by the same `rwNode` machinery that handles
  source forms. A call to a DIFFERENT generic defn `(helper i64 x)` in the body
  records `helper$i64`. The worklist drains until no new instantiation (data or
  defn) appears.

So discovery is not a separate call-graph analysis — it falls out of re-running
the existing forms-level scan over each minted body. The "call graph" is
traversed implicitly: minting a defn enqueues its callees because `rwNode` sees
their call sites in the substituted body. **No type-aware / post-elaborate
analysis is needed** — this stays a pure forms-level Surface→Surface pass, the
P1a architecture.

### 2.4 Termination and determinism

- **Termination.** Two divergence sources, both guarded:
  1. Polymorphic recursion on defn type params — `(defn (loop A) … (loop (Lst
     A) …))` mints `loop$i64` → `loop$Lst$i64` → `loop$Lst$Lst$i64` …, each
     round a deeper type. Guarded by the SAME depth cap P1a uses (`recordInst`'s
     16-`$`-segment limit, applied to the minted defn name) → `errMonoDepth`,
     CAGED (the A4-trap lesson; F6b fires it). Polymorphic recursion on defns is
     thus REJECTED, exactly as polymorphic-recursive data is.
  2. Mutual generic recursion at a fixed type (`f$i64` calls `g$i64` calls
     `f$i64`) does NOT diverge — the worklist DEDUPS by mangled name
     (`instKnown`, P1a's mechanism), so `f$i64` is minted once; the second
     discovery of `f$i64` is a no-op. This is finite because the set of (defn ×
     concrete-type-tuple) pairs reachable at bounded type depth is finite.
- **Determinism.** The worklist drains in discovery order over a deterministic
  scan (source forms in file order, then minted forms in mint order, positions
  in form order) — the P1a §1g property, unchanged. vt/fn-table ordinals follow
  mint order, so tags and signatures are stable across re-emit. The data
  instantiations P1b's defn bodies discover are minted into the SAME data
  worklist, so data tag ordinals remain deterministic (F3-shaped gate, §5).

### 2.5 Output

All-concrete forms: defn templates gone, data templates gone, every minted defn
and data decl present under mangled names, every call/annotation/ctor/pattern
rewritten. Downstream byte-untouched.

Diff estimate: ~250-350 LOC, all additive within the `monoForms` section (the
defn-template collector, the `rwGenericCall` arm, the defn-mint + body-rescan,
the worklist generalization). Soft bound, informational.

---

## 3. What P1b does NOT touch (the byte-untouched claim, falsifiable)

collectHeader/collectDefnSig, expandDataDecls, appendDropWalkers, elaborate,
unrollDefns, captureRewriteDefns (all RC), liftLambdas, typeCheck, emitProgram:
**zero edits.** The assembler is already `$`-extended (P1a's committed change) —
**P1b needs no toolchain change** (minted defn names use the same `$` separator,
already accepted). The freeze diff against `tier-p1a-frozen` must show changes
only WITHIN the `monoForms` section (the defn-template collector, the new
`rwList` arm, the defn-mint path, the worklist generalization) plus possibly a
few new `(bytes errMono*)` decls if a new diagnostic is needed (additive, the
P1a precedent — flagged the way P1a flagged its error decls). Any edit to a pass
P1a left untouched, or to the pipeline insertion, is scope creep the audit should
bounce. **If P1b discovers it must touch a downstream pass, that is a finding to
flag with its reason, the way P1a flagged the assembler change — not a silent
edit.**

---

## 4. RC / value-representation obligations

- **Specialized defns are ordinary defns.** A minted `mapIncL$i64` is processed
  by the RC machinery identically to a hand-written monomorphic defn (§1c). The
  T15 single-gate invariant is untouched: the minted defn's params/locals are
  ordinary DataType/prim-typed; inc and drop join via the existing
  `tyIsDropTracked` gate. No new RC surface.
- **The hand-mono-equivalence claim generalizes to defns** (F4b): a generic
  `mapIncL` instantiated at `Box` produces a minted defn whose CLIF is
  byte-identical (after `$`-name normalization) to a hand-written
  `mapIncLBox` — including its RC injection (incs, drops, borrow classification).
  This is the load-bearing soundness claim: mono introduces ZERO RC divergence
  on the defn side, exactly as P1a proved on the data side.
- **The GATE-A meets-mono fixture** (the deliberate design, §4.1 below).

### 4.1 The first mono-output-meets-GATE-A fixture (named expectation BEFORE firing)

P4 is the tier the arc exists for; P1b produces the first generic-defn output
that meets the T18 static-reuse machinery, so it is worth a purpose-built
fixture in the freeze bar and an expectation named in advance.

**The fixture:** a generic `(defn (mapId A) ((xs (Lst A))) (Lst A) …)` whose body
is the canonical consume-transfer reconstruct (`(match xs ((Cons A h t) (cons A
h (mapId A t))) (_ (nil A)))`), instantiated at `i64` → `mapId$i64`. This is the
exact shape GATE-A (`resultIsCtorOf`, :4072-region; the T18 transmute) fires on:
a consume-transfer defn whose matched arm reconstructs the same variant. The
fixture must fit GATE-A's shape precisely (single drop-tracked borrow scrutinee,
canonical match-on-param body) or it measures the gate NOT firing rather than the
question.

**What I expect, stated before firing:** GATE-A SHOULD fire on `mapId$i64` — the
transmute should rewrite its `Cons$i64` reconstruct into an in-place field
overwrite (no malloc, no free on the reused cell), because the minted defn is
byte-identical in kind to the hand-written `mapId` that GATE-A already transmutes
(gate 20a, inherited, fires on hand-written `mapId`). If it fires: early
evidence the reuse recipe survives monomorphization on the reuse side — a
positive pre-P4 signal. **If it does NOT fire:** the failure shape is itself the
finding — it would mean some property GATE-A keys on (the scrutinee borrow
classification, the variant-identity check, the matched-arm shape) is perturbed
by the mangled names or the substitution, and that is exactly what P4 needs to
know before it builds on this. Either outcome is recorded; the fixture is in the
freeze bar (F8) either way.

---

## 5. Freeze bar (measured, fired, full-suite)

Standard chain from the **parent baseline** (`tier-p1a-frozen` seed, never a
cached/working-tree seed), full inherited gate suite (P1a's F0-F7 + the tierN
regression guards) watched to completion. Plus P1b's own:

- **F0b (inherited-suite regression):** the entire P1a suite (build chain +
  fixed point + inherited 9-24 + P1a F0-F7) stays green under the P1b-built
  compiler — P1b's defn arm must not perturb the data path or any downstream
  pass.
- **F1b (two-instantiation generic defn):** `(defn (mapIncL A) …)` called at
  `i64` and `Box` in one program; both `mapIncL$i64` and `mapIncL$Box` minted,
  RC-correct, run correct (exit 0). Per-instantiation body divergence shown
  (the `Box` body's head accessor incs, the `i64` body's does not — the §4
  divergence on the defn side).
- **F2b (cross-defn transitive fixpoint):** a generic defn whose body calls a
  DIFFERENT generic defn AND a generic data ctor, none of the transitively-minted
  instantiations written at top level in user source. Assert all are minted
  (the defn callee's specialization + the data inst), and the program runs
  correct. This is the §2.3 obligation fired.
- **F3b (defn-instantiation determinism):** the F2b fixture compiled by child A
  and child B → byte-identical CLIF (mint order deterministic; defn + data tag
  ordinals stable).
- **F4b (hand-mono equivalence, defn side):** the F1b `Box` instantiation's
  minted defn CLIF is byte-identical (after `$`-name normalization + canonical
  function sort) to a hand-written monomorphic `mapIncLBox` defn — including RC
  injection. The "mono output == what you'd write by hand" claim on the defn
  side.
- **F6b (termination guard on defn polymorphic recursion, CAGED):** a
  polymorphic-recursive generic defn (`(defn (loop A) … (loop (Lst A) …))`) must
  produce `errMonoDepth` under a hard `ulimit -v` cage — exit with the error, no
  hang, no OOM.
- **F7b (explicitness errors on generic-defn calls):** a generic-defn call with
  the wrong type-arg count / a bare generic-defn reference → the named lexDie,
  not silence or misparse.
- **F8 (mono-meets-GATE-A, the deliberate fixture, §4.1):** `mapId$i64`'s minted
  defn — assert whether the T18 transmute fires (in-place store, no malloc on
  the reused cell), with the expectation named in §4.1. The pre-P4 reuse signal.
- **Fixed point:** expected blind (§1f) — clif_A == clif_B is the gate-too-loose
  backstop, named as such; the freeze is carried by F1b-F8.

---

## 6. P1c / arc continuation (not this tier)

P1b closes the generics introducer (data + defn). The arc continues to P2 (the
GADT slice, Bind-shaped, bare-hidden REJECTED), P3 (existential RC closure,
`talmaDropAny` real), P4 (the re-probe — the tier the arc exists for, which F8
gives the first signal toward). None of that is P1b; named only to place P1b in
the ladder.

---

## 7. Scope boundaries

- **No type inference** (I2, deferred-not-precluded, ratified — call sites carry
  explicit type args).
- **Generic defns are not first-class values.** Taking the address of a generic
  defn (`(addrOf mapIncL)` / passing `mapIncL` as a closure) is off-arc —
  specialization needs the concrete type args at the use site, and a bare
  generic-function value has none. A bare generic-defn reference lexDies (§2.2).
  Monomorphic first-class functions (T11-T14 closures) are untouched.
- **No generic lambdas.** `(fn (params) ret body)` and `(fn-rec …)` stay
  monomorphic; type params live only on top-level `defn`. Generic lambdas would
  need the type args at the lambda site with no call-graph anchor — off-arc.
- **Templates are dropped, not checked** (the P1a limitation, unchanged): an
  uninstantiated generic defn gets no validation beyond the scan's structural
  needs. Named as a limitation, not a bug.
- **Polymorphic recursion on defns is REJECTED** (§2.4) — the depth-cap shape,
  deferred-not-precluded.
- Multi-param generic defns allowed (arity from the param list); higher-kinded
  params NOT (lexDie, off-arc).

## 8. Firm vs extrapolated

**Firm (verified against source 2026-06-12):** the parser's structural rejection
of SList-named defn templates (§1a, `collectDefnSig` :2612 / `elabDefnBody`
:3329); that `rwNode` already descends defn bodies (§1b, the P1a F1 ctor-call
rewrite is the witness); the per-defn RC iteration that makes whole-defn
specialization counter-safe (§1c, `crwDefns` :4619-4641); the call-site head
dispatch reuse (§1d); the i64-monoculture dogfood survey (§1f, the container
defns are raw-i64).

**Extrapolated (the audit should push here):** that the cross-defn worklist
generalization (§2.3) is COMPLETE — that re-`rwNode`ing each minted body
discovers every transitive instantiation and nothing is missed (believed
structural: every call/ctor/pattern in a body is an SList the walk visits, but
the audit should adversarially seek a body position the scan skips — e.g. a call
inside a `fn`/`fn-rec` lambda body within a generic defn, which §2.2's traversal
must reach); that whole-defn substitution covers every type-param occurrence in a
defn (annotation positions in params/ret + the body's call/ctor/pattern type-arg
positions — believed the same closed set as P1a's §1e plus the
defn-call-leading-args position, worth an adversarial read); that the GATE-A
fixture (§4.1) actually fits GATE-A's firing shape (the expectation is named, but
whether the minted defn's borrow classification matches the hand-written one is
exactly what F8 tests); the LOC estimate.
