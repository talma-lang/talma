# Structure and mutability policy

**Status:** frozen by `talma_r1`. This file freezes the policy draft in
`talma_prereqs/ARC-PROPOSAL.md` §4 and records the prerequisite module-root and
namespace decision. It settles the policy contract, the classification of
existing public types and handles, the compatibility constraints in the pinned
collection root, and the admission rule for a future public mutable type. It
does not settle any algorithm verdict, owned-element storage contract, failure
channel, view semantics, numeric or float model, deep-stack strategy, or
compiler ownership change; those decisions remain assigned in
`talma_prereqs/ARC-PROPOSAL.md` §7.

**Evidence labels.** A claim is measured when it names the command, instrument,
conditions, and output; derived when it names premises and the step; hypothesis
when it names the observation that would settle it. A frozen policy rule is a
contract, and its falsifier is the observation that breaks it.

## Policy rules

1. Public collections are immutable by default. A public operation returns a
   new value or a value in `Option` or `Result`; it does not mutate a value the
   caller can still observe through another binding.
2. Internal transients that never escape are allowed behind module boundaries.
   An internal mutable buffer or builder must not be returned, stored in a
   public value field, or exposed through a public accessor.
3. Exposed mutable types are named and their mutability is frozen explicitly in
   the structure registry (`talma_prereqs/STRUCTURE-REGISTRY.md`). Each row
   names the public type, its module, its mutating operations, its
   resource-release rule, and its compatibility rule.
4. Persistent APIs and linear or transient mutable builders sit behind module
   boundaries. A transient builder that cannot be expressed as a pure public
   value is private to its module; its caller receives a new immutable value or
   an explicit ownership handle.
5. The prerequisite arc does not assume lifetimes or type-level linearity solve
   reuse or alias safety soon. Ownership and alias safety must be stated by the
   module contract and checked with runtime instruments before any compiler
   type-level feature is proposed.
6. One ownership model is single-sourced across the compiler and libraries. A
   library cell, a compiler internal structure, and an extern boundary handle
   follow the same rules for who increments, who drops, who frees backing
   storage, and who owns raw pointers.
7. The compiler is a customer of the same policy. Its internal buffers,
   surface, term, and program data, and its drop and reuse behavior are covered
   by the policy inventory. Compiler self-modularization and region or
   bulk-lifetime work remain separate bounded arcs and are not folded into this
   arc.

Falsifier for a policy rule: a new public type or operation that mutates a
shared value without a registry row and frozen mutability rule; a public
operation exposing an internal transient builder or raw backing pointer; or a
compiler and library pair with contradictory increment, drop, or free
responsibilities in a measured probe.

## Classification of existing public types and handles

| type or handle | category | public mutability classification | ownership and release |
|---|---|---|---|
| `Array` | public collection | exposed mutable type; mutability frozen explicitly in the registry | caller-owned handle; `arrSet` returns the same handle; `arrPush` returns a new cell; the backing pointer is private and released by explicit `arrFree`; `i64` elements only; bounds and capacity traps `exit 136` |
| `Buffer` | public collection | exposed mutable type; mutability frozen explicitly in the registry | caller-owned handle; the same single-owner explicit `bufFree` model; arbitrary bytes; capacity limit 4294967287; UTF-8 validation only at `bufToString` |
| `Map K V` | public collection | immutable persistent value | ADT nodes with automatic reference-count drop of keys, values, and shared subtrees; caller comparator |
| `Set K` | public collection | immutable persistent value | ADT nodes with automatic reference-count drop of keys and shared subtrees; caller comparator |
| `String` | primitive value | immutable | compiler cell drop; owner reference count shared with views |
| `StringView` | primitive value | immutable borrowed view | view cell owns one reference to the owner `String`; drop releases the view then the owner on the last reference |
| `Option A` | error-path ADT | immutable | automatic reference-count drop |
| `Result A E` | error-path ADT | immutable | automatic reference-count drop |
| `Error` | error-path ADT | immutable | automatic reference-count drop |
| `Stat` | metadata ADT | immutable data cell returned by a call | ordinary data drop; one 48-byte cell per stat call; explicit fields, no mutators |
| `fd` and `dir` handles (`i64`) | boundary handle | not a mutable type; caller-owned handle value | explicit close; invalid handle sentinels; closed-handle double-close is documented undefined behavior |
| raw `ptr` fields and `extern` declarations | boundary | unowned under the F3 drop rule | library backing stores are released by explicit free; raw pointers are not exposed by collection APIs |
| compiler internal structures (`Token`, `Surface`, `Term`, `FnSig`, `FnEntry`, `DataEntry`, `DefnEntry`, `Program`, `Type`, `CoreType`, `CallConv`) and `buf*` helpers | compiler internals | internal mutable helpers behind the compiler file boundary | compiler-local increment, drop, and free rules; no public library exposure; compiler self-modularization is a separate arc |
| module-private static scratch `bytes` in old and platform modules (`osPathScratch`, `osStatScratch`) | module-private mutable storage | internal single-threaded scratch | not exposed; item 6 threads must revisit or replace with caller buffers |

## Compatibility and migration constraints

`Array` and `Buffer` are exposed mutable APIs in
`talma_collections/lib/std/`, which is a gate-pinned root with an exact module
list and sha256 hashes. Their names, constructors, accessors, signatures,
traps, explicit-free rules, and limits cannot change inside this arc without
breaking inherited gates and fixtures. New owned-element containers and
transient builders therefore go under the new prerequisite root and namespace,
not by editing `buffer.talma` or `array.talma`. Any migration of the public
`Array` or `Buffer` API is a later bounded tier with its own proposal, a named
tool need, a gate update plan, and before-failing and fire-on-fault arms for
both old and new behavior.

Falsifier for the compatibility constraint: any diff to the pinned collection
modules in this arc; any new prerequisite module importing or re-exporting a
changed `Array` or `Buffer` signature; any migration lacking old-root hash
preservation or a before-failing test against the current API.

## Admission rule for a future public mutable type

A future public mutable type is admitted only with all of the following:

- a registry row before implementation;
- a module boundary and namespace outside the three pinned old roots;
- an explicit frozen mutability rule naming its mutating operations;
- an ownership/release rule covering aliases, backing storage, and release;
- instrument obligations under `docs/PERFORMANCE_DISCIPLINE.md`;
- a named tool requirement from `bdu`, `bjq`, `bfd`, `bgrep`, or a recorded
  prerequisite decision.

An internal transient that never escapes stays private and needs no public
mutability row, but its module record states why it cannot escape.

Falsifier for the admission rule: a public mutable type lands without a
registry row, or a row omits its mutating operations, freeze rule, release
rule, or compatibility rule.

## Module root and namespace decision

`talma_r1` chooses the new prerequisite module root `talma_prereqs/lib/` with
namespace `std/pre/`. The root is outside all three pinned old roots:
`talma_stdlib/lib/std/` (8 files), `talma_collections/lib/std/` (10 files), and
`talma_platform/` (14 files). A prerequisite module name has no module-name
collision with an existing `std/*` module name (`args`, `bytes`, `dir`, `env`,
`io`, `path`, `stat`, `sys`, `array`, `buffer`, `compare`, `error`, `fallible`,
`map`, `option`, `result`, `set`, `sort`, `os`). This tier does not change
`talma_build.sh`; future modules use explicit `-I talma_prereqs/lib` roots
alongside the existing roots. In this tier the new root contains only the
reserved marker `talma_prereqs/lib/std/pre/README.md`, with no `.talma` module
file, because the prerequisite prototypes enter in later tiers.

Falsifier for the root and namespace decision: an inherited gate reports a
changed old-root module set, file count, or hash when only new-root modules
are added; a new module name collides with an existing `std/*` module; or a
proposed module requires editing `talma_build.sh` or an old root.

## Tier statement

`talma_r1` is a policy, registry, and decision tier. It makes no runtime or
compiler-pass complexity change, adds no library or compiler source change,
and makes no performance claim. No compile-time scaling set applies because
the compiler source and seed are byte-identical to `talma_o6`.
