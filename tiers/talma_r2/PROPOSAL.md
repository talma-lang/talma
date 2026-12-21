# talma_r2 proposal: numeric/float model and comparator total order

As-built record for the second tier of the representation and sequencing
prerequisite arc (`talma_prereqs/ARC-PROPOSAL.md` §8.2, `talma_r2` entry).
Baseline `main`: `6d571268f662076b6a55807214c4a26f9b1858e4`, working tree clean.
Parent seed: `talma_r1/frozen.clif`, 1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`. Parent
compiler source: `talma_r1/src/compiler.talma`, 12208 lines, 629075 bytes,
sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`.

**Evidence labels.** A claim is measured when it names the command,
instrument, conditions, and output; derived when it names premises and the
step; hypothesis when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, and decision

`talma_r2` freezes the numeric and float model statement and the comparator
total-order contract for the named key domains in
`talma_prereqs/NUMERIC-COMPARATOR.md`. It is a decision and probe tier. It
copies `talma_r1/src/compiler.talma` and `talma_r1/frozen.clif`
byte-identically, adds no `.talma` module under `talma_prereqs/lib/`, changes
no compiler, library, assembler, driver, or platform behavior, implements no
float type or float library, and makes no performance claim.

The selected numeric/float option is option (a): the signed `i64` integer
model stays with explicit arithmetic and boundary conventions, floats are
deferred to item 5 until a named tool needs them, and `talma_r2` adds no float
type or operation. The record covers `cmpI64`, `cmpBytes`, `cmpString`,
`sortBy`, `map`, and `set`, their boundary and malformed-input behavior, the
derived bounds and falsifiers, the registry amendment fields consolidated in
`talma_r10`, and the item 5 or `talma_r9` trigger for floats.

Scope as built: `talma_r2/{src/compiler.talma,frozen.clif,PROPOSAL.md,
FREEZE_READINESS.md,check-step.sh,test/}`,
`talma_prereqs/NUMERIC-COMPARATOR.md`, `.github/workflows/ci.yml`,
`README.md`, `BENCHMARKS.md`, `archive/README.md`,
`docs/PERFORMANCE_DISCIPLINE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, and
`docs/TOOL_LANGUAGE_PLAN.md`. `talma_r1/*`,
`talma_prereqs/ARC-PROPOSAL.md`, `talma_prereqs/POLICY.md`,
`talma_prereqs/STRUCTURE-REGISTRY.md`,
`talma_prereqs/lib/std/pre/README.md`, `talma_o6/*`, the three pinned old
roots, older tier directories, `talma_build.sh`, `assembler/`, and
`docs/history/` are unchanged.

## 2. Numeric and float model

`talma_prereqs/NUMERIC-COMPARATOR.md` records the named tool requirements:
`bdu` orders sizes, modes, and inodes and needs no floats; `bjq` needs a JSON
number model and deterministic ordering in item 5; `bfd` and `bgrep` consume
ordering results; parsing and formatting belong to item 5. The record selects
option (a), rejects option (b) and option (c) with their required fields and
falsifiers, records the `i64` range from -2^63 through 2^63-1, signed
comparison behavior, minimum and maximum boundaries, the `i64`-min literal
fixture constraint, and the overflow boundary conventions relevant to
ordering. It records the item-5 float parsing and formatting boundary and the
trigger for revisiting floats or entering `talma_r9`.

The record is derived from the pinned `std/compare`, `std/sort`, `std/map`,
and `std/set` source plus the measured r2 fixtures. It makes no float
implementation claim.

## 3. Comparator total-order contract

`talma_prereqs/NUMERIC-COMPARATOR.md` defines the total-order contract for
`cmpI64` (irreflexivity, antisymmetry, transitivity, equality consistency,
negative/zero/minimum/maximum ordering, determinism), `cmpBytes` (unsigned
byte lexicographic order, empty, prefix and shortlex, high-byte `0xFF > 0x00`,
embedded NUL, equality, negative-length and null-pointer `exit 136` traps),
and `cmpString` (unsigned UTF-8 byte order, empty, prefix, multibyte,
equality, no normalization or collation, valid-`String` preconditions). It
defines the comparator result contract for `sortBy`, `map`, and `set`:
canonical -1/0/1 with sign-only consumers, same-sign out-of-range values
accepted, equal-key single-entry update or insert, missing-key `None` or
unchanged input, heap-sort multiset behavior with no stable-sort promise, and
each inconsistent or partial comparator as a caller contract error. It also
records the derived bounds with falsifiers and the registry amendment fields
for `compare`, `sort`, `Map K V`, and `Set K` consolidated in `talma_r10`;
the `Map` and `Set` algorithm shape verdicts stay provisional pending
`talma_r5`.

## 4. Fixtures and gate plan

`talma_r2/test/` holds the decision validator and comparator property and
boundary fixtures:

- `decision_check.py` validates `talma_prereqs/NUMERIC-COMPARATOR.md`.
- `cmp_i64_props.talma` checks the `cmpI64` axioms, determinism, and
  negative/zero/minimum/maximum anchors with the minimum constructed at
  runtime.
- `cmp_bytes_props.talma` checks the `cmpBytes` empty, prefix, shortlex,
  unequal-length, unsigned high-byte, embedded-NUL, and equality cases.
- `cmp_bytes_trap_neg_a.talma`, `cmp_bytes_trap_neg_b.talma`,
  `cmp_bytes_trap_null_a.talma`, `cmp_bytes_trap_null_b.talma` check the
  negative-length and null-pointer `exit 136` traps.
- `cmp_string_props.talma` checks the `cmpString` empty, prefix, multibyte
  UTF-8 byte order, equality, no-normalization, and no-collation cases.
- `sort_props.talma` checks `sortI64` and `sortBy` empty, single, ascending,
  duplicate, minimum/maximum, agreement, tie-break, equal-key multiset,
  sign-only, and bytes-key cases.
- `map_props.talma` and `set_props.talma` check lookup hit and miss,
  equal-key single-entry insert or update, remove and absent remove,
  minimum/maximum keys, sign-only comparators, String keys, and
  no-normalization key distinction.
- `malformed_cmp_props.talma` checks map and set sign-only boundary behavior
  with -2 and 2, and equal-key and missing-key boundaries.

`talma_r2/check-step.sh` copies the `talma_r1/check-step.sh` body with the
inherited adaptations recorded in `talma_r2/FREEZE_READINESS.md` and appends
the R2 block. The standard chain builds parent `P` from
`talma_r1/frozen.clif`, `P` emits r2 source to `clif_A`, `A` emits to
`clif_B`, and `B` emits to `clif_C`; gate (5) reports `same` because compiler
source and no-flag emission are unchanged from `talma_r1`, and gate (8)
requires the fixed point `clif_B == clif_C`. The R2 block checks source and
seed identity, fixed-point and self-reproduction equality, zero marker and
prelude, no top-level `use` or `export`, decision-record validation, positive
and fire-on-fault comparator fixture arms, before-failing parent r1 absence,
pinned hashes, and unchanged r1 and prerequisite records.

## 5. Measurement and non-claims

`talma_r2` is a decision and probe tier. Compiler source and seed are
byte-identical to `talma_r1`, so no runtime or compiler-pass complexity
changes, no compile-time scaling set applies, and no runtime benchmark row is
added. Comparator fixtures are correctness checks with derived bounds in
`talma_prereqs/NUMERIC-COMPARATOR.md` §7; they are not timing claims. Any
future timing claim must follow `docs/PERFORMANCE_DISCIPLINE.md` with
commands, machine, caps, `N`, variance, and instrument limits.

Falsifier for the scope claim: any diff to `talma_r1/*`,
`talma_prereqs/ARC-PROPOSAL.md`, `POLICY.md`, `STRUCTURE-REGISTRY.md`,
`lib/std/pre/README.md`, `talma_o6/*`, a pinned old root, an older tier gate
or fixture, `talma_build.sh`, the assembler, compiler behavior, or the seed
hash. Falsifier for the decision and fixture claims: a comparator property
failure, an order-dependent equal-key result, a map or set inconsistency, a
malformed-boundary mismatch, a decision mutation that passes the validator,
or a performance claim without the full record.

## 6. Findings disposition

No finding is deleted. Carried findings remain in
`talma_prereqs/ARC-PROPOSAL.md` §10 with their owners and triggers. The
`talma_r2` result resolves the comparator contract error finding for the
named key domains and records the numeric/float model statement with its
falsifier and trigger. The `vtFindByTag` cross-type tag collision finding
remains carried: fixtures that use `std/map` or `std/set` avoid combining
them with `std/sort` in one root, and the r2 fixtures follow that
constraint. No other algorithm verdict, storage contract, failure channel,
view semantics, deep-stack strategy, or compiler ownership decision is
claimed settled.
