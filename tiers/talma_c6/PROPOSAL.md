# talma_c6 proposal: generic ordered `Set` (`std/set`)

As-built record for the sixth tier of the phase 1 item 3 arc
(`talma_collections/ARC-PROPOSAL.md` §2.5, §2.6, §3.4, §3.7, §4, §5.1
`talma_c6` row, §5.2, §6, §7, and §8; `docs/TOOL_LANGUAGE_PLAN.md` phase 1
item 3 lines 80-82; `docs/PERFORMANCE_DISCIPLINE.md`). Baseline: `main` at
`6bc1ec6b31ccac346990164e7e9280d3c03dfc49`, working tree clean. Parent seed:
`talma_c5/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, compiler decision, and library root

`talma_c6` adds the generic ordered `Set` type and the three persistent AVL
operations `setContains`, `setInsert`, and `setRemove` as the library module
`talma_collections/lib/std/set.talma`, and measures coexistence of `std/map`,
`std/set`, and `std/option` in one root. The compiler source and frozen seed
are byte-identical copies of `talma_c5`. No compiler type, builtin, parser
form, prelude name, cell shape, drop rule, loader rule, old stdlib module,
`talma_build.sh`, `talma_m8`, prior module, `ARC-PROPOSAL.md`, or Fungal file
is changed.

**Compiler decision.** The measured c5 seed already compiles and runs generic
`data`, generic `defn` templates with explicit type arguments, `FnType`
comparator parameters, pattern matching on generic recursive data, closures,
and recursive generic calls on the same type parameters. `set.talma`
therefore uses only that existing surface: one `Set` data declaration with
`SetEmpty`/`SetNode`, generic helper templates, explicit type arguments on all
generic calls, and match patterns for every Set field read. No direct generic
accessor call is used. Falsifier: any required diff to
`talma_c6/src/compiler.talma`, any new prelude function name, or an emitted
`.clif` difference between the parent c5 seed and the child c6 seed on the
same source. None was observed; C6a and C6d measure the standalone compile and
source/seed identity.

**Scope as built.** Create `talma_collections/lib/std/set.talma`;
`talma_c6/src/compiler.talma` and `talma_c6/frozen.clif` as byte-identical
copies of c5; `talma_c6/PROPOSAL.md`, `talma_c6/FREEZE_READINESS.md`,
`talma_c6/check-step.sh`, and `talma_c6/test/` fixtures; update
`.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`, and
`docs/PERFORMANCE_DISCIPLINE.md`. `std/fallible`, `talma_c7`, compiler
changes, old stdlib changes, existing c1-c5 module source, `talma_build.sh`,
`talma_m8`, `talma_collections/ARC-PROPOSAL.md`,
`docs/TOOL_LANGUAGE_PLAN.md`, `RESULTS.md`, Fungal files, benchmark reruns,
and timing claims are out of scope.

**Library root decision.** The module lives only under
`talma_collections/lib/std/`. The old root `talma_stdlib/lib/std/` keeps its
eight baseline files and hashes. Direct fixtures pass both roots:
`-I talma_collections/lib -I talma_stdlib/lib`. The unchanged driver contract
is `talma_build.sh <root> -I talma_collections/lib`, because the driver
appends `talma_stdlib/lib` after user roots.

**Compiler interaction carried from c5.** The c5 seed's
`matchScrutineeMaybeImmediate` chooses the immediate-aware tag expression by
looking up the first match case's numeric tag through `vtFindByTag`; that
lookup returns the first variant entry with that tag across all instantiated
types. `Set` tags `0`/`1` collide with `Option` tags `0`/`1`, and `Map` tags
`0`/`1` also collide. `Option` is nonrecursive so its entry gives
`typeHasImmediateVariant = 0`; `Map` and `Set` are directly recursive with a
nullary variant, so an entry from either gives `typeHasImmediateVariant = 1`.
The library places a concrete private definition
`setBootstrapEmpty () (Set i64) (setEmpty i64)` in `set.talma`; module forms
are scanned before root forms, so Set's tag entries precede any
root-instantiated Option entry in `vtFindByTag` and `SetEmpty` matches keep
the immediate-aware tag read. The c6 C6b `anchor_remove` arm removes this
definition from a scratch `set.talma`, compiles and runs `set_option_only.talma`,
and measures exit `139`; with the anchor present the same fixture exits `0`.
This is a library mitigation of an open seed finding, not a compiler fix; the
finding and owner are recorded in §7 and `FREEZE_READINESS.md`.

---

## 2. Baseline

Baseline confirmed on clean `main` at
`6bc1ec6b31ccac346990164e7e9280d3c03dfc49` before changes:

- `talma_c5/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_c5/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c4/frozen.clif` and all earlier item-3 seeds.
- `talma_stdlib/lib/std/` contains exactly `args.talma`, `bytes.talma`,
  `dir.talma`, `env.talma`, `io.talma`, `path.talma`, `stat.talma`, and
  `sys.talma` with the hashes in `talma_collections/ARC-PROPOSAL.md` §2.1.
- `talma_collections/lib/std/` contains exactly `array.talma`, `buffer.talma`,
  `compare.talma`, `error.talma`, `map.talma`, `option.talma`, `result.talma`,
  and `sort.talma`; `talma_c6/` and `set.talma` do not exist. Prior module
  hashes are rechecked in C6a and C6d.
- Current correctness gate: `bash talma_c5/check-step.sh`; CI builds the
  0.137.1 assembler under Rust 1.99.1, runs `bash assembler/check-step.sh`,
  then runs the current tier gate.

Measured new module hash: `talma_collections/lib/std/set.talma`, 212 lines,
8774 bytes, sha256
`d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e`.

---

## 3. Module contracts and behavior

### 3.1 `std/set`

`talma_collections/lib/std/set.talma` has exactly this public surface,
extern, and data declaration, and no import:

```
(export Set setContains setInsert setRemove)
(extern "malloc" ((size i64)) ptr)
(data (Set K)
  (SetEmpty)
  (SetNode (key K) (left (Set K)) (right (Set K)) (height i64)))
```

The module has one export form with exactly `Set`, `setContains`, `setInsert`,
and `setRemove`; zero `use` forms; one source extern `malloc`; one `data`
declaration; no `std/option`, `Option`, `Result`, or `Error` mention; and one
`ptr` mention in the malloc extern. The §3.4 sentence saying both Map and Set
import `std/option` is superseded by the Set signatures and the §3.7 module
table row: Set returns only `i64` and `(Set K)`. Private helpers are
`setBootstrapEmpty`, `setHeight`, `setMake`, `setBalance`, `setInsertGo`,
`setMinKey`, `setRemoveMin`, and `setRemoveGo`; the three public functions are
the only exported functions. There is no `setSize`, `setKeys`,
fold, iteration, clear, `setData`, union, intersection, difference, or raw
pointer surface. The data export unit exposes the type `Set`, variants
`SetEmpty`/`SetNode`, constructors `setEmpty`/`setNode`, and accessors
`setNodeKey`, `setNodeLeft`, `setNodeRight`, and `setNodeHeight`. Emitted
symbols for i64 and String instantiations are checked in C6a
(`%v$$std_2fset$$SetNode$String`, `SetNode$StringKey/Left/Right/Height`,
`%v$$std_2fset$$SetEmpty$String()`); fixtures read Set fields through `match`
patterns and never call the generic field accessors directly, because the c1
generic-accessor surface finding remains open.

Generic functions are declared with type parameters in the name position and
called with explicit type arguments before value arguments:

- `(defn (setContains K) ((s (Set K)) (k K) (cmp (FnType (K K) i64))) i64 ...)`, called as `(setContains i64 s k cmp)`.
- `(defn (setInsert K) ((s (Set K)) (k K) (cmp (FnType (K K) i64))) (Set K) ...)`, called as `(setInsert i64 s k cmp)`.
- `(defn (setRemove K) ((s (Set K)) (k K) (cmp (FnType (K K) i64))) (Set K) ...)`, called as `(setRemove i64 s k cmp)`.

**Representation and ownership.** `SetEmpty` is a nullary constructor of a
directly recursive type and follows the R1 immediate representation: the
emitted constructor computes `(tag << 1) | 1` with no malloc call (C6a checks
the emitted body). `SetNode` is a 48-byte cell (16-byte header plus four
8-byte slots: `key`, `left`, `right`, `height`); the emitted constructor calls
`malloc 48` (C6a checks the constant). A set owns its key `K` and recursive
child sets through the ordinary synthesized data-field drop chain; shared
subtrees use the existing RC rules. No explicit free API or raw
pointer/backing surface exists.

**Drop-friendly alias binds.** The c5 seed places scope-end drops only on
value-emittable positions and leaves dead parameters or match-field bindings
on tail calls undropped; non-tail heap constructor arguments are incremented
by the call site. Generic heap-typed Set code therefore uses private alias
binds of the form `(let x_old (if (icmpEq 1 1) x x) ...)` on branches where an
owned reference is dead, and uses tail constructor/helper calls where a value
is transferred into a new cell. These binds are ordinary source, use the
existing integer equality builtin as a constant condition, and place the dead
reference on the compiler's existing scope-end drop path. They do not change
cell layout, RC rules, drop synthesis, or reuse. The String key and
shared-tree fixture uses inline matching, non-tail `let` shapes, and bound
string literals; its comparator lambda also binds its key parameters through
the same alias shape so the borrowed heap arguments incremented at the Set's
indirect comparator call are released by the callee. Falsifier: a nonzero
interposer `LIVE` or a Valgrind invalid read/leak on the drop fixture, or an
emitted Set function that adds an allocation or drop rule not present in the
seed. Measured: `set_string_drop` reports `MFL 13 13 0` and Valgrind 0 errors.

**No-allocation absent/duplicate paths.** `setInsert` and `setRemove` call
`setContains` before entering `setInsertGo`/`setRemoveGo`, mirroring the c5
`mapRemove`/`mapHas` precheck. A duplicate insert (`setContains == 1`)
returns the input set unchanged and allocates no new `SetNode`; the new `k`
argument drops at scope end and the existing key stays. An absent remove
(`setContains == 0`) returns the input set unchanged and allocates no new
`SetNode`. C6c compares interposer counts against paired controls:
`set_absent_remove` and `set_absent_control` both report `MFL 6 6 0`;
`set_duplicate_insert` and `set_duplicate_control` both report `MFL 6 6 0`.

### 3.2 Comparator contract

`cmp` is a caller-supplied `FnType (K K) i64` value, normally a lambda
expression or let-bound lambda calling `std/compare` (`cmpI64`, `cmpString`,
`cmpBytes`) or composing key fields. A bare top-level function name is not
first-class under the current surface. Negative means the first key is less,
`0` means equal, positive means greater. The comparator defines a total order
on the key domain, and `cmp == 0` is key equality. A comparator violation is a
caller contract error; it may make membership or replacement ambiguous, and
AVL balance remains a structural invariant that does not become
memory-unsafe. Comparator closure allocation is caller-side and outside the
Set functions. The i64 fixtures pass a lambda calling `cmpI64`; the String
fixtures pass a let-bound lambda calling `cmpString` with the drop-friendly
alias binds described above. Falsifier for the comparator path: an
equality-branch mutation, a missing `call_indirect` in the emitted comparison
path, or an operation that never invokes the supplied comparator. C6b fires
three equality-branch mutations and checks `call_indirect` count 6 in
`set_positive.clif` (threshold at least 3).

### 3.3 Operations, persistence, and AVL invariants

- `setContains (s) (k) (cmp) -> i64`: walks the tree comparing `k` with each
  node key; when `cmp k key < 0` it follows left, when `> 0` it follows right,
  and when `== 0` it returns `1`. An absent key or `SetEmpty` returns `0`.
  Time is `O(height)` comparisons; there is no set mutation and no allocation.
- `setInsert (s) (k) (cmp) -> (Set K)`: persistent AVL insertion. For an
  existing key (`setContains == 1`) it returns the input set unchanged with
  zero new nodes and keeps the existing key; the new `k` argument drops at
  scope end. For an absent key it inserts a new `SetNode` leaf (`height = 1`,
  children `SetEmpty`) and path-copies/rebalances to the root. Old sets remain
  valid and share untouched subtrees; the returned set owns its keys; old set
  cells drop by RC when unshared. Path copy allocates `O(log n)` `SetNode`
  cells plus any rotation nodes.
- `setRemove (s) (k) (cmp) -> (Set K)`: persistent AVL deletion. An absent
  key returns the input set unchanged with no new nodes (C6c compares
  interposer counts against a no-remove control). A present key returns a new
  path: leaf removal returns `SetEmpty`, one-child removal returns the child,
  and two-child removal takes the in-order successor key from the right
  subtree and removes the successor node there. Old sets remain valid;
  removed key references drop when the old set is no longer shared. Path
  copy/rebalance allocates `O(log n)` `SetNode` cells.

**AVL invariants.** Define `height(SetEmpty) = 0` and
`height(SetNode) = 1 + max(height(left), height(right))`. The balance factor
`height(left) - height(right)` stays in `{-1, 0, 1}` after every insert,
remove, and rotation. Rotations cover LL/LR/RR/RL and preserve comparator BST
order and node heights. In-order traversal of any returned tree yields keys in
ascending comparator order. Insertion and removal do not preserve insertion
order; internal tree shape is not an API contract. A set with `n` keys has
`height = O(log n)`, so contains/insert/remove take `O(log n)` comparator/key
steps plus constant rotations per level. Falsifiers: a balance-factor
violation in a fixture, non-ascending in-order traversal, stored height
different from `1 + max(children)`, height above the AVL bound for the tested
size, or a leak/use-after-free on shared trees. C6b fires rotation, balance
direction, and height-update mutations against `set_boundary.talma`; C6c runs
the AVL/order/height fixtures at 8, 16, and 32 keys and removal sequences;
C6d checks the unchanged seed fixed point.

**Failure behavior.** `setContains`/`setInsert`/`setRemove` return no error
value for comparator violation or libc allocation failure; those failures are
outside the contract as with existing data constructors. No bounds, `Result`,
or trap API exists for Set, so no trap fixtures are invented for it. No hash
table, collision chain, load factor, or rehash exists.

**Set tool requirement falsifier (ARC-PROPOSAL §3.4).** `setInsert`,
`setContains`, and `setRemove` are required by the derived `bdu` hard-link
membership path if the phase-2 workload counts hard-linked files once and by
duplicate-key detection if needed. This is derived, not measured: the
falsifier is a phase-2 `bdu` workload definition that excludes hard-link
counting and never needs key membership, in which case `Set` remains the
minimal generic membership module named by the plan's maps and sets wording
(`docs/TOOL_LANGUAGE_PLAN.md:81`) with no operations beyond the three above.

---

## 4. Derived complexity, allocation, and measurement record

All entries are derived from the module code and the `talma_collections` arc
§6.1 Set row; they are not timing claims.

| operation | derived time | derived extra space | derived allocation | falsifier |
|---|---|---|---|---|
| `Set` height | `O(log n)` for `n` keys by AVL invariant | live set `O(n)` 48-byte nodes | node 48 bytes; `SetEmpty` immediate 0 bytes | measured balance/height failure, superlogarithmic height, or SetNode size other than 48 |
| `setContains` | `O(log n)` comparator/key steps | `O(1)` traversal state | 0 cells | a SetNode allocation on contains, missed comparator call, or non-`O(log n)` traversal |
| `setInsert` | `O(log n)` comparator/key steps plus constant rotations per level (absent); duplicate precheck `O(log n)` no allocation | old set remains valid; path copy `O(log n)` nodes; shared subtrees RC-owned | absent `O(log n)` 48-byte SetNode cells (path plus rotation nodes); duplicate 0 new nodes | path allocation outside `O(log n)`, duplicate allocates a SetNode, loss of old-set validity, or leak/UAF on shared trees |
| `setRemove` | `O(log n)` search/delete steps plus constant rotations per level (present); absent precheck `O(log n)` no allocation | same as insert; removed key drops when unshared | absent 0 new nodes; present `O(log n)` 48-byte SetNode cells | absent remove allocates a SetNode, path allocation outside `O(log n)`, or old-set corruption/leak |
| drop of unique `n`-node set | `O(n)` node visits by synthesized drop walker | `O(1)` recursion/state | frees `O(n)` SetNode cells and owned key cells | nonzero interposer `LIVE` after all references drop, or Valgrind leak |
| comparator closure | caller-side allocation | caller-owned closure | caller-side (Set allocates no closure) | Set emitting a closure allocation or retaining comparator |

**Measured functional instruments.** The c6 gate embeds a malloc/free
interposer (`LD_PRELOAD`, counts libc `malloc` and `free` calls and prints
`MFL <malloc> <free> <live>`) and runs:

- `set_string_drop.talma` under the interposer: exit 0, `MFL 13 13 0`
  (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`); Valgrind 3.28.1 with
  `--leak-check=full --error-exitcode=99` reports `ERROR SUMMARY: 0 errors
  from 0 contexts`, no invalid read/write, no definite leak.
- `set_absent_remove.talma` and `set_absent_control.talma` under the
  interposer: both exit 0 and report `MFL 6 6 0`; equal `MALLOC`/`FREE` counts
  show absent remove adds no node allocation.
- `set_duplicate_insert.talma` and `set_duplicate_control.talma` under the
  interposer: both exit 0 and report `MFL 6 6 0`; equal `MALLOC`/`FREE` counts
  show duplicate insert adds no node allocation.
- `set_alloc_shapes.talma` under the interposer: exit 0, `MFL 9 9 0`; this
  fixture performs empty-set contains, one-key insert and contains, three-key
  insert/rotation, duplicate insert, remove-root (two-child), contains on old
  and new shared sets, and drop of all sets.
- `set_positive.talma` and `set_boundary.talma` run exit 0; `set_boundary`
  checks AVL/order/height at 8, 16, and 32 keys and remove-all/remove-every-
  other sequences. `map_set_coexist.talma` and `set_option_only.talma` compile
  and run exit 0 with both `std/map` and `std/set` symbols in the coexistence
  clif.

Instrument limits: the interposer counts libc malloc/free calls only and
cannot attribute a missing free to a field; Valgrind cannot see RC imbalance
that nets to zero; poison does not cover raw libc backing stores; fixed point
is blind to library-only modules; comparator closure allocation is caller-side
and outside Set; T18 reuse is not claimed for Set cells. No timing measurement
was made.

---

## 5. Gate plan and as-built fixtures

`talma_c6/check-step.sh` copies `talma_c5/check-step.sh`, adapts the top-level
`SRC`, `PARENT_FROZEN`, header/echo, and steps (1)-(8) tier labels, extends the
nine inherited module-set list strings from
`"array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma "`
to
`"array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma "`
at C1a, C2a, C2d, C3a, C3d, C4a, C4d, C5a, and C5d, keeps every other
inherited assertion, fixture, cap, hash, timeout, model-corpus call, and path
unchanged, and appends a C6 block before the final size line. The nine list
extensions are required because `set.talma` lives in the shared
`talma_collections/lib/std` root; they are the only inherited assertions
modified. The script is mode 755 and `bash -n` clean.

Fixtures under `talma_c6/test/`:

- `use_set.talma`: minimal import/insert/contains fixture; fails with
  `module not found` naming `std/set` under c5-only, old stdlib, and empty
  scratch roots, and compiles/runs exit 0 with both current roots.
- `set_positive.talma`: i64 and String keys; empty contains `0`;
  insert/contains; duplicate insert; remove present and absent; old/new
  validity; explicit `setEmpty`/`setNode` constructor use and pattern field
  checks (`SetNode key l r h`); explicit generic calls with i64 and String
  type arguments; comparator lambdas calling `cmpI64`/`cmpString`; ascending,
  descending, and zigzag rotation checks through `heightOf`, `checkAvl`,
  `inorderGo`, `countGo`.
- `set_boundary.talma`: empty, single, 8-key ascending, 16-key descending,
  32-key alternating; `heightOf`/`checkAvl`/`inorderGo`/`countGo` checks;
  duplicate insert; remove root; remove all; remove every other; old/new
  membership; `SetEmpty` immediate behavior.
- `set_string_drop.talma`: drop-friendly String key/shared-tree fixture with
  bound literals, inline matching, non-tail `let` shapes, comparator lambda
  alias binds; three inserts, duplicate insert, two-child remove successor
  path, old/new membership, drop of all sets; interposer `MFL 13 13 0`,
  Valgrind clean.
- `set_absent_remove.talma` and `set_absent_control.talma`: absent remove
  returns the input set unchanged with no new SetNode; interposer counts match
  control (`MFL 6 6 0` each).
- `set_duplicate_insert.talma` and `set_duplicate_control.talma`: duplicate
  insert returns unchanged with no new SetNode; interposer counts match the
  no-insert/no-op control that performs the same contains calls (`MFL 6 6 0`
  each). The two control fixtures have identical bodies in separate committed
  files; each pair compares against its own control.
- `set_alloc_shapes.talma`: representative allocation shapes under the
  interposer (empty contains, one insert/contains, three-key rotation,
  duplicate insert, two-child remove, shared old/new membership, drop):
  `MFL 9 9 0`.
- `set_option_only.talma`: imports `std/set`, `std/option`, `std/compare`
  (no `std/map`); defines concrete `optI64` before `main` and exercises
  `setEmpty`/`setInsert`/`setContains`/`setRemove`; anchors the C6b
  `anchor_remove` arm.
- `map_set_coexist.talma`: one root importing `std/map`, `std/set`,
  `std/option`, and `std/compare`; concrete `Option` match helpers before
  first Map/Set use; i64 and String Map/Set insert/contains/lookup/remove and
  old/new validity; compiler emits both module namespaces and drop walkers.

Fault targets reuse `set_positive.talma` (comparator equality, variant names),
`set_boundary.talma` (rotation/balance/height), `set_string_drop.talma` (String
key drop path), and `set_option_only.talma` (anchor removal).

C6 gate arms:

- **C6a:** exact nine-file module set; nine module hashes (eight prior plus
  set) and eight old stdlib hashes unchanged; exact export/import/extern/data
  contract, zero `use`, no `std/option`/`Option`/`Result`/`Error`, no extra Set
  API, no raw backing surface, private helpers unexported; standalone compile
  with SetEmpty immediate constructor (no malloc, `bor`) and SetNode 48-byte
  constructor; every fixture compiles and runs exit 0 with both roots; emitted
  Set/constructor/accessor symbols and explicit generic calls present in
  `set_positive`; both-import symbols for Map and Set plus drop walkers
  present in `map_set_coexist`; before-failing `use_set` module-not-found under
  c5-only, old stdlib, and empty roots; prior `Empty`/`Node` variant collision
  arms on scratch map/set copies both fail with
  `import name collides with local or earlier import: Empty` or `Node`.
- **C6b:** c6-owned malloc/free interposer on `set_string_drop.talma` requiring
  exit 0, `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0` (`MFL 13 13 0`);
  Valgrind memcheck requiring `ERROR SUMMARY: 0 errors`, no invalid read/write,
  no definite leak with explicit skip/version when absent; comparator
  `call_indirect` count at least 3; match-nonempty `sed` fire-on-fault arms on
  scratch library copies for comparator equality in contains/insert/remove,
  rotation threshold, balance direction, height update, `SetNode`/`SetEmpty`
  variant names, key field drop path (`drop_key`), and `setBootstrapEmpty`
  anchor removal (`anchor_remove`); instrument-limits statement.
- **C6c:** boundary/AVL/order fixtures exit 0; shared old/new validity;
  absent-remove and duplicate-insert no-allocation checks with equal MFL counts
  against paired controls; allocation shapes `MFL 9 9 0`; `map_set_coexist`
  and `set_option_only` exit 0; SetEmpty immediate verified in C6a; String
  drop verified in C6b; module contract/no raw pointer surfaces verified in
  C6a; failure semantics note: comparator total-order violation is a caller
  contract error and not memory-unsafe; no trap fixtures invented for Set.
- **C6d:** c6 source and seed equal c5 source/seed; fixed point (5)/(8);
  seed size 1104842 and sha256 `390b27a0...`; source sha256 `f0b7c6ac...`; zero
  prelude in own `.clif`; source no top-level `use`/`export`; self-reproduction
  matches `talma_c6/frozen.clif`; old stdlib, c1-c5 module hashes, and
  `set.talma` hash match; `talma_collections/lib/std` contains exactly
  `array.talma buffer.talma compare.talma error.talma map.talma option.talma
  result.talma set.talma sort.talma`.

Measured gate result: `bash talma_c6/check-step.sh` exited 0 in 100.04s with
final line `all checks passed (.clif size: 1104842 bytes)`. All fault arms
failed their targets; outputs are in `talma_c6/FREEZE_READINESS.md`.

Fixture records (as built):

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/use_set.talma` | 10 | 270 | `12b0727a774bf468f614e5a3441bf90f11bdc32ed9a82d2ed596e606478baf17` |
| `test/set_positive.talma` | 203 | 9554 | `37872c863b26d541987a575819c2545adca4e95b162791a49c770c39ca1ffabc` |
| `test/set_boundary.talma` | 152 | 5129 | `064db6cb4e7ab1cd22123742ce80e775a3d2710fc6f701b53d30c540cd3bd3ce` |
| `test/set_string_drop.talma` | 38 | 1458 | `ba3f298852b99e0c0944135351ce73df4f612337242ad85d709c3e9ef229c4aa` |
| `test/set_absent_remove.talma` | 25 | 817 | `6d4b962eeda10a721ab554c764e861e0f8c9eec5e316c159861aba7563156d32` |
| `test/set_absent_control.talma` | 25 | 794 | `5c934bff19ea82ec21ad65468c80476c1990769f994664b521875bc3005c356e` |
| `test/set_duplicate_insert.talma` | 25 | 816 | `e44a67fdbe0fd2485f5cf0225d91296efbbdea9e3c57d2ce6530c903736a32b3` |
| `test/set_duplicate_control.talma` | 25 | 794 | `5c934bff19ea82ec21ad65468c80476c1990769f994664b521875bc3005c356e` |
| `test/set_alloc_shapes.talma` | 27 | 907 | `6a0959e2f112fbe69571d43a6ff5c9990821a664b999fb5ae9e591372a283633` |
| `test/set_option_only.talma` | 31 | 817 | `42f4182e4b3f1c14bd6f08c20d291313cba85c131254da7f43608084561a2ad8` |
| `test/map_set_coexist.talma` | 72 | 3266 | `561fc65d63a6e5bd897fdcec4631c7b56b800f4491988a5713c16a7d283e2cee` |

---

## 6. Measurement statement

`talma_c6` makes no performance claim. No runtime timing benchmark is required
or recorded. The compiler source, seed, old stdlib source, existing cell
shapes, and existing five workloads are unchanged, so the existing five
workloads and the strings benchmarks are not affected and were not rerun;
their numbers in `BENCHMARKS.md` are unchanged. No `RESULTS.md` is added.
Derived complexity, allocation, and functional interposer/Valgrind/structural
evidence are recorded in `talma_c6/FREEZE_READINESS.md`. If a Set timing
measurement is recorded later, it must follow `docs/PERFORMANCE_DISCIPLINE.md`
with at least three input sizes, exact commands, machine, caps, N,
minimum/median/variance, flags, instrument limits, and `RESULTS.md`.

---

## 7. Findings disposition

- **Seed `vtFindByTag` cross-type tag collision (carried, open, mitigated in
  library):** `matchScrutineeMaybeImmediate` resolves a match's first case tag
  by numeric tag across all instantiated types, so `Option` tag entries can
  shadow `Set` or `Map` tag entries and drop the immediate guard for
  `SetEmpty`/`MapEmpty` matches. Reproducer on this tier: removing
  `setBootstrapEmpty` from a scratch `set.talma` leaves `set_option_only.talma`
  compiling and exiting 139; with the anchor present it exits 0 (C6b
  `anchor_remove`). Mitigation: the concrete private `setBootstrapEmpty`
  definition in `set.talma` and the existing `mapBootstrapEmpty` in `map.talma`
  order Map and Set tag entries before root-instantiated Option entries. The
  both-import coexistence fixture compiles and exits 0 with Map, Set, and
  Option in one root. Owner: compiler/monomorphization tag lookup tier; no
  compiler change in c6.
- **c1 generic field-accessor direct surface calls** (carried, open): Set
  functions and fixtures read fields with `match` patterns only; no direct
  accessor call is used. C6a checks accessor symbols are emitted through the
  data export unit.
- **c1/c2 heap-data helper parameter and drop-placement behavior** (carried,
  open; manifested in Set library shapes): the fixed seed drops dead
  parameters/fields only on value-emittable branches and increments borrowed
  non-tail heap call arguments. `set.talma` uses private alias binds on dead
  branches and tail transfers where ownership moves into a cell; String
  fixtures use inline matching, non-tail `let` shapes, bound literals, and
  drop-friendly comparator lambdas. No compiler fix; falsifier is the
  interposer `LIVE == 0` and Valgrind clean results.
- **c3 T18 reuse non-fire on nonrecursive single-variant cells** (carried,
  open): c6 makes no T18 reuse claim for Set cells and adds no reuse gate;
  owner remains the compiler/reuse tier with the c3 reproducer
  `talma_c3/test/arr_rebuild.talma`.
- **F3 data-without-malloc latent crash** (carried): `set.talma` declares
  `(extern "malloc" ((size i64)) ptr)`; the latent compiler crash is not
  fixed. `SetNode` free uses the synthesized drop walker.
- **`bufPushDec`/F1 lexer and literal defects** (carried): fixtures use
  bound String literals and runtime arithmetic; no lexer or literal-lowering
  change.
- **F2 runtime bytes and noncharacter/normalization policy, `stringCopy`
  reconciliation, M9a/M9b poison tail, G10 fault algebra, prelude-scan
  conservatism** (carried): c6 adds no compiler, runtime prelude, poison,
  drop, or scan change. Poison does not cover raw libc backing stores;
  interposer and Valgrind cover malloc/free and invalid access.
- **String-literal valgrind temporaries** (carried): fixtures bind literals to
  `let` bindings.
- **No compiler or runtime fix** (this tier): compiler source and frozen seed
  are byte-identical to c5; no prelude, drop, reuse, poison, or loader change.
- **No performance claim** (this tier): recorded here,
  `talma_c6/FREEZE_READINESS.md`, and `BENCHMARKS.md`; no benchmark rerun or
  headline number change; no `RESULTS.md`.
- **No STOP condition fired**: the library compiles and runs through the c5
  seed with no compiler change; the tag-collision mitigation stays inside
  `set.talma`; AVL invariants and persistence hold; the drop-friendly
  interposer fixture reaches `LIVE == 0`; all fault arms fire including
  `anchor_remove` at rc 139; inherited gates needed only the nine recorded
  module-set list extensions; the gate finished in 100.04s, inside the
  15-minute CI timeout.

---

## 8. Deviations and tracked findings

- The only inherited assertions changed are the nine module-set list lines
  C1a, C2a, C2d, C3a, C3d, C4a, C4d, C5a, and C5d, each extended by
  `set.talma`; the extensions are recorded in `FREEZE_READINESS.md` and match
  the changed list strings exactly. The C6 block adds its own C6a/C6d list
  checks.
- `setBootstrapEmpty` is a private concrete definition in `set.talma` that
  anchors `Set i64` before root Option instantiations for the seed's
  immediate-match classifier. It is a library side-effect of the carried tag
  collision finding, uses `setEmpty`, allocates nothing, and is not exported.
- Private alias binds `(if (icmpEq 1 1) x x)` are used on dead Set
  parameters/match fields to place drops on the fixed seed's existing
  scope-end drop path; String comparator lambdas use the same pattern for
  borrowed heap key arguments. These are source shapes inside the existing
  surface, not compiler or runtime changes.
- `setInsert` and `setRemove` use a `setContains` precheck to keep duplicate
  insert and absent remove allocation-free, following the c5 `mapRemove`/
  `mapHas` precedent. This makes the `SetEmpty`/equal branches in
  `setInsertGo`/`setRemoveGo` defensive; the comparator equality mutation in
  `setInsertGo` still fires `set_positive` because shifting `cmp` by 1 maps
  the less-than comparison `-1` to equality and loses inserted keys.
- The two control fixtures `set_absent_control.talma` and
  `set_duplicate_control.talma` have identical bodies in separate files; each
  pair compares its own fixture against its own control.
- Extra fixtures beyond the minimum positive/boundary/drop/use set were added
  for absent-remove and duplicate-insert no-allocation controls, allocation
  shapes, Option-only anchor isolation, both-import coexistence, and each
  fire-on-fault target; fixture hashes are recorded in `FREEZE_READINESS.md`.
- No trap fixtures were invented for Set because Set has no bounds, `Result`,
  or trap API; comparator violation is documented as a caller contract error.
- No compiler source, seed, old stdlib, c1-c5 module, old tier, build driver,
  arc proposal, plan, `RESULTS.md`, or Fungal file changed.
