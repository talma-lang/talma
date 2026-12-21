# T8 proposal: bulk `(match ...)` dogfood across the six remaining variant-tag dispatch sites

T8 introduces nothing new. It exercises T7's `(match ...)` form on the
six variant-tag dispatch sites still in the compiler after T7's
`collectRefs` dogfood: three Token-tag dispatches in the parser, one
Surface-tag dispatch in `elabExpr`, and two Term-tag dispatches in the
emitter (`emitValue`, `emitTail`). The language T8 accepts is identical
to the language T7 accepted; T7's binary already parses `(match ...)`,
so T8 has no bridge.

Same shape as T2 (Switch dogfood), T4 (destructuring let bulk), T6
(`(data ...)` bulk): the tier *is* the dogfooding work. Build path:
T7.A → t8.clif → T8 binary → frozen.clif directly.

This proposal is the design audit; nothing is implemented until it's
accepted.

## 1. Sites in scope

Six sites identified in `talma_tier7/src/compiler.talma`. Each is a
`(switch <integer-tag-of-data-type> ...)` over a value of a `(data ...)`
type. Line numbers are against the T7 source as it stands at freeze.

| # | Site | Location | Scrutinee type | Variants enumerated |
|---|---|---|---|---|
| 1 | `parseExprGo` | line 803 | Token | 8 (TLParen, TRParen, TLBracket, TRBracket, TInt, TString, TIdent, TEof) |
| 2 | `parseListGo` | line 826 | Token | 3 explicit (TRParen, TRBracket, TEof) + default (any other = read one expr and continue) |
| 3 | `parseByteListGo` | line 842 | Token | 4 explicit (TRBracket, TRParen, TEof, TInt) + default (errByteNonInt) |
| 4 | `elabExpr` | line 1513 | Surface | 4 explicit (SInt, SIdent, SString, SByteList) + default (SList → elabForm) |
| 5 | `emitValue` | line 2573 | Term | 11 enumerated (every variant except TTailCall) + default (TTailCall = trap) |
| 6 | `emitTail` | line 2883 | Term | 5 enumerated (TLet, TIf, TCall, TTailCall, TSwitch) + default (leaf shapes → emitTailLeaf) |

## 2. Sites NOT in scope

Per the brief, three categories of switch sites stay as `switch`:

- **`lexOneGo` (line 628):** dispatches on a raw byte value from the
  source buffer. There is no `(data ...)` type to match — the bytes
  are unstructured ASCII. No rewrite.
- **`cwTy` (line 2125):** dispatches on a CoreType integer tag
  (`tyI8`/`tyI32`/`tyI64`/`tyPtr`/`tyNoreturn`). CoreType is hand-rolled
  integer constants at T7, not a `(data ...)` type. A future tier could
  declare `(data CoreType (TyI8) (TyI32) ...)` and convert this site;
  T8 doesn't.
- **`lk`/`sk` switches (lines 2849, 2860, 2864 in emitter):** dispatch
  on raw integer kind codes (1 = i8, 2 = i32, 3 = i64, 4 = ptr) chosen
  by a previous resolver step. Same shape as `cwTy` — no `(data ...)`
  type backs them. No rewrite.

These three become candidates only if a future tier earns
`(data CoreType ...)` and `(data LoadKind ...)` etc. Out of scope for
T8.

## 3. Per-site rewrite plan

### 3.1 `parseExprGo` (Token, 8 variants)

Current shape (T7 line 803):

```
(defn parseExpr ((toks i64) (i i64)) i64
  (let t (tokAt toks i)
    (parseExprGo toks i t (getField t 0))))

(defn parseExprGo ((toks i64) (i i64) (t i64) (tag i64)) i64
  (switch tag
    ((4 (pp (iadd i 1) (sInt (getField t 1) (getField t 2) (tIntValue t))))
     (5 (pp (iadd i 1) (sString (getField t 1) (getField t 2)
                                (tStringPtr t) (tStringLen t))))
     (6 (pp (iadd i 1) (sIdent (getField t 1) (getField t 2)
                               (tIdentPtr t) (tIdentLen t))))
     (0 (parseList toks (iadd i 1) (getField t 1) (getField t 2)))
     (2 (parseByteList toks (iadd i 1) (getField t 1) (getField t 2)))
     (1 (lexDie (getField t 1) (getField t 2) (addrOf errUnmatchedRp)))
     (3 (lexDie (getField t 1) (getField t 2) (addrOf errUnmatchedRb)))
     (7 (lexDie (getField t 1) (getField t 2) (addrOf errEoi))))
    (lexDie (getField t 1) (getField t 2) (addrOf errBadByte))))
```

Rewrite drops the `tag` parameter entirely (the match form reads tag
internally) and folds into a single defn:

```
(defn parseExpr ((toks i64) (i i64)) i64
  (let t (tokAt toks i)
    (match t
      ((TInt line col value)        (pp (iadd i 1) (sInt line col value)))
      ((TString line col ptr len)   (pp (iadd i 1) (sString line col ptr len)))
      ((TIdent line col ptr len)    (pp (iadd i 1) (sIdent line col ptr len)))
      ((TLParen line col)           (parseList toks (iadd i 1) line col))
      ((TLBracket line col)         (parseByteList toks (iadd i 1) line col))
      ((TRParen line col)           (lexDie line col (addrOf errUnmatchedRp)))
      ((TRBracket line col)         (lexDie line col (addrOf errUnmatchedRb)))
      ((TEof line col)              (lexDie line col (addrOf errEoi)))
      (_                            (lexDie 0 0 (addrOf errBadByte))))))
```

`parseExprGo` is deleted. Single call site updated.

The `_` arm body is `(lexDie 0 0 (addrOf errBadByte))` — runtime-
unreachable since every Token variant is enumerated, but the T7
mandate applies. Position info `0 0` is a deliberate sentinel
(matches the precedent set in T7's `elabMatchArms` errMissingDefault
fallback, which also has no scrutinee position to report). The
`errBadByte` message is preserved verbatim; if it ever fired, the
sentinel position would still produce a parseable diagnostic.

### 3.2 `parseListGo` (Token, 3 + default)

Current:

```
(defn parseListGo ((toks i64) (i i64) (startLine i64) (startCol i64) (acc i64)) i64
  (let t (tokAt toks i)
    (switch (getField t 0)
      ((1 (pp (iadd i 1)                                    ; TRParen: finalize
              (sList startLine startCol (listData acc) (listLen acc))))
       (3 (lexDie (getField t 1) (getField t 2) (addrOf errRbForLp)))
       (7 (lexDie startLine startCol (addrOf errUntermLp))))
      (let (next node) (parseExpr toks i)
        (parseListGo toks next startLine startCol
                       (listPush acc node))))))
```

Rewrite:

```
(defn parseListGo ((toks i64) (i i64) (startLine i64) (startCol i64) (acc i64)) i64
  (let t (tokAt toks i)
    (match t
      ((TRParen _ _)
        (pp (iadd i 1)
             (sList startLine startCol (listData acc) (listLen acc))))
      ((TRBracket line col)
        (lexDie line col (addrOf errRbForLp)))
      ((TEof _ _)
        (lexDie startLine startCol (addrOf errUntermLp)))
      (_
        (let (next node) (parseExpr toks i)
          (parseListGo toks next startLine startCol
                         (listPush acc node)))))))
```

The `_` default catches every other Token variant (TLParen, TLBracket,
TInt, TString, TIdent — the cases that mean "read one more expression
and continue"). This is the existing default's semantic; the rewrite
preserves it. Mandatory per T7.

### 3.3 `parseByteListGo` (Token, 4 + default)

Current:

```
(defn parseByteListGo ((toks i64) (i i64) (startLine i64) (startCol i64) (b i64)) i64
  (let t (tokAt toks i)
    (switch (getField t 0)
      ((3 (pp (iadd i 1) (sByteList startLine startCol
                                    (bufData b) (bufLen b))))
       (1 (lexDie (getField t 1) (getField t 2) (addrOf errRpForLb)))
       (7 (lexDie startLine startCol (addrOf errUntermLb)))
       (4 (let v (tIntValue t)
            (if (ior (icmpLt v 0) (icmpGt v 255))
                (lexDie (getField t 1) (getField t 2) (addrOf errByteRange))
                (parseByteListGo toks (iadd i 1) startLine startCol
                                    (bufPush b v))))))
      (lexDie (getField t 1) (getField t 2) (addrOf errByteNonInt)))))
```

Rewrite:

```
(defn parseByteListGo ((toks i64) (i i64) (startLine i64) (startCol i64) (b i64)) i64
  (let t (tokAt toks i)
    (match t
      ((TRBracket _ _)
        (pp (iadd i 1) (sByteList startLine startCol (bufData b) (bufLen b))))
      ((TRParen line col)
        (lexDie line col (addrOf errRpForLb)))
      ((TEof _ _)
        (lexDie startLine startCol (addrOf errUntermLb)))
      ((TInt line col value)
        (if (ior (icmpLt value 0) (icmpGt value 255))
            (lexDie line col (addrOf errByteRange))
            (parseByteListGo toks (iadd i 1) startLine startCol
                                (bufPush b value))))
      (_
        ; Fires for TLParen, TLBracket, TString, TIdent in this position.
        (lexDie (getField t 1) (getField t 2) (addrOf errByteNonInt))))))
```

The `_` default reads `(getField t 1) (getField t 2)` directly because
the variant could be any of TLParen / TLBracket / TString / TIdent and
all of them have line/col at slots 1 and 2. The pattern can't extract
those positions because `_` doesn't bind. Since the universal-aliases
rule doesn't apply on Token (T6 didn't add `tokLine`/`tokCol`), this is
where the rewrite still uses raw `getField`. Acceptable; the diagnostic
is correct.

### 3.4 `elabExpr` (Surface, 4 + default)

Current:

```
(defn elabExpr ((s i64) (sc i64) (fns i64) (data i64) (vt i64) (curConv i64) (tail i64)) i64
  (switch (sTag s)
    ((0 (tLitInt (sIntValue s)))                              ; SInt
     (1 (elabVar s sc))                                         ; SIdent
     (2 (lexDie (sLine s) (sCol s) (addrOf errStringPos)))  ; SString
     (3 (lexDie (sLine s) (sCol s) (addrOf errBytesPos)))) ; SByteList
    (elabForm s sc fns data vt curConv tail)))                  ; SList
```

Rewrite:

```
(defn elabExpr ((s i64) (sc i64) (fns i64) (data i64) (vt i64) (curConv i64) (tail i64)) i64
  (match s
    ((SInt _ _ value)        (tLitInt value))
    ((SIdent _ _ _ _)        (elabVar s sc))
    ((SString line col _ _)  (lexDie line col (addrOf errStringPos)))
    ((SByteList line col _ _) (lexDie line col (addrOf errBytesPos)))
    ((SList _ _ _ _)         (elabForm s sc fns data vt curConv tail))
    (_                       (elabForm s sc fns data vt curConv tail))))   ; mandatory; unreachable
```

Note `elabVar` and `elabForm` both take the original `s` rather than
unpacked binders — they read multiple fields (`sIdentPtr`/`sIdentLen`,
`sListItems`/`sListCount`, etc.) and refactoring them to take fields
positionally would just mean repeating the hand-extracted argument
list at the call site. Pass `s` and let the helpers continue to use
the synthesized accessors. The match form still earns its keep
because it makes the variant explicit at the dispatch site, even
though the helpers stay.

The `_` default arm forwards to `elabForm`, which would then die with
its own diagnostic on a malformed Surface node. This is the only Surface
arm where the runtime-unreachable shape needs a meaningful body; the
SList arm uses the same logic, so reusing it is the safe choice.

### 3.5 `emitValue` (Term, 11 + default-as-bug)

Current (line 2573):

```
(defn emitValue ((cw i64) (env i64) (ctx i64) (t i64)) i64
  (switch (termTag t)
    ((0  (emitLitint cw t))                                  ; TLitInt
     (1  (tuple cw (eenvLookup env (tVarNp t) (tVarNl t))))  ; TVar
     (2  (emitValueLet cw env ctx t))                        ; TLet
     (3  (emitValueIf cw env ctx t))                         ; TIf
     (4  (emitCallValue cw env ctx t))                       ; TCall
     (6  (emitValueSwitch cw env ctx t))                     ; TSwitch
     (7  (emitTuple cw env ctx t))                           ; TTuple
     (8  (emitGetfield cw env ctx t))                        ; TGetField
     (9  (emitAddrof cw ctx t))                              ; TAddrOf
     (10 (emitBuiltin cw env ctx t)))                        ; TBuiltin
    (tuple (cwcTrap cw) 0)))                                 ; TTailCall (bug)
```

Rewrite:

```
(defn emitValue ((cw i64) (env i64) (ctx i64) (t i64)) i64
  (match t
    ((TLitInt value)             (cwiIconst cw value))
    ((TVar np nl)                (tuple cw (eenvLookup env np nl)))
    ((TLet _ _ _ _)              (emitValueLet cw env ctx t))
    ((TIf _ _ _)                 (emitValueIf cw env ctx t))
    ((TCall _ _ _ _)             (emitCallValue cw env ctx t))
    ; TTailCall in value position is an elaborator bug -- tail calls
    ; should flow through emitTail, never emitValue. Trap rather than
    ; produce wrong code if it ever slips through.
    ((TTailCall _ _ _ _)         (tuple (cwcTrap cw) 0))
    ((TSwitch _ _ _ _)           (emitValueSwitch cw env ctx t))
    ((TTuple _ _)                (emitTuple cw env ctx t))
    ((TGetField tup idx)
      (let (cw1 base) (emitValue cw env ctx tup)
        (cwiLoadOff cw1 (addrOf clLoadI64Sp) base (imul idx 8))))
    ((TAddrOf _ _)               (emitAddrof cw ctx t))
    ((TBuiltin _ _ _ _)          (emitBuiltin cw env ctx t))
    ; Mandatory _ per T7 §2b; structurally unreachable because every
    ; Term variant is enumerated above. Distinct from the TTailCall
    ; arm: that arm is "elaborator bug if reached"; this arm is "Term
    ; grew a new variant we don't handle yet" (impossible at T8).
    (_                           (tuple (cwcTrap cw) 0))))
```

`emitLitint` and `emitGetfield` are inlined; both helpers are deleted.
The TTailCall arm is now explicit (it was the implicit default in the
T7 switch). The mandatory `_` arm becomes the new total-coverage
backstop. Both arms emit `(cwcTrap cw)` but for distinct reasons:
TTailCall-in-value-position is an elaborator-bug failure mode; the
`_` arm is the structural impossibility backstop. The source comments
distinguish the two so a reader doesn't think they're redundant.

**Helper inline-vs-keep decisions** (per the brief's request to spell
each out):

| Helper | LOC | Decision | Reason |
|---|---|---|---|
| `emitLitint` | 2 | **Inline** | Single-line `(cwiIconst cw value)`. No reason for a defn. |
| `emitValueLet` | 6 | **Keep** | Mid-sized but reads cleanly as a single function. Inlining would only save the call. Match arm calls with `t` still passes the whole Term — fine. |
| `emitValueIf` | 14 | **Keep** | Substantial; deep `let` chain over CodeWriter. Inlining would bloat the match. |
| `emitCallValue` | 22 | **Keep** | Largest helper; nested `if` over return type. Inlining would dominate the match arm. |
| `emitValueSwitch` | 15 | **Keep** | Substantial; CodeWriter + block chain. |
| `emitTuple` | 16 | **Keep** | Substantial; malloc + per-slot store chain. |
| `emitGetfield` | 2 | **Inline** | Single small `let` over `cwiLoadOff`. With the match arm binding `tup idx`, the inlined body is 2 lines and reads as cleanly as the helper call. The "symmetry with the others" argument the earlier draft cited isn't a strong reason: the others stay because they're actually large. Audit-folded 2026-05-16. |
| `emitAddrof` | 11 | **Keep** | Substantial; CodeWriter chain. |
| `emitBuiltin` | 5 | **Keep** | Trivial wrapper but it dispatches to `emitBuiltinDispatch`. Worth keeping for the name. |

Net helper deletion: `emitLitint`, `emitGetfield`. **This is partly
asymmetric with T7's collectRefs rewrite** — T7 inlined five helpers
because each was small (1-3 line folds); T8's mid-to-large
CodeWriter-threading helpers stay as helpers, but the genuinely small
ones (`emitLitint`, `emitGetfield`) inline by the same rule T7 used.
The principle is "size, not site count": large helpers stay; small
ones inline.

### 3.6 `emitTail` (Term, 5 + default-as-fallthrough)

Current (line 2883):

```
(defn emitTail ((cw i64) (env i64) (ctx i64) (t i64)) i64
  (switch (termTag t)
    ((2 (emitTailLet cw env ctx t))             ; TLet
     (3 (emitTailIf cw env ctx t))              ; TIf
     (4 (emitTailCall cw env ctx t))            ; TCall
     (5 (emitTailTailcall cw env ctx t))        ; TTailCall
     (6 (emitTailSwitch cw env ctx t)))         ; TSwitch
    (emitTailLeaf cw env ctx t)))               ; leaf shapes
```

Rewrite:

```
(defn emitTail ((cw i64) (env i64) (ctx i64) (t i64)) i64
  (match t
    ((TLet _ _ _ _)        (emitTailLet cw env ctx t))
    ((TIf _ _ _)           (emitTailIf cw env ctx t))
    ((TCall _ _ _ _)       (emitTailCall cw env ctx t))
    ((TTailCall _ _ _ _)   (emitTailTailcall cw env ctx t))
    ((TSwitch _ _ _ _)     (emitTailSwitch cw env ctx t))
    (_                     (emitTailLeaf cw env ctx t))))   ; leaf shapes
```

The leaf-shapes default is now the mandatory `_` arm. This is the
ideal case for the `_` mandate: there are 6 leaf shapes (TLitInt, TVar,
TTuple, TGetField, TAddrOf, TBuiltin) and rather than enumerate each
explicitly, one `_` arm captures all of them. The rewrite reads as
naturally as the existing switch.

`emitTailLet`/`If`/`Call`/`TailCall`/`Switch`/`Leaf` all stay as
helpers — same reasoning as `emitValue`'s helpers. `emitTailLeaf`'s
two-line body could be inlined but `_` arms can't bind, so the helper
call is the cleanest expression.

## 4. Universal-alias audit after T8

The brief asks to confirm the existing `*Tag`/`*Line`/`*Col` aliases
T6 kept are still load-bearing after T8. Verified against the T7
source (2026-05-16):

| Alias | Use sites (current) | Status after T8 |
|---|---|---|
| `sTag` | 30 sites | **Retained.** Most are `(if (icmpNe (sTag s) (tagSX)) ...)` shape guards in the parser, elaborator, and `(data ...)` expander. Only one site is the elabExpr switch (#4), and it's gone after T8. The 29 guard-style sites stay; `sTag` remains load-bearing. |
| `sLine` / `sCol` | 82 combined | **Retained.** Used at every `lexDie`/diagnostic site in the elaborator. None of these are switch dispatches. Untouched by T8. |
| `termTag` | 3 sites | **Becomes unused after T8.** Used only at the def site + the two switch dispatches in `emitValue` and `emitTail`. Both dispatches go away. The defn at line 1240 should be deleted as part of T8 (otherwise it's dead code). |

**Decision: delete `termTag` defn as part of T8.** It would otherwise
be an unused defn that violates the "no half-finished implementations
either" guidance. The deletion is incidental scope — same shape as
T7's deletion of `collectRefsLet/If/Switch/Call/Tuple` because
those became unreferenced.

`sTag` survives because it has many non-match call sites; T8 doesn't
touch them.

## 5. Helper inline-vs-keep summary

Per §3 per-site decisions:

- **Inlined (helper deleted):** `emitLitint`, `emitGetfield`,
  `parseExprGo` (the function itself folds into `parseExpr`).
- **Kept as named helpers:** `emitValueLet`, `emitValueIf`,
  `emitCallValue`, `emitValueSwitch`, `emitTuple`, `emitAddrof`,
  `emitBuiltin`, `emitTailLet`, `emitTailIf`, `emitTailCall`,
  `emitTailTailcall`, `emitTailSwitch`, `emitTailLeaf`.

**Why the asymmetry vs T7's collectRefs rewrite.** T7 inlined 5
helpers because each was a 1-3 line fold/recurse over Term
sub-fields; the bodies were small enough that the match arm read as
the same logic. T8's emit helpers are 5-22 LOC each, threading
CodeWriter through extensive `let` chains. Inlining them into the
match would push individual arms past 20 lines and bury the dispatch
structure. Keeping them as helpers lets each match arm be a
1-2-line dispatch.

The option-preservation lens (does keeping these helpers preclude or
make harder a future refactor?): no. They're internal,
single-call-site, and their bodies could be inlined later if a future
tier wanted to. Keeping them now isn't a commitment.

## 6. Diff budget

Estimate per site:

- `parseExprGo` rewrite: -16 LOC (delete parseExprGo) + 12 LOC (new
  inline match in parseExpr) = -4 net.
- `parseListGo` rewrite: ~0 LOC net (about the same shape).
- `parseByteListGo` rewrite: ~0 LOC net.
- `elabExpr` rewrite: ~+2 LOC (mandatory `_` arm).
- `emitValue` rewrite: +1-3 LOC (explicit TTailCall arm + mandatory
  `_` arm, minus emitLitint helper deletion).
- `emitTail` rewrite: ~0 LOC net.
- `termTag` deletion: -1 LOC.

**Total estimate: 0 to +10 LOC of net source change.** Mechanical;
the visible work is the call-site identifier substitution at the
parser sites and the explicit Term-variant enumeration at emitValue.

The diff produces ~150 LOC of *churn* (each rewritten arm is one
removed line and one added line), bookkeeping for the linear-search
auditor but well under any soft cap. No T8a/T8b split is warranted.

## 7. Out of scope

Recorded explicitly:

- `lexOneGo` byte-switch: not a `(data ...)` type.
- `cwTy` CoreType-switch: not a `(data ...)` type at T7. A future
  tier could declare `(data CoreType ...)` and convert this; T8
  doesn't.
- `lk`/`sk` integer-switches in builtin dispatch: same shape as
  `cwTy`. Future tier territory.
- Inlining the kept emit helpers — possible refactor for a later
  tier, not part of T8.
- Match-form features (nested patterns, or-patterns, guards, literal
  patterns, exhaustiveness): T9+ as established in T7's PROPOSAL.

## 8. Carry-forwards

None. Polish backlog at start of T8 is empty (T7's freeze closed it
out). The `termTag` deletion is incidental scope inside T8, not a
deferred polish item.

## 9. Audit resolutions (2026-05-16)

Both open questions resolved by audit; one finding folded in:

1. **§3.1 `parseExprGo` deletion.** Approved. The two-function shape
   existed only because the original switch needed `tag` as a separate
   parameter. With `(match t ...)` reading the tag internally, the
   helper has no purpose. Surface-symmetry argument with
   `parseListGo`/`parseByteListGo` doesn't apply because those helpers
   recurse with state, which `parseExpr` doesn't.
2. **§4 `termTag` deletion.** Approved. Genuinely unused after T8 (only
   the def + two switch sites; both switches go away).
3. **§3.5 + §5 `emitGetfield` inlining.** Audit-folded: changed from
   "Keep" to "Inline". Reasoning per the auditor: 2-line body, match
   arm binds `tup idx`, helper-call indirection costs more than it
   saves at this size. Same shape as T7's collectRefs treatment of
   small folds. The "size, not site count" rule.

## 10. Note on the option-preservation lens

§5 applies the lens to the per-helper inlining call: keeping a
helper isn't a commitment, inlining one isn't a commitment either —
the scope of the choice is "what reads cleanest now," with no
lock-in either way.

§3.1 applies it to the `parseExprGo` deletion: removing a function
that no longer earns its keep doesn't preclude reintroducing it
later if a different rewrite wants two-function structure.
Soft-deletion via the path not taken; not a hard commitment.

§4 applies it to the `termTag` deletion: deleting an unused defn is
clearly correct under the project's "no half-finished implementations"
guidance. If a future tier wants the alias back, it's a one-line
addition; the structural cost is zero.

§3.6 (`emitTail` rewrite) is the cleanest worked example of the
mandatory `_` arm earning its keep. Six leaf shapes (TLitInt, TVar,
TTuple, TGetField, TAddrOf, TBuiltin) collapse into one `_` arm that
delegates to `emitTailLeaf`. This is exactly the kind of pattern the
T7 mandate was designed to enable: the writer states "everything not
listed above goes here" once, instead of enumerating six identical
delegations. Worth preserving in the post-T8 README mirroring T7's
treatment of the option-preservation discipline.

## 11. Notes for the post-T8 commit message

A few observations from the rewrite that the commit message should
capture, so they're on file:

- **`parseByteListGo` `_` arm uses raw `getField`.** §3.3 documents
  that the `_` pattern can't bind across multiple variants, so the
  default arm reads `(getField t 1) (getField t 2)` directly to
  recover line/col for the diagnostic. The reads are correct because
  every Token variant the `_` catches (TLParen, TLBracket, TString,
  TIdent in this position) has line/col at slots 1 and 2 — Token's
  layout is uniform that way.

  This is the only site in the bulk dogfood that retains a raw
  `getField` read on a Token value. A future tier could add
  `tokLine`/`tokCol` universal aliases (mirroring `sLine`/`sCol` for
  Surface) if this site or a similar one becomes load-bearing for
  another reason; T8 doesn't.
- **Helper inlining asymmetry vs T7 isn't arbitrary.** T7's
  collectRefs inlined five helpers because each was a 1-3 line fold;
  T8's emit helpers are 5-22 LOC of CodeWriter threading and stay
  separate. The principle is "size, not site count." `emitLitint`
  and `emitGetfield` (small) inline; the rest don't.
- **Two distinct trap arms in `emitValue`.** TTailCall is an
  elaborator-bug guard (the elaborator should never produce one in
  value position); `_` is the structural-impossibility backstop
  required by T7's mandate. They share a body but mean different
  things — source comments distinguish them.
