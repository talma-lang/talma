# Owned and drop-tracked element storage

**Status:** frozen by `talma_r3`. This record settles the owned and
drop-tracked element storage decision for the representation and sequencing
prerequisite arc (`talma_prereqs/ARC-PROPOSAL.md` §7). It is a decision and
probe tier record. It makes no compiler, library, or runtime change, adds no
`.talma` module under `talma_prereqs/lib/`, and makes no performance claim. No
compile-time scaling set applies because `talma_r3/src/compiler.talma` and
`talma_r3/frozen.clif` are byte-identical to the `talma_r2` parent.

**Evidence labels.** A claim is measured when it names the command, instrument,
conditions, and output; derived when it names premises and the step;
hypothesis when it names the observation that would settle it; deferred or
pending when a later tier owns the observation. Load-bearing claims carry a
falsifier.

## 1. Status and scope

`talma_r3` probes owned `String` and ADT keys and values in node and wrapper
containers against raw backing storage, records the alias, move, and drop
contract for owned elements, records the migration constraint for pinned
`Array` and `Buffer`, and freezes this decision record. The tier copies the
`talma_r2` compiler source and frozen seed byte-identically and changes no
compiler source, compiler behavior, runtime prelude, seed, or pinned module.
It adds no item 5 library, no JSON parser or serializer, and no float type or
operation.

The decision and probe tier is bounded to the fixture matrix in
`talma_r3/test/` and the measurements in `talma_r3/RESULTS.md`. It settles no
collection failure channel, no view or slice semantics, no deep-stack
strategy, no map/set algorithm verdict, no single-sourced compiler ownership
contract, and no phase-2 tool benchmark. The selected option and the contract
below come from the measured probe results and from the pinned module source,
not from a pre-written conclusion.

## 2. Named tool requirements

The named tool requirement for this decision is:

- `bdu`: owned entry records, path strings, and `Stat`-like metadata in
  directory-walk and aggregation results.
- `bjq`: owned JSON values, member names, arrays, and objects in build and
  filter results.
- `bfd`: owned path and name byte records and error payloads.
- `bgrep`: owned input buffers and match records where a fixture uses owned
  elements.

The `talma_r3` fixtures use the pinned `std/map`, `std/set`, `std/option`,
`std/result`, `std/error`, `std/compare`, `std/array`, and `std/buffer`
modules plus fixture-local `data` declarations. No fixture uses item 5
parsing, formatting, or JSON code.

## 3. Options and selected option

The options are restated from `talma_prereqs/ARC-PROPOSAL.md` §7.

- Option (a) keeps raw `i64` and byte `Array`/`Buffer` backing storage with
  explicit free and no element drop, and represents owned-element containers
  as ordinary ADT nodes or wrapper cells with automatic RC drop behind module
  boundaries. It requires the transient builder rule in this section.
- Option (b) adds drop-tracked raw backing storage through a compiler
  ownership/drop mechanism, with a new public type and a migration plan for
  pinned `Array`/`Buffer`. It requires a compiler change in the separate
  conditional `talma_r9` tier.
- Option (c) uses explicit-release linear or transient builders that never
  escape and are converted to immutable values at the boundary. It does not by
  itself cover persistent owned keys and values that must survive across
  container operations.

Selected option: option (a)

Option (a) is supported by the measured positive probe matrix: owned `String`
and ADT keys and values in `Map`, `Set`, fixture-local wrapper and pair cells,
and fixture-local recursive nodes all exit 0 under the interposer with
`MALLOC == FREE`, `LIVE == 0`, and `MALLOC > 0`, and under Valgrind memcheck
with `ERROR SUMMARY: 0 errors` and no invalid read, invalid write, or definite
leak. The raw backing probe confirms that pinned `Array` and `Buffer` require
explicit `arrFree`/`bufFree`, carry no element drop, and hold only `i64` or
byte elements. The transient builder probe confirms that a helper can build a
transient `Buffer`, convert it with `bufToString` to an owned `Result String
Error`, call `bufFree` before return, and return the owned value with `LIVE ==
0` under the interposer and a clean Valgrind summary.

Rejected option (b): the measured probe matrix shows that ordinary ADT nodes
and wrapper cells already drop owned `String` and ADT keys and values with
`LIVE == 0` and clean Valgrind results under the current compiler and pinned
modules. The named tool requirement is met without a drop-tracked raw backing
type and without a compiler change. A falsifier for this rejection is a
positive probe leak, double-free, dropped live alias, or lost key/value, or a
named `bjq`/`bdu` fixture that cannot meet its output and allocation bounds
using ADT and wrapper containers. Option (b) would require a bounded `talma_r9`
compiler fixed-point plan and a migration plan for pinned `Array` and `Buffer`;
neither is entered in `talma_r3`.

Rejected option (c): explicit-release transient builders are workable only for
builders that never escape and are converted to an immutable value or freed at
the boundary. They do not represent persistent owned keys and values that must
survive map updates, set membership, aliases, or shared subtrees across calls.
A falsifier for this rejection is a named `bjq`/`bdu` fixture whose owned
element storage cannot be expressed with ADT nodes and wrapper cells and
requires escaping explicit-release builders. The transient builder rule is
kept as part of option (a): a builder that never escapes is converted to an
immutable value or freed at the boundary before return, and raw backing
storage is released with `bufFree` or `arrFree` exactly once per owning
handle.

## 4. Owned element storage contract

The owned element storage contract is derived from the pinned `std/map`,
`std/set`, `std/option`, `std/result`, and `std/error` source plus the
measured probes.

- A node or wrapper container owns one reference to each stored `String` or
  ADT key and value field. Construction increments retained field arguments;
  the container drop walker drops each owned field when the node or wrapper
  cell is released.
- A persistent `Map K V` or `Set K` update keeps the old binding valid. The old
  binding and the new binding each hold their own reference to shared
  subtrees, keys, and values. Both bindings drop cleanly when their scopes
  exit; the last reference releases the shared cells.
- Scope exit drops the last local owner of a container, node, wrapper, key, or
  value. A stored `String` key or value is released by its generated drop
  walker calling `%talmaDropString`; a stored ADT key or value is released by
  the generated drop walker for that instantiated type. The measured wrapper
  and node fixtures show the local constructors and drop walkers in the
  emitted `.clif`, including `%talmaDropString`.
- An empty container is a nullary constructor or immediate value with no
  element cell. `mapEmpty`, `setEmpty`, `(none A)`, and `(nilS)` allocate no
  element storage; their scope-exit drop is O(1). An empty `Array` or `Buffer`
  cell has a null backing pointer and requires explicit free only for the
  handle cell drop.
- Error-path values (`Option`, `Result`, `Error`) follow the same automatic
  RC drop rule. A missing lookup returns `None`, `Err` carries its error payload,
  and nullary `Error` variants and `IoError` payloads drop through the
  instantiated `Option`, `Result`, and `Error` drop walkers. No error-path
  value transfers ownership to a caller without the caller's scope drop.
- A future module under `talma_prereqs/lib/std/pre/` must declare its boundary
  explicitly: public persistent values carry automatic RC ownership for their
  keys and values, internal `ptr` fields remain unowned and must be released
  by the module's explicit-free operation, every `data` form declares the
  `malloc` extern under the F3 rule, and public raw backing handles state the
  single-owner explicit-free rule and trap limits. A new public type requires a
  registry row in `talma_r10` before implementation.

Falsifier for the storage contract: a positive probe leaks (`LIVE > 0`), a
double free or dec-below-zero fault exits 135 or 170, a stored key or value is
lost and a lookup misses, or a dropped binding is read after its last owner is
released.

## 5. Alias, move, borrow, and drop behavior

The measured fixtures exercise the following rules. The carried c1/c2
heap-data helper parameter and drop-placement finding remains open: passing a
let-bound heap `data` value or container to a user helper leaks under the
interposer, and a nested-let drop shape can suppress a drop. Positive fixtures
use inline `match`, non-tail `let` continuations, and bound `String` literals;
the diagnostic fixture `owned_diag_helper_param.talma` isolates the carried
behavior and records `MFL 5 1 4` (LIVE > 0) rather than masking it.

- Alias bindings are two live bindings to one value. The alias fixtures bind
  an owned wrapper, a `Map String String`, and a shared tail while both
  bindings remain live, then read through both bindings in a non-tail
  continuation. Both bindings exit their scope and drop cleanly. The fixture
  `owned_alias_move.talma` covers the wrapper alias and map alias shapes, and
  `owned_node_list.talma` covers the shared tail alias while `n1` and
  `tailalias` are live. A dropped alias is not read after its last reference is
  released; the measured `MALLOC == FREE`, `LIVE == 0` and Valgrind clean
  results are the falsifier for double free or live-alias drop.
- Persistent update aliases keep the old `Map` or `Set` binding valid after an
  insert or remove. `owned_map_keys.talma`, `owned_map_values.talma`,
  `owned_map_adt.talma`, `owned_alias_move.talma`, and `owned_set_string.talma`
  look up the old binding after the update and remove and assert the old value
  remains present. The old binding's stored keys and values are released when
  the old binding exits scope, and the new binding keeps its own reference to
  shared subtrees.
- Shared subtree references are exercised by the persistent path-copy updates
  in the map and set fixtures and by the shared tail in `owned_node_list.talma`.
  The constructor argument increment and the field drop walker balance under
  the interposer (`LIVE == 0`) and Valgrind.
- Duplicate equal keys use a comparator equality result of zero. In the pinned
  `std/map` equal-key branch, the existing key cell `nk` survives, the new value
  `v` replaces the old value, and the incoming key and old value are dropped
  through the library alias binds. In `std/set`, duplicate equal insert returns
  the same membership after the `setContains` precheck, so one key cell
  survives and the duplicate incoming key is dropped. The `owned_set_string`
  fixture asserts the three-node AVL shape after a duplicate equal `String`
  insert, and the map fixtures use two distinct `String` bindings with equal
  bytes for the equal-key update.
- Duplicate equal values are distinct `String` cells stored under distinct
  keys, and a shared `String` binding can be stored under two map value slots.
  `owned_map_values.talma` and `owned_alias_move.talma` cover both shapes; the
  cells drop with their owning nodes and the shared binding drops once at its
  owning scope exit.
- Read-only borrow shapes use the comparator lambda, which aliases its two
  borrowed `String` parameters and returns `cmpString a b` without retaining
  either key. Map lookup borrows the probe key; aliases keep the borrowed
  binding live until the call returns and drop the caller's own key at scope
  exit. The fixture comparator shapes and the clean interposer counts are the
  recorded evidence for the borrow contract.
- Last-use and non-tail move shapes transfer an owned value into a constructor
  or persistent update and drop the dead binding on its last use. The
  `owned_wrapper_adt.talma` pair constructor receives the same shared `String`
  binding in both fields; the constructor increments each retained argument,
  and the pair drop walker drops both fields. `owned_alias_move.talma` covers
  the non-tail continuation where both alias bindings remain used.
- Drop order is scope exit after the last use of each binding, with fields
  dropped by the generated walker in field order. The wrapper, pair, node list,
  map, and set fixtures drop in one scope exit and report `MALLOC == FREE`,
  `LIVE == 0`. The carried drop-placement shape remains open: a match binding
  consumed in a `let` initializer or a nested-let tail shape can suppress the
  drop; positive fixtures use the non-tail outer `let r` continuation shape and
  inline matches.
- The carried `vtFindByTag` cross-type tag collision remains open. Combining
  `std/map` or `std/set` with `std/error` or a fixture-local non-generic `data`
  declaration loses the immediate-aware `MapEmpty`/`SetEmpty` tag guard and
  crashes with an invalid read at `0xfffffffffffffffd`; `map.talma` and
  `set.talma` keep their concrete bootstrap anchors for root-instantiated
  `Option` entries. The r3 fixtures keep map/set roots separate from local
  recursive type roots and from `std/error`; the reproducer is recorded in
  `talma_r3/RESULTS.md` and `STATE.md` for the compiler/monomorphization tag
  lookup owner.

The fixture shapes that exercise each rule are listed in the probe matrix in
`talma_r3/RESULTS.md` and §7 of this record. The recorded carried finding
conditions are the c1/c2 heap-data helper-parameter leak, the drop-placement
shape, and the `vtFindByTag` root separation.

## 6. Raw backing storage and pinned Array and Buffer migration constraint

The raw backing storage comparison is measured by `raw_array_buffer.talma`
under the interposer and Valgrind. Pinned `Array` holds `i64` elements only;
pinned `Buffer` holds byte elements only. Neither type can own a `String` or
ADT element through its public API: `Array` has no element drop walker and
`Buffer` copies bytes and validates UTF-8 only at `bufToString`. Both require
explicit free via `arrFree` or `bufFree` exactly once per owning handle; the
emitted drop walkers for `Array` and `Buffer` release only the handle cell and
make no element drop call. An `arrPush` or `bufPushByte` alias handle produces a
shared backing pointer with the same raw address and a different length while
capacity remains; when
a growth reallocates and frees the old backing pointer, only the returned
handle is valid. Bounds and capacity failures trap with `exit 136`; the
`Array` length and capacity maximum is `1152921504606846975` and the `Buffer`
length and capacity maximum is `4294967287`.

Falsifier for the raw backing comparison: a positive `raw_array_buffer.talma`
probe reports `LIVE > 0`, a missing `arrFree` or `bufFree` mutation reports
`LIVE == 0`, an emitted `Array` or `Buffer` drop walker calls an element drop
function, or a raw container operation changes its trap or limit behavior.

The migration constraint is that `Array` and `Buffer` names, signatures,
traps, limits, explicit-free rules, and module hashes are pinned in
`talma_collections/lib/std/` and unchanged in this arc. Any new owned-element
container lives under `talma_prereqs/lib/std/pre/` with a registry row before
implementation. Any migration of the public `Array` or `Buffer` API is a later
bounded tier with a named tool requirement, gate update plan, and
before-failing and fire-on-fault arms for both the old and new behavior. The
pinned hashes are the old-root manifest values in
`talma_r1/test/old_roots_manifest.tsv` (33 entries), unchanged by `talma_r3`.

Falsifier for the migration constraint: any diff to
`talma_collections/lib/std/array.talma` or `buffer.talma` in this arc; any new
prerequisite module importing or re-exporting a changed `Array` or `Buffer`
signature; or a migration without old-root hash preservation and
before-failing evidence.

## 7. Probe matrix and measured evidence

The probe matrix was compiled with the seed-built compiler `B` from the
standard chain, `-I talma_collections/lib -I talma_stdlib/lib`, `ulimit -c 0`,
`ulimit -v 4000000`, a 60 s compile cap, and a 10 s run cap. The interposer
counts libc `malloc`/`free` and reports `MALLOC`, `FREE`, `LIVE`, and a size
watch for `24 + L` with `L = 5` (size 29). Valgrind memcheck runs each positive
fixture with `--leak-check=full --error-exitcode=99`.

Host conditions: `Linux 7.3.8-378.current x86_64`, `cc (Solus) 15.2.1
20260604`, `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, `ldd (Solus) 2.44`,
`Python 3.14.11`, `valgrind-3.28.1`, `perf 7.3.9`, no `heaptrack`.

| fixture | operations and coverage | instrument result | what the probe settles |
|---|---|---|---|
| `owned_map_keys.talma` | `Map String i64` empty lookup, distinct insert/lookup/remove, equal-key update with two distinct `String` keys, old/new binding aliases, remove-absent, scope drop | exit 0; `MFL 29 29 0`; `WATCH 3`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts` | owned `String` keys in map nodes drop with the node and old map bindings remain valid |
| `owned_map_values.talma` | `Map i64 String` and `Map String String` values, `Option String` lookup hits consumed inline, equal-key value replacement, remove dropping stored value, duplicate equal values and shared value, aliases, empty map | exit 0; `MFL 70 70 0`; `WATCH 2`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts` | owned `String` values in node fields drop with hit wrappers, replacement, and removal |
| `owned_set_string.talma` | `Set String` contains/insert/remove, duplicate equal `String` insert with three-node shape assertion, aliases before/after insert/remove, remove-absent, empty set | exit 0; `MFL 14 14 0`; `WATCH 2`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts` | duplicate equal set membership keeps one key cell and drops the incoming duplicate |
| `owned_map_adt.talma` | `Map String (Option String)` and `Map String (Result String i64)` insert, equal-key replace, remove, empty, nullary `None`, `Ok`/`Err` error-path values, aliases | exit 0; `MFL 44 44 0`; `WATCH 3`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts` | nested map node, option/result wrapper, and `String` ownership drops in one scope exit |
| `owned_wrapper_adt.talma` | fixture-local `Wrap` and `Pair` with `String`, `Option String`, `Result String Error`, `Error` fields; construction, field reads, aliases, shared `String` in two fields, empty/nullary and `Err`/`IoError` values | exit 0; `MFL 20 20 0`; `WATCH 1`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts`; emitted `%talmaDropString`, `%talmaDropT$$owned_5fwrapper_5fadt$$Wrap`, `%talmaDropT$$owned_5fwrapper_5fadt$$Pair`, and constructor symbols | wrapper and pair cells drop all owned fields including error-path payloads |
| `owned_node_list.talma` | fixture-local recursive `LstS` with three nodes, traversal and content verification, shared tail alias while both bindings live, empty node, duplicate equal strings, clean drop of both bindings | exit 0; `MFL 6 6 0`; `WATCH 1`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts`; emitted `%talmaDropString` and `%talmaDropT$$owned_5fnode_5flist$$LstS` | recursive node sharing and drop balance with a shared subtree alias |
| `owned_alias_move.talma` | wrapper `Option String` and `Result String String` aliases, map persistent update old binding, remove while old binding live, duplicate equal key replacement, shared `String` in two map values, empty and error-path values | exit 0; `MFL 53 53 0`; `WATCH 4`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts` | alias, persistent-update, move, and drop matrix balances with both bindings live |
| `raw_array_buffer.talma` | pinned `Array` `arrNew`/`arrPush`/`arrSet`/`arrGet`/`arrFree` and `Buffer` `bufNew`/`bufPushByte`/`bufAppendString`/`bufByte`/`bufToString`/`bufFree`, shared backing alias handles, runtime bytes, empty containers, one explicit free per final handle | exit 0; `MFL 17 17 0`; `WATCH 1`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts`; `Array`/`Buffer` drop walkers call no element drop | raw backing requires explicit free and cannot own `String` or ADT elements |
| `transient_builder_probe.talma` | helper builds transient `Buffer`, converts with `bufToString` to `Result String Error`, calls `bufFree` before return, caller binds matches and drops | exit 0; `MFL 7 7 0`; `WATCH 2`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts` | transient builder rule works when the builder never escapes and is freed and converted at the boundary |
| `owned_diag_helper_param.talma` | diagnostic helper taking owned wrapper `DiagWrap`, `Option i64`, and `Error`, plus the c1 nested-let shape | exit 0; `MFL 5 1 4`; `WATCH 1`; LIVE > 0 | carried c1/c2 heap-data helper-parameter and drop-placement behavior reproduces and is isolated as diagnostic evidence |

Instrument limits:

- The interposer counts libc `malloc` and `free` only. It cannot attribute a
  leak to a field; a matching total count does not identify which cell leaked.
- Valgrind memcheck cannot see an RC imbalance that nets to zero; a clean
  memcheck summary does not prove RC balance, and the interposer count is the
  balance check.
- Poison covers dropped Talma cells and not raw libc backing stores freed
  through `arrFree` or `bufFree`. The inherited G5/G6, T22/T23, and sharing
  fault arms run unchanged and stay green; the r3 alias and shared-subtree
  probes run under the same seed-built binary and exit 0, not 135 or 170.
- The fixed point is blind to library-only modules. `talma_r3` changes no
  compiler source or seed, so gate (5) reports `same` and gate (8) requires
  `clif_B == clif_C`.

Additional diagnostic measurement: matching a helper-returned `Result String
Error` binding inside a non-tail `let` body yields `MFL 7 7 0`, while matching
the same binding in a `let` initializer yields `MFL 7 5 2` (two live cells),
consistent with the carried drop-placement finding; the positive fixture uses
the non-tail body shape.

## 8. Derived complexity and allocation per operation

These bounds are derived from the pinned module source and the cell layout
records. They are separate from the measured fixture results in §7.

- Node or wrapper construction and field access are O(1) time and O(1) cells
  per constructor call: one node or wrapper cell allocation plus one reference
  increment per retained heap field. Falsifier: a measured construction or
  access whose allocation count or instruction trace grows with another
  dimension.
- A `String` cell allocation is O(len) for `stringCopy` or `bufToString` and
  one O(1) cell allocation of `24 + len` bytes; dropping a String cell is
  O(1). Falsifier: an emitted String allocation whose size differs from
  `24 + len` or a drop whose work grows with another field.
- `Map` and `Set` operations use `O(log n)` comparator calls under the AVL
  height bound. Insert and remove allocate O(log n) persistent path-copy nodes
  on the changed path; lookup allocates only the `Option` result wrapper.
  Falsifier: a measured operation on the AVL shape whose comparator count or
  path-copy allocation grows faster than `O(log n)` or changes an equal-key
  result.
- Shared subtree drop is O(number of nodes whose last reference is released);
  a shared subtree referenced by two live bindings is not re-walked until its
  last reference drops. Falsifier: a second drop walking an already shared
  subtree while another binding is live, or a leak of the shared subtree.
- Raw `Array` push, append, grow, copy, and free are O(1) for a push or append
  inside capacity, amortized O(1) across growth, O(n) for a growth copy, and
  O(1) for `arrFree`; raw `Buffer` push and append have the same pattern with
  O(n) copy and validation for `bufToString`. Falsifier: a measured raw
  operation whose allocation or copy count violates the capacity-doubling
  source.
- Owned container drop cost is O(number of cells reached by the drop walker)
  for a container with `n` nodes and owned fields, and O(1) for an empty
  container. Falsifier: a measured drop whose work grows with an unrelated
  live container or a dropped-cell read that revisits a freed cell.

## 9. Compatibility, registry amendments, and consolidation

`talma_r3` does not edit `talma_prereqs/STRUCTURE-REGISTRY.md` or
`talma_prereqs/POLICY.md`. The following registry amendment fields are recorded
for consolidation in `talma_r10`:

| structure | amendment fields for `talma_r10` |
|---|---|
| `Array` | keep the module, type, constructor, operations, exposed mutable freeze rule, explicit `arrFree` release rule, `i64`-only element limit, bounds/capacity trap `exit 136`, max length `1152921504606846975`, and no element drop; record `talma_r3` raw-backing evidence and the migration constraint that names, signatures, traps, limits, explicit-free rules, and hashes stay pinned |
| `Buffer` | keep the module, type, constructor, operations, exposed mutable freeze rule, explicit `bufFree` release rule, byte element limit, max length `4294967287`, UTF-8 validation at `bufToString`, and no element drop; record `talma_r3` raw-backing evidence and the same migration constraint |
| `Map K V` | keep the immutable persistent mutability class and automatic RC drop of keys, values, and shared subtrees; record `talma_r3` owned-key/value probe evidence; keep the algorithm verdict provisional pending `talma_r5` |
| `Set K` | keep the immutable persistent mutability class and automatic RC drop of keys and shared subtrees; record `talma_r3` duplicate-key and owned-key probe evidence; keep the algorithm verdict provisional pending `talma_r5` |
| `sort` | keep the consumer contract over `Array`; record that `Array` remains `i64` only with explicit free in `talma_r3`, so owned-element sorting is not added and the array migration constraint applies |
| owned-container row or prototype | record the `std/pre/` namespace reservation, the automatic-RC owned-element contract for future node/wrapper containers, the explicit-free rule for any raw backing field, and the requirement for a registry row before a module under `talma_prereqs/lib/std/pre/` is added |

Map and Set algorithm verdicts remain provisional pending `talma_r5`. No new
module under `talma_prereqs/lib/` is added in `talma_r3`. The old-root manifest
`talma_r1/test/old_roots_manifest.tsv` keeps its 33 entries and hashes.

## 10. Compiler-change trigger and falsifiers

The selected option (a) needs no compiler change. The `talma_r9` trigger is
not fired by `talma_r3`: a compiler change would be required only if a named
tool requirement cannot be satisfied by the library-only contract, for example
a measured `bjq` or `bdu` fixture that fails its output or allocation bounds
using ADT nodes and wrapper cells, or a chosen option (b) drop-tracked raw
backing type that requires a compiler ownership/drop mechanism. If that trigger
fires, `talma_r9` enters one bounded compiler contract change with the standard
P -> A -> B -> C fixed-point chain and a new seed and hash; `talma_r3` does not
implement it. The compiler-change trigger would reopen this decision if a
probe using the selected option fails a named `bjq`/`bdu` fixture's output and
allocation bounds or requires a drop-tracked raw backing type.

Falsifiers for the selected decision:

- A positive probe leaks (`LIVE > 0`), double-frees, drops a live alias, or
  loses a key or value.
- A raw-backing option cannot be implemented without an unbounded compiler
  change or a pinned-root change; the measured raw probes show explicit free
  works without either.
- A node or wrapper option fails the named `bjq`/`bdu` fixture's output or
  allocation bounds.
- Any diff to the pinned old roots, `talma_prereqs/POLICY.md`,
  `talma_prereqs/STRUCTURE-REGISTRY.md`, or the `talma_r3` byte-identical
  compiler source and seed.
- A diagnostic fixture measurement is changed or a carried finding is deleted
  instead of being recorded with its owner.

## 11. Non-claims

`talma_r3` makes no item 5 library claim, no JSON parser or serializer claim,
no float type or operation claim, no phase-2 tool benchmark or performance
claim, no compiler or pinned-root change claim, and no new `.talma` module
under `talma_prereqs/lib/` claim. It makes no quiet-machine timing claim and
no compile-time scaling claim. It does not settle the collection failure
channel, view or slice semantics, deep-stack strategy, map/set algorithm
verdict, or single-sourced compiler ownership model; those remain assigned to
their later tiers.
