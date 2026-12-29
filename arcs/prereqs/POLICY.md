# Structure and mutability policy

Status: current rule summary restored from
`pre-cleanup:arcs/prereqs/POLICY.md`. The full historical proposal and closure
records remain at `pre-cleanup:arcs/prereqs/ARC-PROPOSAL.md` and
`pre-cleanup:arcs/prereqs/ARC-CLOSURE.md`.

## Policy rules

1. Public collections are immutable by default. A public operation returns a
   new value or a value in `Option` or `Result`; it does not mutate a value that
   the caller can still observe through another binding.
2. Internal transients that never escape are allowed behind module boundaries.
   An internal mutable buffer or builder must not be returned, stored in a
   public value field, or exposed through a public accessor.
3. Exposed mutable types are named and their mutability is recorded in
   `arcs/prereqs/STRUCTURE-REGISTRY.md`. Each row names the public type, its
   module, its mutating operations, its resource-release rule, and its
   compatibility rule.
4. Persistent APIs and linear or transient mutable builders sit behind module
   boundaries. A transient builder that cannot be expressed as a pure public
   value is private to its module; its caller receives a new immutable value or
   an explicit ownership handle.
5. Ownership and alias safety are stated by the module contract and checked with
   runtime instruments before any compiler type-level feature is proposed.
6. One ownership model is single-sourced across the compiler and libraries. A
   library cell, a compiler internal structure, and an extern boundary handle
   follow the same rules for increment, drop, backing-storage release, and raw
   pointer ownership.
7. The compiler is a customer of the same policy. Its internal buffers, surface,
   term, and program data, and its drop and reuse behavior are covered by the
   policy inventory. Compiler self-modularization and region or bulk-lifetime
   work remain separate bounded decisions.

Evidence labels are `(measured)` when a claim names its command, instrument,
conditions, and output; `(derived)` when it names premises and the step;
`(hypothesis)` when it names the observation that would settle it; and
`(deferred)` or `(pending)` when a decision or measurement remains open. A
policy rule is a contract, and its falsifier is the observation that breaks it.

## Classification of public types and handles

| type or handle | category | public mutability | ownership and release |
|---|---|---|---|
| `Array` | public collection | exposed mutable; registered explicitly | caller-owned handle; `arrSet` returns the same handle, `arrPush` returns a new cell sharing the single-owner backing pointer, and `arrFree` releases it once; `i64` elements only; bounds/capacity traps exit 136 |
| `Buffer` | public collection | exposed mutable; registered explicitly | caller-owned handle with explicit `bufFree`; arbitrary bytes; capacity limit 4294967287; UTF-8 validation at `bufToString` |
| `Map K V` | public collection | immutable persistent | ADT nodes with automatic reference-count drop of keys, values, and shared subtrees; caller comparator |
| `Set K` | public collection | immutable persistent | ADT nodes with automatic reference-count drop of keys and shared subtrees; caller comparator |
| `String` | primitive value | immutable | compiler cell drop; owner reference count shared with views |
| `StringView` | primitive value | immutable borrowed view | view cell owns one reference to its `String` owner; drop releases the view, then the owner on the last reference |
| `Option A` | error-path ADT | immutable | automatic reference-count drop |
| `Result A E` | error-path ADT | immutable | automatic reference-count drop |
| `Error` | error-path ADT | immutable | automatic reference-count drop |
| `Stat` | metadata ADT | immutable data cell | ordinary data drop; one 48-byte cell per stat call; explicit fields and no mutators |
| `fd` and `dir` handles | boundary handle | caller-owned `i64` handle value | explicit close; invalid-handle sentinels; closed-handle double-close is outside the safe contract |
| raw `ptr` and `extern` declarations | FFI boundary | unowned under the F3 drop rule | library backing stores use explicit free; collection APIs do not expose raw backing pointers |
| compiler internal structures and `buf*` helpers | compiler internals | internal mutable helpers behind the compiler boundary | compiler-local increment, drop, and free rules; no public library exposure |
| `osPathScratch` and `osStatScratch` | module-private static scratch | internal single-threaded scratch | not exposed; threading requires caller buffers or a revisited design |

A policy falsifier is a new public operation that mutates an observable value
without a registry row, an exposed internal transient or raw backing pointer,
or contradictory compiler/library increment, drop, or free responsibilities in
a measured probe.

## Compatibility and migration constraints

The current public module roots are `collections/lib/std/`, `stdlib/lib/std/`,
`platform/lib/`, and `arcs/prereqs/lib/`. A migration changes a root only with a
recorded compatibility plan and the affected gate fixtures. Existing names,
signatures, traps, and explicit-free rules remain stable unless the structure
registry records a replacement.

A new root or namespace must not collide with an existing `std/*` module. A
module under `arcs/prereqs/lib/std/pre/` is private to its prerequisite boundary
and has no public API until its registry row and consumer are recorded.

The pinned public roots are `collections/lib/std/`, `stdlib/lib/std/`, and
`platform/lib/`. `Array` and `Buffer` names, constructors, accessors, signatures,
traps, explicit-free rules, and limits cannot change inside the prerequisite
policy arc. Any migration requires its own proposal, named tool need, gate
update plan, old-root compatibility evidence, and before-failing and
fire-on-fault arms for old and new behavior.

## Admission rule for a future public mutable type

A future public mutable type needs all of the following before implementation:

- a named consumer from `tadu`, `tajq`, `tafind`, `tagrep`, or a recorded prerequisite
  decision and the operation that needs mutation;
- a module boundary that prevents escaping transients;
- explicit alias, move, borrow, drop, and release rules;
- a structure-registry row with its public name and compatibility rule;
- positive and fire-on-fault tests for alias and release behavior;
- a memory instrument appropriate to the changed ownership path.

An internal transient that never escapes stays private and needs no public
mutability row, but its module record states why it cannot escape. A public
mutable type without a registry row, mutating operations, freeze rule, release
rule, compatibility rule, or required instrument evidence falsifies admission.

## Module root and namespace decision

Use the current roots listed above. Do not edit an old root as a substitute for
the current module graph. A prerequisite prototype stays under
`arcs/prereqs/lib/std/pre/` until its registry row and named consumer are
recorded. The reserved namespace contains no public `.talma` module until that
admission. Future modules use explicit `-I arcs/prereqs/lib` alongside the
existing roots; no old root is edited as a substitute. The current compiler
module graph is in `docs/ARCHITECTURE.md`.

Falsifier: a public operation mutates an observable value without an explicit
mutable contract, a transient escapes its module, or a new public type lacks a
registry row and ownership tests.
