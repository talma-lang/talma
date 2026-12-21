# talma_c6 freeze-readiness: generic ordered `Set` (`std/set`)

Built and self-hosting from the `talma_c5` seed, with all inherited gates and
the model corpus green. This is the as-built record for
`talma_c6/PROPOSAL.md` and the `talma_c6` row of
`talma_collections/ARC-PROPOSAL.md` §5.1. `talma_c6` is the sixth tier of
phase 1 item 3; `talma_c7` remains.

- Source: `talma_c6/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_c5/src/compiler.talma`.
- Parent/frozen seed: `talma_c6/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c5/frozen.clif`.
- Gate command: `bash talma_c6/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 100.04s,
  within the unchanged 15-minute CI timeout.
- Gate: `talma_c6/check-step.sh`, 8214 lines, 459862 bytes, mode 755, sha256
  `acd6a9070a26dc853d77fe34a9696eda94a42acf55e33ed51a0b575681f51ed6`,
  `bash -n` clean.
- Records: `talma_c6/PROPOSAL.md` and this file.
- Library module (`talma_collections/lib/std/`):
  - `set.talma`, 212 lines, 8774 bytes, sha256
    `d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e`.
  - Prior modules unchanged: `option.talma` `69e38f...`; `result.talma`
    `35dd3b...`; `error.talma` `195f8c...`; `buffer.talma` `6957ae...`;
    `array.talma` `9c1d14...`; `compare.talma` `98647f...`; `sort.talma`
    `f6f0f8...`; `map.talma`
    `e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `valgrind-3.28.1`; `python3 3.14.11`; seed-built compiler binary
  351832 bytes.

## Baseline verification

```
$ git rev-parse HEAD
6bc1ec6b31ccac346990164e7e9280d3c03dfc49
$ git status --short
(empty before changes)
$ wc -l talma_c5/src/compiler.talma
12153 talma_c5/src/compiler.talma
$ wc -c talma_c5/src/compiler.talma talma_c5/frozen.clif
626062 talma_c5/src/compiler.talma
1104842 talma_c5/frozen.clif
$ sha256sum talma_c5/src/compiler.talma talma_c5/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_c5/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_c5/frozen.clif
$ ls talma_collections/lib/std
array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma
$ ls talma_stdlib/lib/std
args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma
```

The old stdlib hashes from `ARC-PROPOSAL.md` §2.1 and the c1-c5 module hashes
are rechecked inside C1a, C2a, C2d, C3a, C3d, C4a, C4d, C5a, C5d, C6a, and
C6d; all matched. `talma_c6/` and `set.talma` were absent before changes.
`talma_c6/src/compiler.talma` and `talma_c6/frozen.clif` were copied with `cp`
and checked with `cmp -s`; both comparisons exited 0.

Measured module hashes after implementation:

```
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c  array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4  buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3  compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38  error.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9  map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7  option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb  result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e  set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60  sort.talma
```

Old stdlib hashes measured unchanged: `args.talma`
`fb625fb9...`, `bytes.talma` `23240caa...`, `dir.talma` `0a4ff380...`,
`env.talma` `3712355a...`, `io.talma` `fff1138a...`, `path.talma`
`8a242a37...`, `stat.talma` `8d5f4d14...`, `sys.talma` `1f231c90...`.

## Module contract, compile/run, and emitted layout

`talma_collections/lib/std/set.talma` contains one export form with exactly
`Set`, `setContains`, `setInsert`, and `setRemove`; zero `use` forms; one
extern `(extern "malloc" ((size i64)) ptr)`; one data declaration
`(data (Set K) (SetEmpty) (SetNode (key K) (left (Set K)) (right (Set K)) (height i64)))`;
no `std/option`/`Option`/`Result`/`Error` mention; no
`setSize`/`setKeys`/fold/clear/`setData`/union/intersection/difference or raw
pointer surface; and private helpers only. The source has one `ptr` mention
(the malloc extern).

Measured with the seed-built compiler (`talma_c6/frozen.clif` assembled to
`M8`) and both roots `-I talma_collections/lib -I talma_stdlib/lib`:

| check | command condition | observed |
|---|---|---|
| standalone set compile | `M8 -I talma_collections/lib talma_collections/lib/std/set.talma` | exit 0, 7002-byte `.clif`; SetEmpty/SetNode constructors, field accessors, and drop walker emitted |
| SetEmpty constructor | emitted `%v$$set$$SetEmpty$i64()` body | tagged immediate (`ishl`/`bor`), no `malloc` call |
| SetNode constructor | emitted `%v$$set$$SetNode$i64` body | `malloc` with `iconst.i64 48` |
| minimal `use_set` | compile/link/run with both roots | exit 0; under c5-only, old, and empty roots: exit 1 `module not found` naming `std/set` |
| `set_positive` | compile/run | exit 0; i64 and String operations, constructors, explicit generic calls, AVL/order checks; `call_indirect` count 6 |
| `set_boundary` | compile/run | exit 0; 8/16/32-key AVL/order/height, duplicate, remove-root, remove-all, remove-every-other |
| `set_string_drop` | compile/run + interposer + Valgrind | exit 0; interposer `MFL 13 13 0`; Valgrind 0 errors |
| `set_absent_remove` / `set_absent_control` | interposer | exit 0; both `MFL 6 6 0` |
| `set_duplicate_insert` / `set_duplicate_control` | interposer | exit 0; both `MFL 6 6 0` |
| `set_alloc_shapes` | interposer | exit 0; `MFL 9 9 0` |
| `map_set_coexist` | compile/run | exit 0; both `std_2fmap` and `std_2fset` constructors/accessors/functions/drop walkers present |
| `set_option_only` | compile/run | exit 0; anchor-removal mutation exits 139 |

**Compiler interaction and mitigation.** The c5 seed's
`matchScrutineeMaybeImmediate` uses `vtFindByTag` on the first match case's
numeric tag; that lookup returns the first variant entry with that tag across
all instantiated types. `Set`, `Map`, and `Option` all use tags `0` and `1`.
When `Option` is instantiated before `Set` or `Map`, `Set`/`Map` matches lose
the immediate guard: the `anchor_remove` reproducer with a concrete Option
helper (`set_option_only.talma`) compiled and then exited 139 under the
mutated scratch `set.talma`, while the same fixture exits 0 with the anchor.
`set.talma` adds the private concrete definition
`setBootstrapEmpty () (Set i64) (setEmpty i64)`; module forms are scanned
before root forms, so Set tag entries precede root-instantiated Option entries
and SetEmpty matches keep the immediate-aware tag read. `map.talma` keeps its
`mapBootstrapEmpty`. The emitted SetEmpty constructor remains the tagged
immediate with no allocation. This is recorded as an open seed finding with a
library mitigation, not a compiler change.

**Drop-friendly alias binds.** The seed places drops only on value-emittable
dead positions and leaves dead parameters/fields on tail calls; non-tail heap
constructor arguments are incremented by call sites. The library uses private
alias binds `(let x_old (if (icmpEq 1 1) x x) ...)` on dead branches and tail
transfers where ownership moves into a new cell. The String fixtures use
inline matching, non-tail `let` shapes, and bound string literals; the String
comparator lambda uses the same alias shape for the borrowed heap key
arguments incremented at the Set's indirect comparator call. No cell layout,
drop rule, RC rule, or reuse rule is changed.

## Gate evidence

`bash talma_c6/check-step.sh` ran from the repository root in 100.04s and
exited 0 with the final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, C1, C2, C3, C4, and C5 all passed with the
nine recorded module-set list extensions. The C6 block printed:

```
(C6a) c6 modules, contracts, standalone, prior/old hashes, fixtures, both-import symbols, before-failing module/collision ok
set_string_drop MFL: MFL 13 13 0
valgrind valgrind-3.28.1 clean on set_string_drop (==10168== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
(C6b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind cannot see RC imbalance that nets to zero; Set cells use existing drop synthesis and no new cell/drop rule; T18 reuse is not claimed; comparator closure allocation is caller-side and outside Set; comparator total-order violation is a caller contract error and does not make the Set memory-unsafe; fixed point is blind to library-only modules; poison does not cover raw libc backing stores
(C6b fault cmp_eq_contains) fixture failed rc=1 under mutation
(C6b fault cmp_eq_insert) fixture failed rc=1 under mutation
(C6b fault cmp_eq_remove) fixture failed rc=1 under mutation
(C6b fault rotation_left) fixture failed rc=1 under mutation
(C6b fault balance_dir) fixture failed rc=1 under mutation
(C6b fault height_update) fixture failed rc=1 under mutation
(C6b fault variant_node) fixture compile failed under mutation
(C6b fault variant_empty) fixture compile failed under mutation
(C6b fault drop_key) set_string_drop fired rc=1 LIVE=9
talma_c6/check-step.sh: line 8070: 10303 Segmentation fault         timeout 10 "$SCRATCH/c6_f_anchor_remove" > /dev/null 2> "$SCRATCH/c6_f_anchor_remove.rerr"
(C6b fault anchor_remove) set_option_only fired rc=139
(C6c) absent remove/control MFL equal: remove=MFL 6 6 0 control=MFL 6 6 0
(C6c) duplicate insert/control MFL equal: insert=MFL 6 6 0 control=MFL 6 6 0
set_alloc_shapes MFL: MFL 9 9 0
(C6c) AVL invariant/order/balance fixtures exit 0; shared old/new set validity checked; absent remove and duplicate insert allocate no new SetNode (MFL equal to controls); SetEmpty immediate verified in C6a; String key/shared-tree drop clean in C6b; module contract/no raw pointer surfaces verified in C6a; no Set trap fixtures (Set has no bounds/Result/trap API), comparator total-order violation is a caller contract error and not memory-unsafe
(C6d) c6/c5 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok
```

The `anchor_remove` run exited 139, so the interposer destructor did not
print an `MFL` line for that arm (LIVE not available on the crash); the
`drop_key` arm printed `rc=1 LIVE=9`.

**Before-failing arms.** `use_set.talma` compiles and runs exit 0 with both
current roots. Under the c5-only scratch root, the old stdlib root, and an
empty root, it fails with `module not found` naming `std/set`:

```
$ M8 -I /tmp/c6work/c5only talma_c6/test/use_set.talma
tier11: talma_c6/test/use_set.talma:1:1: module not found: module search: std/set searched: talma_c6/test/ /tmp/c6work/c5only
$ M8 -I talma_stdlib/lib talma_c6/test/use_set.talma
tier11: talma_c6/test/use_set.talma:1:1: module not found: module search: std/set searched: talma_c6/test/ talma_stdlib/lib
$ M8 -I /tmp/c6work/emptyroot talma_c6/test/use_set.talma
tier11: talma_c6/test/use_set.talma:1:1: module not found: module search: std/set searched: talma_c6/test/ /tmp/c6work/emptyroot
```

The prior variant-name collision arms rename map/set variants to `Empty`/`Node`
consistently in scratch library copies and compile a root importing both
modules; the measured diagnostics are:

```
tier11: /tmp/c6work/col/root.talma:2:1: import name collides with local or earlier import: Empty
tier11: /tmp/c6work/col2/root.talma:2:1: import name collides with local or earlier import: Node
```

The gate builds equivalent scratch roots under `$SCRATCH` and asserts the same
collision text. Baseline at `6bc1ec6` had `talma_c6/` and `set.talma` absent.

**Interposer and Valgrind.** The c6 interposer (`$SCRATCH/c6mc.so`) counts
libc `malloc` and `free` calls and prints `MFL <malloc> <free> <live>`.
`set_string_drop` reports `MFL 13 13 0`; Valgrind 3.28.1 with
`--leak-check=full --error-exitcode=99` reports `ERROR SUMMARY: 0 errors from
0 contexts`, no invalid read/write, and no definite leak. When Valgrind is
absent the gate prints an explicit skip and records the host condition.
`set_absent_remove` and `set_absent_control` both report `MFL 6 6 0`;
`set_duplicate_insert` and `set_duplicate_control` both report `MFL 6 6 0`;
`set_alloc_shapes` reports `MFL 9 9 0`. Instrument limits: the interposer
counts malloc/free calls only and cannot attribute a missing free to a field;
Valgrind does not see RC imbalance that nets to zero; poison does not cover
raw libc backing stores; fixed point is blind to library-only modules;
comparator closure allocation is caller-side and outside Set; T18 reuse is not
claimed for Set cells.

**Fire-on-fault arms** (all use match-nonempty `sed` assertions checked with
`cmp -s`; faults run on scratch library copies with the mutated module and
the other current modules; the positive arms use the untouched library):

| fault | mutation | measured result |
|---|---|---|
| `cmp_eq_contains` | `set.talma` setContains `(let c (cmp k nk)` -> `(let c (iadd (cmp k nk) 1)` | `set_positive` exits 1 |
| `cmp_eq_insert` | `set.talma` setInsertGo same cmp-equality shift | `set_positive` exits 1 |
| `cmp_eq_remove` | `set.talma` setRemoveGo same cmp-equality shift | `set_positive` exits 1 |
| `rotation_left` | `set.talma` setBalance left-heavy threshold `1` -> `5` | `set_boundary` exits 1 |
| `balance_dir` | `set.talma` setBalance `(icmpGe llh lrh)` -> `(icmpLt llh lrh)` | `set_boundary` exits 1 |
| `height_update` | `set.talma` setMake height increment `1` -> `0` | `set_boundary` exits 1 |
| `variant_node` | `set.talma` `SetNode` -> `SetBranch` | `set_positive` compile fails (`unknown variant in match pattern`) |
| `variant_empty` | `set.talma` `SetEmpty` -> `SetNil` | `set_positive` compile fails (`unknown function`) |
| `drop_key` | `set.talma` SetNode field `(key K)` -> `(key i64)` | `set_string_drop` fails `rc=1`, interposer `LIVE=9` |
| `anchor_remove` | remove `setBootstrapEmpty` definition from scratch `set.talma` | `set_option_only` compiles and exits `139` (segfault); earlier direct run also `rc=139` |

No arm leaves the target passing. The comparator call path is also checked by
the `call_indirect` count in `set_positive.clif` (`6`, threshold at least 3)
and by the three comparator equality fault arms; `setContains`, `setInsert`,
and `setRemove` explicit generic calls are checked in the fixture source and
emitted symbols. The both-import checks on `map_set_coexist.clif` verify
`std_2fmap` and `std_2fset` MapNode/SetNode constructors, accessors,
MapEmpty/SetEmpty constructors, mapLookup/mapInsert/mapRemove,
setContains/setInsert/setRemove, and both drop walkers.

**Inherited gate preservation.** `diff -u talma_c5/check-step.sh
talma_c6/check-step.sh` for the inherited portion (before the appended C6
block) contains the top-level `SRC`/`PARENT_FROZEN`, header/echo, and steps
(1)-(8) label adaptations; the nine module-set list extensions; and no other
change. The appended C6 block precedes the final size line. No other inherited
assertion, fixture, cap, timeout, threshold, model-corpus call, or older-tier
path reference is changed. The nine list extensions are exactly:

```
- [ "$C1MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
+ [ "$C1MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
- [ "$C2MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
+ [ "$C2MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
- [ "$C2DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
+ [ "$C2DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
- [ "$C3MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
+ [ "$C3MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
- [ "$C3DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
+ [ "$C3DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
- [ "$C4MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
+ [ "$C4MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
- [ "$C4DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
+ [ "$C4DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
- [ "$C5MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
+ [ "$C5MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
- [ "$C5DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
+ [ "$C5DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
```

**Identity checks.** `cmp -s` verifies `talma_c6/src/compiler.talma` equals
`talma_c5/src/compiler.talma` and `talma_c6/frozen.clif` equals
`talma_c5/frozen.clif`; fixed-point gates (5) `clif_A == clif_B` and (8)
`clif_B == clif_C` match; `talma_c6/frozen.clif` equals converged `clif_B`,
size 1104842, sha256 `390b27a0...`; c6 source sha256 `f0b7c6ac...`; own
`.clif` has zero prelude functions; source has no top-level `use`/`export`;
seed self-reproduction (`B` emitting `$SRC`) equals `talma_c6/frozen.clif`;
old stdlib, c1-c5, and `set.talma` hashes match the values in the header;
`talma_collections/lib/std` contains exactly `array.talma buffer.talma
compare.talma error.talma map.talma option.talma result.talma set.talma
sort.talma`.

## Measurement evidence: commands and outputs

Representative allocation checks used the seed-built compiler with both roots,
then ran directly or under `LD_PRELOAD` with the c6 interposer source embedded
in `talma_c6/check-step.sh`:

```
$ M8 -I talma_collections/lib -I talma_stdlib/lib talma_c6/test/set_string_drop.talma > /tmp/c6work/set_string_drop.clif
$ assembler/target/release/talma_assembler /tmp/c6work/set_string_drop.clif /tmp/c6work/set_string_drop.o && cc -o /tmp/c6work/set_string_drop /tmp/c6work/set_string_drop.o
$ LD_PRELOAD=/tmp/c6work/mc.so /tmp/c6work/set_string_drop
MFL 13 13 0
$ valgrind --leak-check=full --error-exitcode=99 /tmp/c6work/set_string_drop
ERROR SUMMARY: 0 errors from 0 contexts
$ LD_PRELOAD=/tmp/c6work/mc.so /tmp/c6work/set_absent_remove
MFL 6 6 0
$ LD_PRELOAD=/tmp/c6work/mc.so /tmp/c6work/set_absent_control
MFL 6 6 0
$ LD_PRELOAD=/tmp/c6work/mc.so /tmp/c6work/set_duplicate_insert
MFL 6 6 0
$ LD_PRELOAD=/tmp/c6work/mc.so /tmp/c6work/set_duplicate_control
MFL 6 6 0
$ LD_PRELOAD=/tmp/c6work/mc.so /tmp/c6work/set_alloc_shapes
MFL 9 9 0
$ M8 -I talma_collections/lib talma_collections/lib/std/set.talma > /tmp/c6work/set_alone.clif
$ wc -c /tmp/c6work/set_alone.clif
7002 /tmp/c6work/set_alone.clif
```

`set_string_drop` allocates String keys through three insert nodes, a duplicate
insert path, a two-child remove successor path, and shared old/new set
references; the interposer reports equal malloc/free and zero live after all
sets and fixtures drop. `set_alloc_shapes` covers empty contains, one insert
and contains, a three-key rotation, duplicate insert, remove-root, shared
old/new membership, and drop; it reports `MFL 9 9 0`.
`set_absent_remove`/`set_absent_control` and
`set_duplicate_insert`/`set_duplicate_control` each report matched MFL counts
of `6 6 0`, matching the derived no-new-node rules for absent remove and
duplicate insert. These observations match the derived allocation rules in
`PROPOSAL.md` §4. Falsifier: any representative path reporting different
`MALLOC`/`FREE` counts, a non-zero `LIVE`, an absent-remove or duplicate-insert
count different from its control, an emitted constructor or accessor not
matching the expected SetEmpty/SetNode shape, or a fault arm whose target
still passes.

## Measurement statement

`talma_c6` makes no performance claim. The compiler source, seed, old stdlib
source, and existing cell shapes are unchanged, so the existing five workloads
and the strings benchmarks are not affected and were not rerun. No
`talma_c6/RESULTS.md` is added. `BENCHMARKS.md` changes only the current-gate
sentence and adds the c6 no-performance-claim note; all benchmark numbers and
historical records are unchanged. If a Set timing measurement is recorded
later, it must follow `docs/PERFORMANCE_DISCIPLINE.md` with at least three
input sizes, exact commands, machine, caps, N, minimum/median/variance, flags,
instrument limits, and `RESULTS.md`.

## Deviations and limitations

- The only inherited assertions changed are the nine module-set list lines
  recorded above. `talma_c1` through `talma_c5` files, c1-c5 module source,
  old stdlib, `talma_m8`, `talma_build.sh`, `talma_collections/ARC-PROPOSAL.md`,
  `docs/TOOL_LANGUAGE_PLAN.md`, `RESULTS.md`, and Fungal files are untouched.
- `setBootstrapEmpty` is a private concrete definition in `set.talma` that
  mitigates the seed's `vtFindByTag` cross-type tag collision by placing Set's
  tag entries before root-instantiated Option entries. It is not exported,
  allocates nothing, and is not a compiler fix. `map.talma` keeps
  `mapBootstrapEmpty`.
- Private alias binds on dead Set parameters/match fields and on String
  comparator lambdas place drops on the fixed seed's existing scope-end drop
  path without changing compiler or runtime behavior.
- `setInsert` and `setRemove` call `setContains` as a no-allocation precheck
  following the c5 `mapRemove`/`mapHas` pattern. The comparator equality
  mutation in `setInsertGo` still fires `set_positive` because shifting `cmp`
  by 1 maps the less-than result `-1` to equality and drops inserted keys.
- `set_absent_control.talma` and `set_duplicate_control.talma` have identical
  bodies in separate committed files; each pair compares against its own
  control.
- Extra fixtures beyond the minimum positive/boundary/drop/use set were added
  for absent-remove and duplicate-insert no-allocation controls, allocation
  shapes, Option-only anchor isolation, both-import coexistence, and each
  fire-on-fault target; fixture hashes are recorded below.
- No trap fixtures are added for Set because Set has no bounds, `Result`, or
  trap API; comparator total-order violation is a caller contract error and
  not memory-unsafe.
- The `anchor_remove` arm crashes with rc 139, so its interposer destructor
  does not print `MFL`; `drop_key` prints `rc=1 LIVE=9`.
- No compiler or runtime fix is included for any carried finding.

## Findings disposition

- **Seed `vtFindByTag` cross-type tag collision** (carried, open, mitigated in
  `set.talma` and `map.talma`): reproducer and mechanism recorded in
  `PROPOSAL.md` §1/§7 and above; `anchor_remove` exits 139 with the anchor
  removed and exits 0 with it present; owner compiler/monomorphization tag
  lookup tier; no compiler change in c6.
- **c1 generic field-accessor direct surface calls** (carried, open): Set
  functions/fixtures match patterns; accessor symbols emitted through the data
  export unit and checked in C6a; no direct accessor calls.
- **c1/c2 heap-data helper parameter and drop-placement behavior** (carried,
  open): Set library and fixtures use drop-friendly alias binds, inline
  matching, non-tail lets, and bound literals; no compiler fix. Interposer
  `LIVE == 0` and Valgrind clean results are the falsifier for the fixture
  shapes.
- **c3 T18 reuse non-fire on nonrecursive single-variant cells** (carried,
  open): no T18 reuse claim for Set, no reuse gate; owner compiler/reuse tier;
  reproducer `talma_c3/test/arr_rebuild.talma`.
- **F3 data-without-malloc latent crash** (carried): `set.talma` declares
  `(extern "malloc" ((size i64)) ptr)`; crash not fixed; SetNode free through
  synthesized drop walker.
- **`bufPushDec`/F1, F2, `stringCopy` reconciliation, M9a/M9b poison tail,
  G10 fault algebra, prelude-scan conservatism, String-literal valgrind
  temporaries** (carried): fixtures bind literals; no lexer, runtime prelude,
  poison, drop, or scan change; poison does not cover raw libc backing stores;
  interposer and Valgrind cover malloc/free and invalid access.
- **No performance claim**: explicit in this file and `PROPOSAL.md`; no
  benchmark rerun or headline change.

## Fixture records

All fixtures are committed text; no binaries are committed.

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/map_set_coexist.talma` | 72 | 3266 | `561fc65d63a6e5bd897fdcec4631c7b56b800f4491988a5713c16a7d283e2cee` |
| `test/set_absent_control.talma` | 25 | 794 | `5c934bff19ea82ec21ad65468c80476c1990769f994664b521875bc3005c356e` |
| `test/set_absent_remove.talma` | 25 | 817 | `6d4b962eeda10a721ab554c764e861e0f8c9eec5e316c159861aba7563156d32` |
| `test/set_alloc_shapes.talma` | 27 | 907 | `6a0959e2f112fbe69571d43a6ff5c9990821a664b999fb5ae9e591372a283633` |
| `test/set_boundary.talma` | 152 | 5129 | `064db6cb4e7ab1cd22123742ce80e775a3d2710fc6f701b53d30c540cd3bd3ce` |
| `test/set_duplicate_control.talma` | 25 | 794 | `5c934bff19ea82ec21ad65468c80476c1990769f994664b521875bc3005c356e` |
| `test/set_duplicate_insert.talma` | 25 | 816 | `e44a67fdbe0fd2485f5cf0225d91296efbbdea9e3c57d2ce6530c903736a32b3` |
| `test/set_option_only.talma` | 31 | 817 | `42f4182e4b3f1c14bd6f08c20d291313cba85c131254da7f43608084561a2ad8` |
| `test/set_positive.talma` | 203 | 9554 | `37872c863b26d541987a575819c2545adca4e95b162791a49c770c39ca1ffabc` |
| `test/set_string_drop.talma` | 38 | 1458 | `ba3f298852b99e0c0944135351ce73df4f612337242ad85d709c3e9ef229c4aa` |
| `test/use_set.talma` | 10 | 270 | `12b0727a774bf468f614e5a3441bf90f11bdc32ed9a82d2ed596e606478baf17` |
