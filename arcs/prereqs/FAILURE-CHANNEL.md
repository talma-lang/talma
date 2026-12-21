# Collection failure channel

**Status:** frozen by `talma_r4`. This record settles the collection failure
channel decision for the representation and sequencing prerequisite arc
(`talma_prereqs/ARC-PROPOSAL.md` §7). It is a decision and probe tier record.
It makes no compiler, library, or runtime change, adds no new `.talma` module
under `talma_prereqs/lib/`, and makes no performance claim. No compile-time
scaling set applies because `talma_r4/src/compiler.talma` and
`talma_r4/frozen.clif` are byte-identical to the `talma_r3` parent.

**Evidence labels.** A claim is measured when it names the command, instrument,
conditions, and output; derived when it names premises and the step;
hypothesis when it names the observation that would settle it; deferred or
pending when a later tier owns the observation. Load-bearing claims carry a
falsifier.

## 1. Status and scope

`talma_r4` probes the existing collection and boundary failure channel:
`Option` and `Result` accessors, trapping collection accessors, `Error` variants,
`std/fallible` precondition order and sentinel-to-error mapping, and
no-partial-write behavior. The tier copies the `talma_r3` compiler source and
frozen seed byte-identically, changes no compiler, library, runtime, assembler,
or platform behavior, and adds no new `.talma` module under
`talma_prereqs/lib/`. It adds no item 5 library, no JSON parser or serializer,
no float type or operation, and no new `Error` variant implementation.

The decision and probe tier is bounded to the fixture matrix in
`talma_r4/test/` and the measurements in `talma_r4/RESULTS.md`. The selected
option and the contract below come from the measured probe matrix and the
pinned module source. The record settles the collection failure channel only;
map and set algorithm verdicts remain pending `talma_r5`, view and slice
semantics remain `talma_r6`, deep-stack strategy remains `talma_r7`, and the
single-sourced compiler ownership contract remains a later tier.

Falsifier for the scope claim: any diff to a compiler source, seed, pinned
library module, assembler, driver, platform file, older gate or fixture, or any
new `.talma` module under `talma_prereqs/lib/`.

## 2. Named tool requirements

The named tool requirement for this decision is:

- `bjq` reports malformed JSON, schema mismatch, capacity failures, and
  boundary failures.
- `bdu` reports unreadable entries and stat errors.
- `bfd` reports I/O, path, and error payload failures.
- `bgrep` reports read and search boundary failures and malformed input.

The `talma_r4` fixtures use the pinned `std/option`, `std/result`,
`std/error`, `std/fallible`, `std/array`, `std/buffer`, `std/map`, `std/set`,
and `std/compare` modules plus the pinned stdlib boundary modules. No fixture
uses item 5 parsing, formatting, or JSON code. Fixture roots keep map and set
imports separate from `std/error`, `std/fallible`, `std/sort`, and
fixture-local `data` declarations so the carried `vtFindByTag` cross-type tag
collision does not obscure the failure channel probes.

## 3. Options and selected option

The options are restated from `talma_prereqs/ARC-PROPOSAL.md` §7.

- Option (a) retains trapping accessors (`exit 136`) for bounds and capacity
  and uses recoverable `Option`/`Result` accessors or wrappers where recovery
  matters.
- Option (b) switches collection accessors wholesale to `Result`/`Option`. It
  changes pinned signatures and requires a later bounded migration tier and
  gate plan.
- Option (c) adds error variants and precondition checks that map sentinels
  into `Error` at the boundary. It changes the pinned `Error` variant set or
  wrapper contracts when those alone do not cover the named tool failures.

Selected option: option (a)

Option (a) is supported by the measured probe matrix. Pinned `Option` and
`Result` values are consumed through pattern matching with `Some`/`None` and
`Ok`/`Err`, and all measured positive fixtures exit 0 under the interposer with
`MALLOC == FREE`, `LIVE == 0`, and `MALLOC > 0`. Pinned `std/map` and
`std/set` return recoverable values for missing keys and absent membership
without trapping: `mapLookup` returns `None` on a miss, `mapRemove` returns the
input map unchanged when the key is absent, `mapInsert` with an equal key keeps
one entry, `setContains` returns 0 on a miss, and `setRemove` returns the input
set unchanged when the key is absent. All 21 pinned `std/fallible` wrappers
return `Ok` or `Err` over success and failure arms, map sentinels into the
existing `Error` variants, and keep the old sentinel signatures unchanged. The
trapping `Array` and `Buffer` accessors exit 136 on the measured boundary arms
and are not presented as recoverable channels. No measured arm requires a
wholesale signature switch or a new `Error` variant for the collection failure
channel.

Existing `Map`/`Set` `Option` returns and `std/fallible` wrappers cover the
recovery paths for the named tool requirements. A future `std/pre/` module or
later API tier would need additional accessors only if a named tool workload
requires a recovery operation that the pinned modules cannot express, or
requires a non-allocating carrier or a different error payload. That owner is a
later API tier with a new registry row in `talma_r10` and a named tool trigger;
`talma_r4` does not implement it.

Rejected option (b): wholesale switching changes the pinned signatures and
collection shapes in `talma_collections/lib/std/`, `talma_stdlib/lib/std/`, and
`talma_platform/`, and requires a later bounded migration tier and gate plan
with before-failing and fire-on-fault arms for old and new behavior. The
measured probes show the existing trapping accessors and recoverable wrappers
cover the recorded failure classes without a signature migration. A falsifier
for this rejection is a named tool fixture whose required recovery path cannot
be expressed through the pinned `Option`, `Result`, and `std/fallible`
surfaces, or a measured probe where a trap must become recoverable without an
error channel.

Rejected option (c): adding new `Error` variants or new precondition checks is
not required for the collection channel because the existing eight `Error`
variants cover the measured wrapper mappings and the collection modules already
return `Option` or non-trapping values for missing keys and membership. Missing
variants for malformed JSON and schema mismatch are item 5 responsibilities
with a recorded owner and trigger in §6. A falsifier for this rejection is a
named `bjq`, `bdu`, `bfd`, or `bgrep` fixture that needs a collection or
boundary failure payload outside the existing `Error` variants before item 5.

## 4. Failure channel contract

The failure channel contract has four operation classes:

- **Trapping accessors (`exit 136`).** `Array` bounds and capacity failures
  trap: `arrNew` negative capacity or capacity above `1152921504606846975`,
  `arrGet` and `arrSet` out-of-range indices, `arrPush` at or above the length
  limit, and growth capacity above `1152921504606846975`. `Buffer` bounds and
  capacity failures trap: `bufNew` negative capacity or capacity above
  `4294967287`, `bufByte` and `bufSetByte` out-of-range indices,
  `bufSetByte` byte value outside 0..255, `bufPushByte` byte value outside
  0..255 or length at `4294967287`, `bufAppendBytes` negative length, null
  source pointer with positive length, or length overflow past `4294967287`,
  and `bufAppendString` length overflow past `4294967287`. Pinned `String`
  byte accessors and `cmpBytes` preconditions also trap with `exit 136` where
  their pinned source states a trap guard. A trapping accessor exits the
  process with code 136; no recoverable value is returned and no error channel
  is present.
- **Recoverable collection channels (`Option`/`Result` values).** `Map` missing-key lookup returns
  `None`, `Map` insert and remove do not trap on missing keys, `Set` membership
  returns `i64` 0 or 1 and `Set` insert and remove do not trap on missing keys,
  and all 21 `std/fallible` wrappers return `Result` values over success and
  failure arms. `Buffer` conversions `bufToBytes`, `bufCopyRange`, and
  `bufToString` return `Result` values for their recorded validation errors.
- **Caller contract errors.** A comparator that violates the total-order
  contract in `talma_prereqs/NUMERIC-COMPARATOR.md` is a caller contract error
  for `sort`, `map`, and `set`. The pinned modules remain memory-safe and do
  not trap on comparator inconsistency; the observable consequence is ambiguous
  lookup, duplicate key behavior, or unordered output.
- **Absent failure channels.** There is no exception mechanism, no catchable
  trap channel, no trap-to-`Result` recovery, no collection bounds or capacity
  `Result` channel for pinned `Array` and `Buffer`, no partial-write count or
  partial-write variant, and no new collection failure variant beyond the
  existing eight `Error` variants. Malformed JSON and schema mismatch have no
  item 5 variant in this record.

**Accessor surface.** `Option` and `Result` are consumed through pattern
matching (`Some`/`None`, `Ok`/`Err`). The direct generic field accessor surface
is not part of the public contract, and `talma_r4` introduces no new accessor
name. The concrete `Error` accessor `ioErrorErrnoValue` remains callable, as
recorded by `talma_c1`.

Falsifier for the failure channel claim: a measured trap returns a recoverable
value without an error channel; a recoverable operation traps or reports
failure outside this contract; or a fixture relies on a direct generic field
accessor name.

## 5. Precondition order and sentinel-to-error mapping

The 21 `std/fallible` wrappers keep their pinned argument order, precondition
order, sentinel values, mapped `Error` variant, and errno capture. A wrapper
precondition failure returns `Err` without calling the old sentinel function or
libc. All wrapper signatures, precheck order, and sentinel mappings are pinned
and unchanged in `talma_r4`.

| wrapper | argument order | precondition order and sentinel mapping | mapped `Error` |
|---|---|---|---|
| `argCountR` | `argc` | calls `argCount`; `-2` maps; otherwise `Ok` | `InvalidArgument` |
| `argIntoR` | `argc argv index out cap` | calls `argInto`; `-1` maps, `-2` maps, `-3` maps, otherwise `Ok` | `OutOfRange`, `InvalidArgument`, `InsufficientCapacity` |
| `stringToBytesR` | `s out cap` | calls `stringToBytes`; `-1` maps, `-2` maps, otherwise `Ok` | `InvalidArgument`, `InsufficientCapacity` |
| `readOnceR` | `fd buf cap` | `fdInRange` else `InvalidHandle`; then `cap < 0` or `buf == 0` else `InvalidArgument`; then `readOnce` `-1` maps to `IoError(lastError)`; otherwise `Ok` | `InvalidHandle`, `InvalidArgument`, `IoError` |
| `writeAllR` | `fd buf n` | `fdInRange` else `InvalidHandle`; then `n < 0` or `buf == 0` else `InvalidArgument`; then `writeAll` `-1` maps to `IoError(lastError)`; otherwise `Ok 0` | `InvalidHandle`, `InvalidArgument`, `IoError` |
| `openReadR` | `path len` | `path == 0` or `len < 0` -> `InvalidArgument`; then embedded NUL -> `EmbeddedNul`; then `len > 4095` -> `InsufficientCapacity`; then `openRead` `fd < 0` maps to `IoError(lastError)`; otherwise `Ok fd` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity`, `IoError` |
| `openCreateR` | `path len` | same precheck order; then `openCreate` `fd < 0` maps to `IoError(lastError)`; otherwise `Ok fd` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity`, `IoError` |
| `openAppendR` | `path len` | same precheck order; then `openAppend` `fd < 0` maps to `IoError(lastError)`; otherwise `Ok fd` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity`, `IoError` |
| `closeFdR` | `fd` | `fdInRange` else `InvalidHandle`; then `closeFd` `-1` maps to `IoError(lastError)`; otherwise `Ok 0` | `InvalidHandle`, `IoError` |
| `envGetR` | `name nameLen` | `name == 0` or `nameLen <= 0` -> `InvalidArgument`; then embedded NUL -> `EmbeddedNul`; then `nameLen > 4095` -> `InsufficientCapacity`; then `envGet` returns `0` -> `Ok None`, nonzero -> `Ok (Some ptr)` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity` |
| `envGetIntoR` | `name nameLen out cap` | `name == 0`, `nameLen < 0`, `out == 0`, `cap < 0`, or `nameLen == 0` -> `InvalidArgument`; then embedded NUL -> `EmbeddedNul`; then `nameLen > 4095` -> `InsufficientCapacity`; then `envGetInto` `-1` -> `Ok None`, `-3` -> `InsufficientCapacity`, `0` -> `Ok (Some 0)` for an empty value, otherwise `Ok (Some r)` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity` |
| `pathJoinR` | `a aLen b bLen out cap` | no wrapper precheck; calls `pathJoin`; `-1` maps, `-2` maps, `-3` maps, otherwise `Ok`; old validation order is negative lengths, negative cap, null `out`, null `a`, null `b`, then embedded NUL in `a`, then embedded NUL in `b`, then capacity checks | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity` |
| `pathNormalizeR` | `p pLen out cap` | no wrapper precheck; calls `pathNormalize`; `-1`, `-2`, `-3` map; old validation order is negative `pLen`, negative `cap`, null `p`, null `out`, then embedded NUL, then needed capacity | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity` |
| `pathBaseR` | `p pLen out cap` | same validation and mapping as `pathNormalizeR` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity` |
| `pathDirR` | `p pLen out cap` | same validation and mapping as `pathNormalizeR` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity` |
| `pathToCStringR` | `p pLen out cap` | same validation and mapping; `cap <= pLen` maps to capacity | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity` |
| `statPathR` | `path len` | `path == 0` or `len < 0` -> `InvalidArgument`; then embedded NUL -> `EmbeddedNul`; then `len > 4095` -> `InsufficientCapacity`; then `statPath` status 0 -> `Ok Stat`, status nonzero drops the old `Stat` cell and maps to `IoError(lastError)` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity`, `IoError` |
| `lstatPathR` | `path len` | same precheck order with `lstatPath`; status 0 -> `Ok Stat`, status nonzero drops the old `Stat` cell and maps to `IoError(lastError)` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity`, `IoError` |
| `dirOpenR` | `path len` | `path == 0` or `len < 0` -> `InvalidArgument`; then embedded NUL -> `EmbeddedNul`; then `len > 4095` -> `InsufficientCapacity`; then `dirOpen` `h < 0` maps to `IoError(lastError)`; otherwise `Ok h` | `InvalidArgument`, `EmbeddedNul`, `InsufficientCapacity`, `IoError` |
| `dirNextIntoR` | `d out cap` | `d <= 0` -> `InvalidHandle`; then `out == 0` or `cap < 0` -> `InvalidArgument`; then `dirNextInto` `-1` -> `Ok None` at end, `-2` -> `IoError(lastError)`, `-3` -> `InsufficientCapacity`, otherwise `Ok (Some packedEntry)` | `InvalidHandle`, `InvalidArgument`, `IoError`, `InsufficientCapacity` |
| `dirCloseR` | `d` | `d <= 0` -> `InvalidHandle`; then `dirClose` `-1` maps to `IoError(lastError)`; otherwise `Ok 0` | `InvalidHandle`, `IoError` |

Combined precondition cases are recorded and measured:

- `readOnceR -1 0 -1` returns `InvalidHandle` because the handle precheck runs
  before the buffer and capacity checks.
- `writeAllR` checks the invalid handle before its buffer argument and length.
- `open*R`, `stat*R`, `lstatPathR`, and `dirOpenR` check invalid argument
  before embedded NUL before the 4095 length limit.
- `envGet*R` applies its argument rules before embedded NUL before the length
  limit, and `envGetIntoR` treats `nameLen == 0` as `InvalidArgument`.
- `dirNextIntoR` and `dirCloseR` reject invalid handles before their output or
  capacity checks.
- `path*R` and `arg*R`/`stringToBytesR` map their old sentinel values directly
  to the recorded `Error` variants in the table.

Falsifier for the precondition contract: any wrapper mapping fixture fails; a
wrapper loses a sentinel distinction or changes a pinned old signature; a
precondition-order combination returns a different variant; or a precondition
failure calls the old sentinel function or libc before returning `Err`.

## 6. Error variants and no-partial-write behavior

The existing `Error` variants are pinned and unchanged in `talma_r4`:
`IoError(errnoValue)`, `InvalidArgument`, `EmbeddedNul`, `InvalidHandle`,
`OutOfRange`, `InsufficientCapacity`, `InvalidUtf8`, and `SizeLimit`. No variant
is added or renamed in `talma_r4`, and `talma_collections/lib/std/error.talma`
is not edited.

Variant use in the measured paths:

- `IoError(errnoValue)` carries the captured `lastError` errno through
  `readOnceR`, `writeAllR`, `openReadR`, `openCreateR`, `openAppendR`,
  `closeFdR`, `statPathR`, `lstatPathR`, `dirOpenR`, `dirNextIntoR`, and
  `dirCloseR` when the old libc wrapper reports failure.
- `InvalidArgument` covers bad arguments and pointer/length prechecks in
  `argCountR`, `argIntoR`, `stringToBytesR`, `readOnceR`, `writeAllR`,
  `open*R`, `envGet*R`, `path*R`, `stat*R`, and `dirOpenR`, plus
  `dirNextIntoR` output checks.
- `EmbeddedNul` covers the path and environment name NUL scan in `open*R`,
  `envGet*R`, `path*R`, `stat*R`, `dirOpenR`.
- `InvalidHandle` covers handle prechecks in `readOnceR`, `writeAllR`,
  `closeFdR`, `dirNextIntoR`, and `dirCloseR`.
- `OutOfRange` covers `argIntoR` index sentinel `-1`.
- `InsufficientCapacity` covers length limits in `open*R`, `stat*R`,
  `dirOpenR`, `envGet*R`, path capacity, `stringToBytesR`, `argIntoR`,
  `dirNextIntoR`, and `bufToBytes`/`bufCopyRange`.
- `InvalidUtf8` covers `bufToString` validation.
- `SizeLimit` covers the `bufToString` length limit.

Variant gaps for named tool failures are item 5 responsibilities. Malformed
JSON, schema mismatch, and a numeric parse or format failure need a proposed
owner: item 5 library tier with a named `bjq` or later parsing workload as the
trigger, plus a new registry row and a bounded `Error` variant amendment in
`talma_r10` before implementation. `talma_r4` does not edit pinned
`talma_collections/lib/std/error.talma` and does not add those variants.

**No-partial-write contract.** Buffer and path wrappers leave caller output
buffers unchanged on every error. `stringToBytesR` validates the output pointer
and capacity before copying; `pathJoinR`, `pathNormalizeR`, `pathBaseR`,
`pathDirR`, `pathToCStringR` validate arguments, embedded NUL, and capacity
before writing any caller output byte. The measured fixture snapshots all 64
output bytes before and after each recorded error arm and observes unchanged
bytes. `writeAllR` keeps the old full-write contract: success returns `Ok 0`
after all bytes are written, a libc write error returns `Err (IoError
(lastError))`, `EINTR` retries, and zero progress returns `Err (IoError
(lastError))` after the old `writeAll` returns `-1`. No bytes-written count,
partial-write variant, or partial-write `Error` field exists. The trigger to
revisit that limit is a named tool requirement needing a partial-write count or
progress channel, owned by a later I/O API tier or item 6; a measured fixture
that forces partial progress records the carried limit rather than adding a
channel.

Falsifier for this contract: an error-path output buffer changes on any
recorded wrapper error; a wrapper error path calls the old function or libc
after a failed precondition; a partial-write count or variant appears without a
recorded owner and trigger; or an `Error` variant is added or renamed in
`talma_r4`.

## 7. Probe matrix and measured evidence

Host conditions for the measurements: `Linux 7.3.8-378.current x86_64`, `cc
(Solus) 15.2.1 20260604`, `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, `ldd (Solus)
2.44`, `Python 3.14.11`, `valgrind-3.28.1`, `perf 7.3.9`, no `heaptrack`. The
host is shared and not a quiet measurement machine; no timing claim is made.

Commands used from the repository root:

```
( ulimit -c 0; ulimit -v 4000000; assembler/target/release/talma_assembler talma_r4/frozen.clif /tmp/r4work/B.o )
cc -o /tmp/r4work/B /tmp/r4work/B.o
( ulimit -c 0; ulimit -v 4000000; timeout 60 /tmp/r4work/B -I talma_collections/lib -I talma_stdlib/lib talma_r4/test/<fixture>.talma > /tmp/r4work/<fixture>.clif )
assembler/target/release/talma_assembler /tmp/r4work/<fixture>.clif /tmp/r4work/<fixture>.o
cc -o /tmp/r4work/<fixture> /tmp/r4work/<fixture>.o
( ulimit -c 0; ulimit -v 4000000; timeout 10 /tmp/r4work/<fixture> )
LD_PRELOAD=/tmp/r4work/r4mc.so /tmp/r4work/<fixture>
valgrind --leak-check=full --error-exitcode=99 /tmp/r4work/<fixture>
```

The interposer counts libc `malloc` and `free` and prints `MFL <malloc> <free>
<live>`. The `fallible_args_bytes` run passes arguments `alpha beta` so the
fixture sees `argc = 3`; `fallible_env` runs with `env -u C7UNSET C7VAL=v
C7EMPTY=`; `fallible_dir` runs in a scratch directory containing only `alpha`
and `beta`; the other fixtures run in an empty scratch directory. All positive
fixtures exit 0 under the 60 s compile cap, 4 GB virtual memory compile cap,
and 10 s run cap. Trap fixtures run with `ulimit -c 0` and exit `136`.

| fixture | operations | expected | observed | what the probe settles |
|---|---|---|---|---|
| `option_result_accessors.talma` | `some`/`none`, `ok`/`err`, nested `Option (Option i64)`, `Result (Option i64) Error`, `Option String`, `Result String Error`, pattern match consumption and drop, `argCountR` `Ok` and `Err` | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 15 15 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | `Option`/`Result` accessor contract is pattern matching, nested cells drop through their walkers, and `std/fallible` returns `Ok`/`Err` |
| `map_channels.talma` | empty `Map i64 i64`, `mapLookup` miss `None`, `mapRemove` absent unchanged, `mapInsert` equal key keeps one entry and replaces value, remove and lookup | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 21 21 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | `Map` missing-key and absent-remove paths recover through `Option` and never trap; equal key keeps one entry |
| `set_channels.talma` | empty `Set i64`, `setContains` miss 0, `setRemove` absent unchanged, duplicate `setInsert` keeps one entry, remove and membership | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 9 9 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | `Set` membership and absent remove recover without trapping; duplicate insert keeps one entry |
| `error_variants.talma` | construct and match all eight `Error` variants with `IoError` payloads 0, 9, 13, wrap in `Result` and `Option`, drop | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 12 12 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | the eight pinned variants construct, match, and drop; no variant is added |
| `fallible_args_bytes.talma` | `argCountR`, `argIntoR`, `stringToBytesR` over success, sentinels, bad pointers/lengths, capacity, and output-buffer unchanged checks | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 35 35 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | args and bytes sentinel mapping, precondition order, and no-partial-write on output errors |
| `fallible_io.talma` | `readOnceR`, `writeAllR`, `open*R`, `closeFdR` success, invalid handles, invalid arguments, embedded NUL before length cap, capacity, errno mapping for missing path and closed fd | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 82 82 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | `readOnceR -1 0 -1` maps to `InvalidHandle`, handle precheck runs first, `open*R` order is argument, NUL, length, and libc errors map through `IoError` |
| `fallible_env.talma` | `envGetR` and `envGetIntoR` unset, empty, value, bad name rules, NUL, length cap, capacity error, output unchanged | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 45 45 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | env argument order, `None` for unset, `Some 0` for empty value, NUL before length cap, and no output write on error |
| `fallible_path.talma` | `pathJoinR`, `pathNormalizeR`, `pathBaseR`, `pathDirR`, `pathToCStringR` success, invalid arguments, embedded NUL, capacity, and output-buffer unchanged snapshots | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 74 74 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | path sentinel-to-error mapping and no-partial-write on every measured error |
| `fallible_stat.talma` | `statPathR` and `lstatPathR` success fields, preconditions, embedded NUL, length cap, ENOENT error mapping, old `Stat` cell drop on error | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 37 37 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | `Stat` transfer on success and error-path old cell drop; stat precheck order and errno mapping |
| `fallible_dir.talma` | `dirOpenR`, `dirNextIntoR`, `dirCloseR` scratch-cwd success, end `Ok None`, invalid handles, argument checks on output, capacity, missing path errno | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 52 52 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | handle prechecks run before output checks, end returns `Ok None`, libc directory errors map through `IoError` |
| `no_partial_write.talma` | `stringToBytesR` insufficient capacity and invalid argument, all five path wrappers over every recorded error variant, `writeAllR` invalid handle and invalid argument, closed-fd `Err IoError` with `EBADF`, output snapshot checks | exit 0; `MALLOC == FREE`; `LIVE == 0`; `MALLOC > 0`; clean Valgrind | exit 0; `MFL 101 101 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` | caller output buffers remain unchanged on every wrapper error; `writeAllR` preserves the zero-progress and `IoError` limit and has no byte count |

Trap fixtures each exit `136` with `ulimit -c 0`; they are not presented as
Valgrind-clean arms:

| fixture | trapping accessor and boundary | observed |
|---|---|---|
| `trap_arr_get_oob.talma` | `arrGet` index equal to length | exit `136` |
| `trap_arr_set_oob.talma` | `arrSet` index equal to length | exit `136` |
| `trap_arr_new_neg.talma` | `arrNew` negative capacity | exit `136` |
| `trap_arr_new_cap_big.talma` | `arrNew` capacity `1152921504606846976` above `1152921504606846975` | exit `136` |
| `trap_buf_byte_oob.talma` | `bufByte` index equal to length | exit `136` |
| `trap_buf_set_byte_oob.talma` | `bufSetByte` index equal to length | exit `136` |
| `trap_buf_new_neg.talma` | `bufNew` negative capacity | exit `136` |
| `trap_buf_push_maxlen.talma` | `bufPushByte` at fabricated length `4294967287` | exit `136` |
| `trap_buf_append_neg.talma` | `bufAppendBytes` negative length | exit `136` |
| `trap_buf_append_nullsrc.talma` | `bufAppendBytes` null source with positive length | exit `136` |
| `trap_buf_append_overflow.talma` | `bufAppendBytes` length overflow past `4294967287` | exit `136` |

Precondition-order and sentinel-mapping results are measured by the six
`fallible_*` fixtures and the dedicated `no_partial_write` fixture: all 21
wrapper arms return the mapped variant/code, the combined precondition arms
return the earlier precondition variant, and the output snapshots remain
unchanged. No-partial-write results cover `stringToBytesR`, all five path
wrappers, and `writeAllR`; the closed-fd arm returns `IoError` errno 9 (`EBADF`).

Emitted symbol evidence from the compiled `.clif` files includes
`%talmaDropString`, `%talmaDropT$$std_2ferror$$Error`,
`%talmaDropT$$std_2foption$$Option$i64`,
`%talmaDropT$$std_2foption$$Option$String`,
`%talmaDropT$$std_2foption$$Option$T$$std_2foption$$Option$i64`,
`%talmaDropT$$std_2fresult$$Result$i64$T$$std_2ferror$$Error`,
`%talmaDropT$$std_2fresult$$Result$String$T$$std_2ferror$$Error`,
`%talmaDropT$$std_2fstat$$Stat`,
`%D$$std_2ffallible$$argCountR`, `%D$$std_2ffallible$$stringToBytesR`,
`%D$$std_2ffallible$$readOnceR`, `%D$$std_2ffallible$$writeAllR`,
`%D$$std_2ffallible$$pathJoinR`, `%D$$std_2ffallible$$statPathR`, and
`%D$$std_2ffallible$$dirNextIntoR`. The `fallible_*` fixtures emit the
wrapper symbols for their domain, and `fallible_dir` emits
`%D$$std_2ffallible$$dirOpenR`/`dirNextIntoR`/`dirCloseR`.

Instrument limits: the interposer counts libc `malloc` and `free` only and
cannot attribute a leak to a cell; Valgrind memcheck cannot see an RC imbalance
that nets to zero; trap fixtures exit by design and are not memcheck-clean
arms; the fixed point is blind to library-only modules; poison does not cover
raw libc backing stores; `envGetR` returns a libc-owned pointer whose lifetime
is not measured by the heap interposer; the `Stat` cell is allocated per call;
and no timing instrument is claimed.

## 8. Derived cell allocation and complexity

These bounds are derived from the pinned cell layout records and module source.
They are separate from the measured fixture results in §7.

| item | derived allocation and cost | premises and step | falsifier |
|---|---|---|---|
| `Option A` | `None` is a 16-byte cell and `Some` is a 24-byte cell; construction and drop are O(1) cells plus payload drop | A4 header is 16 bytes with an 8-byte field slot per payload; `Some` adds one payload slot, `None` adds none | an emitted allocation constant for `None` differs from 16 or `Some` differs from 24, or construction/drop work grows with another dimension |
| `Result A E` | `Ok` and `Err` are 24-byte cells; the payload or error cell is allocated separately; construction and drop are O(1) cells plus payload drop | A4 header is 16 bytes plus one 8-byte field slot for the payload or error reference | an emitted `Ok`/`Err` allocation constant differs from 24 or a result path allocates an unbounded number of cells |
| `Error` | nullary variants are 16-byte cells and `IoError` is a 24-byte cell; construction and drop are O(1) | A4 header is 16 bytes; `IoError` adds one 8-byte `errnoValue` slot | an emitted `Error` allocation constant differs from 16 or 24, or a variant drop walks unrelated cells |
| `Stat` | one 48-byte `Stat` cell per `statPath`/`lstatPath` call; success transfers it through `Ok Stat`; error path allocates the `Result`/`IoError` cells and drops the old 48-byte `Stat` cell | pinned `data Stat` has four `i64` fields; the old function allocates one `MkStat` cell on every call; `statPathR` and `lstatPathR` match it and drop the old binding on the status-nonzero branch | a stat call allocates no 48-byte cell, a success arm copies or drops the transferred cell twice, or the error arm fails to drop the old cell |
| wrapper cell allocation per call | a wrapper returns one 24-byte `Result` cell; `Ok i64` holds its payload inline; `Err` adds one `Error` cell (16 nullary or 24 `IoError`); `Result (Option ...) Error` adds one 16/24-byte `Option` cell on `Ok`; `Result Stat Error` adds one 48-byte `Stat` cell on `Ok` and drops the old 48-byte `Stat` cell on `Err` | wrapper source constructs `ok`/`err` results and options/stat wrappers; `Result` cells are 24 bytes and `Error`/`Option` cells follow the layout rows above | a wrapper call allocates outside the recorded Result, Error, Option, or Stat cells, or an error arm retains the old `Stat` cell |
| trapping accessor guard | the bounds or capacity guard is O(1) before `exit 136` and allocates no heap cell on the guard path | `arrGet`/`arrSet` compare the index against length; `arrNew`/`arrPush` compare capacity/length; `bufNew`/`bufByte`/`bufSetByte`/`bufPushByte`/`bufAppendBytes` compare length, capacity, pointer, or value bounds before any copy | a guard path allocates, or its cost grows with the container length before the trap |
| no-partial-write precheck | validation is O(1) for pointer/length/capacity checks plus O(n) embedded-NUL scan for path/environment inputs; `pathNormalize` computes needed length O(n) before writing; `stringToBytesR` checks capacity O(1) before copy; error paths write zero bytes to caller output | pinned wrapper and old path/bytes source validate before the write loops; capacity is compared before `pathWriteGo`/`bytesCopyGo`; NUL scans read the input only | an error path writes a caller output byte, or a precheck copies output bytes before failing |

No timing claim is derived or measured here; the constants are storage bounds
from the pinned layout and source.

## 9. Compatibility, registry amendments, and consolidation

Pinned modules `std/option`, `std/result`, `std/error`, `std/fallible`,
`std/array`, `std/buffer`, `std/map`, and `std/set` keep their module paths,
names, signatures, variants, trap behavior, and hashes unchanged. The
`talma_r1/test/old_roots_manifest.tsv` 33-entry pin remains unchanged, and
`talma_r4` does not edit `talma_prereqs/STRUCTURE-REGISTRY.md` or
`talma_prereqs/POLICY.md`.

The following registry amendment fields are recorded for consolidation in
`talma_r10`:

| structure | amendment fields for `talma_r10` |
|---|---|
| `Option A` | keep the module, type, variants `Some`/`None`, constructors `some`/`none`, immutable mutability, and pattern-match accessor contract; record `talma_r4` probe evidence and the no-direct-generic-field-accessor surface rule; keep `(pending)` algorithm/accessor scope resolved by this record and any future non-allocating carrier trigger |
| `Result A E` | keep the module, type, variants `Ok`/`Err`, constructors `ok`/`err`, immutable mutability, and pattern-match accessor contract; record `talma_r4` wrapper fixture evidence and the error-channel compatibility statement |
| `Error` | keep the eight pinned variants and payload shapes; record `talma_r4` variant usage and no-addition statement; record item 5 variant-gap ownership and trigger for malformed JSON, schema mismatch, and numeric parse/format failures |
| `fallible wrappers` | keep the module path, all 21 wrapper names, argument order, precondition order, sentinel-to-error mapping, errno capture, no-partial-write contract, and no-call-on-precondition-failure rule; record `talma_r4` mapping and precondition-order evidence; keep old sentinel signatures pinned |
| `Array` | keep the module, type, operations, explicit `arrFree`, `i64` elements, bounds/capacity `exit 136` traps, and maximum length `1152921504606846975`; record `talma_r4` trap evidence and the no-recovery-channel statement |
| `Buffer` | keep the module, type, operations, explicit `bufFree`, byte elements, bounds/capacity `exit 136` traps, maximum length `4294967287`, and conversion `Result` channels; record `talma_r4` trap evidence and no-partial-write conversion evidence |
| `Map K V` | keep the immutable persistent mutability class, `Option` missing-key contract, equal-key single-entry update, and absent-remove unchanged contract; record `talma_r4` recoverable channel evidence; keep the algorithm verdict provisional pending `talma_r5` |
| `Set K` | keep the immutable persistent mutability class, membership `i64` contract, equal-key single-entry insert, and absent-remove unchanged contract; record `talma_r4` recoverable channel evidence; keep the algorithm verdict provisional pending `talma_r5` |
| `sort` | keep the consumer contract over `Array` and the caller comparator total-order contract; record that `talma_r4` adds no sort failure channel and that comparator inconsistency remains a caller contract error pending no algorithm change; keep the `Array` migration constraint |

Map and Set algorithm verdicts remain provisional pending `talma_r5`. No new
module under `talma_prereqs/lib/` is added in `talma_r4`.

## 10. Compiler-change trigger and falsifiers

Selected option (a) needs no compiler change. The `talma_r9` compiler-change
trigger is not fired by `talma_r4`: a compiler change would be required only if
a named `bjq`, `bdu`, `bfd`, or `bgrep` fixture cannot express its recovery
path through the pinned `Option`, `Result`, `Error`, and `std/fallible`
surfaces, or requires a trap-to-recovery channel, a new accessor form, or a new
tagged type that cannot be supplied by a library-only contract under a later
API tier and registry row. If that trigger fires, `talma_r9` enters one bounded
compiler contract change with the standard P -> A -> B -> C fixed-point chain
and a new seed and hash; `talma_r4` does not implement it. The compiler-change
trigger would reopen this decision if a probe using the selected option fails a
named tool fixture's failure contract or requires a compiler-provided channel.

Falsifiers for the selected decision and contract:

- A wrapper loses a sentinel distinction or changes an existing pinned old
  signature.
- A trap returns a recoverable value without an error channel.
- A recoverable operation allocates or reports failure outside the recorded
  contract.
- An existing `std/fallible` mapping fixture fails.
- A precondition order changes.
- An error-path output buffer is modified.
- A validator mutation of the selected option, trap/recoverable clause,
  precondition-order clause, sentinel mapping clause, no-partial-write clause,
  error-variant relation, falsifier token, named tool requirement,
  `talma_r10` registry amendment, or `talma_r9` trigger passes
  `decision_check.py`.
- Any diff appears in a pinned old-root module, `talma_prereqs/POLICY.md`,
  `talma_prereqs/STRUCTURE-REGISTRY.md`, the `talma_r4` byte-identical compiler
  source and seed, or a frozen prior tier record.

## 11. Non-claims

`talma_r4` makes no item 5 library claim, no JSON parser or serializer claim,
no float type or operation claim, no phase-2 tool benchmark or performance
claim, no compiler or pinned-root change claim, no new `.talma` module under
`talma_prereqs/lib/` claim, no quiet-machine timing claim, no compile-time
scaling claim, and no new `Error` variant implementation claim. It does not
settle map and set algorithm verdicts, view or slice semantics, deep-stack
strategy, single-sourced compiler ownership, phase 2 tools, item 6 primitives,
concurrency, regions, or compiler self-modularization.
