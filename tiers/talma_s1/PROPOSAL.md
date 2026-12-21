# talma_s1 proposal: String type, shape (b) cell, literal validation, checked indexing

Staged for clearance. Nothing here builds a tier; implementation follows a
cleared proposal.

Baseline: `main` at `01d0c941139d9da1804391d25ad465257fdc0a5c` (PR #2 merged),
working tree clean. Compiler under change at implementation time:
`talma_p1b/src/compiler.talma`, 9888 lines. Seed:
`talma_p1b/frozen.clif`, 822138 bytes. Pre-feature benchmark baseline:
`talma_benchmarks/strings/RESULTS.md`. No `talma_s1` implementation exists yet.
CI runs `talma_p1b/check-step.sh` until the tier implementation PR repoints it
(`.github/workflows/ci.yml:17`).

Baseline correction: this proposal originally cited `talma_tier23`; the strings
arc bases on P1b frozen (`3277c36`). The P2 checkpoint (`p2-checkpoint-step1`,
`207e771`) is parked and excluded from the strings base; it is a sketch with no
seed or check-step script.

Evidence labelling. A load-bearing claim carries one of three labels, and each
carries its falsifier:

- **derived**: premises and step are given, checkable against the cited source
  or the stated arithmetic.
- **measured**: the command and observed output are given, with the instrument
  and the conditions. The instrument's limits are stated.
- **hypothesis**: labelled, with the observation that would settle it.

Line numbers cite `talma_p1b/src/compiler.talma` unless another file is
named. Line numbers in `talma_p1b/check-step.sh` cite that script.

The arc decisions this proposal executes are in `talma_strings/ARC-PROPOSAL.md`:
§3 (UTF-8 scalar model), §4 (shape (b) cell), §5 (checked indexing traps), §6
(tier ladder and the `s1` charter), §7 (gates and the CI repoint), §8
(asymptotic claims A1-A8), §9 (pre-feature baseline), §11 (open items).

---

## 1. Claim and scope

**One feature.** `String` is an immutable length-prefixed byte string in shape
(b). The tier provides:

- a `String` type name in surface type positions, represented as
  `Prim(String)` over the existing `CoreType.String` constructor (:692-697);
- construction from a source string literal, UTF-8 validated at compile time;
- construction from a length-checked `(ptr, len)` pair, copied without UTF-8
  validation (the arc defers runtime boundary validation to `talma_s3`);
- a `len` accessor;
- a byte accessor that traps out of bounds;
- reference-counted drop, with the poison extent of §5.

**Out of scope.** `talma_s2` views; `talma_s3` scalar iteration and the runtime
boundary validator; `talma_s4` formatting; grapheme cluster segmentation; a
growable string builder; in-place reuse of a dying string; string interpolation
as surface; the F1 lexer fix (`errNonAscii` stays unreachable, §10 item 1); any
change to `CoreType`; any change to the assembler, the gate scripts, the
workflow, or the benchmark corpus in this increment. Benchmark corpus changes
belong to the tier implementation PR, per §8.

**What this proposal does not build.** It adds no compiler code, no gate
script, no fixture, and no benchmark. Its measurements are the token scan and
the RC analogue probe recorded in §3.2, both run on the unmodified baseline.

**Scope falsifier.** A `bjq` or `bgrep` requirement in
`docs/TOOL_LANGUAGE_PLAN.md` that needs a view, iteration, formatting, or
grapheme boundary inside `s1`. None is recorded; the plan assigns the Unicode
model to the arc proposal and lists no such requirement for the first tier.

---

## 2. Representation and surface

### 2.1 Representation

**Derived from the tree, following ARC §2.4 and §4.**

- `String` is `(prim (string))`: `parseTypeIdent` (:2363-2374) gains a sixth
  literal-name arm beside the five at :2366-2370, matching a new bytes constant
  `tyStringName` (`"String\0"`, declared beside :440-444) and returning
  `(prim (string))`. There is no `vt` entry, so `vtTypeTag` (:4002-4003) assigns
  it no ordinal and user type tags do not shift.
- Cell layout, allocation base to payload:

  ```
  [rc u32@0 | type_tag u32@4 | size u32@8 | ctor_id u32@12][len i64@16][bytes...@24]
  ```

  allocated `24 + len` bytes (`malloc (iadd 24 len)`); the value is the payload
  pointer `base + 16`. Header values written by construction: `rc = 1`,
  `type_tag = 0`, `size = len + 8` (the `len` field plus the bytes), `ctor_id =
  0`. These are the A4 header offsets that `emitU32HdrStore` (:7738-7741) and
  `emitHeaderStores` (:7757-7760) use for data cells; a string cell shares that
  header and diverges in the payload.

- **Allocation path decision: a dedicated string-construction path compiled from
  Talma source in the conditional string prelude (§2.2), reached through the
  `stringCopy` builtin.** The cell is written by the prelude helper
  `talmaStrCopy` (i64 params, i64 return), which calls `malloc`, performs the
  four header stores with `storeI32` and the length with `storeI64`, calls
  `memcpy` for the payload, and returns `base + 16`. The helper's return type in
  Talma source is `i64`; callers see `String` from the builtin's type signature
  (§2.2).
  - Consequence: the compiler's `emitTuple` (:7683-7715), `emitHeaderStores`
    (:7757-7770), and `emitPayloadStores` (:7745-7750) receive no edit and are
    not used for string cells. §3 records that difference from the arc table's
    assumed effect: the arc allowed "its own emit path or an `emitTuple`
    branch", and a compiled prelude helper is its own emit path.
  - Consequence: the literal pre-pass (§2.2) and `talmaStrCopy` both pass the
    same layout constants; the layout gate G2 checks the emitted helper's
    stores against the constants in this section.
  - The Long-as-universal bridge in `tEq` (:3515-3540, `(if (ior (tIsLong a)
    (tIsLong b)) 1 ...)`) admits a `Long` value where `String` is expected and a
    `String` value where `Long` is expected, as it already does for `DataType`
    and `FnType`. This is inherited and unchanged. Fixtures in this tier do not
    rely on it.

### 2.2 Surface syntax

| operation | surface | type | lowering |
|---|---|---|---|
| type name | `String` in type positions | `Prim(String)` | `parseTypeIdent` sixth arm (:2363-2374) |
| literal | `"..."` in expression position | `String` | `lowerStringLits` pre-pass rewrites to `(stringCopy (addrOf __strlitN) n)` and adds `(bytes __strlitN "...")` |
| copy constructor | `(stringCopy src len)` | `(ptr, i64) -> String` | builtin; emits a direct call to prelude `talmaStrCopy` |
| length | `(stringLen s)` | `(String) -> i64` | builtin; emits `load.i64` at payload offset 0 |
| byte access | `(stringByte s i)` | `(String, i64) -> i64`, value 0..255 | builtin; emits a direct call to prelude `talmaStrByte` |
| drop | not user-visible | `talmaDropString` | inserted by RC through `buildDropCall` (:4901-4907), §5 |

Names `stringCopy`, `stringLen`, `stringByte`, `talmaStrCopy`, `talmaStrByte`,
and `talmaDropString` do not occur in the tree at this baseline (checked by
grep over `*.talma`, `*.sh`, `*.md`); the only existing occurrences of
`talmaDropString` are the two prose mentions in `talma_strings/ARC-PROPOSAL.md`.

**Literal construction** reuses the existing lexer (`lexString`,
`lexStringStep` :1250-1269; escapes `\n \0 \\ \"` decoded at :1271-1284). The
only expression-position string form is `SString`; `SByteList` stays rejected at
:2670. The literal pre-pass:

1. runs in `main`'s pipeline (:9875-9877) after `expandDataDecls` (:1919-1930)
   and before `injectRcPrelude` (:2204-2206);
2. walks defn bodies (expression positions only) and, for each `SString`:
   - validates the decoded bytes as well-formed UTF-8;
   - on failure calls `lexDie` with a new diagnostic (`errIllFormedLit`,
     e.g. `"ill-formed UTF-8 in string literal\0"`), which exits nonzero on
     stderr before any `.clif` is written (emission is the last step of `main`,
     :9883-9888);
   - on success replaces the node with the Surface form
     `(stringCopy (addrOf __strlitN) <byte-length>)` and appends the top-level
     form `(bytes __strlitN <the SString payload>)`;
3. picks `__strlitN` names by a counter, checking against existing data names
   so a collision cannot occur (`collectData` :2588-2607 rejects duplicate data
   names with `errDupData`, :2594-2595).

**Validation site and bound.** The validator runs in the literal pre-pass, not
in the lexer. It is a scalar-level UTF-8 check ported from the model corpus
`talma_strings/model/utf8.talma` (overlong leads, surrogate range, lead ranges,
truncated sequences) and implemented as a new compiler function `utf8Valid`.
It validates expression-position string literals only; raw `(bytes name
"...")` data payloads keep their current unvalidated
behaviour, and the F2 assembler limit on non-UTF-8 `.clif` payloads is
unchanged. A literal that passes validation is well-formed UTF-8, so its
`;@data` payload is accepted by the assembler's `fs::read_to_string`.

**Literal value semantics.** Each evaluation of a literal expression calls
`stringCopy` and allocates a fresh cell. A literal is not interned and not a
static cell, so RC treats it like any other owned `String` value (scope-end
drop, consume-inc). Interning is deferred (§10).

**Trap decision.** All string bounds failures trap by calling the existing
`exit` extern (`(extern "exit" ((code i32)) noreturn)`, declared in the RC
prelude :830) with **exit code 136**.

- 136 is the next code after the RC family's 134 (`talmaRcGuard`) and 135
  (`talmaDecRc`), both at :830. No fixture or gate in the tree uses 136 at this
  baseline (checked by grep for `exit 136` over `*.talma` and `*.sh`).
- Trapped conditions: `stringByte` with `i < 0` or `i >= len`; `stringCopy`
  with `len < 0` or `len > 4294967287`. The upper bound is derived from the
  header's `size` field being `u32` (`emitU32HdrStore` :7738-7741 stores i32 at
  header offset 8): `len + 8 <= 2^32 - 1`, so the header `size` never
  truncates. Both checks live in the prelude helpers, using the `noreturn`
  branch rule of `tcExpr`'s `TIf` arm (:6237-6241).
- The compile-time literal rejection is not a trap: it is a `lexDie` diagnostic
  with nonzero compiler exit and no `.clif` output.

**Helper bodies (decided shape).** The conditional string prelude
(`strPrelude`, a new bytes constant parsed and merged with the existing dedup
in `mergePreludeForms` :2208-2216) holds:

```
(defn talmaStrByte ((s i64) (i i64)) i64
  (if (iand (icmpGe i 0) (icmpLt i (loadI64 s)))
      (iand (loadI8 (iadd s (iadd 8 i))) 255)
      (exit 136)))

(defn talmaStrCopy ((src i64) (len i64)) i64
  (if (ior (icmpLt len 0) (icmpGt len 4294967287))
      (exit 136)
      (let base (malloc (iadd 24 len))
        (let _ (storeI32 1 base)
          (let _ (storeI32 0 (iadd base 4))
            (let _ (storeI32 (iadd len 8) (iadd base 8))
              (let _ (storeI32 0 (iadd base 12))
                (let _ (storeI64 len (iadd base 16))
                  (let _ (memcpy (iadd base 24) src len)
                    (iadd base 16))))))))))

(defn talmaDropString ((p i64)) i64 ...)   ; §5
```

and declares `(extern "malloc" ((size i64)) ptr)` and
`(extern "memcpy" ((dst ptr) (src ptr) (n i64)) ptr)`, deduped against the
program's own externs by `mergePreludeForms` (:2208-2216); `free` and `exit`
are already injected by the RC prelude (:830, :2204-2206). The helpers take
`i64` params because a `String` value is not accepted by `loadI64`/`storeI64`
(their param type is `ptr`; `tEq(String, Ptr)` is 0 with neither side `Long`),
while an `i64` term bridges to `ptr` through `tEq` (:3515-3540). Body-vs-
declared return types are not checked by `typeCheckGo` (:6162 discards the body
type; comment :3527-3530), so a helper whose body is `i64` can be called
through an `i64` signature by `stringCopy`/`stringByte`.

**Conditional injection.** The string prelude is injected only when the program
uses strings: after `expandDataDecls`, the literal pre-pass and a scan record
`usesString = 1` if any expression `SString` was lowered, or if an `SIdent`
equal to `String` or one of the three string builtin names occurs in the
expanded forms. `expandDataDecls` (:1919-1930) removes the `(data CoreType ...
(String) ...)` variant name before the scan runs (§4). Reason (derived from the
inherited gates): gates 24c, 24d, and 24e compare child emit to parent emit
byte-for-byte for non-string fixtures
(`talma_p1b/check-step.sh:939-963`, `cmp -s` at `check-step.sh:943`, `:955`,
`:962`); an unconditional string prelude changes every program's `.clif` and
would fail those gates. Side effect to note: a string-using program that omits its own
`(extern "malloc" ...)` receives the prelude's extern, so the F3 latent crash
(`docs/AUDITOR_HANDOVER.md:298`) is not triggered for string-using programs;
non-string programs keep the baseline behaviour.

---

## 3. Reader enumeration (re-derived at baseline 13062fb)

Each row records the symbol, its definition line at this baseline, and the
`s1` effect: **change** (code edit in the tier), **keep** (no edit), **bypass**
(not reached for string cells), **no edit needed** (effect achieved by another
changed site).

### 3.1 The arc table's eighteen sites

| site | line | reads | s1 effect |
|---|---|---|---|
| `emitTuple` | :7683 | arity -> `allocBytes`, header `size` | **keep.** `hdr` (:7687) keys on `tagDataType`; a `String` return is `Prim(String)`, so a string cell must not be built as a TTuple. Construction goes through `stringCopy` (§2.1); `emitTuple` is not reached for string cells. |
| `emitHeaderStores` | :7757 | writes `rc`, `type_tag`, `size`, `ctor_id` at 0/4/8/12 | **keep.** Not called for string cells; `talmaStrCopy` writes the same four offsets using `storeI32` (:7758-7760). Layout gate G2 checks the helper against this section. |
| `emitPayloadStores` | :7745 | i64 fields at `baseOff + j*8` | **bypass.** `talmaStrCopy` stores `len` at base+16 and copies bytes to base+24 with `memcpy`. |
| `minArityOf` | :2078 | smallest variant arity -> poison extent | **keep.** p2 uses its own walker (§5); the data-type path is untouched. |
| `synthDropBody` | :2096 | `minAlloc = 16 + (emitFieldBase + minArity)*8` | **keep.** p2 leaves the shared walker and its poison extent unchanged. |
| `synthVariantDropChain` | :2005 | per-field walker by declared type name | **keep, becomes active for a `String` field.** `isHeapTypeName` returning 1 makes :2012 take the DataType arm; :2016-2017 builds `synthDropName("String")` = `talmaDrop` (:402) + `String` = `talmaDropString`, the §5 walker. |
| `isHeapTypeName` | :1537-1544 | returns 0 only for the five names i8/i32/i64/ptr/noreturn, else 1 | **keep, no edit.** `String` is outside the five-name deny-list (:1538-1542), so the function already returns 1 for it and its three consumers already see the heap classification for `String`: :1750 (`synthFieldAccessor` wraps a `String`-field accessor in `talmaIncRc`), :2012 (`synthVariantDropChain` drops a `String` field), :4974 (`accessorSlotInVariant` classifies the field as heap so the T16L M2 elision recognizer agrees). |
| `buildDropCall` | :4901-4907 | FnType arm; else reads `ty` payload slots 0,1 as a name slice | **change.** Add a `Prim(String)` arm (nested `tagPrim` then `primKind == tagString` test, to avoid `primKind` on non-`Prim` as at :3495-3498) returning a `TCall` to `talmaDropString`. Without the arm, the else branch (:4905-4906) reads the `CoreType` cell's words as a name slice. |
| `buildTransmuteStores` | :4742-4751 | writes field `i` at `8*(emitFieldBase+i)` | **bypass.** String cells never enter the transmute set, and the tier adds the `tagDataType` guard that enforces it: finding M4 below. |
| `vtTypeTag` | :4002-4003 | ordinal per distinct vt type name | **keep.** `String` has no vt entry; string cells carry `type_tag = 0`; user ordinals do not shift. |
| `tagOf` | :3479-3482 | `loadI32 (isub x 4)` = header byte 12 | **keep.** `ctor_id = 0` at base+12 = payload-4. |
| `readFieldBase` | :3467 | A4 -> 0, else 1 | **keep.** Strings do not use field slots. |
| `tyIsDropTracked` | :4885-4889 | DataType or FnType | **change.** Return 1 for `Prim(String)`, with the same nested-if shape as `tIsLong` (:3495-3498) and `parseOneParam`'s noreturn test (:2518-2522). It stays the single gate for consume-inc (:5475), scope-end drop (:5556), dead-path drop (:5573), param drop (:4858), borrow-env seeding (:4831), consume-transfer classification (:4120), and unroll exclusion (:4482). |
| `typeToEmitTag` | :6755-6759 | DataType/FnType -> `tagLong`, else `primKind` tag | **change.** Map `Prim(String)` to `tagLong`. Callers then take the wide path without further edits: `emitCallValue` (:7640-7645) returns a single fresh vid; `bindParamVidsGo` (:8478-8480) selects the wide path. |
| `cwTy` | :6704-6711 | renders a `CoreType` | **change.** Add a `String` arm rendering `i64` (`clI64Name`). The `_` arm (:6711) renders `noreturn`. |
| `cwAnyTy` | :6780-6784 | DataType/FnType -> `i64`, else `cwTy (primKind ty)` | **no edit needed** once `cwTy` has the `String` arm; parameters and returns render `i64` through `cwWriteParamTypes` (:7291-7296), `cwWriteBlock0Params` (:8590-8600), `cwFnRet` (:6799-6802), and `cwDirRet` (:6808-6811). |
| `cwiCoerceFromI64` | :7239-7247 | dispatch on `typeToEmitTag` | **no edit needed** once `typeToEmitTag` maps `String` to `tagLong`; it takes the pass-through arm at :7241-7242, not the `ireduce.i8` fallback at :7247. |
| `bindParamVidsGo` | :8470-8488 | wide path for `tagLong`/`tagPtr` | **no edit needed** once `typeToEmitTag` maps `String` to `tagLong`; it takes the wide path at :8479-8480. |
| `talmaIncRc` / `talmaDecRc` | :830 | LSB test; rc at p-16; exits 134/135 | **keep.** A string cell is a headered pointer with low bit 0, so both take the cell path. No new runtime stub is needed. |

Count: four code-change sites (`buildDropCall`, `tyIsDropTracked`,
`typeToEmitTag`, `cwTy`). `isHeapTypeName` needs no edit: it returns 0 only
for the five names i8/i32/i64/ptr/noreturn and 1 for every other name, so
`String` already classifies as heap and its three consumers already see that
classification. Three rows record a behavior change without an edit:
`synthVariantDropChain` becomes active for a `String` field, while
`emitPayloadStores` and `buildTransmuteStores` are bypassed for string cells.
The rest are kept unchanged or need no edit because a changed site routes
them.

### 3.2 Findings from the re-derivation: sites the arc table missed

None of these contradicts the shape (b) decision or needs a scope decision
beyond the arc. Each is an implementation obligation and a gate in this tier;
each is recorded here because the arc table does not name it.

**M1. `parseTypeIdent` (:2363-2374) is the surface entry.** It is not in the
arc's reader table; the tier adds the sixth name arm there. `parseOneParam`
(:2494-2523) rejects only `Prim(Noreturn)` (:2518-2522), so `String`
parameters are accepted once `parseTypeIdent` recognizes the name.

**M2. `crwTerm`'s `TBuiltin` arm (:5617-5620) hardcodes the result type
`(tLong)`.** A `String`-returning builtin (`stringCopy`) would have
`TLet`-bound results typed `Long`, so `incIfBorrow` (:5475) and the scope-end
drop (:5556) would both skip it. The tier changes this arm to return
`(prim (string))` for `stringCopy`; `tcExpr`'s `TBuiltin` arm (:6254) already
gets the declared result type from `tcBuiltin`. Falsifier: `stringCopy`'s
result is never dropped (interposer LIVE > 0 on a string-construction fixture,
G7).

**M3. `paramEscapesFix`'s `TBuiltin` arm (:3793) classifies every builtin
operand as escaping.** A tracked `String` parameter used only in `stringLen`,
`stringByte`, or `stringCopy` is therefore classified escaping (:3748-3803);
the caller incs at `crwTermArgsGo` (:5722-5727) through `incIfBorrow`
(:5474-5480), and the callee inserts no drop because `placeDeadDropPT`
(:5287-5323) and `paramDropOwned` (:4853-4865) find the name present in the
body and return it unchanged. `placeDeadDropPT`'s transfer guard at :5300
(:5301 `body` on escape) also suppresses the TLet drop path. The tier adds a
borrow disposition for the operands of `stringLen`, `stringByte`, and
`stringCopy` in the `TBuiltin` arm (return 0 for those names; the operands are
read-only reads of a pointer and an index, and a ctor/store use still hits the
`TTuple`/`TBuiltin` store arm elsewhere).

Measured analogue at this baseline (the same mechanism with a `Box` parameter
in place of `String`), instrument: the `LD_PRELOAD` malloc/free interposer
written in `talma_p1b/check-step.sh:570-578`, `MFL` line = malloc count,
free count, live count. Conditions: `talma_p1b/frozen.clif` assembled with
`assembler/target/release/talma_assembler`, `cc` linked, compiler invoked under
`ulimit -v 4000000`:

```
(extern "exit" ((code i32)) noreturn)
(extern "malloc" ((size i64)) ptr)
(data Box (Mk (x i64)))
(defn useB ((b Box)) i64 (iand (loadI64 (iadd b 0)) 1))   ; builtin operand -> escape
(defn main () i32 (let b (mk 7) (let r (useB b) (exit 0))))
```

observed `MFL 1 0 1`, and `%main` emits `v1 = call fn0(v0)` (`mk`),
`v2 = call fn2(v1)` (`%talmaIncRc`), `v3 = call fn1(v2)` (`%useB`), no drop.
Control, same program with `(iand (iadd (getField b 0) 0) 1)` (a `TGetField`
on a bare TVar, which :3788-3791 classifies as borrow): `MFL 1 1 0` and no
`talmaIncRc` call. The interposer counts malloc/free calls and cannot attribute
a missing free to a site; the code read of :3793 and :5722-5727 is the
mechanism trace, and the control isolates the classifier as the difference.
Falsifier: a `String`-param function calling `stringLen` with the interposer
flat and no `talmaIncRc` in its caller before the fix; the gate G7 reversal
(remove the borrow arm, observe LIVE > 0) is the fire-on-fault arm.

**M4. `defnConsumeTransfers` (:4112-4125) gates on `tyIsDropTracked` (:4120),
not on `tagDataType`.** Once `tyIsDropTracked` returns 1 for `String`, a
one-`String`-param defn whose body matches `ctBodyShape` (:4127-4145), the
canonical `(let g param (switch (getField g 0) (<arms>) <default>))` shape
whose arms reconstruct variant constructors, can enter the transmute set
(`buildTransmuteSet` :4364-4366). `transmuteBody` (:4674) then rewrites the arm
through `buildTransmuteStores` (:4742-4751), which writes field values at
payload offsets `8*(emitFieldBase+i)` into the `String` cell (offset 0 is the
`len` field) and returns it as the arm's result. ARC §4.4 states the decision
that string cells never enter the transmute set; the code does not enforce it
through `tyIsDropTracked`. The tier adds a `tagDataType` requirement at :4120
(derived: `tagDataType` is the variant-identity predicate :4091-4125's arm
checks assume). Gate G9 asserts the exclusion and fires on its removal.
Falsifier: a `String`-param fixture of that shape whose emitted defn contains
`store.i64` into the parameter cell, or whose `len` field changes after the
call.

**M5. `collectRefs`'s `TBuiltin` arm (:7050-7051) walks args only.** The
`stringByte` and `stringCopy` emit arms emit direct calls to `talmaStrByte` and
`talmaStrCopy`; `collectRefs` must register those helper names in the fn-ref
list or `emitFnDecls` (:7334-7361) emits no `sigN`/`fnN` for the call and the
`.clif` references an undefined `fnN`. The tier adds that registration (same
shape as `emitTuple`'s malloc lookup at :7699-7703).

**M6. New builtin surface.** `isBuiltin` (:2309-2335) lists the three names;
`tcBuiltin` (:6440-6506) declares their signatures (`stringLen`: `(String) ->
i64`; `stringByte`: `(String, i64) -> i64`; `stringCopy`: `(ptr, i64) ->
String`); `emitBuiltinDispatch` (:7795-7811) dispatches to the emit arms:
`stringLen` emits one `load.i64` at payload offset 0 via `cwiLoadOff`
(:6911-6920), `stringByte` and `stringCopy` emit a direct helper call.
`elabBuiltin` (:3208-3213) already routes any name `isBuiltin` accepts
(:2709-2710).

**M7. Expression-position `SString`.** `elabExpr`'s `SString` arm (:2669)
currently dies with `errStringPos`; the literal pre-pass replaces every
expression-position `SString` before elaboration, and that arm stays as the
defensive die for an unlowered literal. `SByteList` (:2670) stays rejected.

**M8. Conditional string prelude injection.** New pass in `main`'s pipeline
(:9875-9877, beside `injectRcPrelude` :2204-2206), with a new `strPrelude`
bytes constant and the existing `mergePreludeForms` dedup (:2208-2216). The
reason is derived from inherited gates 24c, 24d, 24e
(`talma_p1b/check-step.sh:939-963`): unconditional injection changes every
program's `.clif` and fails the byte-identical child==parent comparisons.

### 3.3 The mirror hunt

The arc's standing lesson is that every enumeration misses the recognizer that
mirrors a synthesizer. The recognizers checked here, and the result:

- `typeToEmitTag`/`cwTy`/`cwAnyTy` mirror each other and the two coercion sites
  dispatch on `typeToEmitTag`; making `typeToEmitTag` and `cwTy` the changed
  sites covers `cwiCoerceFromI64`, `bindParamVidsGo`, and the renderers.
- `isHeapTypeName` is the single classifier shared by accessor-inc synthesis
  (:1750), drop-chain synthesis (:2012), and the T16L M2 elision recognizer
  (:4974). It needs no edit: it returns 0 only for the five names
  i8/i32/i64/ptr/noreturn (:1538-1542) and 1 for every other name, so `String`
  already classifies as heap and all three consumers already see the heap
  classification for a `String` field.
- `tyIsDropTracked` is the single static gate for inc and drop (:4885-4889
  comment): consume-inc (:5475), scope-end drop (:5556), dead-path drop (:5573),
  param drop (:4858), borrow-env seeding (:4831), consume-transfer (:4120),
  unroll exclusion (:4482). Its widening to `String` reaches all seven; M4 is
  the one site where the widened predicate is used as a proxy for
  `tagDataType` and needs a guard.
- `buildDropCall` mirrors the two drop-walker kinds (FnType -> closure walker,
  DataType -> per-type walker); the `String` arm is the third kind and is the
  only place a `Prim(String)` value's drop name is chosen.
- `paramEscapesFix` is the mirror on the read side of the RC pass (borrow vs
  owned) for calls and for `placeDeadDropPT`'s transfer guard; M3 is its one
  missing case for the new builtins.
- `crwTerm`'s `TBuiltin` arm is the type mirror of `tcBuiltin`'s result type;
  M2 is its divergence for `String`.
- The `talmaIncRc`/`talmaDecRc` LSB test (:830) mirrors the static
  `tyIsDropTracked` gate at runtime; it is unchanged and already handles a
  headered pointer with low bit 0.

**Falsifier for the enumeration.** A value of a `String` type whose emit, drop,
transmute, or RC path reaches a compiler site not listed in §3.1 or §3.2. The
first implementation step after clearance is a `grep` of the compiler for
`tagFnType`, `tagDataType`, `primKind`, `isHeapTypeName`, and
`tyIsDropTracked`, checked against this enumeration before any edit.

---

## 4. Fixed-point expectation

**Decision: blind (the T23/P1b shape), per ARC §6's recommendation.** `s1` does not
rewrite the compiler's own hand-rolled `(ptr, len)` pairs
(`sliceEq`, `cstrLen`, `lsSrc`/`lsOff`, `bufData`/`bufLen`).

**Derived at this baseline.** A token scan of `talma_p1b/src/compiler.talma`
(script over the file, stripping comments and string literals) finds:

- one bare `String` token, at :696, the `(String)` variant of the `(data
  CoreType ...)` declaration;
- the quoted-line split: 263 non-comment lines contain a quote; 250 are
  top-level `(bytes ...)` payloads; 10 are the extern-name lines at :164-176;
  3 are code lines whose trailing comment contains a quote (:1251, :1261,
  :1281); zero are expression-position string literals.

`expandDataDecls` (:1919-1930) replaces `(data CoreType ...)` with synthesized
defns before the `usesString` scan runs; the variant name `String` becomes the
constructor name `string` (lowercase first letter, `synthCtorName`
:1522-1525) and `tagString`. A scan of the expanded forms for an `SIdent`
equal to `String` therefore finds none in the compiler's own source, so
`usesString = 0` and no string prelude is injected into the compiler's own
`.clif`.

**Consequence for the gate set.** Self-compile exercises none of the string
emit, drop, or builtin paths; all correctness is carried by the external
fixtures (G1-G10 in §9), and the frozen seed's own gates 1-24 stay as
regression guards. The tier implementation declares blind in its freeze
document.

Expected fixed-point outputs:

- gate (8), `clif_B == clif_C`: hard gate, as in
  `talma_p1b/check-step.sh:106-108`.
- gate (5), `clif_A == clif_B`: reported as a signal (same shape as
  `check-step.sh:90-95`). With the compiler source free of string usage, the
  parent P1b compiler and the child s1 compiler should emit the same `.clif`
  for the s1 source, so the signal is expected to be `same`. A `differ` is
  investigated before proceeding; the candidate causes are a compiler-source
  construct that hits a changed emit path, for example the M4 guard
  reclassifying an existing compiler defn.

**Falsifier:** a `different` signal at (5), or a string prelude present in the
compiler's own emitted `.clif` (the `usesString` scan found a use the token
scan says is absent).

---

## 5. Poison extent

**Decision: option (p2), a separate string walker, with an extent correction
required by `talmaPoison`'s 8-byte write width.**

**Walker name and selection.** `talmaDropString`, defined in the conditional
string prelude (§2.2). The name is not arbitrary: for a `String` field inside a
user data type, `synthVariantDropChain` (:2016-2017) builds `synthDropName`
(:1515-1519) = `dropPrefix` (:402, `"talmaDrop\0"`) + `"String"` =
`talmaDropString`. For a bare `String` value, `buildDropCall`'s new
`Prim(String)` arm (§3.1) calls the same name. The walker takes `i64` for the
payload pointer, matching `talmaDropClosure`'s parameter shape (:830).

**Derived finding M9a: `talmaPoison` writes 8-byte words while `off < nbytes`
(:830), so passing the literal extent `24 + len` overruns the allocation when
`len % 8 != 0`.** The `talmaPoison` body in the RC prelude is:
`(defn talmaPoison ((base ptr) (nbytes i64) (off i64)) i64 (if (icmpGe off
nbytes) 0 (let _ (storeI64 -6148914691236517206 (iadd base off)) (talmaPoison
base nbytes (iadd off 8)))))`. For `nbytes = 27` (`len = 3`), it stores at
offsets 0, 8, 16, 24, and the store at 24 writes bytes 24..31 of a 27-byte
allocation. This is the same class of defect gate 13a recorded for a hardcoded
`minAlloc` exceeding a 24-byte Box (:2117-2118); the recorded invariant is that
the poison extent stays inside the allocation. The arc's §4.3 p2 wording
("`talmaFree` call carrying `24 + len`") cannot be executed in-bounds with this
`talmaPoison`.

**Reconciliation without changing `talmaPoison` or `rcPrelude`.** Changing
`talmaPoison` (:830) changes every compiled program's `.clif`, because the RC
prelude is injected into every program (`injectRcPrelude` :2204-2206), and
would fail inherited byte-identical gates 24c/24d/24e (same reason as §2.2).
The tier therefore keeps `talmaPoison` and `rcPrelude` untouched and does the
tail in the walker:

- `talmaDropString` calls `talmaFree` with the 8-aligned extent
  `(iand (iadd 24 (loadI64 p)) -8)` (base is `(isub p 16)`), so every 8-byte
  `talmaPoison` store stays inside the `24 + len` allocation;
- before the free, it byte-poisons the remaining `len % 8` bytes at the end of
  the cell with the same `0xAA` byte (`storeI8 170`), using a small prelude
  loop (`talmaStrPoisonTail`), so the effective poisoned extent is the full
  `24 + len` bytes.

Cost: at most 7 byte stores on a drop whose `len % 8 != 0`, O(1). Falsifiers:
an invalid write at the tail under valgrind memcheck (G5); a tail payload byte
read after drop that is not poison (G5); or `%talmaDropString`'s `.clif` passing
an extent that is not a multiple of 8 to `talmaFree`.

**Derived finding M9b: the poison pass makes the drop O(24 + len) time.** The
RC prelude's `talmaRcDebug` returns 1 (:830), so `talmaFree` runs `talmaPoison`
on every free, and `talmaPoison` steps by 8 over `nbytes`. For a string cell
under p2 the extent is `24 + len`, so the drop's poison pass is
`ceil((24 + len)/8)` iterations: the free itself is one call, and the drop's
total time is O(len) under the shipped runtime. ARC §8's A5 ("drop is O(1)")
holds for the existing fixed-extent cells whose extent is a constant multiple
of 8 (`synthDropBody`'s `minAlloc` :2119; the closure walker's constant 16 at
:830); it does not hold for variable-extent string cells. §7 records the
corrected derivation and §10 carries the question of whether performance builds
should run with `talmaRcDebug` returning 0. This is a correction of the arc's
derived cost, not a change to shape (b): the cell stays `24 + len` with the
bytes inline, and the single `free` call is unchanged.

---

## 6. RC integration

**Single gate.** `tyIsDropTracked` (:4885-4889) returns 1 for `Prim(String)`
(§3.1), flipping consume-inc and scope-end drop together as the comment
:4879-4884 states. The tier adds no drop injection outside this gate and
`buildDropCall`. `buildDropCall`'s `Prim(String)` arm (:4901-4907) returns
`(talmaDropString argTerm)`; `wrapScopeEndDrop` (:5461-5465) and
`placeDeadDropPT`/`placeDeadDrop` (:5287-5367) route through it.

**Balance obligations from the re-derivation.**

- M3: `paramEscapesFix`'s `TBuiltin` arm (:3793) must treat the operands of
  `stringLen`, `stringByte`, and `stringCopy` as borrow (return 0), or a
  function whose `String` parameter is used only in an accessor incs at the
  caller and never drops in the callee (measured analogue in §3.2).
- M2: `crwTerm`'s `TBuiltin` arm (:5617-5620) must return `(prim (string))`
  for `stringCopy`, or its result is never drop-tracked.
- M4: `defnConsumeTransfers` (:4112-4125) must require `tagDataType` on the
  parameter at :4120, enforcing ARC §4.4's exclusion of string cells from
  transmute.
- `stringCopy` and `stringByte` builtins emit direct calls to i64-param
  prelude helpers; a builtin's operands are passed to `crwTermArgs` with
  `incArgs = 0` (:5617-5620, call at :5619), so no caller-side inc is injected
  for a `String` value passed to an accessor builtin. A user function that
  calls an accessor builtin with its `String` parameter still needs M3's borrow
  classification for its own parameter.

**Sharing fixture (ARC §4.5, gate 10 shape).** A `String` value shared across
two references: balanced arm exits 0; fault arm removes the inc (or adds a dec)
and must exit 135 from `talmaDecRc` (:830). `talmaDecRc` takes `(p ptr)`
(:830) and `tEq(String, Ptr)` is 0 with neither side `Long` (:3540), so a
direct `(talmaDecRc s)` call on a `String` fails type check. The fixture uses
the shape of `talma_tier16i/test/sharing/share_fault.talma:9`: pass the
`String` through an `i64`-returning helper, for example
`(defn rawS ((s String)) i64 s)`, then call `talmaDecRc`/`talmaIncRc` on the
`i64` value; `talmaIncRc` takes `(p i64)` (:830) and accepts the `String`
argument directly through the Long bridge (:3540). Gate 10 is at
`check-step.sh:152-168`.

**Instrument expectations for strings.**

- Interposer (malloc/free counts, `check-step.sh:570-578`): a string
  construction is one `malloc` of `24 + len` and its drop is one `free`; a
  scope-flat fixture shows `MFL N N 0`. The interposer cannot attribute a
  missing free to a field or site and cannot see an overread inside an
  allocation.
- Poison trap: the payload tail, aligned and tail bytes, reads `0xAA` after
  drop within the extent `24 + len` (§5). It cannot see a read beyond the
  allocation.
- Dec-below-zero (`exit 135`, :830): fires on a dec that drives the count
  negative. It cannot see a missed inc balanced by a missed dec, nor a missed
  dec that leaves the count >= 1 (a leak).
- RC guard (`exit 134`, :830): checks the rc field at p-16 is in range. It
  cannot see a leaked but non-negative refcount.
- Transmute exclusion: M4's gate is structural (no `store.i64` into the
  parameter cell) plus a value check that the `len` field is intact.

---

## 7. Asymptotic analysis

Derived only; no measurement of the tier exists yet. Each claim states its
premises, its step, and its falsifier.

| feature | derived time | derived space | premises and step | falsifier |
|---|---|---|---|---|
| compile-time literal validation | O(n) | O(1) extra | Each of the n decoded bytes is read once; a scalar-level UTF-8 check advances 1 to 4 bytes per scalar and rejects on the first ill-formed sequence (the model decoder in `talma_strings/model/utf8.talma`). | A validator whose cost grows faster than n (measured on three literal lengths), or one that accepts an ill-formed sequence. |
| runtime literal construction | O(n) | O(n) live | One `malloc(24+n)`; four u32 header stores, one i64 len store, one `memcpy` of n bytes; per-evaluation fresh cell, no interning. | A measured allocation count other than 1 per literal evaluation, or a construction time growing faster than n. |
| `stringCopy` construction | O(n) | O(n) live | Two O(1) length compares; one `malloc(24+n)`; header/len stores; one `memcpy` of n bytes; no UTF-8 scan until `s3`. | A measured copy time growing faster than n, or an allocation count other than 1. |
| `stringLen` | O(1) | O(1) | One `load.i64` at constant payload offset 0 (`cwiLoadOff` :6911-6920). | A measured `stringLen` cost that varies with len, or an emitted instruction that reads payload bytes. |
| `stringByte` with check | O(1) | O(1) | Two compares (`i >= 0`, `i < len`), one branch to `exit 136`, one `load.i8` at payload offset `8 + i`, one mask with 255; all constant per access. | A measured access cost that varies with len, or an out-of-range access that returns a value instead of exiting 136. |
| drop (p2, shipped runtime) | O(24 + len) time; one free call | O(1) extra | `talmaDecRc` O(1); the poison pass in `talmaFree` steps over the extent by 8 because `talmaRcDebug` returns 1 (:830); the aligned part plus at most 7 tail stores; one `free`. M9b: the constant free does not make the total O(1) for variable extents. | A measured drop cost flat in len with `talmaRcDebug` returning 1 (which would mean the poison pass is not running), or a measured drop growing faster than len. |
| drop with poison disabled (`talmaRcDebug` 0, not the shipped runtime) | O(1) | O(1) | One `talmaDecRc`, one `free`, constant extent arithmetic. | A measured drop cost growing with len in such a build. |

**Compiler-pass rows (derived).** Each added or changed pass and site. S is the
node count of the expanded top-level forms, L the total literal bytes, Lit the
number of expression literals, D the existing data names; P and F are the
fixed `strPrelude` source size and form count.

| pass or site | derived time | derived space | premises and step | falsifier |
|---|---|---|---|---|
| `lowerStringLits` pre-pass | O(S + L + Lit·D) | O(Lit) form nodes plus O(Lit log Lit) bytes for the synthesized names | One walk over the expanded forms is O(S); validating a literal is O(its bytes), summing to O(L); the name check scans the D data names per literal (the linear `dataKnown` scan `collectData` uses at :2594), O(Lit·D); appending one `(bytes ...)` form per literal is O(Lit) pushes. The literal payload bytes are the lexer's decoded buffers, moved into the new forms, not copied. | A measured pre-pass cost growing faster than S + L for fixed D, a synthesized name collision that `collectData` (:2594-2595) rejects, or a second copy of the literal bytes in the pre-pass. |
| `usesString` scan | O(S) | O(1) | One walk over the expanded forms checking each `SIdent` against `String` and the three string builtin names, plus the flag from `lowerStringLits`. | A measured scan cost growing faster than S, or a program that uses strings with `usesString = 0` (compile fails with `unknown function`). |
| conditional `strPrelude` parse and `mergePreludeForms` merge | O(P + F·S) = O(S) for fixed prelude size P and form count F | O(P + F) for the parsed prelude forms and the merged list | `parseUnit (tokenize ...)` is O(P) over the fixed prelude source; `mergePreludeForms` (:2208-2216) visits F forms and calls `externDeclared` (:2190-2199) per form, which scans the program's forms in O(S); the strict `iand` at :2214 evaluates the call even for non-extern forms. Prepend is O(F). Run only when `usesString = 1`; non-string programs pay the O(S) scan only. | Compile time for a string-using program growing faster than its form count; a duplicate-extern error when the program already declares `malloc`/`memcpy` (dedup failure). |
| `paramEscapesFix` `TBuiltin` arm (:3793) | O(1) per visited `TBuiltin` node | O(1) | One name comparison per builtin node to select borrow for the three string builtins instead of the existing conservative escape; the fixpoint's nodes-per-iteration bound is unchanged. | A measured fixpoint cost growing per node beyond baseline, or a per-builtin scan of the program. |
| `defnConsumeTransfers` `tagDataType` guard (:4120) | O(1) per candidate defn | O(1) | One `tagOf` test per defn before the existing body-shape walk; `buildTransmuteSet` (:4364-4366) stays bounded by the existing GATE-B and `ctBodyShape` walks. | The guard scanning params or program state per defn, or measured transmute-set build time growing beyond baseline for the same program. |
| `tyIsDropTracked` (:4885-4889) | O(1) per type check | O(1) | One nested `tagPrim` then `primKind` tag test; every caller already calls it once per binding, param, or defn. | A measured per-binding or per-param cost growing with type size or program length, or recursion inside the predicate. |
| `crwTerm` `TBuiltin` arm (:5617-5620) | O(1) per `TBuiltin` node | O(1) | One name comparison to return `(prim (string))` for `stringCopy`; `crwTerm` stays linear in Term nodes. | A measured RC-pass cost superlinear in node count. |
| `typeToEmitTag` (:6755-6759) | O(1) per call | O(1) | One tag test on `Prim(String)` per call; callers' emit bounds unchanged. | The helper traversing a type structure or scanning the program per call. |
| `cwTy` (:6704-6711) | O(1) per rendered `CoreType` | O(1) | One additional match arm; the emit pass stays linear in emitted text. | Measured emit cost superlinear in output size. |
| `buildDropCall` (:4901-4907) | O(1) per drop call | O(1) | One nested tag test per call; called once per inserted drop. | A per-call scan of the type table or program, or measured RC-pass cost superlinear in nodes. |

**Derived and measured are separate.** The tables above are derived. The
pre-feature baseline in `talma_benchmarks/strings/RESULTS.md` is measured and
is quoted below with its conditions, not used in place of any derivation:

- machine AMD Ryzen 9 9950X3D 16-Core, 32 cores, Linux 7.3.8-378.current, Solus
  4.9 Serenity; gcc 15.2.1 20260604 at `-O0`/`-O2`; rustc 1.93.0 at `-O`;
  best-of-9 (`N = 9`); instrument `python3 time.perf_counter` around one exec;
  machine quiet at start (no process above 5% CPU); compile cap 4 GB vmem; run
  cap 32 GB vmem; time cap 60 s per process; instrument floor 0.001589 s
  (`RESULTS.md:20`, `RESULTS.md:28`);
- `wc_bytes` Talma medians 0.003687 s at 10^6, 0.031905 s at 10^7, 0.164344 s
  at 10^8; `build_fmt` Talma medians 0.015772 s at 2*10^5, 0.114241 s at 2*10^6,
  0.865435 s at 2*10^7; median ratios T/C-O2 1.30x-4.12x
  (`RESULTS.md:44-51`);
- the instrument sees process start plus run and cannot separate user from
  system time; it does not measure peak RSS (`RESULTS.md:30-32`).

**Baseline floor and the owed gap.** The committed baseline fixtures index with
raw byte arithmetic and no check (`talma_benchmarks/strings/README.md`), so
the baseline is a floor below the tier's cost, not a like-for-like comparison.
At s1 the tier re-expresses `wc_bytes` over `String` and `stringByte` (fill the
buffer as today, `stringCopy` into a `String`, fold with `stringByte`, drop)
and measures it against the committed raw-buffer `wc_bytes` baseline. The owed
gap is the s1 medians against the committed pre-feature medians on the same
machine, instrument, flags, quiet check, three or more sizes, caps, and
best-of-N. `build_fmt` stays the committed raw-buffer fixture at s1, because
s1 has no formatting or growable builder (formatting is `s4`'s work); its
baseline row is unchanged and is not a String comparison at s1. The new
`str_ops` workload covers construction from the input buffer with `stringCopy`
and from literals, the checked `stringByte` fold, and drop, with committed C
and Rust peers at `-O0`/`-O2` and `-O` and the same output-equality check. No
performance claim is made in this proposal.

**A5 qualification.** ARC §8 A5 claims drop is O(1) and names as its falsifier
"a measured drop whose cost depends on `len`, which would mean the bytes are
not inline". Under the shipped runtime, the drop's poison pass depends on `len`
while the bytes remain inline (M9b). The arc's conclusion about the cell shape
is unaffected; the cost claim is qualified in the table above and carried in
§10.

**A6 and A7 placement.** A6 (the check adds a constant per access) and A7
(shape (b) against shape (a) on the JSON string corpus) are hypotheses for the
first tier to test; §8 states each test, its instrument, and its falsifier.

---

## 8. Measurement plan

### 8.1 Benchmark corpus extension (tier implementation and freeze)

`talma_benchmarks/strings/` keeps its two committed workloads (`wc_bytes`,
`build_fmt`) and adds a strings workload, `str_ops`. At s1:

- `wc_bytes` is re-expressed over `String` and `stringByte`: fill the buffer
  as today, `stringCopy` into a `String`, fold with `stringByte`, drop. It is
  measured against its committed raw-buffer baseline;
- `build_fmt` stays the committed raw-buffer fixture at s1, because s1 has no
  formatting or growable builder; formatting is `s4`'s work. Its baseline row
  is unchanged and is not a String comparison at s1;
- the new `str_ops` constructs `String` values from the input buffer with
  `stringCopy` and from literals, folds the bytes through `stringByte` (the
  checked accessor), and drops them; the Talma fixture takes its size from a
  source constant as the existing fixtures do (P1b has no argv access until
  phase 1 item 2). It has committed idiomatic C and Rust peers with the same
  output; C at `-O0` and `-O2`, Rust at `-O`;
- the owed gap is computed as the s1 medians against the committed pre-feature
  medians on the same machine, instrument, flags, quiet check, three or more
  sizes, caps, and best-of-N; the baseline's raw byte arithmetic with no check
  is a floor;
- the benchmark script follows the existing `talma_benchmarks/strings/run.sh`
  rules: builds the tier's compiler (during implementation, the bootstrap child
  B; at freeze, `talma_s1/frozen.clif`), checks raw stdout equality of Talma,
  C-O0, C-O2, and Rust with `cmp` before timing, checks for a process above 5%
  CPU and refuses to record numbers when busy, times best-of-N with N recorded,
  reports minimum, median, and population variance per cell, uses at least
  three input sizes, and applies 32 GB vmem and 60 s per-process caps
  (`talma_benchmarks/strings/README.md`, `RESULTS.md:12-28`);
- `RESULTS.md` is regenerated by the script with the conditions and commands
  recorded; the tier's benchmark matrix (`BENCHMARK_MATRIX.md`) is updated in
  the implementation PR (`docs/PERFORMANCE_DISCIPLINE.md` "Gates").

### 8.2 Instruments, and what each cannot see

| instrument | command / form | measures | cannot see |
|---|---|---|---|
| malloc/free interposer | `check-step.sh:570-578` `LD_PRELOAD` (`MFL malloc free live`) | allocation and free counts, bytes requested by construction | a missing free's site or cause (ARC §2.3); an overread inside an allocation |
| poison trap (`talmaPoison` :830) | drop a string, read the payload tail | poison writes and reads within the extent | reads past the allocation; a missed poison when the read address is outside the extent |
| dec-below-zero (`exit 135`, :830) | sharing fault fixture | a dec driving the count negative | a missed inc and missed dec pair; a leak leaving rc >= 1 |
| RC guard (`exit 134`, :830) | every inc/dec | rc field out of range | a non-negative leaked rc |
| `perf stat` / `perf record` | `perf stat -e cycles,instructions,cache-misses,branch-misses` and a sampled profile at the largest `str_ops` size, on the quiet measurement machine | cycles, retired instructions, cache misses, branch misses, sampled hot sites | paths shorter than the sample window; permission on shared CI runners; no RC or heap correctness |
| valgrind memcheck | `valgrind --leak-check=full` over the s1 fixtures | invalid reads and writes, definite leaks, the M9a tail overrun | an RC imbalance that leaves cells reachable at exit without free; its slowdown bars timing claims |
| peak RSS | per-run `wait4`/`getrusage` `ru_maxrss` in the benchmark script, in a separate pass from timing | kernel maximum resident set size per process | attribution of RSS to a phase; loader/runtime baseline; not a timing instrument |

`docs/PERFORMANCE_DISCIPLINE.md`'s triad (interposer, poison, dec-below-zero,
header guard) and the fixed-point gate remain in the tier's `check-step.sh`;
none replaces a measurement, and no measurement replaces a derivation.

### 8.3 A6: the check's constant cost

Hypothesis: the checked accessor adds a constant per access (ARC §8 A6). Test:
the same byte-fold loop at the same sizes measured twice on the same machine
and build: once as the s1 re-expression of `wc_bytes` over `String` with
`stringByte`, once as the committed raw-buffer `wc_bytes` fixture (raw
`loadI8`, no check). Measure `perf stat` retired instructions per byte and wall
time for both. The `stringByte` path performs two compares, one conditional
branch, one `load.i8` at payload offset `8 + i`, and one mask with 255; the
unchecked loop performs one `load.i8` and the same mask, so the expected delta
is the check's constant. Falsifier: a measured throughput drop larger than the
check's constant allows, or an instruction-count delta per access that varies
with the string length; either points at a missed optimization or a
non-constant check.

### 8.4 A7: shape (b) against shape (a) on the JSON string corpus

Hypothesis (ARC §8 A7): shape (b)'s total cost on `bjq`'s string round trip is
below shape (a)'s, because it is one allocation per string instead of two.
Test: a JSON-shaped corpus of string values measured with two fixtures on the
same input, same machine, same compiler (the s1 compiler):

- shape (b): `String` values via `stringCopy`/literals, byte access, drop;
- shape (a): a user data type `(data StrA (Mks (len i64) (p ptr)))` with a
  separate `malloc(len)` payload and an explicit `free` of the payload in the
  drop path. This is benchmark code in the fixture; it adds no language
  support and no shape (a) emit path to the compiler.

Measure under the interposer: malloc count, free count, and requested bytes per
string (expected shape (b): 1 malloc, `24 + len`; shape (a): 2 mallocs,
`32 + len` for the cell and raw payload), and wall time on the corpus. Also
report peak RSS for the live-set corpus. Falsifier (from ARC §8 A7): shape (a)
with fewer total allocations or a smaller wall time on the corpus; that refutes
the shape (b) decision for that workload and is a STOP-and-surface result.

### 8.5 Peak RSS

`RESULTS.md` records that peak RSS is not measured (`ARC §11 item 6`; the
earlier two workloads allocate once and hold no large live set). `str_ops` and
the A7 JSON corpus allocate per string and hold a live set, so the tier's
benchmark script adds a per-run peak RSS reading. Decision: a dedicated pass
that runs each binary once per size under a `wait4`-based wrapper recording
`ru_maxrss` (KiB), reported as a separate column, not as a timing run. Limits:
`ru_maxrss` is the kernel's maximum resident set size including the loader and
runtime; it does not attribute RSS to a phase or a per-string cost. The five
older workloads in the existing matrix stay unmeasured for RSS and record the
same reason.

---

## 9. Gate plan

Every new gate has a positive arm (the feature fires and an observable would be
absent otherwise) and a fire-on-fault arm (a `sed` drop with the
match-nonempty assertion, or a CLIF-level change, that must make the gate
fail). The `sed` idiom is `check-step.sh:492-493` and `check-step.sh:545-547`:
`sed ... "$SRC" > "$SCRATCH/x.talma"` followed by
`if cmp -s "$SRC" "$SCRATCH/x.talma"; then fail "... sed matched nothing ..."`.
The gates live in `talma_s1/check-step.sh`, written in the implementation PR.

| gate | positive arm | fire-on-fault arm |
|---|---|---|
| G1 literal validation | a well-formed multi-byte literal (`C3 A9` written as raw bytes in a fixture) compiles with exit 0, writes a non-empty `.clif`, assembles, runs, and reports len 2 and bytes 195 and 169 | raw `0x80`, `C0 AF`, `ED A0 80`, and a truncated lead `E2 82` are each rejected nonzero with empty stdout (no `.clif` written); a `sed` that neuters the `utf8Valid` call in the literal pre-pass (match-nonempty) rebuilds the compiler and makes the `0x80` fixture compile with exit 0 |
| G2 cell layout | a runtime layout fixture constructs a 3-byte string and reads `rc`, `type_tag`, `size`, `ctor_id` at payload offsets -16, -12, -8, -4 with `loadI32` and `len` at payload offset 0 with `loadI64`, asserting 1, 0, 11, 0, 3 and the three bytes 195, 169, 65. Because `loadI32`/`loadI64` take `ptr` and `tEq(String, Ptr)` is 0, the fixture first converts the `String` to `i64` through an `i64`-returning helper (the `raw` shape of `talma_tier16i/test/sharing/share_fault.talma:9`) or `(iadd s 0)` | a `sed` over the `strPrelude` text in `compiler.talma` that changes the allocation bias 24 or the size bias 8 (match-nonempty) makes the runtime layout assertions fail: `size` reads 7 instead of 11, or the short allocation gives wrong reads / a valgrind invalid access |
| G3 checked indexing | index every byte of a multi-byte string including first and last; values match (for `C3 A9 41`: 195, 169, 65); exit 0 | `i = len`, `i = len + 5`, `i = -1`, `i = -100` each exit 136; a `sed` that removes the bounds compare in `talmaStrByte` (match-nonempty) rebuilds and the out-of-bounds fixture no longer exits 136 |
| G4 copy-constructor length bounds | `(stringCopy p 0)` constructs an empty string (len 0, drop flat); `(stringCopy p n)` with a valid buffer copies its bytes | `len = -1` and `len = 4294967288` each exit 136; a `sed` that removes the length-bound compare (match-nonempty) makes the negative fixture no longer exit 136 |
| G5 drop and poison extent (p2) | a 3-byte string drops at scope end: interposer `MFL` flat (1 malloc, 1 free, LIVE 0); valgrind memcheck reports no invalid write; a tail read after drop returns 0xAA (170) for the aligned and tail bytes; `%talmaDropString` passes an extent that is a multiple of 8 to `talmaFree` | a `sed` over the `strPrelude` text that sets the walker's extent to a smaller constant (e.g. 24) or removes the tail poison (match-nonempty) makes the tail read return a non-poison value |
| G6 sharing (gate 10 shape) | a shared `String` value balanced arm exits 0; no dec-below-zero fire | fault arm (inc removed or an extra dec) exits 135 from `talmaDecRc` (:830) |
| G7 interposer flatness and leak backstop | constructing, accessing, and dropping N strings exits 0 with `MFL N N 0` (one malloc per construction) | a `sed` that removes the M3 borrow arm in `paramEscapesFix` (:3793) or the `buildDropCall` String arm (:4901-4907) (match-nonempty) rebuilds the compiler and the same fixture shows LIVE > 0 |
| G8 non-self-supplied runtime drop fixture (gate 9 shape) | a non-compiler program with `(extern "malloc" ...)`, a `String` value, and a `(data ...)` with a `String` field compiles, links, and exits the expected code; a second arm that omits `malloc`/`memcpy`/`exit` also compiles (prelude injects them, deduped) | a `sed` that disables the conditional string prelude injection (match-nonempty) makes the fixture fail to compile with `unknown function` (`talmaDropString` or `talmaStrCopy`) |
| G9 transmute exclusion (M4) | a one-`String`-param defn in the canonical consume-transfer body shape is not transmuted: no `store.i64` into the parameter cell in the emitted defn, and the string's `len` and bytes are intact after the call; interposer flat | a `sed` that removes the `tagDataType` guard in `defnConsumeTransfers` (:4120) (match-nonempty) rebuilds and the structural or value check fails |
| G10 `String` field in a user data type | `(data W (Mk (n i64) (s String)))` constructs, reads the field through the synthesized accessor, drops the outer value; `%talmaDropW` contains `talmaDropString`; interposer shows 2 mallocs and 2 frees, LIVE 0; the field's bytes and len are intact | a `sed` that injects an explicit `String -> 0` branch in `isHeapTypeName` (:1537-1544) before the final `1` (match-nonempty; no String arm exists to edit) removes `talmaDropString` from `%talmaDropW` and the interposer shows LIVE 1 (the string cell leaks) |

**Inherited gates.** All of gates 1-24, the R1/R2/T22/T23 blocks, and the P1a
F0-F7 and P1b F0-F8 regression guards from `talma_p1b/check-step.sh`, unmodified,
as regression guards: no threshold loosened, no case deleted. Gate 24h is
already an info skip in the P1b gate
(`talma_p1b/check-step.sh:1002-1003`: `skipped — parent==child emit (24f)
implies identical perf`), so no wall-clock timing assertion runs in the
inherited gate set. Gate 10 (sharing, `check-step.sh:152-168`), gate 13
(poison, `check-step.sh:224-252`), gate 21 (interposer flatness,
`check-step.sh:565-701`), gate 22 (A4 header, `check-step.sh:706-729`), and
gates 24c/24d/24e (child==parent byte-identical, `check-step.sh:939-963`) are
the direct regression anchors for this tier's changes.

**Fixed point.** Gate (8) `clif_B == clif_C` is a hard gate; gate (5)
`clif_A == clif_B` is reported and expected `same` (§4).

**Model corpus at freeze.** `bash talma_strings/model/run.sh` exits 0 with six
PASS lines and three rule-drops caught (the arc's standing discipline for every
strings tier; the corpus is unchanged by this tier).

**CI repoint and gate 24h.** CI currently runs `talma_p1b/check-step.sh`
(`.github/workflows/ci.yml:17`). The tier implementation PR repoints that line
to `talma_s1/check-step.sh`, in the same PR as the tier (ARC §7). The P1b gate
has no wall-clock timing assertion: its gate 24h is already an info skip at
`talma_p1b/check-step.sh:1002-1003` (after gate 24f's byte-identity check), so
the inherited gate set runs deterministic correctness gates only. Shared CI
runs the correctness gate; wall-clock timing assertions remain quiet-machine
and freeze measurements with the profiling instruments required by
`docs/PERFORMANCE_DISCIPLINE.md`. No threshold or profiling requirement
changes. ARC §11 item 8 records the policy resolution and the historical run
data (PR #1 runs 50379155339 and 50379880712 measured 1.38x on the shared
runner; main push run 50339072666 measured 1.74x on the earlier tree).

---

## 10. Deferred and open items

Carried from ARC §11, each with its s1 status:

1. **F1 is unfixed and unowned.** `errNonAscii` stays unreachable in the lexer
   (:1265); `s1` validates literals in its own pre-pass instead and does not
   edit the lexer's check. The F1 reproducer remains ARC §2.1; it belongs to a
   tier that touches the lexer.
2. **Poison extent on string cells.** Discharged by §5 with p2 plus the M9a
   aligned-extent and byte-tail correction. Implementation and gates G5/G7
   carry it.
3. **String `type_tag` value.** `0`, written at header byte 4 by `talmaStrCopy`
   (§2.1); no runtime reader consumes `type_tag` today.
4. **Whether `bjq` rejects noncharacters.** Deferred to `bjq`.
5. **The `Result` interaction with trapping indexing.** Phase 1 item 3
   revisits it; the trap code 136 is the only new interface.
6. **Peak RSS is not measured by `RESULTS.md`.** §8.5 adds a per-run peak RSS
   instrument for `str_ops` and the A7 corpus; the five older workloads remain
   unmeasured for RSS with the same recorded reason.
7. **The five older workloads have no committed C or Rust peers.** Out of
   scope; unchanged.
8. **Gate 24h on shared CI is resolved by the P1b base.** CI runs the P1b
   correctness gate, whose gate 24h is already an info skip after gate 24f's
   byte-identity check (`talma_p1b/check-step.sh:1002-1003`); wall-clock timing
   assertions remain quiet-machine/freeze measurements with the required
   profiling instruments (`docs/PERFORMANCE_DISCIPLINE.md`). No threshold
   changed; the tier implementation PR repoints CI to `talma_s1/check-step.sh`.

New items from this proposal:

9. **The runtime's `talmaFree` poison pass is O(nbytes)** because
   `talmaRcDebug` returns 1 (:830); a string drop is O(24 + len) time with the
   poison pass on. Whether performance builds should run with `talmaRcDebug`
   returning 0, and whether `talmaPoison` should be generalized to a byte tail
   instead of the walker's tail loop, are runtime changes that affect every
   program's `.clif`; both are deferred to a runtime tier or a project-level
   perf decision. M9b.
10. **`talmaPoison` writes 8-byte words while `off < nbytes` (:830)**, so an
    extent that is not a multiple of 8 overruns the allocation (M9a). The
    walker's aligned extent plus tail byte-poison stays in bounds without
    touching `rcPrelude`; a general fix in `talmaPoison` (byte tail loop for
    every caller) is deferred because changing `rcPrelude` changes every
    program's `.clif` and inherited gates 24c/24d/24e compare child and parent
    byte-for-byte.
11. **The `usesString` scan is conservative.** An `SIdent` equal to `String` or
    to a string builtin name triggers the string prelude even if the program
    never constructs a string; this is a false positive with a harmless cost
    (a few extra prelude functions and `malloc`/`memcpy` extern declarations in
    that program's `.clif`). A false negative would need a surface spelling of
    the type or of a builtin that the scan does not list; the scan's name list
    is exactly `String`, `stringCopy`, `stringLen`, `stringByte`.
12. **The Long-as-universal bridge (`tEq` :3515-3540) admits an `i64` where a
    `String` is expected and a `String` where an `i64` is expected.** Inherited,
    unchanged by this tier, and not relied on by the fixtures; recorded so a
    later tier does not mistake it for a string-specific guarantee.

---

## Discipline carried into the tier implementation

- Freeze bar includes `bash talma_strings/model/run.sh` at green.
- Every new cell layout reader has its file:line in §3 before any edit, and the
  grep of the mirror list in §3.3 runs before implementation begins.
- Every RC claim is fired under the interposer, the poison trap, and the
  dec-below-zero trap, with the fault arm shown to fire on an induced fault.
- The tier declares its fixed-point expectation (blind, §4) before
  implementation.
- No performance claim without the command, the conditions, and the
  instrument's limits.
