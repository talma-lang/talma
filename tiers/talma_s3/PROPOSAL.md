# talma_s3 proposal: scalar iteration and runtime boundary validation

Staged for clearance. This increment adds only this proposal; the later
implementation PR adds `talma_s3/src/compiler.talma`, gates, fixtures, the
JSON escape library, benchmarks, results, and the frozen seed.

Baseline: `main` at `0e2326f67211534585833e6e1169a743aaba405d`, working tree
clean before this document. `talma_s2/src/compiler.talma` is 10338 lines;
`talma_s2/check-step.sh` is 1929 lines; `talma_s2/PROPOSAL.md` is 1238 lines;
`talma_s2/frozen.clif` is 878773 bytes with sha256
`947ba71dc86c95963b63444ea18bdb86c8df07c371443aaff5894fad401ad39d`;
`talma_s3/` did not exist. CI runs `bash talma_s2/check-step.sh`
(`.github/workflows/ci.yml:17`). The model corpus is `talma_strings/model/`:
`run.sh` 141 lines, `utf8.talma` 136 lines, six cases `c1`-`c6` (20, 25, 32,
13, 46, and 124 lines). It is the inherited `(s1-model)` step at
`talma_s2/check-step.sh:1275`.

Evidence labels: a load-bearing claim is **derived** (premises and step
given), **measured** (command, instrument, conditions, and limits given), or
**hypothesis** (with the observation that would settle it). Every load-bearing
claim carries a falsifier. Line numbers cite `talma_s2/src/compiler.talma`
unless another file is named.

---

## 1. Claim, scope, and split recommendation

**One feature.** `talma_s3` adds scalar-level UTF-8 operations over the
existing s1/s2 types: a runtime boundary validator for raw bytes, `String`,
and `StringView`; scalar decoding for caller-driven iteration over `String` and
`StringView`; scalar encoding; and a Talma-written JSON `\u` escape library
built on those primitives so `c6_json_escapes.talma`'s expectations run on the
library's primitives. No new `String`, `StringView`, `CoreType`, or `Type`
representation is introduced; scalar values are `i64` values in
0..0x10FFFF excluding surrogates.

Surface operations added by the later implementation PR:

| surface | type | behavior |
|---|---|---|
| `(bytesValid p n)` | `(ptr, i64) -> i64` | predicate: 1 iff `p[0..n)` is well-formed UTF-8, 0 otherwise; no trap, no allocation; `n < 0` returns 0, `n = 0` returns 1 without reading `p` |
| `(stringValid s)` | `(String) -> i64` | predicate over the String's bytes; 1/0; no trap, no allocation |
| `(viewValid v)` | `(StringView) -> i64` | predicate over the view's byte range as an independent sequence; 1/0; no trap, no allocation |
| `(stringCopyValid p n)` | `(ptr, i64) -> String` | validating boundary copy: length bounds `0 <= n <= 4294967287` trap exit 136; ill-formed UTF-8 traps exit 137; valid input allocates one `24+n` shape (b) String cell and copies bytes |
| `(utf8DecodeAt s i)` | `(String, i64) -> i64` | decodes the scalar at byte index `i`: returns `(scalar << 3) | 1..4` for a well-formed scalar, or `-1` if `i` is out of range or the sequence is ill-formed/truncated; no allocation, no overread |
| `(viewDecodeAt v i)` | `(StringView, i64) -> i64` | same over the view's byte range and length; a split view start or a truncated tail returns `-1`; no allocation, no overread |
| `(utf8ScalarLen sc)` | `(i64) -> i64` | returns 1..4 for a valid scalar, 0 for negative, surrogate, or `> 0x10FFFF`; no allocation |
| `(utf8Encode sc out)` | `(i64, ptr) -> i64` | writes 1..4 UTF-8 bytes for a valid scalar at `out`, returns bytes written; invalid scalar writes nothing and returns 0; no allocation |
| JSON library `jsonHexVal`, `jsonU4`, `jsonEscapeScalar` | Talma source library | parses hex/`\uXXXX`/surrogate pairs, rejects lone surrogates, returns packed `(scalar << 8) | consumed` or `-1`; parses/joins only and does not encode; caller uses `utf8ScalarLen`/`utf8Encode`; no allocation |

`stringCopy` keeps its s1 unchecked behavior. `stringSlice`/`viewSlice` keep
their s2 byte-range behavior. No boundary-aware slice operation is added in
s3 (§6).

**What this proposal does not build.** `talma_s4` formatting and the `bjq`
handoff; grapheme cluster segmentation; a growable string builder; in-place
reuse or transmute of strings/views; string interpolation; `Result`/`Option`
machinery or any standard library/module form (phase 1 items 2 and 3);
normalization, locale operations, or collation; a general-purpose feature;
P2, GADTs, typeclasses, effect rows, refinement types; the F1 lexer fix; an
assembler change; a new `CoreType`/`Type` variant; an unsafe/raw-pointer
surface beyond `extern`; and boundary-aware slicing.

**Split recommendation.** One implementation PR is recommended. The bound is:
one conditional `utf8Prelude` bytes constant with eight helper functions, one
per s3 builtin (`talmaBytesValid`, `talmaStrValid`, `talmaViewValid`,
`talmaStrCopyValid`, `talmaUtf8DecodeAt`, `talmaViewDecodeAt`,
`talmaUtf8ScalarLen`, `talmaUtf8Encode`), eight builtin names in
`isBuiltin`/`tcBuiltin`/`emitBuiltinDispatch`/`collectRefs`, one `crwTerm`
result-type arm for
`stringCopyValid`, one new `formsUseS3` scan and `injectUtf8Prelude`, one
Talma library file `talma_s3/lib/json_escape.talma`, s3 fixtures and gates
U1-U13, one benchmark workload set, `talma_s3/RESULTS.md`, frozen seed and
freeze record, and the CI repoint. This is comparable to s2's one-PR bound
(one prelude, four builtins, one view type, gates, benchmark, freeze). If the
auditor requires a split, the named fallback is:

- **s3a:** validator predicates, `stringCopyValid`, scalar decode/encode
  primitives (`utf8DecodeAt`, `viewDecodeAt`, `utf8ScalarLen`, `utf8Encode`),
  JSON escape library and the new s3 model step, conditional `utf8Prelude`,
  gates U1-U9 and U11-U13, benchmark validation/iteration/JSON, and a freeze.
- **s3b:** caller-facing iteration helpers if a higher-level iteration API is
  wanted, plus any boundary-aware operations that are later approved. The
  primitives in s3a already support caller loops; `s3b` would add no
  representation change.

**Scope falsifier.** A phase 1 item 1 requirement that needs `Result`/`Option`,
modules, formatting, or grapheme clusters inside s3, or a validator/iterator
that cannot be expressed without a new `CoreType`/`Type`/borrow feature or a
change to inherited s1/s2 fixtures. None is recorded.

---

## 2. Baseline and pre-flight re-derivation

### 2.1 Measured baseline

```
$ git rev-parse HEAD
0e2326f67211534585833e6e1169a743aaba405d
$ wc -l talma_s2/src/compiler.talma talma_s2/check-step.sh talma_s2/PROPOSAL.md
10338 talma_s2/src/compiler.talma
1929 talma_s2/check-step.sh
1238 talma_s2/PROPOSAL.md
$ wc -c talma_s2/frozen.clif
878773 talma_s2/frozen.clif
$ sha256sum talma_s2/frozen.clif
947ba71dc86c95963b63444ea18bdb86c8df07c371443aaff5894fad401ad39d  talma_s2/frozen.clif
$ ls talma_s3
ls: cannot access 'talma_s3': No such file or directory
```

`.github/workflows/ci.yml:17` is `- run: bash talma_s2/check-step.sh`.
`talma_strings/model/run.sh` is 141 lines, `utf8.talma` 136 lines, six cases
`c1_multibyte` (20), `c2_overlong` (25), `c3_surrogate` (32),
`c4_lone_continuation` (13), `c5_truncated` (46), `c6_json_escapes` (124).

### 2.2 Token scan

Measured on `talma_s2/src/compiler.talma` with comments and string literals
stripped:

```
$ python3 - <<'PY'
import re
s=open('talma_s2/src/compiler.talma').read()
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
for n in ['String','stringCopy','stringLen','stringByte','StringView',
          'stringSlice','viewSlice','viewLen','viewByte','bytesValid',
          'stringValid','viewValid','stringCopyValid','utf8DecodeAt',
          'viewDecodeAt','utf8ScalarLen','utf8Encode','utf8Valid',
          'talmaBytesValid','talmaStrValid','talmaViewValid','talmaStrCopyValid',
          'talmaUtf8DecodeAt','talmaViewDecodeAt','talmaUtf8ScalarLen',
          'talmaUtf8Encode']:
    print(n,toks.count(n))
PY
String 1
stringCopy 0
stringLen 0
stringByte 0
StringView 1
stringSlice 0
viewSlice 0
viewLen 0
viewByte 0
bytesValid 0
stringValid 0
viewValid 0
stringCopyValid 0
utf8DecodeAt 0
viewDecodeAt 0
utf8ScalarLen 0
utf8Encode 0
utf8Valid 2
talmaBytesValid 0
talmaStrValid 0
talmaViewValid 0
talmaStrCopyValid 0
talmaUtf8DecodeAt 0
talmaViewDecodeAt 0
talmaUtf8ScalarLen 0
talmaUtf8Encode 0
```

`String` and `StringView` are the two CoreType data variants (`:720-721`),
removed by `expandDataDecls` before the prelude scans. `utf8Valid` counts 2
because the compiler already defines an internal `utf8Valid` function; s3
therefore uses distinct surface names (`bytesValid`, `stringValid`,
`viewValid`, `stringCopyValid`) and does not register a builtin named
`utf8Valid`. All proposed new builtin and helper names count 0 in the s2
compiler source.

### 2.3 Inherited fixture premises

**Premise A (invalid bytes in `stringCopy` fixtures): verified.** The fill
`byte i = ((i * 37) + 11) & 255` gives byte 4 = `(148 + 11) & 255 = 159 =
0x9F`, a lone continuation byte. The following inherited fixtures pass such a
buffer to `stringCopy`: `talma_s2/test/view_nocopy.talma:12`;
`talma_benchmarks/strings/view_ops/view_ops.talma:52`;
`view_ops_raw.talma:51`; `str_ops/str_ops.talma:26` (16-byte base, byte 4 =
0x9F); `wc_bytes/wc_str.talma:60`. Changing `stringCopy` to validate and trap
on invalid bytes would fail inherited s2 V6/V14 and the s1/s2 benchmarks,
which cannot be edited. The design therefore keeps `stringCopy` unchecked and
adds `stringCopyValid` and predicates as the boundary operations. ARC §3.1's
"validated before a String is treated as well-formed" is implemented as a
documented entry discipline: boundary code calls `stringCopyValid` or a
`*Valid` predicate before treating bytes as well-formed; raw `stringCopy` is
the explicit unchecked constructor retained for internal construction,
arbitrary-byte fixtures, views, and benchmarks.

**Premise B (mid-scalar view expectation): verified.**
`talma_s2/test/view_bytes.talma:5-11` calls
`(stringSlice "éA" 1 2)` on the raw UTF-8 bytes `C3 A9 41` and expects
`viewLen = 2`, `viewByte 0 = 169`, `viewByte 1 = 65`. `talma_s2/test/view_nested.talma`
and `view_nocopy`/`view_ops` use byte-range views across raw fills. Changing
`stringSlice`/`viewSlice` to boundary-reject would fail inherited s2 V4/V5
and the benchmark shapes. The design keeps s2 byte views unchanged and adds
no boundary-aware slice operation in s3 (§6).

### 2.4 Model corpus and `c6`

`talma_strings/model/utf8.talma` defines `byteAt`, `isCont`, `decodeAt`,
`decode2`/`3`/`4`, `secondByteOk3`/`4`, `validGo`, `validUtf8`; `decodeAt`
returns a raw headerless 3-tuple `(status, scalar, next)` (24 bytes allocated
per decode call by the compiler's raw-tuple path). The six cases write bytes
at runtime with `storeI8` (F2) and check exit codes 11-65. `c6_json_escapes.talma`
(124 lines) uses its own `hexVal`, `combine4`, `isHighSurrogate`,
`isLowSurrogate`, `joinPair`, `utf8Len`, `putBytes`, `putHex4`, and
`hexDigit` to check `\u00e9` -> `C3 A9` (exit codes 61/62) and
`\ud83d\ude00` -> `F0 9F 98 80` (exit codes 63/64/65, including
`validUtf8 out 4`). The model corpus and `run.sh` stay unedited; s3 adds its
own library and c6-equivalent using the s3 primitives.

### 2.5 Inherited `sed` targets

`talma_s2/check-step.sh` runs inherited s1 G1-G10 and s2 V1-V14 `sed` arms
against `$SRC`. Targets at sites s3 is likely to touch: s1 G7
`(paramEscapesFixArgsBorrow args n 0 np nl sigs)` (`:1430`); s1 G8
`(injectStrPrelude formsP0)` (`:1451`); s2 V1
`(let usesView (formsUseView formsL)` (`:1556`); s2 V10
`^                           (prim (stringView))$` (`:1791`); s2 V11
`(injectViewPrelude formsP)` (`:1823`). S1 G1 targets the `utf8Valid` call in
`lowerStrNode` (`:1301`); s1 G2-G5 target `strPrelude` (`:1321`, `:1344`,
`:1371`, `:1401`); s1 G9 targets the `tagDataType` guard (`defnConsumeTransfers`,
`:1472`); s1 G10 targets `isHeapTypeName` (`:1504`); s2 V-targets target
`viewPrelude`, `crwTerm`, the main scan/injection, `defnConsumeTransfers`, and
`isHeapTypeName`. §8.2 lists how every target stays matching.

---

## 3. Runtime boundary validator decision

### 3.1 Entry operation

**Chosen: keep `stringCopy` unchecked; add predicates
`bytesValid`/`stringValid`/`viewValid` and a validated boundary constructor
`stringCopyValid`.** The rejected options:

- **Changing `stringCopy` to validate and trap on invalid bytes:** fails
  premise A immediately (byte 4 = 0x9F in `view_nocopy`, `view_ops`,
  `view_ops_raw`, `str_ops`, `wc_str`), breaking inherited V6/V14 and the
  s1/s2 benchmarks. Not allowed.
- **Adding only a predicate and no validating constructor:** callers could
  forget to validate before `stringCopy`, and the ARC §3.1 entry discipline
  would rest on convention alone. The constructor provides one checked
  boundary operation (`stringCopyValid`), while the predicates cover checks
  without copying and checks over existing `String`/`StringView` values.
- **A distinct validated/unvalidated String type:** would require a new
  `Type`/`CoreType` form, new reader/emit/drop sites, and would break
  inherited s1/s2 gates that pass raw `stringCopy` Strings to String
  operations. Rejected; one `String` type with the documented discipline.

**ARC §3.1 reconciliation.** "From `talma_s3` on, bytes entering from outside
are validated before a `String` is treated as well-formed" is implemented as:
boundary code uses `stringCopyValid` (trapping exit 137 on invalid bytes) or
a `*Valid` predicate before treating data as well-formed; compile-time
literals remain validated by s1's `lowerStringLits`; raw `stringCopy` remains
the explicit unchecked constructor for internal construction, arbitrary-byte
fixtures, and benchmarks, and its outputs are not known well-formed until
checked. s3 fixtures and documentation record which constructor produced a
String. Falsifier: an inherited s2 V6/V14 or benchmark fails because
`stringCopy` changed, or a boundary fixture passes ill-formed bytes without
using the validator.

### 3.2 Error channel

**Chosen: predicates return `i64` 1/0; decode returns packed value or `-1`;
scalar length/encode return 0 on invalid; `stringCopyValid` traps exit 137 on
ill-formed UTF-8.** No `Result`/`Option` exists until phase 1 item 3. Exit
code 137 is new for invalid UTF-8 in the validating constructor; `exit 136` is
kept for length bounds (consistent with s1 `stringCopy`), and 134/135 remain
RC guards. Measured collision check: `grep -n 'exit 137'` over
`talma_s2/src/compiler.talma`, `talma_s2/check-step.sh`, and
`talma_s2/test/*.talma` returned no matches; 136 appears in `strPrelude` and
s1/s2 bounds gates. `stringCopyValid` checks length bounds (`n < 0` or
`n > 4294967287` -> exit 136) before reading bytes, then UTF-8 validation
before `malloc`/copy; invalid input exits 137 with no allocation and no copy.
The predicates let a caller choose its own error path without trapping. The
`Result` interaction is an open item (§12): when `Result` arrives, a
non-trapping result-returning constructor can be added; the predicates and
trap code remain.

### 3.3 Inputs covered

The validator has four wrappers over one validation routine:

- `bytesValid (p ptr, n i64) -> i64`: validates raw bytes `p[0..n)`. `n < 0`
  returns 0 without reading; `n = 0` returns 1 without reading `p`.
- `stringValid (s String) -> i64`: reads `len = loadI64 s` and bytes start
  `s + 8` (shape (b), `strPrelude` `:861`), then validates `len` bytes.
- `viewValid (v StringView) -> i64`: uses the view's `bytes` pointer
  `loadI64 (v + 8)` and `view_len` `loadI64 (v + 16)` (s2 view cell layout)
  and validates that byte range as an independent UTF-8 sequence.
- `stringCopyValid (p ptr, n i64) -> String`: validates raw bytes, then
  allocates/copies one shape (b) String cell of `24 + n` bytes via the s1
  copy path (`talmaStrCopy`, `strPrelude` `:861`).

**View validation semantics.** A view has no validated flag and no dependency
on the owner's validation status. `viewValid` checks the view's own byte
range. A view created by `stringSlice`/`viewSlice` at a non-boundary offset
can be invalid even when its owner is valid (for example a 1-byte view of
`C3 A9` starting at offset 1 begins with continuation `A9`, so `viewValid`
returns 0), while a slice of an invalid owner can be valid if its own bytes
form a well-formed sequence. This is derived from s2's byte-view semantics
and the independent sequence definition.

### 3.4 Exact RFC 3629 rules

Validation is scalar-level, one pass from index 0 to `n`, with every
`loadI8` masked with `iand ... 255` because `loadI8` sign-extends (F1
mechanism). Rules and falsifiers:

| input condition | action | falsifier |
|---|---|---|
| `0x00..0x7F` (including embedded NUL `0x00`) | accept as one 1-byte scalar | NUL rejected or counted as end of string |
| `0x80..0xBF` as lead | reject (lone continuation) | `80` or `BF` accepted (`c4`) |
| `0xC0`, `0xC1` as lead | reject (overlong two-byte) | `C0 AF` accepted (`c2`) |
| `0xC2..0xDF` lead | require 1 continuation `80..BF` | `C2 41` accepted or `C2` at end accepted |
| `0xE0` lead | require second byte `A0..BF`, then continuation | `E0 80 AF` accepted (`c2`) |
| `0xE1..0xEC`, `0xEE..0xEF` lead | require 2 continuations | wrong continuation accepted |
| `0xED` lead | require second byte `80..9F`, then continuation; reject `D800..DFFF` | `ED A0 80` or `ED BF BF` accepted; `ED 9F BF` or `EE 80 80` rejected (`c3`) |
| `0xF0` lead | require second byte `90..BF`, then 2 continuations | `F0 80 80 AF` accepted (`c2`) |
| `0xF1..0xF3` lead | require 3 continuations | wrong continuation/truncation accepted |
| `0xF4` lead | require second byte `80..8F`, then 2 continuations (max U+10FFFF) | `F4 90 80 80` (>U+10FFFF) accepted |
| `0xF5..0xFF` lead | reject | `F5` lead accepted |
| continuation after lead | require `80..BF` for every continuation byte | invalid continuation accepted |
| truncated sequence / known length shorter than sequence needs | reject before reading any out-of-range byte | `C3` with `n=1` (A9 present at `p+1` outside slice) accepted, or `p+1` read (`c5`; valgrind invalid read) |
| noncharacters `U+FFFE`, `U+FFFF` (EF BF BE / EF BF BF), other RFC 3629 noncharacters | accept | rejected; `bjq` policy deferred |
| empty input `n=0` | accept | empty rejected |

The validator never reads byte `i` or a continuation at `i+k` unless it has
established availability first; it rejects before reading. Bounds comparisons
are overflow-safe: `n < 0` is rejected before the loop; for a candidate lead
index `i`, the helper checks `0 <= i < n`, then computes the remaining length
`rem = (isub n i)` (safe after `i < n`) and rejects `rem < 2`, `3`, or `4`
for the lead's required sequence length before reading any continuation. It
never forms `i + k` in a bounds comparison, so an index near `i64max` cannot
wrap to pass a check. The c5 truncation shape (bytes present beyond the
supplied size) must be rejected without reading them; valgrind memcheck and a
guard-page/native check verify no invalid read. The embedded NUL is a valid
scalar 0 and does not terminate validation or iteration.

### 3.5 Validated-string discipline

There is one `String` type. A String's validation status is a discipline, not
a type distinction: literals are compile-time validated by s1's
`lowerStringLits` and are well-formed; `stringCopyValid` produces a
well-formed String or exits 137; raw `stringCopy` produces a byte copy whose
validation status is unknown until `stringValid`/`bytesValid` returns 1;
`s2` views inherit bytes without a validation flag and may split scalars.
Operations that require well-formed scalar sequences (`utf8DecodeAt` on a
String, `utf8ScalarLen`/`utf8Encode` on a scalar) use validation at the point
of use or rely on the entry discipline as documented. No existing s1/s2
operation changes behavior.

---

## 4. Scalar decoding and iteration decision

### 4.1 Scalar representation

**Chosen: `i64` scalar value in `0..0x10FFFF` excluding `D800..DFFF`.** No new
surface type, `CoreType`, or `Type` variant. `CoreType.Char` already exists at
tag 11 (`:720`) and remains inert as in s1/s2; a future `Char` surface type is
not needed for s3 and would require a `parseTypeIdent` arm and reader gates.
A scalar is a value with no heap cell and no RC drop. `0` is the valid NUL
scalar; end of string is determined by the byte index reaching the String or
view length, not by a zero scalar. Scalar values are not UTF-8 surrogate code
points; the JSON escape layer joins `\u` high/low surrogate pairs into one
scalar before encoding.

**Rejected alternatives.** A new `Utf8Iter` data type would allocate a
headered cell and require `isHeapTypeName`/`synthVariantDropChain`/
`tyIsDropTracked`/`buildDropCall` support plus new drop gates; a raw headerless
tuple return `(status, scalar, next)` allocates `n*8` bytes per call (the
model's `decodeAt` returns a raw 3-tuple, 24 bytes per scalar); separate
`scalarAt` and `nextAt` calls decode each scalar twice. The packed `i64`
return avoids per-scalar allocation and double work.

### 4.2 Iteration API and packed decode

**Chosen: caller-driven index loop with two decode-at builtins.**
`utf8DecodeAt (s String) (i i64) -> i64` and
`viewDecodeAt (v StringView) (i i64) -> i64` return:

- `(scalar << 3) | nbytes` for a well-formed scalar at byte index `i`, where
  `nbytes` is 1..4 and `scalar` is in `0..0x10FFFF` excluding surrogates.
  NUL scalar 0 with 1 byte returns `1` (not zero).
- `-1` when `i < 0`, `i >= length`, the lead is invalid, a continuation is
  invalid, the sequence is truncated at the length boundary, or (for
  `viewDecodeAt`) the view starts/ends inside a scalar. No trap and no read
  past the length.

Caller protocol:

```
(let i 0
  (if (icmpGe i (stringLen s)) done
    (let packed (utf8DecodeAt s i)
      (if (icmpLt packed 0) invalid
        (let scalar (ishr packed 3)
          (let next (iadd i (iand packed 7))
            ... loop with i = next ...))))))
```

The max packed value is `(0x10FFFF << 3) | 4 = 8912892`, positive in i64;
`-1` is unambiguous. `nbytes` is extracted with `iand packed 7`; `scalar` with
`ishr packed 3`. No allocation occurs per scalar; no iterator state cell is
needed; the caller holds two i64s (`i`, `packed`/`scalar`).

**Iteration over String and StringView.** `utf8DecodeAt` reads String length
at `s + 0` and bytes at `s + 8`; `viewDecodeAt` reads view `bytes` at
`v + 8` and `view_len` at `v + 16`. Both check the index and every
continuation against their own length before loading. A view that starts
inside a scalar (the inherited `C3 A9` offset-1 view) returns `-1` at index 0
because its first byte is a continuation; a view that ends mid-scalar returns
`-1` at its last incomplete sequence. Valid views that begin and end on
scalar boundaries iterate normally. Invalid-input iteration returns `-1`; it
does not trap and does not read past the range. A caller may pre-check with
`stringValid`/`viewValid` or handle `-1` per step.

**Scalar range and encode.** Iteration yields scalar values only; surrogates
are rejected by the UTF-8 rules and never yielded as scalars. The JSON `\u`
layer handles UTF-16 surrogate pairs before calling `utf8Encode`.

**Overflow-safe bounds.** `utf8DecodeAt` and `viewDecodeAt` reject `i < 0`,
reject `i >= len` (`loadI64 s` for String, `loadI64 (iadd v 16)` for view),
then compute `rem = (isub len i)` (safe after `i < len`), and reject
`rem < needed` before loading continuation bytes. They do not compare
`i + k < len` for `k > 0`, so `i = 9223372036854775807` returns `-1` without
wrapping. The validator helper uses the same remaining-length form (§3.4).
Falsifier: a boundary fixture with `i = i64max`, `i = -1`, or an index near the
end with fewer than 1-4 bytes remaining returns a scalar or reads past the
range.

**Complexity.** Each decode reads a lead and at most three continuation bytes
and advances by 1-4; a full scan is O(n) time, O(1) extra space, no
backtracking. Falsifier: measured cost grows faster than linear across three
sizes, a step reads past the length, a step advances by 0 or more than the
encoded length, or interposer shows per-scalar allocation.

---

## 5. JSON `\u` escape and scalar-encode primitives

### 5.1 Builtin vs library layering

**Builtins:** `utf8ScalarLen` and `utf8Encode` (scalar length and UTF-8 byte
emission), plus `utf8DecodeAt`/`viewDecodeAt` from §4 and validator
operations from §3. These encode/decode the scalar model itself and take only
primitives/ptr/buffers; `utf8Encode` writes into a caller-provided buffer,
avoiding allocation.

**Talma-written library:** JSON hex digit parsing, `\uXXXX` code-unit parsing,
surrogate-pair join/reject, and the escape-to-scalar wrapper live in
`talma_s3/lib/json_escape.talma` (plain Talma source, no builtin, no module
form until phase 1 item 2). The model corpus splices a library with
`cat lib fixture`, so the s3 c6-equivalent fixture splices this library the
same way. Library functions are pure, non-recursive over at most 12 bytes per
escape, and allocate nothing:

| library function | signature | behavior |
|---|---|---|
| `jsonHexVal` | `((b i64)) i64` | returns 0..15 for `0-9`, `A-F`, `a-f`; `-1` otherwise |
| `jsonU4` | `((p i64) (n i64) (at i64)) i64` | parses 4 hex digits at `p+at`; returns 16-bit unit `0..0xFFFF`; `-1` if `at < 0`, `n < 0`, `at > n`, `(isub n at) < 4`, or any digit is non-hex; guards use only remaining-length comparisons and never form `at + 4`, so `at = 9223372036854775807`, negative `at`/`n`, and `at` with fewer than 4 bytes left return `-1`; never reads past `n` |
| `jsonEscapeScalar` | `((p i64) (n i64) (at i64)) i64` | parses and joins only; expects `\uXXXX` at `p+at`; returns `(scalar << 8) | consumed` where `consumed` is 6 or 12, or `-1` for `at < 0`, `n < 0`, `at > n`, `(isub n at) < 6`, `(isub n at) < 12` when a pair is needed, missing prefix, non-hex, lone high surrogate, lone low surrogate, or high surrogate not followed by `\u` + low surrogate; guards use only remaining-length comparisons and never form `at + 6` or `at + 12`; joins pair as `0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00)`; NUL `\u0000` returns packed `6` (positive); does not call `utf8Encode` and takes no output buffer |

The library's `p i64` parameter uses the inherited pointer/int bridge for
`iadd`/`loadI8`, the same bridge the s1/s2 preludes use (§12.1).

Bounds contract: `jsonU4` first rejects `n < 0` and `at < 0` independently,
then rejects `at > n` and `(isub n at) < 4`; a short `n` fails the
remaining-length check rather than relying on `at + 4 > n`. `jsonEscapeScalar`
first rejects `n < 0` and `at < 0`, then rejects `at > n` and
`(isub n at) < 6`; after parsing a high surrogate it rejects
`(isub n at) < 12` before reading the pair's second escape. All guard
arithmetic uses `isub`, which is safe after `0 <= at <= n`; no guard adds a
constant to `at`. The same remaining-length rule is required in the validator
and decode helpers (§3.4, §4.2): check `0 <= i < n`, compute `rem = n - i`,
and reject `rem < needed` before loading continuation bytes.

`utf8ScalarLen` and `utf8Encode` rules: valid scalars are `0..0x10FFFF`
excluding `0xD800..0xDFFF`; noncharacters such as `U+FFFE`/`U+FFFF` are
accepted per RFC 3629; negative, surrogate, and `>0x10FFFF` scalars return 0
from `utf8ScalarLen` and make `utf8Encode` write no bytes and return 0.
`utf8Encode` never writes more than 4 bytes and validates the scalar before
the first store. The JSON library checks high (`0xD800..0xDBFF`) and low
(`0xDC00..0xDFFF`) ranges, rejects a lone high or low surrogate (`-1`), and
returns the packed joined scalar/consumed value. `jsonEscapeScalar` does not
encode and has no output buffer; the caller or fixture unpacks the scalar and
calls `utf8ScalarLen`/`utf8Encode` (or `bytesValid` after encoding). A failed
`utf8Encode` returns 0 and is handled by the caller as an error; no bytes are
written on failure.

### 5.2 `c6_json_escapes.talma` and model corpus

`talma_strings/model/run.sh` and all six original cases stay unmodified and
remain the inherited `(s1-model)` step (six PASS, three rule-drops caught).
The s3 implementation adds:

- `talma_s3/lib/json_escape.talma` — the library above: parse/join only (no
  encoding, no s3 builtin calls, no output buffer). The fixture/caller uses
  `utf8ScalarLen`, `utf8Encode`, and `bytesValid` rather than the model's own
  `putBytes`/`utf8Len` arithmetic.
- `talma_s3/test/json_escape_s3.talma` — a c6-equivalent spliced behind the
  library, writing JSON escape bytes with `storeI8` (F2) and checking:
  single `\u00e9` -> scalar 233, consumed 6, `utf8ScalarLen 2`,
  `utf8Encode` -> 2 bytes `C3 A9`, `bytesValid out 2 = 1`;
  pair `\ud83d\ude00` -> scalar 0x1F600, consumed 12, `utf8ScalarLen 4`,
  `utf8Encode` -> 4 bytes `F0 9F 98 80`, `bytesValid out 4 = 1`;
  lone `\ud83d` and `\ude00` -> `-1`; high followed by non-low -> `-1`;
  invalid hex and truncated `\u00` -> `-1`; `utf8ScalarLen`/`utf8Encode`
  reject `-1` (negative), `0xD800` (surrogate), `0x110000` (>U+10FFFF), and
  accept `0xFFFE`.
- A new s3 model step in `talma_s3/check-step.sh` compiles and runs
  `json_escape_s3.talma` spliced with the library, under the view/s3 preludes,
  asserting exit 0. The original `talma_strings/model/run.sh` stays untouched
  as the inherited step.

Cost: O(1) per scalar/escape (1-4 bytes encode, 4-12 bytes parse); no
allocation. Falsifier: a per-escape cost growing with input length, an
allocation from interposer on validate/decode/encode/library calls, a lone
surrogate or invalid hex accepted, or a pair encoded to bytes other than
`F0 9F 98 80`.

---

## 6. Boundary-aware views decision

**Chosen: keep s2 `stringSlice`/`viewSlice` byte views unchanged; add no
boundary-aware slice operation in s3; defer boundary-aware slicing to a later
library/tier over scalar iteration.** Reasons (derived from inherited gates):

- `talma_s2/test/view_bytes.talma` (inherited V4) expects a mid-scalar view
  `(stringSlice "éA" 1 2)` to be valid with bytes 169 and 65; V5 and
  `view_nocopy`/`view_ops` rely on byte-range views over raw fills. Changing
  `stringSlice`/`viewSlice` to reject non-boundary offsets breaks inherited
  V1-V14, which must stay unmodified.
- Boundary-aware slicing is a distinct surface/operation; adding it in s3
  would enlarge the feature beyond validator + scalar iteration and add
  boundary-search/gates not required by phase 1 item 1. With
  `utf8DecodeAt`/`viewDecodeAt`, a library can locate boundaries by scanning
  bytes without any representation change.

**Scalar iteration on a split view:** `viewDecodeAt` treats the view as an
independent byte range; a view beginning inside a scalar returns `-1` at
index 0 (continuation lead), and a view ending inside a scalar returns `-1`
at the truncated tail, with no read past `view_len`. A caller that needs
scalar-boundary slices can check `viewDecodeAt`/`viewValid` or build a
boundary-finding helper in the JSON library later. Open item recorded in §12.
Falsifier: `viewDecodeAt` over an invalid split view returns a scalar or reads
outside the view; inherited V4/V5 fail because s2 byte-view behavior changed.

---

## 7. Reader enumeration and mirror hunt

Every row checked against `talma_s2/src/compiler.talma` at `0e2326f`.
Effect labels: **change**, **keep**, **bypass**, **no edit needed**.

| site | verified line | reads or writes | s3 effect |
|---|---|---|---|
| `(data Type ...)` | `:703-706` | `Prim`, `DataType`, `FnType` | **keep**; scalar is i64, no Type variant. |
| `(data CoreType ...)` | `:716-721` (Char at `:720`, String at `:720`, StringView at `:721`) | CoreType variants/tags | **keep**; no new variant; `Char` stays inert tag 11. |
| `rcPrelude` | `:854` | RC guards/poison/free/exit | **keep** byte-identical. |
| `strPrelude` | `:861` | `talmaStrCopy`/byte/drop | **keep** byte-identical; `stringCopyValid` helper calls `talmaStrCopy`. |
| `viewPrelude` | `:866` | `talmaStrView`/viewSlice/viewByte/drop | **keep** byte-identical. |
| `utf8Prelude` | new near `:866` | s3 validation/decode/encode helpers | **change**: add conditional prelude bytes constant defining the eight helpers in §7.1. |
| `isHeapTypeName` | `:1573` | five-name deny-list | **keep**; no new type/field; String/StringView unchanged. |
| `synthDropName` | `:1551` | drop-prefix + type name | **keep**; no new walker. |
| `synthFieldAccessor` | `:1750` | heap field accessor inc | **keep**; no new field type. |
| `synthVariantDropChain` | `:2041` | per-field drop chain | **keep**; no new field type. |
| `minArityOf` / `synthDropBody` | `:2114` / `:2132` | data walker extent | **keep**; no new cell. |
| `appendDropWalkers` | `:2257` | per-vt walker synthesis | **keep**; no new vt type. |
| `collectDataNames` | `:2351` | data symbol names | **keep**. |
| `lowerStringLits` | `:2468` | literal lowering | **keep**; literals still compile-time validated by s1. |
| `nodeUsesString` / `formsUseString` | `:2481` / `:2500` | s1 scan names | **keep** s1 result/prelude. |
| `injectStrPrelude` | `:2504` | parses/merges `strPrelude` | **keep**; s3 co-injects it for `usesS3`. |
| `nodeUsesView` / `formsUseView` | `:2516` / `:2536` | view scan names | **keep**; add `nodeUsesS3`/`formsUseS3` scanning the eight s3 builtin SIdents; keep s2 scan names. |
| `injectViewPrelude` | `:2539` | parses/merges `viewPrelude` | **keep**; add `injectUtf8Prelude`, which parses/merges the eight-helper `utf8Prelude`. |
| `isBuiltin` | `:2605-2638` | builtin name membership | **change**: add `bytesValid`, `stringValid`, `viewValid`, `stringCopyValid`, `utf8DecodeAt`, `viewDecodeAt`, `utf8ScalarLen`, `utf8Encode`. |
| `parseTypeIdent` | `:2666` | type names | **keep**; scalars are i64, no new surface type. |
| `parseOneParam` | `:2799` | rejects Prim(Noreturn) | **no edit needed**. |
| `elabBuiltin` | `:3513` | builds TBuiltin for any builtin head/n | **no edit needed**; all s3 builtins are arity 1/2. |
| `tIsLong` / `tIsNoreturn` / `tEq` | `:3800` / `:3806` / `:3843` | Prim tags/Long bridge | **keep**; no new type; scalar tests use i64 comparisons; Long bridge inherited. |
| `paramEscapesFix` TBuiltin / `paramEscapesFixArgsBorrow` | `:4053`, arm `:4098`, helper `:4148` | builtin operand escape | **change**: add eight s3 names to borrow name list; keep the exact literal `(paramEscapesFixArgsBorrow args n 0 np nl sigs)` for s1 G7. |
| `defnConsumeTransfers` | `:4438` | tagDataType guard | **keep**; no new type/cell; stringCopyValid returns String and is excluded as Prim. |
| `paramsNoDropTracked` / `unrollDefns` | `:4806` / `:4899` | T23 E4/unroll | **keep**; no new drop-tracked type; s3 builtins are not allocators except String result through existing gate. |
| `tyIsDropTracked` / `buildDropCall` | `:5212` / `:5231` | drop gate/selector | **keep**; `stringCopyValid` returns Prim(String), already tracked/dropped by `talmaDropString`; no new walker. |
| `accessorSlotInVariant` | `:5304` | heap accessor recognizer | **keep**; no new field type. |
| `crwTerm` TBuiltin arm | `:5839`, arm `:5955` | Term result-type mirror | **change**: return `(prim (string))` for `stringCopyValid`; keep `(prim (stringView))` exact line/indent for s2 V10; other s3 builtins return `tLong`. |
| `tcBuiltin` / unary / binary / ternary | `:6785` / `:6874` / `:6887` / `:6901` | builtin signatures | **change**: add s3 signatures (all unary/binary); no new ternary. |
| `cwTy` / `typeToEmitTag` / `cwAnyTy` / `cwiCoerceFromI64` / `bindParamVidsGo` | `:7086` / `:7140` / `:7170` / `:7640` / `:8913` | Type emit text/tag/coerce/wide path | **no edit needed**; s3 uses i64 and existing Prim(String)/Prim(StringView) lowering. |
| `collectRefs` TBuiltin arm | `:7414`, arm `:7440` | helper fnRefs | **change**: register the per-builtin helper name in §7.1 for each of the eight s3 builtins; keep s1/s2 helper registrations. |
| `emitBuiltinStringLen` / `emitBuiltinViewLen` | `:8196` / `:8200` | inline loads for string/view length | **keep**; s3 decode helpers are direct calls. |
| `emitBuiltinCallArgs` / `emitBuiltinStrCall` | `:8204` / `:8211` | direct helper call args/call | **no edit needed** / reused for s3 helpers (arity 1/2). |
| `emitBuiltinDispatch` | `:8224` | builtin emit arms | **change**: add eight s3 arms; each emits the direct helper call in §7.1. |
| `emitTuple` / `emitPayloadStores` / `emitHeaderStores` | `:8084` / `:8146` / `:8158` | cell construction/stores | **keep/bypass**; no new cell; `stringCopyValid` uses s1 `talmaStrCopy` String cell. |
| `main` pipeline | `:10265-10338`, injection `:10320-10326` | scans/prelude injection | **change** around `:10320-10326`: add `usesS3`/`formsUseS3` and `injectUtf8Prelude` while keeping literal `(let usesView (formsUseView formsL))`, `(injectStrPrelude formsP0)`, and `(injectViewPrelude formsP)` substrings. |

### 7.1 Mirror hunt

- **Builtin enumeration mirrors:** `isBuiltin` (`:2605`) gates elaboration,
  `tcBuiltin` (`:6785`) types args/results, `emitBuiltinDispatch` (`:8224`)
  emits code, `collectRefs` (`:7440`) registers direct-call helpers. All four
  must list the eight s3 names; a missing one gives an unknown-builtin die, a
  type error, a trap, or an undefined `fnN`.
- **Result-type mirror:** `tcBuiltin` and `crwTerm` TBuiltin (`:5955`) must
  agree on `stringCopyValid` returning `Prim(String)`; otherwise a
  `let`-bound validated String is typed Long and not dropped (M2 analog).
- **Borrow mirror:** `paramEscapesFix` TBuiltin (`:4098`) and
  `paramEscapesFixArgsBorrow` (`:4148`) must treat s3 builtin operands as
  borrow; otherwise a String/StringView parameter used only in validation/
  decode/encode becomes escaping and leaks (M3 analog).
- **Prelude-scan mirror:** `formsUseS3` must mirror the eight s3 builtin
  names; `injectUtf8Prelude` is conditional on `usesS3`; `strPrelude` is
  co-injected for `usesString || usesView || usesS3`; `viewPrelude` remains
  conditional on `usesView`; `utf8Prelude` never injects for a non-s3 program.
- **Direct-call mirror and exact helper mapping:** every s3 builtin is emitted
  as one direct helper call with no inline loads or pointer arithmetic in
  `emitBuiltinDispatch`; the helper name is the one registered in
  `collectRefs`'s `TBuiltin` arm for that builtin. `emitBuiltinStrCall` emits
  `call fnN` and `emitFnDecls` needs the fnRef.

| builtin | helper in `utf8Prelude` | `collectRefs` registration for the builtin | `emitBuiltinDispatch` emit |
|---|---|---|---|
| `bytesValid(p, n)` | `talmaBytesValid ((p i64) (n i64)) i64` | `talmaBytesValid` | direct call with `(p, n)` |
| `stringValid(s)` | `talmaStrValid ((s i64)) i64`; loads len at `s`, calls `talmaBytesValid (iadd s 8) len` | `talmaStrValid` | direct call with `(s)` |
| `viewValid(v)` | `talmaViewValid ((v i64)) i64`; calls `talmaBytesValid (loadI64 v+8) (loadI64 v+16)` | `talmaViewValid` | direct call with `(v)` |
| `stringCopyValid(p, n)` | `talmaStrCopyValid ((p i64) (n i64)) i64`; length bounds exit 136, `talmaBytesValid` false -> exit 137, then `talmaStrCopy p n` | `talmaStrCopyValid` | direct call with `(p, n)` |
| `utf8DecodeAt(s, i)` | `talmaUtf8DecodeAt ((s i64) (i i64)) i64` | `talmaUtf8DecodeAt` | direct call with `(s, i)` |
| `viewDecodeAt(v, i)` | `talmaViewDecodeAt ((v i64) (i i64)) i64` | `talmaViewDecodeAt` | direct call with `(v, i)` |
| `utf8ScalarLen(sc)` | `talmaUtf8ScalarLen ((sc i64)) i64` | `talmaUtf8ScalarLen` | direct call with `(sc)` |
| `utf8Encode(sc, out)` | `talmaUtf8Encode ((sc i64) (out i64)) i64` | `talmaUtf8Encode` | direct call with `(sc, out)` |

  `talmaBytesValid` is defined before the wrappers in `utf8Prelude`;
  `talmaStrCopyValid` calls `talmaBytesValid` and `talmaStrCopy` from the
  co-injected `strPrelude`, and `talmaStrValid`/`talmaViewValid` call
  `talmaBytesValid`. Those internal prelude calls resolve among injected
  prelude forms (as `viewPrelude` already calls `talmaIncRc`/`talmaDropString`).
  `collectRefs` registers only the per-builtin entry helper in the table; the
  prelude helpers are defined by `utf8Prelude` itself. Prelude pointer
  parameters use i64 like the s1/s2 preludes; the public builtin signatures in
  §1 use ptr where shown.
- **Cell/type mirror:** no new cell/type; `stringCopyValid` delegates to s1
  `talmaStrCopy`, so shape (b), `tyIsDropTracked`, `buildDropCall`
  (`talmaDropString`), `synthVariantDropChain` field drop, and transmute
  guard remain the single paths. `Utf8` helpers use i64/ptr only.
- **No prelude self-trigger:** `formsUseString`/`formsUseView`/`formsUseS3`
  scan exact SIdent names; compiler source has an internal `utf8Valid`
  function but no executable s3 surface names; new helper/prelude names are
  bytes constants and string payloads, not SIdents in defn bodies. The
  compiler's own `.clif` must contain zero s3 prelude functions.

### 7.2 Re-derivation findings (S3-M)

- **S3-M1 `stringCopy` cannot validate.** The `((i*37)+11)&255` fill byte 4
  is 0x9F; inherited `view_nocopy`/`view_ops`/`view_ops_raw`/`str_ops`/
  `wc_str` call `stringCopy` on it. Validating `stringCopy` fails V6/V14 and
  benchmarks; keep raw `stringCopy` and add `stringCopyValid`. Falsifier:
  V6/V14 fails after a `stringCopy` validation arm.
- **S3-M2 mid-scalar view validity.** Inherited `view_bytes.talma` expects
  `(stringSlice "éA" 1 2)` valid; changing `stringSlice`/`viewSlice` breaks
  V4/V5. Keep s2 semantics; new boundary-aware ops deferred. Falsifier: V4/V5
  fails.
- **S3-M3 `stringCopyValid` result-type mirror.** `crwTerm` must return
  `(prim (string))` for `stringCopyValid`; omit it and a let-bound validated
  String is typed Long, not dropped. Keep s2 V10's exact `(prim (stringView))`
  line untouched. Falsifier: interposer leak on a let-bound `stringCopyValid`
  fixture when the arm is removed.
- **S3-M4 s3 builtin borrow list.** Add the eight s3 names to
  `paramEscapesFix`'s borrow condition via `paramEscapesFixArgsBorrow`; keep
  the exact G7 substring. Falsifier: interposer leak with a String/StringView
  param used only in `stringValid`/`utf8DecodeAt`/`utf8Encode`.
- **S3-M5 `collectRefs` helper registration.** Register exactly one helper per
  builtin from the §7.1 mapping: `bytesValid` -> `talmaBytesValid`,
  `stringValid` -> `talmaStrValid`, `viewValid` -> `talmaViewValid`,
  `stringCopyValid` -> `talmaStrCopyValid`, `utf8DecodeAt` ->
  `talmaUtf8DecodeAt`, `viewDecodeAt` -> `talmaViewDecodeAt`,
  `utf8ScalarLen` -> `talmaUtf8ScalarLen`, `utf8Encode` -> `talmaUtf8Encode`.
  Missing registration -> undefined `fnN` at assembly; swapped helper ->
  wrong arity/type load or undefined name.
- **S3-M6 `utf8Prelude` conditional scan and self-compile.** Surface names must
  be distinct from the compiler's internal `utf8Valid`; compiler source must
  not contain an executable s3 builtin SIdent; keep s1 G8 and s2 V1/V11 main
  substrings. Falsifier: token scan finds an executable s3 name or compiler
  own `.clif` gains an s3 helper.
- **S3-M7 no new `CoreType`/`Type`.** Scalar is i64; `CoreType.Char` stays
  inert tag 11; no parse/emit/ordinal change. Falsifier: ordinal shift or new
  type required by parser.
- **S3-M8 packed decode arithmetic.** `(scalar << 3) | nbytes` is positive for
  all valid scalars (NUL = 1, U+10FFFF = 8912892), `-1` sentinel is distinct;
  index bounds separate end-of-string from scalar 0. Falsifier: scalar 0
  mistaken for end or sentinel collision.
- **S3-M9 validator bounds before reads.** Every continuation index is
  compared with the length before `loadI8`; c5's out-of-slice bytes are never
  read. Falsifier: valgrind invalid read or truncated case accepted.
- **S3-M10 `stringCopyValid` order.** Length bounds (exit 136) then
  validation (exit 137) before `malloc`/copy; invalid input allocates and
  copies nothing. Falsifier: interposer shows an allocation on invalid input
  or exit order differs.
- **S3-M11 library no overread/no allocation.** `jsonU4` and
  `jsonEscapeScalar` reject negative `n`/`at`, `at > n`, and short remaining
  length via `(isub n at) < 4/6/12` before any read; no guard forms
  `at + 4/6/12`; bad prefix/lone surrogate returns -1; no allocation.
  Falsifier: valgrind invalid read, `at = i64max` accepted/overread,
  accepted lone surrogate, or interposer allocation.
- **S3-M12 `utf8Encode` invalid writes nothing.** Validate scalar before
  first `storeI8`; invalid negative/surrogate/>0x10FFFF returns 0 and leaves
  output unchanged. Falsifier: output byte modified on invalid scalar.
- **S3-M13 inherited s2 sed targets.** Keep literal `(paramEscapesFixArgsBorrow
  args n 0 np nl sigs)`, `(injectStrPrelude formsP0)`,
  `(let usesView (formsUseView formsL)`, `(injectViewPrelude formsP)`, the
  exact `(prim (stringView))` line/indent, `strPrelude`/`viewPrelude` bytes,
  `defnConsumeTransfers`/`isHeapTypeName` text, and `emitBuiltinViewLen` offset
  line. Any conflict is a STOP rather than editing an inherited gate.

**Falsifier for the enumeration.** A String/StringView/scalar path reaches a
compiler site not listed above or in S3-M findings. Implementation first step
runs:

```
grep -nE 'tagString|tagPrim|primKind|isHeapTypeName|tyIsDropTracked|tagDataType|tagFnType|biString|biBytes|biView|biUtf8|strPrelude|viewPrelude|utf8Prelude|formsUse|inject.*Prelude|buildDropCall|synthDropName|synthVariantDropChain|emitBuiltin|collectRefs|crwTerm|tcBuiltin|isBuiltin|parseTypeIdent|parseOneParam|tEq|main' \
  talma_s3/src/compiler.talma
```

and the token scan for the eight s3 builtin names, eight s3 helper names, and
`String`/`StringView` data variants.

---

## 8. Fixed-point expectation and bootstrap compatibility

### 8.1 Blind fixed point

**Declared blind before implementation.** The compiler's own source must not
use any new s3 surface builtin name, helper name, or new type in executable
positions. The measured token scan in §2.2 shows zero occurrences of
`bytesValid`, `stringValid`, `viewValid`, `stringCopyValid`, `utf8DecodeAt`,
`viewDecodeAt`, `utf8ScalarLen`, `utf8Encode`, and the helper names in the s2
source; the compiler's internal `utf8Valid` (`count 2`) is not a surface
builtin and `formsUseS3` does not list it. In the s3 source, new names appear
only as bytes-constant declarations, string-literal payloads (prelude and
messages), and SIdent comparisons inside the compiler's own functions (those
are function names/bytes constants, not the s3 builtin names). The `(data
CoreType ...)` variants `String`/`StringView` remain the only executable-candidate
tokens and are removed by `expandDataDecls`; no `(StringView)` match arm is
added (s2 `cwTy` pre-match `tagStringView` stays). `usesString`/`usesView`/
`usesS3` are 0 on self-compile; no `utf8Prelude` is injected into the
compiler's own `.clif`.

Evidence at freeze: token scan zero for s3 names/helpers; gate (5)
`clif_A == clif_B` expected `same`; gate (8) `clif_B == clif_C` expected
green; gates 24c/24d/24e byte-identical for non-s3 fixtures; compiler own
`.clif` has 0 s3 prelude functions and 0 s1/s2 prelude functions. Falsifier:
`usesS3=1` on self-compile, gate (5) `differ`, or s3 helper functions in the
compiler `.clif`.

### 8.2 Bootstrap with the parent s2 compiler and inherited targets

Gate (2) builds P from `talma_s2/frozen.clif` and compiles the s3 source. The
s3 source adds no `(data ...)` declarations, no new type annotations, and no
executable s3 builtin calls (builtins are not invoked in the compiler's own
source; `utf8Valid` continues as the compiler's internal function). The new
`utf8Prelude` is a bytes literal that s2 emits as data and does not parse; the
new `formsUseS3`/`injectUtf8Prelude` functions use only types s2 knows
(`Surface`, `i64`, list/bytes helpers). Therefore gate (2) holds, and gate
(5) compares s2 parent and s3 child on the same s3 source with `usesS3=0`;
expected `same`. Gate (8) expected green.

Conditional injection rule: `usesView = formsUseView formsL`, `usesS3 =
formsUseS3 formsL`; `strPrelude` injected when `litUsed || formsUseString ||
usesView || usesS3`; `viewPrelude` injected when `usesView`; `utf8Prelude`
injected when `usesS3`. A view-only non-s3 program keeps the s2 path exactly;
a non-view non-s3 program gets neither s1/s2 nor s3 prelude; non-s3 programs
stay byte-identical to s2 parent output. Inherited s2 `sed` targets at risk
and preservation:

| inherited target | s2 check-step | s3 preservation |
|---|---|---|
| s1 G7 `(paramEscapesFixArgsBorrow args n 0 np nl sigs)` | `:1430` | extend the condition around the same call; keep the exact call substring literal |
| s1 G8 `(injectStrPrelude formsP0)` | `:1451` | keep the s2 `formsP` line literal in main |
| s1 G9/s2 V12 `(icmpEq (tagOf (pTy p)) (tagDataType))` | `:1472`, `:1849` | keep `defnConsumeTransfers` unchanged |
| s1 G10/s2 V9 `(sliceEqCstr tp tl (addrOf tyI8Name))` | `:1504`, `:1776` | keep `isHeapTypeName` unchanged |
| s1 G2-G5 `strPrelude` targets | `:1321`, `:1344`, `:1371`, `:1401` | `strPrelude` byte-identical |
| s1 G1 `(icmpEq (utf8Valid p len) 0)` in `lowerStrNode` | `:1301` | `lowerStringLits`/`lowerStrNode` unchanged |
| s2 V1 `(let usesView (formsUseView formsL)` | `:1556` | keep that line literal; add `usesS3` on a following `let` |
| s2 V2-V9/V13 `viewPrelude` targets | `:1575`, `:1611`, `:1631`, `:1658`, `:1713-1729`, `:1749`, `:1888` | `viewPrelude` byte-identical |
| s2 V4 `(cwiLoadOff cw1 (addrOf clLoadI64Sp) base 16)` | `:1638` | `emitBuiltinViewLen` unchanged |
| s2 V4 byte bounds `(if (iand (icmpGe i 0) ...))` | `:1631` | `viewPrelude` unchanged |
| s2 V6 `(malloc 40)` | `:1679` | `viewPrelude` unchanged (s3 helpers use no view malloc) |
| s2 V10 `^                           (prim (stringView))$` | `:1791` | keep exact line with 27 spaces when adding `stringCopyValid` result arm in `crwTerm` |
| s2 V11 `(injectViewPrelude formsP)` | `:1823` | keep s2 `formsV` line literal; add `formsU` after it |

If any s3 edit cannot keep one of these substrings, that is a STOP conflict,
not an edit to an inherited gate.

---

## 9. Asymptotic analysis

Derived; measured claims appear only in the measurement plan.

### 9.1 Runtime features

| feature | derived time | derived space | premises and step | falsifier |
|---|---|---|---|---|
| `bytesValid`/`stringValid`/`viewValid` | O(n) in validated bytes | O(1) extra | one pass; each byte read at most once; reject on first ill-formed sequence; `0 <= i < n` then `rem = n - i` with `rem < needed` rejected before load (no `i + k` bounds add) | measured cost grows faster than n; ill-formed sequence accepted; valgrind invalid read on truncated slice |
| `stringCopyValid` | O(n) validate + O(n) copy = O(n) | O(24+n) String cell on valid input; 0 allocation on invalid | length checks O(1); validation O(n) stops on invalid before malloc/copy; valid then `talmaStrCopy` one malloc `24+n`, copy n | superlinear cost; allocation/copy on invalid input; len-boundary not 136 |
| `utf8DecodeAt` | O(1) per scalar (lead + at most 3 continuations) | O(1) extra, no allocation | `i < 0`/`i >= len` reject, `rem = len - i`, `rem < needed` reject, lead range, bounded continuation checks, pack scalar<<3|len; no loop over string | cost varies with string length; allocation per call; overread; advance wrong |
| `viewDecodeAt` | O(1) per scalar | O(1) extra, no allocation | same over view bytes/len; view bounds checked | cost varies with view length; overread; split view not -1 |
| scalar iteration | O(n) time for full scan | O(1) extra, no allocation | each step consumes 1-4 bytes and advances by exactly that; no backtracking | superlinear; step advances 0/>len; per-scalar allocation; invalid returns scalar |
| `utf8ScalarLen` | O(1) | O(1) | four range comparisons on scalar | address/length-dependent or wrong length |
| `utf8Encode` | O(1) | O(1) extra; writes 1-4 bytes | validate scalar before first store; 1-4 byte stores; no loop over input | cost varies with buffer/string length; writes on invalid; wrong bytes/len |
| JSON `jsonHexVal`/`jsonU4`/`jsonEscapeScalar` | O(1) per call (4 or 12 bytes) | O(1) extra, no allocation | reject `n<0`,`at<0`,`at>n`, then `(isub n at)<4/6/12` using remaining length (no `at+k` guards); fixed 4/12-byte bounded reads; parse/join only; library pure | cost grows with document length; overread beyond n; allocation |
| String/StringView drop | unchanged: view own O(1), owner last ref O(24+len) under `talmaRcDebug=1` | unchanged | stringCopyValid returns a normal String; no new cell/walker; M9b applies to owner free | measured view drop grows with owner len while live, owner last drop flat with debug=1 |
| trap path | O(1) | O(1) | bounds exit 136 and invalid UTF-8 exit 137 branch to existing `exit` noreturn | trap cost grows or returns |

**Drop/poison analysis.** No new cell or heap type is introduced. `stringCopyValid`
returns the s1 shape (b) String cell: header 16 bytes, length 8 bytes, bytes
`n`, total `24+n`; drop runs the s1 `talmaDropString` path with aligned extent
`(iand (iadd 24 len) -8)` and tail poison for `len % 8`, unchanged from s1.
`StringView` keeps the s2 40-byte cell, view drop extent 40, and owner
reference; `utf8DecodeAt`/`viewDecodeAt`/`utf8ScalarLen`/`utf8Encode`/
validator/JSON operations allocate no cell and have no drop path. M9a
(`talmaPoison` general byte-tail fix) stays deferred; M9b (owner last drop
O(24+len) under `talmaRcDebug=1`, view own O(1)) stays unchanged. If a future
increment introduces a new cell/type, it must extend `isHeapTypeName`,
`synthDropName`, `synthVariantDropChain`, `tyIsDropTracked`, `buildDropCall`,
and drop gates; s3 does not.

### 9.2 Compiler passes and changed sites

| pass or site | derived time | derived space | premises and step | falsifier |
|---|---|---|---|---|
| `formsUseS3` scan | O(S) | O(1) | one Surface walk checking SIdent slices against eight fixed names; same shape as formsUseView | superlinear scan or missed s3 program |
| conditional `utf8Prelude` parse/merge | O(P + F*S)=O(S) fixed P,F | O(P+F) | `parseUnit(tokenize)` O(P); merge visits F forms and externDeclared scans S; only when usesS3=1 | superlinear compile or duplicate extern |
| `isBuiltin`/`tcBuiltin`/`emitBuiltinDispatch`/`collectRefs` | O(1) per node/call | O(1) | constant name comparisons/arg checks; direct helper call references constant | per-node cost grows with program or name list |
| `paramEscapesFix` TBuiltin | O(1) per node | O(1) | extend existing name condition; args walked once by ArgsBorrow | fixpoint cost above s1/s2 baseline |
| `crwTerm` TBuiltin | O(1) per node | O(1) | one extra name comparison for stringCopyValid result type | RC pass superlinear |
| `main` s3 branch | O(1) extra over O(S) scans | O(1) | one formsUseS3 scan and conditional injectUtf8Prelude for s3 programs; non-s3 path unchanged | non-s3 compile cost/per-emit changes |
| `parseTypeIdent`/`cwTy`/`typeToEmitTag`/`cwAnyTy`/`cwiCoerceFromI64`/`bindParamVidsGo` | no new runtime site; unchanged O(1) | O(1) | s3 uses i64/ptr/String/StringView existing lowering | emitted type/coercion changes |
| `defnConsumeTransfers`/`paramsNoDropTracked`/`unrollDefns`/drop sites | unchanged | unchanged | no new cell/type; s3 builtins do not allocate except String result through existing drop gate | new drop/transmute/unroll side effect |

**A7/A6 qualification.** Scalar decode/encode/validate builtins lower to direct
helper calls (`talmaUtf8DecodeAt`, `talmaViewDecodeAt`, `talmaUtf8ScalarLen`,
`talmaUtf8Encode`, `talmaBytesValid`, `talmaStrCopyValid`), following s1/s2
direct helper-call convention; per-scalar helper call cost is constant and
inherits the A7 qualification. The s3 benchmark includes a raw decode/encode
control (raw `loadI8` arithmetic on the same corpus) to measure the helper
delta and per-scalar instruction cost across three sizes; falsifier:
per-scalar instruction delta varies with input length, or validation/iteration
shows a non-constant cost beyond the helper-call delta. No-copy view/string
shape costs are unchanged.

---

## 10. Measurement plan

### 10.1 Benchmark corpus extension

The implementation PR extends `talma_benchmarks/strings/` with:

- `utf8_ops/{utf8_ops.talma,utf8_ops.c,utf8_ops.rs}`: fill a deterministic
  well-formed UTF-8 buffer of size `n` (for example repeat a fixed pattern of
  ASCII/2-/3-/4-byte scalars, or generate scalar ranges deterministically);
  validate with `stringCopyValid` (or `bytesValid` + `stringCopyValid`);
  iterate with `utf8DecodeAt`, folding scalar values into a 16-bit hash and
  counting scalars; drop the String. Talma takes `n` from a source constant;
  C (`-O0`, `-O2`) and Rust (`-O`) peers perform equivalent UTF-8 validation
  and scalar decode over their own buffers with the same output.
- `json_escape_ops/{json_escape_ops.talma,json_escape_ops.c,json_escape_ops.rs}`
  (or a combined workload; at least one JSON escape workload): a deterministic
  buffer of `\uXXXX` escapes including BMP and surrogate pairs; parse via the
  spliced JSON library (`jsonEscapeScalar`), encode scalars with
  `utf8Encode`, fold output bytes; peers perform the same JSON escape decode/
  encode; output equality `cmp`.
- `utf8_ops_raw.talma` raw-load/raw-decode control: same well-formed buffer,
  raw `loadI8` scalar decode arithmetic without s3 decode helper calls, for
  the A6/A7-style instruction comparison.
- Three or more sizes per workload (for example `200000`, `2000000`,
  `20000000` bytes/escapes, or the largest completing under the 60 s cap);
  output equality across Talma, C-O0, C-O2, Rust checked byte-for-byte with
  `cmp` before timing.
- `run.sh` seed selection defaults to `talma_s3/frozen.clif`, accepts
  `SEED=<path>` or first positional path, records seed path/bytes/sha256,
  writes `talma_s3/RESULTS.md`, and leaves `talma_s2/RESULTS.md`,
  `talma_s1/RESULTS.md`, and `talma_benchmarks/strings/RESULTS.md` unchanged.
- Run rules: quiet check (`ps aux` process above 5% CPU exits nonzero before
  timing or writing results); best-of-9 with N recorded; minimum, median,
  population variance per cell; 32 GB vmem run cap and 60 s per-process cap;
  4 GB vmem compile cap; empty-process instrument floor; separate peak RSS
  pass with `os.fork`/`os.wait4` `ru_maxrss` (KiB).

### 10.2 Instruments and limits

| instrument | command / form | measures | cannot see |
|---|---|---|---|
| malloc/free/bytes interposer | `LD_PRELOAD` counters (`M F LIVE BYTES`) on validation/decode/encode/JSON fixtures and `utf8_ops` | allocation/free counts and requested bytes; one `24+n` String allocation for `stringCopyValid`, zero for predicates/decode/encode/library | missing free site; overread inside allocation; RC value |
| native overread/truncation test | c5-style slices with continuation bytes present beyond length; valgrind/guard-page or sentinel bytes | no read past `n`; truncated rejects | reads inside same allocation beyond logical length unless guarded |
| Valgrind memcheck | `valgrind --leak-check=full --error-exitcode=99` (version recorded) over validator reject/truncated fixtures, iteration, JSON library, `stringCopyValid`; inherited host condition if valgrind absent | invalid reads/writes, definite leaks | RC imbalance; slowdown bars timing; not logical overread within allocation |
| poison and dec-below-zero traps | existing `talmaPoison`/`talmaDecRc`/`talmaRcGuard` (exit 134/135) on String/StringView fixtures | dropped owner/view poisoning, rc below zero/guard | new s3 calls allocate no cells; traps cannot see validity |
| `perf stat` | `perf stat -e cycles,instructions,cache-misses,branch-misses -x, -o out -- <largest utf8_ops>` and `-e instructions:u` min-of-3 across sizes | cycles/instructions/cache/branch misses; per-scalar/byte delta | short phases; no RC/heap correctness; host PMU restrictions |
| `perf record` | `perf record -g -o out -- <largest utf8_ops>` | sampled hot sites if permitted | host `perf_event_paranoid`/PMU restriction can fail (inherited s2 condition); no correctness |
| peak RSS | separate `os.wait4` pass, `ru_maxrss` KiB | peak resident set | phase attribution, loader baseline, not timing |
| fixed-point gate | `talma_s3/check-step.sh` gates (5)/(8), token scan, own `.clif` prelude grep | self-hosting/blind fixed point | external s3 correctness; not a benchmark |

### 10.3 Performance questions and falsifiers

- **Validation linear:** measured `utf8_ops` validation cost at three sizes;
  falsifier: per-byte time/cost ratio grows materially above the size ratio
  (superlinear). Instrument floor and caps recorded.
- **Scalar iteration constant per scalar:** `perf stat` instructions per
  scalar and wall medians for `utf8_ops` across three sizes; falsifier:
  instruction cost per scalar varies with input length or a step extends over
  more than 4 bytes.
- **No per-scalar/no-JSON allocation:** interposer on iteration/encode/JSON
  fixtures shows zero malloc/free; falsifier: MALLOC > expected one
  String allocation (or >0 for pure validation/decode/encode/JSON).
- **A6/A7 qualification:** raw `utf8_ops_raw` vs `utf8_ops` instruction/
  wall comparison; helper call expected constant per scalar and raw control
  faster on longer loops; falsifier: per-scalar delta varies with length or a
  non-constant copy/validation cost appears.
- **M9b unchanged:** view/string drop observations remain as s2
  (`view_drop_live` flat, last-owner drop includes `talmaRcDebug=1` poison);
  falsifier: s3 changes `rcPrelude`/`talmaPoison`/`strPrelude`/`viewPrelude`
  or drop extent.

No performance claim is recorded without the exact command, machine, flags,
caps, N, variance, conditions, instrument floor, and limits.

---

## 11. Gate plan and tier artifacts

### 11.1 Inherited check-step

`talma_s3/check-step.sh` copies `talma_s2/check-step.sh` and changes only
header paths and labels: `SRC="$ROOT/talma_s3/src/compiler.talma"`,
`PARENT_FROZEN="$ROOT/talma_s2/frozen.clif"`, echo line, and step labels.
All inherited gates stay unmodified: 1-24, R1/R2/T22/T23, P1a F0-F7, P1b
F0-F8, the model corpus step, s1 G1-G10, s2 V1-V14. No threshold loosened, no
case deleted, no fixture path changed. The s3 block appends U1-U13; positive
arms reuse child B, fault arms `sed` with match-nonempty assertion or use a
fixture/CLIF fault and rebuild a fault compiler from parent P.

### 11.2 s3 gates

| gate | positive arm | fire-on-fault arm |
|---|---|---|
| U1 validator model corpus | `bytesValid` boundary fixture: `n < 0` returns 0 without read, empty `n = 0` returns 1 without read; accepts/rejects all six model cases: `C3 A9 41` scalar 233/65; overlong `C0 AF`, `E0 80 AF`, `F0 80 80 AF` rejected; surrogate `ED A0 80`, `ED BF BF` rejected, `ED 9F BF`, `EE 80 80` accepted; lone `80`/`BF` rejected; truncated `C3` n1, `E2 82` n2, `F0 9F 98` n3 with continuation bytes present outside length rejected; plus gaps `F5`..`FF` and `F4 90 80 80` rejected; `F4 8F BF BF` (U+10FFFF) and `F0 90 80 80` (U+10000) accepted; `EF BF BE`/`EF BF BF` noncharacters accepted; NUL `00` valid; empty `n=0` valid | sed removes overlong lead/surrogate bound/truncation/lead-range/`0xF4` second-byte upper bound (`80..8F`, >U+10FFFF) checks (match-nonempty), rebuild; removing the `0xF4` upper bound makes the `F4 90 80 80` rejection fixture accept the sequence and fail; other faults make their corresponding fixtures fail |
| U2 validator wrappers/no overread | `bytesValid`, `stringValid`, `viewValid` agree on raw/String/view; split view independent; negative n returns 0, n=0 returns 1 without read; `utf8DecodeAt`/`viewDecodeAt` with `i = 9223372036854775807`, `i = -1`, and near-end indices with fewer than 1-4 bytes remaining return `-1` with no overread; valgrind/guard test no invalid read on c5-shaped truncation | sed removes bounds/remaining-length check before continuation load or changes wrapper argument; rebuild; boundary/truncated case overreads/accepts |
| U3 `stringCopyValid` | valid raw bytes produce String with exact bytes, one `24+n` malloc, flat drop; invalid bytes exit 137 with no malloc/copy; len -1/4294967288 exit 136; empty len 0 valid; predicates return 0/1 without trap | sed changes validation to skip exit137 or reorders after malloc; invalid input allocates/returns; fault asserts failure |
| U4 scalar decode | `utf8DecodeAt`/`viewDecodeAt` for ASCII, 2/3/4-byte scalars, NUL packed 1, end/out-of-range/invalid/truncated -> -1; advance correct; view split start/tail -> -1; no read past length | sed removes E0/ED/F0/F4 check, continuation check, or advances wrong; corresponding fixture fails |
| U5 scalar iteration | caller loop over mixed valid String counts/sums scalars, advances 1-4, ends at len, invalid -> -1; view iteration over moved bounds; interposer zero allocation; no backtracking; valgrind clean | sed alters packed advance/lead check or injects allocation; iteration count/sum/alloc fails |
| U6 scalar length/encode | `utf8ScalarLen`/`utf8Encode` values for 0/127/128/0x7FF/0x800/0xD7FF/0xE000/0xFFFF/0x10000/0x10FFFF/noncharacters; bytes exact; invalid negative/surrogate/>0x10FFFF returns 0 and writes nothing | sed changes lead/mask/length/range or writes before validation; fixture fails/no-write check fails |
| U7 JSON library c6-equivalent | spliced library: `\u00e9` -> C3 A9 (scalar233, consumed6); `\ud83d\ude00` -> F0 9F 98 80 (scalar0x1F600, consumed12); lone high/low, high+non-low, bad hex, truncated -> -1; `utf8Encode` re-encode valid via `bytesValid`; boundary fixtures: `at = 9223372036854775807`, negative `at`, negative `n`, and `at` close to `n` with fewer than 4, 6, or 12 bytes remaining each return `-1` with no overread for `jsonU4`/`jsonEscapeScalar`; no allocation | sed removes surrogate join/lone check/hex validation/remaining-length bound or forms `at+k`; fixture accepts, wraps, or overreads |
| U8 model corpus preserved | inherited `talma_strings/model/run.sh` exit 0, six PASS, three rule-drops; s3 model step c6-equivalent passes | library rule-drop sed (match-nonempty) causes c6-equivalent failure |
| U9 conditional prelude/scan | s3-only program triggers `utf8Prelude` and `strPrelude`; all eight helpers are present (`talmaBytesValid`, `talmaStrValid`, `talmaViewValid`, `talmaStrCopyValid`, `talmaUtf8DecodeAt`, `talmaViewDecodeAt`, `talmaUtf8ScalarLen`, `talmaUtf8Encode`) and each builtin emits the mapped direct call; program omitting extern malloc/memcpy/exit compiles; s2 view-only program (`usesS3=0`) emit byte-identical to s2 parent; non-s3/non-view program byte-identical and no prelude functions | sed disables `injectUtf8Prelude`/`usesS3` or drops a wrapper (`talmaStrValid`/`talmaViewValid`)/`collectRefs` entry; s3 program fails compile unknown function or wrong helper; or token/s2-byte-identity fails |
| U10 fixed point/token scan/inherited sed | gate (5) `same`, gate (8) green, gates 24c/24d/24e; compiler own `.clif` 0 s3/s2/s1 prelude functions; token scan zero executable s3 names; inherited s1 G7/G8 and s2 V1/V10/V11 target substrings still present | inject executable s3 SIdent/force usesS3; compiler `.clif` gains prelude or gate5 differs; sed target missing fails gate |
| U11 no new cell/drop/RC | `stringCopyValid` String and view/string drops flat under interposer; validation/decode/encode/JSON zero allocations; one `24+n` String allocation and flat drop for a valid copyValid fixture; no new walker/poison extent; M9b view/owner drop observations unchanged | sed alters copyValid result/drop or adds allocation; interposer leak/undefined drop fails |
| U12 valgrind/no-overread | valgrind `--leak-check=full --error-exitcode=99` version recorded on validator reject/c5 truncation, iteration, JSON, copyValid fixtures: 0 errors, no invalid read/write, no definite leak; native truncation/overread check | sed removes bounds before continuation load or corrupts decode; valgrind/truncation check fails |
| U13 benchmark instrumentation | `utf8_ops`/`json_escape_ops` output equality across Talma/C-O0/C-O2/Rust; interposer zero extra allocation for validate/decode/encode/JSON; peak RSS and A6/A7-style raw control recorded in `talma_s3/RESULTS.md` | sed changes helper malloc/decode/length or raw control; equality/no-allocation/instruction gate fails |

### 11.3 Fixture constraints and artifacts

Every fixture declaring a `(data ...)` form declares
`(extern "malloc" ((size i64)) ptr)` (F3 latent crash; a no-supply arm
without data forms is the exception). Arbitrary bytes are built at runtime
with `storeI8` into a `malloc`'d buffer (F2); no non-UTF-8 literal payload.
Fixtures omitting externs test prelude supply/dedup. JSON fixtures splice
`talma_s3/lib/json_escape.talma` at build time (no module form).

Implementation PR artifacts:

- `talma_s3/src/compiler.talma` with eight builtins, conditional `utf8Prelude`,
  scans, and exact inherited target substrings;
- `talma_s3/lib/json_escape.talma`;
- `talma_s3/check-step.sh` (inherits `talma_s2/check-step.sh`; header
  paths/labels only; s3 gates U1-U13; new model s3 step);
- `talma_s3/test/**` fixtures;
- `talma_s3/frozen.clif` (converged B emit, self-reproducing) and
  `talma_s3/FREEZE_READINESS.md`;
- `talma_s3/RESULTS.md`;
- benchmark corpus extension under `talma_benchmarks/strings/` and `run.sh`;
- `.github/workflows/ci.yml:17` repointed to `bash talma_s3/check-step.sh`.

Freeze bar: `bash talma_s3/check-step.sh` exits 0; inherited s1/s2 gates and
model step unmodified green; U1-U13 green both arms; token scan zero
executable s3 names; gate (5) `same`; gate (8) `clif_B == clif_C`; gates
24c/24d/24e byte-identical; compiler own `.clif` no s1/s2/s3 prelude
functions; `talma_s3/frozen.clif` reproduces byte-identically; benchmark
results with commands/conditions/flags/caps/N/variance/floor/peak RSS;
valgrind clean locally (conditional host); CI green.

---

## 12. Open items and tracked findings

### 12.1 s1/s2 findings with s3 status

- **F1 lexer `errNonAscii` unreachable:** unchanged, unfixed; s3 validation
  is runtime in `utf8Prelude`, not the lexer.
- **M9a general `talmaPoison` byte-tail fix:** deferred; view extent 40 fixed;
  String copyValid uses s1 `talmaDropString` aligned extent + tail.
- **M9b poison cost:** unchanged; view own drop O(1), owner String last drop
  O(24+owner_len) under `talmaRcDebug=1`; s3 adds no new cell/drop.
- **`usesString`/`usesView` conservatism:** unchanged; new `usesS3` scan is
  conservative over exactly the eight s3 builtin names; false positives add
  `utf8Prelude` harmlessly, false negatives need a new surface spelling and
  list update.
- **Long-as-universal bridge:** unchanged; `tEq` `:3843` carries both the
  normal inherited pointer/i64 bridge used by pointer arithmetic and
  `loadI8`/`storeI8` (the JSON library's `p i64` parameter uses this bridge,
  as the s1/s2 preludes do) and the broader i64/String/StringView
  type-confusion allowance. s3 fixtures must not rely on the
  i64/String/StringView confusion allowance; the normal pointer/int arithmetic
  in the library is expected and does not rely on that allowance.
- **G10 fault algebra:** unchanged; StringView->0 in `isHeapTypeName` removes
  accessor inc and drop field; s2 V9 shape-safe fixture remains inherited.
- **G5 valgrind CI host condition:** inherited; local/freeze runs valgrind,
  CI may skip when absent; s3 gates U12 follow the same condition.
- **A7 length sensitivity:** view/scalar helper-call emissions inherit; s3
  raw decode/encode control measures per-scalar delta and records the
  qualification.
- **View `type_tag=0` unread:** unchanged.
- **Boundary-aware views:** decided in §6: deferred, s2 byte views unchanged.
- **View reuse/transmute excluded:** unchanged; s3 adds no view/string
  transmute path.
- **Inline `viewByte` deferred:** unchanged; s3 scalar decode helpers are
  direct calls.
- **F3 data-without-malloc latent crash:** unchanged; fixture discipline
  keeps extern malloc on data forms.
- **F2 assembler UTF-8 constraint:** unchanged; arbitrary bytes built with
  storeI8; JSON escape bytes are ASCII/source literals.
- **perf record unavailable on host:** inherited s2 condition; s3 records the
  restriction and relies on perf stat for counts.
- **`talma_strings/ARC-PROPOSAL.md` is not edited.** No ARC premise is
  contradicted: §3 scalar model and §6 s3 feature are implemented as
  proposed; the only reconciliation is the explicit `stringCopy` raw-vs-
  validated discipline of §3.1/§3.5 and the s2 byte-view preservation of §6.

### 12.2 New s3 open items

- **Validator error channel / `Result` interaction:** predicates return
  0/1, decode/encode/JSON use `-1`/0 sentinels, `stringCopyValid` traps exit
  137. Phase 1 item 3 may add a non-trapping `Result`-returning constructor
  while retaining predicates and trap code; recorded for that phase.
- **JSON escape error reporting without `Result`:** `jsonEscapeScalar`
  returns `-1` for malformed/truncated/lone-surrogate escapes; callers branch
  or exit. A richer error kind is deferred until `Result` exists.
- **Noncharacters/normalization/collation:** RFC 3629 noncharacters accepted
  by s3; whether `bjq` rejects or normalizes them and normalization/collation
  handling are deferred to `bjq`/later.
- **Grapheme cluster segmentation:** out of the arc; scalar iteration is
  extensible to a cluster iterator over the same bytes later.
- **Validator vs `stringCopy` API reconciliation:** raw `stringCopy` remains
  for inherited fixtures/benchmarks and internal use; boundary code uses
  `stringCopyValid` or predicates. A future cleanup could rename/annotate raw
  copy, outside s3.
- **Scalar representation/iteration cost:** packed `i64` return avoids
  per-scalar allocation; a future `Utf8Iter` state type or surface `Char`
  type is not needed and would add Type/drop gates.
- **Boundary-aware slicing:** deferred as a library over scalar iteration
  (no representation change); if `bjq` needs an O(log n)/indexed boundary
  lookup, a later tier decides.
- **Split recommendation:** one PR recommended; fallback s3a/s3b named in
  §1. `talma_strings/ARC-PROPOSAL.md` stays unedited.

---

## Discipline carried into the tier implementation

- Every validator/iteration/encode claim is fired by a positive fixture and a
  match-nonempty `sed` fault arm; the inherited s1/s2 gates are not edited.
- Every validator rejection rule has a corpus case or a new boundary fixture,
  including c5 truncation with out-of-slice bytes (no overread).
- Every interposer/valgrind/no-allocation claim names the instrument, set,
  conditions, and what it cannot see.
- The blind fixed point is declared before implementation; token scan, gate
  (5), gate (8), gates 24c/24d/24e, and compiler-own `.clif` prelude absence
  are freeze evidence.
- `talma_strings/model/run.sh` and its six cases stay unmodified and green;
  s3 adds its own JSON library and c6-equivalent step.
- No performance claim without the command, machine, flags, caps, N,
  variance, conditions, instrument floor, and limits; s2/s1/baseline results
  are not overwritten.
- Every fixture that declares `data` declares `extern malloc`; arbitrary bytes
  are runtime-built with `storeI8` into a `malloc`'d buffer.
