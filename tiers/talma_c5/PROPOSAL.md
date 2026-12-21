# talma_c5 proposal: generic ordered `Map` (`std/map`)

As-built record for the fifth tier of the phase 1 item 3 arc
(`talma_collections/ARC-PROPOSAL.md` §3.4, §3.6, §3.7, §4, §5.1 `talma_c5`
row, §5.2, §6, §7, and §8). Baseline: `main` at
`d420ce022b8174a35deba6269a2c1766bb30c1be`, working tree clean. Parent seed:
`talma_c4/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, compiler decision, and library root

`talma_c5` adds the generic ordered `Map` type and the three persistent AVL
operations `mapLookup`, `mapInsert`, and `mapRemove` as the library module
`talma_collections/lib/std/map.talma`. The compiler source and frozen seed are
byte-identical copies of `talma_c4`. No compiler type, builtin, parser form,
prelude name, cell shape, drop rule, loader rule, old stdlib module,
`talma_build.sh`, `talma_m8`, or Fungal file is changed.

**Compiler decision.** The measured c4 seed already compiles and runs generic
`data`, generic `defn` templates with explicit type arguments, `FnType`
comparator parameters, pattern matching on generic recursive data, closures,
and recursive generic calls on the same type parameters. `map.talma`
therefore uses only that existing surface: one `Map` data declaration with
`MapEmpty`/`MapNode`, generic helper templates, explicit type arguments on all
generic calls, and match patterns for every Map field read. No direct generic
accessor call is used. Falsifier: any required diff to
`talma_c5/src/compiler.talma`, any new prelude function name, or an emitted
`.clif` difference between the parent c4 seed and the child c5 seed on the
same source. None was observed; C5a and C5d measure the standalone compile and
source/seed identity.

**Scope as built.** Create `talma_collections/lib/std/map.talma`;
`talma_c5/src/compiler.talma` and `talma_c5/frozen.clif` as byte-identical
copies of c4; `talma_c5/PROPOSAL.md`, `talma_c5/FREEZE_READINESS.md`,
`talma_c5/check-step.sh`, and `talma_c5/test/` fixtures; update
`.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`, and
`docs/PERFORMANCE_DISCIPLINE.md`. `std/set`, `std/fallible`, tiers
`talma_c6`-`talma_c7`, compiler changes, old stdlib changes, existing c1-c4
module source, `talma_build.sh`, `talma_m8`,
`talma_collections/ARC-PROPOSAL.md`, `docs/TOOL_LANGUAGE_PLAN.md`,
`RESULTS.md`, Fungal files, and benchmark reruns are out of scope.

**Library root decision.** The module lives only under
`talma_collections/lib/std/`. The old root `talma_stdlib/lib/std/` keeps its
eight baseline files and hashes. Direct fixtures pass both roots:
`-I talma_collections/lib -I talma_stdlib/lib`. The unchanged driver contract
is `talma_build.sh <root> -I talma_collections/lib`, because the driver
appends `talma_stdlib/lib` after user roots.

**Compiler interaction found during implementation.** The c4 seed's
`matchScrutineeMaybeImmediate` chooses the immediate-aware tag expression by
looking up the first match case's numeric tag through `vtFindByTag`; that
lookup returns the first variant entry with that tag across all instantiated
types. `Map` tags `0`/`1` collide with `Option` tags `0`/`1`. When `Option` is
instantiated before `Map`, Map matches lose the immediate guard and a lookup
on `MapEmpty` reads at `(1 << 1) | 1 - 4 = -3`; the minimal reproducer
`(use "std/map")` with an `Option` helper defined before the first map
construction crashed under Valgrind with an invalid read at
`0xfffffffffffffffd`. The library places a concrete private definition
`mapBootstrapEmpty () (Map i64 i64) (mapEmpty i64 i64)` in `map.talma`; module
forms are scanned before root forms, so Map's tag entries precede any
root-instantiated `Option` entry in `vtFindByTag` and MapEmpty matches keep
the immediate-aware tag read. C5a checks the emitted `MapEmpty` constructor
is the tagged immediate with no malloc call and C5a/C5b fixtures exercise
empty-map lookup under both i64 and String instantiations. This is a library
mitigation of an open seed finding, not a compiler fix; the finding and owner
are recorded in §7 and `FREEZE_READINESS.md`.

---

## 2. Baseline

Auditor-observed baseline at `d420ce022b8174a35deba6269a2c1766bb30c1be` on
clean main, confirmed before implementation:

- `talma_c4/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_c4/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c3/frozen.clif`, `talma_c2/frozen.clif`,
  `talma_c1/frozen.clif`, and `talma_m8/frozen.clif`.
- `talma_stdlib/lib/std/` contains exactly `args.talma`, `bytes.talma`,
  `dir.talma`, `env.talma`, `io.talma`, `path.talma`, `stat.talma`, and
  `sys.talma` with the hashes in `talma_collections/ARC-PROPOSAL.md` §2.1.
- `talma_collections/lib/std/` contains exactly `array.talma`, `buffer.talma`,
  `compare.talma`, `error.talma`, `option.talma`, `result.talma`, and
  `sort.talma`; `talma_c5/` and `map.talma` do not exist. Prior module hashes
  are rechecked in C5a and C5d.
- Current correctness gate: `bash talma_c4/check-step.sh`; CI builds the
  0.137.1 assembler under Rust 1.99.1, runs `bash assembler/check-step.sh`,
  then runs the current tier gate.

---

## 3. Module contracts and behavior

### 3.1 `std/map`

`talma_collections/lib/std/map.talma` has exactly this public surface,
import, and extern:

```
(export Map mapLookup mapInsert mapRemove)
(use "std/option")
(extern "malloc" ((size i64)) ptr)
(data (Map K V)
  (MapEmpty)
  (MapNode (key K) (val V) (left (Map K V)) (right (Map K V)) (height i64)))
```

The module has one export form with exactly `Map`, `mapLookup`, `mapInsert`,
and `mapRemove`; one import `std/option`; one source extern `malloc`; one
`data` declaration; and no `Result`/`Error` import or return type. Private
helpers (`mapBootstrapEmpty`, `mapHeight`, `mapMake`, `mapBalance`,
`mapInsertGo`, `mapHas`, `mapMinKey`, `mapMinVal`, `mapRemoveMin`,
`mapRemoveGo`) stay private. There is no `mapSize`, `mapKeys`, fold, iteration
helper, clear, `mapData`, or raw pointer surface. The data export unit exposes
the type `Map`, variants `MapEmpty`/`MapNode`, constructors `mapEmpty`/`mapNode`,
and accessors `mapNodeKey`, `mapNodeVal`, `mapNodeLeft`, `mapNodeRight`, and
`mapNodeHeight`. Emitted symbols for both `i64` and `String` instantiations
are checked in C5a (`%v$$std_2fmap$$MapEmpty$String$String`,
`%v$$std_2fmap$$MapNode$String$String`, `MapNode$String$StringKey/Val/Left/Right/Height`);
fixtures read Map fields through `match` patterns and never call the generic
field accessors directly, because the c1 generic-accessor surface finding
remains open.

Generic functions are declared with type parameters in the name position and
called with explicit type arguments before value arguments:

- `(defn (mapLookup K V) ((m (Map K V)) (k K) (cmp (FnType (K K) i64))) (Option V) ...)`, called as `(mapLookup String i64 m k cmp)`.
- `(defn (mapInsert K V) ((m (Map K V)) (k K) (v V) (cmp (FnType (K K) i64))) (Map K V) ...)`, called as `(mapInsert String i64 m k v cmp)`.
- `(defn (mapRemove K V) ((m (Map K V)) (k K) (cmp (FnType (K K) i64))) (Map K V) ...)`, called as `(mapRemove String i64 m k cmp)`.

**Representation and ownership.** `MapEmpty` is a nullary constructor of a
directly recursive type and follows the R1 immediate representation: the
emitted constructor computes `(tag << 1) | 1` with no malloc call (C5a checks
the emitted body). `MapNode` is a 56-byte cell (16-byte header plus five
8-byte slots); the emitted constructor calls `malloc 56` (C5a checks the
constant). A map owns its key `K`, value `V`, and recursive child maps through
the ordinary synthesized data-field drop chain; shared subtrees use the
existing RC rules. No explicit free API or raw pointer/backing surface exists.

**Drop-friendly alias binds.** The c4 seed places scope-end drops only on
value-emittable positions and leaves dead parameters or match-field bindings
on tail calls undropped; non-tail heap constructor arguments are incremented
by the call site. Generic heap-typed Map code therefore uses private alias
binds of the form `(let x_old (if (icmpEq 1 1) x x) ...)` on branches where an
owned reference is dead, and uses tail constructor/helper calls where a value
is transferred into a new cell. These binds are ordinary source, use the existing integer
equality builtin as a constant condition, and place the dead reference on the
compiler's existing scope-end drop path. They do not
change cell layout, RC rules, drop synthesis, or reuse. The String
key/value/shared-tree fixture uses inline matching, non-tail `let` shapes, and
bound string literals; its comparator lambda also binds its key parameters
through the same alias shape so the borrowed heap arguments incremented at the
Map's indirect comparator call are released by the callee. Falsifier: a
non-zero interposer `LIVE` or a Valgrind invalid read/leak on the drop fixture,
or an emitted Map function that adds an allocation or drop rule not present in
the seed.

### 3.2 Comparator contract

`cmp` is a caller-supplied `FnType (K K) i64` value, normally a lambda
expression or let-bound lambda calling `std/compare` (`cmpI64`, `cmpString`,
`cmpBytes`) or composing key fields. A bare top-level function name is not
first-class under the current surface. Negative means the first key is less,
`0` means equal, positive means greater. The comparator defines a total order
on the key domain, and `cmp == 0` is key equality. A comparator violation is a
caller contract error; it may make lookup miss or replacement ambiguous, and
AVL balance remains a structural invariant that does not become memory-unsafe.
Comparator closure allocation is caller-side and outside the Map functions.

The i64 fixtures pass a lambda calling `cmpI64`; the String fixtures pass a
let-bound lambda calling `cmpString` with the drop-friendly alias binds
described above. Falsifier for the comparator path: an equality-branch
mutation, a missing `call_indirect` in the emitted comparison path, or an
operation that never invokes the supplied comparator. C5b fires three
equality-branch mutations and checks the emitted indirect-call path.

### 3.3 Operations, persistence, and AVL invariants

- `mapLookup (m) (k) (cmp) -> (Option V)`: walks the tree comparing `k` with
  each node key; when `cmp k key < 0` it follows left, when `> 0` it follows
  right, and when `== 0` it returns `(some V value)` with the stored value.
  An absent key or `MapEmpty` returns `(none V)`. Time is `O(height)`
  comparisons; there is no map mutation and no new Map node; the result
  allocates only the returned Option cell (`None` 16 bytes, `Some` 24 bytes by
  the c1 layout).
- `mapInsert (m) (k) (v) (cmp) -> (Map K V)`: persistent AVL insertion. For an
  existing key (`cmp == 0`) it replaces the value and keeps the existing key;
  the new `k` argument is not stored and is dropped according to caller
  ownership. For an absent key it inserts a new `MapNode` leaf (`height = 1`,
  children `MapEmpty`) and path-copies/rebalances to the root. Old trees
  remain valid and share untouched subtrees; the returned tree owns its
  keys/values; old tree cells drop by RC when unshared. Path copy allocates
  `O(log n)` `MapNode` cells plus any rotation nodes.
- `mapRemove (m) (k) (cmp) -> (Map K V)`: persistent AVL deletion. An absent
  key returns the input map unchanged with no new nodes (C5c compares the
  interposer allocation counts against a no-remove control: both `MFL 12 12
  0`). A present key returns a new path: leaf removal returns `MapEmpty`,
  one-child removal returns the child, and two-child removal takes the
  in-order successor key/value from the right subtree and removes the
  successor node from that subtree. Old trees remain valid; removed key/value
  references drop when the old tree is no longer shared. Path
  copy/rebalance allocates `O(log n)` `MapNode` cells.

**AVL invariants.** Define `height(MapEmpty) = 0` and
`height(MapNode) = 1 + max(height(left), height(right))`. The balance factor
`height(left) - height(right)` stays in `{-1, 0, 1}` after every insert,
remove, and rotation. Rotations cover LL/LR/RR/RL and preserve comparator BST
order and node heights. In-order traversal of any returned tree yields keys in
ascending comparator order. Insertion and removal do not preserve insertion
order; internal tree shape is not an API contract. A map with `n` keys has
`height = O(log n)`, so lookup/insert/remove take `O(log n)` comparator/key
steps plus constant rotations per level. Falsifiers: a balance-factor
violation in a fixture, non-ascending in-order traversal, stored height
different from `1 + max(children)`, height above the AVL bound for the tested
size, or a leak/use-after-free on shared trees. C5b fires rotation, balance
direction, and height-update mutations against `map_boundary.talma`; C5c runs
the AVL/order/height fixtures at 8, 16, and 32 keys and removal sequences;
C5d checks the unchanged seed fixed point.

**Failure behavior.** `mapLookup`/`mapInsert`/`mapRemove` return no error
value for comparator violation or libc allocation failure; those failures are
outside the contract as with existing data constructors. No bounds, `Result`,
or trap API exists for Map, so no trap fixtures are invented for it. No hash
table, collision chain, load factor, or rehash exists.

---

## 4. Derived complexity, allocation, and measurement record

All entries are derived from the module code and the `talma_collections` arc
§6.1 Map row; they are not timing claims.

| operation | derived time | derived extra space | derived allocation | falsifier |
|---|---|---|---|---|
| `Map` height | `O(log n)` for `n` keys by AVL invariant | live tree `O(n)` 56-byte nodes | node 56 bytes; `MapEmpty` immediate 0 bytes | measured balance/height failure, superlogarithmic height, or MapNode size other than 56 |
| `mapLookup` | `O(log n)` comparator/key steps | `O(1)` traversal state | 0 MapNode cells; only returned Option cell (`None` 16, `Some` 24 bytes) | a MapNode allocation on lookup, missed comparator call, or non-`O(log n)` traversal |
| `mapInsert` | `O(log n)` comparator/key steps plus constant rotations per level | old tree remains valid; path copy `O(log n)` nodes; shared subtrees RC-owned | `O(log n)` 56-byte MapNode cells (path plus rotation nodes) | path allocation outside `O(log n)`, loss of old-tree validity, or leak/UAF on shared trees |
| `mapRemove` | `O(log n)` search/delete steps plus constant rotations per level (present key); absent no allocation | same as insert; dropped/removed key/value drops when unshared | absent 0 new nodes; present `O(log n)` 56-byte MapNode cells | absent remove allocates a MapNode, path allocation outside `O(log n)`, or old-tree corruption/leak |
| drop of unique `n`-node tree | `O(n)` node visits by synthesized drop walker | `O(1)` recursion/state | frees `O(n)` MapNode cells and owned key/value cells | nonzero interposer `LIVE` after all references drop, or Valgrind leak |
| comparator closure | caller-side allocation | caller-owned closure | caller-side (Map allocates no closure) | Map emitting a closure allocation or retaining comparator |

**Measured functional instruments.** The c5 gate embeds a malloc/free
interposer (`LD_PRELOAD`, counts libc `malloc` and `free` calls and prints
`MFL <malloc> <free> <live>`) and runs:

- `map_string_drop.talma` under the interposer: exit 0, `MFL 29 29 0`
  (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`); Valgrind 3.28.1 with
  `--leak-check=full --error-exitcode=99` reports `ERROR SUMMARY: 0 errors
  from 0 contexts`, no invalid read/write, no definite leak.
- `map_absent_remove.talma` and `map_absent_control.talma` under the
  interposer: both exit 0 and report `MFL 12 12 0`; equal `MALLOC`/`FREE`
  counts show absent remove adds no node allocation.
- `map_alloc_shapes.talma` under the interposer: exit 0, `MFL 18 18 0`; this
  fixture performs empty-map lookup, one-key insert and lookup, three-key
  insert/rotation, duplicate-key replacement, remove-root (two-child), lookup
  on old and new shared maps, and drop of all maps.
- `map_positive.talma` and `map_boundary.talma` run exit 0; `map_boundary`
  checks AVL/order/height at 8, 16, and 32 keys and remove-all/remove-every-
  other sequences.

Instrument limits: the interposer counts libc malloc/free calls only and
cannot attribute a missing free to a field; Valgrind cannot see RC imbalance
that nets to zero; poison does not cover raw libc backing stores; fixed point
is blind to library-only modules; comparator closure allocation is caller-side
and outside Map; T18 reuse is not claimed for Map cells. No timing measurement
was made.

---

## 5. Gate plan and as-built fixtures

`talma_c5/check-step.sh` copies `talma_c4/check-step.sh`, adapts the top-level
`SRC`, `PARENT_FROZEN`, header/echo, and steps (1)-(8) tier labels, extends the
seven inherited module-set list strings from
`"array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma "`
to
`"array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma "`
at C1a, C2a, C2d, C3a, C3d, C4a, and C4d, keeps every other inherited
assertion, fixture, cap, hash, and path unchanged, and appends a C5 block
before the final size line. The seven list extensions are required because
`map.talma` lives in the shared `talma_collections/lib/std` root; they are the
only inherited assertions modified. The script is mode 755 and `bash -n`
clean.

Fixtures under `talma_c5/test/`:

- `use_map.talma`: minimal import/insert/lookup before-failing and standalone
  use fixture; fails with `module not found` naming `std/map` under c4-only,
  old stdlib, and empty scratch roots, and compiles/runs exit 0 with both
  current roots.
- `map_positive.talma`: i64 and String keys; empty lookup `None`;
  insert/lookup/replace/remove; duplicate key replacement; old-map validity;
  missing lookup; remove absent; leaf/one-child/two-child removal; empty map
  after removing a leaf; ascending/descending/zigzag rotations checked through
  `heightOf`, `checkAvl`, `inorderGo`, `countGo`; explicit `mapEmpty`/`mapNode`
  constructor use and pattern field checks; explicit generic calls and
  `cmpI64`/`cmpString` comparator lambdas.
- `map_boundary.talma`: AVL/order/height boundary fixture with 8 ascending,
  16 descending, and 32 alternating keys; duplicate insert; remove root;
  remove all keys; remove every other key; old/new validity; `MapEmpty`
  immediate behavior; no insertion-order promise.
- `map_string_drop.talma`: drop-friendly String key/value/shared-tree fixture
  with bound literals, inline matching, non-tail `let` shapes, insert of three
  keys, replacement with a longer value, remove-root successor path, old/new
  lookups, and drop of both old and new maps; interposer `MFL 29 29 0`, Valgrind
  clean.
- `map_absent_remove.talma` and `map_absent_control.talma`: absent remove
  returns the input map unchanged with no new MapNode allocation; interposer
  counts match control (`MFL 12 12 0` each).
- `map_alloc_shapes.talma`: representative allocation shapes under the
  interposer (empty lookup, one insert/lookup, rotation, replace, two-child
  remove, shared old/new lookups, drop): `MFL 18 18 0`.
- Fault targets reuse `map_positive.talma` (comparator equality, variant
  names), `map_boundary.talma` (rotation/balance/height), and
  `map_string_drop.talma` (String key/value drop path).

C5 gate arms:

- **C5a:** exact module set; prior c1-c4 and old stdlib hashes unchanged;
  exact export/import/extern/data contract, no `Result`/`Error`, no extra Map
  API, no raw backing surface, private helpers unexported; standalone compile
  with MapEmpty immediate constructor (no malloc) and MapNode 56-byte
  constructor; positive/boundary/use/alloc fixtures compile and run exit 0 with
  both current roots; emitted exported Map/constructor/accessor symbols and
  explicit generic calls present; before-failing `use_map.talma` fails with
  `module not found` naming `std/map` under c4-only, old stdlib, and empty
  roots.
- **C5b:** c5-owned malloc/free interposer on `map_string_drop.talma` requiring
  exit 0, `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0` (`MFL 29 29 0`);
  Valgrind memcheck requiring `ERROR SUMMARY: 0 errors`, no invalid read/write,
  no definite leak with explicit skip/version when absent; comparator call
  path (`call_indirect` count) and explicit generic calls checked; match-
  nonempty `sed` fire-on-fault arms on scratch library copies for comparator
  equality in lookup/insert/remove, rotation threshold, balance direction,
  height update, `MapNode`/`MapEmpty` variant names, and String key/value
  field drop path; instrument-limits statement.
- **C5c:** boundary/AVL/order fixtures exit 0; shared old/new validity;
  absent-remove no-allocation check with equal `MFL 12 12 0` control; allocation
  shapes `MFL 18 18 0`; MapEmpty immediate verified in C5a; String drop verified
  in C5b; module contract/no raw pointer surfaces verified in C5a; failure
  semantics note: comparator total-order violation is a caller contract error
  and not memory-unsafe; no trap fixtures invented for Map.
- **C5d:** c5 source and seed equal c4 source/seed; fixed point (5)/(8);
  seed size 1104842 and sha256 `390b27a0...`; source sha256 `f0b7c6ac...`;
  zero prelude in own `.clif`; source no top-level `use`/`export`;
  self-reproduction matches `talma_c5/frozen.clif`; old stdlib, c1, c2, c3,
  c4, and `map.talma` hashes match; `talma_collections/lib/std` contains
  exactly `array.talma buffer.talma compare.talma error.talma map.talma
  option.talma result.talma sort.talma`.

Measured gate result: `bash talma_c5/check-step.sh` exited 0 in 1m39.0s with
final line `all checks passed (.clif size: 1104842 bytes)`. All fault arms
failed their targets; outputs are in `talma_c5/FREEZE_READINESS.md`.

---

## 6. Measurement statement

`talma_c5` makes no performance claim. No runtime timing benchmark is required
or recorded. The compiler source, seed, old stdlib source, existing cell shapes,
and existing five workloads are unchanged, so the existing five workloads and
the strings benchmarks are not affected and were not rerun; their numbers in
`BENCHMARKS.md` are unchanged. No `RESULTS.md` is
added. Derived complexity, allocation, and functional interposer/Valgrind/
structural evidence are recorded in `talma_c5/FREEZE_READINESS.md`. If a Map
timing measurement is recorded later, it must follow
`docs/PERFORMANCE_DISCIPLINE.md` with at least three input sizes, exact
commands, machine, caps, N, minimum/median/variance, flags, instrument limits,
and `RESULTS.md`.

---

## 7. Findings disposition

- **Seed `vtFindByTag` cross-type tag collision (new, open, mitigated in
  library):** `matchScrutineeMaybeImmediate` resolves a match's first case tag
  by numeric tag across all instantiated types, so `Option` tag entries can
  shadow `Map` tag entries and drop the immediate guard for `MapEmpty` matches.
  Reproducer: a root importing `std/map` with an `Option` helper defined before
  the first map construction crashed under Valgrind with an invalid read at
  `0xfffffffffffffffd`. Mitigation: the concrete private `mapBootstrapEmpty`
  definition in `map.talma` orders Map's tag entries before root-instantiated
  Option entries. Owner: compiler/monomorphization tag lookup tier; no compiler
  change in c5.
- **c1 generic field-accessor direct surface calls** (carried, open): Map
  functions and fixtures read fields with `match` patterns only; no direct
  accessor call is used. C5a checks accessor symbols are emitted through the
  data export unit.
- **c1/c2 heap-data helper parameter and drop-placement behavior** (carried,
  open; manifested in Map library shapes): the fixed seed drops dead
  parameters/fields only on value-emittable branches and increments borrowed
  non-tail heap call arguments. `map.talma` uses private alias binds on dead
  branches and tail transfers where ownership moves into a cell; String
  fixtures use inline matching, non-tail `let` shapes, bound literals, and
  drop-friendly comparator lambdas. No compiler fix; falsifier is the
  interposer `LIVE == 0` and Valgrind clean results.
- **c3 T18 reuse non-fire on nonrecursive single-variant cells** (carried,
  open): c5 makes no T18 reuse claim for Map cells and adds no reuse gate;
  owner remains the compiler/reuse tier with the c3 reproducer
  `talma_c3/test/arr_rebuild.talma`.
- **F3 data-without-malloc latent crash** (carried): `map.talma` declares
  `(extern "malloc" ((size i64)) ptr)`; the latent compiler crash is not
  fixed. `MapNode` free uses the synthesized drop walker.
- **`bufPushDec`/F1 lexer and literal defects** (carried): fixtures use
  bound String literals and runtime arithmetic; no lexer or literal-lowering
  change.
- **F2 runtime bytes and noncharacter/normalization policy, `stringCopy`
  reconciliation, M9a/M9b poison tail, G10 fault algebra, prelude-scan
  conservatism** (carried): c5 adds no compiler, runtime prelude, poison,
  drop, or scan change. Poison does not cover raw libc backing stores;
  interposer and Valgrind cover malloc/free and invalid access.
- **String-literal valgrind temporaries** (carried): fixtures bind literals to
  `let` bindings.
- **No compiler or runtime fix** (this tier): compiler source and frozen seed
  are byte-identical to c4; no prelude, drop, reuse, poison, or loader change.
- **No performance claim** (this tier): recorded here,
  `talma_c5/FREEZE_READINESS.md`, and `BENCHMARKS.md`; no benchmark rerun or
  headline number change; no `RESULTS.md`.
- **No STOP condition fired**: the library compiles and runs through the c4
  seed with no compiler change; the tag-collision mitigation stays inside
  `map.talma`; AVL invariants and persistence hold; the drop-friendly
  interposer fixture reaches `LIVE == 0`; all fault arms fire; inherited gates
  needed only the seven recorded module-set list extensions; the gate finished
  in 1m39.0s, inside the 15-minute CI timeout.

---

## 8. Deviations and tracked findings

- The only inherited assertions changed are the seven module-set list lines
  C1a, C2a, C2d, C3a, C3d, C4a, and C4d, each extended by `map.talma`; the
  extensions are recorded in `FREEZE_READINESS.md` and match the changed list
  strings exactly.
- `mapBootstrapEmpty` is a private concrete definition in `map.talma` that
  anchors `Map i64 i64` before root Option instantiations for the seed's
  immediate-match classifier. It is a library side-effect of the seed tag
  collision finding, uses `mapEmpty`, allocates nothing, and is not exported.
- Private alias binds `(if (icmpEq 1 1) x x)` are used on dead Map
  parameters/match fields to place drops on the fixed seed's existing
  scope-end drop path; String comparator lambdas use the same pattern for
  borrowed heap key arguments. These are source shapes inside the existing
  surface, not compiler or runtime changes.
- Extra fixtures beyond the minimum positive/boundary/drop/use set were added
  for absent-remove no-allocation control, allocation shapes, and each
  fire-on-fault target; fixture hashes are recorded in
  `talma_c5/FREEZE_READINESS.md`.
- No trap fixtures were invented for Map because Map has no bounds, `Result`,
  or trap API; comparator violation is documented as a caller contract error.
- No compiler source, seed, old stdlib, c1-c4 module, old tier, build driver,
  arc proposal, plan, `RESULTS.md`, or Fungal file changed.
