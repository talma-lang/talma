# talma_c5 freeze-readiness: generic ordered `Map` (`std/map`)

Built and self-hosting from the `talma_c4` seed, with all inherited gates and
the model corpus green. This is the as-built record for
`talma_c5/PROPOSAL.md` and the `talma_c5` row of
`talma_collections/ARC-PROPOSAL.md` §5.1. `talma_c5` is the fifth tier of
phase 1 item 3; `talma_c6` and `talma_c7` remain.

- Source: `talma_c5/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_c4/src/compiler.talma`.
- Parent/frozen seed: `talma_c5/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c4/frozen.clif`.
- Gate command: `bash talma_c5/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 1m39.0s,
  within the unchanged 15-minute CI timeout.
- Gate: `talma_c5/check-step.sh`, 7733 lines, 431765 bytes, mode 755, sha256
  `01ea75fa152f4a7968a2c137c42b4496147b1712999a98b73312a084204e14a5`,
  `bash -n` clean.
- Records: `talma_c5/PROPOSAL.md` and this file.
- Library module (`talma_collections/lib/std/`):
  - `map.talma`, 248 lines, 10761 bytes, sha256
    `e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9`.
  - Prior modules unchanged: `option.talma` `69e38f...03bf7`, `result.talma`
    `35dd3b...c43eb`, `error.talma` `195f8c...9ccf38`, `buffer.talma`
    `6957ae...9116d4`, `array.talma` `9c1d14...262d9c`, `compare.talma`
    `98647f...4e0a3`, `sort.talma` `f6f0f8...dee60`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `valgrind-3.28.1`; `python3 3.14.11`; seed-built compiler binary
  351832 bytes.

## Baseline verification

```
$ git rev-parse HEAD
d420ce022b8174a35deba6269a2c1766bb30c1be
$ git status --short
(empty before changes)
$ wc -l talma_c4/src/compiler.talma
12153 talma_c4/src/compiler.talma
$ wc -c talma_c4/src/compiler.talma talma_c4/frozen.clif
626062 talma_c4/src/compiler.talma
1104842 talma_c4/frozen.clif
$ sha256sum talma_c4/src/compiler.talma talma_c4/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_c4/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_c4/frozen.clif
$ ls talma_collections/lib/std
array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma
```

`talma_c5/src/compiler.talma` and `talma_c5/frozen.clif` were copied with
`cp` and checked with `cmp -s`; both comparisons exited 0. The old stdlib
hashes from `ARC-PROPOSAL.md` §2.1 and the c1-c4 module hashes are rechecked
inside C1a, C2a, C2d, C3a, C3d, C4a, C4d, C5a, and C5d; all matched.

## Module contract, compile/run, and emitted layout

`talma_collections/lib/std/map.talma` contains one export form with exactly
`Map`, `mapLookup`, `mapInsert`, and `mapRemove`; one import
`(use "std/option")`; one extern `(extern "malloc" ((size i64)) ptr)`; one
data declaration `(data (Map K V) (MapEmpty) (MapNode (key K) (val V) (left
(Map K V)) (right (Map K V)) (height i64)))`; no `Result`/`Error` mention or
return; no `mapSize`/`mapKeys`/fold/clear/`mapData` or raw pointer surface;
and private helpers only. The source has one `ptr` mention (the malloc extern).

Measured with the seed-built compiler (`talma_c5/frozen.clif` assembled to
`M8`) and both roots `-I talma_collections/lib -I talma_stdlib/lib`:

| check | command condition | observed |
|---|---|---|
| standalone map compile | `M8 -I talma_collections/lib talma_collections/lib/std/map.talma` | exit 0, 7209-byte `.clif`; MapEmpty/MapNode constructors, field accessors, and drop walker emitted |
| MapEmpty constructor | emitted `%v$$map$$MapEmpty$i64$i64` body | tagged immediate (`ishl`/`bor`), no `malloc` call |
| MapNode constructor | emitted `%v$$map$$MapNode$i64$i64` body | `malloc` with `iconst.i64 56` |
| minimal `use_map` | compile/link/run with both roots | exit 0; under c4-only, old, and empty roots: exit 1 `module not found` naming `std/map` |
| `map_positive` | compile/run | exit 0; i64 and String operations, constructors, explicit generic calls, AVL/order checks |
| `map_boundary` | compile/run | exit 0; 8/16/32-key AVL/order/height, duplicate, remove-root, remove-all, remove-every-other |
| `map_string_drop` | compile/run + interposer + Valgrind | exit 0; interposer `MFL 29 29 0`; Valgrind 0 errors |
| `map_absent_remove` / `map_absent_control` | interposer | exit 0; both `MFL 12 12 0` |
| `map_alloc_shapes` | interposer | exit 0; `MFL 18 18 0` |

Before-failing diagnostics observed in scratch roots (compiler built from the
c5 seed; the c4-only root contains `array`, `buffer`, `compare`, `error`,
`option`, `result`, and `sort`):

```
$ M8 -I /tmp/c5work/bf_c4only talma_c5/test/use_map.talma
tier11: talma_c5/test/use_map.talma:1:1: module not found: module search: std/map searched: talma_c5/test/ /tmp/c5work/bf_c4only
$ M8 -I talma_stdlib/lib talma_c5/test/use_map.talma
tier11: talma_c5/test/use_map.talma:1:1: module not found: module search: std/map searched: talma_c5/test/ talma_stdlib/lib
$ M8 -I /tmp/c5work/bf_empty talma_c5/test/use_map.talma
tier11: talma_c5/test/use_map.talma:1:1: module not found: module search: std/map searched: talma_c5/test/ /tmp/c5work/bf_empty
```

**Compiler interaction and mitigation.** The c4 seed's
`matchScrutineeMaybeImmediate` uses `vtFindByTag` on the first match case's
numeric tag; that lookup returns the first variant entry with that tag across
all instantiated types. `Map` and `Option` both use tags `0` and `1`. When
`Option` is instantiated before `Map`, Map matches lose the immediate guard:
the reproducer with an `Option` helper defined before the first map
construction crashed under Valgrind with an invalid read at
`0xfffffffffffffffd`. `map.talma` adds the private concrete definition
`mapBootstrapEmpty () (Map i64 i64) (mapEmpty i64 i64)`; module forms are
scanned before root forms, so Map's tag entries precede root-instantiated
Option entries and MapEmpty matches keep the immediate-aware tag read. The
emitted MapEmpty constructor is still the tagged immediate with no allocation.
This is recorded as an open seed finding with a library mitigation, not a
compiler change.

**Drop-friendly alias binds.** The seed places drops only on value-emittable
dead positions and leaves dead parameters/fields on tail calls; non-tail heap
constructor arguments are incremented by call sites. The library uses private
alias binds `(let x_old (if (icmpEq 1 1) x x) ...)` on dead branches and tail
transfers where ownership moves into a new cell. The String fixtures use
inline matching, non-tail `let` shapes, and bound string literals; the String
comparator lambda uses the same alias shape for the borrowed heap key
arguments incremented at the Map's indirect comparator call. No cell layout,
drop rule, RC rule, or reuse rule is changed.

## Gate evidence

`bash talma_c5/check-step.sh` ran from the repository root in 1m39.0s and
exited 0 with the final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, C1, C2, C3, and C4 all passed with the seven
recorded module-set list extensions. The C5 block printed:

```
(C5a) c5 modules, contracts, standalone, prior/old hashes, fixtures, before-failing ok
map_string_drop MFL: MFL 29 29 0
valgrind valgrind-3.28.1 clean on map_string_drop (ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
(C5b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind cannot see RC imbalance; Map cells use existing drop synthesis and no new cell/drop rule; T18 reuse is not claimed; comparator closure allocation is caller-side and outside Map; comparator total-order violation is a caller contract error and does not make the Map memory-unsafe; fixed point is blind to library modules
(C5b fault cmp_eq_lookup) fixture failed rc=1 under mutation
(C5b fault cmp_eq_insert) fixture failed rc=1 under mutation
(C5b fault cmp_eq_remove) fixture failed rc=1 under mutation
(C5b fault rotation_left) fixture failed rc=1 under mutation
(C5b fault balance_dir) fixture failed rc=1 under mutation
(C5b fault height_update) fixture failed rc=1 under mutation
(C5b fault variant_node) fixture compile failed under mutation
(C5b fault variant_empty) fixture compile failed under mutation
(C5b fault drop_field) map_string_drop fired rc=1 LIVE=17
(C5c) absent remove/control MFL equal: MFL 12 12 0
map_alloc_shapes MFL: MFL 18 18 0
(C5c) AVL invariant/order/balance fixtures exit 0; shared old/new map validity checked; absent remove allocates no new MapNode (MFL equal to control); MapEmpty immediate verified in C5a; String key/value/shared-tree drop clean in C5b; module contract/no extra exports/no raw pointer surfaces verified in C5a; no Map trap fixtures (Map has no bounds/Result/trap API), comparator total-order violation is a caller contract error and not memory-unsafe
(C5d) c5/c4 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok
```

**Before-failing arms.** `use_map.talma` compiles and runs exit 0 with both
current roots. Under the c4-only scratch root, the old stdlib root, and an
empty root, it fails with `module not found` naming `std/map` (exact
diagnostics above). Baseline at `d420ce0` had `talma_c5/` and `map.talma`
absent.

**Interposer and Valgrind.** The c5 interposer (`$SCRATCH/c5mc.so`) counts
libc `malloc` and `free` calls and prints `MFL <malloc> <free> <live>`.
`map_string_drop` reports `MFL 29 29 0`; Valgrind 3.28.1 with
`--leak-check=full --error-exitcode=99` reports `ERROR SUMMARY: 0 errors from
0 contexts`, no invalid read/write, and no definite leak. When Valgrind is
absent the gate prints an explicit skip and records the host condition.
`map_absent_remove` and `map_absent_control` both report `MFL 12 12 0`, so
absent remove adds no new node allocation; `map_alloc_shapes` reports
`MFL 18 18 0`. Instrument limits: the interposer counts malloc/free calls only
and cannot attribute a missing free to a field; Valgrind does not see RC
imbalance that nets to zero; poison does not cover raw libc backing stores;
fixed point is blind to library-only modules; comparator closure allocation is
caller-side and outside Map; T18 reuse is not claimed for Map cells.

**Fire-on-fault arms** (all use match-nonempty `sed` assertions checked with
`cmp -s`; faults run on scratch library copies with the mutated module and the
other current modules):

| fault | mutation | measured result |
|---|---|---|
| `cmp_eq_lookup` | `map.talma` mapLookup `(let c (cmp k nk)` -> `(let c (iadd (cmp k nk) 1)` | `map_positive` exits 1 |
| `cmp_eq_insert` | `map.talma` mapInsertGo same cmp-equality shift | `map_positive` exits 1 |
| `cmp_eq_remove` | `map.talma` mapRemoveGo same cmp-equality shift | `map_positive` exits 1 |
| `rotation_left` | `map.talma` mapBalance left-heavy threshold `1` -> `5` | `map_boundary` exits 1 |
| `balance_dir` | `map.talma` mapBalance `(icmpGe llh lrh)` -> `(icmpLt llh lrh)` | `map_boundary` exits 1 |
| `height_update` | `map.talma` mapMake height increment `1` -> `0` | `map_boundary` exits 1 |
| `variant_node` | `map.talma` `MapNode` -> `MapBranch` | `map_positive` compile fails (`unknown variant in match pattern`) |
| `variant_empty` | `map.talma` `MapEmpty` -> `MapNil` | `map_positive` compile fails (`unknown function`) |
| `drop_field` | `map.talma` MapNode fields `(key K)`/`(val V)` -> i64 | `map_string_drop` fails (final run rc=1, interposer `LIVE=17`; earlier run rc=134, `LIVE=16`) |

No arm leaves the target passing. The comparator call path is also checked by
the `call_indirect` count in `map_positive.clif` and by the three comparator
equality fault arms; `mapLookup`, `mapInsert`, and `mapRemove` explicit generic
calls are checked in the fixture source and emitted symbols.

**Inherited gate preservation.** `diff -u talma_c4/check-step.sh
talma_c5/check-step.sh` contains the top-level `SRC`/`PARENT_FROZEN`,
header/echo, and steps (1)-(8) label adaptations; the seven module-set list
extensions; and the appended C5 block before the final size line. No other
inherited assertion, fixture, cap, timeout, threshold, model-corpus call, or
older-tier path reference is changed. The seven list extensions are exactly:

```
- [ "$C1MOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
+ [ "$C1MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
- [ "$C2MOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
+ [ "$C2MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
- [ "$C2DMOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
+ [ "$C2DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
- [ "$C3MOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
+ [ "$C3MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
- [ "$C3DMOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
+ [ "$C3DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
- [ "$C4MOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
+ [ "$C4MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
- [ "$C4DMOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
+ [ "$C4DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma sort.talma " ] \
```

**Identity checks.** `cmp -s` verifies `talma_c5/src/compiler.talma` equals
`talma_c4/src/compiler.talma` and `talma_c5/frozen.clif` equals
`talma_c4/frozen.clif`; fixed-point gates (5) `clif_A == clif_B` and (8)
`clif_B == clif_C` match; `talma_c5/frozen.clif` equals converged `clif_B`,
size 1104842, sha256 `390b27a0...`; c5 source sha256 `f0b7c6ac...`; own
`.clif` has zero prelude functions; source has no top-level `use`/`export`;
seed self-reproduction (`B` emitting `$SRC`) equals `talma_c5/frozen.clif`;
old stdlib, c1, c2, c3, c4, and `map.talma` hashes match the values in the
header; `talma_collections/lib/std` contains exactly `array.talma buffer.talma
compare.talma error.talma map.talma option.talma result.talma sort.talma`.

## Measurement evidence: commands and outputs

Representative allocation checks used the seed-built compiler with both roots,
then ran directly or under `LD_PRELOAD` with the c5 interposer source embedded
in `talma_c5/check-step.sh`:

```
$ M8 -I talma_collections/lib -I talma_stdlib/lib talma_c5/test/map_string_drop.talma > /tmp/map.clif
$ assembler/target/release/talma_assembler /tmp/map.clif /tmp/map.o && cc -o /tmp/map /tmp/map.o
$ LD_PRELOAD=c5mc.so /tmp/map
MFL 29 29 0
$ valgrind --leak-check=full --error-exitcode=99 /tmp/map
ERROR SUMMARY: 0 errors from 0 contexts
$ LD_PRELOAD=c5mc.so /tmp/map_absent_remove
MFL 12 12 0
$ LD_PRELOAD=c5mc.so /tmp/map_absent_control
MFL 12 12 0
$ LD_PRELOAD=c5mc.so /tmp/map_alloc_shapes
MFL 18 18 0
```

`map_string_drop` allocates String keys/values, three insert nodes, a
replacement node, a two-child remove path, and shared old/new map references;
the interposer reports equal malloc/free and zero live after all maps and
fixtures drop. `map_alloc_shapes` covers empty lookup, one insert and lookup,
three-key rotation, replacement, remove-root, shared old/new lookups, and
drop; it reports `MFL 18 18 0`. `map_absent_remove` and its no-remove control
both report `MFL 12 12 0`, matching the derived absent-remove rule of zero new
MapNode allocations. These observations match the derived allocation rule in
`PROPOSAL.md` §4. Falsifier: any representative path reporting different
`MALLOC`/`FREE` counts, a non-zero `LIVE`, an absent-remove count different
from its control, an emitted constructor or accessor not matching the expected MapEmpty/MapNode shape, or a fault arm whose target still passes.

## Measurement statement

`talma_c5` makes no performance claim. The compiler source, seed, old stdlib
source, and existing cell shapes are unchanged, so the existing five workloads
and the strings benchmarks are not affected and were not rerun. No
`talma_c5/RESULTS.md` is added. `BENCHMARKS.md` changes only the current-gate
sentence and adds the c5 no-performance-claim note; all benchmark numbers and
historical records are unchanged. If a Map timing measurement is recorded
later, it must follow `docs/PERFORMANCE_DISCIPLINE.md` with at least three
input sizes, exact commands, machine, caps, N, minimum/median/variance, flags,
instrument limits, and `RESULTS.md`.

## Deviations and limitations

- The only inherited assertions changed are the seven module-set list lines
  recorded above. `talma_c1` through `talma_c4` files, c1-c4 module source, old
  stdlib, `talma_m8`, `talma_build.sh`, `talma_collections/ARC-PROPOSAL.md`,
  `docs/TOOL_LANGUAGE_PLAN.md`, `RESULTS.md`, and Fungal files are untouched.
- `mapBootstrapEmpty` is a private concrete definition in `map.talma` that
  mitigates the seed's `vtFindByTag` cross-type tag collision by placing Map's
  tag entries before root-instantiated Option entries. It is not exported,
  allocates nothing, and is not a compiler fix.
- Private alias binds on dead Map parameters/match fields and on String
  comparator lambdas place drops on the fixed seed's existing scope-end drop
  path without changing compiler or runtime behavior.
- Extra fixtures beyond the minimum positive/boundary/drop/use set were added
  for absent-remove no-allocation control, allocation shapes, and each
  fire-on-fault target; fixture hashes are recorded below.
- No trap fixtures are added for Map because Map has no bounds, `Result`, or
  trap API; comparator total-order violation is a caller contract error and
  not memory-unsafe.
- No compiler or runtime fix is included for any carried finding.

## Findings disposition

- **Seed `vtFindByTag` cross-type tag collision** (new, open, mitigated in
  `map.talma`): reproducer and mechanism recorded in `PROPOSAL.md` §1/§7 and
  above; owner compiler/monomorphization tag lookup tier; no compiler change in
  c5.
- **c1 generic field-accessor direct surface calls** (carried, open): Map
  functions/fixtures match patterns; accessor symbols emitted through the data
  export unit and checked in C5a; no direct accessor calls.
- **c1/c2 heap-data helper parameter and drop-placement behavior** (carried,
  open): Map library and fixtures use drop-friendly alias binds, inline
  matching, non-tail lets, and bound literals; no compiler fix. Interposer
  `LIVE == 0` and Valgrind clean results are the falsifier for the fixture
  shapes.
- **c3 T18 reuse non-fire on nonrecursive single-variant cells** (carried,
  open): no T18 reuse claim for Map, no reuse gate; owner compiler/reuse tier;
  reproducer `talma_c3/test/arr_rebuild.talma`.
- **F3 data-without-malloc latent crash** (carried): `map.talma` declares
  `(extern "malloc" ((size i64)) ptr)`; crash not fixed; MapNode free through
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
| `test/use_map.talma` | 14 | 379 | `b544b6e9996534158aaa5632524004b99dc4bd81db4a377326ef433a223ed069` |
| `test/map_positive.talma` | 185 | 6904 | `62574b8e3fec5e2812c401e21407b67a6149fb1ba970bf18741551fe9e2bf48a` |
| `test/map_boundary.talma` | 159 | 5639 | `7c805d1d04cecf7ade3e55f23930f023d7b57dcaa51089bc8ca29261ed559ebd` |
| `test/map_string_drop.talma` | 51 | 2736 | `ec4dc49d6b088908000c0dda5e883848f874c39f275bb20ee77ea719ba85c673` |
| `test/map_absent_remove.talma` | 31 | 1382 | `b5e7111971a6fdab56ced989b4e66c1bc3bec8f0be019e0cca053ec3dc7b5085` |
| `test/map_absent_control.talma` | 30 | 1337 | `3d97cae3db7631463a1cbc2689f5cd9315052e4a3dc7b8ab9cca1f7816649b59` |
| `test/map_alloc_shapes.talma` | 36 | 1605 | `a14db9fb0268c6345bb65f5ec9d902ffde2fffdf481b023ef12b3a6b0f591324` |
