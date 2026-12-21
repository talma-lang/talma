# Strings and bytes: arc proposal

Staged for clearance. Nothing in this document builds a tier: it decides the
Unicode model and the runtime cell shape, plans the tier ladder, and records
the findings that constrain both. The first strings tier's per-tier
`PROPOSAL.md` stages after this clears.

Parent: `main` at `01d0c941139d9da1804391d25ad465257fdc0a5c` (PR #2 merged), tree clean.
Compiler under discussion: `talma_p1b/src/compiler.talma`, 9888 lines.
Seed: `talma_p1b/frozen.clif`, 822138 bytes.

Baseline correction (2026-12-18): this proposal originally cited `talma_tier23`
as the baseline; the strings arc bases on P1b frozen (`3277c36`), the latest
frozen tier. P2 checkpoint (`p2-checkpoint-step1`, `207e771`) is parked and
excluded from the strings base; it has no seed or check-step script. Historical
measurements taken on the original tier23 baseline are labelled in §2.

Evidence labelling. Load-bearing claims below carry one of three labels, and a
load-bearing claim that stays load-bearing carries its falsifier:

- **derived**: the premises and the step are given, and the reader can check
  them against the source line cited.
- **measured**: the command and its observed output are given. A measurement
  names its instrument and what the instrument cannot see.
- **hypothesis**: labelled, with the observation that would settle it.

Line numbers cite `talma_p1b/src/compiler.talma` unless another path is
given.

---

## 1. Claim and scope

**The arc's claim.** Talma gains immutable, length-prefixed byte strings at
scalar-value level: UTF-8, validated on entry from outside and not re-validated
per access, with code-point iteration. Grapheme cluster segmentation is out of
this arc. Given that representation, `bjq`'s JSON string handling and `bgrep`'s
byte search are expressible with the language and runtime this arc builds, and
neither needs a feature the arc does not build.

**What the plan does and does not say.** `docs/TOOL_LANGUAGE_PLAN.md` names
the workloads, not their string requirements: phase 1 item 5 lists "a JSON
parser and serializer" among the tool libraries, and phase 2 items 3 and 4 name
`bjq` and `bgrep` as competitor targets. The plan does not state that `bjq`
needs scalar-level decoding or that `bgrep` searches bytes. Both are derived
here from what those tools do: a JSON serializer must decode `\uXXXX` and
re-encode as UTF-8, which is scalar-level work, and a grep over a byte stream
compares bytes. §3.1 carries the derivation.

**Falsifiers for the claim.** (1) A `bjq` or `bgrep` requirement recorded in
`docs/TOOL_LANGUAGE_PLAN.md` that needs grapheme boundaries. None is recorded.
(2) A string operation `bjq` needs that the cell shape decided in §4 cannot
express. (3) A measured
result on the first tier's benchmark showing the representation costs more than
the pre-feature baseline in §9 by a margin the plan's comparison bar rejects;
that bar is set when the tier's benchmark is defined, per the plan's own open
item.

**What the arc does not commit to.** §10 lists it. The load-bearing exclusions
are grapheme clusters, locale-sensitive operations, string interpolation as
surface, a growable string builder, and any change to `CoreType`.

**Why the proposal precedes the first tier.** `docs/TOOL_LANGUAGE_PLAN.md`
assigns the Unicode model to this document: "The strings arc proposal decides
that model and records the workloads that test it." A tier built first would
fix the view shape before the model decides whether code-point iteration is in
the view layer. `docs/PERFORMANCE_DISCIPLINE.md` also requires a per-tier
`PROPOSAL` carrying the asymptotic analysis, so a per-tier proposal precedes
every tier, and this arc proposal is what unblocks it.

---

## 2. Findings, and what they change

Four findings were re-derived against the tree during this increment. Each
came out as the charter stated it. Each changes something in the plan. The
measurements and command transcripts in this section are historical: they were
taken on the original `talma_tier23` baseline before the baseline correction;
the cited source line numbers are updated to `talma_p1b`, which retains the
same lexer, byte transport, and drop-walker behavior for these constructs.

### 2.1 Finding F1: the non-ASCII string literal check is unreachable

**Claim (measured + derived).** `lexStringStep` rejects a string literal byte
above 127 at :1260-1266 (`(if (icmpGt byte 127) (lexDie ... (addrOf errNonAscii)))`),
and that branch cannot be taken. The `byte` it tests comes from `lsPeek`
(:1044), which returns `(loadI8 ...)`. `loadI8` emits `load.i8` and then
`sextend.i64`, so a byte of `0x80` arrives as -128 and `icmpGt -128 127` is
false.

**Measurement.** Three source files, each declaring `(bytes s "<byte>")` and a
`main` that exits 0, written with `python3` so the byte is literal and not an
escape:

```
$ $T23 < f1_80.talma   ; contains a raw 0x80 inside the literal
compile_exit=0 clif_bytes=4219 err=
$ $T23 < f1_ff.talma   ; raw 0xFF
compile_exit=0 clif_bytes=4219 err=
$ $T23 < f1_c3a9.talma ; raw C3 A9
compile_exit=0 clif_bytes=4220 err=
```

`cwiLoadOff` (:6911) emits only the load; its caller `emitBuiltinLoad` (:7830)
takes the i8 arm at :7835, calls `cwiLoadOff` with `load.i8` (:6610) and then
`cwiSextend` (`sextend.i64`, :6616). The sign-extension is what makes the
comparison unreachable. The artifact, from the emitted
`%lsPeek` in the historical `talma_tier23/frozen.clif` (the same function shape
is retained in `talma_p1b/frozen.clif`):

```
block1:
    v2 = call fn1(v0)
    v3 = call fn2(v0)
    v4 = iadd v2, v3
    v5 = load.i8 v4
    v6 = sextend.i64 v5
    return v6
```

A second measurement isolates the sign, independent of the assembler:
`(bytes s "\xc3\xa9")` then `(loadI8 (addrOf s))` read back and added to 61
exits 0, because 0xC3 arrives as -61 and -61 + 61 = 0. The ASCII control, byte
`A` (65) plus 61, exits 126. Same program shape, same instrument, different
byte.

**What it changes.** The proposal's premise is that all string data reaching
the runtime is well-formed ASCII today, and that premise is false. Any byte
value can appear in a literal and reach the emitted `.clif`. Two consequences:

- The strings arc cannot assume existing string literals are ASCII. The first
  tier's fixtures must include a non-ASCII literal and a malformed one.
- F1 is a defect in the P1b lexer, not a strings-arc decision. It is out of
  this increment's scope (`talma_p1b/src/compiler.talma` is out). It goes in
  §11 as an open item owned by a tier that may edit the compiler, with this
  measurement as its reproducer.

**Falsifier.** A source file containing a literal `0x80` byte inside a string
literal that the P1b compiler rejects with `non-ASCII byte in string
literal`.

### 2.2 Finding F2: the byte transport to the assembler is UTF-8-only

**Claim (measured).** `cwEncodeByte` (:6832) writes a literal payload byte
through unchanged except for `\n`, `\0`, `\\` and `"`. `assembler/src/main.rs:144`
reads the `.clif` with `fs::read_to_string`, which requires valid UTF-8. So a
non-UTF-8 payload byte compiles and then fails at assembly. (Reading
`main.rs` is outside this increment's edit scope; reading it to establish the
mechanism is not.)

**Measurement.**

```
$ $T23 < f2_rawff.talma > f2_rawff.clif   ; (bytes s "<0xFF><0xFE>")
compile_exit=0
$ talma_assembler f2_rawff.clif f2_rawff.o
talma_assembler: .../f2_rawff.clif: stream did not contain valid UTF-8
asm_exit=1
```

The emitted data directive is `;@data s "<0xFF><0xFE>"`, the two payload bytes
verbatim. A UTF-8 payload is carried fine: `(bytes s "<0xC3><0xA9>A")` assembles
and runs.

**What it changes.** An arbitrary-byte fixture cannot be carried as a source
literal. Every byte-level fixture in this arc must construct its bytes at
runtime with `storeI8` into a `malloc`'d buffer. Both the model corpus in §3
and the benchmark fixtures in §9 do this. A fixture that used a literal would
compile and then fail at assembly, which reads as a compiler bug and is not
one.

**Falsifier.** A `.clif` carrying a `0xFF` data byte that the assembler
accepts.

### 2.3 Finding F3: a `ptr` field carries no drop in the synthesized walker

**Claim (derived + measured).** `isHeapTypeName` (:1537) returns 0 for
`i8`/`i32`/`i64`/`ptr`/`noreturn`. `synthVariantDropChain` (:2005) skips a
field whose type name is primitive (:2012). So a `ptr` payload field is never
dropped by its type's synthesized walker.

**Measurement of the emitted walker.** Two declarations, compiled, then the
emitted walker read:

```
(extern "malloc" ((size i64)) ptr)
(data W    (Mk  (n i64) (p ptr)))
(data Str  (Mks (n i64) (bs ptr)))
(data Inner (Mki (n i64)))
(data Outer (Mko (n i64) (p Inner)))     ; control: an Inner-typed field
```

The `%talmaDropW` arm for `Mk` is:

```
block3:
    v11 = iconst.i64 0
    jump block5(v11)
block4:
    v12 = iconst.i64 0
    jump block5(v12)
```

No `load.i64 v0+8` and no call before the join. `%talmaDropStr` is byte-
identical in shape. The control `%talmaDropOuter` differs at the same point:

```
block3:
    v11 = load.i64 v0+8
    v12 = call fn1(v11)          ; fn1 = %talmaDropInner
    v13 = iconst.i64 0
    jump block5(v13)
```

So the field dispatch exists and fires for a `DataType`-named field, and is
absent for a `ptr`-named field. That isolates the classifier as the cause: the
only difference between the two fixtures is the field's declared type name.

**A confounded measurement, reported and not used.** A runtime leak count on a
`(n i64) (p ptr)` variant that also allocates its payload shows
`MFL 4000 2000 2000` (2000 allocated cells and 2000 payload buffers, half
freed). The i64-only control in the same loop shape gives `MFL 2000 2000 0`.
The temptation is to read the 2000 missing frees as the `ptr` leak. It is not
sound: the interposer counts calls to `malloc` and `free` and cannot attribute
a missing `free` to a particular field, and the two shapes differ in more than
the field type. **The code read is the evidence; the interposer run is not
cited as a cause.**

Also found while probing: a `data` declaration in a program with no
`(extern "malloc" ...)` declaration segfaults the compiler (exit 139) for any
`data` form, including the existing `Lst` shape from `talma_tier18/test/reuse`.
This is recorded in `docs/AUDITOR_HANDOVER.md:298` as an inherited latent bug.
It is not a strings finding; it constrains how fixtures are written.

**What it changes.** Cell shape (a) in §4, `(len, ptr)`, leaks its bytes on
every drop unless the drop chain gains a payload rule. That rule would be a new
ownership concept for `ptr`: today `ptr` means "raw, unowned" everywhere
(`isHeapTypeName` is the single classifier for it), so giving `ptr` a drop
would change the meaning of every existing `ptr` field. Shape (b) avoids the
question by making the bytes part of the cell itself.

**Falsifier.** An emitted walker for a `ptr`-carrying variant that contains a
call on that slot.

### 2.4 Finding F4: `CoreType.String` and `Char` are inert

**Claim (derived + measured).** `CoreType` declares `String` and `Char`
(:692-697). `parseTypeIdent` (:2363) accepts exactly five type names,
`i8`, `i32`, `i64`, `ptr`, `noreturn`, and otherwise falls through to a
`vt` lookup and then `lexDie errUnknownType`.

**Measurement.**

```
$ $T23 < f4a.talma   ; (data W (Mk (s String)))
compile_exit=1  tier11: 3:16: unknown type
$ $T23 < f4b.talma   ; (data W (Mk (s Char)))
compile_exit=1  tier11: 3:16: unknown type
$ $T23 < f4d.talma   ; (defn f ((x String)) i64 0)
compile_exit=1  tier11: 2:13: unknown type
```

The control `(data W (Mk (s i64)))` compiles, so the failure is the type name
and not the declaration shape.

**What it changes.** The arc starts from zero surface support: no `String`
parameter, no `String` field, no `String` literal type. The `CoreType`
constructors exist so a later surface change is a parser change rather than a
representation change, which is why the arc does not need to touch `CoreType`.
It does need to extend `parseTypeIdent`, and that is a tier, not a proposal.

**Representation decision (derived from the tree).** `String` parses as
`(prim (string))`: `parseTypeIdent` gains a sixth literal-name arm for `String`
returning `(prim (string))` over the existing `CoreType.String`, beside the five
arms at :2366-2370. There is no `vt` entry, so `vtTypeTag` assigns it no ordinal
and user type tags do not shift. A string cell carries `type_tag = 0` at header
byte 4 (outside the builtin 1-99 and user 100+ ranges; no runtime reader
consumes `type_tag` today). The consequences for emit and drop sites are the
obligations in §4.2 and §6.

**Falsifier.** A program declaring a `String`-typed field or parameter that
compiles.

### 2.5 What the four findings do not settle

Two derived facts about the emit side, needed for §4 and not visible from the
four findings:

- **`emitTuple` sizes cells by arity.** :7696-7698 computes
  `allocBytes = 16 + (n-1)*8` on the A4 layout and the header `size` field as
  `(n-1)*8`, both from the constructor tuple's element count `n` alone.
  `arity` is the field count, `tTupleN - 1` (the tuple has `tag + arity`
  elements). Equivalently a headered cell allocates `16 + 8*arity` bytes and
  stores `8*arity` in `size`. Fields are one 8-byte slot each, whatever their
  type.
- **A raw tuple is headerless.** The `hdr` predicate is
  `(icmpEq (tagOf retTy) (tagDataType))`, so a `tuple` in a function whose
  declared return type is `i64` allocates `n*8` bytes with no header, and its
  elements sit at offsets 0, 8, 16. The model corpus in §3 relies on this; it
  was verified by reading `(loadI64 (iadd t 0))` back as the first element and
  getting 11 from `(tuple 11 22 33)`.

**Falsifier for both.** An emitted `malloc` for a declared-`DataType` return
whose size is not `16 + 8*arity`, or a `%main` whose `(tuple ...)` emits a
header.

---

## 3. The Unicode model

**Decision: UTF-8, scalar-value level, with validation at the boundary and
code-point iteration. Grapheme cluster segmentation is out of the arc.**

### 3.1 Why scalar level, stated against the named workloads

`bjq` must serialize a parsed JSON string, which means it must decode `\uXXXX`
and, for supplementary characters, join a surrogate pair and re-encode as
UTF-8. That is scalar-level work: it needs a scalar value and its encoding
length, and no notion of cluster. `bgrep` searches bytes over UTF-8 and does
not iterate characters at all. Neither workload needs cluster boundaries.

The model therefore is: a string is a byte sequence whose bytes have been
validated as well-formed UTF-8 at entry; iteration yields scalar values;
validation is a separate operation applied where bytes enter from outside
(file, network, argument) and not on each access.

**Derived.** A string whose bytes were validated at entry and which is never
mutated is well-formed UTF-8 thereafter: the representation is immutable (§4),
so no path writes a byte into an existing string cell. The invariant is
conditional on the entry check having run.

**Which tier runs the check.** `talma_s1` validates string literals at compile
time. Its `(ptr, len)` copy constructor checks the length and copies the bytes
without validating UTF-8; between `talma_s1` and `talma_s3`, a `String` built
from an unchecked `(ptr, len)` pair may hold arbitrary bytes and is not known
well-formed. `talma_s3` adds the runtime boundary validator and scalar
iteration; from `talma_s3` on, bytes entering from outside are validated before
a `String` is treated as well-formed. `talma_s1`'s literal-constructed strings
are therefore known well-formed at `s1`, while raw-copied strings are not known
well-formed until `s3`'s validator runs.

The one hole in the compile-time path is a literal, and F1 is the hole: the
lexer's non-ASCII check is unreachable, so a source literal can carry any
byte. `talma_s1` must validate a literal at compile time and must not assume
the lexer did it: a literal's bytes are known at compile time, so an ill-formed
literal is a diagnostic and costs the runtime nothing. **The gate that enforces
this is a `talma_s1/check-step.sh` literal-validation gate.** It has a positive
arm (a well-formed multi-byte literal compiles, exit 0) and a negative,
fire-on-fault arm (an ill-formed literal, written with raw bytes such as `0x80`
or the overlong lead `C0 AF`, must be rejected by the compiler with nonzero
exit before any `.clif` is written; a `sed` that removes the literal check
must make that fixture compile, or the gate fails because it does not
discriminate). This obligation is recorded here so the model's soundness
argument does not rest on a check that does not fire.

**Falsifier for the model being sufficient.** A `bjq` or `bgrep` requirement in
`docs/TOOL_LANGUAGE_PLAN.md` that needs grapheme boundaries. None is recorded.

### 3.2 The grapheme deferral preserves the option

Grapheme cluster segmentation is a library operation over scalar iteration, in
the same relation as `unicode-segmentation` to `char` in Rust or ICU's break
iterator to a code-point loop. Deferring it costs nothing structurally: a
grapheme iterator is a function `String -> Iterator Cluster` over the scalar
iterator this arc builds. Hard-excluding it would mean forbidding the library;
this arc does not. The first tier's `PROPOSAL` must state the deferral so a
later reader does not mistake the absence for a decision against.

The one thing the deferral does constrain: the iteration interface must be
extensible to a multi-scalar unit without a representation change. A scalar
iterator over bytes satisfies that, because a cluster iterator consumes the
same bytes and groups the scalars.

### 3.3 The six case verdicts, as executable fixtures

The corpus is `talma_strings/model/`. `utf8.talma` holds a scalar-level
decoder and validator; `cases/` holds the six fixtures; `run.sh` splices each
fixture behind the library and compiles the result with the P1b compiler.

The splice exists because Talma has no module form until phase 1 item 2, so
there is no import to write. Each fixture writes its own bytes with `storeI8`
because of F2.

| case | file | bytes | expected |
|---|---|---|---|
| multi-byte sequence | `c1_multibyte.talma` | `C3 A9 41` | (0, 233, 2), (0, 65, 3); whole buffer valid |
| overlong encoding | `c2_overlong.talma` | `C0 AF`; `E0 80 AF`; `F0 80 80 AF` | all rejected |
| surrogate code point | `c3_surrogate.talma` | `ED A0 80`; `ED BF BF` | rejected; `ED 9F BF` and `EE 80 80` accepted |
| lone continuation byte | `c4_lone_continuation.talma` | `80`; `BF` | both rejected |
| truncated sequence | `c5_truncated.talma` | lead + continuations present but outside the slice length | all rejected without reading past the slice |
| JSON `\u` escapes | `c6_json_escapes.talma` | `\u00e9` -> `C3 A9`; `\ud83d\ude00` -> `F0 9F 98 80` | scalar 233 and scalar 0x1F600, both re-encoded correctly |

Measured, entire corpus:

```
$ bash talma_strings/model/run.sh
strings model corpus (decoder: utf8.talma; compiler: P1b)

stage 1: model cases
  c1_multibyte             PASS
  c2_overlong              PASS
  c3_surrogate             PASS
  c4_lone_continuation     PASS
  c5_truncated             PASS
  c6_json_escapes          PASS

stage 2: fire-on-fault (each rule-drop must be caught by its case)
  overlong lead dropped    ok (caught by c2_overlong.talma, exit 21)
  surrogate bound dropped  ok (caught by c3_surrogate.talma, exit 31)
  truncation check dropped ok (caught by c5_truncated.talma, exit 51)

model corpus: all cases pass, all rule-drops caught
```

Three details of the corpus are decisions, not incidentals.

**The verdict channel is the exit code**, and a nonzero code names the failing
case. A separate status line would need an output format, and the corpus has no
string library to format one with.

**Stage 2 is a fire-on-fault arm**, in the idiom of
`talma_p1b/check-step.sh:492` and `:545`: `sed` a rule out of the decoder,
assert the `sed` matched something, and require the named case to fail. All
three rule-drops fire. A case that passes while its rule is deleted is a dead
case, and this arm is what detects one.

**Truncation is tested with the continuation bytes present but outside the
slice length**, not with the bytes absent. Discovery: the first version of
`c5` passed under a decoder whose bounds check was forced off, because with the
buffer ending at the lead there were no continuation bytes to misread. The
fixture now writes `A9` at `p+1` and passes length 1, so a decoder that skips
the length check reads a byte it should not and returns well-formed for a
truncated slice. That version fails under the mutation.

**What the corpus does not cover.** It does not test the four-byte range above
`U+10FFFF` beyond the `F4` second-byte bound, and it does not test `F5`..`FF`
leads. Both are rejected by the lead-byte range `< 245`. It does not test
noncharacters (`U+FFFE`, `U+FFFF`), which RFC 3629 permits in UTF-8 and which
the model therefore accepts; a later decision on whether `bjq` rejects them is
`bjq`'s, not the model's.

---

## 4. The cell shape

**Decision: shape (b), variable size with the bytes inline.**

```
[rc u32@0 | type_tag u32@4 | size u32@8 | ctor_id u32@12][len i64@16][bytes...@24]
```

A string cell is `24 + len` bytes, rounded to the allocator's alignment by
`malloc` itself, not by the layout. The header is the A4 header, unchanged in
layout: `rc`, `type_tag`, `size`, `ctor_id` at 0, 4, 8, 12. A string cell
carries `type_tag = 0` at byte 4: `String` is `Prim(String)`, not a `vt` type,
so `vtTypeTag` assigns no ordinal, and 0 lies outside the builtin 1-99 and user
100+ ranges. No runtime reader consumes `type_tag` today
(`docs/AUDITOR_HANDOVER.md`); the field is still defined so the header is
complete. The `size` payload count for a string cell is `len + 8` (the length
field plus the bytes). The difference from an ordinary data cell is the
payload: one i64 length field and `len` bytes, instead of `arity` i64 fields.

### 4.1 The workload that decides it

The deciding workload is `bjq`'s JSON string round trip, as a reading of the
plan rather than a measurement. `bjq` parses JSON (phase 1 item 5, "a JSON
parser and serializer") and phase 2 item 3 makes it a competitive target. A
JSON document is mostly string payload bytes, so the per-string cost is the
cost that matters on that workload, and the cost that matters per string is the
number of allocations and frees.

The sizes, derived from `emitTuple`'s arity formula and one measurement. A
two-field cell allocates 32 bytes: measured, `(data S (Mk (len i64) (p ptr)))`
emits `iconst.i64 32` at the `malloc` (:7696-7698, and the emitted `%main` of a
one-constructor program). So:

- shape (a): 32 bytes for the cell plus `len` bytes for a separately allocated
  payload, across two `malloc` calls and two `free` calls. If the payload is to
  be owned and dropped, it needs its own header, so `32 + 16 + len`.
- shape (b): `24 + len` bytes, one `malloc`, one `free`.

Shape (b) is therefore 8 bytes smaller and one allocation cheaper at every
length, on the assumption that shape (a)'s payload is a raw unheadered buffer,
which is what F3 leaves it. If shape (a) gave the payload an owner, (b) would be
24 bytes smaller. **Derived:** for every `len >= 0`, (a) allocates `32 + len`
(or `48 + len` with an owned payload) in two `malloc` calls and (b) allocates
`24 + len` in one, so there is no length at which (a) wins on bytes allocated
or allocation count. **Falsifier:** a measured cell size of 24 bytes or fewer
for shape (a), or a measured allocation count of one for shape (a); for total
runtime cost, the A7 timing test.

The one thing shape (a) has that (b) does not is a fixed cell size: 32 bytes
whatever `len` is, which matters if a later feature needs every cell of a type
to be the same size. Nothing in the plan names such a feature.

**Why not defer the choice.** Both shapes are buildable. Deferring means the
first tier's fixtures are written against one of them either way. F3 settles
it: (a) requires a new ownership rule for `ptr`, and that rule's blast radius
is every existing `ptr` field in the compiler, beyond the string field itself.
(b) confines the change to string cells.

### 4.2 The reader enumeration

Under the chosen `Prim(String)` representation and the recommended p2 walker,
eighteen sites touch the string type name, the cell layout, or the drop call.
Each entry names what it reads and whether the string cell changes it. Line
numbers were checked against `talma_p1b/src/compiler.talma`.

| reader | line | reads | under shape (b) |
|---|---|---|---|
| `emitTuple` | :7683 | arity -> `allocBytes`, header size | **changed.** `24 + len` is not a function of `arity` alone (`16 + 8*arity` is 24 for one field and 32 for two; the string cell also carries `len` bytes). A string cell needs its own emit path or an `emitTuple` branch. |
| `emitHeaderStores` | :7757 | writes `rc`, `type_tag`, `size`, `ctor_id` | **unchanged mechanism, new data.** The four header fields keep their offsets. The `size` value must be the payload byte count, which for a string cell is `len + 8` (the length field plus the bytes), not `8*arity`. The caller computes it; `type_tag` is 0 for a string cell. |
| `emitPayloadStores` | :7745 | i64 fields at `baseOff + j*8` | **bypassed.** The payload is one i64 length plus `len` bytes, not `j` i64 fields. |
| `minArityOf` | :2078 | smallest variant arity -> poison extent | **unchanged under p2; changed under p1 or p3 only.** Under p2 the separate string walker carries `24 + len` and this shared reader is untouched. Under p1 or p3 a string type's extent becomes a function of `len`, which arity cannot express. See §4.3. |
| `synthDropBody` | :2096 | `minAlloc = 16 + (emitFieldBase + minArity)*8` | **unchanged under p2; changed under p1 or p3 only**, same reason. |
| `synthVariantDropChain` | :2005 | per-field walker by declared type name | **unchanged; two cases.** Not used for a string cell's own drop walker (p2 is a separate walker). Used for a user data type with a `String` field: :2012 checks `isHeapTypeName`, which returns 1 for `String`, then `synthDropName` emits `talmaDropString`. |
| `isHeapTypeName` | :1537 | five primitive names -> not heap | **changed.** It must return 1 for `String` (a headered cell). Its three consumers move with it: :1750 accessor-inc synthesis wraps a `String`-field accessor in `talmaIncRc`; :2012 `synthVariantDropChain` emits `talmaDropString` for a user data type with a `String` field; :4974 `accessorSlotInVariant` classifies the field as heap so the M2 elision recognizer agrees with the synthesizer. |
| `buildDropCall` | :4901 | drop-call selector: branches on `tagOf ty` (FnType versus else), else reads `ty` fields 1 and 2 as a name slice for `synthDropName` | **changed.** It needs a `String` arm selecting the p2 walker. For a `Prim(String)` value, `tagOf ty` is `tagPrim`, so it takes the else branch and reads the `CoreType` kind field and the adjacent word as a name slice. This reader was missing from the earlier table. |
| `buildTransmuteStores` | :4742 | writes field `i` at `8*(emitFieldBase+i)` | **bypassed.** String cells are excluded from transmute. The reuse gate matches on variant identity; a `String` is not a variant of a user data type, so nothing routes here. Exclusion is the decision; see §4.4. |
| `vtTypeTag` | :4002 | assigns one ordinal per vt type name, first-occurrence order | **unchanged.** `String` is `Prim(String)`, not a `vt` entry, so it consumes no ordinal and later user type tags do not shift. `vtTypeTag` is not called for a string cell; byte 4 carries 0. |
| `tagOf` | :3479 | `loadI32 (isub x 4)` = header `ctor_id` | **unchanged.** `ctor_id` stays at byte 12. |
| `readFieldBase` | :3467 | A4 -> 0, else 1 | **unchanged**, and the string payload does not use field slots at all. |
| `tyIsDropTracked` | :4885 | single gate for consume-inc and scope-end drop | **changed.** It must return 1 for `Prim(String)` so both halves flip together (§4.5). |
| `typeToEmitTag` | :6755 | `tagOf (primKind ty)` for Prim | **changed under `Prim(String)`.** It returns `tagString`, not `tagLong`. The tier must map `Prim(String)` to `tagLong` (the physical lowering `i64`). |
| `cwTy` | :6704 | renders a `CoreType` as CLIF text | **changed under `Prim(String)`.** There is no `String` arm; the `_` arm renders `noreturn` (`clNoreturnName`). A `String` arm must render `i64`. |
| `cwAnyTy` | :6780 | DataType/FnType render `i64`, else delegates to `cwTy` | **changed under `Prim(String)` via `cwTy`.** It delegates `Prim` to `cwTy`, so it inherits the `noreturn` rendering until `cwTy` has a String arm. `cwWriteParamTypes` (:7291) and `cwWriteBlock0Params` (:8590) call `cwAnyTy` for parameter types. |
| `cwiCoerceFromI64` | :7239 | dispatches on `typeToEmitTag` | **changed under `Prim(String)`.** `tagString` matches none of `tagLong`/`tagPtr`/`tagInt` and falls to `ireduce.i8`. Once `typeToEmitTag` maps String to `tagLong`, it takes the pass-through arm. |
| `bindParamVidsGo` | :8470 | wide path only for `tagLong` or `tagPtr` | **changed under `Prim(String)`.** `tagString` takes the narrow path (fresh widened vid); once `typeToEmitTag` maps String to `tagLong`, it takes the wide path. |

Summary under the chosen representation and recommended p2: eighteen sites, nine
change (`emitTuple`, `isHeapTypeName`, `buildDropCall`, `tyIsDropTracked`,
`typeToEmitTag`, `cwTy`, `cwAnyTy`, `cwiCoerceFromI64`, `bindParamVidsGo`),
seven keep their mechanism (`emitHeaderStores` takes new size data;
`minArityOf` and `synthDropBody` are unchanged under p2 and change under p1 or
p3 only; `synthVariantDropChain` is unchanged and becomes active for a user
data type with a `String` field; `vtTypeTag` is unchanged because there is no
vt entry; `tagOf` and `readFieldBase` are unchanged), and two are bypassed
(`emitPayloadStores`, `buildTransmuteStores`). Nine plus seven plus two is
eighteen.

**A site outside the table that the enumeration must not miss.** The standing
lesson from R1 and A4 is that every enumeration misses the recognizer that
mirrors a synthesizer. The synthesizer here is `emitTuple`; the recognizer is
whatever decides a value is a cell at all. `talmaIncRc` and `talmaDecRc` (:830)
decide that at runtime with an LSB test, `(iand p 1) == 1` -> skip. A string
cell is a headered pointer with a zero low bit, so both take the cell path with
no change. That is why a string cell needs no new runtime stub: it is
indistinguishable to the RC runtime from a data cell. The static side is
`tyIsDropTracked` (§4.5).

### 4.3 Poison and the UAF instrument

`minArityOf` and `synthDropBody` derive the poison-on-free extent from the
type's smallest variant arity. For a string cell that extent is wrong: a
`(24 + len)`-byte cell would be tail-poisoned only up to the extent `minArityOf`
derives, which is smaller than `24 + len`, so a use-after-free read past that
point is not poisoned and the UAF instrument does not see it.

**This is a real weakening of an existing instrument on the new cell type, and
the proposal records it as a cost, not a detail.** Three options, and the first
tier must pick one. It is named here so the choice is made, not discovered:

- **(p1) Pass the real size to the free site.** `synthDropBody` gains the
  cell's `size` header field as the poison extent instead of the arity-derived
  constant. That is a change to a walker shared with every data type, and the
  comment at :2118 records that gate 13a fired when the earlier hardcoded
  `minAlloc` extent exceeded the allocation on a one-field Box: `talmaPoison`
  wrote past the block and corrupted the top size. The free itself was at the
  correct base. High blast radius.
- **(p2) A separate string walker** with its own `talmaFree` call carrying
  `24 + len`. Additive: no existing walker changes, the data-type poison extent
  is untouched. The cost is one more synthesized walker and the rule that a
  `String` drop must select it.
- **(p3) Accept the narrower poison extent on string cells** and record that
  the UAF instrument does not cover the payload tail on this type. Cheapest,
  and it leaves a hole in exactly the place a length bug would show.

**Recommendation to the first tier: (p2).** It is the only option that neither
touches the shared walker nor leaves the instrument narrower. The first tier's
`PROPOSAL` owes the choice with this reasoning either way.

**Falsifier for the "no reader is missed" claim.** A value of a string type
whose drop path reaches a reader not in the table of §4.2. The first tier
should include a fixture that constructs and drops a string in a program that
does not self-supply the runtime, in the shape of gate 9
(`talma_tier16i/test/golden/rc_extern_box.talma`), because the fixed point is
blind to a non-eligible-on-self type.

### 4.4 Transmute exclusion, and why it is option-preserving

`buildTransmuteStores` writes slot-indexed i64 fields. A string cell's payload
is not slot-indexed. The decision is that string cells never enter the transmute
set: `defnConsumeTransfers` and GATE-A match on variant identity of a user data
type, and a `String` is not a user data type's variant.

That is an exclusion, and it is the kind a later tier widens: in-place reuse of
a dying string (reuse the buffer for a new string of no greater length) is a
defensible later optimization, and excluding it now neither builds it nor
forbids it. What would break the option is defining the cell so that reuse is
impossible; `24 + len` with the length in the cell does not.

### 4.5 The RC gate must flip both halves

`tyIsDropTracked` (:4885) is the single gate for both consume-inc and
scope-end drop. Its comment states the invariant: extending it flips both
halves atomically, so no inc-without-drop imbalance is possible.

If a `String` type joins the tracked set, it must join it here and nowhere
else. A tier that adds a `String` drop injection outside this gate produces a
drop with no matching inc, which is a double-free waiting for a sharing case.
The tier's gate set must include a sharing fixture for the string type in the
shape of gate 10 (`share_balanced` -> 0, `share_fault` -> 135), because the
dec-below-zero instrument is the only one that discriminates a missing inc.

### 4.6 Relation to the 32-byte A4 layout

Under A4 a headered cell allocates `16 + 8*arity` bytes, where `arity` is the
field count (the constructor tuple has `tag + arity` elements, `tTupleN - 1 =
arity`), and stores `8*arity` in the header `size` field: a 16-byte header plus
one 8-byte slot per field. One field is 24 bytes, two fields 32, three fields
40; gate 22b records `size:u32@8=16` for the two-field `Cons`. A string cell is
`24 + len` bytes: the same 16-byte header, then an 8-byte length, then `len`
bytes.

So a string cell shares A4's header exactly and diverges in the payload. It is
not a new layout, and the two things that key on the header, the header guard
and the poison-on-free instrument, see the same four fields at the same
offsets. What changes is that a string cell's size is a function of its
contents, so any reader that assumed a cell's size follows from its type and
arity is wrong for this type. §4.2 lists those readers; §4.3 is the one where
being wrong has a safety consequence.

---

## 5. Checked indexing

**Decision: an out-of-bounds read or write traps. It does not return a value.**

Mechanism: the check lowers to a compare and a branch to the existing trap path.
Today the only failure path in the compiler is `exit`/`noreturn`
(`lexDie`, and the runtime guards `talmaRcGuard` -> `exit 134`,
`talmaDecRc` -> `exit 135`), so the trap reuses it. No return-value channel is
needed and no `Result` machinery is built.

**What this costs.** A trapping operation has type `T`, not `Option T`, so a
program cannot recover from a bounds failure in-language. For phase 1 that is
acceptable: the alternative is a `Result`-returning index that every call site
must unwrap, before `Result` exists (phase 1 item 3).

**The coupling to phase 1 item 3.** When `Result` arrives, the trap decision
must be revisited for the operations where recovery is meaningful. The
signature question is whether `s[i]` stays trapping and a separate
`get(s, i)` returns `Option`, or whether indexing switches wholesale. This
arc does not decide that; it records the trap as a decision with its cost so
the later change is a decision and not a surprise.

**Falsifier for "the trap preserves the `Option` path".** A phase-1-item-3
requirement in which every string access must be recoverable. None is recorded;
the plan's error-path item names "file access and parsing", which are
`Result`-shaped at the boundary, not per-access.

**A cost the first tier owes.** A trap on every access is not free: the check
is a compare and a branch per operation, which is where shape (b)'s single
allocation advantage can be spent. The tier's benchmark against §9's baseline
is what measures it, and the baseline's fixtures index with raw byte arithmetic
and no check, so they are a floor rather than a like-for-like comparison. That
gap is stated in `RESULTS.md` and is the number the tier owes.

---

## 6. The tier ladder

Four tiers. Each is one feature, written in the previous tier's language, with
its own `PROPOSAL.md` carrying the asymptotic analysis
`docs/PERFORMANCE_DISCIPLINE.md` requires.

Numbering: `talma_s1` through `talma_s4`. `T24` stays reserved for the banked
unroll-depth tier (`docs/T24_UNROLL_DEPTH_SCOPE.md`) and is not used.

### `talma_s1`: the type, the cell, and checked indexing

One feature: a `String` type whose value is an immutable byte string carried as
shape (b), with construction from a literal (UTF-8-validated at compile time)
and from a length-checked `(ptr, len)` pair (copied without UTF-8 validation
until `s3`), a `len` accessor, a byte accessor that traps out of bounds, and a
drop.

Written in P1b's language. The representation is `Prim(String)`: the sixth
name in `parseTypeIdent` maps to `(prim (string))` over the existing
`CoreType.String`, with no `vt` entry and no ordinal shift; string cells carry
`type_tag = 0` at header byte 4 (§4). The tier adds the emit path for the cell,
the drop walker of §4.3 (p2), the `String` name arm in `isHeapTypeName`, the
`String` entry in `tyIsDropTracked`, a `String` arm in `buildDropCall` (the
else branch would read the `CoreType` kind field as a name slice once String is
drop-tracked), and the five emit-side sites listed in §4.2: `typeToEmitTag`
(-> `tagLong`), `cwTy` (String renders `i64`, not the `_` arm's `noreturn`),
`cwAnyTy` (inherits `cwTy`; its callers `cwWriteParamTypes` and
`cwWriteBlock0Params` render parameter types through it), `cwiCoerceFromI64`
(-> pass-through), and `bindParamVidsGo` (-> wide path). It also owes the
compile-time literal validation of §3.1, enforced by the `talma_s1/check-step.sh`
literal-validation gate named there: an ill-formed literal is a compile-time
diagnostic, because the lexer's own check is unreachable (F1) and the model's
soundness rests on that check. Runtime boundary validation and scalar iteration
remain `s3`'s work.

**Fixed-point expectation: stated both ways, with a recommendation.** The
compiler's own source manipulates
`(ptr, len)` pairs by hand over the source buffer (`sliceEq`, `cstrLen`,
`lsSrc`/`lsOff`, `bufData`/`bufLen`). A tier that only *adds* a type is
invisible to the fixed point, exactly as T23 was (PROPOSAL §5.1). But `s1` also
adds a name to `parseTypeIdent`, and every one of those pairs could be
rewritten in terms of it. Whether the tier rewrites any is the tier's call, and
so the expectation differs:

- If `s1` does not rewrite the hand-rolled pairs, the fixed point is **blind**
  (T23-shaped): no compiler function mentions `String`, so self-compile does
  not exercise the type. All verification is external fixtures.
- If `s1` does rewrite them, the fixed point is **discriminating**, and any
  disagreement in the emitted bytes is a real bug rather than a candidate.

`s1` must state which it is before implementation, as T23 §5.1 did, and the
gate set must be sized to match. The recommendation is blind: rewriting the
compiler's own buffer code is the bulk dogfood of a later tier, not the
introducer's job, and a blind fixed point with a strong external gate set is the
basis R1 and T23 both froze on.

### `talma_s2`: slices and byte views

One feature: a view over a string, `(offset, length)`, that traps out of bounds
and does not copy. Adds the view type, its emit (a view is a cell or a
pair, decided in the tier's proposal), and the interaction with `s1`'s drop.

Written in `s1`'s language. The view's representation is where `s1`'s cell
shape earns or loses its keep: a view over an inline-bytes cell is a pointer
plus an offset into the same allocation, and the owner stays the original cell.
The tier's proposal must enumerate the readers for the view cell the same way
§4.2 does for the string cell.

### `talma_s3`: scalar iteration and validation

One feature: iteration yielding scalar values, plus the runtime boundary
validator that validates bytes entering from outside before a `String` is
treated as well-formed (until this tier, `s1`'s raw `(ptr, len)` copy can hold
arbitrary bytes; `s1`'s literal constructor is already validated at compile
time). The model corpus of §3 becomes this tier's test suite. Written in `s2`'s
language.

This tier is where the `\u` escape machinery of `bjq` becomes expressible in
Talma's own source: `c6_json_escapes.talma` is already written, and this tier
must keep it green with the library's own primitives rather than with the
arithmetic the fixture uses today.

### `talma_s4`: formatting and the `bjq` handoff

One feature: formatting a scalar and an integer into a string, which is the
half of the `build_fmt` workload that a string type can absorb. Written in
`s3`'s language.

After `s4`, `bjq`'s string needs are covered: parse a `\u` escape to a scalar
(`s3`), encode a scalar (`s3`), build the output string (`s4`). Whether `bjq`
is built next is not this arc's decision.

### Deferred, not precluded

- **Grapheme cluster segmentation** (§3.2).
- **A growable string builder.** `build_fmt`'s fixed-buffer shape is what the
  arc's workloads need; a `StringBuilder` is a later library.
- **In-place string reuse** under the transmute machinery (§4.4).
- **String interpolation as surface.** Not named by any tool in the plan.
- **Noncharacter and normalization handling.** RFC 3629 permits
  noncharacters in UTF-8; whether a tool rejects or normalizes them is the
  tool's decision.

---

## 7. Gates and tier mechanics

**Bootstrap parent.** `talma_p1b/frozen.clif`, 822138 bytes, reproducing:
built, self-compiled, and `cmp` against the frozen file matches. Measured:

```
$ talma_assembler talma_p1b/frozen.clif P1B.o && cc -o P1B P1B.o
$ ./P1B < talma_p1b/src/compiler.talma > self.clif    # 822138 bytes
$ cmp self.clif talma_p1b/frozen.clif                 # match
```

**Inherited gates.** All of gates 1-24, the R1/R2/T22/T23 blocks, and the P1a
F0-F7 and P1b F0-F8 regression guards in `talma_p1b/check-step.sh`, unmodified,
as regression guards. No threshold loosened, no case deleted. Gate 24h is
already an info skip in P1b after gate 24f's byte-identity check
(`talma_p1b/check-step.sh:1002-1003`: `skipped — parent==child emit (24f)
implies identical perf`). In this increment's run
(`bash talma_p1b/check-step.sh`) the suite exited 0 at load average 1.45 and
printed the F0-F8 lines, the `(24h)` skipped line, and
`all checks passed (.clif size: 822138 bytes)`.

**New gates, each with a fire-on-fault arm.** Each strings tier adds gates in
two arms, following the standing idiom:

- **The positive arm** on a fixture that must pass, asserting an observable
  that would be absent if the feature did not fire (for `s1`: the emitted cell
  carries header `size = len + 8` and a `malloc` of `24 + len`).
- **The fire-on-fault arm** on an induced fault. The banked constraint is that
  a source-level RC fault self-cancels through arg-inc, so a fault arm uses
  CLIF-level injection or a `sed`-based gate-drop with a match-nonempty
  assertion, the pattern at `check-step.sh:492` (`if cmp -s ... then fail "sed
  matched nothing"`) and `:545`.

**The fixed point.** §6 states the expectation per tier. `s1` must declare
blind or discriminating before implementation.

**CI.** **Derived** from `.github/workflows/ci.yml:17`, which now points at
`talma_p1b/check-step.sh`. The tier implementation PR repoints it to the new
tier's `check-step.sh`, or CI keeps testing P1b. Shared CI runs the correctness
gate; wall-clock timing assertions remain quiet-machine/freeze measurements
with the profiling instruments required by `docs/PERFORMANCE_DISCIPLINE.md`.
**Falsifier:** the workflow file already points at the new tier's script. It is
in scope for the tier and out of scope for this increment.

**The extern-malloc constraint from F3.** Every strings fixture that declares a
`data` form must also declare `(extern "malloc" ((size i64)) ptr)`, or the
compiler segfaults. This is recorded in `docs/AUDITOR_HANDOVER.md:298`; the
constraint is repeated here because it will bite the first fixture written.

---

## 8. Asymptotic analysis

The arc introduces no pass and no runtime feature yet, so the derived claims
below are for the shapes the tiers will build. Each is labelled and carries its
falsifier.

**A1 (derived): construction from a byte slice is O(n) time and O(n) space.**
Premise: the source slice is `n` bytes and construction copies it. Step: one
copy is `n` byte moves, and the cell allocates `24 + n` bytes. Falsifier: a
measured construction at three sizes growing faster than the size.

**A2 (derived): a byte access is O(1) time.** Premise: the cell stores `len` at
a fixed offset. Step: the payload pointer `p` is `base + 16`; the length is
`load.i64 p` and the byte is `load.i8 (p + 8 + i)`. Both offsets are constants,
so the access does not depend on `n`. Space is O(1). Falsifier: a
measured access whose cost varies with the string's length.

**A3 (derived): scalar iteration is O(n) time, O(1) extra space.** Premise:
each iteration consumes one to four bytes and advances by that many. Step: the
sum of the advances is `n`, so the loop runs at most `n` times and each
iteration does a constant number of byte reads. Space is the iterator's
position, one integer. Falsifier: a measured iteration at three lengths growing
faster than the size, or a step that backtracks.

**A4 (derived): validation is O(n) time, O(1) extra space.** Premise: the
decoder of §3 reads each byte at most once and rejects on the first
ill-formed sequence. Step: the validator is A3 plus a status. Falsifier: a
validator whose cost grows faster than `n`, or one that accepts a stream with
an ill-formed sequence anywhere other than a prefix.

**A5 (derived): drop is O(1).** Premise: the cell is one allocation. Step: one
`free` at base, whatever `len` is. The `talmaDecRc` decrement precedes it.
Falsifier: a measured drop whose cost depends on `len`, which would mean the
bytes are not inline.

**A6 (derived): the check adds a constant per access.** Premise: the check is
one compare and one branch. Step: the number of checks is the number of
accesses, so the added cost is linear in the accesses with a constant factor.
Falsifier: a measured throughput drop larger than the check's constant allows,
which would point at a missed optimization rather than the check.

**A7 (hypothesis, for the first tier to test): the representation's total cost
on `bjq`'s string round trip is below shape (a)'s, because it is one allocation
per string instead of two.** Test: measure both shapes on the same JSON corpus
under the interposer (`malloc`/`free` counts) plus wall time. If shape (a) is
smaller on total allocations or faster on the corpus, the hypothesis is
refuted and §4's decision is wrong for that workload.

**A8 (derived): the pre-feature baseline is linear in the input size.** Premise:
`wc_bytes` reads one byte per iteration and does constant work per byte;
`build_fmt` appends a constant number of bytes per record at these sizes and
runs one fold pass over the produced bytes. Step: work is constant per byte or
per record, so time is linear in the input size. **Falsifier:** a measured
median ratio materially above the 10x step ratio within the measured regime.
**Measured (in §9, using medians):** the ratios are 8.65x and 5.15x for a 10x
size step on `wc_bytes`, and 7.24x and 7.58x for a 10x step on `build_fmt`. All
are at or below the 10x step ratio, so the measurements do not show superlinear
growth; they do not by themselves establish linearity (the 5.15x step and the
bimodal `build_fmt` 200000 row limit the precision of that reading). The
smallest Talma `wc_bytes` minimum is 2.3x the instrument floor, and the true
smallest run in the table is Rust at 0.9x the floor, so the 1000000 comparison
is floor-influenced on both sides; the linear claim is qualified for that row.
Ratios below 10x are consistent with fixed overhead or other per-size effects,
which this measurement does not identify without a profile. See §9 and the
committed `RESULTS.md` for the conditions.

---

## 9. The measurement plan and the pre-feature baseline

### 9.1 What the plan requires

`docs/PERFORMANCE_DISCIPLINE.md` requires, for each corpus workload: committed
sources, idiomatic C and Rust peers, the flags for each, an output-equality
check, a quiet machine, best-of-N with N recorded, minimum/median/variance,
resource caps, and three or more input sizes.

### 9.2 What this increment provides

Two of the seven tool-shaped workloads the document lists, the two this arc's
subject directly serves: "Byte or word count over a buffer" and "String
building and formatting". The other five (literal search, directory walk, JSON
parse, expression interpreter, sort and map churn) belong to the tools that
need them and are not this arc's.

Until now no C or Rust peer was committed anywhere in the repository
(`git ls-files` showed only `heaptrack.c` and `rccount.c`), so the existing
benchmark matrix's peer numbers were not reproducible from the tree. This
increment commits the peers for its two workloads.

Layout:

```
talma_benchmarks/strings/
  run.sh                     builds everything, checks equality, times, writes RESULTS.md
  RESULTS.md                 generated
  wc_bytes/{wc.talma,wc.c,wc.rs}
  build_fmt/{build_fmt.talma,build_fmt.c,build_fmt.rs}
```

`run.sh` (1) checks for a process above 5% CPU and exits nonzero before timing
or writing `RESULTS.md` when the machine is busy, (2) builds the P1b compiler
from `talma_p1b/frozen.clif`, (3) measures an empty process with the same instrument to
get the instrument floor, (4) builds each peer at its flags, (5) checks raw
stdout equality across Talma, C -O0, C -O2, and Rust before any timing by
capturing stdout to files and comparing byte-for-byte with `cmp`, (6) times
best-of-9 with `setrlimit(RLIMIT_AS)` at 32 GB and a 60 s per-process time cap
(`RLIMIT_CPU` plus wall-clock timeout), recording minimum, median, and
population variance for each implementation, and (7) writes `RESULTS.md`.

### 9.3 The baseline, measured

Quoted from the committed `talma_benchmarks/strings/RESULTS.md`, which
`talma_benchmarks/strings/run.sh` regenerates against `talma_p1b/frozen.clif`.
Machine: AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Linux
7.3.8-378.current, Solus 4.9 Serenity. C: gcc (Solus) 15.2.1 20260604 at
`-O0` and `-O2`. Rust: rustc 1.93.0 (254b59607 2026-01-19) at `-O`. Best of 9
(`N = 9`). Compile cap 4 GB vmem (`ulimit -v`); run cap 32 GB vmem
(`RLIMIT_AS`); time cap 60 s per process (`RLIMIT_CPU` and wall-clock timeout).
Machine quiet at start (no process above 5% CPU). Instrument floor (an empty C
process, same instrument, best of 9): 0.001589 s.

Times are in seconds; each implementation reports minimum, median, and
population variance (`statistics.pvariance`, dividing by 9) over the 9 runs.
Ratio columns and scaling ratios use the medians, because the minimum is the
fastest observed mode and the `build_fmt` 200000 row is bimodal (visible in its
variance).

| workload | size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| wc_bytes | 1000000 | 0.003582 | 0.003687 | 2.045e-09 | 0.003658 | 0.003699 | 2.098e-09 | 0.001610 | 0.001673 | 3.687e-09 | 0.001479 | 0.001603 | 3.555e-09 | 1.00x | 2.20x | 2.30x |
| wc_bytes | 10000000 | 0.031891 | 0.031905 | 4.577e-09 | 0.031822 | 0.031918 | 4.032e-09 | 0.007721 | 0.007747 | 6.894e-10 | 0.007703 | 0.007834 | 4.636e-09 | 1.00x | 4.12x | 4.07x |
| wc_bytes | 100000000 | 0.164174 | 0.164344 | 4.344e-04 | 0.214160 | 0.214272 | 7.003e-09 | 0.064078 | 0.064260 | 7.180e-09 | 0.064166 | 0.064242 | 1.330e-09 | 0.77x | 2.56x | 2.56x |
| build_fmt | 200000 | 0.007732 | 0.015772 | 1.643e-05 | 0.015828 | 0.015885 | 3.334e-09 | 0.007730 | 0.007786 | 2.717e-09 | 0.007700 | 0.007741 | 2.234e-09 | 0.99x | 2.03x | 2.04x |
| build_fmt | 2000000 | 0.114082 | 0.114241 | 5.360e-09 | 0.114150 | 0.114257 | 3.355e-09 | 0.064083 | 0.064138 | 1.946e-09 | 0.064073 | 0.064168 | 3.668e-09 | 1.00x | 1.78x | 1.78x |
| build_fmt | 20000000 | 0.865217 | 0.865435 | 1.242e-08 | 0.965510 | 0.965655 | 3.838e-09 | 0.665001 | 0.665102 | 9.744e-09 | 0.615056 | 0.615104 | 1.572e-09 | 0.90x | 1.30x | 1.41x |

Output equality held on all six triples before any timing. The script captures
raw stdout for Talma, C -O0, C -O2, and Rust into files and compares them
byte-for-byte with `cmp` (Talma vs each of the three peers); trailing newlines
and every byte are compared.

Scaling, from the committed `RESULTS.md` medians: `wc_bytes` 8.65x and 5.15x per
10x step; `build_fmt` 7.24x and 7.58x per 10x step. All are at or below the 10x
step ratio, so the measurements do not show superlinear growth; they do not by
themselves establish linearity (the 5.15x step and the bimodal `build_fmt`
200000 row limit the precision of that reading). The instrument floor is
0.001589 s. The smallest measured run minimum across all four implementations
is Rust on `wc_bytes` size 1000000 at 0.001479 s, 0.9x the floor; Talma's
smallest minimum is `wc_bytes` size 1000000 at 0.003582 s, 2.3x the floor. Its
1000000->10000000 Talma median ratio is 8.65x for a 10x size step. Because
process start plus run overhead is a material share of the 1000000 row at those
margins (0.9x the floor on the fastest side and 2.3x on Talma's side), the
cross-implementation comparison and the linear claim are qualified for that
row: the ratio below 10x is consistent with a linear term plus fixed overhead,
and the measurement at that size does not separate the two. The derived claim
is from the code shape; its falsifier is a measured median ratio materially
above the 10x step ratio within the measured regime, and ratios below 10x are
consistent with fixed overhead or other per-size effects, which this
measurement does not identify without a profile.

**The read.** By median, Talma is 0.77-1.00x of C-O0 on both workloads, close
to unoptimized C, and 1.30-4.12x of C-O2 and Rust. The largest ratio is
`wc_bytes` at 10^7 (4.12x); no profile of the loops was taken, so the cause of
the per-size variation is not identified here. This is a measurement of the
pre-feature fixtures, not a causal claim about vectorization or conversion.

**What this baseline does not say.** It does not measure a strings type, a
bounds check, or a slice view. The Talma fixtures index with raw byte
arithmetic and no check, so this is a floor below the tier's cost, not a
like-for-like comparison. The tier owes the difference.

### 9.4 What the first tier must add to the plan

The tier's own benchmark extends this corpus with the check and the type in
place. `A6` and `A7` above are its two open claims. The plan's comparison bar
for the phase-2 tools is set when each tool's benchmark is defined (an open
item in the plan), so this arc does not set one.

---

## 10. What this arc does not commit to

- **Grapheme cluster segmentation.** Deferred, option preserved (§3.2).
- **A growable string builder.** The arc's workloads use fixed buffers.
- **In-place reuse of a dying string.** Excluded from transmute, not precluded
  (§4.4).
- **String interpolation as surface.**
- **Any change to `CoreType`.** `String` and `Char` are already declared there
  (F4). The chosen representation is `Prim(String)` using the existing
  `CoreType.String` constructor: `parseTypeIdent` maps the sixth name to
  `(prim (string))`, with no `vt` entry and no ordinal shift, and the emit path
  handles it. `CoreType` itself is untouched.
- **Fixing F1** (the unreachable non-ASCII check). It is a lexer defect in
  `talma_p1b`, and this increment may not edit the compiler.
- **Changing `assembler/`.** F2 is worked around by constructing bytes at
  runtime, not by widening the assembler's input.
- **Locale-sensitive operations**, normalization, or collation.
- **The phase 1 item 2 surface** (modules, standard library, argv). The
  benchmark fixtures take their size from a compile-time constant precisely
  because there is no argv access yet.
- **The P2 checkpoint (`p2-checkpoint-step1`, `207e771`).** Parked and excluded
  from the strings base: it is a 9923-line sketch (37 additions and 2 deletions
  over P1b) with only the Skolem `Type` variant and the `tEq` chokepoint, and
  it has no seed or check-step script. The strings arc bases on P1b frozen.

---

## 11. Open items

1. **F1 is unfixed and unowned.** `errNonAscii` is unreachable (§2.1). The
   strings arc does not need it fixed, because `talma_s1` validates literals at
   compile time and `talma_s3` validates bytes at the boundary instead of
   trusting the lexer. But the lexer's stated behaviour and
   its actual behaviour differ, which is exactly the "conformance carried,
   never tested" shape the R2 audit warned about. It belongs to whichever tier
   next touches the lexer, with §2.1's two measurements as the reproducer.

2. **Poison extent on string cells (§4.3).** Option (p2) recommended; the first
   tier must choose and record. Unverified at this stage: no string cell exists.

3. **String `type_tag` value (§4.2, §4.6).** `String` is `Prim(String)`, so it
   has no `vt` entry and no ordinal shift; a string cell carries `type_tag = 0`
   at header byte 4. No runtime reader consumes `type_tag` today
   (`docs/AUDITOR_HANDOVER.md`). If a later tier adds a dispatcher that needs a
   distinct string tag, it assigns one in the builtin 1-99 range or revisits
   this value; until then 0 is defined and unread.

4. **Whether `bjq` rejects noncharacters.** Deferred to `bjq` (§3.3).

5. **The `Result` interaction with trapping index (§5).** Phase 1 item 3
   revisits it.

6. **Peak RSS is not measured by `RESULTS.md`.** Neither workload holds a large
   live set and neither allocates per record on the Talma side, so the timing
   is the load-bearing number here. A later workload that does allocate per
   record needs an RSS instrument, and the interposer or `getrusage` in a
   wrapper is the candidate.

7. **The repository had no committed C or Rust peers before this increment**
   (§9.2). The five existing workloads in the historical
   `talma_tier23/BENCHMARK_MATRIX.md` still have no committed peers, so those numbers remain unreproducible from
   the tree. Out of scope here; recorded so it is not mistaken for closed.

8. **Gate 24h on shared CI: resolved by the P1b base.** The historical PR #1
   `check` job failed at gate 24h (fib speedup `>= 1.4x`) on a contended shared
   runner: run `50379155339` on `c8ec55a` measured `1.38 child=0.186s
   parent=0.258s`, and run `50379880712` on `fd6dcf0` measured `1.38
   child=0.187s parent=0.258s`. The historical `main` push run `50339072666`
   on the same `talma_tier23/` tree measured `1.74 child=0.079s parent=0.138s`
   and passed. The strings arc now bases on P1b frozen, whose
   `talma_p1b/check-step.sh` already turns gate 24h into an info skip after
   gate 24f's byte-identity check (`parent==child` emit implies identical
   perf), so no wall-clock timing assertion runs in required CI. Shared CI runs
   `talma_p1b/check-step.sh` (correctness gates only); wall-clock timing
   assertions remain quiet-machine and freeze measurements with the profiling
   instruments required by `docs/PERFORMANCE_DISCIPLINE.md`. No threshold or
   profiling requirement changes.

---

## Discipline carried into the tiers

- Every strings tier's freeze bar includes the model corpus of §3 at green.
- Every new cell shape enumerates its readers with file:line before the
  representation claim, in the shape of §4.2, and hunts the recognizer that
  mirrors each synthesizer decision.
- Every RC claim is fired under the interposer, the poison trap, and the
  dec-below-zero trap, with the fault arm shown to fire on an induced fault.
- Every representation tier states whether its feature is eligible on
  self-compile, because the fixed point is blind to types no compiler function
  mentions.
- No performance claim without the command and the conditions.
