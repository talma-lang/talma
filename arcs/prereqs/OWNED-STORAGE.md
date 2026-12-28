# Owned and drop-tracked element storage

Status: current rule summary restored from
`pre-cleanup:arcs/prereqs/OWNED-STORAGE.md`. The full historical proposal and
closure records remain at `pre-cleanup:arcs/prereqs/ARC-PROPOSAL.md` and
`pre-cleanup:arcs/prereqs/ARC-CLOSURE.md`.

## Selected option

Use ADT and wrapper containers for owned elements. The selected option keeps the
existing public `Array` and `Buffer` names and migration constraints. A new
owned-element container lives behind a module boundary and has a registry row
before implementation.

The alternative of changing the existing containers in place requires a bounded
migration, compatibility review, and a new set of ownership probes. It is not
selected by the current decision.

## Owned element storage contract

- An owned element has one explicit owner for increment, drop, and backing
  storage release.
- A move transfers the owner. After a move, the source binding cannot be used as
  an independent owner.
- A borrow does not transfer ownership. A borrowed value cannot outlive its
  owner under the view and alias contracts.
- A drop releases the element exactly once on the recorded path. A drop walker
  does not double-drop a moved or aliased value.
- A transient builder may mutate its private backing storage while it is
  module-private. It cannot escape as a public mutable value without an
  explicit ownership handle and registry row.
- Raw backing handles remain unowned at the FFI boundary unless the boundary
  contract explicitly assigns release responsibility.

The ownership rules are shared with `arcs/prereqs/OWNERSHIP-MODEL.md`; they are
not a separate compiler-only policy.

The automatic drop rule applies to every owned field in a node or wrapper,
including `Option`, `Result`, and `Error` payloads. Persistent map and set update
retains old and new bindings independently. An empty or nullary value does not
allocate an element cell. Shared subtrees are walked only when their last
reference drops. Every `data` form declares the required `malloc` extern; a
collection API does not expose a raw backing pointer.

Only `i64` and byte payloads are permitted in raw `Array` and `Buffer` storage.
Their elements are not refcounted and have no drop walk. `arrFree` and `bufFree`
release the backing allocation exactly once; aliases must not retain a freed
handle after growth or free. The recorded maximum lengths are
`1152921504606846975` for `Array` and `4294967287` for `Buffer`; bounds and
capacity failures trap with exit 136. `Buffer` validation occurs at
`bufToString`; a failed conversion follows `Result String Error` and does not
publish a partial output.

## Alias, move, borrow, and drop behavior

- Sharing a persistent value does not create a mutable alias. A public
  operation returns a new value when mutation would be observable through
  another binding.
- A mutable transient can be reused only while it is private and no borrowed or
  persistent value refers to its storage.
- A matched arm that reconstructs a different variant must release the old
  value through the generated drop path and transfer the new value through the
  new owner path.
- A parameter that escapes through a returned value, closure, or stored field is
  treated as an escape. The compiler must not apply an in-place reuse transform
  to that shape.
- Explicit `free` and generated drop walkers have separate contracts. A raw
  backing pointer is released by the owner named in the boundary contract, not
  by an arbitrary alias.

## Raw backing storage and pinned migration constraint

The current public `Array` and `Buffer` modules are `collections/lib/std/array.talma`
and `collections/lib/std/buffer.talma`. Their names, signatures, traps, limits,
and explicit-free rules remain stable under this decision. Raw backing stores
contain `i64` or bytes, never an owned `String` or ADT element. Aliased handles
share the same allocation until growth; after growth or `arrFree`/`bufFree`, a
handle must not be used. The source-derived raw limits and trap behavior are
recorded above.

A future owned-element container uses `arcs/prereqs/lib/std/pre/` until it is
admitted by `arcs/prereqs/STRUCTURE-REGISTRY.md`. It must not collide with an
existing `std/*` module and must use the current module roots explicitly.

A migration of `Array` or `Buffer` requires a new registry row, a compatibility
plan, alias and release fixtures, and the relevant memory checks. A raw pointer
field is excluded from automatic ownership unless the compiler proves the
required ownership condition.

## Derived complexity and allocation per operation

Persistent map and set operations retain their registered structure contracts.
An owned-element wrapper adds the allocation and drop work required by its
representation; it does not claim constant allocation for every operation. A
builder can reuse private backing storage only under the alias and escape rules
above. The exact allocation count is a measurement claim and needs the named
fixture and instrument.

### Historical owned-storage probe matrix

The following are historical records, not new measurements. Positive fixtures
required exit 0, exact output, `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, and
clean Valgrind results under the recorded compile and run caps:

| fixture | historical instrument result and coverage |
|---|---|
| `owned_map_keys.talma` | `MFL 29 29 0`, `WATCH 3`; owned `String` keys and old/new bindings |
| `owned_map_values.talma` | `MFL 70 70 0`, `WATCH 2`; owned values, hit wrappers, replacement, and removal |
| `owned_set_string.talma` | `MFL 14 14 0`, `WATCH 2`; duplicate equal keys keep one key cell |
| `owned_map_adt.talma` | `MFL 44 44 0`, `WATCH 3`; nested map, option/result, and error-path drops |
| `owned_wrapper_adt.talma` | `MFL 20 20 0`, `WATCH 1`; wrapper and pair cells drop owned fields |
| `owned_node_list.talma` | `MFL 6 6 0`, `WATCH 1`; recursive nodes and a shared tail alias |
| `owned_alias_move.talma` | `MFL 53 53 0`, `WATCH 4`; aliases, persistent update, move, and duplicate keys |
| `raw_array_buffer.talma` | `MFL 17 17 0`, `WATCH 1`; explicit raw free and no element drop |
| `transient_builder_probe.talma` | `MFL 7 7 0`, `WATCH 2`; private builder conversion and `bufFree` |
| `owned_diag_helper_param.talma` | `MFL 5 1 4`, `WATCH 1`; carried diagnostic with `LIVE > 0`, not a positive fixture |

The interposer counts libc `malloc` and `free`; matching totals do not attribute
a leak to a field. Valgrind memcheck cannot see an RC imbalance that nets to
zero, so the interposer count is the balance check. Poison covers dropped Talma
cells, not raw libc backing stores. The full rows, commands, host metadata, and
instrument limits are at `pre-cleanup:arcs/prereqs/OWNED-STORAGE.md` §7.

### Derived bounds

- Node or wrapper construction and field access are O(1) time and O(1) cells per
  constructor call: one cell allocation plus one reference increment per
  retained heap field.
- `stringCopy` and `bufToString` allocate one O(1) cell of `24 + len` bytes and
  copy O(len) payload bytes. Dropping the String cell is O(1).
- Map and set operations use O(log n) comparator calls under the AVL height
  bound. Insert and remove allocate O(log n) persistent path-copy nodes;
  lookup allocates only the `Option` result wrapper.
- Shared-subtree drop is O(number of nodes whose last reference is released).
- Raw `Array` push and append inside capacity, and the corresponding `Buffer`
  operations, are O(1); growth copy is O(n), growth is amortized O(1), and free
  is O(1). `bufToString` performs O(n) copy and UTF-8 validation.
- Owned-container drop is O(number of cells reached by the drop walker), and O(1)
  for an empty container.

## Compiler-change trigger and falsifiers

A compiler change is required only when a named tool requirement cannot be met
by the library contract and the missing condition is in the compiler ownership,
drop, or reuse path. The change record must name the affected modules, the
immediate parent seed, positive and fire-on-fault tests, and the memory gate.

Falsifiers are an unsafe alias admitted by a reuse transform, a double drop or
leak on a moved or aliased value, a public transient escaping its module, a
pinned `Array` or `Buffer` contract changing without a replacement row, or a
compiler change without the required parent fixed-point and memory evidence.

## Non-claims

This decision adds no JSON parser or serializer, no float type or operation, no
regex or glob library, no phase-2 tool benchmark, and no general reuse or timing
claim. It does not change compiler source or the seed.
