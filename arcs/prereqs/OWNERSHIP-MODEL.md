# Single-sourced ownership model and compiler as customer

Status: current rule summary restored from
`pre-cleanup:arcs/prereqs/OWNERSHIP-MODEL.md`. The full historical record is at
that path. Current compiler modules are under `current/lib/cmp/`.

## Single-sourced ownership model contract

The restored contract has ten rules. They are contracts, not a claim that every
allocation path has been measured:

1. Public persistent values carry automatic reference-count drop. Public
   collection operations return a new immutable value or an `Option`/`Result`;
   owned `String` and ADT elements in containers are refcounted cells. Shared
   subtrees increment on retain and drop on the last reference.
2. Private transients that never escape are allowed behind module boundaries.
   A builder must be converted to an immutable public value or explicitly freed
   before it returns; it cannot appear in a public field, accessor, or handle.
3. Raw backing handles use single-owner explicit release. Pinned `Array` and
   `Buffer` hold `i64` or byte storage with `arrFree`/`bufFree`; aliases share
   the backing pointer until growth, and bounds or capacity failures trap with
   exit 136. A signature, shape, trap, limit, or free-rule change needs a
   replacement record.
4. Borrowed raw `ptr`/`len` fields remain unowned under the F3 drop rule. The
   owner keeps the pointed-to storage alive for the borrower's full lifetime;
   the drop walker does not free a raw pointer field. Compiler source slices
   follow the same rule.
5. `String` is immutable and RC-owned. A `StringView` is an immutable borrowed
   view whose view cell owns one reference to its owner; dropping the view
   releases the view and then the owner reference.
6. `Option`, `Result`, and `Error` follow the same automatic RC drop rule.
   Missing keys and membership use `Option`; fallible operations use `Result`;
   bounds and capacity traps remain exit 136 and invalid UTF-8 traps remain exit
   137. A failed operation does not publish a partial write.
7. Alias bindings remain live together. Each owner drops its own reference and
   the last owner releases the cell. Move-style non-tail `let` transfers a value
   without an extra owner; persistent update keeps old and new bindings valid;
   empty or nullary values follow their immediate-value rules; duplicate equal
   keys retain the existing key cell and drop the incoming duplicate.
8. An `extern` caller owns pointer lifetime. Libc-returned pointers are valid
   only for their documented call lifetime; wrappers copy into caller buffers
   or owned values before returning. Collection APIs do not expose raw backing
   pointers. A `data` form declares the required `malloc` extern.
9. A transient builder either converts to an owned value, such as `bufToString`
   returning `Result String Error`, and then calls `bufFree`, or returns an
   explicit single-owner handle that the caller frees once.
10. Compiler and library rules agree except for explicitly recorded
    process-lifetime exceptions. An exception names its owner, trigger, and
    release condition; it is not a second ownership model.

The historical fixture and compiler-inventory evidence is at
`pre-cleanup:arcs/prereqs/OWNERSHIP-MODEL.md` and
`pre-cleanup:tiers/talma_r8/COMPILER-INVENTORY.md`.

## Generic and JSON-shaped ownership probes

The required probe shapes are ordinary `Option`, `Result`, and `Error` values,
root match helpers, alias binds, non-tail let shapes, and nested ADT construction
and release. A new recursive or immediate tagged type needs a probe before its
shape is admitted.

A JSON-shaped value needs a named consumer and a registry row before a new
representation is introduced. The probe must cover a non-nullary end variant and
a root separation case where those shapes are used.

The historical probe matrix covers `generic_box_pair`, `generic_list`,
`generic_tree`, `owned_map_roots`, `owned_set_roots`, `json_surrogate`, and
`compiler_mixed_record`. It exercises owned `String` and ADT fields, live aliases,
shared subtrees, persistent old/new bindings, raw unowned source slices, and
explicit caller release. Positive fixtures require exact output,
`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, and clean Valgrind results under
the recorded conditions. Exact output and instrument rows are in
`pre-cleanup:tiers/talma_r8/RESULTS.md`.

| fixture | historical output and interposer line |
|---|---|
| `generic_box_pair.talma` | `RESULT 28`; `MFL 4 4 0 113` |
| `generic_list.talma` | `RESULT 23`; `MFL 4 4 0 121` |
| `generic_tree.talma` | `RESULT 24`; `MFL 4 4 0 136` |
| `owned_map_roots.talma` | `RESULT 19`; `MFL 42 42 0 1534` |
| `owned_set_roots.talma` | `RESULT 5`; `MFL 14 14 0 550` |
| `json_surrogate.talma` | `RESULT 62`; `MFL 30 30 0 797` |
| `compiler_mixed_record.talma` | `RESULT 65`; `MFL 3 3 0 73` |

The fourth interposer field is requested bytes in the historical record. Each
positive row also required clean Valgrind output. These are historical probe
rows, not current allocation targets.

The JSON surrogate is a fixture-local shape, not a JSON parser or serializer.
Its root stays separate from `std/map`, `std/set`, `std/error`, `std/sort`, and
unrelated local data because the carried `vtFindByTag` cross-type tag collision
can select another type's entry. A recursive nullary end variant uses the
recorded non-nullary surrogate shape; a named requirement that needs JSON plus
those collection roots requires a bounded compiler decision.

## Conservative reuse-gate contract

Reuse is a compile-time candidate, not a guaranteed optimization. The restored
static gate has two parts:

- **GATE-A** requires exactly one parameter, a drop-tracked data type, and a
  borrow-classified non-escaping parameter. The body has the recorded `let`/var
  around a switch shape, and every matched arm reconstructs the same variant it
  matched. The default arm must be a same-type constructor call or an allowed
  non-heap leaf. Another arm, a variant-changing reconstruction, or a
  non-constructor result rejects the definition.
- **GATE-B** requires every call site of a candidate to pass either a non-`TVar`
  owned expression or a bare `TVar` occurring exactly once in its enclosing
  body. A shared, aliased, or read-after call site disqualifies the candidate.

`consumedByTransmute` suppresses the caller's drop when a binding is consumed
into a transmuted result. Same-variant reconstruction preserves the type and
size class, so the in-place stores cannot overflow the cell.

A fire also requires emitted same-variant in-place store evidence, a matched
control with a measured allocation decrease and output equality, and clean
soundness instruments. Shared, aliased, read-after, escaping, non-same-variant,
and multiple-parameter shapes must not be transmuted.

The historical fire/control pairs are `reuse_generic_fire.talma` versus
`reuse_generic_control.talma` and `reuse_json_fire.talma` versus
`reuse_json_control.talma`. Each fire emitted two `store.i64` instructions;
each matched control emitted zero and used four more allocated cells and 128
more requested bytes for the generic shape, or seven more cells and 224 more
requested bytes for the JSON shape, with equal output and clean soundness
instruments. Non-fire controls cover shared alias, escape, variant change,
multiple parameters, a second generic instantiation, and `Array`/`Buffer`.
The exact rows and limits are at `pre-cleanup:tiers/talma_r8/RESULTS.md`; a
fire result is not a general reuse claim.

A non-fire result keeps the existing allocation and release path. Current
behavioral fixtures are under `tests/`; a new compiler change needs its own
positive and fire-on-fault arms.

## Compiler-as-customer contract and inventory summary

The compiler consumes the same ownership policy for its records, helpers,
prelude injections, drop synthesis, and reuse paths.

- Compiler structures `Token`, `Surface`, `Term`, `FnSig`, `FnEntry`,
  `DataEntry`, `DefnEntry`, `Program`, `Type`, `CoreType`, and `CallConv` are
  compiler-internal values with the ownership rules of their source module.
- Compiler raw `buf*` and `list*` storage and source/output buffers have an
  explicit process-lifetime exception when release is deferred. The exception
  is carried in `docs/FINDINGS.md` and is not a general leak claim.
- Prelude injection adds runtime support to compiled programs. It must not
  change the ownership of an existing source value without a drop-path check.
- Drop synthesis covers heap-typed fields and generated walkers. Raw pointers
  and source-slice fields remain unowned unless explicitly owned by a boundary
  contract.
- Reuse transforms inspect the same alias and variant conditions as the library
  contract. A compiler-only relaxation requires a new decision and measurements.

The historical inventory records compiler-local process-lifetime exceptions for
`buf*`/`list*` growth, `readAll`, and output buffers; raw pointer and
source-slice fields remain unowned. It also records the carried `bufGrow` and
`listGrow` old-block release gaps and the `bufPushDec` signed-minimum defect as
historical findings, not fixed behavior. The current open findings and their
owners are in `docs/FINDINGS.md`.

The historical full inventory is at
`pre-cleanup:tiers/talma_r8/COMPILER-INVENTORY.md`. The current module map is in
`docs/ARCHITECTURE.md`.

## Compiler-record mapping

A compiler change record names the source module, helper, prelude injector,
drop walker, borrow classification, or reuse path it changes. It also names the
reader or mirror site that must be updated and the fixture that distinguishes
the old and new behavior. A source change without a record mapping is incomplete.

## Falsifiers, instrument limits, and non-claims

Falsifiers are a compiler and library disagreement over increment, drop, or free
responsibility; a reuse gate that admits an unsafe alias or misses a required
named-tool shape; a process-lifetime exception without an owner and trigger; or
a compiler source change without the immediate-parent fixed-point and memory
evidence.

Poison and dec-below-zero traps detect selected ownership bugs. The malloc/free
interposer sees libc allocation calls and requested bytes. Valgrind can detect
selected invalid accesses and leaks under its own limits. None of these
instruments proves every allocation path is correct.

This decision adds no item-5 library, JSON parser, float type, regex or glob
library, phase-2 benchmark, surface rewrite, or timing claim. It does not change
compiler source or the seed.
