# Numeric and float model and comparator total order

**Status:** frozen by `talma_r2`. This record freezes the numeric and float
model statement and the comparator total-order contract from
`talma_prereqs/ARC-PROPOSAL.md` §7. `talma_r2` is a decision and probe tier.
It makes no compiler, library, runtime, or float implementation change, and it
makes no performance claim. The tier source and seed are byte-identical to
`talma_r1`, so no compile-time scaling set applies.

**Evidence labels.** A claim is measured when it names the command,
instrument, conditions, and output; derived when it names premises and the
step; hypothesis when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## 1. Status and scope

`talma_r2` settles two items required before phase 1 item 5: the numeric and
float model statement for the named tool requirements, and the total-order
contract for the named key domains over the existing pinned comparators and
ordered collections. The tier copies `talma_r1/src/compiler.talma` and
`talma_r1/frozen.clif` byte-identically, adds no module under
`talma_prereqs/lib/`, and edits no pinned root or comparator module. Its
fixtures check existing behavior of `cmpI64`, `cmpBytes`, `cmpString`,
`sortI64`, `sortBy`, `map`, `set`, and `array`. The tier records no runtime
benchmark row, no compile-time scaling set, and no performance claim.

Falsifier for the scope claim: any diff to a compiler source, seed, pinned
library module, assembler, driver, platform file, older gate or fixture, or
any new `.talma` module under `talma_prereqs/lib/`.

## 2. Named tool requirements

- `bdu` orders sizes, modes, and inodes and needs no floats.
- `bjq` needs a JSON number model and deterministic key ordering in item 5.
- `bfd` and `bgrep` consume ordering and comparison results from the same
  comparators and ordered collections.

Parsing and formatting belong to item 5. Floats enter only with a named tool
requirement. The plan records that `bdu` needs no floats, so the plan-level
ordering workload does not require a float representation in this arc.

## 3. Selected numeric and float option

**Selected option: option (a).** The integer model stays signed `i64` with
explicit arithmetic and boundary conventions, and floats are deferred to item
5 until a named tool needs them.

- **Rationale.** The measured and derived requirements in §2 are integer and
  byte ordering, sizes, modes, inodes, and JSON object member ordering. The
  pinned `std/compare`, `std/sort`, `std/map`, and `std/set` modules already
  implement the integer, byte, and string domains with no float operation.
  Item 5 owns a JSON number model; a fractional representation enters only if
  a named tool requirement or the `bjq` JSON number model needs it.
- **Rejected option (b):** an IEEE-754 binary model selected only with a
  named tool need. Option (b) requires recorded width, rounding, `NaN`,
  signed zero, infinity, comparison, equality, and total-order rules plus a
  bounded `talma_r9` trigger. It is rejected for `talma_r2` because no named
  tool needs floats. If option (b) is later selected, all of those fields and
  a bounded `talma_r9` trigger are required before implementation; a partial
  record without width, rounding, `NaN`, signed zero, infinity, comparison,
  equality, and total-order rules is invalid.
- **Rejected option (c):** another integer width or a decimal model selected
  only with a named tool requirement. No named tool requires a different
  integer width or a decimal model at this tier.

`talma_r2` adds no float type and no float operation. The item-5 float
parsing and formatting boundary is recorded here: float parsing, float
formatting, and a float representation belong to item 5 only when a named tool
needs them, and any required compiler float type enters `talma_r9` only with
that named tool requirement, the option (b) fields above, and a bounded
fixed-point plan.

**Trigger for revisiting floats or `talma_r9`:** a named tool requirement from
`bdu`, `bjq`, `bfd`, or `bgrep` that integer `i64` ordering cannot satisfy,
the item 5 JSON number model requiring non-integer values, or a recorded
decision that needs a compiler-level numeric type. `talma_r9` is entered at
most once and only when the recorded requirement has no library-only contract.

Falsifier for the option selection: a named tool requirement that needs
fractional, `NaN`, signed-zero, or infinity values for ordering or JSON
numbers; then this decision is reopened at item 5 or at the `talma_r9` entry
check with the named requirement.

## 4. Integer model and boundary conventions

- **Range (derived).** `i64` is a 64-bit signed two's-complement integer. Its
  range is -2^63 through 2^63-1, that is -9223372036854775808 through
  9223372036854775807. The premise is the language `i64` type and the emitted
  signed comparisons; the step is two's-complement signed width 64.
- **Signed comparison (derived and measured).** `cmpI64` returns -1 when
  `a < b`, 1 when `a > b`, and 0 when `a = b`, using signed `icmpLt` and
  `icmpGt`. The measured fixture `talma_r2/test/cmp_i64_props.talma` checks
  negative, zero, minimum, and maximum values and the pair axioms over the
  full range anchors.
- **Minimum and maximum boundary (measured).** The fixture constructs the
  `i64` minimum at runtime as `(isub (isub 0 9223372036854775807) 1)` and
  compares it with `minimum + 1`, negative values, zero, positive values,
  `maximum - 1`, and `maximum`. The fixture checks `minimum < minimum + 1 < -1
  < 0 < 1 < maximum - 1 < maximum`.
- **Known literal constraint (measured and carried).** The lexer and literal
  path do not represent the decimal `i64` minimum literal; the strings and
  collections records carry this as the `i64`-min literal fixture defect.
  `talma_r2` fixtures construct the minimum with runtime arithmetic and avoid
  the decimal minimum literal. No lexer or literal change is made.
- **Overflow and arithmetic boundary conventions (derived).** `cmpI64`
  compares directly with signed `icmpLt` and `icmpGt` and performs no
  subtraction, so its ordering is defined across the full `i64` range with no
  comparison overflow. Callers that derive an ordering key by subtracting
  operands take on arithmetic overflow behavior outside this comparator
  contract; fixtures use direct comparison and sign tests. `sortI64` and
  `sortBy` return the array unchanged when its length exceeds
  1152921504606846975 (2^60-1), which keeps the heap index arithmetic inside
  `i64`. `talma_r2` changes no arithmetic or compiler behavior.
- **No arithmetic change (derived).** The source and seed are byte-identical
  to `talma_r1`; no arithmetic operation, trap, or compiler path changes.

Falsifier for the integer model: a value in the signed `i64` range whose
`cmpI64` sign contradicts signed integer order; a minimum or maximum boundary
mismatch in the fixture; or a diff to compiler arithmetic or literal handling.

## 5. Comparator total-order contract

The contract applies to the named key domains and to the consumers
`sortBy`, `map`, and `set`. All comparators are deterministic pure functions.

### 5.1 `cmpI64`

- **Irreflexivity of strict order and reflexivity of equality:** for every
  `a`, `cmpI64 a a` returns 0.
- **Antisymmetry:** for every `a`, `b`, `cmpI64 a b = -cmpI64 b a`.
- **Transitivity:** for every `a`, `b`, `c`, if `cmpI64 a b <= 0` and
  `cmpI64 b c <= 0`, then `cmpI64 a c <= 0`; strict transitivity holds for
  `< 0` pairs.
- **Equality consistency:** `cmpI64 a b = 0` if and only if `a` and `b` are
  equal signed `i64` values.
- **Ordering anchors:** negative, zero, minimum, and maximum values follow
  signed order; the canonical result is -1, 0, or 1.
- **Determinism:** repeated calls on the same operands return the same result.

### 5.2 `cmpBytes`

- **Unsigned byte lexicographic order:** each byte is read as an unsigned
  value `0..255`; the first unequal byte decides the result by unsigned byte
  value. The high-byte boundary `0xFF > 0x00` holds.
- **Empty and nonempty:** two empty ranges compare equal; an empty range
  precedes a nonempty range and a nonempty range follows an empty range.
- **Prefix and shortlex:** when one range is a prefix of the other, the
  shorter range precedes the longer range; unequal lengths with a shared
  prefix follow the same rule.
- **Embedded NUL:** byte value 0 is data and does not terminate the
  comparison; it participates as the smallest byte value.
- **Equality:** equal lengths with equal bytes compare 0, including distinct
  buffers with equal contents and ranges of length 0.
- **Preconditions and traps:** a negative length or a null pointer with a
  positive length traps with `exit 136`; a null pointer with length 0 is
  allowed and compares as an empty range. No byte is read past the stated
  length.

### 5.3 `cmpString`

- **Unsigned UTF-8 byte order:** `cmpString` compares the UTF-8 byte
  sequences of its operands as unsigned bytes, using the same lexicographic,
  prefix, and shortlex rules as `cmpBytes`.
- **Empty, prefix, and multibyte:** empty strings compare equal; an empty
  string precedes a nonempty string; a prefix precedes its extension;
  multibyte UTF-8 sequences order by unsigned byte value.
- **Equality:** equal byte sequences compare 0.
- **No normalization or collation:** distinct encodings such as precomposed
  and decomposed scalar forms remain distinct keys and compare by their UTF-8
  bytes; case or locale collation is not applied.
- **Preconditions:** operands are valid `String` values. `cmpString` performs
  no runtime UTF-8 validation and no bounds access beyond `stringLen` and
  `stringByte`; a caller that builds a `String` from arbitrary bytes must
  validate the bytes first. `stringCopy` remains unchecked as recorded in the
  strings closure.

### 5.4 Comparator result contract for `sortBy`, `map`, and `set`

- **Canonical result:** the canonical comparator result is -1, 0, or 1. The
  pinned consumers rely on the sign only: a negative result places the left
  operand before the right, a positive result places it after, and a zero
  result means equal keys. Same-sign out-of-range values such as -2 or 2 are
  accepted as negative or positive by the consumers; fixtures check this
  boundary. A zero result for unequal keys violates equality consistency and
  is a caller contract error.
- **Equal-key equivalence:** comparator result 0 defines key equivalence for
  `map`, `set`, and `sortBy`. For `map`, inserting an equivalent key updates
  the value and keeps a single entry; the previous map value remains
  unchanged because the map is persistent. For `set`, inserting an equivalent
  key keeps a single membership entry and returns the existing set unchanged.
- **Missing keys:** `mapLookup` returns `None` for a missing key, and
  `mapRemove` and `setRemove` return the input map or set unchanged when the
  key is absent. `setContains` returns 0 for an absent key and 1 for a
  present key.
- **Remove behavior:** removing a present key removes exactly one equivalent
  entry and leaves all other entries reachable; the previous map or set value
  is unchanged.
- **`sortBy` tie-break and stability:** the pinned `sortBy` is an in-place
  heap sort. It makes no stable-sort promise for keys with comparator result
  0; equal-key order may change, and the contract is multiset preservation
  plus ordered output under the comparator. A caller that needs a
  deterministic total order on equal primary keys supplies a tie-break
  comparator that compares a secondary key before returning 0. The fixture
  checks multiset preservation for an always-equal comparator and ordered
  output for a tie-break comparator.
- **Inconsistent or partial comparators:** a comparator that violates
  irreflexivity, antisymmetry, transitivity, or equality consistency is a
  caller contract error. The consequence on the pinned modules is an
  ambiguous lookup or duplicate key result, or output that is not ordered
  under the comparator; the operations remain memory-safe and do not trap on
  comparator inconsistency. The property fixtures use a consistent comparator;
  the fire-on-fault arms use an inconsistent comparator and require the
  property check to fail.

### 5.5 Required axioms and property checks

The property fixtures check:

1. irreflexivity and equality reflexivity, antisymmetry, transitivity, and
   equality consistency for `cmpI64`;
2. unsigned byte lexicographic order, empty, prefix, shortlex, high-byte,
   embedded-NUL, and equality cases for `cmpBytes`;
3. empty, prefix, multibyte UTF-8 byte order, equality, no normalization,
   and no collation for `cmpString`;
4. tie-break and equal-key multiset behavior for `sortBy`;
5. lookup hit and miss, equal-key insert and update single-entry behavior,
   remove, and absent remove for `map` and `set`;
6. comparator agreement between direct comparison and ordered operations for
   `i64` and `String` keys, and for `bytes` keys through `sortBy`;
7. malformed comparator outputs with same-sign values 2 and -2, and
   equal-key and missing-key boundaries.

## 6. Boundary and malformed-input statements

- **Equal keys:** map insert of an equal key updates one entry; set insert of
  an equal key keeps one entry; sortBy with equal keys preserves the multiset.
- **Missing keys:** map lookup returns `None`; map and set remove return the
  input unchanged; set membership returns 0.
- **Duplicate keys:** repeated equal-key inserts keep a single map entry or
  set entry; duplicate array values are preserved as a multiset by sorting.
- **Empty and single inputs:** empty map and set return `None` or 0 for
  lookup; empty and single-element arrays return the same array handle and
  data pointer from sorting; empty buffers and strings compare equal.
- **Large inputs:** sorting guards lengths above 1152921504606846975 by
  returning the array unchanged; fixtures use bounded sizes under the 4 GB
  compile and run caps. No large-input timing claim is made.
- **Null pointer and negative length traps:** `cmpBytes` traps with `exit
  136` for a negative length on either operand and for a null pointer with a
  positive length; null pointers with zero length compare as empty ranges.
- **Malformed comparator outputs:** same-sign out-of-range results -2 and 2
  are accepted by sign-only consumers and checked by fixtures; result 0 for
  unequal keys or an inconsistent ordering violates the caller contract and
  can produce ambiguous lookup or unordered output. The property check
  requires failure under a scratch inconsistent comparator.
- **Float-model boundary statement:** `talma_r2` implements no float type,
  no float operation, no float parser, and no float formatter. No float
  rounding, `NaN`, signed-zero, infinity, or equality claim is made beyond
  the option (b) fields recorded in §3 for a future named need.

## 7. Derived complexity and evidence

All bounds below are derived from the pinned module source and are separate
from fixture results. The fixtures are correctness checks, not timing claims.
No performance claim is made, so no runtime timing record applies.

| operation | derived bound | premises and step | falsifier |
|---|---|---|---|
| `cmpI64` | `O(1)` | two signed comparisons and returns; no loop or allocation | an operation whose emitted body has a loop or allocation |
| `cmpBytes` | `O(min(aLen, bLen))` worst case, one byte pair per iteration | `cmpBytesGo` recurses on equal bytes and returns at the first unequal byte or end; prefix cases stop at the shorter length | a comparison reads a byte beyond `min(aLen, bLen)` or runs faster than one step per compared byte |
| `cmpString` | `O(min(aLen, bLen))` worst case, one `stringByte` pair per iteration | `cmpStringGo` uses the same recursion as `cmpBytesGo` over string bytes | a comparison reads beyond the shorter string or skips a byte position |
| `sortI64` | `O(n log n)` comparisons, in-place, no allocation | heap build and `n` extractions; each sift follows one root-to-leaf path of height `O(log n)` | a fixture with sorted, reverse, or duplicate input produces non-ordered output or exceeds the pinned array length guard behavior |
| `sortBy` | `O(n log n)` comparator calls, in-place, no allocation | same heap shape as `sortI64`; each sift comparison calls the caller comparator | a comparator call count grows superlinearly on a balanced heap shape or sort output is unordered under a consistent comparator |
| `map` lookup, insert, remove | `O(log n)` comparator calls under the AVL height contract | AVL balance keeps height `O(log n)`; each operation follows one search path and rebalances path nodes | an operation follows more than `O(log n)` nodes, loses height balance, or returns an inconsistent entry on a consistent comparator |
| `set` contains, insert, remove | `O(log n)` comparator calls under the AVL height contract | same AVL shape as `map` | an operation follows more than `O(log n)` nodes, loses height balance, or returns an inconsistent membership on a consistent comparator |

Measured evidence in `talma_r2/test/` is limited to fixture exit status,
trap exit 136, and property-pass output under the gate. Comparator fixtures
are correctness checks, not timing claims. Any future timing claim must follow
`docs/PERFORMANCE_DISCIPLINE.md` with commands, machine, caps, `N`, variance,
and instrument limits; otherwise the record states no performance claim.

Falsifier for the derived evidence record: a fixture violation, a trap exit
other than 136 for the recorded negative-length or null-pointer preconditions,
or any timing claim without the full performance-discipline record.

## 8. Compatibility and registry amendment

Pinned modules under `talma_stdlib/lib/std/`, `talma_collections/lib/std/`,
and `talma_platform/`, and the frozen `talma_prereqs/STRUCTURE-REGISTRY.md`,
are not edited by `talma_r2`. The following registry amendments are recorded
for consolidation in `talma_r10`; the registry file keeps its frozen r1 text
until that consolidation.

| structure | field | amended value consolidated in `talma_r10` |
|---|---|---|
| `compare` | algorithm verdict | frozen contract: pure comparator functions with no allocation; `cmpI64` signed total order, `cmpBytes` unsigned byte lexicographic total order with `exit 136` preconditions, `cmpString` unsigned UTF-8 byte total order with no normalization or collation |
| `compare` | evidence | `(measured)` r2 property and boundary fixtures in `talma_r2/FREEZE_READINESS.md`; `(derived)` `O(1)` and `O(min(len))` bounds in `talma_prereqs/NUMERIC-COMPARATOR.md` §7 |
| `compare` | replacement trigger | a named tool need requiring another comparator domain or a change to the total-order contract; a measured equal-key inconsistency; owner `talma_r2` or item 5 |
| `sort` | algorithm verdict | frozen contract: in-place heap sort `O(n log n)`, no allocation, caller comparator sign contract with canonical -1/0/1 and sign-only acceptance; no stable-sort promise, equal-key multiset preservation; lengths above 1152921504606846975 return the array unchanged |
| `sort` | evidence | `(measured)` r2 sort fixtures in `talma_r2/FREEZE_READINESS.md`; `(derived)` `O(n log n)` comparator-call bound in `talma_prereqs/NUMERIC-COMPARATOR.md` §7 |
| `sort` | replacement trigger | a comparator contract change, a stable-sort requirement from a named tool, or an `Array` ownership change from `talma_r3`; owner `talma_r2` or `talma_r3` |
| `Map K V` | algorithm verdict | comparator contract fields frozen: equal-key equivalence by comparator result 0, single-entry update, missing-key `None`, absent remove returns the input unchanged, sign-only comparator consumers; the AVL algorithm shape verdict stays provisional pending `talma_r5` |
| `Map K V` | evidence | `(measured)` r2 map fixtures in `talma_r2/FREEZE_READINESS.md`; `(measured)` c5 AVL correctness and allocation; `(derived)` `O(log n)` comparator-call bound in `talma_prereqs/NUMERIC-COMPARATOR.md` §7; `(pending)` shape measurement in `talma_r5` |
| `Map K V` | replacement trigger | the `talma_r5` measurement trigger and an equal-key or missing-key inconsistency under the frozen comparator contract; owner `talma_r5` or `talma_r2` |
| `Set K` | algorithm verdict | comparator contract fields frozen: equal-key equivalence by comparator result 0, single-entry insert, absent remove returns the input unchanged, sign-only comparator consumers; the AVL algorithm shape verdict stays provisional pending `talma_r5` |
| `Set K` | evidence | `(measured)` r2 set fixtures in `talma_r2/FREEZE_READINESS.md`; `(measured)` c6 AVL fixtures; `(derived)` `O(log n)` comparator-call bound in `talma_prereqs/NUMERIC-COMPARATOR.md` §7; `(pending)` shape measurement in `talma_r5` |
| `Set K` | replacement trigger | the `talma_r5` measurement trigger and an equal-key or membership inconsistency under the frozen comparator contract; owner `talma_r5` or `talma_r2` |

Trigger for an item 5 float amendment or `talma_r9`: the named tool
requirement, JSON number model, or compiler type trigger in §3, recorded with
the required option (b) fields or the bounded `talma_r9` contract before
implementation.

## 9. Evidence and falsifiers

Evidence for this record is the r2 gate block in `talma_r2/check-step.sh` and
its `talma_r2/test/` fixtures and validator, recorded in
`talma_r2/FREEZE_READINESS.md`. The gate checks the decision-record tokens,
the string and byte property fixtures, the comparator trap fixtures, the sort
and map and set fixtures, the malformed comparator fixtures, the inconsistent
comparator fault arm, and the pinned module and old-root hashes.

Falsifier for each contract claim:

- a property fixture failure for `cmpI64`, `cmpBytes`, or `cmpString`;
- an order-dependent result on equal keys outside the recorded multiset rule;
- a map or set lookup, update, remove, or membership inconsistency on a
  consistent comparator;
- a malformed-boundary mismatch for same-sign results -2 and 2 or for
  missing keys;
- a missing option (b) float field if option (b) is later selected, or a
  float implementation claim without the recorded trigger and bounded
  compiler tier;
- a performance claim without the full `docs/PERFORMANCE_DISCIPLINE.md`
  record;
- a changed pinned module, old-root hash, frozen registry, or policy file.

## 10. Non-claims

No float implementation exists in `talma_r2`. The tier implements no float
type, float operation, float parser, or float formatter. It defines no new arithmetic semantics and changes no compiler
arithmetic behavior. It changes no pinned module, seed, compiler source, gate
inherited assertion, or old root. It makes no phase-2 benchmark or
performance claim and no compile-time scaling claim. It settles no storage,
failure-channel, view, deep-stack, or ownership decision, and it leaves every
later tier decision with its recorded owner in
`talma_prereqs/ARC-PROPOSAL.md` §7 and §8.2.
