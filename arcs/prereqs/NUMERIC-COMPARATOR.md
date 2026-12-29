# Numeric and comparator model

Status: current rule summary restored from
`pre-cleanup:arcs/prereqs/NUMERIC-COMPARATOR.md`. The full historical record is
at that path. Current comparator modules are `collections/lib/std/compare.talma`
and `collections/lib/std/sort.talma`.

## Selected numeric model

The integer model is signed `i64` with explicit arithmetic and boundary
conventions. The current modules implement integer, byte, and string ordering
with no float operation.

Floats are deferred until a named tool needs them. A fractional representation
enters only with a named tool requirement or the `tajq` JSON number model. A
float decision must record width, rounding, `NaN`, signed zero, infinity,
comparison, equality, and total-order rules before implementation. A partial
float record is invalid.

A different integer width or a decimal model also needs a named tool
requirement. No such requirement is recorded in the current plan.

## Integer model and boundary conventions

- `i64` is a 64-bit signed two's-complement integer. Its range is -2^63 through
  2^63-1, that is -9223372036854775808 through 9223372036854775807.
- `cmpI64` returns -1 when `a < b`, 1 when `a > b`, and 0 when `a = b`, using
  signed `icmpLt` and `icmpGt`.
- The minimum and maximum boundaries are checked with negative, zero, positive,
  minimum, and maximum values. The decimal minimum literal is not required by
  the fixture; the minimum is constructed with runtime arithmetic.
- `cmpI64` performs no subtraction. Its ordering is defined across the full
  `i64` range without comparison overflow.
- Callers that derive an ordering key by subtracting operands take on arithmetic
  overflow behavior outside this comparator contract. Fixtures use direct
  comparison and sign tests.
- `sortI64` and `sortBy` return the array unchanged when its length exceeds
  1152921504606846975 (2^60-1), keeping heap index arithmetic inside `i64`.
- No arithmetic operation, trap, or compiler path changes when only the
  comparator contract is documented.

## Comparator total-order contract

The contract applies to `cmpI64`, `cmpBytes`, `cmpString`, and the consumers
`sortBy`, `map`, and `set`. Comparators are deterministic pure functions.

### `cmpI64`

- Irreflexivity of strict order and reflexivity of equality: `cmpI64 a a` is 0.
- Antisymmetry: `cmpI64 a b = -cmpI64 b a`.
- Transitivity: if `cmpI64 a b <= 0` and `cmpI64 b c <= 0`, then
  `cmpI64 a c <= 0`; strict transitivity holds for `< 0` pairs.
- Equality consistency: `cmpI64 a b = 0` exactly when the signed values are
  equal.
- Ordering anchors: negative, zero, minimum, and maximum values follow signed
  order; the canonical result is -1, 0, or 1.
- Determinism: repeated calls on the same operands return the same result.

### `cmpBytes`

- Bytes are read as unsigned values `0..255`; the first unequal byte decides the
  result by unsigned byte value. The high-byte boundary `0xFF > 0x00` holds.
- Two empty ranges compare equal. An empty range precedes a nonempty range.
- When one range is a prefix of the other, the shorter range precedes the
  longer range. Unequal lengths with a shared prefix follow the same rule.
- Embedded NUL is data and does not terminate the comparison. It is the smallest
  byte value.
- Equal lengths with equal bytes compare 0, including distinct buffers and
  zero-length ranges.
- A negative length or a null pointer with a positive length traps with exit
  136. A null pointer with length 0 is allowed and compares as an empty range.
  No byte is read past the stated length.

### `cmpString`

- String ordering uses unsigned UTF-8 bytes and the same prefix rule as
  `cmpBytes`.
- String comparison does not normalize, case-fold, or apply collation.
- Invalid UTF-8 is a boundary error under the strings contract; it is not
  silently replaced during comparison.
- Equal byte sequences compare 0; distinct valid strings with different bytes
  have a deterministic nonzero result.

### Consumers

`sortBy`, `map`, and `set` require a total order over their key domain. A
comparator that returns inconsistent signs for equal values, violates
antisymmetry, or violates transitivity makes the consumer result invalid. The
property checks cover reflexivity, antisymmetry, transitivity, equality
consistency, ordering anchors, embedded NUL, empty and nonempty ranges, and the
signed `i64` boundaries.

### Comparator result and consumer contract

The canonical comparator result is `-1`, `0`, or `1`. The pinned consumers use
only its sign: negative places the left key before the right key, positive
places it after, and zero means equal keys. Same-sign values such as `-2` and
`2` are accepted by the consumers, but a zero result for unequal keys violates
the caller contract.

Comparator result zero defines key equivalence:

- `map` insert of an equivalent key replaces the value and keeps one entry;
  the previous persistent map remains unchanged.
- `set` insert of an equivalent key keeps one membership entry and returns the
  existing set.
- `sortBy` preserves the input multiset and produces ordered output, but makes
  no stable-sort promise for equal keys. A caller that needs deterministic
  equal-key order supplies a secondary tie-break comparator.
- `mapLookup` returns `None` for a missing key. `mapRemove` and `setRemove`
  return their input unchanged when the key is absent; `setContains` returns
  `0` for an absent key and `1` for a present key.

An inconsistent or partial comparator is a caller contract error. The pinned
modules remain memory-safe, but lookup can be ambiguous, duplicate keys can
result, or output can be unordered. Property fixtures use consistent
comparators and require failure under an inconsistent-comparator fault arm.

The required checks are signed-order axioms and anchors; unsigned byte order,
empty, prefix, shortlex, high-byte, embedded-NUL, and equality cases; UTF-8 byte
order without normalization or collation; sort tie-break and equal-key
multiset behavior; map/set lookup, equal-key update, remove, and absent-remove
behavior; direct-comparison agreement with ordered operations; and same-sign
out-of-range comparator results.

Historical fixtures and their exact commands are at
`pre-cleanup:arcs/prereqs/NUMERIC-COMPARATOR.md` and
`pre-cleanup:tiers/talma_r2/FREEZE_READINESS.md`. They are correctness evidence,
not timing evidence.

## Boundary and malformed-input statements

- Signed `i64` minimum and maximum are boundary anchors.
- Byte ranges reject negative lengths and invalid null/length combinations under
  the trap contract above.
- Strings use the UTF-8 validation rules in the strings model. No normalization
  or collation is added.
- Comparator failures are caller contract errors when the input violates the
  stated preconditions. The comparator does not hide a malformed input by
  returning an arbitrary ordering.
- Equal-key map insert updates one entry and set insert keeps one entry;
  duplicate array values remain a multiset under sorting. Empty and
  single-element arrays return the same array handle and data pointer from
  sorting. Empty maps and sets return `None` or `0` for lookup.
- `sortI64` and `sortBy` return the array unchanged above the recorded length
  guard, 1152921504606846975. Fixtures stay below the compile and run caps;
  no large-input timing claim is made.
- `cmpBytes` traps with exit 136 for a negative length or a null pointer with
  positive length. A null pointer with length zero compares as an empty range.
- Same-sign comparator results `-2` and `2` are accepted by sign-only
  consumers; result zero for unequal keys or an inconsistent ordering is a
  caller contract error.
- No float type, operation, parser, formatter, rounding, `NaN`, signed-zero,
  infinity, or equality claim is made. A float model needs a named tool
  requirement and a complete decision record.

## Derived complexity and evidence

These bounds are derived from the pinned module source, separately from the
historical correctness fixtures:

| operation | derived bound | premises and step | falsifier |
|---|---|---|---|
| `cmpI64` | `O(1)` | two signed comparisons and return; no loop or allocation | emitted body has a loop or allocation |
| `cmpBytes` | `O(min(aLen, bLen))` worst case | equal-byte recursion stops at the first unequal byte or the shorter length | a byte past the shorter range is read or a byte step is skipped |
| `cmpString` | `O(min(aLen, bLen))` worst case | same recursion over `stringByte`; unsigned UTF-8 bytes, no normalization | a byte past the shorter string is read or a position is skipped |
| `sortI64` | `O(n log n)` comparisons, in-place, no allocation | heap build plus `n` extractions; each sift follows one root-to-leaf path | sorted, reverse, or duplicate input is unordered or violates the length guard |
| `sortBy` | `O(n log n)` comparator calls, in-place, no allocation | same heap shape; each sift calls the caller comparator | comparison count grows superlinearly or consistent output is unordered |
| map lookup/insert/remove | `O(log n)` comparator calls under the AVL height contract | one search path and path rebalancing | more than `O(log n)` nodes, lost height balance, or inconsistent entry |
| set contains/insert/remove | `O(log n)` comparator calls under the AVL height contract | same AVL shape | more than `O(log n)` nodes, lost height balance, or inconsistent membership |

The historical r2 gate covers property fixtures, comparator traps, sort/map/set
fixtures, malformed comparator outputs, and an inconsistent-comparator fault
arm. Its evidence is at `pre-cleanup:tiers/talma_r2/FREEZE_READINESS.md` and
`pre-cleanup:arcs/prereqs/NUMERIC-COMPARATOR.md`. Current source is in
`collections/lib/std/` and current behavioral fixtures are under `tests/`.
These are correctness checks, not new timing measurements.

## Falsifiers and non-claims

Falsifiers are a value in the signed `i64` range whose `cmpI64` sign contradicts
signed integer order, a minimum or maximum boundary mismatch, a byte or string
ordering violation, an order violation in `sortBy`/`map`/`set`, or a compiler
arithmetic or literal-handling change without the required gate.

This decision adds no float type, float operation, normalization, collation, or
general-purpose numeric feature. It does not claim a timing result.
