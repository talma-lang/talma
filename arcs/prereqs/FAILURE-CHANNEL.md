# Collection failure channel

Status: current rule summary restored from
`pre-cleanup:arcs/prereqs/FAILURE-CHANNEL.md`. The full historical proposal and
closure records remain at `pre-cleanup:arcs/prereqs/ARC-PROPOSAL.md` and
`pre-cleanup:arcs/prereqs/ARC-CLOSURE.md`.

## Selected option

Use `Option` for missing keys and membership absence, and `Result` for fallible
operations. Existing trapping accessors retain their recorded exit behavior
where the contract requires a trap. A wrapper converts a sentinel or boundary
failure into an `Error` without changing the underlying operation's precondition
order.

The current wrapper modules are `collections/lib/std/fallible.talma` and
`platform/lib/std/plat/fallible.talma`.

## Failure channel contract

- A missing key returns `None`; a failed fallible operation returns `Err` with an
  `Error` value.
- A successful operation returns `Some` or `Ok` with the value produced by the
  underlying operation.
- A trapping accessor traps only under its recorded precondition. It does not
  silently turn a programming error into a successful result.
- A wrapper preserves the underlying operation's output on success and maps the
  recorded failure sentinel to the corresponding error variant on failure.
- A caller cannot observe a partial result from a failed operation unless the
  operation explicitly defines a partial-write result.
- Raw pointers and `extern` declarations remain at the FFI boundary. The
  wrapper does not expand the safe public API to raw memory access.

The operation classes are distinct:

- Trapping `Array` and `Buffer` accessors retain exit 136 for their recorded
  bounds, capacity, byte-value, and length preconditions. `Array` uses the
  1152921504606846975 limit; `Buffer` uses 4294967287. These traps do not return
  `Option` or `Result`.
- Missing map keys and absent set membership use recoverable values. The 21
  fallible wrappers return `Ok` or `Err`; buffer conversions use `Result` for
  their recorded validation errors.
- Comparator inconsistency is a caller contract error for `sort`, `map`, and
  `set`. The pinned modules remain memory-safe but can produce ambiguous or
  unordered results.
- There is no catchable trap channel, trap-to-`Result` recovery, partial-write
  count, or new collection failure variant in this record. Malformed JSON and
  schema mismatch need a later named item-5 decision and registry row.

## Precondition order and sentinel-to-error mapping

The 21 pinned wrappers keep their own argument order, precondition order,
sentinel values, mapped `Error` variant, and errno capture. A wrapper
precondition failure returns `Err` without calling the old sentinel function or
libc. The order is wrapper-specific; the following table is the rule record
from `pre-cleanup:arcs/prereqs/FAILURE-CHANNEL.md`.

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

Combined cases pin the order: `readOnceR -1 0 -1` returns `InvalidHandle`
before buffer and capacity checks; `writeAllR` checks the handle before its
buffer and length; path, stat, environment, and directory wrappers check their
recorded argument rules before NUL and length checks; and `dirNextIntoR` and
`dirCloseR` reject invalid handles before output or capacity checks. A wrapper
must not change an existing sentinel mapping without a compatibility row and
a regression test.

## Error variants and no-partial-write behavior

The `Error` variants are registered in `arcs/prereqs/STRUCTURE-REGISTRY.md`:
`IoError(errnoValue)`, `InvalidArgument`, `EmbeddedNul`, `InvalidHandle`,
`OutOfRange`, `InsufficientCapacity`, `InvalidUtf8`, and `SizeLimit`.
`IoError` captures `lastError` for the recorded libc failures. The other
variants cover argument and pointer/length checks, NUL scans, invalid handles,
argument indices, capacity and length limits, and UTF-8 validation. No variant
is added or renamed by this restoration.

A new variant needs a named failure case and a payload contract. A payload
change requires a replacement registry row and wrapper tests. Malformed JSON,
schema mismatch, and numeric parse or format failures remain item-5 decisions;
they need a named `tajq` or later parsing workload, a registry amendment, and a
bounded error-variant change before implementation.

For operations that can write partially, the current contract does not add a
bytes-written count or a partial-write variant. A closed descriptor or an I/O
failure follows the recorded `IoError` path. A caller that needs a partial-write
count must name that requirement and record a new operation before implementation.

Buffer and path wrappers leave caller output buffers unchanged on every recorded
error. `writeAllR` retains the full-write contract: success returns `Ok 0` after
all bytes are written, a libc error returns `Err (IoError(lastError))`, `EINTR`
retries, and zero progress returns the recorded `IoError` after the old
`writeAll` returns `-1`. The historical no-partial-write fixtures snapshot the
output bytes before and after each error arm; see
`pre-cleanup:arcs/prereqs/FAILURE-CHANNEL.md` §6 and §7.

### Historical probe matrix

These are restored historical measurements, not new runs. Positive fixtures
required exit 0, `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, and clean
Valgrind output under the recorded 4 GB compile cap, 60 s compile cap, and 10 s
run cap:

| fixture | historical result and contract covered |
|---|---|
| `option_result_accessors.talma` | `MFL 15 15 0`; nested `Option`/`Result`, owned `String`, pattern consumption, and wrapper success/error arms |
| `map_channels.talma` | `MFL 21 21 0`; missing lookup, absent remove, equal-key update, and one-entry behavior |
| `set_channels.talma` | `MFL 9 9 0`; membership, absent remove, and duplicate insert |
| `error_variants.talma` | `MFL 12 12 0`; all eight variants and their payloads |
| `fallible_args_bytes.talma` | `MFL 35 35 0`; argument/byte sentinels and unchanged output on errors |
| `fallible_io.talma` | `MFL 82 82 0`; handle-first checks, open/read/write/close, and errno mapping |
| `fallible_env.talma` | `MFL 45 45 0`; unset, empty, value, NUL, capacity, and unchanged output |
| `fallible_path.talma` | `MFL 74 74 0`; all five path wrappers and output snapshots |
| `fallible_stat.talma` | `MFL 37 37 0`; stat/lstat success, preconditions, ENOENT, and old `Stat` drop |
| `fallible_dir.talma` | `MFL 52 52 0`; directory open/iterate/close, end `None`, handles, and errno |
| `no_partial_write.talma` | `MFL 101 101 0`; unchanged output across wrapper errors and the full-write limit |

Trap fixtures exit 136 with `ulimit -c 0`; they are not Valgrind-clean arms.
The interposer counts libc `malloc` and `free`, not non-libc storage or field
attribution. Valgrind cannot see an RC imbalance that nets to zero. Full
commands, host metadata, and trap rows are at
`pre-cleanup:arcs/prereqs/FAILURE-CHANNEL.md` §7.

## Derived cell allocation and complexity

A wrapper adds only the allocation required by its `Option`, `Result`, or
`Error` value. It does not add a hidden allocation for every call. A platform
`Stat` result retains its registered one-cell layout and allocation contract;
any change to that layout requires a new measurement and registry row.

The complexity of a wrapper is the underlying operation's complexity plus the
constant work of validating and constructing its result. A performance claim
needs the named workload, output equality, peer conditions, and instrument
limits in `docs/PERFORMANCE_DISCIPLINE.md`.

## Compatibility and regression checks

Existing public names and sentinel behavior remain stable unless a replacement
row is recorded. A compatibility change names the affected modules and the
fixtures that distinguish the old and new behavior.

Each changed wrapper keeps a positive arm and a fire-on-fault arm. The fault arm
induces the wrong sentinel, missing precondition, invalid handle, invalid UTF-8,
or insufficient-capacity case and expects rejection. Compile or link failure is
not counted as a rejected runtime arm when a runtime result is expected.

## Compiler-change trigger and falsifiers

A compiler change is required only when a named consumer cannot express the
required failure behavior through the existing library contract and the missing
condition is in the compiler's ownership or error representation.

Falsifiers are a missing-key result that returns a value, a failed operation
that returns `Ok`, a sentinel mapped to the wrong `Error`, a changed precondition
order, an unrecorded partial-write result, or a compiler change without the
required fixed-point and behavioral evidence.

## Non-claims

This decision adds no JSON parser or serializer, no float operation, no regex or
glob library, and no phase-2 tool benchmark. It makes no timing claim and does
not change compiler source or the seed.
