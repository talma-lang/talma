# talma_r3 proposal: owned and drop-tracked element storage

As-built record for the third tier of the representation and sequencing
prerequisite arc (`talma_prereqs/ARC-PROPOSAL.md` §8.2, `talma_r3` entry).
Baseline `main`: `86c3c9392f114d1059128af8e8349cb3550e472e`, working tree clean.
Parent seed: `talma_r2/frozen.clif`, 1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`. Parent
compiler source: `talma_r2/src/compiler.talma`, 12208 lines, 629075 bytes,
sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`.

**Evidence labels.** A claim is measured when it names the command, instrument,
conditions, and output; derived when it names premises and the step;
hypothesis when it names the observation that would settle it; provisional
when a later tier owns the observation. Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, and decision

`talma_r3` probes owned `String` and ADT keys and values in node and wrapper
containers against raw backing storage, records the alias, move, and drop
contract for owned elements, records the migration constraint for pinned
`Array` and `Buffer`, and freezes `talma_prereqs/OWNED-STORAGE.md`. It is a
decision and probe tier. It copies `talma_r2/src/compiler.talma` and
`talma_r2/frozen.clif` byte-identically, adds no `.talma` module under
`talma_prereqs/lib/`, changes no compiler, library, runtime, assembler, driver,
or platform behavior, and makes no performance claim and no compile-time
scaling claim.

The decision record selects option (a): raw `i64`/byte `Array` and `Buffer`
backing storage keeps explicit free and no element drop, and owned-element
containers are ordinary ADT nodes or wrapper cells with automatic RC drop
behind module boundaries. The transient builder rule is part of option (a):
a builder that never escapes is converted to an immutable value or freed at
the boundary, and raw backing is released once per owning handle. The selected
option comes from the measured probes, not from a pre-written conclusion.
Option (b) is rejected because the library-only ADT/wrapper contract already
passes the measured probes; a compiler change would require a named tool
requirement that fails those bounds and would enter the separate conditional
`talma_r9` tier. Option (c) is rejected as the sole storage option because
escaping owned keys and values need persistent ADT nodes; the non-escaping
transient builder rule is retained within option (a).

Scope as built: `talma_r3/{src/compiler.talma,frozen.clif,PROPOSAL.md,
RESULTS.md,FREEZE_READINESS.md,check-step.sh,test/}`,
`talma_prereqs/OWNED-STORAGE.md`, `.github/workflows/ci.yml`, `README.md`,
`BENCHMARKS.md`, `archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, and `STATE.md`
Open findings only. `talma_r1/*`, `talma_r2/*`,
`talma_prereqs/ARC-PROPOSAL.md`, `talma_prereqs/POLICY.md`,
`talma_prereqs/STRUCTURE-REGISTRY.md`, `talma_prereqs/NUMERIC-COMPARATOR.md`,
`talma_prereqs/lib/std/pre/README.md`, the three pinned old roots,
`talma_o6/*`, older tier directories, `talma_build.sh`, `assembler/`,
`docs/history/`, and `archive/` are unchanged.

## 2. Storage contract and migration constraint

`talma_prereqs/OWNED-STORAGE.md` §4 records the owned element storage contract:
node and wrapper containers own one reference to each stored `String` or ADT
key and value; construction increments retained fields; scope exit drops the
last owner; generated drop walkers release `String` cells through
`%talmaDropString` and ADT fields through their instantiated walkers. Empty
containers use nullary/immediate constructors with no element cell. Error-path
`Option`/`Result`/`Error` values follow the same automatic RC drop. A future
module under `talma_prereqs/lib/std/pre/` declares its owned boundary, keeps
raw `ptr` fields unowned with explicit free, and needs a registry row in
`talma_r10`.

The alias, move, borrow, and drop rules are in `OWNED-STORAGE.md` §5: alias
bindings stay live together and drop cleanly; persistent map/set update keeps
the old binding valid; shared subtree references balance increments and drops;
duplicate equal keys keep the existing key cell and drop the incoming key;
duplicate equal values are distinct cells or a shared binding under two value
slots; read-only borrows appear in the comparator lambda; last-use and
non-tail move shapes transfer ownership; drop order is scope exit. Carried
findings stay recorded: c1/c2 heap-data helper parameter and drop-placement
behavior, and the `vtFindByTag` cross-type tag collision with its root
separation constraint.

The raw backing comparison and the migration constraint are in
`OWNED-STORAGE.md` §6: `Array` holds `i64` only and `Buffer` holds bytes only;
neither owns `String` or ADT elements through its public API; both require
explicit `arrFree`/`bufFree`; alias handles share the backing pointer and
length changes until growth; bounds and capacity traps are `exit 136`;
`Array` maximum is `1152921504606846975` and `Buffer` maximum is `4294967287`.
`Array` and `Buffer` names, signatures, traps, limits, explicit-free rules,
and module hashes remain pinned in `talma_collections/lib/std/`. New
owned-element containers live under `talma_prereqs/lib/std/pre/`; any public
`Array`/`Buffer` migration is a later bounded tier with a named tool
requirement, gate update plan, and before-failing and fire-on-fault arms.

## 3. Fixtures and probe results

`talma_r3/test/` holds ten fixture files plus the decision validator and CI
policy:

- `owned_map_keys.talma`: `Map String i64` empty lookup, distinct
  insert/lookup/remove, equal-key update with two distinct `String` keys,
  alias bindings, remove-absent, scope drop.
- `owned_map_values.talma`: `Map i64 String` and `Map String String` string
  values, `Option String` hit consumption, equal-key value replacement, remove
  dropping the stored value, duplicate equal values, shared value, aliases,
  empty map.
- `owned_set_string.talma`: `Set String` contains/insert/remove, duplicate
  equal insert with three-node shape assertion, aliases, remove-absent, empty
  set.
- `owned_map_adt.talma`: `Map String (Option String)` and
  `Map String (Result String i64)` nested ownership through map node,
  option/result, and `String`, with empty, nullary, `Ok`, and `Err` values.
- `owned_wrapper_adt.talma`: fixture-local `Wrap` and `Pair` fields of
  `String`, `Option String`, `Result String Error`, and `Error`, nested
  wrappers, aliases, shared `String` in two fields, empty/nullary and
  `Err`/`IoError` values.
- `owned_node_list.talma`: fixture-local recursive `LstS` with three nodes,
  traversal, shared tail alias while both bindings live, empty node, duplicate
  strings, clean drop of both bindings.
- `owned_alias_move.talma`: alias, move, and borrow matrix over `Option` and
  `Result` wrapper cells and `Map String String`, with old binding validity,
  remove while old binding live, duplicate equal key replacement, shared
  `String` in two map values, empty and error-path values.
- `owned_diag_helper_param.talma`: diagnostic fixture for the carried c1/c2
  heap-data helper-parameter and drop-placement behavior on owned container
  shapes, reporting `MFL 5 1 4` (LIVE > 0).
- `raw_array_buffer.talma`: pinned `Array` and `Buffer` operations, shared
  backing alias handles, growth, explicit single free, runtime bytes, empty
  containers.
- `transient_builder_probe.talma`: option (c) transient builder probe: helper
  builds a transient `Buffer`, converts with `bufToString`, calls `bufFree`
  before return, and returns the owned `Result String Error`; the caller binds,
  matches, and drops it with `LIVE == 0`.
- `decision_check.py` validates `talma_prereqs/OWNED-STORAGE.md`.
- `ci_policy.py` checks the two-job CI matrix and the `talma_r3` gate line.

Every positive fixture exits 0 under the seed-built compiler with
`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, and a clean Valgrind memcheck
summary. `talma_r3/RESULTS.md` holds the exact `MFL` lines, `WATCH` counts,
host conditions, commands, emitted `.clif` symbols, and instrument limits.
Derived complexity and allocation bounds with falsifiers are in
`OWNED-STORAGE.md` §8; they are kept separate from measured fixture results.

## 4. Gate plan and inherited adaptations

`talma_r3/check-step.sh` copies the `talma_r2/check-step.sh` body with exactly
the recorded inherited adaptations listed in `talma_r3/FREEZE_READINESS.md`
and appends the R3 block before the final size line. The standard chain builds
parent `P` from `talma_r2/frozen.clif`, `P` emits `talma_r3` source to
`clif_A`, `A` emits to `clif_B`, and `B` emits to `clif_C`; gate (5) reports
`same` because compiler source and no-flag emission are unchanged, and
gate (8) requires the fixed point `clif_B == clif_C`. The item 5 libraries
remain outside this tier.

The appended R3 block checks source and seed identity, fixed-point and
self-reproduction equality, zero marker and prelude, no top-level `use` or
`export`, decision-record validation and validator fire-on-fault mutations,
fixture presence and semantic anchors, positive compile/run, interposer
`MALLOC == FREE` and `LIVE == 0`, Valgrind positives with explicit host skip,
emitted drop-walker symbols and String watch, diagnostic `MFL` recording,
before-failing parent absence, fire-on-fault arms, pins, docs, CI policy,
executable checks, old-root manifest hashes, and non-claims. The fire-on-fault
arms include a wrapper field type change from `String` to `i64` that produces
`LIVE > 0`, removal of `arrFree` and `bufFree` that produces `LIVE > 0`, map
and set module equal-key/comparison mutations that fail the owned probes, and
fixture alias/duplicate-key/shared-subtree assertion mutations that exit
nonzero.

## 5. Measurement and non-claims

`talma_r3` is a probe, raw backing, and decision tier for item 5
prerequisites. Compiler source and seed are byte-identical to `talma_r2`, so
no runtime or compiler-pass complexity
changes, no compile-time scaling set applies, and no runtime benchmark row is
added to `BENCHMARKS.md`. Instrument results are correctness and allocation
balance evidence, not timing claims. Any future timing claim must follow
`docs/PERFORMANCE_DISCIPLINE.md` with commands, machine, caps, `N`, variance,
and instrument limits.

Falsifier for the scope claim: any diff to `talma_r1/*`, `talma_r2/*`,
`talma_prereqs/ARC-PROPOSAL.md`, `POLICY.md`, `STRUCTURE-REGISTRY.md`,
`NUMERIC-COMPARATOR.md`, `lib/std/pre/README.md`, `talma_o6/*`, a pinned old
root, an older tier gate or fixture, `talma_build.sh`, the assembler, compiler
behavior, or the seed hash. Falsifier for the storage decision: a positive
probe leaks (`LIVE > 0`), double-frees, drops a live alias, or loses a key or
value; a raw-backing option cannot be implemented without an unbounded
compiler change or a pinned-root change; or a node/wrapper option fails the
named `bjq`/`bdu` fixture output or allocation bounds. Falsifier for the
decision-record claim: a mutation of the selected option statement, alias/drop
clause, migration constraint, falsifier token, named tool requirement,
`talma_r10` registry amendment, or `talma_r9` trigger still passes
`decision_check.py`.

## 6. Findings disposition

No finding is deleted. Carried findings remain in
`talma_prereqs/ARC-PROPOSAL.md` §10 with their owners and triggers. The
`talma_r3` result settles the owned and drop-tracked element storage decision
for the named tool shapes and records the migration constraint for pinned
`Array` and `Buffer`. The c1/c2 heap-data helper parameter and drop-placement
finding remains open and is reproduced by `owned_diag_helper_param.talma` with
`MFL 5 1 4`; owner `compiler/RC ownership tier`. The `vtFindByTag` cross-type
tag collision remains open and its root-separation constraint applies to the
r3 fixtures; the r3 probes also record that combining `std/map` or `std/set`
with `std/error` or a local non-generic `data` declaration loses the
immediate-aware map/set guard; owner `compiler/monomorphization` tag lookup
tier. The `Map String (Result String Error)` monomorphization depth failure is
recorded for the same compiler owner. No algorithm verdict, failure channel,
view semantics, deep-stack strategy, or single-sourced compiler ownership
decision is claimed settled beyond this decision.
