# talma_s2 proposal: non-copying byte views over String

Staged for clearance. This increment adds only this proposal; the later
implementation PR adds `talma_s2/src/compiler.talma`, gates, fixtures,
benchmarks, results, and the frozen seed.

Baseline: `main` at `36731842a59f270696370412e2b022b1d193ca58`, working tree
clean before this document. `talma_s1/src/compiler.talma` is 10219 lines;
`talma_s1/frozen.clif` is 862819 bytes with sha256
`59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d`;
`talma_s1/PROPOSAL.md` is 896 lines; `talma_s1/check-step.sh` is 1515 lines;
`talma_s2/` did not exist. CI runs `bash talma_s1/check-step.sh`
(`.github/workflows/ci.yml:17`). The pre-feature benchmark baseline is
`talma_benchmarks/strings/RESULTS.md`; s1 results are `talma_s1/RESULTS.md`.

Evidence labels: a load-bearing claim is **derived** (premises and step
given), **measured** (command, instrument, conditions, and limits given), or
**hypothesis** (with the observation that would settle it). Every load-bearing
claim carries a falsifier. Line numbers cite
`talma_s1/src/compiler.talma` unless another file is named.

---

## 1. Claim and scope

**One feature.** `StringView` is an immutable byte range over an existing s1
`String`, created without copying payload bytes, with bounds-checked indexing
and an owning RC reference to its `String` owner. The tier provides:

- a surface type name `StringView` in type positions, represented as
  `Prim(CoreType.StringView)` with a new appended `CoreType` variant;
- construction from a `String`: `(stringSlice s off len)` -> `StringView`;
- construction from another `StringView`: `(viewSlice v off len)` ->
  `StringView`;
- length: `(viewLen v)` -> `i64`;
- checked byte access: `(viewByte v i)` -> `i64`, value 0..255, trap exit 136;
- owning RC ownership of the owner `String` cell and a `talmaDropStringView`
  drop walker selected by `buildDropCall` and by user data field drop chains.

**What this tier does not build.** `talma_s3` scalar iteration, runtime
boundary validation, scalar decoding, or grapheme work; `talma_s4` formatting;
a growable builder; in-place reuse or transmute of strings or views; string
interpolation; a general borrow/lifetime checker; an unsafe/raw-pointer
surface beyond `extern`; changes to `CoreType.String` or s1's `String` cell
layout; the F1 lexer fix; changes to `assembler/` unless a concrete F2-class
constraint is measured (none is needed; all arbitrary bytes in fixtures are
built with `storeI8`); `Result` machinery; and changes to `STATE.md`.

**Split recommendation.** One implementation PR is recommended, matching the
s1 precedent (one PR delivered compiler, gates, benchmark, results, freeze
seed, and CI repoint). The s2 bound is: one appended `CoreType` variant, one
conditional view prelude with four helper functions, four new builtins
(none with existing names), one new drop walker name, reader edits at the
sites enumerated in §6, one benchmark workload with C and Rust peers, and
the s2 gate set in §10. If the auditor requires a split: **s2a** covers the
view type, `stringSlice`, `viewLen`, `viewByte`, ownership/drop, gates, and
benchmark; **s2b** adds `viewSlice` and its composition/bounds gates. The
representation and helper definitions do not change between s2a and s2b;
`s2b` adds one builtin, one helper function, and the view-of-view gates. No
prerequisite compiler change outside s2 is named.

**Scope falsifier.** A requirement in `docs/TOOL_LANGUAGE_PLAN.md` phase 1
item 1 that needs scalar iteration, validation, formatting, or grapheme
clusters inside s2, or a reader that cannot be covered by the §6 sites
without a general borrow/lifetime feature. None is recorded; the plan assigns
those works to s3 and s4.

---

## 2. Pre-flight findings and baseline

### 2.1 Measured baseline facts

Measured at `main` before writing this proposal:

```
$ git rev-parse HEAD
36731842a59f270696370412e2b022b1d193ca58
$ wc -l talma_s1/src/compiler.talma
10219 talma_s1/src/compiler.talma
$ wc -c talma_s1/frozen.clif
862819 talma_s1/frozen.clif
$ sha256sum talma_s1/frozen.clif
59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d  talma_s1/frozen.clif
$ wc -l talma_s1/PROPOSAL.md talma_s1/check-step.sh
896 talma_s1/PROPOSAL.md
1515 talma_s1/check-step.sh
$ ls talma_s2
ls: cannot access 'talma_s2': No such file or directory
```

CI line verified: `.github/workflows/ci.yml:17` is
`- run: bash talma_s1/check-step.sh`. `talma_s1/frozen.clif` is the s1 seed;
the s1 proposal §4 records a blind fixed point and the s1 freeze record
reports gate (5) `same`, gate (8) `clif_B == clif_C`, and no string prelude
functions in the compiler's own `.clif`.

### 2.2 Token scan for fixed-point evidence

Measured on `talma_s1/src/compiler.talma` with comments and string literals
stripped (the same shape as the s1 proposal §4 scan):

```
$ python3 - <<'PY'
import re
s=open('talma_s1/src/compiler.talma').read()
out=[]; i=0
while i<len(s):
    c=s[i]
    if c==';':
        while i<len(s) and s[i]!='\n': i+=1
        continue
    if c=='"':
        i+=1
        while i<len(s):
            if s[i]=='\\': i+=2; continue
            if s[i]=='"': i+=1; break
            i+=1
        out.append(' '); continue
    out.append(c); i+=1
t=''.join(out)
toks=re.findall(r'[A-Za-z_][A-Za-z0-9_-]*', t)
for name in ['String','stringCopy','stringLen','stringByte','StringView',
             'stringSlice','viewSlice','viewLen','viewByte','talmaStrView',
             'talmaViewSlice','talmaDropStringView','talmaViewByte',
             'stringView']:
    print(name, toks.count(name))
PY
String 1
stringCopy 0
stringLen 0
stringByte 0
StringView 0
stringSlice 0
viewSlice 0
viewLen 0
viewByte 0
talmaStrView 0
talmaViewSlice 0
talmaDropStringView 0
talmaViewByte 0
stringView 0
```

The one `String` token is the `(String)` variant of `(data CoreType ...)`
at `:709`, removed by `expandDataDecls` (`:1939-1943`) before the
`formsUseString` scan (`:2484-2485`). s1's `cwTy` avoids a `(String)` match
arm by testing `tagOf ty == tagString` before the match (`:6991-6993`), and
`parseTypeIdent` compares the surface identifier against the bytes constant
`tyStringName` (`:454`, `:2611-2624`). The candidate view names count zero in
the s1 compiler source; the s2 implementation must keep them zero in defn
bodies (the `CoreType` data variant is removed before the scan, and helper
names are bytes constants, not SIdents).

### 2.3 s1 findings carried into this design

- **A7 length sensitivity (measured, s1 `RESULTS.md` §A7 and
  `FREEZE_READINESS.md`):** `stringByte` emits one direct helper call to
  `talmaStrByte` per access; A6 measured the delta at 18.8 retired
  instructions/byte. On a longer-string corpus shape (a) wall time was lower,
  while on the documented short-key corpus shape (b) was lower; the
  qualification attributes the reversal to the helper-call emission plus the
  M9b poison pass, not to the cell shape. s2's view byte access emission is
  addressed in §4.2 and §9.3.
- **M9b (derived, s1 proposal §5/§7; measured s1 results include it):**
  `talmaRcDebug` returns 1 (`rcPrelude` `:843`), so `talmaFree` runs
  `talmaPoison` over the passed extent for every free. An owner string's
  final free costs O(24 + len) under the shipped runtime.
- **M9a (derived, s1 proposal §5):** `talmaPoison` writes 8-byte words while
  `off < nbytes`; variable-extent callers pass an 8-aligned extent and
  byte-poison the tail. `talmaDropString` does this; a fixed 40-byte view
  cell is a multiple of 8 and needs no tail handler.
- **F1 (measured in ARC §2.1):** `errNonAscii` in the lexer is unreachable;
  s1 validates literals in `lowerStringLits`, and s2 does not edit the
  lexer.
- **F3 (derived/measured, ARC §2.3 and `docs/AUDITOR_HANDOVER.md:377`):** a
  `(data ...)` form in a program without `(extern "malloc" ...)` crashes the
  compiler (exit 139). Every s2 fixture that declares a data form declares
  the extern, and the view prelude is only injected for programs that use
  view names.
- **Long-as-universal bridge (derived, `tEq` `:3787-3805`):** `tEq` admits
  `i64` where another type is expected and vice versa when either side is
  `Prim(Long)`. Inherited and unchanged; s2 fixtures do not rely on it.
- **G5 CI host condition (measured in s1 implementation):** the GitHub
  runner lacks `valgrind`; s1 G5 runs memcheck when present and prints an
  info skip otherwise. s2 inherits this condition. The local freeze gate
  runs valgrind.

### 2.4 Re-derivation of the s2 baseline premise

ARC §6 says s2 adds a view over a string, `(offset, length)`, that traps out
of bounds and does not copy, and that its representation is where shape (b)'s
cell earns or loses its keep: a view over an inline-bytes cell is a pointer
plus an offset into the same allocation, and the owner stays the original
cell. The s1 tree supports this premise: `String` is `Prim(String)` over
`CoreType.String` (`:705-710`, `:2611-2624`), the string cell is shape (b)
(`rc:u32@0`, `type_tag:u32@4`, `size:u32@8`, `ctor_id:u32@12`, `len:i64@16`,
bytes at base+24; `talmaStrCopy` in `strPrelude` `:850`), and byte access
loads `load.i8` at `s + 8 + i` after an i64 length load. No premise in
`ARC-PROPOSAL.md` §6 for s2 is contradicted. No STOP condition in this
charter's §6 holds.

---

## 3. Representation decision

### 3.1 Value representation: A4-headered 40-byte view cell

**Chosen: an A4-headered cell of 40 bytes with three i64 payload fields.**

```
base + 0   rc        u32 = 1
base + 4   type_tag  u32 = 0
base + 8   size      u32 = 24
base + 12  ctor_id   u32 = 0
base + 16  owner     i64 = String payload pointer (owned RC reference)
base + 24  bytes     i64 = absolute pointer to first view byte
base + 32  view_len  i64 = view length
```

- Allocation: `malloc(40)`; returned value is the payload pointer
  `p = base + 16`; `size = 24` is the payload byte count `3 * 8`; alignment
  is the allocator's alignment with all fields at 8-byte offsets.
- `type_tag = 0`: the view is `Prim(CoreType.StringView)`, not a `vt` type;
  `vtTypeTag` assigns no ordinal. No runtime reader consumes `type_tag`
  today (ARC §11 item 3); the field is defined and remains 0.
- `ctor_id = 0`: `tagOf` (`:3728`) on a view would read header byte 12, and
  no pattern match operates on `StringView`.
- `owner` is the s1 `String` payload pointer `s` (the cell's base is
  `s - 16`). Holding a view means holding one RC reference to the string
  cell. Dropping the view calls `talmaDropString` on `owner` once on the
  last view reference.
- `bytes` is the absolute address of the view's first byte:
  `owner + 8 + offset` (s1 bytes begin at `owner + 8`; s1 `talmaStrByte`
  loads at `s + 8 + i`, `strPrelude` `:850`). For an empty view at
  `offset == owner_len`, `bytes = owner + 8 + owner_len` points one past the
  last owner byte and is never dereferenced (`view_len = 0`, `viewByte`
  traps).
- `view_len` is the view's byte count; it is nonnegative and bounded by the
  owner length at construction.

**Header relation to shape (b).** The view shares the A4 header offsets
0/4/8/12 with the s1 string cell (`emitHeaderStores` `:8055`, `talmaStrCopy`
`:850`) and diverges in the payload: three i64 fields instead of `len` plus
bytes. A view cell is not constructed through `emitTuple` (`:7981`): that
function's `hdr` partition keys on the declared return type being a
`DataType`; the view builtin's result type is `Prim(StringView)`, so
`emitTuple` is not reached for view cells. The view is built by a prelude
helper using explicit `storeI32`/`storeI64`, as `talmaStrCopy` is. The
helper does not use `readFieldBase` (`:3716`), `emitHeaderStores`, or
`emitPayloadStores` (`:8043`); view payload reads use constants 0/8/16 below
`p`.

**Rejected representation options.**

- **Headerless pair/tuple `(owner, offset, len)`:** `talmaIncRc`/`talmaDecRc`
  (`:843`) read `rc` at `p - 16` and apply the LSB test; a headerless value
  has no `p - 16` header, so it cannot be reference-counted. A headerless
  non-owning pair cannot enforce the owner's lifetime (there are no
  lifetimes or borrow checking in Talma). Copying a headerless owner pointer
  without an RC mechanism gives either double-drop or dangling reads.
  Rejected.
- **Non-owning headered view carrying only a raw byte pointer and length:**
  a view that outlives the string binding reads freed or poisoned memory; the
  existing type system has no lifetime or escape check that prevents it, so
  this option is unenforced and unsafe. Rejected.
- **Owner pointer plus offset plus length (no absolute byte pointer):**
  correct and owning, but `viewByte` would load three fields and add
  `owner + 8 + offset + i` per access. Storing `bytes` plus `owner` plus
  `view_len` keeps the owning reference and makes byte access two loads
  (`bytes`, `view_len`) plus one address add. Rejected as the slower layout;
  view-of-view also composes in one pointer add.
- **Headerless `DataType` view:** would require a user-visible data
  declaration whose fields a user could forge (arbitrary owner/bytes/len out
  of bounds), violating the checked-bounds invariant, and would consume a vt
  ordinal. Rejected.

**Falsifier for the layout claim.** A view constructed by `stringSlice`
reports header values other than `rc=1`, `type_tag=0`, `size=24`, `ctor_id=0`
at payload offsets -16/-12/-8/-4, or its `owner`, `bytes`, `view_len` fields
do not equal the source string pointer, `source + 8 + offset`, and `len`, or
its `view_len` read does not come from payload offset 16.

### 3.2 Type form: append `CoreType.StringView`, keep `Prim`

**Chosen: append `(StringView)` to `(data CoreType ...)` at `:705-710` and
add the surface name arm in `parseTypeIdent` (`:2611-2624`) returning
`(prim (stringView))`.** No new `Type` variant is added; `Type` remains
`(Prim (kind CoreType)) | (DataType ...) | (FnType ...)` (`:692-695`).

Derived consequences:

- Existing `CoreType` variant tags keep their declaration-order ordinals
  0..15: `Byte=0`, ..., `String=12` (`:709`), `Unit=13`, `Ptr=14`,
  `Noreturn=15`. Appending `StringView` gives it ordinal 16. User `vt` type
  ordinals do not shift (`vtTypeTag` `:4268` is keyed on `vt` entries, and
  `StringView` has no `vt` entry).
- `expandDataDecls` (`:1939`) synthesizes the nullary constructor
  `stringView`, the tag accessor `tagStringView` (both by the existing
  naming rules; `String` at `:709` already produces `string`/`tagString`),
  and adds a nullary case to `CoreType`'s synthesized drop walker. The
  compiler's own `.clif` therefore differs from s1's `.clif` because the
  compiler's `CoreType` declaration now has 17 variants; gate (5) and gate
  (8) compare parents/children on the same s2 source and are expected to
  stay green (§7).
- `parseTypeIdent` gains a seventh name arm comparing the `SIdent` slice to
  `tyStringViewName` (`"StringView\0"`, a bytes constant) and returning
  `(prim (stringView))`. The arm adds no `SIdent "StringView"` token to the
  compiler source; `stringView` is the synthesized constructor, not a
  builtin name (the builtins are `stringSlice`, `viewSlice`, `viewLen`,
  `viewByte`), so `s2` compiling itself does not mistake the constructor
  call for a builtin call.
- `parseOneParam` (`:2743-2772`) rejects only `Prim(Noreturn)`
  (`:2767-2771`); a `StringView` parameter is accepted once `parseTypeIdent`
  recognizes it. No edit to `parseOneParam` is needed.
- `tEq` (`:3787-3805`) compares two `Prim` values by their `CoreType` tag
  (`:3798-3800`); `StringView` (16) is distinct from `String` (12) and from
  all other primitives. The inherited Long-as-universal bridge still admits
  `i64` where `StringView` is expected when one side is `Long`; fixtures do
  not rely on that bridge, and it is recorded as a tracked finding.

**Reconciliation with ARC-PROPOSAL §10.** `ARC-PROPOSAL.md` §10 lists "Any
change to `CoreType`" among what the arc does not commit to, and its
`CoreType` bullet says `CoreType` itself is untouched. Appending
`(StringView)` to `CoreType` is the one `CoreType` change the view's distinct
static type requires; existing ordinals 0-15 stay fixed. The rejected
alternatives (a new `Type` variant, a surface data type, and reusing
`Prim(String)` with a field convention) either enlarge the `Type` reader
surface or fail to enforce checked bounds and static distinctness; they are
the reasons the append is chosen. The architect confirmed the `(StringView)`
append for s2; `talma_strings/ARC-PROPOSAL.md` is not edited.

**Rejected type forms.**

- **New `Type` variant (`(View ...)`):** would require every reader that
  dispatches on `tagOf ty` to gain an arm: `tIsLong`, `tIsNoreturn`, `tEq`,
  `typeToEmitTag`, `cwAnyTy`, `cwiCoerceFromI64`, `bindParamVidsGo`,
  `tyIsDropTracked`, `buildDropCall`, `parseTypeIdent`, `parseOneParam`, and
  every `tagPrim`/`primKind` pair. Appending keeps existing Type tags but
  enlarges the compiler's own `Type` data and creates more unguarded
  `primKind` hazards. Rejected; `Prim(CoreType.StringView)` reuses the
  existing `Prim` dispatch and the `CoreType` tag space.
- **Surface data-like type plus builtins:** a user-defined `(data
  StringView ...)` lets a user call the synthesized constructor with
  arbitrary owner/offset/length values and construct an out-of-bounds view;
  checked bounds and immutability would not be enforced. Rejected.
- **Reusing `Prim(String)` with a tagging convention in a field:** would
  conflate view and string types statically and let view operations accept a
  String (or vice versa) with no type error. Rejected.

**Blast radius of the `CoreType` change.** Derived: one data-declaration
variant in the compiler source; one new `tagStringView` and `stringView`
constructor in the compiler's own expansion; one extra `CoreType` walker
case; `parseTypeIdent` one arm; `cwTy` one pre-match test; `typeToEmitTag`
one tag test; `tyIsDropTracked` one tag test; `buildDropCall` one tag arm;
`crwTerm` result-type test for the two view-returning builtins;
`paramEscapesFix` name list extension; `collectRefs` helper registration;
`emitBuiltinDispatch` four arms; `tcBuiltin` four signatures plus a ternary
helper; `isBuiltin` four names; conditional prelude scan/injection. Existing
non-view emit paths and the five primitive surface names are untouched.

**Falsifier for the type-form claim.** A `StringView` value compares equal
to a `String` under `tEq`, a `StringView` parameter or data field is
classified as non-heap by `isHeapTypeName`, or an existing `CoreType` tag
ordinal changes (for example `tagString` is not 12).

### 3.3 Conditional view prelude and names

The view prelude is a new bytes constant `viewPrelude` beside `strPrelude`
(`:850`), parsed by `parseUnit` and merged by `mergePreludeForms` (`:2228`),
holding:

- `talmaStrView ((s i64) (off i64) (len i64)) i64` — bounds check, then
  owner increment, `malloc(40)`, header and payload stores, return `base+16`;
- `talmaViewSlice ((v i64) (off i64) (len i64)) i64` — parent bounds check,
  owner increment, `malloc(40)`, store same owner, `bytes + off`, `len`,
  return `base+16`;
- `talmaViewByte ((v i64) (i i64)) i64` — bounds check against `view_len`,
  `loadI8` at `bytes + i`, sign-extend, mask with 255, else `exit 136`;
- `talmaDropStringView ((p i64)) i64` — RC drop, owner drop, view free.

`viewPrelude` relies on `malloc` (declared by `strPrelude` when strings are
used), `talmaIncRc`/`talmaDecRc`/`talmaFree`/`exit` from `rcPrelude` (`:843`),
and `talmaDropString` from `strPrelude` (`:850`). Injection rule (derived
from s1 gate 24c/24d/24e byte-identity):
`usesView = formsUseView(formsL)` after `lowerStringLits`; inject
`strPrelude` when `litUsed || formsUseString(formsL) || usesView`; inject
`viewPrelude` only when `usesView`. Thus a view-only program gets both
preludes (needed for `talmaDropString` and `malloc`), a string-only program
gets exactly the s1 prelude, and a non-view, non-string program gets no
extra prelude and stays byte-identical to s1 parent output. `formsUseView`
scans `SIdent` names `StringView`, `stringSlice`, `viewSlice`, `viewLen`,
`viewByte`, the four builtins plus the surface type name; the compiler
source avoids all five as executable identifiers.

**Falsifier for conditional injection.** A non-view fixture's s2 child emit
differs from s1 parent emit (gates 24c/24d/24e fail), or a view-only program
missing `talmaDropStringView`/`talmaStrView` fails to compile (`unknown
function`).

---

## 4. Surface operations, checked bounds, trap, and aliasing

### 4.1 Surface operations and lowering

| surface | type | lowering |
|---|---|---|
| `StringView` in type position | `Prim(CoreType.StringView)` | `parseTypeIdent` seventh arm `:2611-2624` |
| `(stringSlice s off len)` | `(String, i64, i64) -> StringView` | builtin; direct call to `talmaStrView` |
| `(viewSlice v off len)` | `(StringView, i64, i64) -> StringView` | builtin; direct call to `talmaViewSlice` |
| `(viewLen v)` | `(StringView) -> i64` | builtin; inline `load.i64` at view payload offset 16 |
| `(viewByte v i)` | `(StringView, i64) -> i64` | builtin; direct call to `talmaViewByte` |
| drop | internal | `buildDropCall` `talmaDropStringView` / synthesized field drop chain |

- Names are registered in `isBuiltin` (`:2554`) and `tcBuiltin` (`:6719`):
  `viewLen` uses `tcBuiltinUnary` with `(prim (stringView)) -> tLong`;
  `viewByte` uses `tcBuiltinBinary` with `((prim (stringView)), tLong) ->
  tLong`; `stringSlice` and `viewSlice` use a new `tcBuiltinTernary` helper
  (same shape as `tcBuiltinBinary` with three arg checks) with
  `((prim (string)), tLong, tLong) -> (prim (stringView))` and
  `((prim (stringView)), tLong, tLong) -> (prim (stringView))`. `elabBuiltin`
  (`:3457-3462`) already accepts any `n` and routes names `isBuiltin`
  accepts.
- `emitBuiltinDispatch` (`:8117-8139`) adds four arms: `viewLen` emits one
  `load.i64` at view payload offset 16 (analogous to `emitBuiltinStringLen`
  at `:8093-8095`, which loads at offset 0); `viewByte` calls
  `talmaViewByte`; `stringSlice` calls `talmaStrView`; `viewSlice` calls
  `talmaViewSlice`. It reuses `emitBuiltinStrCall`/`emitBuiltinCallArgs`
  (`:8097-8115`), which already handle an arbitrary argument count and
  direct helper call shape.
- `collectRefs`'s `TBuiltin` arm (`:7343-7349`) registers `talmaViewByte`,
  `talmaStrView`, `talmaViewSlice` with `namerefAdd` so `emitFnDecls` emits
  their `sigN`/`fnN` declarations; without this, the `.clif` contains an
  undefined `fnN` (M5 analog).
- `crwTerm`'s `TBuiltin` arm (`:5892-5899`) returns `(prim (stringView))`
  for `stringSlice` and `viewSlice`, and `tLong` for `viewLen`/`viewByte`.
  Without this, a `let`-bound view is typed `Long`, so `tyIsDropTracked`
  and scope-end drop/consume-inc skip it (M2 analog).
- `paramEscapesFix`'s `TBuiltin` arm (`:4042-4048`) extends the name list
  passed to `paramEscapesFixArgsBorrow` (`:4088-4096`) from the three s1
  string builtins to include `stringSlice`, `viewSlice`, `viewLen`,
  `viewByte`. A bare `TVar` operand is a borrow; a larger operand expression
  is still walked structurally (`paramEscapesFixArgsBorrow` does this).
  Without this, a `String` parameter used only as `stringSlice`'s source, or
  a `StringView` parameter used only in `viewLen`/`viewByte`/`viewSlice`,
  is classified escaping, causing a caller-side `talmaIncRc` and no
  callee drop, which leaks under the interposer (M3 analog).

**Byte access emission choice.** `viewByte` lowers to a direct helper call
`talmaViewByte` (one call per access), the same emission convention as s1's
`stringByte` -> `talmaStrByte`. Expected cost per access: two `load.i64`
(view `bytes`, `view_len`), two compares (`i >= 0`, `i < view_len`), a branch
to `exit 136`, `iadd` address, `load.i8`, `sextend`, `band 255`, plus the
direct call/return overhead. The design states this inherits the s1 A7
qualification: the helper call adds a constant per-access cost; the
allocation advantage of the view cell is separate. An inline emission in
`emitBuiltinDispatch` was considered and deferred: it would remove the
helper call at the cost of a new control-flow/trap emit path (fresh blocks,
`brif`, `cwcJumpArg` merge, trap call), and A7's qualification is already
understood. If a later tier inlines `viewByte`, its test is the same A6/A7
control in §9.3: measured instructions/access delta constant and wall time
not worse than the raw-load view control at the largest size; falsifier is
a length-varying delta or a raw-view control still faster by the helper-call
margin.

### 4.2 Bounds rules and overflow safety

**`stringSlice s off len`** with `owner_len = loadI64 s` (s1 strings have
`owner_len >= 0`; the `talmaStrCopy` upper bound is 4294967287 at `:850`).
Check in this order, without computing `off + len`:

1. `off < 0` -> `exit 136`;
2. `len < 0` -> `exit 136`;
3. `off > owner_len` -> `exit 136`;
4. `len > owner_len - off` -> `exit 136`;
5. otherwise valid.

Derived overflow safety: rules 1-3 establish `0 <= off <= owner_len`, so
`owner_len - off` is a nonnegative subtraction of two nonnegative i64 values
with `owner_len <= 4294967287`; no wrap is possible. `off + len` is never
computed, so `off = 9223372036854775807` traps at rule 3, `len =
9223372036854775807` with `off >= 0` traps at rule 4, and negative
`i64` minimum traps at rule 1. Falsifier for overflow safety: an i64
boundary input produces a valid view or a value other than exit 136.

Boundary cases (all derived from the four rules):

| input | result |
|---|---|
| `off=0, len=owner_len` | valid full view |
| `off=owner_len, len=0` | valid empty view at end; bytes pointer one past last byte; `viewByte` traps on any index |
| `off=0, len=0` | valid empty view at start |
| `off==owner_len, len>0` | trap rule 4 (`len > 0`) |
| `off>owner_len, len=0` | trap rule 3 |
| `off<0` or `len<0` | trap rule 1/2 |
| `off + len` would exceed i64 | traps at rule 3 or 4 before any addition |

**`viewSlice v off len`** with `parent_len = loadI64 (v + 16)` (guaranteed
nonnegative by construction). Same four rules in the same order against
`parent_len`. Valid child: `new_bytes = parent_bytes + off`,
`new_len = len`, `owner = loadI64 v` (same owner pointer); constructor
increments owner `rc` and allocates a new 40-byte view cell. `new_bytes +
new_len <= parent_bytes + parent_len`, so by induction the child stays
within the owner's bytes; `parent_bytes + off` adds a nonnegative offset
bounded by the owner length to an address inside the same allocation, so no
i64 address wrap occurs for valid owner allocations. `off == parent_len,
len == 0` is a valid empty child; `off > parent_len` traps; `off < 0` traps;
`len < 0` traps; any `off + len` overflow traps in the comparisons before an
addition. Falsifier: a child view reads outside the parent's byte range or a
composition returns a length outside the parent's remainder.

The view constructor performs the bounds checks before `talmaIncRc` and
before `malloc(40)`, so a trapping construction allocates nothing, increments
nothing, and exits 136.

### 4.3 Trap path and byte access semantics

**Trap code: 136**, reused from s1's string bounds trap (`strPrelude`
`:850`; s1 tests G3/G4 assert exit 136). Checked at baseline:
`grep -n "exit 136" talma_s1/src/compiler.talma` matches only the s1
`strPrelude` line, and `talma_s1/check-step.sh:1354` plus s1 fixtures use
136 for string bounds. No fixture or gate uses 137 or 138 for a new
condition. The trap calls the existing `exit` extern with code 136 and is
`noreturn` (`rcPrelude` `:843`), so no return-value channel or `Result`
machinery is built; the `Option` path is preserved for a future tier
(ARC §5). The trapping conditions are: `stringSlice` and `viewSlice` rules
1-4; `viewByte` with `i < 0` or `i >= view_len`.

**`viewByte v i` semantics:** load `view_len = loadI64 (v + 16)`; if
`i < 0` or `i >= view_len`, `exit 136`; else load one byte at
`loadI64 (v + 8) + i` with `loadI8` (which sign-extends to i64 on the s1
machine), mask with `iand ... 255`, return 0..255. The mask is required
because `loadI8` sign-extends (F1 mechanism); a byte `0xC3` must return
195, not -61. `viewLen v` returns `loadI64 (v + 16)` and does not trap for a
valid view (a view is never constructed with negative length).

### 4.4 UTF-8 status of views

A view is a pure byte range over the owner's bytes. It may split a UTF-8
scalar: for example, a view of the string `C3 A9 41` with offset 1 and
length 1 has `viewLen = 1` and `viewByte(v, 0) = 169`; no decoding or scalar
boundary check occurs in `stringSlice`, `viewSlice`, `viewLen`, or
`viewByte`. Validation belongs to `talma_s3`: literal-constructed `String`
values are known well-formed from s1's compile-time check, while raw-copied
strings are not known well-formed until s3's boundary validator. A view
inherits its owner's bytes unchanged and adds no mutation path. Semantics
for scalar iteration and validation of views, including what s3 does with a
view that starts or ends inside a scalar, are s3's decision. The cost of
slicing is O(1) regardless of UTF-8 content. Falsifier: an s2 operation
decodes a scalar, rejects a non-boundary offset, or validates bytes
(observable as a non-constant cost in view length or an unexpected trap on
the `C3 A9` offset-1 slice).

### 4.5 Overlap, aliasing, and ownership rules

Strings and views are immutable. There is no write operation on a `String`
or a `StringView`; `stringSlice`, `viewSlice`, `viewLen`, and `viewByte`
read only owner bytes, the view's own fields, or headers. Overlapping views
are allowed: two views may cover the same bytes, one may contain the other,
and both may remain live. There is no mutable buffer alias because no view
operation writes and no surface exposes a view's payload pointer; `bytes` is
an internal field of the immutable cell. A `String` is immutable after s1
construction (no s2 path writes a byte into an existing string cell), so a
view's byte range stays constant for its lifetime.

Ownership is owning at the String cell level:

- At `stringSlice` construction, after bounds pass, the helper calls
  `talmaIncRc` on the owner `String` pointer once (`rc += 1`) and stores that
  pointer as `owner`. This increment is inside the helper, independent of
  caller borrow classification; a borrowed `String` parameter can be sliced
  because the view acquires its own reference.
- At `viewSlice` construction, after bounds pass, the helper calls
  `talmaIncRc` on the **owner `String` pointer** loaded from the parent view
  (`v + 0`), not on the parent view cell. The child view holds its own
  direct reference to the owner; the parent view can be dropped while the
  child remains live, and the child can be dropped before or after the
  parent.
- At `talmaDropStringView(p)`: call `talmaDecRc(p)` (view cell rc at
  `p - 16`). If the returned count is `> 0`, return `p`; no owner drop and no
  view free. If the count is `<= 0`, load `owner = loadI64 p`; call
  `talmaDropString owner` (which decrements the String rc and, if that was
  the last reference, frees the string cell with its M9a aligned extent and
  tail byte poison); then `talmaFree (isub p 16) 40` to poison/free the view
  cell; return. The view cell's owner reference is released exactly once on
  the last view reference.

**Sharing and RC transition table.** The interposer counts `malloc`/`free`;
the poison trap reads bytes after a free; the dec-below-zero trap (`exit
135`) catches a dec driving rc negative; the header guard (`exit 134`)
checks rc fields. Each scenario is derived from the rules above; the
instrument observations are what the gates in §10 must verify.

| scenario | RC transitions | expected observation |
|---|---|---|
| one String S and one view V; S binding dropped while V live | S rc 1 -> 2 at V construction; S drop 2 -> 1 (no free); V read valid | interposer `MFL 2 2 0` after both drops (S cell + view cell); S bytes not poisoned while V live; V drop releases S 1 -> 0 free; poison after V drop; valgrind clean; no exit 134/135 |
| V dropped before S | S rc 2 -> 1 at V drop; view cell freed; S later 1 -> 0 free | `MFL 2 2 0`; view cell poisoned 40 bytes; owner poison after S drop; one free each; no double free |
| two views V1, V2 over one S, drops in either order | S rc 1 -> 3 (two construction incs); final owner-ref drop reaches 0 below 3, 2, or 1 depending on S drop order | `MFL 3 3 0`; owner freed only on last owner reference; read of remaining view before that is unpoisoned; valgrind clean |
| view returned from a function | view cell rc 1 moves to caller; owner ref travels with view | caller binding drops once -> S dec/free and view free; `MFL` flat; poison after last drop |
| view stored in a user data type field `(data W (Mk (v StringView)))` | field drop chain calls `talmaDropStringView`; field accessor wraps `talmaIncRc` on the view (isHeapTypeName = 1) | outer value + field accessor balance; `MFL` flat for W + view + owner; `%talmaDropW` contains `talmaDropStringView`; view rc inc/dec balanced |
| view-of-view child V2 of V1 while V1 dropped first | owner rc increments once for V1 and once for V2; V1 drop releases one owner ref and frees V1 cell; V2 live reads valid bytes | `MFL` flat after S, V1, V2 drops; no poison read through V2 until V2 last owner ref drops; valgrind clean |
| two overlapping views | independent owner refs; no write path; read bytes equal owner ranges | both reads valid in any drop order; owner freed only after both views and S binding release refs; `MFL` flat |
| view value shared through a raw i64 alias (sharing gate shape) | view cell rc 1 -> 2 (balance inc) -> 1 -> 0 on two decs | balanced arm exits 0; fault arm without inc (two decs from rc 1) exits 135 at `talmaDecRc`; header guard exit 134 on corrupted rc |
| view in let/parameter RC | `tyIsDropTracked(Prim(StringView)) = 1` flips consume-inc and scope-end drop together; M3 borrow for view builtin operands | `let`-bound view dropped once; parameter used only in `viewLen`/`viewByte`/`viewSlice` is borrow (caller no extra inc, callee no drop); `MFL` flat |

The sharing fixture uses a raw helper `(defn rawV ((v StringView)) i64 v)`
and calls `talmaIncRc`/`talmaDecRc` on the `i64` pointer, the s1 G6 shape
(`talma_s1/test/share_balanced.talma`, `share_fault.talma`). As in s1, the
balanced fixture exits 0 and the fault fixture exits 135; the sharing
fixture is a fixture-level fault, not a compiler `sed` fault.

**Transmute and unroll exclusion.** `defnConsumeTransfers` (`:4378-4393`)
already requires `(tagOf (pTy p)) == tagDataType` in addition to
`tyIsDropTracked`; `Prim(StringView)` is not a `DataType`, so views cannot
enter the transmute set and `buildTransmuteStores` (`:5009`) is never reached
for view cells. `paramsNoDropTracked` in the T23 eligibility gate uses
`tyIsDropTracked`; adding `Prim(StringView)` to that predicate
automatically excludes any defn with a `StringView` parameter from
non-tail self-recursion unrolling. No edit to the unroll pass is needed; a
gate must confirm the exclusion (V12).

---

## 5. Poison extent and M9a/M9b

**View cell own poison extent: 40 bytes.** `talmaDropStringView` calls
`talmaFree (isub p 16) 40`. 40 is a multiple of 8 (`5 * 8`), so the unchanged
`talmaPoison` (`:843`, 8-byte `storeI64` words while `off < 40`) writes at
offsets 0, 8, 16, 24, 32, each an 8-byte store ending at byte 40, all in
bounds. No tail-byte loop is needed for the view cell and M9a's overrun
cannot occur for extent 40. The view cell's owner, bytes, and view_len
fields are all within the poisoned 40 bytes.

**Owner String poison extent:** unchanged from s1:
`talmaDropString` (`strPrelude` `:850`) passes the 8-aligned extent
`(iand (iadd 24 owner_len) -8)` to `talmaFree` and byte-poisons the trailing
`owner_len % 8` bytes with `storeI8 170` before the free. This is in bounds
for every owner length.

**M9b qualification.** The view's own drop with `view rc > 1` is O(1): one
`talmaDecRc` and return. With `view rc == 1`, the view cell free is O(1):
one `talmaFree` with fixed extent 40 (five 8-byte poison stores under
`talmaRcDebug = 1`) plus one `free`. The owner drop inside that path is O(1)
when owner `rc > 1`; when it is the owner's last reference, `talmaDropString`
frees the owner and runs `talmaPoison` over `ceil((24 + owner_len)/8)`
iterations, so the total last-reference drop is O(24 + owner_len) under the
shipped runtime. With `talmaRcDebug = 0` (not shipped), the owner free is
O(1) and the view drop is O(1). A view drop that is not the owner's last
reference is O(1) regardless of owner length. Falsifiers: a measured view
drop with the owner still live whose time grows with owner length; a
measured last-owner-ref drop flat in owner length while `talmaRcDebug = 1`;
or a `talmaDropStringView` CLIF free extent that is not 40.

---

## 6. Reader enumeration and mirror hunt

Every row was checked against `talma_s1/src/compiler.talma` at `3673184`.
Effect labels: **change** (s2 edits), **keep** (no edit), **bypass** (new
path does not use this site), **no edit needed** (effect follows from a
changed site).

| site | verified line | reads or writes | s2 effect |
|---|---|---|---|
| `(data Type ...)` | `:692-695` | `Prim`, `DataType`, `FnType` | **keep**; no new Type variant (`Prim(CoreType.StringView)` reuses `Prim`). |
| `(data CoreType ...)` | `:705-710` (`String` at `:709`) | 16 CoreType variants, declaration-order tags | **change**: append `(StringView)` after `(Noreturn)` at `:710` (tag 16; existing 0-15 unchanged); synthesized `stringView` ctor, `tagStringView`, extra `CoreType` drop case. |
| `rcPrelude` | `:843` | RC runtime, poison, exit/free externs | **keep** byte-identical; view uses existing functions. |
| `strPrelude` | `:850` | s1 string helpers | **keep** byte-identical; view prelude co-injects with it. |
| `isHeapTypeName` | `:1557-1564` | five-name deny-list | **keep**; `StringView` is outside the five names and already returns 1 for a user data field. |
| `synthDropName` | `:1535-1539` | `dropPrefix` + type name | **keep**; `"StringView"` yields `talmaDropStringView` (length 19). |
| `synthFieldAccessor` | `:1734-1777` | wraps heap field accessor in `talmaIncRc` at `:1770-1773` | **keep**; `isHeapTypeName` 1 causes `talmaIncRc` on a `StringView` field accessor. |
| `synthVariantDropChain` | `:2025-2041` | field type-name slice -> `synthDropName` + drop call | **keep**, becomes active for a `StringView` field: emits `talmaDropStringView`. |
| `minArityOf` | `:2098-2109` | smallest variant arity | **keep/bypass**; view cell uses separate fixed-extent walker, not shared data walker. |
| `synthDropBody` | `:2116-2163` | data walker free extent | **keep/bypass**; shared data walker untouched; view has its own walker. |
| `collectDataNames` | `:2335-2353` | data symbol names for literal symbols | **keep**; view prelude has no `(bytes ...)` forms. |
| `lowerStringLits` | `:2452-2455`, `lowerStrNode` `:2400-2418` | literal lowering | **keep**; string literals still lower to `stringCopy`. |
| `nodeUsesString` / `formsUseString` | `:2465-2475`, `:2484-2485` | s1 scan names `String`, `stringCopy`, `stringLen`, `stringByte` | **keep** s1 names; add `nodeUsesView`/`formsUseView` scanning `StringView`, `stringSlice`, `viewSlice`, `viewLen`, `viewByte`; compiler source keeps all five out of defn bodies. |
| `injectStrPrelude` | `:2488-2490` | parses/merges `strPrelude` | **keep**; add `injectViewPrelude` for `viewPrelude`; main injects `strPrelude` for `usesString || usesView`, `viewPrelude` for `usesView`. |
| `parseTypeIdent` | `:2611-2624` | five primitives + `String` + `vt` parent | **change**: seventh arm `sidentEqCstr ... tyStringViewName` -> `(prim (stringView))`; no `vt` entry, no ordinal shift. |
| `parseOneParam` | `:2743-2772` | rejects only `Prim(Noreturn)` at `:2767-2771` | **no edit needed**; `StringView` parameter accepted after `parseTypeIdent`. |
| `isBuiltin` | `:2554-2583` | builtin name membership | **change**: add `stringSlice`, `viewSlice`, `viewLen`, `viewByte`. |
| `elabBuiltin` | `:3457-3462` | builds `TBuiltin` for any builtin head with n args | **no edit needed**; accepts n=1,2,3. |
| `tcBuiltin` / unary / binary | `:6719-6793`, `:6797-6805`, `:6810-6822` | builtin signatures | **change**: add `viewLen` (unary, `StringView -> i64`), `viewByte` (binary, `StringView, i64 -> i64`), `stringSlice` and `viewSlice` (new `tcBuiltinTernary`, 3 args, result `Prim(StringView)`). |
| `paramEscapesFix` TBuiltin arm / `paramEscapesFixArgsBorrow` | `:4042-4048` / `:4088-4096` | borrow classification for builtin operands | **change**: include the four view builtins in the borrow name list; bare parameter `TVar` is borrow, larger expressions recurse. |
| `defnConsumeTransfers` | `:4378-4393` | requires `tagDataType` and `tyIsDropTracked` | **keep**; `Prim(StringView)` is excluded from transmute set by `tagDataType`; gate verifies. |
| `buildTransmuteStores` | `:5009-5018` | field-slot i64 stores for transmute | **bypass**; view cells never enter transmute set. |
| `tyIsDropTracked` | `:5152-5158` | single static gate for inc and drop | **change**: return 1 for `Prim(StringView)` (tagStringView check nested under tagPrim), making views consume-inc and scope-end drop together, and feeding borrow-env, param drop, and E4 unroll exclusion. |
| `buildDropCall` | `:5170-5182` | drop walker selector by `tagOf ty` | **change**: add `Prim(StringView)` arm returning `TCall` to `talmaDropStringView` length 19; keep FnType and DataType arms. |
| `crwTerm` TBuiltin arm | `:5892-5899` | result type of `TBuiltin` | **change**: return `(prim (stringView))` for `stringSlice`/`viewSlice`; `viewLen`/`viewByte` remain `tLong`. |
| `vtTypeTag` | `:4268-4269` | distinct user `vt` ordinals | **keep**; no `vt` entry for `StringView`, no ordinal shift; view cell `type_tag=0`. |
| `tagOf` | `:3728-3731` | header `ctor_id` at `p-4` | **keep**; view header `ctor_id=0`. |
| `tIsLong` | `:3744-3747` | `Prim(Long)` test; `primKind` on `tagPrim` only | **keep/no edit needed**; returns 0 for `Prim(StringView)` (`tagStringView != tagLong`), so the structural-bridge sentinel does not treat a view as Long. |
| `tIsNoreturn` | `:3750-3753` | `Prim(Noreturn)` test; `primKind` on `tagPrim` only | **keep/no edit needed**; returns 0 for `Prim(StringView)`, so `parseOneParam` accepts a view parameter and the noreturn return suppression does not fire. |
| `readFieldBase` | `:3716` | A4 payload field base | **keep**; view helper uses explicit view payload offsets 0/8/16, not data field slots. |
| `emitTuple` | `:7981-8013` | `hdr` keys on `DataType` return; arity layout | **keep/bypass**; view result is `Prim(StringView)`, view built by prelude helper, not `emitTuple`. |
| `emitHeaderStores` / `emitPayloadStores` | `:8055-8068` / `:8043-8048` | data cell header/payload stores | **keep/bypass**; view helper writes its own header and three fields with `storeI32`/`storeI64`. |
| `emitBuiltinStringLen` | `:8093-8095` | `load.i64` at payload offset 0 | **keep**; add `emitBuiltinViewLen` loading view payload offset 16. |
| `emitBuiltinStrCall` / `emitBuiltinCallArgs` | `:8104-8115` / `:8097-8102` | direct helper call with n args | **no edit needed** / reused for `talmaStrView`, `talmaViewSlice`, `talmaViewByte` (n=2 or 3). |
| `collectRefs` TBuiltin arm | `:7343-7349` | registers helper names in fnRefs | **change**: register `talmaStrView`, `talmaViewSlice`, `talmaViewByte` (M5 analog); `viewLen` is inline, no helper ref. |
| `emitBuiltinDispatch` | `:8117-8139` | builtin emit arms | **change**: add four arms for view builtins; all direct helper calls use `emitBuiltinStrCall`. |
| `cwTy` | `:6991-7000` | CoreType -> CLIF text | **change**: pre-match `tagOf ty == tagStringView` -> `clI64Name`, alongside s1's `tagString` pre-match; no `(StringView)` match token so `formsUseView` stays 0. |
| `typeToEmitTag` | `:7044-7052` | Type -> emit tag | **change**: `Prim(StringView)` -> `tagLong` alongside `tagString`. |
| `cwAnyTy` | `:7073-7077` | Type -> CLIF text | **no edit needed**; delegates `Prim` to `cwTy`. |
| `cwiCoerceFromI64` | `:7537-7545` | dispatch on `typeToEmitTag` | **no edit needed**; `tagLong` takes pass-through arm. |
| `bindParamVidsGo` | `:8798-8816` | wide path for `tagLong`/`tagPtr` | **no edit needed**; `Prim(StringView)` -> `tagLong` takes wide path. |
| `tEq` | `:3787-3805` | Prim equality by CoreType tag; Long bridge | **keep**; `StringView` distinct from `String`; Long bridge inherited. |
| `main` pipeline | `:10150-10219` | expand data, literal pass, scan, prelude injection | **change** around `:10204-10208`: compute `usesView`, keep the `formsP` line's literal `(injectStrPrelude formsP0)` with `uses` including `usesView`, then inject `viewPrelude` in a following `let` when `usesView=1`; preserve s1 path byte-identically when `usesView=0`. |
| `appendDropWalkers` | `:2241-2252` | synthesizes per-`vt`-type walkers | **keep**; `StringView` is Prim, not a `vt` type; its walker is in `viewPrelude`, field chains resolve its name. |

### 6.1 Mirror hunt

Each synthesizer decision has a recognizer that must agree:

- **Cell header/rc:** `talmaIncRc`/`talmaDecRc` at `:843` test LSB and read rc
  at `p-16`; the view cell is an A4 header at `p-16` with low bit 0, so both
  take the cell path. `talmaDropStringView` uses the same `talmaDecRc`.
- **Drop walker selection:** `buildDropCall` (`:5170`) is the bare view
  drop selector; `synthVariantDropChain` (`:2025`) + `synthDropName`
  (`:1535`) is the field-drop selector for user data types; both must produce
  `talmaDropStringView` for `StringView`. `isHeapTypeName` (`:1557`) feeds
  the field drop chain and accessor-inc; its deny-list already classifies
  `StringView` as heap.
- **Accessor-inc vs elision recognizer:** `synthFieldAccessor` (`:1734`)
  wraps a heap field accessor in `talmaIncRc`; `accessorSlotInVariant`
  (`:5241-5257`) is the T16L M2 recognizer that must agree it is an inc'd
  accessor. Both route through `isHeapTypeName`; no edit, and a gate must
  exercise a `StringView` field with the M2 recognizer.
- **Static RC gate:** `tyIsDropTracked` (`:5152`) is the single gate for
  consume-inc, scope-end drop, dead-path drop, param drop, borrow-env seeding,
  consume-transfer classification, and unroll exclusion; the view joins
  there and nowhere else.
- **Borrow classification:** `paramEscapesFix` (`:3997`, TBuiltin arm
  `:4042`) is the read-side mirror of builtin operand ownership; the four
  view builtins must join `paramEscapesFixArgsBorrow` (`:4088`).
- **Result typing:** `tcBuiltin` (`:6719`) and `crwTerm` TBuiltin (`:5892`)
  are the two static result-type table mirrors; both must return
  `Prim(StringView)` for `stringSlice`/`viewSlice`.
- **Direct helper call references:** `emitBuiltinStrCall` (`:8104`) emits a
  call to a helper name; `collectRefs` TBuiltin (`:7343`) must register that
  name so `emitFnDecls` emits `sigN`/`fnN`.
- **Type emit/render/coercion:** `cwTy` (`:6991`) and `typeToEmitTag`
  (`:7044`) are the two render/tag helpers; `cwAnyTy`, `cwiCoerceFromI64`,
  and `bindParamVidsGo` route through them.
- **Prelude injection scan:** `formsUseString` (`:2484`) mirrors which
  surface names trigger `strPrelude`; `formsUseView` must mirror the view
  names that trigger `viewPrelude` and the co-injection of `strPrelude`.
- **Field layout exception:** `emitTuple` (`:7981`) is the data-cell
  synthesizer; the view helper is its own constructor because the view's
  return type is Prim and its payload is three fixed fields, not constructor
  arity.
- **Unroll eligibility:** `paramsNoDropTracked` in the T23 gate calls
  `tyIsDropTracked`; a view parameter is tracked, so non-tail self-recursive
  defns with a view parameter are excluded from E4 automatically.

### 6.2 Re-derivation findings (M-style)

- **V-M1 (`parseTypeIdent` / `parseOneParam`).** `StringView` needs one
  `parseTypeIdent` arm (`:2611-2624`); `parseOneParam` (`:2743-2772`)
  rejects only `Prim(Noreturn)`, so a view parameter is accepted once the
  arm exists. Falsifier: a fixture declaring `(defn f ((v StringView)) i64
  ...)` fails with `unknown type` or `noreturn` after the arm is added.
- **V-M2 (`crwTerm` TBuiltin result type).** As s1 M2: without returning
  `(prim (stringView))` for `stringSlice`/`viewSlice` at `:5892-5899`, a
  `let`-bound view is typed `Long`, `tyIsDropTracked` is 0, and the view is
  never dropped. Falsifier: interposer `LIVE > 0` on a view-construction
  fixture whose fix only omits this arm.
- **V-M3 (`paramEscapesFix` borrow arm).** As s1 M3: without adding the four
  view builtins to `:4042-4048`, a `String` parameter used only in
  `stringSlice` or a `StringView` parameter used only in `viewLen`/`viewByte`
  is classified escaping; caller incs and callee drops do not balance.
  Falsifier: interposer leak on a view-parameter fixture when the borrow arm
  is removed.
- **V-M4 (`defnConsumeTransfers` tagDataType guard).** Already present at
  `:4378-4393`; `Prim(StringView)` cannot enter the transmute set. No edit
  needed; a view-param consume-transfer fixture must show 0 `store.i64` into
  the parameter cell and intact bytes. Falsifier: removing the guard makes a
  view cell receive in-place stores.
- **V-M5 (`collectRefs` helper registration).** Direct view helper calls
  from `emitBuiltinStrCall` need `talmaStrView`, `talmaViewSlice`,
  `talmaViewByte` in `fnRefs`; otherwise `emitFnDecls` emits no `sig/fn` and
  the `.clif` references an undefined `fnN`. Falsifier: compile a view
  fixture and grep/assemble the `.clif`; missing `sigN` fails assembly or
  link.
- **V-M6 (ternary builtin type check).** `stringSlice`/`viewSlice` have
  arity 3; `tcBuiltinUnary` (`:6797`) and `tcBuiltinBinary` (`:6810`) cover
  arities 1 and 2. Add `tcBuiltinTernary` with three `tcExpr` calls and
  `tEq` checks, or an equivalent arity-3 dispatcher. Falsifier: a view
  fixture with wrong arity is not rejected, or a valid 3-arg slice is
  rejected.
- **V-M7 (bounds-before-side-effect).** The view helpers must perform all
  four bounds checks before `talmaIncRc` and `malloc(40)`; a failed slice
  must not allocate or increment. Falsifier: an out-of-range slice fixture
  exits 136 but interposer shows a view malloc or a later string free/rc
  imbalance.
- **V-M8 (`cwTy` / `typeToEmitTag` pre-match, scan cleanliness).** The s1
  `cwTy` pre-match at `:6991-6993` exists so the compiler source has no
  executable `String` token. s2 must add `tagStringView` the same way and
  avoid `(StringView)` match arms and `StringView`/view-builtin SIdents in
  defn bodies, or `formsUseView` will be 1 on self-compile and inject
  `viewPrelude` into the compiler's own `.clif`. Falsifier: token scan of
  the s2 source after `expandDataDecls` finds an executable view name, or
  the compiler's own `.clif` contains `function %talmaStrView`.
- **V-M9 (view walker name and extent).** `synthDropName` (`:1535`) plus
  `synthVariantDropChain` (`:2025`) build `talmaDropStringView` for a
  `StringView` field; `buildDropCall` (`:5170`) must use the same exact name
  and length 19; the view cell extent is fixed 40 (multiple of 8), owner
  poison remains s1's aligned extent plus tail. Falsifier: `%talmaDropW`
  references a different name or `talmaFree` extent, or valgrind reports an
  invalid write.
- **V-M10 (conditional prelude co-injection).** A view-only program whose
  source names `StringView`/view builtins triggers `viewPrelude`, and
  `talmaDropStringView` calls `talmaDropString` from `strPrelude`; inject
  `strPrelude` when `usesString || usesView`, and `viewPrelude` only when
  `usesView`. Non-view outputs must stay byte-identical. Falsifier: a
  view-only fixture fails with `unknown function talmaDropString`, or a
  non-view fixture's child emit differs from parent (24c/24d/24e).
- **V-M11 (unroll exclusion).** As s1 M4/E4-style, `tyIsDropTracked`
  widening automatically makes `paramsNoDropTracked` exclude `StringView`
  parameters from non-tail unrolling; no unroll edit. Falsifier: a
  `StringView`-param non-tail recursive defn gets unrolled (self-call count
  doubles) after the s2 change.
- **V-M12 (`isHeapTypeName` three consumers).** `StringView` is outside the
  five-name deny-list at `:1557-1564`, so field accessor inc
  (`:1734-1777`), field drop chain (`:2025-2041`), and accessor elision
  recognizer (`:5241-5257`) all classify it heap. No edit; a fixture must
  verify a view in a user data field incs on accessor read and drops its
  owner/field once.
- **V-M13 (view-of-view owner increment).** `talmaViewSlice` must increment
  the owner `String` rc, not the parent view cell rc; the child view does
  not hold the parent alive and its owner pointer is the same owner. Falsifier:
  dropping the parent while the child is live causes a poisoned or freed
  owner read, or the child drop decrements the parent view cell twice.
- **V-M14 (M9b view drop distinction).** View's own free is O(1) fixed 40;
  owner's last-reference free is O(24 + owner_len). Falsifier: measured view
  drop with owner live grows with owner length, or last-owner drop is flat
  while `talmaRcDebug = 1`.

**Falsifier for the enumeration.** A `StringView` value whose construction,
access, drop, borrow classification, transmute, unroll, or prelude path
reaches a compiler site not listed in the table or V-M findings. The
implementation's first step is this grep over `talma_s2/src/compiler.talma`:

```
grep -nE 'tagString|tagPrim|primKind|isHeapTypeName|tyIsDropTracked|tagDataType|tagFnType|biString|strPrelude|formsUseString|injectStrPrelude|buildDropCall|synthDropName|synthVariantDropChain|emitTuple|readFieldBase|tagOf' \
  talma_s2/src/compiler.talma
```

and a token scan for the five view names plus view helper names; every hit
must be accounted for by the table or a recorded deviation.

---

## 7. Fixed-point expectation and bootstrap compatibility

### 7.1 Fixed-point expectation: blind

**Declared blind before implementation, matching s1/T23/R1.** The compiler's
own source must not use `StringView`, `stringSlice`, `viewSlice`, `viewLen`,
or `viewByte` in executable positions. Hand-rolled `(ptr, len)` buffer code
(`sliceEq`, `cstrLen`, `lsSrc`/`lsOff`, `bufData`/`bufLen`) is not rewritten;
rewriting compiler buffer code is a later arc, not the view introducer.

Evidence required at freeze:

- token scan, after stripping comments and strings, of the s2 source for
  `StringView`, `stringSlice`, `viewSlice`, `viewLen`, `viewByte`,
  `talmaStrView`, `talmaViewSlice`, `talmaViewByte`,
  `talmaDropStringView`: zero executable occurrences. The s2 source has one
  `StringView` token in the `(data CoreType ...)` variant declaration, which
  `expandDataDecls` (`:1939-1943`) removes before `formsUseView` runs; the
  bytes constant `tyStringViewName` and `viewPrelude` literal are SString
  payloads, not SIdents. `parseTypeIdent` uses `(prim (stringView))`
  (lowercase synthesized constructor, outside the scan list). `cwTy` uses
  `tagStringView` (outside the scan list). The s1 `String` scan names keep
  their s1 result (one `String` token in the CoreType declaration, zero after
  expansion).
- gate (5) `clif_A == clif_B` is expected to report `same`: P1b/s1 parent
  emits the s2 source and s2 child emits the s2 source; `usesView = 0` on
  self-compile, so the parent and child take the same emit path for every
  compiler function. A `differ` means a changed view path fired on a
  compiler-source construct and must be investigated.
- gate (8) `clif_B == clif_C`: hard gate, expected green.
- the compiler's own `.clif` contains no view prelude functions
  (`grep -c 'function %talmaStrView\|function %talmaViewSlice\|function %talmaViewByte\|function %talmaDropStringView'`
  on `clif_B` equals 0) and no string prelude functions (s1 result
  preserved).
- gates 24c/24d/24e compare s2 child emit against s1 parent emit for
  non-view fixtures; because `usesView = 0`, `usesString` follows s1, and
  all view edits are conditional on view names or `Prim(StringView)`, they
  must remain byte-identical.
- all correctness is carried by external fixtures (V1-V14 in §10) and the
  inherited s1 gate suite.

### 7.2 Bootstrap compatibility with the s1 parent compiler

The s2 `check-step.sh` inherits the s1 chain: gate (1) builds P from
`talma_s1/frozen.clif`; gate (2) P compiles `talma_s2/src/compiler.talma` into
`clif_A`; gate (3) builds A; gate (4) A emits `clif_B`; gate (8) requires
`clif_B == clif_C`. Derived compatibility:

- The only new type declaration is the appended nullary variant
  `(StringView)` in `(data CoreType ...)` in the s2 source. The parent s1
  compiler's `expandDataDecls` (`:1939-1943`) accepts any uppercase variant
  name with zero fields; it synthesizes `stringView`, `tagStringView`, and
  a nullary `CoreType` walker case. The parent s1 `parseTypeIdent` is not
  invoked for the variant name, because the declaration is a data form, not
  a type annotation.
- The s2 source's new `parseTypeIdent` arm contains `(prim (stringView))`;
  the parent s1 compiler expands the s2 source's CoreType declaration, so
  `stringView` is a normal synthesized constructor in the s2 program's
  function table. `stringView` is not a builtin name in parent s1 or s2;
  the four view builtins are different names. Parent s1 compiles this call
  as a normal function call.
- The s2 source has no `StringView` type annotation in compiler defns, no
  view-builtin call in compiler executable positions, and no `String` /
  `stringCopy` / `stringLen` / `stringByte` executable `SIdent` (the s1
  source had none; s2 additions use bytes constants, `tagStringView`,
  `(prim (stringView))`, and prelude data). The parent s1
  `formsUseString` scan therefore stays 0 on the s2 source, exactly as it
  was on the s1 source; the parent does not need to know view builtins.
- The new `viewPrelude` is a bytes literal in the s2 source; both parent and
  child emit it as a data directive in the target program. Parent s1 does
  not parse its contents. When the s2 compiler compiles a view-using target,
  s2 parses `viewPrelude` with its own parser and sees the view helpers.
- Gate (2) parent P compiles the s2 source with 17 CoreType variants; the
  target `.clif` for the s2 compiler contains the extra CoreType constructor
  and walker case. Gate (5) compares two compilers compiling the same s2
  source, so both include the same 17-variant CoreType expansion; expected
  `same`. Gate (8) converges on the s2 source, expected green.
- The `Long` bridge remains inherited; no s2 fixture relies on passing an
  `i64` where a `StringView` is expected in executable positions.

**Falsifier for bootstrap compatibility.** Gate (2) fails because parent s1
rejects a new surface type name or unknown builtin in the s2 source, or gate
(5) differs because a view name appears as an executable `SIdent` in the
compiler source.

---

## 8. Asymptotic analysis

Derived only unless labelled measured. `S` is expanded top-level form count,
`P` the fixed `strPrelude`/`viewPrelude` source sizes, `F` their form counts,
`n` a view or owner byte length, `D` data-name count.

### 8.1 Runtime features

| feature | derived time | derived space | premises and step | falsifier |
|---|---|---|---|---|
| `stringSlice` construction | O(1) | O(1) (40 bytes) | Four signed i64 comparisons (off<0, len<0, off>owner_len, len>owner_len-off), one `talmaIncRc`, one `malloc(40)`, five payload/header stores; no loop over len or bytes | Measured construction time grows with view length, or interposer requested bytes grows with view length rather than 40 |
| `viewSlice` construction | O(1) | O(1) (40 bytes) | Same four checks against parent view_len; one owner `talmaIncRc`, one `malloc(40)`, pointer add `parent_bytes + off`, store; no parent chain walk | Measured cost grows with parent length or view depth, or requested bytes depends on length |
| `viewLen` | O(1) | O(0) extra | One `load.i64` at payload offset 16 | Cost or emitted instruction reads bytes or varies with len |
| `viewByte` with check | O(1) | O(0) extra | Two signed compares (`i>=0`, `i<view_len`), branch to `exit 136`, address add, `load.i8`, sextend, `band 255`; direct helper call O(1) | Access cost varies with view/owner length, or out-of-range returns without exit 136 |
| view drop, view rc > 1 | O(1) | O(0) extra | One `talmaDecRc` and comparison; returns without owner drop or free | Measured drop cost varies with owner length while view rc > 1 |
| view drop, view rc == 1, owner rc > 1 | O(1) | O(0) extra | `talmaDecRc` view; owner `talmaDropString` decs owner rc > 1; `talmaFree` view extent 40 (five 8-byte poison stores + free) | Measured drop cost grows with owner length while owner remains live |
| view drop, last owner reference (shipped `talmaRcDebug = 1`) | O(24 + owner_len) | O(0) extra | Owner `talmaPoison` walks `ceil((24+owner_len)/8)` iterations because `talmaRcDebug=1` (`:843`), plus tail poison and one free; view cell fixed 40 | Measured last-owner drop flat in owner length with `talmaRcDebug=1`, or grows faster than owner length |
| last owner drop with `talmaRcDebug = 0` (not shipped) | O(1) | O(0) extra | No poison pass; fixed extent math and one free for owner, one for view | Measured cost grows with owner length in that build |
| RC inc/dec | O(1) | O(0) extra | Header load/store at `p-16`, LSB test, guard compare | Superlinear cost or missed guards |
| trap path | O(1) | O(0) extra | One branch to `exit 136`, existing `exit` extern `noreturn` | Trap cost grows or returns |

Allocation and space summary: a view over an owner length `n` adds 40 bytes
and one allocation, independent of `n`; the owner remains `24 + n` bytes
allocated once. A view-of-view adds another 40 bytes and no payload copy.
Falsifier for O(1) slicing overall: construction time or requested bytes
grows with `n`, or a slice copies `n` bytes (interposer requested bytes
`~n` rather than 40; wall time scales with `n` for a slice-only loop).

### 8.2 Compiler passes and changed sites

| pass or site | derived time | derived space | premises and step | falsifier |
|---|---|---|---|---|
| `formsUseView` scan | O(S) | O(1) | One Surface walk over expanded forms checking SIdent slices against five fixed names; same shape as `formsUseString` (`:2477-2485`) | Measured scan superlinear in S, or a view-using program with `usesView=0` |
| conditional `viewPrelude` parse + merge | O(P + F·S) = O(S) for fixed P,F | O(P + F) | `parseUnit(tokenize ...)` O(P); `mergePreludeForms` (`:2228`) visits F forms, `externDeclared` scans S; only when `usesView=1` | Compile time for a view program superlinear in S, or duplicate extern error |
| `parseTypeIdent` seventh arm | O(1) per type annotation | O(1) | One `sidentEqCstr` comparison before `vtFindParent`; constant bytes constant length | Arm scans program or has recursive type cost |
| `cwTy` / `typeToEmitTag` | O(1) per type | O(1) | One extra `tagOf` equality test in pre-match/Prim branch; existing match/primKind depth unchanged | Render/tag cost grows with type or program |
| `tyIsDropTracked` | O(1) per type | O(1) | One extra `tagOf (primKind ty) == tagStringView` test inside existing Prim branch | Predicate recurses or scans type |
| `buildDropCall` | O(1) per inserted drop | O(1) | One Prim tag test and one `TCall` construction; existing FnType/DataType branches unchanged | Drop-call site scans type table or program |
| `crwTerm` TBuiltin | O(1) per builtin node | O(1) | One name comparison for `stringSlice`/`viewSlice` result type | RC pass cost superlinear in nodes |
| `isBuiltin` | O(1) per call | O(1) | Four fixed name comparisons added to the existing name chain (`:2554-2583`); no program scan | Builtin membership cost scans the program or grows with name count |
| `paramEscapesFix` TBuiltin | O(1) per visited node | O(1) | Fixed name comparisons added to existing arm; `paramEscapesFixArgsBorrow` walks args once | Fixpoint cost per node above s1 baseline or per-builtin program scan |
| `defnConsumeTransfers` | O(1) per candidate defn | O(1) | Existing `tagDataType` test at `:4386` (function `:4378-4393`); no view-specific scan | Transmute-set build time grows beyond s1 baseline |
| `collectRefs` TBuiltin | O(1) per builtin node | O(1) | Constant number of helper-name comparisons and `namerefAdd` lookups | Reference walk superlinear in nodes |
| `tcBuiltin` / `tcBuiltinTernary` | O(1) per builtin call | O(1) | Constant name comparisons and three `tcExpr`/`tEq` checks for arity 3 | Type-check cost grows beyond node count |
| `emitBuiltinDispatch` | O(1) per builtin node | O(1) | Four constant name comparisons; `viewLen` one load; other three direct calls | Emit cost superlinear in output |
| `main` pipeline view branch | O(1) | O(1) | One `formsUseView` scan O(S), one boolean condition, conditional `injectViewPrelude` O(S); non-view path unchanged | Non-view compile cost changes beyond noise or view branch scans forms more than once |

---

## 9. Measurement plan

### 9.1 Benchmark corpus extension and run script

The later implementation PR extends `talma_benchmarks/strings/` with a
`view_ops` workload:

- `talma_benchmarks/strings/view_ops/view_ops.talma`:
  fill a deterministic base buffer of size `n` (byte `i` is
  `((i * 37) + 11) & 255`), construct one `String` from the buffer with
  `stringCopy`, construct a `StringView` over it with `stringSlice`
  (for example offset 1, length `n - 2`), construct a nested view with
  `viewSlice` (offset 1, length `n - 4`), fold its bytes with `viewByte`
  into a 16-bit hash `h = (h*31 + byte) & 65535`, drop the views and the
  string. Output: `"<folded-bytes> <hash>\n"`. The Talma fixture takes
  `n` from a source constant (`(let n 200000`), as s1 fixtures do.
- Committed idiomatic peers `view_ops.c` (built at `-O0` and `-O2`) and
  `view_ops.rs` (built at `-O`): allocate the same buffer, take a
  pointer-plus-length slice/nested slice without copying, fold the same
  bytes, print the same line; `n` from `argv[1]`.
- Three or more sizes: `200000`, `2000000`, `20000000` (or the largest
  size that completes under the 60 s cap; the run records the chosen sizes).
  Output equality across Talma, C-O0, C-O2, Rust checked byte-for-byte with
  `cmp` before timing.
- The script selects the seed with default `talma_s2/frozen.clif`, accepting
  `SEED=<path>` or a positional path; it records seed path, byte size, and
  `sha256sum`. It writes `talma_s2/RESULTS.md` and leaves
  `talma_s1/RESULTS.md` and the committed pre-feature
  `talma_benchmarks/strings/RESULTS.md` unchanged.
- Run rules carried from s1: quiet check (`ps aux` process above 5% CPU exits
  nonzero before timing or writing results), best-of-9 with `N` recorded,
  minimum/median/population variance per cell, 32 GB vmem run cap
  (`RLIMIT_AS`) and 60 s per-process cap (`RLIMIT_CPU` + wall timeout), 4 GB
  vmem compile cap (`ulimit -v`), empty-process instrument floor, and a
  separate peak RSS pass using `os.fork`/`os.wait4` `ru_maxrss` (KiB) for
  sizes that hold a live set. No performance claim is recorded without the
  exact command, machine, flags, caps, N, conditions, variance, and
  instrument limits.

### 9.2 Instruments and limits

| instrument | command / form | measures | cannot see |
|---|---|---|---|
| malloc/free/bytes interposer | `LD_PRELOAD` C interposer with `malloc`/`free` counters and requested-byte sum; `MFL`/`MB` line | allocation/free counts and requested bytes | missing free's site; overread inside an allocation; RC value |
| native poison read | drop view/owner, then read view cell bytes and owner len/tail bytes | poison writes/reads within allocated extents | reads past allocation; a missed poison outside extent |
| dec-below-zero / header guard | `talmaDecRc` exit 135 / `talmaRcGuard` exit 134 | rc going negative / out-of-range header | missed inc+missed dec pair; nonnegative leak |
| Valgrind memcheck | `valgrind --leak-check=full --error-exitcode=99 <fixture>` (version recorded) over a view fixture set: `view_drop`, `view_owner_live`, `view_slice_nested`, `view_field`, `view_ops` | invalid reads/writes, definite leaks | RC imbalance that leaves cells reachable; slowdown bars timing; does not observe native poison semantics |
| `perf stat` | `perf stat -e cycles,instructions,cache-misses,branch-misses -x, -o out -- <binary>` at the largest size (and A6-style instruction delta at three sizes) | cycles, retired instructions, cache/branch misses | paths shorter than sampling window; permissions on shared runners; no RC/heap correctness |
| `perf record` | `perf record -g -o perf.data -- <binary>` at the largest size; `perf report` sampled hot sites | sampled hot functions/instructions | short phases; attribution without symbols; no correctness |
| peak RSS | separate `os.wait4` pass, `ru_maxrss` KiB | process peak resident set | phase attribution; loader/runtime baseline; not timing |
| gate fixed point | `talma_s2/check-step.sh` gates (5)/(8) | self-hosting convergence and blind fixed point | external view correctness; does not measure performance |

### 9.3 A7 / M9b treatment for views

- **No-copy observable (V6 / benchmark):** construct a `String` of length
  `n` and one view; under the interposer, the view construction adds exactly
  one `malloc(40)` and 40 requested bytes, independent of `n`; the owner
  `stringCopy` allocation remains `24 + n`. For three sizes (`n = 16, 256,
  4096` or the benchmark sizes), view requested bytes are constant 40, not
  `O(n)`; the no-copy test asserts the view allocation delta is 40 and does
  not grow with `n`. Falsifier: view construction requests `~n` bytes or a
  byte count proportional to `n`, or an interposer count shows a second
  payload allocation.
- **View byte access and A7:** `viewByte` uses a direct helper call
  `talmaViewByte`, so the view design inherits the s1 A7 qualification: the
  helper call adds a constant per access (A6 s1 measured 18.8 retired
  instructions/byte for `talmaStrByte`; s2 measures the view helper delta
  with the same method). The benchmark includes a committed raw-load view
  control (`view_ops_raw.talma`) that reads the view `bytes` field with raw
  `loadI8` at `bytes + i` (via an i64-returning helper) so the cell shape's
  no-copy benefit is separated from the helper-call cost, following s1
  `shape_b_raw.talma`. Expected: per-access retired-instruction delta
  constant across three sizes; raw-load control lower wall time on longer
  views, attributable to helper call plus M9b, while allocation/bytes favor
  the owning view at every length. Falsifier: instruction delta per access
  varies with view/owner length, or the view design shows a length-dependent
  allocation or copy cost not explained by the helper/poison pass.
- **M9b drop tests:** measure (a) view drop with owner still live (owner
  rc > 1) at three owner lengths; expected O(1) time independent of owner
  length (view extent fixed 40; owner drop only decrements); (b) last-owner
  drop under shipped `talmaRcDebug=1`; expected O(24 + owner_len) time,
  linear in owner length; (c) with `talmaRcDebug` 0 (a separate test build,
  not shipped), expected O(1) owner free. Falsifier: (a) grows with owner
  length, or (b) is flat with `talmaRcDebug=1`.
- **Output equality and no claims:** all benchmark output equality uses raw
  stdout `cmp` before timing; no view performance claim is stated in this
  proposal (all runtime claims in §8 are derived and carry falsifiers).

---

## 10. Gate plan, fixtures, and tier artifacts

### 10.1 Inherited check-step and s2 gates

The implementation PR creates `talma_s2/check-step.sh` by copying
`talma_s1/check-step.sh` and changing only header paths and labels:
`SRC="$ROOT/talma_s2/src/compiler.talma"` and
`PARENT_FROZEN="$ROOT/talma_s1/frozen.clif"`. All inherited gates 1-24,
R1/R2/T22/T23, P1a F0-F7, P1b F0-F8, the model corpus step, and s1 G1-G10
remain unmodified: no threshold loosened, no case deleted, no fixture path
changed. The s2 gate block appends V1-V14 below, each with a positive arm
and a fire-on-fault arm (sed with match-nonempty assertion, or fixture-level
sharing fault, or CLIF-level injection). Positive arms reuse child B; fault
arms rebuild a fault compiler from parent P and assert the gate fails.

**Inherited s1 `sed` targets at sites s2 edits.** Two s1 fault arms run
`sed` against `$SRC`, which becomes `talma_s2/src/compiler.talma`: s1 G7
matches the exact substring `(paramEscapesFixArgsBorrow args n 0 np nl sigs)`
in the `paramEscapesFix` `TBuiltin` arm, and s1 G8 matches the exact substring
`(injectStrPrelude formsP0)` in `main`. The s2 source must keep both exact
substrings so the inherited gates remain unmodified: the view-builtin
borrow clause is added around the existing `paramEscapesFixArgsBorrow` call,
and the main pipeline keeps `(let formsP (if (icmpEq uses 1)
(injectStrPrelude formsP0) formsP0)` with `viewPrelude` injected in a
following `let`. If the main-pipeline restructure cannot keep
`(injectStrPrelude formsP0)` literally, that conflict belongs in the STOP
section rather than an assumed edit to the inherited gate. The other s1
`sed` targets sit in `strPrelude`, `lowerStrNode`, `defnConsumeTransfers`,
and `isHeapTypeName`, which the proposal keeps unchanged.

| gate | positive arm | fire-on-fault arm |
|---|---|---|
| V1 fixed point, prelude scan, inherited byte-identity | gate (5) `same`; gate (8) green; model corpus 6 PASS/3 rule-drops; compiler `.clif` has 0 view/string prelude functions; gates 24c/24d/24e unaffected | sed injects an executable view SIdent (e.g. `StringView` in a compiler defn) or forces `usesView=1` (match-nonempty), rebuild; compiler `.clif` gains view prelude or gate (5) differs |
| V2 view layout | construct view over a 3-byte string; read `rc=1`, `type_tag=0`, `size=24`, `ctor_id=0` at payload -16/-12/-8/-4, `owner` at 0, `bytes` at +8 equal `owner+8+offset`, `view_len` at +16; print values | sed changes view prelude size field 24->16 or malloc 40->32 (match-nonempty), rebuild, layout mismatch |
| V3 construction bounds | valid full/empty/inside-multibyte views exit 0; `off==owner_len, len=0` valid; `viewByte` on empty traps; `off<0`, `len<0`, `off>owner_len`, `off+len>owner_len`, `off=i64max`, `len=i64max`, `off=-2^63` each exit 136; trapped slice allocates/incrs nothing (interposer/instrument check) | sed removes a bounds compare in `talmaStrView` (match-nonempty), rebuild; out-of-range fixture no longer exits 136 |
| V4 view length and byte access | multi-byte owner `C3 A9 41`, view slice offset 1 len 2: `viewLen=2`, bytes `169,65`; every in-bounds index; out-of-range `i=len`, `len+5`, `-1`, `-100` exit 136; all bytes 0..255 masked | sed removes bounds compare in `talmaViewByte` or changes `viewLen` load offset 16->8 in emit code (match-nonempty), rebuild; OOB fixture no longer exits 136 or length mismatch |
| V5 view-of-view composition | child view of parent equals direct slice bytes/length; nested empty at parent end valid; parent dropped while child live still reads valid bytes; overlapping children valid; `viewSlice` bounds negative/too-long/overflow exit 136 | sed removes parent bounds compare or sets child bytes pointer offset to 0 in `talmaViewSlice` (match-nonempty), rebuild; composition read/bounds gate fails |
| V6 no-copy invariant | interposer construction over lengths 16/256/4096: view adds exactly 1 malloc, 40 requested bytes, independent of `n`; string copy adds 24+n; view-of-view adds 40; no payload copy | sed changes `malloc 40` to `(malloc (iadd 40 len))` or adds a payload-sized malloc (match-nonempty), rebuild; requested-byte delta grows with n |
| V7 ownership and drop (owner live/last drop/poison) | string binding dropped while view live: live `viewByte` returns expected unpoisoned byte; dropping last view frees owner; interposer `MFL` flat (owner + view + any nested cells); valgrind memcheck clean; native poison read after last drop sees 0xAA in view cell 40 bytes and owner len/tail aligned extent; shared view balanced exits 0, fault fixture exits 135 | sed removes owner `talmaIncRc` in `talmaStrView` or owner `talmaDropString` in `talmaDropStringView`, or removes view free (match-nonempty); rebuild; live-view read sees poison/UAF or interposer leak `LIVE > 0` |
| V8 view-of-view ownership independence | parent dropped while child live; child drop releases owner; `MFL` flat for S + parent + child; parent view poison after parent drop, child bytes unpoisoned until last owner ref | sed removes owner `talmaIncRc` in `talmaViewSlice` (match-nonempty); rebuild; child read after parent drop sees poison/UAF or ownership count fails |
| V9 view in user data type field | `(data W (Mk (n i64) (v StringView)))` with `(extern "malloc" ...)`; construct from literal via `stringSlice`, read field through synthesized accessor (inc), drop outer value; `%talmaDropW` contains `talmaDropStringView`; view field bytes/len intact; interposer flat; let/parameter RC flat under view builtins (M3 borrow) | sed injects `StringView -> 0` in `isHeapTypeName` (match-nonempty) with accessor-unused/shape-safe fixture, or removes view-borrow names from `paramEscapesFix` (match-nonempty); rebuild; field drop missing/LIVE > 0 or parameter leak |
| V10 view RC result typing (M2) | a `let`-bound view from `stringSlice`/`viewSlice` is dropped at scope end; view returned from function moves once; interposer flat | sed removes `(prim (stringView))` result for view builtins in `crwTerm` (match-nonempty); rebuild; `LIVE > 0` on let-bound view fixture |
| V11 conditional prelude/scan | view-only program with no `String`/string builtin identifier compiles (both preludes injected), view helpers present; view program omitting extern malloc/memcpy/exit compiles; non-view fixture `.clif` has no view/string prelude functions and is byte-identical parent/child | sed disables `injectViewPrelude` or `usesView` condition (match-nonempty); rebuild; view fixture fails compile with `unknown function` |
| V12 transmute and unroll exclusion | one-`StringView`-param defn in consume-transfer body shape has 0 `store.i64` into parameter cell, view bytes/len intact, interposer flat; `StringView`-param non-tail recursive defn is not unrolled (self-call count unchanged) | sed removes `tagDataType` guard in `defnConsumeTransfers` or removes `StringView` from `tyIsDropTracked` (match-nonempty); rebuild; view transmute stores appear or unroll self-call count rises |
| V13 poison extent and valgrind | valgrind memcheck on V7/V8/V9 fixtures and `view_ops`: 0 errors, no invalid read/write, no definite leak; native poison read of 40-byte view cell after last drop returns 0xAA at offsets including payload beyond 24; owner len/tail poisoned per s1 | sed shrinks `talmaFree` view extent 40->24 (match-nonempty); rebuild; native read of view payload beyond offset 24 is not 0xAA or valgrind invalid access |
| V14 view benchmark instrumentation | `view_ops` output equality across Talma/C-O0/C-O2/Rust; interposer view allocations constant 40 bytes; peak RSS pass and A6/A7-style raw-load control recorded in `talma_s2/RESULTS.md` with commands/conditions | sed changes view helper malloc size or `viewByte` access as in V6/V4 (match-nonempty); rebuild; benchmark equality or no-copy/instruction observable fails |

### 10.2 Fixture constraints

Every fixture that declares a `(data ...)` form declares
`(extern "malloc" ((size i64)) ptr)` (F3 latent crash at
`docs/AUDITOR_HANDOVER.md:377`), except a deliberate no-supply arm that
tests prelude injection and still declares no data form requiring malloc.
Every fixture needing non-literal bytes builds them at runtime with
`storeI8` into a `malloc`'d buffer (F2); no non-UTF-8 bytes are placed in a
`.clif` literal payload. Fixtures using only view names still trigger both
`viewPrelude` and `strPrelude` by the scan rule; fixtures omitting extern
`malloc`/`memcpy`/`exit` test prelude supply and dedup. Sharing fixtures use
the raw helper shape with `talmaIncRc`/`talmaDecRc`.

### 10.3 Implementation artifacts and freeze bar

The later implementation PR must deliver:

- `talma_s2/src/compiler.talma`;
- `talma_s2/check-step.sh` (inherits `talma_s1/check-step.sh`; header
  paths/labels only; V1-V14 appended);
- `talma_s2/test/**` (positive and fault fixtures);
- `talma_s2/frozen.clif` (converged child B emit, self-reproducing) and
  `talma_s2/FREEZE_READINESS.md` (as-built record, blind fixed-point
  evidence, asymptotics, gates, benchmark summary, deviations, tracked
  findings);
- `talma_s2/RESULTS.md`;
- benchmark corpus extension under `talma_benchmarks/strings/` (view
  workload, C/Rust peers, raw-load control, script seed selection/results
  path);
- `.github/workflows/ci.yml:17` repointed to
  `bash talma_s2/check-step.sh`.

Freeze bar: `bash talma_s2/check-step.sh` exits 0 with inherited gates
unmodified and V1-V14 green; gate (5) reports `same`; gate (8)
`clif_B == clif_C`; gates 24c/24d/24e byte-identical; model corpus green
(six PASS, three rule-drops caught); fixed point declared blind with token
scan evidence; valgrind clean on the view fixture set (local, conditional
on host availability inherited from s1); benchmark results recorded with
commands, conditions, flags, caps, N, variance, instrument floor, and peak
RSS; `talma_s2/frozen.clif` reproduces byte-identically; CI green.

---

## 11. Open items and tracked findings

### 11.1 s1 findings carried with s2 status

- **F1 lexer `errNonAscii` unreachable:** unchanged; s1 literal pre-pass is
  unchanged; s2 does not edit the lexer. Tracked, unfixed.
- **M9a general `talmaPoison` byte-tail fix:** deferred. The view cell
  extent 40 is a multiple of 8 and does not trigger the overrun; owner
  strings still use `talmaDropString`'s aligned extent plus byte tail.
- **M9b poison cost:** persists for owner strings under `talmaRcDebug=1`;
  view's own fixed-40 drop is O(1), last owner reference drop is
  O(24 + owner_len). Tracked for a runtime/perf decision.
- **`usesString` scan conservatism:** unchanged; s2 adds a conservative
  `formsUseView` scan over exactly `StringView`, `stringSlice`, `viewSlice`,
  `viewLen`, `viewByte`; false positives add both preludes harmlessly, a
  false negative would need a new surface spelling and list update.
- **Long-as-universal bridge:** unchanged; admits `i64`/`StringView`
  cross-use through `tEq` `:3787-3805`; fixtures do not rely on it.
- **G10 fault algebra:** if a view-field gate injects `StringView -> 0` in
  `isHeapTypeName`, it removes both the accessor `talmaIncRc` and the
  `dropW` field drop; a fixture that binds/drops the accessor result can
  have those cancel in RC net. V9 chooses a shape-safe fixture for the drop
  leak observable, following the s1 G10 note.
- **G5 valgrind CI host condition:** s2 inherits the s1 conditional
  valgrind arm; local freeze runs execute it; CI may print the info skip.
- **A7 length sensitivity:** view `viewByte` inherits the helper-call
  qualification; s2 benchmark includes a raw-load view control and reports
  wall/instruction deltas without claiming the cell shape causes the
  reversal.

### 11.2 New s2 open items

- **View poison extent is fixed 40:** no byte-tail loop; a later view with a
  variable number of fields or inlined payload would need the M9a/M9b
  treatment reassessed.
- **Boundary-aware views deferred to s3:** `StringView` may split a UTF-8
  scalar; s3 must specify scalar iteration/validation behavior on split
  views and whether boundary-aware slicing is added.
- **View reuse and transmute excluded:** views and strings never enter the
  transmute set (`defnConsumeTransfers` `tagDataType` guard); in-place view
  reuse is not built or precluded by the fixed layout.
- **Inline `viewByte` emission deferred:** current design uses a direct
  helper call (`talmaViewByte`); a later optimization can inline the check
  and raw load, with the A6/A7 raw-control test and falsifier in §9.3.
- **View `type_tag = 0`:** no runtime reader consumes it today; if a later
  runtime dispatcher needs a distinct tag, assign one in the builtin 1-99
  range or revise this value.
- **No runtime validation of view bytes:** s2 views inherit the owner's
  validation status; raw-copied `String` bytes remain unvalidated until s3.
- **F3 data-without-malloc latent crash:** remains latent for non-view
  data fixtures; s2 fixture discipline requires `extern malloc`.

---

## Discipline carried into the tier implementation

- State the blind fixed point before implementation; token scan and
  `.clif` grep are freeze evidence.
- Every new cell shape enumerates its readers with verified file:line and
  hunts the recognizer that mirrors each synthesizer decision.
- Every RC claim is fired under the interposer, poison trap, and
  dec-below-zero trap, with a fault arm that makes the gate fail.
- Every bounds claim is checked at negative, equal, greater, empty, and
  i64-boundary inputs with no overflowing addition.
- No performance claim without the command, conditions, instrument limits,
  and falsifier; prior `talma_s1/RESULTS.md` and
  `talma_benchmarks/strings/RESULTS.md` are not overwritten.
- Every fixture that declares `data` declares `extern malloc`; arbitrary
  bytes are runtime-built with `storeI8`.
