# Waist, trusted-boundary, and effect design record

This document records the trusted/raw module boundary, the effect/capability
contract, the audio RT entry bound, the waist typed IR contract, the second
validation backend role, the interim machinery and recognizer inventory, and
the verified float/SIMD extension inputs for the current Talma tree. It is a
design record only. It changes no compiler source, seed, gate, library,
workload, tier row, or tier tag, and it authorizes no implementation.

| item | value |
|---|---|
| baseline commit | `ec54c57c83c45e2da3ac9c621bfa15d3dc5710f0` |
| seed | `current/frozen.clif` 2,501,041 bytes, sha256 `fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3` |
| compiler root source | `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2` |
| design input | `/home/hakim/Projects/talma-trusted-boundary-effect-design-2027-01-01.md`, pinned at `e51451d` |
| ownership record | `docs/OWNERSHIP_ROOT_DROP.md` |
| tracked status | F049 `carried`; F070 `carried`; T-C3 `not met`; F083/F090/F094/F095 open; F096 resolved; F082 deferred; F084 recorded |
| implementation status | Layer 1 stage b1 landed on parent `trusted-boundary-stage-a` in tier `trusted-boundary-stage-b1` (checked pointer-free APIs, migrated safe workloads, fixed `main`/`argv` to resolved `std/args.argIntoBuffer` entry exception, five safe workload roots removed from the temporary allowance leaving 59 module / 572 root entries, raw-build collections include roots and bounded raw-workload CLIF transition allowance); stage a marker parsing, module trust recording, temporary source-level allowance, and raw-form checks remain; no existing module marked trusted and stages b2 through d, trusted-set marking, remaining allowance removal, public-signature rule, and default enforcement flip are not implemented; design decisions unchanged |

Claim labels used in this record follow `docs/OWNERSHIP_ROOT_DROP.md`.
Source-read claims cite `file:line` at baseline `ec54c57c` and come from reading
the named files. Recorded claims come from named earlier records and are not
new measurements.

Derived claims name their premises and arithmetic step. A labeled hypothesis
names its falsifier. No benchmark or timing measurement is made in this
increment.

## 1. Scope, current state, and baseline

### 1.1 Baseline and input differences

The baseline tree is `ec54c57c` and matches the dispatch baseline. Seed and
root-source hashes match the table above. `tests/fixtures/current/multi_compile_driver.talma`
is 4,129 bytes, sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046`,
and includes `(use "cmp/bounds")` at line 17 and `irBoundsInline` at line 56.
`docs/PROFILE_COMPILER_LIFETIME.md` carries the #126 current record; neither
file is edited by this increment.

The input design record is pinned at `e51451d` with seed 2,535,248 bytes
sha256 `c03eb7b5630392590bceab3236c73030d77e4121c14b89f04c5d5f97af1003b1`.
The current baseline is `ec54c57c` with seed 2,501,041 bytes sha256
`fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3`.
The difference is the four merged lifetime tiers #123 through #126, which
released heap and regenerated the seed.

Source-read verification found the input file's safety, effect, API, recognizer,
and Fortran-input facts in this tree. The input file's pinned commit and seed
are superseded by the table above. No input statement contradicted `ec54c57c`
in a way that changes a required decision.

### 1.2 Unenforced safety state

Current source allows raw pointers, pointer arithmetic, raw loads and stores,
`addrOf`, `extern` declarations and calls, `malloc`/`free`, and raw builtins
in every module. Two source-read facts show this. `current/lib/cmp/elab.talma:45`
maps the identifier `ptr` to `(prim (ptr))` with no module condition, and
`current/lib/cmp/typecheck.talma:370-408` gives raw load and store builtins
their `ptr` signatures with no module condition. No `trusted` marker, `unsafe`
keyword, effect label, or capability check exists in `current/`, `stdlib/`,
`collections/`, or `platform/` source.

`DESIGN.md` invariant 6 at baseline lines 137-138 states that raw pointers and
`extern` declarations are confined to the FFI boundary. `docs/TOOL_LANGUAGE_PLAN.md`
at baseline lines 161-162 and `docs/ARCHITECTURE.md` at baseline lines 198-199
repeat that rule. These statements are intent without compiler enforcement.

Safe Talma is an audited source subset and benchmark contract. The bounded
audit covers 10 safe source files, five safe Talma files and five safe Rust
files (`benchmarks/workloads/README.md:75-105`). Safe Rust is compiler-enforced
with `#![forbid(unsafe_code)]` in each safe Rust file and a compile-fail
injection arm. The raw profile remains the compiler diagnostic
(`benchmarks/workloads/README.md:13`).

### 1.3 Public raw API dependencies in current source

Source-read public signatures expose raw pointer types in trusted library
modules. The safe workloads call many of them.

| source | raw signature fact |
|---|---|
| `stdlib/lib/std/args.talma:17` | `argInto ((argc i64) (argv ptr) (index i64) (out ptr) (cap i64)) i64` |
| `collections/lib/std/buffer.talma:12` | `(data Buffer (MkBuffer (len i64) (cap i64) (data ptr)))` |
| `collections/lib/std/buffer.talma:95` | `bufAppendBytes ((b Buffer) (src ptr) (n i64)) Buffer` |
| `collections/lib/std/buffer.talma:148` | `bufToBytes ((b Buffer) (out ptr) (cap i64)) (Result i64 Error)` |
| `collections/lib/std/buffer.talma:157` | `bufCopyRange ((b Buffer) (off i64) (n i64) (out ptr) (cap i64)) (Result i64 Error)` |
| `collections/lib/std/buffer.talma:183` | `bufSetRangeFrom ((dst Buffer) (dpos i64) (src Buffer) (spos i64) (n i64)) i64`, which keeps its overlap guard |
| `collections/lib/std/buffer.talma:201` | `bufRangeEq ((a Buffer) (apos i64) (b Buffer) (bpos i64) (n i64)) i64` |
| `collections/lib/std/fallible.talma:33-243` | raw-typed fallible exports: `argIntoR` :33, `stringToBytesR` :44, `readOnceR` :52, `writeAllR` :62, `openReadR` :72, `openCreateR` :84, `openAppendR` :96, `envGetR` :116 (`Option ptr`), `envGetIntoR` :128, `pathJoinR` :148, `pathNormalizeR` :159, `pathBaseR` :170, `pathDirR` :180, `pathToCStringR` :190, `statPathR` :201, `lstatPathR` :216, `dirOpenR` :231, and `dirNextIntoR` :243 |
| `platform/lib/std/plat/fallible.talma:33-245` | platform mirror of the same raw-typed fallible signatures |
| `stdlib/lib/std/bytes.talma:16` | `stringToBytes ((s String) (out ptr) (cap i64)) i64`; helpers `bytesValidate` :3 and `bytesCopyGo` :10 take `out ptr` |
| `stdlib/lib/std/io.talma:19` | `readOnce ((fd i64) (buf ptr) (cap i64)) i64`; `writeAll` :43 takes `(buf ptr)` |
| `stdlib/lib/std/dir.talma:28` | `dirOpen ((path ptr) (len i64)) i64`; `dirNextInto` :44 takes `(out ptr)` |
| `stdlib/lib/std/path.talma:142` | `pathJoin ((a ptr) (aLen i64) (b ptr) (bLen i64) (out ptr) (cap i64)) i64` |
| `stdlib/lib/std/stat.talma:45` | `statPath ((path ptr) (len i64)) Stat`; `lstatPath` :48 takes `(path ptr)`; `statPathInto` :92 takes `(out ptr)` |
| `stdlib/lib/std/env.talma:34` | `envGet ((name ptr) (nameLen i64)) ptr`; `envGetInto` :47 takes pointer parameters |
| `collections/lib/std/array.talma:6` | `(data Array (MkArray (len i64) (cap i64) (data ptr)))` |

The five safe workloads use `copyOut` over `bufToBytes`, `writeAll` on
`(addrOf outbuf)`, `argInto` on `(addrOf argbuf)`, and `bufAppendBytes` on
`(addrOf ...)`. `dir_walk` also calls `dirNextInto`, `dirOpen`, `pathJoin`, and
`statPath` with `addrOf` buffers. `literal_search` and `json_filter` call
`bufToBytes` and `writeAll`.

Direct raw field constructors appear in all five safe workloads:
`mkBuffer`/`mkBufferData` at `dir_walk:26`, `:101`, `expr_interp:28`,
`json_filter:35`, `:200`, `literal_search:49`, `:71`, `sort_map:29`, and
`mkArray`/`mkArrayData` at `dir_walk:126`, `expr_interp:114-115`,
`json_filter:183`, `literal_search:103`, `sort_map:68`.

### 1.4 Safe workload raw dependencies

All five safe workload files declare `(bytes ...)` literal or scratch buffers.
Across the five workloads, `(addrOf ...)` is called on `argbuf`, `outbuf`,
`pat`, `needleBytes`, and `fragAll`; `pat` and `needleBytes` appear in
`literal_search` only and `fragAll` in `json_filter` only. Source-read examples
are below.

| workload | bytes and local raw helpers | `addrOf` and entry facts |
|---|---|---|
| `dir_walk` | `(bytes argbuf ...)` :14 through `(bytes outbuf ...)` :18; `copyOut ((b Buffer) (out ptr) (cap i64))` :20-23; `main ((argc i32) (argv ptr))` :122 | `addrOf` at :36, :37, :50, :68, :78, :79, :82, :88, :123, :125; `argInto` at :123 |
| `literal_search` | `(bytes argbuf ...)` :12 through `(bytes pat ...)` :15; `appD ((old Buffer) (src ptr) (n i64))` :17-19; `copyOut` :21-24; `parseSize ((argc i32) (argv ptr))` :26; `main` :106 | `addrOf` at :27, :29, :42, :84, :85, :90, :104; `argInto` at :27 |
| `expr_interp` | `(bytes argbuf ...)` :11, `(bytes outbuf ...)` :12; `copyOut` :14-17; `parseSize` :19; `main` :110 | `addrOf` at :20, :22, :35, :36; `argInto` at :20 |
| `json_filter` | `(bytes argbuf ...)` :11 through `(bytes fragAll ...)` :13; `copyOut` :15-18; `parseSize` :20; `main` :196 | `addrOf` at :21, :23, :42, :43, :201; `argInto` at :21 |
| `sort_map` | `(bytes argbuf ...)` :12, `(bytes outbuf ...)` :13; `copyOut` :15-18; `parseSize` :20; `main` :65 | `addrOf` at :21, :23, :39, :40; `argInto` at :21 |

The safe workloads also call raw-typed public APIs through these helpers:
`argInto`, `bufAppendBytes`, `bufToBytes`, `writeAll`, `dirNextInto`, `dirOpen`,
`pathJoin`, and `statPath`. Safe workloads use no `extern`, `malloc`, `free`,
raw loads, or raw stores in their own source.

### 1.5 Relation to ownership and drop record

`docs/OWNERSHIP_ROOT_DROP.md` owns the current ownership graph, shared-handle
rules, release order, cycle handling, trap-path policy, and staged release
plan. Ownership, reference counting, and drop stay orthogonal to effects. An
effect row does not authorize a release, and a release does not change an
effect row. Ownership/RC/drop remains separate from the capability and effect
rules in this record.

## 2. Layer 1: trusted/raw module boundary

### 2.1 Marker syntax and placement

Decision: the module marker is the top-level form `(trusted)` written as the
first form of a module source file, before any `(use ...)`, `(export ...)`,
`(extern ...)`, `(data ...)`, `(bytes ...)`, or `(defn ...)` form. It appears
exactly once. A module with no `(trusted)` form is an ordinary unmarked module.
The form uses the existing s-expression form grammar and adds no new token,
bracket, runtime value, or primitive.

Duplicate markers, a marker after any other top-level form, and a marker in a
nested expression are compile errors with diagnostic `trusted marker must be
the first top-level form and appear once`.

Rejected alternatives: per-expression `unsafe` blocks, and path lists or CLI
flags. A per-expression block certifies one expression at a time and leaves
the module boundary unstated; path and CLI flags live outside source identity
and can be omitted or changed without editing the module.

The compiler modules form one trusted set rather than splitting by FFI boundary
because compiler modules exchange raw handles today across
`current/lib/cmp/*` boundaries, and an unmarked module never imports compiler
internals. Splitting the compiler set would require internal API redesign with
no boundary gain.

Rationale: a module-root marker gives one auditable source fact per module and
matches the module unit the loader and typechecker already use for `use` and
`export`.

Falsifier: a compiler build that accepts `(trusted)` in a non-first position,
accepts duplicate markers, or lets a nested `(trusted)` form authorize raw
operations in an unmarked module fails the compile-fail arms in section 2.5.

### 2.2 Enforcement points and diagnostics

Decision: the loader parses and records the module-root marker as one boolean
trust attribute on the module record, and rejects malformed placement. The
elaborator rejects raw forms at each forbidden construct site in an unmarked
module. The typechecker enforces the public-signature rule on calls, exports,
and data-field visibility. `cmp/emit` is not an enforcement point because it
consumes typed core IR after source markers have been lowered.

Unmarked modules reject these raw forms with one diagnostic per form:

- raw pointer type `ptr` in a parameter, return, local binding, or data field:
  `raw pointer type requires trusted module: ptr in module <name>`;
- pointer arithmetic on `ptr` values;
- raw loads and stores (`loadI8`, `loadI32`, `loadI64`, `loadPtr`, `storeI8`,
  `storeI32`, `storeI64`, `storePtr`): `raw memory operation requires trusted
  module: <op>`;
- `addrOf`: `addrOf requires trusted module`;
- `extern` declarations and calls, including allocator externs: `extern
  declaration requires trusted module: <name>` and `extern call requires
  trusted module: <name>`;
- allocator calls `malloc` and `free`;
- any builtin whose signature takes or returns `ptr`: `raw builtin requires
  trusted module: <name>`.

The allocator set is the extern `malloc`/`free` symbols plus any allocator
builtin added later. The check fails closed: an unknown builtin or an
unreadable type signature that mentions `ptr` is rejected rather than admitted.
The single type-level exception is the fixed program entry signature in section
2.4, whose `argv` binding may flow only to the checked `std/args` entry reader.

Compiler-injected prelude definitions and synthesized data accessors are
trusted generated code. `current/lib/cmp/prelude.talma` injects runtime and
string support into a program, and `current/lib/cmp/data.talma` synthesizes
data constructors and accessors. Those generated definitions carry the trusted
attribute in the Term IR and are exempt from the unmarked-source check. User
forms in an unmarked module stay checked, and no user form can reference a
generated raw binding through an unmarked signature.

Rationale: the loader owns module parsing, the elaborator owns surface-form
admission, and the typechecker owns cross-module visibility. Each forbidden
form has one failing stage and one message.

Falsifier: a forbidden form in an unmarked module that compiles, or a checked
signature that admits a raw-typed export into an unmarked module, fails the
compile-fail arms.

### 2.3 Trusted module set and declaration

Decision: the trusted set is the marked source files in these roots: compiler
root `current/src/compiler.talma` plus all 19 modules under
`current/lib/cmp/*.talma`; library internals `stdlib/lib/std/*.talma` (10 files)
and `collections/lib/std/*.talma` (12 files); and platform roots
`platform/lib/**`, including `platform/lib/std/plat/*.talma` (5 files) and both
target roots `platform/lib/targets/linux-glibc-x86_64/` and
`platform/lib/targets/linux-glibc-aarch64/` (one `std/os.talma` each).

Each file is declared trusted by its own first-form `(trusted)` marker; there
is no separate list, flag, or directory convention. Raw benchmark workloads and
raw fixtures that use raw operations carry `(trusted)` as explicit raw modules.
Safe workloads carry no marker.

Rejected alternative: an implicit directory rule that trusts every file under
`current/lib/cmp`. An explicit marker survives file moves and shows trust at
the source site.

Falsifier: a file in a named root that uses raw operations without a marker,
or a trusted marker accepted outside the listed roots, fails the marker audit
arm.

### 2.4 Public-signature rule and migration decisions

Decision: a public signature of a trusted module is an exported `defn`
signature, an exported data type field, or an exported type alias visible to
another module. No public signature of a trusted module exposes a `ptr` type
to an unmarked module, directly or through a data field, except the single
entry-boundary reader `argIntoBuffer` described below. Raw-typed exports and
data constructors or accessors whose type contains `ptr` are trusted-only; an
unmarked call or reference fails with diagnostic
`raw signature is trusted-only: <name>`.

Entry boundary exception: the compiler fixes the program entry form
`main ((argc i32) (argv ptr)) i32` (or `main () i32`) at
`current/lib/cmp/bytes.talma:968`. An unmarked module may declare `main` in
that fixed form. Its `argv` binding is an entry boundary value and may flow
only into the checked `std/args` entry reader `argIntoBuffer`, whose only raw
type is that entry `argv ptr`. All other public exports stay pointer-free.

This is the single named exception; it exists because the process entry
receives `argv` from the OS with no runtime layer, and replacing the entry
type would need a language or runtime change outside the trusted base. The
ordinary `main` entry bound and scoped `argv` witness are fixed in section 4.2;
no unmarked module gains a general `raw` witness.

`argInto` at `stdlib/lib/std/args.talma:17` becomes trusted-only. Its checked
replacement `argIntoBuffer` takes `(argc i64) (argv ptr) (index i64) (b Buffer) (cap i64)`
and returns `(Result i64 Error)`; it validates `cap` against the Buffer
capacity, writes bytes into the existing Buffer allocation without an `out ptr`
or `addrOf`, and exposes no raw output type. `parseSize` in safe workloads is
removed; the entry captures the argument into a checked Buffer and parses it
with `numParseI64Trap`.

`bufAppendBytes` at `collections/lib/std/buffer.talma:95` becomes
trusted-only. Static literals migrate to `String` or `StringView` values with
existing `bufAppendString` and a checked `bufAppendView (b Buffer) (v StringView) -> Buffer`.
Buffer sources use checked `bufAppendBuffer (b Buffer) (src Buffer) (off i64) (n i64) -> Buffer`
with a range guard. `appD` in `literal_search` is removed in favor of the
checked append API.

`bufToBytes` at `collections/lib/std/buffer.talma:148` and `bufCopyRange` at
`collections/lib/std/buffer.talma:157` become trusted-only. Safe output migrates
to checked `bufWriteAll (fd i64) (b Buffer) (off i64) (n i64) -> (Result i64 Error)`
in `std/io`, which guards the Buffer range before writing, and to checked
`bufToBuffer`/`bufToStringView` returns for in-memory copies. `copyOut` in all
five safe workloads and `writeAll` on `addrOf outbuf` are removed.

Every raw-typed export in `collections/lib/std/fallible.talma:33-243` and its
`platform/lib/std/plat/fallible.talma` mirror becomes trusted-only. Pointer-free
fallible replacements accept and return `Buffer`, `String`, `StringView`,
`Array`, and `Result`/`Option` over those types, with no `ptr` payload. The
same rule covers raw exports in `std/args`, `std/bytes`, `std/io`, `std/dir`,
`std/path`, `std/stat`, and `std/env` listed in section 1.3.

Internal raw exports in `stdlib/lib/std/dirraw.talma` (`dirOpenRaw` :68,
`dirNextIntoRaw` :94, `dirCloseRaw` :130, export list :1) and in
`platform/lib/std/plat/dir.talma` (`dirOpen` :29, `dirNextInto` :46),
`env.talma` (`envGet` :26, `envGetInto` :40), `io.talma` (`readOnce` :12,
`writeAll` :36, `openRead` :71, `openCreate` :74, `openAppend` :77), and
`stat.talma` (`statPath` :37, `lstatPath` :40) are trusted-only internal
exports under the same rule. Safe workloads do not call these directly; the
checked public wrappers are their only unmarked callers.

`Buffer`'s `(data ptr)` field at `collections/lib/std/buffer.talma:12` and
`Array`'s `(data ptr)` field at `collections/lib/std/array.talma:6` are part of
their data type signatures. Their raw field constructors and accessors
(`mkBuffer`, `mkBufferData`, `mkArray`, `mkArrayData`) become trusted-only.
Unmarked modules use abstract `Buffer` and `Array` values through checked
operations.

Safe workloads replace `mkBuffer`/`mkBufferData` with a checked constructor
that sets length only with initialized or zero-filled storage, and replace
`mkArray`/`mkArrayData` with checked `arrNew` plus checked fill.

`(bytes ...)` plus `addrOf` does not remain in unmarked modules. Immutable
literal data migrates to `String`/`StringView` literals and checked APIs; scratch
buffers migrate to `Buffer`/`Array` values. `addrOf` is rejected in unmarked
modules. The checked literal/view API and the checked stdlib APIs land before
the enforcement flip, so no safe workload needs a marker or an `addrOf` call
at the flip.

Raw-typed exports inside the trusted set: a trusted module may call another
trusted module's raw-typed exports. Raw handles do not cross into unmarked
modules through signatures, fields, or return values.

Rationale: the checked replacements accept and return existing checked types
(`Buffer`, `String`, `StringView`, `Array`, `Result`, `Option`) and use the
existing `ptr` entry boundary, so they need no new primitive, intrinsic, or
runtime type. The migration is bounded to the named APIs and the five safe
workloads.

Falsifier: an unmarked module that calls a raw-typed export, reads a raw data
field, or uses `addrOf` compiles; or a checked replacement signature contains
`ptr` outside the fixed entry `main`/`argIntoBuffer` pair.

### 2.5 Compile-fail, positive, and fire-on-fault arms

Each compile-fail arm is a fixture with no `(trusted)` form that the child
compiler rejects with the named diagnostic. The arms cover raw pointer types,
pointer arithmetic, raw loads, raw stores, `addrOf`, `extern` declarations,
`extern` calls, allocator calls, and raw builtins that take or return `ptr`.
The positive arm is a `(trusted)` module using raw operations that compiles,
assembles, runs, and matches expected output. The safe-workload arm compiles a
safe workload with no marker and no raw operations.

The fire-on-fault arms mutate the compiler: one removes the unmarked-module
rejection, one weakens the public-signature check, one accepts the marker in a
non-first position, and one admits a raw builtin without the trusted attribute.
Each mutant must be rejected by the corresponding compile-fail or marker arm. A
source grep or regex audit over modules is advisory and is not a substitute for
the compiler check.

## 3. Layer 1 bootstrap staging

### 3.1 Ordered stages

The human bootstrap decision gate is required before any compiler source or
seed change in this plan. Each stage that changes compiler source or seed is
its own tier and preserves `clif_A == clif_B == clif_C == current/frozen.clif`
under the fixed-point protocol plus the seven-row engine gate (`delta * 1000 <= parent`
per row, +0.10% allowance) with the new seed.

| stage | change | acceptance evidence | fire-on-fault evidence |
|---|---|---|---|
| a | compiler accepts `(trusted)` marker, records module trust, and runs the raw-form check with a temporary migration allowance list for existing unmarked modules; no trusted module is marked yet | marker parsing positive fixture; existing compiler source compiles unchanged through the allowance; fixed point and seven engine rows hold | a module outside the allowance with a raw form is rejected; a malformed or duplicated marker is rejected |
| b | mark the trusted set from section 2.3; add checked pointer-free stdlib/collections APIs from section 2.4 and migrate the five safe workloads off `addrOf`, `ptr`, and raw field constructors; mark raw workloads and raw fixtures trusted; shrink the migration allowance to empty | every trusted module has a first-form `(trusted)`; safe workloads compile with no marker and no raw forms; raw workloads compile with `(trusted)`; `bash benchmarks/workloads/run.sh --check` reports raw and safe outputs byte-equal at all three sizes for all five workloads (and against the parent tree when safe workload sources change); fixed point and seven engine rows hold | a safe workload with a re-added raw form fails the compile-fail arm; a raw workload without the marker fails; a safe workload output mismatch fails parity |
| c | flip the default so unmarked modules reject raw operations | safe workloads compile without a marker; marked raw modules compile; the compile-fail suite from section 2.5 passes; `bash benchmarks/workloads/run.sh --check` reports raw and safe outputs byte-equal at all three sizes for all five workloads; fixed point and seven engine rows hold | compiler mutants that remove or weaken the check are rejected by compile-fail arms; a safe workload output mismatch fails parity |
| d | freeze `clif_A == clif_B == clif_C == current/frozen.clif` under the fixed-point protocol and seven-row engine gate with the new seed | fixed-point hashes equal the new seed; seven engine rows within allowance; `bash benchmarks/workloads/run.sh --check` reports raw and safe outputs byte-equal at all three sizes for all five workloads; safe-workload compilation; all gate arms pass | any fixed-point, allowance, parity, or safe-workload failure stops the stage |

Rationale: stage (a) separates syntax and checker landing from source marking;
stage (b) lets the checked API migration land while raw use is still allowed;
stage (c) makes the rule default; stage (d) fixes the seed under the recorded
protocol. Since stage (b) changes safe workload sources, it follows the
existing workload parity check (`bash benchmarks/workloads/run.sh --check`
with raw and safe outputs byte-equal at all three sizes), not only
compilation; stage (c) repeats that parity check after the enforcement flip.

Rollback and STOP condition: if fixed point fails, any engine row exceeds the
allowed delta without a declared bounded allowance, output parity fails, or a
safe workload fails to compile without a marker, stop the stage, do not flip
the default, and report the first failing row or fixture. No partial enforcement
flip is accepted.

Falsifier: a stage that changes compiler source or seed without the human
bootstrap decision, or a stage that declares enforcement before stage (c),
fails this record's test condition.

## 4. Layer 2: effect and capability contract

### 4.1 Closed atom set and atom classes

Decision: the closed atom set is `raw` (alias `ffi`), `io`, `alloc`, `block`,
`pure`, `trap`, `read`, and `write`. Canonical rows use `raw`; `ffi` is accepted
as a surface spelling at the extern boundary and normalizes to `raw`.

Capability-authorized atoms are `raw`/`ffi`, `io`, `alloc`, and `block`.
Computation atoms are `pure`, `trap`, `read`, and `write`. A row is `pure`
only when it is exactly `{pure}`. `pure` excludes `trap`, `read`, `write`,
`alloc`, `io`, `block`, and `raw`. Any composition that adds a non-pure atom
drops `pure` and keeps the non-pure atoms.

Rejected alternative: an open effect set with user-defined atom creation.
Closed atoms let the checker decide subsumption without an external effect
declaration mechanism.

Rationale: the eight atoms cover raw memory and FFI access, IO, allocation,
blocking, traps, reads, and writes, with one pure marker for effect-free
computation.

Falsifier: a term or summary that contains an atom outside the eight, or a row
marked `pure` that also contains a non-pure atom, fails the row normalizer.

### 4.2 Capability witnesses and authorization

Decision: a capability witness is a static compile-time authorization recorded
in the module summary and the canonical `TypeTable`. It has no runtime value,
no runtime check, and no runtime token. The `(trusted)` module marker grants
the module witnesses for `raw`, `io`, `alloc`, and `block`.

An unmarked module receives no capability witness for source operations, so a
raw pointer type, raw operation, `addrOf`, `extern`, allocator call, or
io/alloc/block operation in its source is rejected at elaboration/typecheck.
This is the concrete Layer 1 enforcement for raw operations, io, allocation,
and blocking.

Unmarked callers and trusted wrappers: an unmarked module may call a
pointer-free exported wrapper of a trusted module. The wrapper's implementation
runs under the callee module's witness, so the caller needs no source-operation
witness for the callee's implementation operations.

The call's effect row is the callee summary, including capability atoms such as
`raw`, `alloc`, or `io`, and it propagates into the caller summary for pass
soundness. The call requires a pointer-free public signature; the only
raw-typed export callable from an unmarked module remains the fixed entry reader
`argIntoBuffer` in section 2.4.

Entry boundaries: every entry point has an explicit entry-bound record in the
canonical `TypeTable`, separate from module witnesses. The entry bound checks
the entry's transitive effect row against the declared bound. Entry witnesses
and bounds are static compile-time records and require no runtime mechanism,
so the no-runtime rule in `docs/OWNERSHIP_ROOT_DROP.md` holds.

| entry record | module source-operation witness | entry-bound witness | effect bound |
|---|---|---|---|
| ordinary `main` in an unmarked module | none | scoped `raw` for the fixed `argv` argument of `argIntoBuffer` only | `{trap, read, write, alloc, io, raw}`; `block` excluded |
| audio RT entry (section 5.1) | none if in an unmarked module | none | `{trap, read, write}`; `alloc`, `io`, `block`, `raw` excluded |

Entry bounds are canonical non-pure closed rows; `pure` is not a member. A
`{pure}` entry row satisfies either bound by the `{pure} <= r` subsumption rule.

Ordinary `main` entry: the `alloc`, `io`, and `raw` atoms are admitted at the
ordinary-entry bound because checked library wrappers perform allocation, IO,
and raw memory access on the caller's behalf and `argIntoBuffer` reads the
entry `argv`. The entry record grants no general `raw` witness, no `block`
witness, and no source-operation witness to the unmarked module. An unmarked
safe workload therefore compiles with no marker, calls pointer-free wrappers,
and cannot contain raw source forms.

`argIntoBuffer` public summary: its summary row is `{raw, read, write}` (plus
`trap` if a guard path is added). Its exported signature carries the fixed
entry `argv ptr` parameter and pointer-free `Buffer` parameters. The `raw`
atom in that summary is an effect label authorized at the ordinary-entry bound
and by the scoped entry `argv` witness; it does not make raw source forms or
other raw-typed exports visible to unmarked modules.

An entry whose transitive row contains an atom outside its bound or lacks a
required witness is rejected. For example, the audio RT entry receives no
`alloc`, `io`, `block`, or `raw` bound and rejects a transitive row containing
any of those atoms. Capability witnesses authorize an atom at module
implementation sites and entry boundaries; entry bounds restrict which atoms
may appear in an entry's transitive effect row.

Rejected alternative: runtime capability tokens or handler values. Talma has no
runtime and no handler machinery; runtime tokens would add a runtime mechanism
outside the trusted base.

Rationale: static witnesses give compile-time authorization with no runtime
cost or ABI change, and the entry record reuses the same module summary
machinery.

Falsifier: a module source operation or entry uses `raw`, `io`, `alloc`, or
`block` outside its witness and bound and compiles, or a runtime artifact is
required to check a witness or entry bound.

### 4.3 Canonical closed row algebra

Decision: a canonical closed row is either `top` or a normalized finite set of
atoms from the closed set. Bottom is `{pure}`. Top is `top`, the unknown or
unanalyzed effect. Union, subsumption, equality, and canonical
representation are fixed as follows.

| operation | rule |
|---|---|
| bottom | `{pure}` |
| top | `top`, subsumes every row; `top` is subsumed only by `top` |
| union | `top ∪ r = r ∪ top = top`; `{pure} ∪ r = r`; two non-pure rows union to their normalized set union (a row set is non-empty or normalized to `{pure}` when empty) |
| subsumption | `r <= top` for every row; `top <= r` only when `r = top`; `{pure} <= r` for every row; `R <= {pure}` only when `R = {pure}`; otherwise `R1 <= R2` iff each atom of `R1` is in `R2` |
| equality | `top` equals only `top`; `{pure}` equals only `{pure}`; sets equal by atom identity |
| canonical form | sorted unique atom identifiers in a row list, with an extension-tail field held empty in closed mode |

The representation is a sorted row list, not a fixed bitmask. The extension-tail
field stays empty in closed mode so a later row extension can add a row variable
or tail without changing atom identifiers or the closed-row operations. Closed
mode has no row variables, no row extension, no handlers, and no user-defined
effects.

Rejected alternative: a packed integer bitmask. A bitmask forecloses atom
addition and row extension without a representation change and hides the
canonical order.

Rationale: a sorted list gives exact equality, subsumption, and union with a
visible extension point and no committed width limit.

Falsifier: a row with duplicate atoms, unsorted atoms, `pure` mixed with a
non-pure atom, or a non-empty extension tail in closed mode fails the row
validator.

### 4.4 Module summaries and core-IR effect labels

Decision: each module summary records the module witness set, each exported
function's effect row, and the public signature visibility from section 2.4.
A function summary row is the normalized union of its body's direct atoms and
the summary rows of its callees. Recursive call cycles use a monotone fixpoint;
an unresolved cycle or unknown callee keeps `top`. A pass uses a callee row of
`top` as unknown and does not claim purity or trap-freedom for it.

Each typed core-IR term and call carries an internal effect label row. Labels
cover purity, traps, memory reads and writes, allocation, and IO so passes can
reason from labels instead of structural guesses. These labels replace the
structural purity heuristics in `current/lib/cmp/bounds.talma`: `irbIsPureArith`
at :256, `irbIsLoad` at :244, `irbIsStore` at :250, `irbIsPureFieldAccessor`
at :424, `irbBodyIsChecked` at :2512, and related shape predicates
`irbIsPureAccessorCall` at :814, `irbCondAllPure` at :830, and
`irbTermInvalidating` at :859.

The existing bulk extern symbol predicates `irbIsBulkExternSymbol` at :2377 and
`irbTermExternOk` at :2396 are likewise replaced by extern callee effect
labels.

Fail-closed rule: an unknown label, a `top` label where a pass needs a bounded
row, or a mismatch between a term label and its callee summary is a compiler
diagnostic. A transformation that needs the row is not applied, and a summary
mismatch stops compilation rather than assuming the missing atom absent.

Rationale: one row per summary and one label per core-IR node let a pass keep
soundness when a call, store, or trap appears in a position a shape matcher
would miss.

Falsifier: a pass drops or reorders a trap, load, store, call, or allocation
while its label row is `top`, unknown, or mismatched; or a summary mismatch
compiles silently.

### 4.5 Open forks and taxonomy

Two forks stay open as recorded by the goal. The record fixes the default for
the first implementation while each fork is open.

| fork | options | default while open | decision condition or trigger | falsifier that reopens it |
|---|---|---|---|---|
| higher-order effect polymorphism | conservative top effect for calls through function-typed values; one callback-effect parameter on function types; full Fungal-style rows | conservative `top` effect for an indirect call or a higher-order function parameter whose callee set is unknown; direct calls use callee summaries | a named consumer where `top` blocks a needed purity proof or entry bound and the callee set is closed, with one callback-effect parameter sufficient; full rows wait for a named consumer needing multi-parameter row propagation | an entry bound or purity proof fails only because a closed callback set stays at `top`, while one callback-effect parameter discharges it; or a consumer needs row-polymorphic reuse beyond one parameter |
| handlers or user-defined effects | deploy handlers or user-defined effect atoms; defer until a named consumer | defer; closed atom set, no handlers, no user-defined effects | a named tool or consumer requires recoverable effect handling or a new effect atom with a recorded tool requirement | a named consumer cannot be expressed with the closed atoms and direct row tracking |

Eru and Fungal are design references, not imports. Eru is a monadic effect
system; Fungal has effect rows. Talma's direct-style, deterministic,
no-runtime design fits latent capability effects and rows on function types
rather than a monadic surface. Decision: use function-type effect rows and
module summaries, with no monadic bind/return surface, no runtime handlers, and
no handler values. Surface effect annotations stay off until a named consumer
needs them; module summaries and entry points come first.

Rejected alternative: a monadic surface for the first implementation. It adds a
surface form and sequencing layer with no named consumer and conflicts with
the direct-style source.

Falsifier: a named consumer that requires surface effect syntax or a monadic
surface before module summaries and entry bounds exist; or a handler
requirement with a named consumer.

## 5. Layer 3: audio RT entry bounds

### 5.1 Entry bound

Decision: the future audio RT probe entry has the capability and effect bound
`{trap, read, write}` as a canonical non-pure closed row; `pure` is not a bound
member and a `{pure}` entry row satisfies the bound by the `{pure} <= r`
subsumption rule. Atoms `alloc`, `io`, and `block` are excluded. `raw` is
excluded. `trap` is allowed under the fixed trap-path policy: a trap
is a noreturn process exit at exit 136 or exit 137, no owned-token drop is
required on a trap path, and tokens live at halt are not a leak. A later
requirement for a trap-free inner loop can tighten the bound to exclude `trap`
without changing the policy.

The bound is checked at the entry point and through callees by computing the
entry's transitive effect row from callee summaries and requiring `entry_row <= bound`.
The bound is part of the entry capability/effect record in the canonical
`TypeTable`. It is not a function-specific annotation at call sites and adds no
name-based compiler special case.

Rejected alternative: a per-function annotation on the probe entry only. A
local annotation does not constrain callees and can be added after the fact.

Rationale: real-time audio work cannot allocate, perform blocking IO, or block;
the fixed noreturn trap policy keeps a fatal trap path without cleanup code.

Falsifier: a callee reachable from the entry has `alloc`, `io`, `block`, or
`raw` in its summary, or the entry row is `top`, and the checker accepts the
entry.

### 5.2 Start trigger

The probe starts only after the goal's pre-extension readiness condition holds:
the residual safe Talma vs safe Rust gaps are closed or bounded; F049/F070 debt
is bounded and T-C3 steady state is reached from the refreshed
`docs/PROFILE_COMPILER_LIFETIME.md`; this record defines the typed contract,
trusted boundary, effect atoms, and row extension points; every interim item
has a named replacement or removal tier; and the audio RT probe's float/SIMD
semantics and entry bound are written down.

The named audio RT consumer with those semantics starts the float/SIMD work. No
float/SIMD or effect implementation starts earlier.

## 6. Waist typed IR contract

### 6.1 Core contract decisions

Decision: the typed waist core IR fixes these construct contracts.

| contract area | rule |
|---|---|
| explicit widths | every scalar type carries an explicit width and signedness (`i8`, `i32`, `i64`, and explicit pointer width on the two supported targets); no implicit widening in waist operations |
| memory operations | each load and store names its access width and a checked or raw access kind; checked operations carry a bounds contract or guard, raw operations carry the `raw` atom and are admitted only in trusted modules |
| calls and tail calls | each call and tail call carries call convention (`Tail`, `SystemV`, or indirect closure convention), callee signature, explicit argument widths, and the callee summary row; indirect calls carry the callee type row or `top` under the open higher-order fork |
| noreturn traps | exit 136 and exit 137 are explicit noreturn terms with their trap code, `trap` atom, no continuation, and preserved store and evaluation order; no drop or cleanup is inserted on a trap path |
| ADT and closure layout | ADT tags, fields, field widths, offsets, and alignment are explicit layout data; closure environment and capture fields are explicit fields with offsets; no hidden layout in `cmp/emit`; the canonical `TypeTable` supplies layout to emit |
| fail-closed errors | an unsupported construct, missing layout entry, width mismatch, unknown or mismatched effect, or raw operation in an unmarked module is a typed compile error; compilation stops and no fallback ad-hoc emit path is used |
| canonical `TypeTable` | one canonical `TypeTable` holds types, layouts, and effect metadata (module summaries, term labels, entry bounds); `cmp/emit` and any second backend read it; the existing variant table `vt` and `Type`/`CoreType`/`CallConv` declarations (`current/lib/cmp/types.talma:219-260`) become inputs to that table during extraction |
| `cmp/emit` role | `cmp/emit` lowers explicit typed core IR to CLIF through the `TypeTable`; it lowers explicit vector CLIF from waist operations and does not auto-vectorize; recognizers are removed one at a time into waist operations plus this lowering |

Rejected alternatives: leaving layout and width inference inside `cmp/emit`,
and keeping structural recognizers as the extension path. Both scatter new
construct handling across elaborator, RC, and emit instead of one typed
contract.

Falsifier: the first extension after the waist (a float scalar or a SIMD lane
operation) needs a new branch in elaborator, RC, or `cmp/emit` outside the
waist contract and one lowering, or a second backend needs edits above the
waist; either result means the contract is incomplete.

### 6.2 Ownership and drop relation

The general destination stays the typed core-IR ownership/borrow analysis
between elaboration and RC/drop insertion above `cmp/emit`, as recorded in
`docs/ARCHITECTURE.md` and `docs/OWNERSHIP_ROOT_DROP.md`. Source-level releases
described in `docs/OWNERSHIP_ROOT_DROP.md` remain interim mechanisms on that
path. Ownership, reference counting, and drop stay orthogonal to effect rows:
the waist effect label is not an ownership token, and the waist ownership pass
is not an effect handler.

Decision: the typed waist ownership/borrow analysis is the single home for
ownership, borrow, and bulk-operation rules, and `cmp/emit` consumes its
result. The stage that adds a new primitive or intrinsic also adds its
ownership and layout contract to the waist.

Falsifier: an ownership or drop rule is added as a new per-call-site branch in
`cmp/emit` or `cmp/rc` outside the waist ownership pass while the waist is in
place.

## 7. Second validation backend

### 7.1 Role and scope

Decision: the second validation backend is an independent contract checker on
the typed waist IR, the canonical `TypeTable`, and the `cmp/emit` lowering
table. It is a one-time contract-completeness check, not a continuous gate
replacement and not a proof claim. It is implemented separately from
`cmp/emit` and reads a serialized waist IR plus the `TypeTable`.

Its scope covers every waist construct family in section 6.1: explicit widths;
checked and raw memory operations with widths; calls and tail calls with
conventions and effect summaries; noreturn traps and ordering; ADT and closure
layouts with explicit fields, tags, and offsets; the effect row algebra and
fail-closed errors.

It checks that each construct has a declared type, layout, effect row, and
lowering to CLIF, and that each `cmp/emit` branch covers the declared construct
or fails closed with a diagnostic. It must reject an unsupported construct, a
missing layout entry, an effect mismatch, or a raw operation in an unmarked
module instead of defaulting.

Rejected alternative: a full second code generator maintained as a continuous
gate. That duplicates backend maintenance and competes with the behavioral
gate and fixed-point protocol.

Rationale: the waist's value is a complete extension contract; one independent
coverage check finds missing declarations and silent defaults without claiming
semantic proof.

Falsifier: a waist construct without a declared layout, effect, or lowering;
a `cmp/emit` branch that accepts an unsupported construct, layout, or effect
mismatch silently; or a disagreement between the checker and `cmp/emit` on the
fixture CLIF.

### 7.2 Acceptance evidence and gate relation

Expected acceptance evidence is one recorded run over a fixture corpus that
exercises every waist construct family and every fail-closed error class, with
a coverage table of waist construct to emitted CLIF or diagnostic, zero
unimplemented or silently defaulted rows, and the exact command and fixture
revision.

The checker does not replace the behavioral gate, output parity, the
fixed-point protocol, or the seven-row engine gate because it checks contract
completeness, not compiled program behavior, determinism, or performance. A
pass of the checker is not a correctness proof of Talma, `cmp/emit`, or the
generated binaries.

Falsifier: a claimed complete coverage table with an unexercised construct
family, or a checker pass on a tree where a behavioral, fixed-point, parity, or
engine row fails.

## 8. Interim machinery and recognizer inventory

### 8.1 Recognizer inventory

Source-read facts from `current/lib/cmp/emit.talma` at `ec54c57c` follow. Each
row names the recognizer, its source functions and lines, the shape it
recognizes, its current effect, its interim status, and its one-at-a-time
removal tier and destination.

| recognizer | source functions and lines | recognized workload or CLIF shape | current effect | interim status | removal tier and destination |
|---|---|---|---|---|---|
| K44 fill loop | `current/lib/cmp/emit.talma:3472-3963`; detection `k44MulInfo` :3539, `k44AddInfo` :3559, `k44MaskedInfo` :3579, `k44CondOk` :3631, `k44StoreOk` :3640, `k44TailOk` :3650, `k44FillLoopInfo` :3670; rewrite `k44RewriteBody` :3722, `k44RewriteTail` :3745; emit `k44EmitFillLoop` :3937, scalar `k44EmitFillLoopScalar` :3946 | T22 byte-fill tail loop `storeI8 (iand (iadd (imul i C) K) 255)` with self tail call; workload shape `tw3-static-app` | changes emitted CLIF codegen only; no language or runtime semantics change | active recognizer | `waist-remove-k44`; destination waist loop or bulk-fill operation with general lowering |
| vector fill | `current/lib/cmp/emit.talma:3789-3963`; `k44VecEligible` :3828, `k44EmitVecLanes` :3857, `k44EmitVecBroadcast` :3874, `k44WriteVecHeader` :3892, `k44EmitFillLoopVec32` :3963 | canonical three-parameter K44 loop emitting two explicit `i8x16` lane stores per 32 bytes; `tw3-static-app` shape, not `literal_search` | emits explicit vector CLIF stores | active recognizer, removed with K44 | `waist-remove-k44`; explicit vector CLIF lowered from a waist bulk-fill operation |
| K46 append unroll | `current/lib/cmp/emit.talma:4030-4302`; detection `k46LoadI8VarInfo` :4095, `k46CondVarZero` :4106, `k46TailOk` :4157, `k46AppendIfInfo` :4174, `k46AppendStoreInfo` :4189, `k46AppendLoopInfo` :4216; emit `k46EmitAppendLoop` :4302 | `appStr`-shaped NUL-terminated byte-copy tail loop `(p ptr) (at i64) (s ptr)`; 16 sequential byte lanes with interleaved load, zero test, and store preserving alias order | changes emitted CLIF codegen only | active recognizer | `waist-remove-k46`; destination waist bulk-copy or loop lowering |
| K47 length-guarded literal compare | `current/lib/cmp/emit.talma:1366-1543` (`k47lPairLimitKind` :1382, `k47lTailOk` :1402, `k47lGuardOk` :1445, `k47lBodyOk` :1513, `staticGuardedHelperOk` :1526, `staticGuardedCallSpec` :1543) and :4323-4686 (`k47mIsLitOne` :4371, `k47mIsLit255` :4381, `k47mLoadI8Addr` :4432, `k47mTailOk` :4531, `k47mExpectLoopInfo` :4605, `k47mEmitExpectLoop` :4686) | `jExpect`-shaped NUL-terminated literal-match loop and length-guarded static-literal compare helper; `tw3-static-expect` shape | changes emitted CLIF codegen only | active recognizer | `waist-remove-k47`; destination waist bulk-compare and literal-compare contract |
| static-bytes/static-app | `current/lib/cmp/emit.talma:1222-1361` (`tw3AppMarker` :1227, `tw3ExpectMarker` :1228, `staticNameKind` :1242, `staticCallKind` :1255, `staticAddrCount` :1302, `staticAddrData` :1344), `staticCallSpec` :1883, `staticAppConstGo` :1922, `staticAppConstPacked` :1963, `staticEmitApp` :1978, `staticEmitSpecialized` :2203 | T-W3 `tw3-static-app` static bytes referenced only at one call site; constants emitted inline at the call | changes emitted CLIF codegen only | active recognizer | `waist-remove-static`; destination waist static-data representation and general literal or bulk lowering |
| range-check/ule | `current/lib/cmp/emit.talma:2473-2555` (`rangeCheckUleName` :2473, `rangeCheckTarget` :2480, `rangeCmpInfo` :2488, `rangeCheckInfo` :2513, `emitRangeCheck` :2546) | `(iand (icmpGe x a) (icmpLe x b))` rewritten to `(x-a) ule (b-a)`; `rangeCheckTarget` at :2480 matches function names `jNumGo` and `jHex4` via `staticSuffix`; `json_filter` parser range checks | changes emitted CLIF codegen only; result and trap semantics preserved by source-read contract | active recognizer, including function-name target | `waist-remove-range-check`; destination general waist checked-range lowering with no name target |
| masked byte load | `current/lib/cmp/emit.talma:2440-2477` (`maskedByteLoadBase` :2440, `loadI8BaseTerm` :2458, `emitMaskedByteLoad` :2468) | `(iand (loadI8 p) 255)` rewritten to explicit `uload8` | changes emitted CLIF codegen only | active recognizer | `waist-remove-masked-load`; destination explicit width-aware checked memory load in waist IR |
| K49 digit conversion (`K49d`, `K49r`) | `current/lib/cmp/emit.talma:4715-5211`; `K49d` `k49dIsVarNamed` :4746, `k49dDivRem10` :4806, `k49dTailOk` :4854, `k49dDigitLoopInfo` :4897, `k49dEmitDigitLoop` :4945; `K49r` `k49rLoadI8Addr` :5006, `k49rTailOk` :5078, `k49rRevLoopInfo` :5175, `k49rEmitRevLoop` :5211 | `digGo` base-10 digit-extraction loop unrolled by 8 lanes and `revRange` in-place byte-swap loop unrolled by 8 lanes; `json_filter` `appNum` shape | changes emitted CLIF codegen only | active recognizers | `waist-remove-k49d` and `waist-remove-k49r`; destination waist digit or reverse loop lowering and the `std/num` numeric contract |
| K49a fused `appNum` (digit-fuse) | `current/lib/cmp/emit.talma:5232-5690`; `k49aFindDefn` :5249, `k49aCheckDig` :5257, `k49aCheckRev` :5273, `k49aAppNumInfo` :5403, `k49aEmitDigitLoop` :5504, `k49aEmitFusedAppNum` :5632 | `appNum` wrapper over K49 digit and reverse loops; fused emission with callee calls and child frames removed | changes emitted CLIF codegen only | active recognizer | `waist-remove-k49a`; destination waist numeric-format operation or `std/num` |
| one-pass decimal form (onepass) | `current/lib/cmp/emit.talma:5525-5595`; `k49aEmitBoundBlock` :5537, `k49aEmitFastRoot` :5545, `k49aEmitLenNode` :5557, `k49aEmitBackDigits` :5565, `k49aEmitBackLeaf` :5583 | bounded one-pass backwards decimal form for `0 <= n <= 99999999` inside K49a, with fused two-pass fallback for negatives and 9..19 digits; `json_filter` `appNum` shape | changes emitted CLIF codegen only | active recognizer within K49a | `waist-remove-k49a`; destination waist numeric-format operation |
| K49n numeric accumulator | `current/lib/cmp/emit.talma:1559-1878`; `k49nMaskedLoadAt` :1603, `k49nRangeCondOk` :1615, `k49nTailOk` :1667, `k49nBodyTarget` :1743, `k49nHelperInfo` :1763, `staticNumAccumSpec` :1788, `staticEmitInlineNumAccum` :1836 | four-parameter tail-recursive decimal digit accumulator helper specialized at value-position calls with literal-zero accumulator and count; range test lowers to `isub 48` and unsigned `ule 9`; `json_filter` `jRec` shape | changes emitted CLIF codegen only | active recognizer | `waist-remove-k49n`; destination general checked call specialization in the waist pass |
| word literal guard path (wordlit) | `current/lib/cmp/emit.talma:2031-2177`; `staticLitWord16` :2031, `staticGuardedWidth` :2035, `staticGuardedLoadCstr` :2040, `staticGuardedLitWord` :2046, `staticGuardedMatch` :2052, `staticGuardedWordStep` :2064, `staticGuardedByteStep` :2092, `staticGuardedStep` :2113, `staticGuardedEmitFailEdges` :2162, `staticEmitGuardedExpect` :2177 | length-guarded static literal word and byte compare; fail-oriented guard branch layout for `json_filter` `expect` path | changes emitted CLIF codegen and guard layout | active recognizer; F084 records the layout rule | `waist-remove-k47`; destination K47 bulk-compare contract and waist guard lowering |

### 8.2 Other interim items

| interim item | current source | destination | named replacement or removal tier |
|---|---|---|---|
| Term-IR bounds/bulk pass | `current/lib/cmp/bounds.talma` (`irBoundsInline` :4712, `irbLowerTrapChains` :3427, shape predicates :244-424 and :2512, activation :801, bulk specialization :2377-2396) | typed waist core-IR pass between elaboration/RC/typecheck and `cmp/emit`; label-driven purity, guard lowering, and bulk rules | `waist-typed-extraction` |
| assembler inliner with `MAX_CALLEE_INSTRUCTIONS = 64` | `assembler/src/inline_pass.rs:36`, `assembler/src/main.rs` | compiler waist general inliner with cost model; remove assembler inliner and the 64-instruction cap | `waist-general-inline`, blocked on the explicit human bootstrap/self-hosting decision |
| `;@noinline` marker path | `current/lib/cmp/emit.talma:5800-5863`; `assembler/src/main.rs:586-626` (`scan_noinline_names` :588, `resolve_noinline_flags` :611), called at :156-157 | compiler cost model decides inlining; remove the marker directive, assembler scan, and skip flag | `waist-general-inline` |
| interim `std/view` API | `stdlib/lib/std/view.talma:1` (`viewBoundaryAt`, `viewBoundaryScan`, `viewBoundarySlice`) | checked view and slice operations lowered through the waist checked-range contract | `waist-views-slices` |
| interim `std/scan` API | `collections/lib/std/scan.talma:1` (`bufFindByte`) | general checked bulk scan in the waist pass, with the one-guard-per-range contract | `waist-general-bulk` |
| interim `std/num` API | `collections/lib/std/num.talma:1` (`numParseI64`, `numParseI64Trap`, `numFormatI64`) | general checked range, parse, and format contract in `std/num` plus waist range-validated writes | `waist-general-bulk` |
| F090 narrow-first placeholder | `current/lib/cmp/bounds.talma:3105` `irbCallerFirstParamOk`; `current/lib/cmp/emit.talma` value-position trap placeholder | emit uses a typed i64 placeholder or trap-terminated branch shape; remove the caller-first restriction | `waist-emit-typed-trap`; owner `compiler/emission or waist-inliner follow-up`, trigger next emit/core-IR tier |
| F095 `irbAnyTopGuard` | `current/lib/cmp/bounds.talma:801` | waist pass owns guard lowering without the per-program activation walk | `waist-typed-extraction`; F095 stays open until retired with recorded evidence |
| `waist-general-inline` block | assembler inliner, 64 cap, and `;@noinline` marker together | human bootstrap/self-hosting decision; then compiler general inliner and fixed-point seed refresh | `waist-general-inline` |

Decision: no new primitive, intrinsic, recognizer, or workload-specific helper
enters the compiler or libraries without a named consumer and a destination on
the waist path. A new construct adds a waist type/layout/effect entry and one
lowering, not a shape matcher in `cmp/emit`.

Falsifier: a new primitive, intrinsic, recognizer, or workload-specific helper
lands without a named consumer and waist path, or an interim row loses its
named replacement or removal tier.

## 9. Float and SIMD verified Fortran inputs

### 9.1 Verified inputs

The following inputs come from the verified Fortran derivation in the goal and
input design record. They are recorded design references, not new
measurements. Fortran dummy-argument aliasing rules let compilers assume
non-aliasing for conforming programs; they are not a blanket ban on array
overlap.

Read-only sharing, `pointer`/`TARGET`, and `EQUIVALENCE` are exceptions; C and
C++ express the assumption with `restrict`. Coarray implementations need
runtime libraries. Current Fortran compiler defaults do not generally
reassociate floating-point math without flags.

### 9.2 Extension prerequisites and start condition

| prerequisite | fixed rule |
|---|---|
| no-overlap fact | a sound no-overlap or ownership fact, or an entry guard, precedes vectorization; immutable inputs alone do not prove disjointness because views can share backing and `bufSetRangeFrom` at `collections/lib/std/buffer.talma:183` keeps its overlap guard |
| core-IR preconditions | one entry range guard and trap-free inner loops are preconditions for Talma's own core-IR vectorization pass |
| vector lowering | Cranelift lowers explicit vector CLIF from the Talma waist pass and does not auto-vectorize; the existing `i8x16` vector fill is K44 in `current/lib/cmp/emit.talma` for the `tw3-static-app` shape, not `literal_search`, and K44 is slated for removal under `waist-remove-k44` |
| float semantics | default IEEE float semantics and byte-equal parity; reassociation only through explicit reduction or intrinsic contracts with equivalent C and Rust peers, never as a fast-math default |
| strided views | if strided views are added, the waist IR scalarizes `(base, len, stride)`; the current view cell remains a flat contiguous 40-byte cell (`docs/ARCHITECTURE.md:136` at baseline) |
| concurrency | no coarrays and no concurrency |

Adding float/SIMD is not assumed neutral on the engine gate. Parser,
typechecker, and emission paths execute and compiler source grows, so a
float/SIMD tier measures the engine rows. Float/SIMD starts only with the named
audio RT consumer under the goal's pre-extension readiness condition in section
5.2.

Falsifier: a float/SIMD change vectorizes without a no-overlap fact or entry
guard, relies on Cranelift auto-vectorization, enables reassociation by
default, adds coarrays or concurrency, or claims engine-gate neutrality without
measurement.

## 10. References, status, and falsifiers

### 10.1 References

- `docs/OWNERSHIP_ROOT_DROP.md`: ownership graph, shared-handle rules, release
  order, trap-path policy, and staged release plan.
- `docs/ARCHITECTURE.md`: module graph, gate, ownership/runtime model, and waist
  destination.
- `DESIGN.md`: invariant 6 and current-state design intent.
- `docs/TOOL_LANGUAGE_PLAN.md`: phase order, named-tool-need rule, and scope
  decisions.
- `docs/FINDINGS.md`: tracked findings F049, F070, F082, F083, F084, F090,
  F094, F095, F096, and F097.
- `/home/hakim/Projects/talma-trusted-boundary-effect-design-2027-01-01.md`:
  input design record pinned at `e51451d`.
- `docs/PERFORMANCE_MILESTONE.md`: T-C3 definition and readiness conditions.
- `docs/PROFILE_COMPILER_LIFETIME.md`: current #126 lifetime record.

### 10.2 Status

F049 and F070 stay `carried`. T-C3 stays `not met`. F083, F090, F094, and F095
stay open. F096 stays resolved.

F082 stays deferred and F084 stays recorded. No implementation is authorized by
this record.

Trusted-boundary, effect, waist, second-backend, and float/SIMD implementation
tiers wait on the explicit human bootstrap/self-hosting decision and the goal's
pre-extension readiness condition. The `docs/INDEX.md` entry for this record is
deferred to a later allowed index increment.

### 10.3 Falsifiers for the record

The record is falsified by any of these observations:

- a required decision in this document is missing or left open beyond the two
  named effect forks and the explicit deferrals;
- a claimed rule is contradicted by current source at `ec54c57c`;
- an unsupported measurement or timing claim appears in this record;
- a named recognizer is omitted or assigned a file:line that does not match
  `current/lib/cmp/emit.talma`;
- an interim item lacks a named replacement or removal tier;
- a trusted-boundary, effect, or waist decision relies on a language or
  runtime mechanism beyond the trusted base;
- a forbidden path changes in this increment.
