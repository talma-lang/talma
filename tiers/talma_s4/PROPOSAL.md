# talma_s4 proposal: formatting and the `bjq` handoff

Staged for clearance. This increment adds only this proposal; the later
implementation PR adds `talma_s4/src/compiler.talma`, gates, fixtures,
benchmark extension, results, and the frozen seed. No compiler, gate, fixture,
benchmark, or CI change belongs to this increment.

Baseline: `main` at `9011d39ae7761956e01eb4e3a5019b2cd1eff2a7`, working tree
clean before this document. The most recent merge is PR #9
`1541d6d9aa3bdb11018c3d46829dbfe82557fba2` (`talma_s3: scalar iteration and
runtime boundary validation`), followed by the ledger commit `9011d39`. The
strings arc ladder in `talma_strings/ARC-PROPOSAL.md` §6 names four tiers;
`talma_s1` through `talma_s3` are built, and `talma_s4` is the remaining active
tier at §6 (`:753-761`). The deferred list at §6 (`:763-772`) and §10
(`:1008-1028`) excludes a growable builder, in-place reuse, interpolation,
`CoreType` changes, F1, assembler/argv changes, and locale/normalization work.

Evidence labels: a load-bearing claim is **derived** (premises and step
given), **measured** (command, instrument, conditions, and limits given), or
**hypothesis** (with the observation that would settle it). Every load-bearing
claim carries a falsifier. Line numbers cite `talma_s3/src/compiler.talma` at
the baseline unless another file is named.

---

## 1. Claim, scope, and split recommendation

**One feature.** `talma_s4` adds formatting of a scalar and an `i64` integer
into a caller-supplied fixed buffer. It supplies the two runtime append
operations needed by `build_fmt` (decimal integer formatting) and by `bjq`'s
serializer handoff (UTF-8 scalar output and JSON integer output), without a
growable builder, allocation per item, a new `Result`/`Option`, or a new
`CoreType`/`Type`. No library file is added; ordinary caller loops append
literal punctuation or static bytes with `storeI8`, while the two formatting
operations are compiler builtins so programs do not need to splice a library
or declare a trap helper.

Surface operations added by the implementation PR:

| surface | type | behavior |
|---|---|---|
| `(formatInt n out at cap)` | `(i64, ptr, i64, i64) -> i64` | append decimal representation of `n` at `out + at`; return the new cursor (`at + bytes`); structural/capacity failure traps exit 136 before any write |
| `(formatScalar sc out at cap)` | `(i64, ptr, i64, i64) -> i64` | append UTF-8 encoding of scalar `sc` at `out + at`; return the new cursor (`at + 1..4`); invalid scalar returns `0` and writes nothing; structural/capacity failure traps exit 136 before any write |

Both operations have arity four, use `ptr` for the destination buffer and
`i64` for the value, cursor, and capacity, and return `i64` (the new cursor).
They reuse the s3 scalar model: a scalar is an `i64` in `0..0x10FFFF` excluding
surrogates `0xD800..0xDFFF`; noncharacters are accepted as in s3; NUL is scalar
`0`. The bytes they write are well-formed UTF-8 by construction, and decimal
integer output is ASCII, a subset of UTF-8. Neither operation returns a
`String` or allocates a cell.

**What this proposal does not build.** A growable string builder or
`StringBuilder` cell; in-place String reuse or transmute; general-purpose
formatting (width, alignment, padding, bases other than decimal, separators,
floats, scientific notation, printf-style templates); numeric parsing;
interpolation; locale/normalization/collation; grapheme clusters; a `Result`
or `Option` error channel; modules or standard library (phase 1 item 2);
`bjq` itself; `talma_s4/lib/`; changes to `stringCopy`, `stringCopyValid`,
`stringSlice`, `viewSlice`, `viewByte`, `utf8Encode`, `utf8DecodeAt`, or
`jsonEscapeScalar`; and any new exit code.

**Split recommendation.** One implementation PR is recommended. Its bound is:
two builtin names and two helper names, one conditional `fmtPrelude` bytes
constant with two helpers (`talmaFormatInt`, `talmaFormatScalar`),
`formsUseFmt`/`injectFmtPrelude`, one `tcBuiltinQuad` arity-4 helper beside
`tcBuiltinTernary`, additive edits at `isBuiltin`/`tcBuiltin`/`paramEscapesFix`/
`collectRefs`/`emitBuiltinDispatch`, the main conditional injection preserving
all inherited exact lines, s4 fixtures and gates W1-W9, a retargeted
`build_fmt_s4.talma` (keeping `build_fmt.talma` as the baseline source) plus a new `format_ops` workload and raw control, `RESULTS.md`,
`FREEZE_READINESS.md`, frozen seed, and the CI repoint. This is smaller than
s3's eight-builtin bound and larger than a no-compiler-change library PR. If
the auditor requires a split, the named fallback is:

- **s4a:** `formatInt`/`formatScalar` builtins, `fmtPrelude`, scan/injection,
  `tcBuiltinQuad`, fixture matrix/bounds/allocation gates W1-W3 and W6-W8,
  minimal `build_fmt_s4.talma` output check, freeze and seed.
- **s4b:** `bjq` handoff fixture, `format_ops`/`format_ops_raw` benchmark
  workload and full measurement, W4/W5/W9, results/freeze record, CI repoint;
  no representation change and no new builtins. Each split tier that needs a
  bootstrap parent would carry its own frozen seed or use the s4a freeze as its
  parent seed; that detail is the auditor's to decide only if a split is
  required.

**Scope falsifier.** A `build_fmt` or `bjq` serializer requirement that needs a
growable builder, per-item allocation, concatenation, a new cell/type, or a
surface outside scalar/integer formatting. None is recorded: `build_fmt` uses
one preallocated buffer (`build_fmt.talma:77`) and a cursor, and `bjq`'s named
handoff is parse `\u` to scalar (`s3`), encode scalar (`s3`), build the output
(`s4`), all expressible with a fixed caller buffer and append cursors.

---

## 2. Baseline and pre-flight re-derivation

### 2.1 Measured baseline

```
$ git rev-parse HEAD
9011d39ae7761956e01eb4e3a5019b2cd1eff2a7
$ git status --short
(no output; clean tree)
$ git log --oneline -2
9011d39 docs: update development ledger
1541d6d talma_s3: scalar iteration and runtime boundary validation (#9)
$ wc -l talma_s3/src/compiler.talma talma_s3/check-step.sh talma_s3/PROPOSAL.md talma_strings/ARC-PROPOSAL.md
10424 talma_s3/src/compiler.talma
2305 talma_s3/check-step.sh
1104 talma_s3/PROPOSAL.md
1099 talma_strings/ARC-PROPOSAL.md
$ wc -c talma_s3/frozen.clif
904689 talma_s3/frozen.clif
$ sha256sum talma_s3/frozen.clif
00211c3af652f23d378b2db038266f6bc5f05babeb428888b5478be184394f60  talma_s3/frozen.clif
$ sed -n '17p' .github/workflows/ci.yml
      - run: bash talma_s3/check-step.sh
$ ls talma_s4
ls: cannot access 'talma_s4': No such file or directory
$ wc -l talma_strings/model/run.sh talma_strings/model/utf8.talma
141 talma_strings/model/run.sh
136 talma_strings/model/utf8.talma
```

The model corpus is unchanged from s3: six cases (`c1`-`c6`), `run.sh` 141
lines, `utf8.talma` 136 lines. `talma_s3/RESULTS.md` records the s3 benchmark
conditions and numbers; `talma_benchmarks/strings/RESULTS.md` is the committed
pre-feature baseline (P1b) with `build_fmt` measurements at 200000, 2000000,
and 20000000 records (`:49-51`), and remains read-only.

### 2.2 Ladder premise and `ARC-PROPOSAL.md` citations

Verified against `talma_strings/ARC-PROPOSAL.md` at `9011d39`:

- §6 heading `### talma_s4: formatting and the bjq handoff` is `:753`.
- `:755-757` says one feature: formatting a scalar and an integer into a
  string, the half of `build_fmt` that a string type can absorb, written in
  `s3`'s language.
- `:759-761` says after `s4`, `bjq`'s string needs are covered: parse `\u` to a
  scalar (`s3`), encode a scalar (`s3`), build the output string (`s4`), and
  whether `bjq` is built next is not this arc's decision.
- `:763-772` and `:1008-1028` defer the growable builder, in-place reuse,
  interpolation, noncharacter/normalization policy, locale work, and any
  `CoreType` change. `:1025-1027` also defer the phase 1 item 2 surface
  (modules, standard library, argv); benchmark fixtures use compile-time size
  constants.
- `docs/TOOL_LANGUAGE_PLAN.md:68-71` names runtime strings and bytes as phase 1
  item 1; `:81-83` places floats/numeric parsing/JSON library work in item 5
  and conditions it on the chosen tools.

No other proposal is queued in the ladder: s1-s3 are merged and s4 is the
remaining active tier.

### 2.3 Workload premises

**`build_fmt` (`talma_benchmarks/strings/build_fmt/build_fmt.talma`).** Verified:
each record appends `"key="`, decimal `i`, `" sum="`, decimal `(i*3)`, and
`"\n"` into one preallocated buffer with a cursor (`:46-60`); `appCstr :26`
walks a static NUL-terminated byte string; `appNum :46` currently handles only
nonnegative values, writes digits least-significant first with `irem`/`idiv`
(`:32-35`) and reverses in place (`revRange` `:37-43`; stores `:41-42`);
`main :75` allocates one buffer
`(iadd (imul m 48) 64)` at `:77`; output is `<cursor> <checksum>` at `:68-73`.
Records use nonnegative `i` and `i*3`; the formatting primitive must preserve
these outputs while adding correct negative and `i64` extreme semantics.

**Baseline provenance.** `build_fmt/build_fmt.talma` is the pre-feature
raw-buffer fixture measured against `talma_p1b/frozen.clif` and recorded in
`talma_benchmarks/strings/RESULTS.md:49-51`; `talma_benchmarks/strings/README.md:5,16`
names it as that baseline source. It stays unchanged so that baseline remains
reproducible from the tree. The s4 workload is a new
`build_fmt/build_fmt_s4.talma` using `formatInt`; it shares the unchanged C and
Rust peers, and README names both sources.

**`bjq` handoff.** Derived requirement from `ARC-PROPOSAL.md:759-761` and
`s3`: a JSON serializer receives an input buffer, decodes `\uXXXX` and
surrogate pairs with `jsonEscapeScalar` (`talma_s3/lib/json_escape.talma`),
obtains a scalar in `0..0x10FFFF` excluding surrogates, appends that scalar as
UTF-8 bytes, appends integers as JSON numbers, and appends literal JSON
punctuation and unescaped bytes through caller-controlled writes. The s3
library returns `(scalar << 8) | consumed` or `-1`; s3 provides
`utf8ScalarLen`/`utf8Encode`; s4 must append the scalar and integer into the
serializer's output buffer without per-item allocation.

### 2.4 Token scan for proposed names

Measured on `talma_s3/src/compiler.talma` with comments and string literals
stripped:

```
$ python3 - <<'PY'
import re
s=open('talma_s3/src/compiler.talma').read()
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
toks=re.findall(r'[A-Za-z_][A-Za-z0-9_-]*', ''.join(out))
for n in ['formatInt','formatScalar','talmaFormatInt','talmaFormatScalar',
          'fmtPrelude','formsUseFmt','injectFmtPrelude','tcBuiltinQuad',
          'String','StringView','utf8Valid']:
    print(n,toks.count(n))
PY
formatInt 0
formatScalar 0
talmaFormatInt 0
talmaFormatScalar 0
fmtPrelude 0
formsUseFmt 0
injectFmtPrelude 0
tcBuiltinQuad 0
String 1
StringView 1
utf8Valid 2
```

The zero counts support a blind fixed point for the new surface and helper
names (§9). After implementation, the compiler's own new function/constant
identifiers (`nodeUsesFmt`, `formsUseFmt`, `injectFmtPrelude`, `fmtPrelude`,
`tcBuiltinQuad`, `biFormatInt`, `biFormatScalar`) are expected to appear in
compiler source; the zero scan applies to the surface names `formatInt`,
`formatScalar` and helper names `talmaFormatInt`, `talmaFormatScalar`, the same
split s3 used for its builtins/helpers versus its compiler functions.

### 2.5 Collision and inherited-target checks

- Trap codes in the s3 compiler and tests: 134 and 135 are RC guards
  (`rcPrelude`), 136 is length/bounds (`stringCopy`, `stringSlice`,
  `viewSlice`, `viewByte`, `strCopyValid` length), 137 is invalid UTF-8
  (`stringCopyValid`); fixtures also use higher exit numbers as test assertion
  codes (for example 138/139 in `json_escape_s3.talma`). s4 proposes no new
  trap code and reuses 136 for format cursor/capacity; invalid scalar uses
  return 0, matching `utf8Encode`/`utf8ScalarLen`.
- `talma_s3/check-step.sh` exact inherited targets verified at `:1430`
  (`paramEscapesFixArgsBorrow`), `:1451` (`injectStrPrelude formsP0`), `:1556`
  (`let usesView`), `:1791` (27-space `(prim (stringView))`), `:1823`
  (`injectViewPrelude formsP`), `:2113` (exact `usesS3`/`injectUtf8Prelude`
  line), and `:2187` (`let usesS3 (formsUseS3 formsL)`). §9 lists preservation
  rules.

---

## 3. Surface and feature boundary

### 3.1 Exact operations

Both operations are **compiler builtins**, emitting one direct helper call
each (table in §8.1). Four arguments are needed because the destination
contract includes the buffer, cursor, and capacity. Talma's builtin
typechecker has arity 1/2/3 helpers (`tcBuiltinUnary :6925`,
`tcBuiltinBinary :6938`, `tcBuiltinTernary :6952`); s4 adds `tcBuiltinQuad`
beside `tcBuiltinTernary` (same shape, checking four argument types and
arity 4). `elabBuiltin :3545` already builds a `TBuiltin` with any argument
count and needs no edit.

| builtin | binary length | helper | helper length | result type | direct call arguments |
|---|--:|---|---:|---|---|
| `formatInt` | 9 | `talmaFormatInt` | 14 | `tLong` | `(n, out, at, cap)` |
| `formatScalar` | 12 | `talmaFormatScalar` | 17 | `tLong` | `(sc, out, at, cap)` |

`formatInt (n i64) (out ptr) (at i64) (cap i64) -> i64` and
`formatScalar (sc i64) (out ptr) (at i64) (cap i64) -> i64`.

**Builtin versus library decision.** Both operations are builtins; no s4
library file is added. The alternatives were:

- **Library-only (rejected):** formatting could be written in Talma source
  with existing `utf8ScalarLen`/`utf8Encode`/`storeI8`/`idiv`/`irem`, but there
  is no module/stdlib surface (phase 1 item 2 deferred), so every program
  would splice the library; trapping the cursor/capacity bounds requires
  declaring an `exit` extern in each fixture; and `formatInt`'s `i64` minimum
  and pre-write capacity check would be repeated in every consumer. The
  workloads already import no modules; a compiler builtin gives the operation
  to `build_fmt`, `bjq`, and tests without a splice.
- **Hybrid (rejected):** a builtin pair plus a convenience library (for
  example an allocating `String` wrapper or an `appendBytes` helper) would
  enlarge the s4 surface beyond formatting a scalar and an integer and add a
  second documented API with no named workload that needs it. Literal JSON
  punctuation and `build_fmt` tags remain caller-side `storeI8` loops (existing
  `appCstr :26` in `build_fmt` is such a loop); no library is required.
- **Builtin pair (chosen):** two operations, one helper each, no cell/type,
  no allocation, and one direct call per formatted item.

### 3.2 In scope and out of scope

In scope: decimal `i64` formatting; UTF-8 scalar formatting; a fixed caller
buffer with cursor and capacity; bounds trap and invalid-scalar sentinel;
`build_fmt_s4` formatting workload (baseline `build_fmt.talma` preserved);
`bjq` handoff fixture and benchmark sketch; preservation
of s1-s3 behavior.

Out of scope: general formatting options, radix other than 10, floats
(`docs/TOOL_LANGUAGE_PLAN.md:81-83` defers floats/numeric formatting libraries
to item 5), number parsing, string interpolation, locale, normalization,
grapheme clusters, growable builder, per-item String allocation, modules,
`Result`/`Option`, and any change to `CoreType`, `Type`, String/StringView
layouts, `stringCopy`, or s1-s3 gates/fixtures. No new `CoreType` change is
justified: the two outputs are bytes in caller storage, and the existing
`String` cell/drop is unchanged.

**Falsifier.** A named workload need that cannot be met by two four-argument
fixed-buffer operations and existing `storeI8`/`stringCopyValid` primitives,
or a requirement for arbitrary formatting syntax, floats, parsing, or a
growable builder. Neither `build_fmt` (`build_fmt.talma:46-60`) nor the bjq
handoff (`ARC-PROPOSAL.md:759-761`) shows such a need.

---

## 4. Output construction and ownership decision

### 4.1 Chosen contract: fixed caller buffer with append cursor

**Chosen:** caller supplies `out` (raw `ptr`), `at` (current cursor), and
`cap` (capacity in bytes); each operation writes only in
`[out + at, out + new_at)` and returns `new_at`. The caller threads the
returned cursor through subsequent appends and keeps `cap` fixed. This is the
shape already used by `build_fmt` (`recGo :53-60`, `appCstr :26`, `appNum :46`)
and by the s3 `utf8Encode` convention (value plus destination buffer, bytes
returned), extended with cursor/capacity so the formatter can enforce its own
bounds.

- **`build_fmt_s4` (same shape as baseline `build_fmt`):** `main` allocates
  one buffer `m*48+64` (`build_fmt.talma:77`) and `recGo` threads `acc`
  through the tags and numbers (`:53-60`). Replacing `appNum` calls with
  `(formatInt i buf a1 cap)` and `(formatInt (imul i 3) buf a3 cap)` keeps one
  allocation, one buffer, and the same output; baseline `build_fmt.talma`
  remains unchanged. Capacity is the full buffer size; the cursor never reaches it
  for the chosen size (a too-small cap is a caller bug that traps 136 rather
  than corrupting memory).
- **`bjq`:** the serializer allocates a fixed output buffer sized from its
  input/mode budget, keeps an `at` cursor, appends punctuation via `storeI8`
  loops or `memcpy`, appends parsed scalars with `formatScalar`, and appends
  JSON numbers with `formatInt`. No per-token allocation or concatenation is
  required. A caller that needs a growable output can use a larger fixed
  buffer sized from its input; a growable builder is explicitly deferred
  (`ARC-PROPOSAL.md:766-767`, `:1011`).
- **Ownership and RC:** the buffer is caller-owned raw memory (malloc or
  static data). The format helpers allocate nothing, retain nothing, and drop
  nothing; they have no String/StringView parameters, no new cell, and no new
  drop walker. If the caller wants an immutable `String` result, it passes the
  cursor-bounded bytes to `stringCopyValid out len` (one `24+len` String cell,
  UTF-8 validated, dropped normally) or checks with `bytesValid`/`stringValid`.
  The formatter does not mutate a String cell or view; `stringCopy` stays
  unchecked and `stringSlice`/`viewSlice` keep byte-range semantics.
- **Well-formedness:** each valid `formatScalar` appends UTF-8 by construction;
  each `formatInt` appends ASCII. The combined buffer is well-formed only if
  every other append is also well-formed; `bytesValid`/`stringCopyValid` check
  the whole buffer at the boundary. The helpers do not append a NUL terminator
  and do not validate earlier buffer contents.

### 4.2 Rejected alternatives

- **Allocating String-returning per item
  (`(formatInt n)->String`, `(formatScalar sc)->String`):** each call would
  allocate a shape (b) String cell `24+len` and return a tracked value. At
  20,000,000 `build_fmt` records with two integers per record, that is
  40,000,000 allocations (plus per-string drops) against one fixed buffer; a
  `bjq` output with many tokens would allocate per token. Without a
  concatenation primitive, assembling items would also either copy repeatedly
  (quadratic in output size if a new String is copied per append) or require
  the growable builder the arc explicitly defers. Fixed-buffer formatting
  writes no headers, allocates nothing per item, and fits the fixed-buffer
  workload shape.
- **Hybrid (String-returning convenience plus fixed-buffer primitive):**
  duplicates the contract and introduces an allocation path with no workload
  requirement. A caller can build a String after formatting with one
  `stringCopyValid` copy if it needs one.
- **String-returning with hidden reusable builder:** would need a new mutable
  cell/type, a builder drop/RC path, and a reader/mirror enumeration for a new
  cell, which the ARC §10 does not commit to and the named workloads do not
  require.
- **Implicit global buffer:** hidden state and no ownership; rejected for the
  same reasons s1-s3 use explicit pointers and caller-owned buffers.

**Falsifier.** A workload that must append a variable number of items to a
result whose capacity cannot be bounded before appending, or a bjq requirement
that output must be returned as a String without a caller copy. Neither is
named; `build_fmt` already preallocates and `bjq`'s handoff sketch uses a fixed
output buffer. If such a requirement appears, a growable builder is a later
tier, not s4.

---

## 5. Error channel and bounds

No `Result`/`Option` is introduced; phase 1 item 3 owns that machinery. s4
keeps the s3 channel conventions:

- **Structural cursor/capacity bounds trap exit 136.** Both operations check,
  in this order and before any write: `cap < 0`, `at < 0`, `at > cap` -> `exit
  136`. This reuses the s1/s2/s3 length-bounds code. The check runs before
  scalar validation and before any capacity comparison, so an invalid cursor
  is a structural failure even when the scalar is invalid.
- **Integer capacity trap exit 136.** `formatInt` computes the exact required
  byte count `need` (1..20), then checks `(isub cap at) < need` after
  `at <= cap` (safe from overflow); too small -> `exit 136` before any write.
  Every `i64` is a valid integer, including `0`, negative values, `i64` min,
  and `i64` max. There is no invalid-integer sentinel.
- **Scalar invalid sentinel 0.** After the structural check, `formatScalar`
  validates the scalar with the s3 validity rule (negative, surrogate
  `0xD800..0xDFFF`, or `>0x10FFFF`). Invalid -> return `0` and write nothing;
  no capacity comparison or trap is performed because no write is needed. A
  valid scalar has length `1..4`; after checking `(isub cap at) < len`,
  too-small -> `exit 136` before any write. Valid -> write the 1..4 bytes and
  return `at + len`. Since `at >= 0` and a valid write is at least 1 byte,
  `at + len >= 1`, so `0` is a unique invalid sentinel and cannot collide with
  a valid returned cursor.
- **No new exit code.** Existing trap codes are 134/135 (RC guards `rcPrelude`
  `:873`), 136 (length/bounds), and 137 (`stringCopyValid` invalid UTF-8).
  s4 adds no code; the capacity/cursor failure reuses 136. Higher assertion
  exit numbers in fixtures (for example 138/139 in
  `talma_s3/test/json_escape_s3.talma`) are not runtime trap codes and are not
  assigned new meanings. Collision check: `grep -n 'exit 13[4-9]'` on the s3
  compiler finds only 134/135/136/137 in runtime preludes; the compiler's own
  `exit` uses are those guards.
- **Writes nothing before a capacity trap (derived contract).** `formatInt`
  computes `need` and checks capacity before the first `storeI8`;
  `formatScalar` computes length and checks capacity before the first
  `storeI8`. The claim that a capacity trap leaves earlier buffer bytes
  unmodified is derived from this check-before-store order, not observed
  after the trap: `(exit 136)` terminates the process before a fixture can
  inspect memory. Observable checks are split: trap cases are verified by exit
  136; non-trapping paths verify successful calls leave bytes outside
  `[at,new_at)` unchanged and invalid scalars return 0 leaving the buffer
  unchanged. Falsifier for the derived no-partial-write contract: a fault arm
  that removes the capacity guard makes a should-trap fixture continue and
  write/return instead of exiting 136; no guard-page fixture is claimed.
- **Buffer memory contract.** `out` is assumed to point to `cap` writable
  bytes (the same raw-`ptr` contract as `storeI8`/`utf8Encode`/`stringCopy`);
  the helpers do not read from `out`, do not validate pointer provenance, and
  do not read past `cap`. They write only `at..new_at-1`, with `new_at <= cap`.
  `at` and `cap` are `i64`; after `at <= cap`, `(isub cap at)` is a safe
  remaining-length comparison and no `at + need` capacity addition is formed.
  `need <= 20` and the pointer offset `out + at` is used only after `at <= cap`.
- **No terminator.** `formatScalar` with scalar 0 writes one byte `0x00`,
  advances the cursor, and continues; NUL is a valid scalar and does not
  terminate. Noncharacters (`U+FFFE`, `U+FFFF`, and other RFC 3629
  noncharacters) are accepted and encoded as in s3; rejecting/normalizing them
  is `bjq`'s later policy (`ARC-PROPOSAL.md:770-772`).
- **Exact ordering summary:** `cap<0` ->136; `at<0` ->136; `at>cap` ->136;
  then `formatInt`: compute `need`, `cap-at<need` ->136, write, return;
  `formatScalar`: if invalid ->0/write nothing; else compute `len`,
  `cap-at<len` ->136, write, return `at+len`.
- **No non-trapping capacity status:** callers needing to plan capacity use
  `utf8ScalarLen` for scalar lengths and the known maximum 20 bytes for an
  `i64`, then size the buffer before calling; the trap catches programming
  errors. A status-returning capacity error was rejected because it would
  conflict with the s3 convention that length/bounds failures trap 136 and
  would add a new error channel before `Result`.

**Falsifier.** A fixture writing on an invalid scalar or on a trap; a cursor
beyond `cap` or too-small remaining capacity not exiting 136; a valid
`formatScalar` returning 0; a NUL scalar treated as terminator; or any new
runtime exit code introduced.

---

## 6. Integer formatting decision

**Decimal only, minimal length, sign-aware.** `formatInt` writes the standard
base-10 ASCII representation of an `i64` with no leading zeros, no `+` sign,
no spaces, no quoting, and no trailing terminator. The `i64` minimum row below
is a mathematical value; fixtures construct it at runtime by arithmetic and
never write the signed literal (see the literal-emission constraint):

| input `n` | output bytes | length |
|---:|---|---:|
| `0` | `30` (`"0"`) | 1 |
| `1` | `31` (`"1"`) | 1 |
| `42` | `34 32` (`"42"`) | 2 |
| `9223372036854775807` (i64 max) | `"9223372036854775807"` | 19 |
| `-1` | `2D 31` (`"-1"`) | 2 |
| `-42` | `2D 34 32` (`"-42"`) | 3 |
| `-9223372036854775807` | `"-9223372036854775807"` | 20 |
| `-9223372036854775808` (i64 min) | `"-9223372036854775808"` | 20 |

**Minimum-value handling.** `0 - n` overflows for `n = -9223372036854775808`,
because its magnitude `9223372036854775808` is one above `i64` max. `formatInt`
special-cases the minimum value: its required length is 20, its bytes are the
fixed decimal byte sequence `2D 39 32 32 33 33 37 32 30 33 36 38 35 34 37 37
35 38 30 38`, and no negation is performed. For every other negative `n`
(`n > i64 min`), `mag = (isub 0 n)` is in `0..9223372036854775807` and fits
`signed i64`; the helper writes `'-'` then formats `mag` as a nonnegative
value. Positive/zero values use the same nonnegative formatter.

**Literal-emission constraint.** `fmtPrelude` must not contain the signed
source literal `-9223372036854775808`. The inherited compiler function
`bufPushDec` (`talma_s3/src/compiler.talma:962-967`) formats negatives with
`(ineg n)` and `bufPushDecGo` (`:969-975`) expects a nonnegative magnitude; a
source literal at the minimum emits malformed CLIF (§14). `talmaFormatInt`
detects the minimum with arithmetic only, for example `(icmpEq (isub 0 n) n)`
after the `n<0` branch or
`(icmpEq n (isub (isub 0 9223372036854775807) 1))`, and writes the 20-byte
sequence with positive digit constants and `45` for `'-'`; no signed minimum
literal appears in the helper source. Fixtures construct the value at runtime
with `(isub (isub 0 9223372036854775807) 1)` and never write the signed literal
(§12.3, §14).

**`idiv`/`irem` sign behavior.** The helper never divides a negative value.
For nonnegative `mag` and divisor `10`, signed truncation toward zero and
remainder have nonnegative quotient and remainder in `0..9`; the digits are
`48 + rem`. The helper computes required length first, then writes digits
left-to-right using a descending power-of-ten divisor (at most `10^18`, which
fits `i64`) or an equivalent two-pass scheme; whichever implementation is
chosen, it must not negate `i64` min and must not divide a negative dividend.
The output is ASCII, hence valid UTF-8; no allocation occurs.

**Bounds and writes.** Required length is 1 for `0`, `1 + digits` for negative
non-min, and `digits` for nonnegative; maximum is 20. `cap - at < need` is
checked before any store and traps 136; no partial digits are written is
derived from that check-before-store order (§5). `formatInt` never
fails on value range (all `i64` inputs are valid) and never returns 0; its
returned cursor is at least `at + 1`.

**Rejected alternatives.** (a) Formatting by `idiv`/`irem` directly on a
negative value and relying on signed remainder digits: it conflates sign and
digit handling and requires extra correction; (b) `0 - n` for all negatives:
overflows on `i64` min; (c) fixed-width zero-padded or `+`-signed output: no
workload needs it, and `build_fmt` expects minimal decimal; (d) String-returning
formatter: rejected in §4; (e) using `stringCopyValid`/String concatenation per
integer: rejected in §4.

**Falsifier.** Exact-byte fixtures for `0`, small positives/negatives,
`i64` min/max, and multi-digit values; a fault arm changing the min special
case, the sign write, or a digit write must make the fixture fail. If
`idiv`/`irem` on nonnegative values produced negative remainders, the digit
checks fail.

---

## 7. Scalar formatting decision

**UTF-8 scalar bytes identical to s3 `utf8Encode`.** `formatScalar` accepts
the s3 scalar range and writes exactly the bytes `utf8Encode` would write for
that scalar, at `out + at`:

- valid scalar `0..0x10FFFF` excluding `0xD800..0xDFFF` -> 1..4 bytes:
  `0..0x7F` one byte (including NUL `0x00`); `0x80..0x7FF` two bytes
  `C2..DF` + continuation; `0x800..0xFFFF` three bytes (`E0 A0..BF ...`,
  `ED 80..9F ...`, other `E1..EC`/`EE..EF`, excluding surrogates);
  `0x10000..0x10FFFF` four bytes (`F0 90..BF ...`, `F1..F3 ...`, `F4
  80..8F ...`);
- invalid scalar (negative, surrogate, `>0x10FFFF`) -> return 0, write
  nothing (same sentinel as `utf8ScalarLen`/`utf8Encode`);
- noncharacters (for example `U+FFFE` = `EF BF BE`, `U+FFFF` = `EF BF BF`)
  are accepted, matching s3; normalization/rejection belongs to `bjq`;
- NUL scalar 0 writes one byte `00` and returns `at + 1`; it is not a
  terminator and does not make the helper return 0;
- no BOM, no normalization, no surrogate-pair joining (that is the JSON
  library's `jsonEscapeScalar` job before `formatScalar`), no terminator.

**Implementation reuse.** `talmaFormatScalar` checks the structural bounds
`cap<0`, `at<0`, `at>cap` -> `exit 136`; calls `talmaUtf8ScalarLen sc` (the
s3 helper from `utf8Prelude`, `:892`) to validate and obtain `len`; `len == 0`
-> return 0; checks `(isub cap at) < len` -> `exit 136`; calls
`talmaUtf8Encode sc (iadd out at)` to write the bytes and returns `at + len`.
Using the s3 helpers keeps one definition of scalar validity/encoding instead
of duplicating the four-branch tree. Because `fmtPrelude` contains a call to
`talmaUtf8ScalarLen` and `talmaUtf8Encode`, any `usesFmt=1` program
co-injects `utf8Prelude` and `strPrelude` (§9.2); the helpers are deterministic
and allocate nothing. The double check (scalar length then encode validation)
is O(1) and preserves the s3 helper contract.

**Return and output type.** `formatScalar` returns the new cursor, not a byte
count (unlike `utf8Encode`), so it composes directly with `formatInt` and
caller literal appends; valid returned cursor is `at + 1..4 >= 1`, invalid is
`0`. If the caller needs bytes written, it subtracts `at`; if it needs a
String, it uses `stringCopyValid out (isub new_at 0)` on the complete buffer.
The output is well-formed UTF-8 by construction for valid scalars, and
`bytesValid`/`stringCopyValid` verify a composite buffer.

**Rejected alternatives.** (a) Reusing `utf8Encode` directly without a
`formatScalar` builtin: `utf8Encode` has no cursor/capacity check and returns
byte count 0 on invalid, so every caller would duplicate bounds logic and the
0 sentinel would conflict with a valid cursor; (b) a String-returning scalar
formatter: rejected in §4; (c) accepting surrogates or encoding WTF-8: violates
the s3 scalar model and the arc's RFC 3629 rules; (d) rejecting noncharacters
in s4: deferred to `bjq` (`ARC-PROPOSAL.md:770-772`).

**Falsifier.** A scalar matrix comparing `formatScalar` bytes with
`utf8Encode` for ASCII, 2/3/4-byte, noncharacters, NUL, min/max scalars and
invalid values; NUL must return `at+1` and write `00`; invalid must return 0
and leave a sentinel unchanged; a fault arm changing scalar length/encode must
make the matrix fail.

---

## 8. Reader enumeration and mirror hunt

Builtins are added, so the enumeration covers every reader/lowering site. Line
numbers are checked against `talma_s3/src/compiler.talma` at `9011d39`.

### 8.1 Site table

| site | verified line | what it reads/writes | s4 effect |
|---|---|---|---|
| helper name constants | `u8Utf8EncodeName :454` (s3 helper block `:447-454`) | helper name strings | **change:** add `u8FormatIntName "talmaFormatInt\0"` and `u8FormatScalarName "talmaFormatScalar\0"` beside the s3 helper names. |
| builtin name constants | `biUtf8Encode :518` (block `:504-518`) | builtin name strings | **change:** add `biFormatInt "formatInt\0"` and `biFormatScalar "formatScalar\0"` beside the s3 names. |
| prelude constants | `strPrelude :880`, `viewPrelude :885`, `utf8Prelude :892` | embedded prelude source | **add** `fmtPrelude` after `:892`, one physical line with `\"` escapes; no raw LF. Keep the three existing preludes byte-identical. |
| `nodeUsesView`/`formsUseView`/`injectViewPrelude` | `:2542`/`:2562`/`:2565` | view scan/injection | **unchanged**; view predicate stays conditional on `usesView`. |
| `nodeUsesS3`/`formsUseS3`/`injectUtf8Prelude` | `:2577`/`:2600`/`:2603` | eight s3 builtin names scan/injection | **unchanged** scan; `injectUtf8Prelude` is reused for `usesFmt` co-injection without editing its body. |
| new `nodeUsesFmt`/`formsUseFmt`/`injectFmtPrelude` | new beside `:2603` | SIdent scan for `formatInt`, `formatScalar`; parses/merges `fmtPrelude` | **change:** add functions with the same list/recursion shape as `nodeUsesS3`; no other names scanned; `fmtPrelude` remains a compiler bytes constant. |
| `isBuiltin` | `:2669-2670` | builtin membership | **change:** add both names to the `ior` chain. |
| `parseTypeIdent` | `:2698` | type names/`CoreType` mapping | **no edit**; no new type or CoreType. |
| `elabBuiltin` | `:3545` | constructs `TBuiltin` with any `n` | **no edit**; arity 4 is carried in the existing `args` list/n. |
| `tIsLong`/`tIsNoreturn`/`tEq` | `:3832`/`:3838`/`:3875` | Prim tags/Long bridge | **no edit**; values and results are i64/ptr. |
| `paramEscapesFix` TBuiltin arm | `:4130-4133` | builtin operand borrow classification | **change:** add both names to the borrow `ior` list; keep the exact literal `(paramEscapesFixArgsBorrow args n 0 np nl sigs)` on the following line for s1 G7. `paramEscapesFixArgsBorrow :4174` needed no edit. |
| `crwTerm` TBuiltin arm | `:5865`, arm `:5981-5992` | result typing/rewrite of builtin args | **no result-arm edit:** both builtins return `tLong`, the existing fallback; leave the s2 V10 `(prim (stringView))` line at `:5990` untouched. |
| `tcBuiltin` | `:6812`; unary `:6925`; binary `:6938`; ternary `:6952` | builtin arity/types | **change:** add `formatInt` and `formatScalar` clauses calling new `tcBuiltinQuad` with four parameter types; add `tcBuiltinQuad` beside `tcBuiltinTernary :6952`. Keep existing signatures and `elabBuiltin` path. |
| `collectRefs` TBuiltin arm | `:7465`, arm `:7491-7519` | helper reference registration | **change:** add `formatInt` -> `talmaFormatInt` length 14 and `formatScalar` -> `talmaFormatScalar` length 17; keep all s1-s3 mappings. |
| `emitBuiltinDispatch` | `:8291-8337` | builtin emit arms | **change:** add two arms calling `emitBuiltinStrCall` (`:8278`) with the helper constant/length and args/n; the rest of the chain is untouched. |
| `emitBuiltinStrCall`/`emitBuiltinCallArgs` | `:8278`/`:8271` | direct helper call argument marshalling | **no edit**; handles `n=4` via the existing list/malloc path. `emitBuiltinStringLen :8263` and `emitBuiltinViewLen :8267` untouched. |
| `main` scan/injection block | `:10348`, injection `:10403-10413` | conditional prelude injection | **change:** add `usesFmt` after `:10404`; add `usesStr` or include `usesFmt` in `uses` without changing `:10403`; preserve `:10404` exact `(let usesS3 (formsUseS3 formsL)`, `:10410` exact `(injectStrPrelude formsP0)`, `:10411` exact `(injectViewPrelude formsP)`, `:10412` exact `(if (icmpEq usesS3 1) (injectUtf8Prelude formsV) formsV)`; add `formsUF` after `formsU` for `usesFmt && !usesS3` utf8Prelude injection and `formsF` for `usesFmt` fmtPrelude injection; pass `formsF` to `appendDropWalkers` at `:10413`. |
| type/cell/drop sites | `synthDropName :1577`, `isHeapTypeName :1599`, `tyIsDropTracked :5238`, `buildDropCall :5257`, `cwTy :7137`, `typeToEmitTag :7191` | type/drop/emit classification | **no edit**; no new cell, drop walker, or type; format returns i64 and writes raw memory only. |
| `CoreType`/`Type` data declarations | `CoreType :735-740` (`String` :739, `StringView` :740) | type tags/ordinals | **no edit**; no new variant or ordinal shift. |

### 8.2 Helper-to-builtin mapping

`fmtPrelude` defines exactly two helpers, one per builtin, single physical
line, no raw LF, no allocation, no String/View argument types:

| builtin (len) | helper (len) | helper signature | helper body contract |
|---|---|---|---|
| `formatInt` (9) | `talmaFormatInt` (14) | `((n i64) (out i64) (at i64) (cap i64)) i64` | structural bounds ->136; compute need (0/positive/negative/min special case); remaining check ->136; write decimal digits left-to-right; return `at+need`; no malloc/exit other than 136 |
| `formatScalar` (12) | `talmaFormatScalar` (17) | `((sc i64) (out i64) (at i64) (cap i64)) i64` | structural bounds ->136; `talmaUtf8ScalarLen sc`; 0 -> return 0; remaining check ->136; `talmaUtf8Encode sc (iadd out at)`; return `at+len` |

Prelude pointer parameters use `i64` and the inherited pointer/i64 bridge
(`iadd`/`loadI8`/`storeI8`), as s1-s3 preludes do. `collectRefs` registers only
the two entry helper names in its `TBuiltin` arm; the helper bodies' internal
calls to `talmaUtf8ScalarLen`/`talmaUtf8Encode` are ordinary prelude `TCall`s
walked by `collectRefs`, exactly as s3's helper bodies reference
`talmaBytesValid`/`talmaStrCopy` (`:7491-7519`). `emitBuiltinDispatch` emits
one direct call per builtin with `args` and `n=4`, no inline arithmetic or
loads. Both result types are `tLong`, so `crwTerm`'s default handles them; no
drop tracking is created.

**Borrow/escape rules.** Both builtin names join the borrow list at
`paramEscapesFix` arm `:4130` so a bare `ptr`/`i64` parameter passed to them is
classified borrow (not an accidental escape/retain); no `String`/`StringView`
parameter is accepted, so drop/RC behavior is unchanged. All four operands
(other than scalar/int values) are caller raw pointers/offsets; none is a heap
cell owned by the callee.

### 8.3 Mirror hunt and re-derivation findings (S4-M)

- **S4-M1 conditional prelude lines.** `main` must preserve the exact s3
  `injectUtf8Prelude` line at `:10412` for U9's fault sed, the `usesS3` line
  at `:10404` for U10's fault sed, and s1 G8/s2 V1/V11 lines. Injection for
  `usesFmt` is added on separate `formsUF`/`formsF` lines; `formsUF` injects
  `utf8Prelude` only when `usesFmt=1 && usesS3=0`, so both flags set never
  duplicates prelude definitions. Falsifier: duplicate definitions when both
  flags are set, or a broken inherited sed target.
- **S4-M2 helper call registration.** `collectRefs` must register
  `talmaFormatInt`/`talmaFormatScalar` for the two builtins; the helpers' calls
  to s3 helpers are registered by prelude body walking, not by extra `TBuiltin`
  arms. Missing registration gives an undefined `fnN` at assembly; extra
  registration gives duplicate refs.
- **S4-M3 result typing.** Both return `tLong`; no `crwTerm` result arm edit.
  Leaving s2 V10's exact `(prim (stringView))` line at `:5990` is required;
  `format*` results are never Prim(String) and are never dropped.
- **S4-M4 borrow list.** Adding the two names to `paramEscapesFix` arm while
  preserving the exact `paramEscapesFixArgsBorrow args n 0 np nl sigs` line
  avoids a leak regression on pointer/int parameters; a missing arm can change
  a param's escape classification in format-containing functions.
- **S4-M5 arity four.** `elabBuiltin` accepts any `n`, but `tcBuiltin` needs a
  four-argument checker; `tcBuiltinQuad` mirrors `tcBuiltinTernary` and is
  required for both builtins. A missing checker falls through to
  `errTcUnknownFn` or arity errors; an incorrect arg type allows `String` or
  `ptr` mismatches through `tEq`'s Long bridge.
- **S4-M6 scalar/encode consistency.** `talmaFormatScalar` calls the s3
  `talmaUtf8ScalarLen`/`talmaUtf8Encode` helpers; any change to s3 scalar rules
  must be reflected by reuse, not a second rule copy. The standalone
  `fmtPrelude` has no malloc; the helper names do not collide with s3 helper
  names or compiler internal `utf8Valid`.
- **S4-M7 integer edge arithmetic.** `i64` min cannot be negated; the helper
  special cases it and never uses `idiv`/`irem` on negative dividends. `cap-at`
  is computed only after `at <= cap`; no `at+need` capacity addition. Falsifier:
  a min-value fixture, a negative matrix, and capacity overflow cases.
- **S4-M8 no new cell/type/drop.** Both builtins write raw bytes; no
  `CoreType`/`Type`/String/StringView change, no new drop walker, no new
  poison extent, and no change to `stringCopy`/`stringSlice`/`viewSlice` or
  `rcPrelude`/`strPrelude`/`viewPrelude`/`utf8Prelude` bytes.
- **S4-M9 prelude self-trigger.** `formsUseFmt` scans only the two builtin
  SIdent names. Compiler source must not use `formatInt`/`formatScalar` in
  executable positions; `fmtPrelude` and helper names appear only as bytes
  payloads/constants, and `usesFmt=0` on self-compile. The compiler's own
  `.clif` must contain zero s1/s2/s3/s4 prelude functions.
- **S4-M10 inherited `sed` targets.** Preserve s1 G7/G8/G9/G10, s2 V1/V2-V11/V13
  and s3 U1-U13 target literals listed in §9.3; any unavoidable conflict is a
  STOP rather than an inherited-gate edit.
- **S4-M11 prelude co-injection for `formatInt`-only programs.** `usesFmt=1`
  injects `fmtPrelude`, whose `talmaFormatScalar` definition references s3
  helpers even if the program only calls `formatInt`; the implementation must
  co-inject `utf8Prelude` and `strPrelude` for all `usesFmt=1` programs, or a
  helper definition would contain an unresolved reference. Falsifier: a
  `formatInt`-only fixture compiles/runs in a s4 check and has all referenced
  prelude functions.
- **S4-M12 no double injection.** When both `usesS3=1` and `usesFmt=1`,
  `formsUF` must leave `formsU` unchanged (do not call `injectUtf8Prelude`
  again); a duplicate prelude definition fails compilation/assembly. Falsifier:
  a fixture using both `utf8Encode` and `formatScalar`.

**Falsifier for the enumeration.** A new builtin/helper/type path reaches an
unlisted compiler site, or any of the preserved target strings above no
longer matches. Implementation first step runs the mirror grep over
`talma_s4/src/compiler.talma` for `isBuiltin|tcBuiltin|collectRefs|emitBuiltin|
paramEscapesFix|crwTerm|formsUse|inject.*Prelude|main|biFormat|u8Format|
fmtPrelude`, plus checks all inherited sed target literals before editing.

---

## 9. Fixed-point expectation and bootstrap compatibility

### 9.1 Blind fixed point

**Declared blind before implementation.** The compiler's own source must not
use `formatInt` or `formatScalar` in executable positions, and must not call
the new helpers. The measured token scan in §2.4 shows zero executable
occurrences of `formatInt`, `formatScalar`, `talmaFormatInt`, and
`talmaFormatScalar` in the s3 source; the implementation adds them only as
bytes-constant payloads, prelude source bytes, and SIdent comparisons. New
compiler-owned identifiers (`nodeUsesFmt`, `formsUseFmt`, `injectFmtPrelude`,
`fmtPrelude`, `tcBuiltinQuad`, `biFormatInt`, `biFormatScalar`) are expected
in compiler source as function/constant names and are not scanned as surface
names. `formsUseString`, `formsUseView`, `formsUseS3`, and `formsUseFmt` are 0
on self-compile after `expandDataDecls`; the compiler's own `.clif` gets no
s4 prelude function and no s1/s2/s3 prelude function.

Evidence at freeze: token scan of the four surface/helper names zero;
`String`/`StringView` each count 1 (the CoreType variants removed by
`expandDataDecls`); internal `utf8Valid` count 2; gate (5) `same`; gate (8)
`clif_B == clif_C` green; gates 24c/24d/24e parent==child byte-identical;
compiler own `.clif` contains 0 `%talmaFormatInt`/`%talmaFormatScalar` and 0
s1/s2/s3 prelude functions. Falsifier: `usesFmt=1` on self-compile, gate (5)
`differ`, or an s4/s3/s2/s1 prelude function in the compiler's own `.clif`.

### 9.2 Bootstrap and conditional injection

Gate (2) builds P from `talma_s3/frozen.clif` and compiles the s4 source. s4
adds no new `Type`/`CoreType` variant, no executable s4 builtin call, and no
new type annotation in compiler source; new compiler functions use only s3
known shapes (SIdent, i64 lists, bytes constants). Therefore P can compile the
s4 source -> `clif_A`; A emits -> `clif_B`; B emits -> `clif_C`; gate (5)
expected `same` and gate (8) expected green.

Conditional prelude rule for target programs:

- `usesFmt = formsUseFmt formsL` scans SIdents equal to `formatInt` or
  `formatScalar`.
- `strPrelude` is injected when `litUsed || formsUseString || usesView ||
  usesS3 || usesFmt` (through the preserved `injectStrPrelude formsP0` line;
  a following `usesStr` may combine `uses` and `usesFmt` without altering the
  exact target line).
- `viewPrelude` remains conditional on `usesView`.
- `utf8Prelude` is injected when `usesS3` (existing exact `formsU` line) or
  when `usesFmt && !usesS3` (new `formsUF` line using `injectUtf8Prelude`);
  no duplicate injection when both are set.
- `fmtPrelude` is injected when `usesFmt` (new `formsF` line).
- `usesS3`-only, view-only, s1/s2/s3 programs keep the s3 parent emit
  byte-identically; a format-only program gets `fmtPrelude` plus the co-injected
  s3 helpers it references plus `strPrelude` for existing prelude references.

### 9.3 Inherited targets to preserve

All inherited `talma_s3/check-step.sh` gates stay unmodified; s4
`check-step.sh` changes only header paths/labels (`SRC=talma_s4/src/...`,
`PARENT_FROZEN=talma_s3/frozen.clif`, echo, step labels) and appends W gates.
Exact at-risk literals verified in `talma_s3/check-step.sh`:

| inherited target | s3 check-step lines | s4 preservation |
|---|---|---|
| s1 G7 `(paramEscapesFixArgsBorrow args n 0 np nl sigs)` | `:1430` (also U10 list `:2168`) | keep the exact call line in `paramEscapesFix`; add format names in the surrounding borrow condition only |
| s1 G8 `(injectStrPrelude formsP0)` | `:1451` (U10 `:2169`) | keep exact main line |
| s2 V1 `(let usesView (formsUseView formsL)` | `:1556` (U10 `:2172`) | keep exact line; add `usesFmt` after `usesS3` |
| s2 V10 `^                           (prim (stringView))$` | `:1791` (U10 `:2183`, `:2186`) | keep exact 27-space line in `crwTerm`; no format result arm changes it |
| s2 V11 `(injectViewPrelude formsP)` | `:1823` (U10 `:2184`) | keep exact line |
| s3 U9 `(if (icmpEq usesS3 1) (injectUtf8Prelude formsV) formsV)` | `:2113` | keep exact `formsU` line; add `formsUF` after it |
| s3 U10 `(let usesS3 (formsUseS3 formsL)` | `:2187` | keep exact line; add `usesFmt` after it |
| s1 G1-G5/G9/G10 and s2 V2-V9/V12-V13 target strings | s3 check-step G1 `:1301`, G2 `:1321`, G3 `:1344`, G4 `:1371`, G5 `:1401`, G9 `:1472`, G10 `:1504`, V2-V13 `:1575`-`:1888` | keep `strPrelude`/`viewPrelude`/`lowerStrNode`/`defnConsumeTransfers`/`isHeapTypeName`/`emitBuiltinViewLen` byte-identical; no edits to those sites |
| s3 U1-U13 fault literals | s3 check-step U1-U13 block (starting `:1930`) | preserve s3 prelude/helper/scan/typing/host lines; all remain unchanged except additive s4 lines |

If any s4 edit cannot preserve one of these target literals, that is a STOP
conflict; do not edit an inherited gate.

---

## 10. Asymptotic analysis

Derived; measured claims belong in the implementation tier's `RESULTS.md`.

### 10.1 Runtime features

| feature | derived time | derived space | premises and step | falsifier |
|---|---|---|---|---|
| `formatInt` | O(d), d = decimal digits <= 19 + sign <= 20; bounded O(1) worst case | O(1) extra; writes d bytes into caller buffer; 0 allocation | structural 3 comparisons; compute need via thresholds or digit count without negating min; remaining check; write digits with nonnegative `idiv`/`irem` and descending divisor | time grows with buffer/input length beyond digits; capacity-guard fault writes/succeeds instead of exit 136; wrong min/negative digits; allocation from interposer |
| `formatScalar` | O(1): structural checks, `utf8ScalarLen`, one `utf8Encode` call (<=4 stores) | O(1) extra; writes 1-4 bytes; 0 allocation | check cursor/cap; length helper returns 0 invalid; remaining check; encode at `out+at`; return `at+len` | time depends on buffer/input length; writes on invalid/trap; allocation; bytes differ from `utf8Encode` |
| format-only iteration/append (caller loop) | O(items) time, O(1) extra per item | caller-owned fixed buffer; no per-item allocation | each call advances cursor by a positive bounded amount; no allocation in helper | per-item allocation, superlinear per-item cost, or capacity-guard fault writes/succeeds instead of exit 136 |
| `format` helper call vs raw direct writes (A6/A7) | constant helper-call delta per scalar/int; O(1) per item | O(1) extra | direct helper call emitted for each builtin; raw control inlines the same writes on the same fixed buffer | measured delta per item varies with buffer length or raw control is not constant; microarchitecture/startup effects are instrument limits |
| String creation from formatted buffer (caller choice) | O(n) validation + O(n) copy for `stringCopyValid`; O(1) allocation `24+n` | one String cell + buffer | only if caller converts; formatter itself does not allocate; normal s1 drop | `format*` itself allocates or drops; buffer-to-String path leaks/UAFs |

### 10.2 Compiler passes and changed sites

| pass or site | derived time | derived space | premises and step | falsifier |
|---|---|---|---|---|
| `formsUseFmt` scan | O(S), O(1) | O(1) | one Surface walk checking two SIdent names; same shape as `formsUseS3` | superlinear scan or missed format program |
| conditional `fmtPrelude`/co-injected parse merge | O(P + F*S) = O(S) for fixed prelude P,F | O(P+F) | `parseUnit`/`tokenize` and merge only when flags fire; fixed prelude bytes | superlinear compile, duplicate definitions, or unresolved helper |
| `isBuiltin`/`tcBuiltin`/`tcBuiltinQuad`/`paramEscapesFix`/`collectRefs`/`emitBuiltinDispatch`/`crwTerm` | O(1) per node/call | O(1) | constant name comparisons, four arg type checks, direct helper reference; no new cell/walker | per-node cost superlinear; missing helper/undefined fn; wrong result/drop |
| `main` s4 branch | O(1) extra over existing scans | O(1) | two additional conditional prelude lines and scan; non-fmt path byte-identical | non-fmt program emit/cost changes; inherited sed target breaks |

No new cell, type, RC walker, or poison extent is added. M9a general poison
tail fix and M9b owner last-drop cost remain as inherited; the format helpers
allocate/drop nothing, so M9b is not exercised by s4 itself (the `build_fmt`
and `format_ops` buffers are caller-owned `malloc`/`free`, not String cells).

---

## 11. Measurement plan

Follow `docs/PERFORMANCE_DISCIPLINE.md` and the s2/s3 run rules. The
implementation tier will extend `talma_benchmarks/strings/` and write
`talma_s4/RESULTS.md`; prior `talma_benchmarks/strings/RESULTS.md`,
`talma_s1/RESULTS.md`, `talma_s2/RESULTS.md`, and `talma_s3/RESULTS.md` stay
unchanged.

### 11.1 Benchmark extension

1. **Add `build_fmt/build_fmt_s4.talma`** using `formatInt` for decimal `i`
   and `i*3` instead of `appNum`/`digGo`/`revRange`, while leaving
   `build_fmt/build_fmt.talma` unchanged as the pre-feature raw-buffer
   baseline source measured against `talma_p1b/frozen.clif`
   (`talma_benchmarks/strings/README.md:5,16`;
   `talma_benchmarks/strings/RESULTS.md:49-51`):
   - `recGo` appends `"key="` via existing `appCstr`, then
     `(formatInt i buf a1 cap)`, then `" sum="`, then
     `(formatInt (imul i 3) buf a3 cap)`, then `"\n"`, threading the returned
     cursor. `cap` is the buffer capacity `(iadd (imul m 48) 64)`; `main`
     keeps one `malloc` and one output `write`. `appCstr` is a literal append
     loop, not a formatting primitive; the C/Rust peers stay unchanged and
     print the same `<cursor> <checksum>` bytes for both the preserved
     baseline source and `build_fmt_s4.talma`. Sizes: 200000, 2000000,
     20000000 records (three sizes, matching the baseline rows).
2. **Add `format_ops/{format_ops.talma,format_ops.c,format_ops.rs}`** plus
   `format_ops_raw.talma` as the A6/A7-style control. Each record appends a
   deterministic sequence of scalars (ASCII, 2-byte `é`, 3-byte `€`, 4-byte
   `😀`, NUL scalar `0`, noncharacter U+FFFE) with `formatScalar`, and signed
   integers covering `0`, positive, negative, and multi-digit values with
   `formatInt` (include `i64` min/max in a fixed record pattern; include
   negative values; the `i64` minimum is constructed at runtime with
   `(isub (isub 0 9223372036854775807) 1)`, never written as a signed source
   literal), into one fixed caller buffer with cursor/capacity; fold
   the output bytes into `<buffer-bytes> <checksum>` printed as text. Talma
   takes the record count from a source constant; C `-O0`, C `-O2`, and Rust
   `-O` peers perform equivalent formatting into their fixed buffers and print
   identical bytes. Three sizes (for example 200000, 2000000, 20000000
   records) and output equality with `cmp` before timing. `format_ops_raw.talma`
   uses the same corpus/cursor/checksum but writes the fixed scalar byte
   patterns and integer decimal digits with inline `storeI8`/`idiv`/`irem`
   code (the `build_fmt`-style raw loop) without calling `formatScalar` or
   `formatInt`; it is a pattern-specific raw control, not a general formatter.
   Output equality with `format_ops` is checked at each size before timing.
3. Update `talma_benchmarks/strings/run.sh` for the s4 workloads and seed
   selection: default `talma_s4/frozen.clif`, `SEED=<path>` or first positional
   seed, records seed path/bytes/sha256, writes `talma_s4/RESULTS.md`, and
   leaves prior results untouched. Keep the quiet check (any process >5% CPU
   exits nonzero before timing or writing), best-of-9 with N recorded, min,
   median, population variance per cell, 32 GB vmem/60 s per-process run caps,
   4 GB vmem compile cap, `cmp` equality before timing, empty-process instrument
   floor, separate peak RSS pass (`os.fork`/`os.wait4`, `ru_maxrss` KiB), and
   `perf stat`/`perf record`, interposer, and valgrind steps. `README.md`
   describes the s4 workloads and seed/result paths and names
   `build_fmt/build_fmt.talma` as the preserved baseline source and
   `build_fmt/build_fmt_s4.talma` as the s4 source.

### 11.2 Instruments and limits

| instrument | command / form | measures | cannot see |
|---|---|---|---|
| timing | `python3 time.perf_counter` around one exec, best-of-9, quiet check, 32 GB/60 s caps | wall per run including process start | separate startup from kernel/user phases; microarchitectural attribution |
| interposer | `LD_PRELOAD` `M F LIVE BYTES` on format-only fixture, `format_ops`, `build_fmt_s4`, and a String-conversion fixture | malloc/free count and requested bytes; format helpers add 0 allocations; fixed buffer/output expected counts | missing free site; overread inside allocation; RC value |
| output equality | `cmp` against C -O0, C -O2, Rust peers at each size before timing | exact stdout bytes including trailing newline | performance; internal state |
| raw control | `format_ops_raw.talma` vs `format_ops.talma`; `perf stat -e instructions:u` min of 3; wall best-of-9 | helper-call emission delta per scalar/int with the same buffer/cursor/corpus | a general formatter comparison; inline raw control is pattern-specific; startup and microarchitecture limits |
| peak RSS | separate `os.fork`/`os.wait4` `ru_maxrss` KiB at every size, largest reported | peak resident set including loader | phase attribution; not timing |
| `perf stat` | `perf stat -e cycles,instructions,cache-misses,branch-misses -x, -o out -- <largest workload>` | cycles/instructions/cache/branch misses | short phases; RC/heap correctness; host PMU restrictions |
| `perf record` | `perf record -g -o out -- <largest workload>` | sampled hot sites if permitted | host `perf_event_paranoid`/PMU restriction may fail (record message); no correctness |
| valgrind | `valgrind --leak-check=full --error-exitcode=99` on formatting matrix, bounds fixtures, `bjq`-shaped fixture, `format_ops`, `build_fmt_s4` fixture, String conversion; version and host condition recorded | invalid reads/writes, definite leaks; no overread/overwrite in bounds fixtures | RC imbalance; slowdown bars timing |

Interposer expected observables: format-only matrix with static/caller buffer
`0 0 0 0` (no helper allocation); `format_ops` fixed buffer + output buffer
fixture's known mallocs/frees; `build_fmt_s4` one buffer malloc plus output; a
caller String conversion adds exactly one `24+n` String cell and drops flat.
No performance claim is recorded without exact commands, machine, flags, caps,
N, variance, floor, and conditions.

### 11.3 Performance questions and falsifiers

- **Integer formatting linear in digits, constant in buffer size:**
  `format_ops`/`build_fmt_s4` sizes 3x; falsifier: per-item time/instructions grow
  with buffer capacity or item count beyond constant per item.
- **Scalar formatting constant per scalar:** falsifier: per-scalar time or
  instruction delta grows with output length or scalar value width beyond
  constant 1-4 byte branches.
- **No allocation per item:** interposer; falsifier: any MALLOC count increase
  attributable to `formatInt`/`formatScalar` calls beyond caller buffer/output.
- **A6/A7 helper-call qualification:** `format_ops_raw` vs `format_ops`
  instruction/wall delta constant per item; falsifier: delta per scalar/int
  varies with buffer length; record that raw control is pattern-specific and
  perf/wall include process startup, so microarchitecture attribution is out of
  scope.
- **`build_fmt_s4` preserves output and scaling:** `build_fmt_s4` outputs
  equal the unchanged baseline `build_fmt` source and C/Rust peers at three
  sizes; the baseline source remains unchanged and reproducible; falsifier:
  any byte mismatch or superlinear per-record cost in the measured regime.

---

## 12. Gate plan and tier artifacts

### 12.1 Inherited check-step

`talma_s4/check-step.sh` copies `talma_s3/check-step.sh` and changes only
header paths/labels (`SRC="$ROOT/talma_s4/src/compiler.talma"`,
`PARENT_FROZEN="$ROOT/talma_s3/frozen.clif"`, echo line, step labels). All
inherited gates stay unmodified: 1-24, R1/R2/T22/T23, P1a F0-F7, P1b F0-F8,
the model corpus step, s1 G1-G10, s2 V1-V14, s3-model, U1-U13. No threshold,
fixture, inherited sed target, or model case is edited. Append W1-W9; positive
arms reuse child `$SCRATCH/B`, fault arms mutate `$SRC` (or a fixture/library
copy) with match-nonempty `sed` assertions and rebuild from `$SCRATCH/P`.

### 12.2 s4 gates

| gate | positive arm | fire-on-fault arm |
|---|---|---|
| W1 scalar formatting matrix | `formatScalar` at nonzero cursor for ASCII, 2/3-/4-byte, NUL (`00`, return `at+1`), noncharacters U+FFFE/U+FFFF, U+10FFFF/min; bytes equal `utf8Encode`/`utf8DecodeAt`; invalid negative/surrogate/`>0x10FFFF` return 0 and leave sentinel unchanged; output buffer sentinel around writes unchanged | sed changes `talmaFormatScalar` validity/encode branch (e.g. lead byte or invalid check); fixture fails byte/invalid checks |
| W2 integer formatting matrix | exact bytes and return cursors for `0`, `1`, `42`, positives, negatives, `-1`, `-42`, `i64` max `9223372036854775807`, `i64` min constructed at runtime with `(isub (isub 0 9223372036854775807) 1)` (never a signed source literal), `-9223372036854775807`, multi-digit/leading-zero checks; exact fit succeeds | sed changes the min detection/sign/digit branch; corresponding fixture fails |
| W3 cursor/capacity and non-trapping sentinels | trap cases `cap<0`, `at<0`, `at>cap`, `cap-at < need` for int and scalar exit 136 (verified by exit code); exact-fit int/scalar succeeds; non-trapping successful calls leave bytes outside `[at,new_at)` unchanged; invalid scalar returns 0 leaving buffer unchanged even with empty/too-small remaining; no overread on non-trapping paths (valgrind/native bounds); no partial write before capacity trap is derived from check-before-store order, not observed post-trap | sed changes capacity guard `cap-at < need` to false/always true; should-trap fixture continues/writes instead of exit 136, or exact-fit/non-trapping sentinel/bytes checks fail; gate fails |
| W4 `bjq`-shaped handoff | fixed output buffer fixture: parse `\u00e9` and `\ud83d\ude00` via `jsonEscapeScalar`, reject lone surrogate, `formatScalar` scalars, `formatInt` JSON ints (including negative and runtime-constructed min), append literal punctuation, produce expected bytes `{"msg":"é😀","n":-42}` (24 bytes, hex `7B 22 6D 73 67 22 3A 22 C3 A9 F0 9F 98 80 22 2C 22 6E 22 3A 2D 34 32 7D`), `bytesValid`/`stringCopyValid` succeeds; inherited model corpus unchanged | library rule-drop or format helper fault changes output/accepts lone surrogate; fixture fails |
| W5 `build_fmt_s4`/`format_ops` equality | `build_fmt_s4` (baseline `build_fmt` preserved unchanged) and new `format_ops` outputs (the `format_ops` record includes the runtime-constructed `i64` min, never a signed literal) match C -O0/-O2/Rust peers at three sizes; interposer fixed buffer counts match expected; `format_ops_raw` matches `format_ops` | sed changes a format helper digit/byte path; Talma output differs from peer/raw and gate fails |
| W6 prelude/scan/conditional injection | format-only program compiles with `fmtPrelude` and referenced s3 helpers; all helpers present; integer-only (`formatInt`) and both (`formatScalar`+s3) programs compile without duplicates; s1/s2/s3 programs emit byte-identical to s3 parent; non-format program has no prelude; token scan names zero | sed disables `injectFmtPrelude`/`formsUseFmt` or double-injects; format fixture fails unknown function/duplicate; inherited identity fails |
| W7 fixed point/token scan/inherited targets | gate (5) `same`, gate (8) green, gates 24c/24d/24e byte-identical; token scan zero for four surface/helper names; compiler own `.clif` 0 s1/s2/s3/s4 prelude functions; all §9.3 target literals present; exact V10 line present | force `usesFmt=1`; compiler own `.clif` gains `talmaFormatInt`/`talmaFormatScalar`; or mutate/remove target; gate fails |
| W8 allocation/drop/RC and valgrind | format helpers allocate zero (interposer on format-only matrix `0 0 0 0`, caller buffer fixtures expected counts); String conversion one `24+n` cell drops flat; no new cell/drop; valgrind clean on formatting/bounds/bjq/format_ops/build_fmt_s4/conversion fixtures (host condition) | sed injects a balanced `(malloc 8)` into a helper body (or changes result/drop) so interposer MALLOC/BYTES rises or valgrind/leak fails; fault fixture fails |
| W9 benchmark instrumentation/A6-A7 | `format_ops`/`format_ops_raw`/`build_fmt_s4` output equality at all sizes; interposer counts; perf stat/record host limits; peak RSS; valgrind; raw-control instruction/wall delta constant; `RESULTS.md` carries commands/conditions/limits | reuse W5/W1 helper fault to make `format_ops` mismatch peer/raw; or change raw control/output; instrumentation gate fails |

### 12.3 Fixture constraints and tier artifacts

Fixtures build arbitrary non-UTF-8 bytes with runtime `storeI8` into a
`malloc`'d buffer (F2); any fixture declaring a `(data ...)` form declares
`(extern "malloc" ((size i64)) ptr)` (F3). The `i64` minimum is never written
as a signed source literal in fixtures or `fmtPrelude`; tests construct it at
runtime with `(isub (isub 0 9223372036854775807) 1)` (inherited `bufPushDec`
defect, §14). `build_fmt/build_fmt.talma` stays unchanged as the committed
pre-feature baseline source; `build_fmt/build_fmt_s4.talma` is the s4 source,
and README names both. The six model cases and
`talma_strings/model/run.sh` stay unchanged and green.

Implementation PR artifacts:

- `talma_s4/src/compiler.talma` (copy of `talma_s3/src/compiler.talma` plus
  the §8 edits);
- no `talma_s4/lib/` file (format is builtin-only; `talma_s3/lib/json_escape.talma`
  is reused unchanged only in the bjq-shaped fixture/benchmark splice);
- `talma_s4/check-step.sh` (inherits `talma_s3/check-step.sh` header
  paths/labels only; W1-W9);
- `talma_s4/test/**` fixtures for W1-W9;
- `talma_s4/frozen.clif` (converged B emit, self-reproducing),
  `talma_s4/FREEZE_READINESS.md`, `talma_s4/RESULTS.md`;
- benchmark changes under `talma_benchmarks/strings/`: keep
  `build_fmt/build_fmt.talma` unchanged as the baseline source, add
  `build_fmt/build_fmt_s4.talma`, add `format_ops/**` and
  `format_ops_raw.talma`, update `run.sh` and `README.md` to name which source
  produced the baseline results and which produces the s4 results;
- `.github/workflows/ci.yml:17` repointed to `bash talma_s4/check-step.sh`.

Freeze bar: `bash talma_s4/check-step.sh` exits 0; all inherited gates and
model corpus unchanged green; W1-W9 both arms green; token scan zero and own
`.clif` prelude count zero; gate (5) same and gate (8) byte-identical; frozen
seed reproduces; benchmark results/conditions/limits; valgrind/CI conditions;
CI green.

---

## 13. `bjq` handoff

**Covered string needs.** After s4, `bjq` can parse a `\u` escape to a scalar
with s3's `jsonEscapeScalar` (`talma_s3/lib/json_escape.talma:47-78`; `jsonU4`
`:25-41`, `jsonHexVal` `:15-23`), encode the scalar with s4's `formatScalar`
(which uses s3's `utf8ScalarLen`/`utf8Encode` rules), format JSON integers
with s4's `formatInt`, and append literal JSON syntax/unescaped bytes into the
same fixed output buffer using caller `storeI8` loops. `formatScalar` takes a
parsed scalar, not a `String`; `jsonEscapeScalar` takes the `(p, n, at)`
input bytes and returns `(scalar << 8) | consumed` or `-1`. The combination
covers `\uXXXX` and surrogate-pair parsing, scalar UTF-8 output, integer JSON
numbers, and fixed-buffer output assembly. Other JSON escape forms (`\"`,
`\\`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t`) are ordinary byte handling in the
caller; s4 does not add a JSON parser or serializer, and whether `bjq` is
built next is not s4's decision (`ARC-PROPOSAL.md:759-761`).

**bjq-shaped fixture/workload sketch (proposal only).** Input JSON bytes in a
static/runtime buffer: `{"msg":"\u00e9\ud83d\ude00","n":-42}`. A serializer
with output buffer `out`, capacity `cap`, cursor `at`:

```
; literal prefix: {"msg":"  (caller appends the 8 ASCII bytes)
(let packed1 (jsonEscapeScalar in len atEscape1))     ; \u00e9 -> (233<<8)|6
(let sc1 (ishr packed1 8))
(let at1 (formatScalar sc1 out at cap))               ; C3 A9, returns at+2
(let packed2 (jsonEscapeScalar in len atEscape2))     ; pair -> (128512<<8)|12
(let sc2 (ishr packed2 8))
(let at2 (formatScalar sc2 out at1 cap))              ; F0 9F 98 80, returns at+4
; closing quote/comma/quote/n/quote/colon via caller storeI8
(let at3 (formatInt -42 out at2 cap))                 ; -42, returns at+3
; closing } via caller storeI8
```

Expected output bytes (24 bytes):
`7B 22 6D 73 67 22 3A 22 C3 A9 F0 9F 98 80 22 2C 22 6E 22 3A 2D 34 32 7D`
(`{"msg":"é😀","n":-42}`). The bytes are valid UTF-8; a caller wanting a
`String` calls `stringCopyValid out 24` (one String cell) or checks
`bytesValid out 24`. Invalid/lone surrogate `jsonEscapeScalar` returns `-1`
and the serializer handles it before calling `formatScalar`; `formatScalar`
returns 0 only for invalid scalars, which a successful parse does not produce.
The fixture exercises all three layers and is W4's positive arm; the workload
variant loops this record shape over a deterministic corpus for measurement
(W5/W9).

**Falsifier.** Any `bjq` string need named by the plan/handoff that requires a
surface not supplied by `jsonEscapeScalar` + `formatScalar` + `formatInt` +
caller byte writes, or a `bjq` output that cannot be built in a caller-fixed
buffer sized from input. If `bjq` is built next and finds such a need, that is
a new tier/scope decision, not an s4 alteration.

---

## 14. Open items and tracked findings

Carried from s3:

- **Result interaction:** phase 1 item 3 may add `Result`/`Option`; s4 keeps
  trap 136 for cursor/capacity and scalar 0 sentinel; a later non-trapping
  capacity API can layer on the same helper.
- **JSON error reporting without `Result`:** `jsonEscapeScalar` returns `-1`;
  `formatScalar` returns 0 for invalid scalar; `bjq` decides how to report
  malformed input; richer errors deferred.
- **Noncharacters/normalization:** s4 accepts noncharacters as s3 and emits
  them unchanged; `bjq` rejection/normalization and locale/collation remain
  deferred (`ARC-PROPOSAL.md:770-772`).
- **Scalar representation/iteration cost:** s3's packed i64 scalar and direct
  helper calls remain; s4 adds no iterator or cell; A6/A7 format raw control
  records helper emission limits.
- **`stringCopy` API reconciliation:** `stringCopy` remains unchecked;
  `stringCopyValid`/`stringValid` are boundary conversions; s4 does not change
  either; caller conversion of a formatted buffer uses `stringCopyValid` or
  `bytesValid`.
- **Boundary-aware slicing:** deferred; s4 formatting operates on caller bytes
  and does not change `stringSlice`/`viewSlice`.
- **Grapheme clusters:** out of arc; s4 formats scalars only.

Deferred ARC §6/§10 items (not precluded): growable string builder
(`ARC-PROPOSAL.md:766-767`, `:1011`), in-place String reuse/transmute
(`:768`, `:1012-1013`), string interpolation (`:769`, `:1014`), `CoreType`
change (`:1015-1019`), F1 lexer fix (`:1020-1021`), assembler/argv/phase 1
item 2 (`:1022-1027`), floats/numeric parsing/formatting libraries and JSON
tool (`docs/TOOL_LANGUAGE_PLAN.md:81-83`), regex/glob, P2/GADTs/typeclasses/
effect rows/refinement types.

New s4 findings:

- **Fixed-buffer capacity is caller-sized:** a too-small cap traps 136; a
  caller needing non-trapping capacity planning computes using
  `utf8ScalarLen` and the decimal max 20 or sizes conservatively; a growable
  builder is deferred.
- **`i64` min special case:** the decimal formatter must special-case
  `-9223372036854775808`; a future generic integer formatter (other bit
  widths) would need the same care. `talmaFormatInt` detects it with runtime
  arithmetic and writes positive digit constants; no signed min literal is
  emitted.
- **Inherited `bufPushDec` `i64`-min literal emission defect:**
  `talma_s3/src/compiler.talma:962-967` formats a negative integer with
  `(ineg n)` and `bufPushDecGo` (`:969-975`) assumes a nonnegative magnitude.
  Measured with `talma_s3/frozen.clif`: a fixture containing the source literal
  `-9223372036854775808` compiles with exit 0 but emits malformed CLIF
  `v0 = iconst.i64 -'..--).0-*(+,))+(0(`; the assembler fails with `parse: 8:
  expected immediate 64-bit integer operand`. A runtime construction
  `(isub (isub 0 9223372036854775807) 1)` compiles, assembles, and runs exit 0.
  s4 does not fix `bufPushDec`: changing that compiler function would change
  the s4 source compared with the s3 parent and make gate (5) `differ`, while
  s4 declares a blind fixed point. Fixtures/prelude use the runtime arithmetic
  construction; the defect is carried for a later lexer/literal tier.
- **Helper call emission:** `formatInt`/`formatScalar` lower to direct helper
  calls and inherit A7-like per-item constant call overhead; the raw control
  is pattern-specific and does not claim general formatting speed.
- **No s4 library file:** formatting is two builtins; literal appends stay
  caller loops until a standard library/module surface (phase 1 item 2)
  exists.
- **No `Result` capacity channel:** capacity errors trap; a later `Result`
  tier may add a predicate/status variant without changing valid-output bytes.

**Falsifier for open items.** A carried finding whose premise is falsified by
the s4 implementation (for example, a workload showing fixed capacity cannot
be bounded, or a required String-returning API) must be recorded as a
deviation/STOP rather than silently changing the surface.

---

## Discipline carried into the tier implementation

- Every formatting edge claim is fired by a positive fixture and a
  match-nonempty fault arm; inherited s1/s2/s3 gates, fixtures, and sed
  targets stay unmodified.
- Every load-bearing runtime claim (bounds trap 136, invalid scalar 0/no-write,
  NUL, noncharacters, `i64` min/max) is stated as derived with the exact
  premises and a falsifier; implementation adds exact-byte matrices.
- Every measurement names the command, machine, flags, caps, N, variance,
  floor, instrument limits, and host conditions; no performance claim without
  them; prior result files are not overwritten.
- The blind fixed point is checked by token scan, gate (5), gate (8), gates
  24c/24d/24e, and compiler-own `.clif` prelude absence before freeze.
- The `bjq` handoff is demonstrated by a spliced fixture using the unchanged
  s3 JSON library plus s4 formatting; `talma_strings/model/**` and
  `talma_strings/ARC-PROPOSAL.md` stay unedited.
- No growable builder, `Result`/`Option`, `CoreType` change, `stringCopy`
  change, or s1-s3 behavior change is introduced.
