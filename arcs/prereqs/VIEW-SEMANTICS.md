# View semantics decision

Status: current rule summary restored from
`pre-cleanup:arcs/prereqs/VIEW-SEMANTICS.md`. The full historical record is at
that path. The current strings model is in `arcs/strings/`.

## Selected option

`StringView` is an immutable borrowed byte range over a `String` owner. Slices
and boundary-aware views retain checked bounds and explicit ownership. A view
does not copy the owner's bytes.

The current string and collection modules use the existing `String` and
`StringView` names. A representation or owner-rule change requires a replacement
row in `arcs/prereqs/STRUCTURE-REGISTRY.md`.

The historical named consumers are `tajq` for JSON string and escape ranges,
`tadu`/`tafind` for path and name byte ranges, and `tagrep` for byte and string input
views. They require boundary checks without copying the input. No named
requirement selects a new `CoreType`/`Type` cell, view representation or tag,
view reuse or transmute, an `inline viewByte` change, or a new shared `std/pre`
module.

## Inherited byte-view contract

- A `String` is an immutable UTF-8 byte string.
- A `StringView` refers to a byte range in an owner. The owner must remain alive
  while the view is used.
- A view is immutable. An operation that needs mutation copies the required bytes
  into an owned `Buffer` or another explicit mutable value.
- A view can be passed as a borrowed argument. It cannot be stored as an owned
  public value after its owner's lifetime ends.
- Raw pointers used at the FFI boundary follow the same owner and release
  contract; they do not bypass checked view operations.

## Borrowed view lifetime and alias rules

- A view borrows its owner. Incrementing or dropping the view does not transfer
  ownership of the owner's bytes.
- A view and its owner may coexist as long as neither operation invalidates the
  owner's storage.
- A mutable transient cannot be exposed through a view after the transient's
  module scope ends.
- A matched arm or move that changes the owner must invalidate or release the
  old view according to the ownership contract; the compiler must not retain an
  unrecorded alias.
- A shared persistent value does not create a mutable alias. Copy-on-write or
  copy-versus-view behavior is explicit at the operation boundary.

## Checked bounds and overflow safety

- A slice records an offset and length within the owner's byte range.
- A negative offset or length, an offset beyond the owner, or a length beyond
  the remaining owner bytes traps under the recorded boundary contract.
- Bounds arithmetic is checked before a pointer is formed. The addition or
  multiplication used to compute a range cannot overflow a valid range.
- A null pointer with a positive length is invalid. A null pointer with length
  zero is allowed only where the boundary contract defines an empty range.
- No safe view operation reads or writes past the stated range.

## Boundary-aware scalar slicing contract

- Byte slicing uses byte offsets. A byte view can split a UTF-8 scalar unless
  the operation explicitly requires scalar boundaries.
- Scalar-aware operations validate the range before decoding. An incomplete or
  invalid scalar is an error under the strings contract.
- Boundary helpers have explicit names and result contracts in the strings
  model. A helper cannot silently normalize, replace, or drop invalid bytes.
- Empty ranges are valid at the owner boundary and have length 0.

The historical boundary-helper prototype defines these library operations over
`viewDecodeAt` and `viewValid`; they are not new compiler builtins. Their names,
signatures, and failure channels are part of the restored rule record:

| helper | signature | failure channel and behavior |
|---|---|---|
| `viewBoundaryAt` | `(v StringView) (i i64) -> i64` | returns `1` for a valid UTF-8 scalar boundary and `0` for a negative, past-length, continuation-start, truncated-tail, invalid-UTF-8, or non-boundary index; no trap or allocation |
| `viewBoundaryScan` | `(v StringView) -> i64` | returns the scalar count for a valid view, `0` for empty, and `-1` for invalid UTF-8, a continuation start, a truncated tail, or another decode failure; no trap or allocation |
| `viewBoundarySlice` | `(v StringView) (off i64) (len i64) -> StringView` | checks bounds in the recorded order and requires both endpoints to be scalar boundaries; range, negative, overflow, or boundary failure exits 136, invalid UTF-8 exits 137 |

The prototype accepts RFC 3629 noncharacters such as U+FFFE and U+FFFF and
performs no normalization, case folding, locale comparison, or collation.
The slice guard checks negative offset and length, offset past the view, and
length past the remaining bytes before forming a range. It computes the end
from the remaining length rather than using unchecked `off + len`; invalid
UTF-8 is checked before slicing, and both endpoints must be scalar boundaries.
`viewBoundaryAt` is a non-allocating predicate and `viewBoundaryScan` is a
non-allocating sentinel-returning scan. They read only within `view_len`.

Historical fixtures and exact allocation and trap records are at
`pre-cleanup:arcs/prereqs/VIEW-SEMANTICS.md` and
`pre-cleanup:tiers/talma_r6/RESULTS.md`.

## Copy-versus-view contract

- A view operation borrows and does not copy.
- An owning operation copies when the caller needs an independent value or when
  the source storage can be mutated or released while the result remains live.
- A conversion from `String` to owned bytes names whether it copies or transfers
  ownership. A conversion from a view to owned bytes copies the selected range.
- A public API cannot return a view into a temporary owner. The caller receives
  an owned value or an explicit owner handle instead.
- `stringCopy` remains the unchecked copy operation; `stringCopyValid` is the
  validating boundary copy and traps exit 136 for a negative or excessive
  length and exit 137 for invalid UTF-8. A raw `stringCopy` result has unknown
  validation status until `stringValid` or `bytesValid` returns `1`.
- View-to-`String` materialization is explicit through a copy operation. It is
  not an implicit view operation. Buffer and array copies produce independent
  storage and do not retain the source owner.

## Deep and partial view representation

The inherited representation is flat. Each view holds the root owner pointer,
its own bytes pointer, and its own length; there is no parent-view chain.
Nested views increment the root owner reference directly. Dropping a view
releases its view cell and its owner reference, not a chain of parent views.

`stringSlice` and `viewSlice` are O(1) construction operations: they allocate a
40-byte view cell and retain the owner, without copying payload bytes. A
boundary scan visits each scalar once and is O(n) time with O(1) auxiliary
space; `viewBoundaryAt` and boundary-aware slicing include validation and are
O(n) before the O(1) slice operation. A chain of `d` nested views allocates `d` 40-byte view cells over the run and
holds `d` owner references, with no per-level payload copy.

The historical depth-4096 probe built a bounded tail-recursive chain of view
cells over one 4-byte owner and released the chain. It exited 0 with
`MFL 4098 4098 0` and clean Valgrind output. The historical interposer and
Valgrind records are at `pre-cleanup:tiers/talma_r6/RESULTS.md`. They are
bounded historical evidence, not a new measurement or a claim that every depth
is safe. The current decision does not add a general region, bulk-lifetime, or
type-level linearity feature; those need a separate named requirement and
decision.

## Compiler-change trigger and falsifiers

A compiler change is required only when a named consumer cannot express the
required view lifetime or alias behavior through the existing library contract
and the missing condition is in the compiler's ownership or drop path. The
change needs the immediate-parent fixed-point check and positive and fire-on-fault
fixtures.

Falsifiers are a view that outlives its owner, an out-of-bounds read or write,
a bounds overflow, an invalid scalar accepted by a scalar-aware operation, an
unrecorded mutable alias, or a public view returned from a temporary owner. A
boundary helper that reads past `view_len`, accepts a continuation start or
truncated tail, changes inherited byte-view behavior, or performs normalization
or collation also falsifies the restored helper contract.

## Non-claims

This decision adds no parser rewrite, no Unicode grapheme operation, no regex or
glob library, and no general reuse or timing claim. It does not change compiler
source or the seed.
