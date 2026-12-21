# P2 proposal — the GADT/existential slice (the Bind-shaped cell)

Staged for substrate audit. **Nothing is built until the audit clears this.**
Parent: `tier-p1b-frozen` @ 3277c36. Builds on `talma_p1b/src/compiler.talma`
(9888 LOC). Arc context: `talma_p1/ARC-PROPOSAL.md` §1.5 (the Grade-1/Grade-2
spine), §1.6 (the recursive-ness/immediate-eligibility obligation). This is an
**arc inflection**, not a routine tier: P0/P1 were forms-level rewrites that
left the type checker byte-untouched; P2 is the first tier that adds a new
type-system concept (the rigid skolem) and so necessarily touches `elaborate`,
the vt, `tEq`, and `tcExpr`. The diff-confinement story is therefore different
and is argued explicitly in §3.

## 0. The claim, and the scope line (ARC-PROPOSAL §1.5)

**P2: produce an existential cell — the Bind shape, Grade 1 only.** A data
declaration may carry a constructor whose fields mention a type variable that is
NOT a parameter of the type — a **hidden** (existential) variable. At a `match`
arm binding that constructor, the hidden variable is introduced as a fresh
**rigid skolem**: a type that unifies (`tEq`s) with nothing but an identically-
scoped occurrence of itself. This proves the existential **CELL story** —
construct, reconstruct (reuse), drop — for the `Bind`/`ZipP` shape rumil's
parser monad needs.

**Hard scope boundaries (each a surface rejection, sound-by-omission):**

- **Grade 1 only.** The hidden variable may appear ONLY under a constructed heap
  type — `(Parser E X)`, `(FnType (X) (Parser E B))`, any applied data type or
  FnType. A **bare hidden field** (a field whose declared type IS the hidden
  variable, `(v X)`) is **REJECTED at the surface** with a named error. This is
  the Grade-2 deferral; its prerequisite — an RC-uniform representation for
  bare-hidden values (tagged-prim or boxed) — is named in §6, not built.
- **Cell story only, not elimination.** Constructing/matching/dropping a `Bind`
  cell is in scope. APPLYING the hidden continuation (calling `Bind`'s
  `X -> Parser[E,B]` field on a value, which would materialize a bare-skolem
  local) is NOT — it is sound by UNREACHABILITY within the slice (skolem
  rigidity blocks constructing a bare-skolem-typed value the surface restriction
  already rejects), and the claim boundary is carried in the deliverable wording
  (ARC-PROPOSAL §1.5 claim boundary).
- **No inference.** Consistent with P1 (I1/I2): no type variable is inferred.
  The skolem is introduced structurally at the match arm from the constructor's
  declared field types, not solved for.

**One feature** ([[feedback-feature-not-mechanism]]): "existential GADT
constructors exist and their hidden type is a rigid skolem at use sites." The
skolem type node, the per-arm introduction, the rigidity in `tEq`, the escape
gate, and the bare-hidden surface rejection are one feature's mechanism.

## 0.1 Relationship to mono (P1a/P1b) — the pipeline-order consequence

mono runs at the pipeline head (`monoForms`, before `expandDataDecls`); the type
checker runs last. An existential type `(Parser E A)` is itself generic in its
DECLARED params `E`/`A` and is monomorphized by P1 exactly as any generic data
type — `Parser$err$i64` etc. The **hidden** variable `X` is orthogonal: it is
not a type parameter, so mono does not (and must not) instantiate it — there is
no use-site type argument for it (that is what "hidden" means). So the existential
survives mono as a concrete-named type `Parser$err$i64` whose `Bind$...`
constructor still has a field mentioning the un-monomorphized hidden `X`. P2's
skolem machinery operates POST-mono, at elaborate/typeCheck, on these concrete-
named-but-hidden-carrying types. §1 verifies this interaction against source.

---

## 1. Substrate findings (verified against source 2026-06-12)

### 1a. Talma's type model has no type variables — the skolem is a new, isolated Type variant

`Type` (:679) is `Prim | DataType | FnType`. There is NO `Variable` node: Talma's
checker is structural `tEq` (:3538), not Hindley-Milner unification — it never
solves for a variable, it only compares fully-concrete types. This is the
crucial simplifier versus Fungal: Fungal's skolem soundness (`infer.rs:945`) is
about stopping a skolem from being laundered into a free `Variable` during
`unify`; Talma has no free variables to launder INTO. **Talma's skolem is
therefore a fourth `Type` variant** — `Skolem (scopeId i64) (np i64) (nl i64)` —
whose only `tEq` rule is "equal iff same scopeId AND same name", added as one
isolated arm. Ordinary `tEq` (Prim/DataType/FnType) is byte-unchanged (the
disjoint-by-construction insulation, mirroring Fungal's "the only unify change
is one self-only Skolem/Skolem arm", type_table.rs:399-401).

### 1b. The `tIsLong` bridge ordering IS the soundness mechanism (audit reframe)

`tEq` (:3539) opens with `(if (ior (tIsLong a) (tIsLong b)) 1 …)` — the universal
i64 bridge that lets the compiler's own Long-typed values flow into Term-typed
positions (the :3531 lineage). It fires FIRST and returns 1. **This is not an
ordering nicety — it is THE soundness mechanism for the whole feature.** Every
type-compatibility decision in the checker that isn't raw-tuple-erased (call args,
switch/if joins, let/return) routes through `tEq`; if the skolem arm sits below
the bridge, a skolem checked against any Long-typed position passes before the
skolem arm runs, and rigidity is void on every routed path at once. So the skolem
arm sits **ABOVE the bridge** (`tEq`'s first test), making `tEq` the single
chokepoint that covers all routed escape paths (§2.3). A skolem is never
`tIsLong`. The one path NOT routed through `tEq` — raw-tuple erasure (`tcTuple`/
`TGetField` return `tLong` with no `tEq`) — is handled separately (§2.3a, G5b).
The freeze bar fires G5 on the indirect launder positions (a skolem passed as a
call argument to a Long param; a skolem stored-into-tuple-then-read), not only a
direct skolem-meets-Long comparison.

### 1c. Match-arm binder types come from accessor return types — where the skolem is introduced

`buildMatchBinds` (:3023) binds each pattern binder to `(tCall accNp accNl …)` —
the field accessor call. The binder's TYPE (what `tcExpr` later checks it
against) is the accessor's declared return type, which comes from the field's
declared type in the `data` decl (`veFields`, :1813, stores the field name/type
SIdents per variant). So a `Bind` constructor with a field `(inner (Parser E X))`
synthesizes an accessor `bind$…Inner` returning `(Parser E X)` — and X is the
hidden variable. **The skolem is introduced by making the accessor's return type
carry a fresh skolem in X's position, freshened per match arm** (the scopeId).
The introduction site is the vt/accessor-synthesis path + the match-arm
elaboration that stamps the scopeId. §2.2 details the mechanism.

### 1d. `dataDeclIsRecursive` / `typeHasImmediateVariant` — the §1.6 obligation, verified

`dataDeclIsRecursive` (:1596) walks variant fields and returns 1 iff any field's
TYPE-ident slice equals the parent type name (`ddirFields` :1608,
`sliceEq tNp tNl …`). For a hidden-variable field this must NOT match: a skolem-
carrying field type names neither the parent type nor any concrete type. Two
sub-cases, both must be correct:
- The hidden variable appears UNDER a constructor (`(Parser E X)` — Grade 1): the
  field type is an SList (an applied type / FnType form), not a bare SIdent, so
  `ddirFields`' `(icmpEq (sTag typeE) (tagSIdent))` guard (:1615) already returns
  false — the field is correctly NOT counted as making the parent recursive
  (unless the constructor IS the parent, the ordinary recursion case, which is
  handled by name as today). **Verified: Grade-1 hidden fields are SList-typed,
  so the existing SIdent-only recursion check ignores them correctly.**
- A bare hidden field `(v X)` WOULD be a bare SIdent and could spuriously match —
  but bare-hidden is REJECTED at the surface (§0), so this case never reaches
  the predicate. The rejection is what keeps §1.6 sound for P2.
`typeHasImmediateVariant` (:3965, vt level) must agree. Since both predicates key
on type NAMES and the hidden variable never contributes a parent-name match
(Grade 1 SList-typed; Grade 2 rejected), **both predicates give the same answer
for an existential type as they would if the hidden field were any other
constructed-type field** — i.e. the existential type's recursiveness/immediate-
eligibility is decided entirely by its NON-hidden structure, which is exactly
correct. P2's freeze bar pins this (§5-G6): a `Bind`-carrying type with a nullary
variant keeps that variant's R1-immediate status iff its non-hidden structure is
recursive, unchanged by the hidden field.

### 1e. The surface: how an existential constructor is declared and recognized

The minimal surface (symmetric with the existing `data` form, no new keyword):
a generic data declaration whose CONSTRUCTOR fields mention a type variable not
in the type's parameter list. E.g.:

```
(data (Parser E A)
  (Lit   (val A))
  (Bind  (inner (Parser E X)) (k (FnType (X) (Parser E A)))))
```

Here `E`,`A` are type PARAMETERS (in the name SList); `X` in `Bind` is HIDDEN
(uppercase-start, single ident, not in `{E,A}`). **Recognition rule:** in a
constructor's field types, any uppercase-start single ident that is (a) not a
type parameter, (b) not a known concrete type name, is a hidden/existential
variable. This is a forms/elaborate-level classification. The bare-hidden
rejection (§0): if a hidden variable appears as a field type DIRECTLY (`(v X)`,
the field type IS the bare ident), lexDie with the named Grade-2 error. A hidden
variable UNDER a constructor (`(inner (Parser E X))`) is accepted (Grade 1).

**Interaction with mono (§0.1):** because `Parser` is generic in `E`,`A`, P1
monomorphizes it. But `X` is hidden — there is no use-site type-arg for it, so
mono's substitution (which only replaces declared params) leaves `X` alone. The
monomorphized `Bind$err$i64`'s `inner` field reads `(Parser$err$X …)` — wait:
this is the load-bearing interaction the audit must check. **The hidden X under
a monomorphized constructor: does mono mangle `(Parser E X)` at `E=err,A=i64`
into `Parser$err$i64` (dropping X because X is not in the applied position) or
`Parser$err$X` (keeping X)?** §2.1 specifies this precisely and flags it as the
highest-risk interaction.

---

## 2. The mechanism

### 2.1 Mono × hidden-variable interaction (the highest-risk seam — specified, flagged for audit)

A `Bind` field `(inner (Parser E X))` inside `(data (Parser E A) …)` instantiated
at `E=err, A=i64`: mono's `substType` (:9552 in P1b) replaces declared params
`E→err`, `A→i64`, and leaves `X` untouched (X is not in `params`). So the field
becomes `(inner (Parser err i64 ... X?))` — but `Parser` takes 2 params, and the
inner `Parser` here is `(Parser E X)` = `(Parser err X)` after E-substitution.
So `inner`'s type mono-mangles to **`Parser$err$X`** — a name carrying the
literal hidden-variable letter `X` in the mangle.

This is the seam. Two coherent designs, the PROPOSAL picks one and the audit
rules:

- **(picked) Hidden variables are NOT monomorphized; the mangled name carries a
  canonical skolem marker, not the source letter.** mono recognizes a hidden
  variable (via the same not-a-param/not-a-concrete classification, §1e) and
  mangles it to a FIXED canonical token `$skol` (un-lexable, like `$`), so
  `(Parser E X)` at `E=err` becomes `Parser$err$$skol`. Every instantiation of
  the existential type shares the same hidden-position mangle — correct, because
  the hidden type is opaque and per the Grade-1 uniform-slot argument
  (ARC-PROPOSAL §1.4) all hidden values are pointer-shaped regardless of what X
  is. The accessor `bind$err$i64Inner` returns `Parser$err$$skol`. At the match
  arm, `$skol` in the accessor return type is replaced by a fresh per-arm skolem
  (the scopeId stamp). **This keeps mono's job purely mechanical (it treats
  `$skol` as an opaque name fragment) and localizes ALL skolem semantics to
  elaborate/typeCheck.**
- **(rejected) mono freshens skolems.** Would put type-system semantics into the
  forms-level pass — violates the P0/P1 "mono is mechanical" invariant and the
  §1.6 mono-before-typecheck staging.

The audit should push hard here: this is the one place P2's design is genuinely
novel against the codebase, and the `$skol` canonicalization is the load-bearing
choice. The alternative readings (does `Parser$err$$skol` collide with anything?
is one-skolem-per-type sufficient or do we need `$skol0/$skol1` for multiple
hidden vars in one constructor?) are §8 extrapolations.

### 2.2 Skolem introduction at the match arm

`elabMatchArm` (:3054) binds pattern binders via `buildMatchBinds`. P2 stamps a
fresh scopeId per arm (a deterministic counter derived from the arm's source
(line,col), the no-counter-safe scheme — same as gensym names): when an
accessor's return type contains the `$skol` marker, the marker is replaced by
`Skolem(scopeId, "$skol")` at elaboration. Two arms binding the same constructor
get distinct scopeIds → their skolems are mutually non-`tEq` (the cross-arm
isolation, Fungal `infer.rs:386-396`). The introduction is at the TYPE the binder
is checked against in `tcExpr`, not at the Term level (the Term is unchanged — a
skolem is a pure type-checker artifact, invisible to emit, exactly like all type
information after typeCheck).

### 2.3 Skolem rigidity = `tEq`-as-chokepoint (audit reframe, 2026-06-12)

**The escape boundary is `tEq` itself, NOT the match-result join.** The audit
traced three ways a skolem-typed value leaves an arm body — call/builtin
arguments (`tcCall`→arg checks), the switch-arm join (`tcSwitch`), and raw tuple
storage (`tcTuple`/`TGetField`) — and a single match-join gate covers none of
the first or third. But they share one root: every type compatibility decision
that ISN'T raw-tuple-erased routes through `tEq`, and `tEq` opens with the
`tIsLong` bridge (`(ior (tIsLong a) (tIsLong b))` :3539) which fires FIRST and
returns 1 — so a skolem checked against any Long-typed position passes before any
skolem arm could run. **So the fix makes `tEq` the chokepoint:**

- **The skolem arm sits ABOVE the `tIsLong` bridge.** `tEq`'s very first test
  becomes: is either side a skolem? If so → equal iff BOTH are skolems with
  `s1==s2 ∧ sliceEq p1 l1 p2 l2`, else 0 — **including against Long**. Only if
  neither side is a skolem does control reach the existing `tIsLong` bridge and
  the unchanged Prim/DataType/FnType arms.
- **This one rule covers all the routed leak paths at once.** Call arguments
  (the arg-vs-param `tEq` in `tcCall`), the switch-arm join (`tEq` between arm
  result types), `let`/return (`tEq` against `retTy`), and the if-branch join
  (`tEq tty ety`) — every one routes through `tEq`, so a skolem reaching any of
  them against a skolem-free expected type now returns 0 (a typecheck REJECT
  naming the escape), instead of laundering through the bridge.
- **§1b is therefore the actual soundness mechanism, not an ordering nicety.**
  The match-result-join "escape gate" of the prior draft is now a *consequence*
  of the chokepoint, not a separate check: when an arm body's type is `tEq`'d
  against the skolem-free expected result, the skolem arm returns 0 and the join
  fails. No dedicated `typeContainsSkolem` walk is needed for the routed paths —
  `tEq`'s structural recursion (it already recurses through `FnType` params/ret
  and would through any skolem-carrying composite) reaches the skolem and the
  above-the-bridge arm fires. (Fungal needs `type_contains_skolem` as a separate
  predicate because its `unify` legitimately BINDS `Variable`-to-skolem and must
  catch escape at the return layer; Talma has no `Variable`, so the chokepoint in
  the equality check is the whole mechanism — §1a.)

**The one path `tEq` does NOT cover: raw-tuple erasure (§2.3a).** `tcTuple` and
the `TGetField` arm (:6246-6252) return `tLong` UNCONDITIONALLY with no `tEq` —
so a skolem stored into a raw `(tuple …)` and read back via `getField` escapes as
Long, silently, bypassing the chokepoint. This is the one leak the equality
reframe does not close, and it gets explicit treatment next.

### 2.3a The raw-tuple-erasure path — verified unreachable for the Bind slice, with a fixture

**Claim: the P2 Bind slice never routes a skolem through a raw tuple, so the
erasure path is unreachable — and a fixture pins it.** The reasoning, against
source:

- A skolem enters scope ONLY as a match binder's type, and a binder binds to a
  synthesized field ACCESSOR call `(tCall accNp accNl …)` (`buildMatchBinds`
  :3023), whose return type carries the skolem. It does NOT bind to a raw
  `TGetField` — Bind's fields are read through accessors, never `(getField cell
  i)` directly (the synthesized-accessor discipline since T5c).
- For a skolem to hit the erasure path, user code would have to place a
  skolem-typed binder into a raw `(tuple skolemBinder …)`. In the Bind slice the
  arm body's legal operations on a hidden-typed binder are: pass it to the
  matching constructed-type position (a `(Parser …)`-typed param — routes through
  `tEq`, caught), reconstruct the same variant (routes through the ctor's
  param `tEq`, caught), or drop it. Storing it into a raw tuple is NOT a Bind
  cell-story operation; and IF attempted, the tuple read-back yields Long and any
  subsequent USE against a concrete type still routes through `tEq` at that use —
  but the erasure means the skolem identity is already lost at storage, so the
  conservative requirement is: **a skolem must never be silently erased.**
- **Two ways to discharge, the PROPOSAL picks the first and the audit may
  require the second as defense-in-depth:**
  1. **(picked) Verify-and-fixture unreachability.** Show the slice's accessor
     discipline means no skolem reaches a raw `TTuple`/`TGetField`, and pin it
     with G5b: a fixture that attempts `(tuple <skolem-binder> 0)` in a Bind arm
     must be REJECTED — if it compiles (the skolem erased to Long silently), the
     gate fails. This converts the unreachability claim into a fired check.
  2. **(available if the audit requires) Guard `tcTuple`.** Add a
     `typeContainsSkolem` check on each tuple element type in `tcTuple` →
     REJECT if a skolem would be stored. This is a real `typeContainsSkolem`
     predicate (the one place it earns its keep, since the tuple path bypasses
     `tEq`), guarding the ONE non-`tEq`-routed path. Small, additive, closes the
     hole structurally rather than by unreachability argument.

The PROPOSAL builds option 1 (fixture-pinned unreachability) and keeps option 2
named as the defense-in-depth the audit may elevate to required. **G5b fires the
tuple path specifically** (skolem-into-tuple → reject), not only the direct
skolem-meets-Long comparison.

### 2.3b Skolem introduction recap

The skolem arm in `tEq` and the per-arm scopeId stamp (§2.2) are the only two
additions; together they give: distinct skolems per arm (cross-arm isolation),
rigid against everything including Long (the chokepoint), and the routed-escape
rejection as a consequence. The tuple path is covered by G5b (§2.3a).

### 2.4 Construct / reconstruct / drop — riding existing machinery

- **Construct:** `(bind$err$i64 innerVal kVal)` is an ordinary ctor call (P1b
  mono already mangles it); the cell is `[rc|type_tag|size|ctor_id][inner][k]` —
  an ordinary data cell (ARC-PROPOSAL §2.1). No existential-specific emit.
- **Drop:** the `inner` field is `Parser$err$$skol` (heap, Grade 1 — a pointer),
  dropped by its type_tag-selected walker; `k` is a closure (FnType), dropped by
  the type-agnostic `talmaDropClosure`. Both are STATIC (Grade 1: heap-ness is
  determined by the outer constructor, `tyIsDropTracked` is static — ARC-PROPOSAL
  §1.5). **No dynamic walker selection is needed for P2** because the hidden
  field is itself a known constructed type at the cell level (the `$skol`-named
  type still gets a drop walker synthesized — it is a nominal heap type). This is
  the Grade-1 simplification: the type_tag-dynamic-dispatch (P3's `talmaDropAny`)
  is NOT needed yet.
- **Reconstruct (reuse):** a same-variant `Bind` reconstruct transmutes
  in-place via the inherited T18 GATE-A, exactly as F8 proved for monomorphized
  output — the existential cell is an ordinary data cell to the reuse machinery.

### 2.5 Termination / determinism

No new fixpoint (P2 adds no instantiation discovery — the skolem is introduced
at a fixed arm, not enqueued). scopeIds derive deterministically from arm
(line,col). The `$skol` mangle is a fixed token. No divergence source.

---

## 3. Diff confinement — different from P1, argued explicitly

P2 is an arc inflection: unlike P0/P1 (confined to `monoForms`), P2 necessarily
touches the type system. The diff is expected in FOUR places, each named with
its reason (the P1a-assembler-flag discipline):

1. **`Type` data decl (:679)** — add the `Skolem` variant. Additive (a new
   variant; existing variants byte-unchanged).
2. **`tEq` (:3538)** — add the one self-only Skolem arm, ordered against the Long
   bridge (§1b). The existing Prim/DataType/FnType arms are byte-unchanged.
3. **`elabMatchArm`/`buildMatchBinds` (:3023/:3054)** — stamp the per-arm
   scopeId and introduce the skolem into the accessor return type. Additive
   (non-existential arms unchanged — a constructor with no hidden field gets no
   skolem, the path is byte-identical to today).
4. **`monoForms`** — recognize a hidden variable and canonicalize it to `$skol`
   (§2.1). Additive within the mono section.
5. **The surface rejection** — bare-hidden field → named lexDie (in the
   existential recognition path, elaborate or mono).

Any edit OUTSIDE these — to emit, to the RC walkers' logic (beyond the
synthesized `$skol`-type walker that falls out of existing walker synth), to the
unrelated `tcExpr` arms — is scope creep the audit should bounce. The
byte-untouched claim is narrower than P1's (the type system IS touched) but
still falsifiable: emit, the RC injection passes, and every non-skolem `tEq`/
`tcExpr` path must be byte-identical.

**No toolchain change** (the `$` separator the `$skol` marker uses was extended
by P1a).

---

## 4. RC / value-representation obligations

- **The existential cell is an ordinary data cell** (ARC-PROPOSAL §2.1) — header
  + arity-sized fields. No new layout.
- **Grade-1 staticness:** the hidden field is pointer-shaped (under a
  constructor), so `tyIsDropTracked` is static and the inc/drop sites (§1.1
  1/5/8) are unblinded — NO dynamic dispatch, NO `talmaDropAny` (that is P3).
- **The `$skol`-named type gets a synthesized drop walker** like any nominal
  heap type — but for Grade 1 the field's actual runtime value is a concrete
  `Parser$err$i64`-shaped cell, dropped by ITS walker. The seam (does the
  `$skol`-typed field's drop walker correctly delegate to the runtime cell's
  walker?) is the one RC question P2 owes a fired fixture (§5-G4): a `Bind` churn
  must be RC-flat (LIVE 0) on the inner Parser cells.
- **Claim boundary carried:** P2 proves the cell story; ELIMINATION (applying
  `k`) materializes bare-skolem locals — deferred behind the Grade-2 RC-uniform-
  word prerequisite, sound-by-unreachability in the slice (§0). The deliverable
  and any Fungal relay note are worded to the cell story.

---

## 5. Freeze bar (measured, fired, full-suite)

Standard chain from `tier-p1b-frozen` seed (never cached), full inherited suite
(P0/P1 F-gates + tierN regression guards) as regression guards. Plus P2's own:

- **G0 (inherited regression):** the entire P1b suite stays green under the
  P2-built compiler — P2's type-system additions must not perturb mono, RC, or
  any existing typecheck path. The disjoint-by-construction insulation (§1a/§3)
  is what makes this achievable; a red here means the Skolem variant or the tEq
  arm leaked into a non-existential path.
- **G1 (Bind cell, construct + match + drop):** a `(Parser E A)` with a `Bind`
  constructor (Grade 1, hidden X under `Parser`/`FnType`), instantiated at one
  concrete `(E,A)`; construct a `Bind`, match it, run correct (exit 0). The
  headline existence proof.
- **G2 (skolem rigidity fires at the routed paths):** an arm body that tries to
  use the hidden witness AS a concrete type → REJECT (a consequence of the `tEq`
  chokepoint, §2.3, not a separate gate). Fire-on-fault: the rigid skolem must
  STOP this. Subsumed by / overlaps G5's launder positions.
- **G3 (bare-hidden surface rejection):** a `(data … (C (v X)))` with X bare
  hidden → the named Grade-2 lexDie, not silent acceptance or misparse.
- **G4 (Bind churn RC-flat):** build+drop `Bind` cells in a loop; LIVE 0 under
  the interposer — the inner Parser cells and the closure `k` are reclaimed by
  their walkers. The Grade-1 static-drop soundness fired.
- **G5 (skolem ≠ Long — THE gate, fired on the INDIRECT launder paths):** this
  is the load-bearing soundness gate (§1b/§2.3 — `tEq`-as-chokepoint), not one of
  seven. Fired on the positions that ACTUALLY leak, fire-on-fault each:
  - **G5-call:** a skolem-typed binder passed as a call argument to a Long-typed
    parameter must REJECT (the `tcCall` arg-vs-param `tEq`, with the skolem arm
    above the bridge). NOT a direct comparison — the indirect launder through a
    call.
  - **G5-join:** a switch/if arm returning a skolem where a sibling arm or the
    expected result is Long/concrete must REJECT (the join `tEq`).
  - **G5b-tuple:** a skolem-typed binder stored into a raw `(tuple …)` and read
    back (§2.3a) must REJECT (option 1: the fixture proves the slice never
    reaches this and a `(tuple skolem 0)` attempt is rejected; option 2 if the
    audit elevates it: `tcTuple` guarded by `typeContainsSkolem`). The ONE
    non-`tEq`-routed path, fired specifically.
  - **G5-direct:** the baseline direct skolem-meets-Long `tEq` returns 0 (the
    chokepoint's own unit check).
  A red on any G5 sub-gate means a skolem laundered to Long through that path —
  the rigidity is void there. This is what the auditor re-fires independently.
- **G6 (§1.6 coherence on the existential type):** the existential type's
  recursive-ness/immediate-eligibility is decided by its non-hidden structure;
  a nullary variant of a recursive existential type keeps its R1-immediate
  status (zero-alloc), and `dataDeclIsRecursive`/`typeHasImmediateVariant` agree
  (the divergence backstop — the 21d-style UAF assert — fires if they don't).
- **G7 (reconstruct transmutes — the P4 bridge):** a same-variant `Bind`
  reconstruct transmutes in-place via inherited GATE-A (LIVE 0), proving the
  existential cell reuses exactly as F8's monomorphized output did. **Named
  expectation:** GATE-A SHOULD fire (the existential cell is an ordinary data
  cell to the reuse machinery); if it does not, the failure shape is the P4
  finding.
- **Fixed point:** expected blind (the compiler source has no existential type),
  carried by G1-G7.

---

## 6. P3/P4 continuation (not this tier)

P2 proves the cell story. P3 adds existential RC closure (the real
`talmaDropAny`, dynamic type_tag-selected walker dispatch — the three-site
accessor coherence set) for the cases Grade 1's static dispatch doesn't cover.
P4 is the re-probe (the tier the arc exists for; G7 gives the first signal).
**The Grade-2 prerequisite, named:** bare-hidden fields and existential
elimination both require an RC-uniform word for bare-hidden values (tagged-prim
`(v<<1)|1` or boxed) — deferred, the surface rejects bare-hidden today
(sound-by-omission). P2's relay note to Fungal carries the Grade-1/Grade-2
decomposition and the raw-sign-extended-prim hazard (ARC-PROPOSAL §1.5
ripple-back).

## 7. Scope boundaries

- **Grade 1 only; bare-hidden REJECTED** (§0).
- **Cell story only; elimination deferred** (§0, sound-by-unreachability).
- **No inference** (skolem introduced structurally, not solved).
- **No multi-hidden-variable constructors in the first cut** unless the audit
  finds it free: `$skol` is a single canonical marker; a constructor hiding two
  distinct variables (`(C (a (P X)) (b (Q Y)))`) needs `$skol0`/`$skol1` and
  per-position freshening. Named as a §8 extrapolation — the PROPOSAL scopes to
  ONE hidden variable per existential type unless the audit rules the
  multi-marker generalization is structurally free.
- **No GADT result-type refinement** (the OTHER GADT axis — a constructor
  refining the type's parameters, `(C ... ): (T Int)`). P2 is existentials-only
  (hidden vars), per ARC-PROPOSAL's rumil-Bind focus. Result-refinement is
  off-arc.
- **No higher-kinded hidden variables** (a hidden var applied to args).

## 8. Firm vs extrapolated

**Firm (verified against source 2026-06-12):** Talma's type model has no free
variables, so the skolem is an isolated 4th `Type` variant with one `tEq` arm
(§1a, :679/:3538); the `tIsLong` bridge is the one rigidity-leak site (§1b,
:3539); match-arm binder types come from accessor return types (§1c, :3023);
`dataDeclIsRecursive`'s SIdent-only field check already ignores Grade-1
SList-typed hidden fields (§1d, :1608-1619, verified the guard); the Fungal
shape-C anchor (`TypeNode::Skolem{scope_id,name}`, self-only unify, per-arm
scope, `type_contains_skolem` escape gate — type_table.rs:402, infer.rs:945-975,
660-705).

**Extrapolated (the audit should push here):** the `$skol` mono-canonicalization
(§2.1) is the load-bearing novel choice — that mono treating the hidden variable
as a fixed opaque token is correct and collision-free, and that one-skolem-per-
type suffices for the Bind shape (multi-hidden-var is §7-deferred); that the
escape gate at the match-result join (§2.3) is the complete soundness boundary
for the cell story. **RESOLVED by the audit's trace (2026-06-12):** the three
escape paths are call/builtin args, the switch/if join, and raw-tuple storage.
The first two route through `tEq` and are closed by the chokepoint reframe
(§1b/§2.3); the third (raw-tuple erasure) is the one non-`tEq` path, closed by
G5b (fixture-pinned unreachability for the Bind slice, with the `tcTuple` guard
as named defense-in-depth, §2.3a). No fourth path: a skolem enters only via a
match binder (an accessor-call return type) and every exit is one of these three.
Then: that Grade-1 static drop (§2.4) needs no dynamic dispatch (the inner cell
is concrete-typed at runtime — `tyIsDropTracked` is DataType/FnType only, the
`$skol` type gets an ordinary walker, no `talmaDropAny` — believed correct, G4 is
the fired check); and the surface recognition rule (§1e): an unknown uppercase
ident in a constructor field is treated as a hidden variable, not an error.
**Audit-accepted as a surface call (2026-06-12):** this means a TYPO'd field type
silently becomes an existential rather than erroring — defensible for rumil
fidelity and the small slice, but **recorded as something the future
type-checker-hardening tier revisits** (an explicit existential marker, or a
known-types check that distinguishes typo from intended hidden var). Named as a
limitation, not a bug.
