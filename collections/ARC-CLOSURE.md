# Phase 1 item 3 closure: collections and error paths

**Status:** phase 1 item 3 is closed at `talma_c7`. This record covers
`docs/TOOL_LANGUAGE_PLAN.md` phase 1 item 3 (collections and error paths). The
decision record remains `talma_collections/ARC-PROPOSAL.md`; this record states
the delivered tiers, seeds, gates, evidence, findings disposition, and the plan
pointer. Item 3 delivers the collections (`Array`, `Buffer`,
`Map`, `Set`, `compare`/`sort`) and the `Result`/`Option`/`Error` error channel
with 21 fallible wrappers over the unchanged old `std/*` functions.

## Delivered tiers

The arc proposal was staged in PR #26 (merge
`92030e27ff92f229001959eddd4bb095ab9787d4`) as a note. Merge commits are read
from git history. All item 3 seeds are byte-identical to
`talma_m8/frozen.clif` (1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`), and the
compiler source at every tier is byte-identical (12153 lines, sha256
`f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`).

| tier | PR / merge commit | frozen seed | bytes | sha256 |
|---|---|---|---:|---|
| arc proposal | PR #26, merge `92030e27ff92f229001959eddd4bb095ab9787d4` | none (note only) | - | - |
| `talma_c1` | PR #27, merge `fc56f9e61db8ba6f9f17c5329bfc8a20bafacfc9` | `talma_c1/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_c2` | PR #28, merge `bab2d4f5fb6facf87390d21d2cdf7fe472e8d176` | `talma_c2/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_c3` | PR #29, merge `0c88100e3e97063ccbf9461f8d8143bff5c285e2` | `talma_c3/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_c4` | PR #30, merge `bed0e2bbb0dc2d7250681b7af437d49cb531f2f3` | `talma_c4/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_c5` | PR #31, merge `9fa8d1d1dc94d0ad1948cb8f725c5940cd006dc7` | `talma_c5/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_c6` | PR #32, merge `31df7945c4dc0fc0479fef4f6ec8e4a8e0f88ea6` | `talma_c6/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_c7` | PR #33, merge `ac679c07c8110ecf47549b88b06035eacb6c0b1b` | `talma_c7/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |

## What each tier delivered

- **`talma_c1`:** error-path ADTs `std/option` (`Option` with `Some`/`None`),
  `std/result` (`Result` with `Ok`/`Err`), and `std/error` (`Error` with
  `IoError`, `InvalidArgument`, `EmbeddedNul`, `InvalidHandle`, `OutOfRange`,
  `InsufficientCapacity`, `InvalidUtf8`, `SizeLimit`), ordinary data modules
  under `talma_collections/lib/std/` with the required `malloc` extern;
  positive/nested/String-payload/use/collision/missing fixtures; gates C1a-C1d.
- **`talma_c2`:** growable byte `std/buffer` (`Buffer` with `MkBuffer` fields
  `len`, `cap`, `data`; `bufNew`, `bufEmpty`, `bufLen`, `bufCap`, `bufByte`,
  `bufSetByte`, `bufPushByte`, `bufAppendBytes`, `bufAppendString`,
  `bufFromString`, `bufClear`, `bufToBytes`, `bufCopyRange`, `bufToString`,
  `bufFree`), explicit free, bounds/capacity traps `exit 136`, UTF-8
  validation only at `bufToString`; gates C2a-C2d.
- **`talma_c3`:** `i64` `std/array` (`Array` with `MkArray` fields `len`,
  `cap`, `data`; `arrNew`, `arrLen`, `arrCap`, `arrGet`, `arrSet`, `arrPush`,
  `arrFree`), bounds/overflow traps, explicit free, no element drop; gates
  C3a-C3d. The T18 reuse/transmute non-fire on the single-variant nonrecursive
  `Array` cell is recorded in `talma_c3/FREEZE_READINESS.md` and
  `talma_c3/test/arr_rebuild.talma`; c3 has no fired reuse gate arm.
- **`talma_c4`:** `std/compare` (`cmpI64`, `cmpBytes`, `cmpString`) and
  in-place `std/sort` (`sortI64`, `sortBy` over `Array`, binary heapsort,
  worst-case `O(n log n)`, zero allocation, comparator contract); gates
  C4a-C4d.
- **`talma_c5`:** generic ordered `std/map` (`Map` with `MapEmpty`/`MapNode`,
  persistent AVL `mapLookup`, `mapInsert`, `mapRemove`, `Option` lookup,
  automatic RC drop of keys/values/shared subtrees, `MapEmpty` immediate,
  56-byte `MapNode`, `mapBootstrapEmpty` anchor); gates C5a-C5d.
- **`talma_c6`:** generic ordered `std/set` (`Set` with `SetEmpty`/`SetNode`,
  persistent AVL `setContains`, `setInsert`, `setRemove`, automatic RC drop
  of keys/shared subtrees, `SetEmpty` immediate, 48-byte `SetNode`,
  `setBootstrapEmpty` anchor), plus Map+Set coexistence in one root; gates
  C6a-C6d.
- **`talma_c7`:** error-channel wrappers `std/fallible` with the 21 settled
  wrappers (`argCountR`, `argIntoR`, `stringToBytesR`, `readOnceR`,
  `writeAllR`, `openReadR`, `openCreateR`, `openAppendR`, `closeFdR`,
  `envGetR`, `envGetIntoR`, `pathJoinR`, `pathNormalizeR`, `pathBaseR`,
  `pathDirR`, `pathToCStringR`, `statPathR`, `lstatPathR`, `dirOpenR`,
  `dirNextIntoR`, `dirCloseR`), 11 imports, zero extern/data/bytes, ordered
  prechecks, errno mapping, no new tagged type; before-failing, interposer,
  Valgrind, forced-errno, and 49 fire-on-fault arms; gates C7a-C7d; this
  closure record.

## Gate, model corpus, and fixed-point coverage

- Every tier `talma_c1` through `talma_c7` has a `check-step.sh` gate record in
  its `FREEZE_READINESS.md`; each gate ran its inherited gates plus its own
  positive, fire-on-fault, before-failing, boundary, and failure checks. The
  only inherited assertions extended across tiers are the exact
  `talma_collections/lib/std` module-set list strings: by c5 they held eight
  files (`option`, `result`, `error`, `buffer`, `array`, `compare`, `sort`,
  `map`), c6 nine files (adding `set`), and c7 ten files (adding `fallible`).
  In the c7 gate the 11 inherited list strings are the only inherited
  assertions changed; no threshold, fixture, hash list, case, cap, or
  model-corpus call was weakened or deleted.
- The model corpus `talma_strings/model/run.sh` stays unchanged and is run by
  every gate as `(s1-model)`; it is green at every tier with six cases passing
  and all three rule-drop faults caught.
- Fixed point: each tier's gate runs P -> A -> B -> C; gate (5) reports
  `same` and gate (8) proves `clif_B == clif_C`. No compiler source changed in
  the arc: `talma_c1` through `talma_c7/src/compiler.talma` are byte-identical
  to `talma_m8/src/compiler.talma`, and `talma_c1` through
  `talma_c7/frozen.clif` are byte-identical to `talma_m8/frozen.clif`. The
  fixed point is blind to library-only modules; external fixtures carry the
  collection and wrapper correctness. Own `.clif` has zero format/string
  prelude functions; compiler source has no top-level `use`/`export`.
- Evidence is in each tier's `PROPOSAL.md`, `FREEZE_READINESS.md`, and
  `check-step.sh`; the c7 closure evidence is in
  `talma_c7/FREEZE_READINESS.md`.

## Library module hashes

All ten `talma_collections/lib/std/*.talma` modules at `talma_c7`:

```
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c  array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4  buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3  compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38  error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b  fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9  map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7  option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb  result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e  set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60  sort.talma
```

The eight `talma_stdlib/lib/std/*.talma` files are unchanged from
`talma_collections/ARC-PROPOSAL.md` §2.1:

```
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8  args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d  bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553  dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b  env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499  io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667  path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392  stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7  sys.talma
```

## Measurement pointers

- `talma_c1/FREEZE_READINESS.md`: derived layout/allocation for `Option`,
  `Result`, `Error` (16/24-byte cells) and String-payload interposer/Valgrind
  evidence.
- `talma_c2/FREEZE_READINESS.md`: derived complexity, buffer growth/allocation,
  interposer/Valgrind evidence, UTF-8 boundary records.
- `talma_c3/FREEZE_READINESS.md`: derived array complexity/allocation,
  interposer/Valgrind evidence, and the T18 reuse non-fire reproducer.
- `talma_c4/FREEZE_READINESS.md`: derived `O(n log n)` comparison record,
  zero-allocation sort evidence, and comparator fault arms.
- `talma_c5/FREEZE_READINESS.md`: derived `O(log n)` AVL time/path-copy
  allocation, 56-byte `MapNode`, interposer/Valgrind evidence, `mapBootstrapEmpty`
  anchor record.
- `talma_c6/FREEZE_READINESS.md`: derived `O(log n)` AVL time/path-copy
  allocation, 48-byte `SetNode`, interposer/Valgrind evidence, Map+Set
  coexistence, `setBootstrapEmpty` anchor record and `anchor_remove` fault.
- `talma_c7/FREEZE_READINESS.md`: derived wrapper precheck/allocation table,
  precheck order, errno mapping, 49 fire-on-fault arms, before-failing
  diagnostics, interposer `MFL` lines, forced `EACCES`/`EIO` arms, and
  Valgrind results.
- No tier makes a performance claim. No `RESULTS.md` exists for `talma_c1`
  through `talma_c7`. The existing five workloads and strings benchmarks are
  unaffected by the library-only arc and were not rerun; `BENCHMARKS.md`
  numbers and historical records are unchanged.
- Instrument limits carried across the tiers: the malloc/free interposer counts
  libc `malloc` and `free` calls only and cannot attribute a missing free to a
  field; Valgrind memcheck cannot see RC imbalance that nets to zero and does
  not cover raw libc backing stores through Talma poison; poison/dec-below-zero
  traps do not cover raw libc backing stores; the fixed point is blind to
  library-only modules; libc-failure interposers force the old function's
  failure path and do not test libc itself; one `Stat` cell is allocated per
  stat call; `envGetR` returns a libc-owned pointer; `writeAllR` retains the
  zero-progress/byte-count limit; T18 reuse is not claimed for collection or
  fallible cells; `std/fallible` adds no new tagged type or anchor.

## `tadu` readiness

Item 3 supplies the collection and error primitives `tadu` needs beyond item 2:
`Array` for i64 keys/indices, `Buffer` for byte paths and output accumulation,
`std/compare` plus `std/sort` for ordering by size/path, `Map`/`Set` for
grouping/membership if the workload uses them, and `Result`/`Option`/`Error`
wrappers for readable error reporting. Item 2 already supplies argv, byte
paths, read/write, environment, stat, and directory traversal. What remains
after item 3 is owned by item 5 or phase 2: item 5 owns any JSON/regex/glob/
float library a `tadu` variant needs (the plan says `tadu` needs no regex, floats,
or JSON), item 6 owns memchr/SIMD or threads only if a measured `tadu`
comparison needs them, and the phase-2 `tadu` tier owns its concrete workloads,
command lines and input corpora, GNU `du` or Rust `du` peer with version and
flags, machine, best-of-N, output equality, wall time, peak RSS, binary size,
and comparison thresholds. This closure creates no `tadu` baseline and makes no
performance claim.

Falsifier for the readiness claim: a phase-2 `tadu` workload whose output cannot
be produced with item 2 plus the item 3 APIs above (for example, a required
output mode needing a feature outside these APIs or a drop-tracked array/JSON
library), or a `tadu` benchmark showing the missing capability is a performance
primitive already owned by item 6 with a measurement; the missing feature is
then named and brought back to
`docs/TOOL_LANGUAGE_PLAN.md` open items, not added silently.

## Findings disposition

For each row: resolved in item 3, carried with an owner, or deferred. Unfixed
defects carry a reproducer or record pointer.

| finding | source record | disposition | owner / reproducer or pointer |
|---|---|---|---|
| growable string builder | `talma_strings/ARC-CLOSURE.md`; `talma_c2` | Resolved for byte construction, deferred for a distinct String builder | item 3 `talma_c2` `std/buffer` + `bufToString`; pointer: `talma_c2/FREEZE_READINESS.md` |
| `Result` interaction and error channel | strings/stdlib closures; ARC-PROPOSAL §3.6 | Resolved in item 3 | `talma_c1` `Option`/`Result`/`Error`; `talma_c7` 21 wrappers; pointers: `talma_c1/FREEZE_READINESS.md`, `talma_c7/FREEZE_READINESS.md` |
| Map/Set variant-name collision | PR #26 review; ARC-PROPOSAL §2.5 | Resolved in `talma_c5`/`talma_c6` | `MapEmpty`/`MapNode` and `SetEmpty`/`SetNode`; both-import coexistence fixtures; pointers: `talma_c5/FREEZE_READINESS.md`, `talma_c6/FREEZE_READINESS.md` |
| default driver cannot resolve second root (`-I` contract) | PR #26 review; ARC-PROPOSAL §3.7 | Settled as explicit `-I` contract and open decision; driver unchanged | owner later build-driver/tooling tier; `talma_build.sh <root> -I talma_collections/lib`; README Build section; `talma_collections/ARC-PROPOSAL.md` §3.7/§8 |
| inherited gate coupling (module set, exports, externs, scratch sizes, fault seds) | `talma_m8/check-step.sh`; ARC-PROPOSAL §2.6 | Resolved by location decision under `talma_collections/lib/std/`; old root stays eight files | item 3 tiers; old stdlib hashes unchanged; c7 gate records 11 list extensions; pointers: `talma_c7/FREEZE_READINESS.md`, `talma_collections/ARC-PROPOSAL.md` §2.6 |
| `vtFindByTag` cross-type tag collision | PR #26/c5/c6 records; ARC-PROPOSAL §7 | Open; mitigated in library shape (`mapBootstrapEmpty`, `setBootstrapEmpty`); c7 adds no tagged type and keeps root match helpers | owner compiler/monomorphization tag lookup; reproducers `talma_c5`/`talma_c6` `anchor_remove` arms in their gates/`FREEZE_READINESS.md`; c7 derivation in `talma_c7/PROPOSAL.md` §1 |
| c1 generic field-accessor direct surface calls | `talma_c1/FREEZE_READINESS.md` | Carried, open | owner compiler/monomorphization; reproducer `(someV i64 a)` compile `unknown function` in `talma_c1/FREEZE_READINESS.md` |
| c1/c2 heap-data helper parameter and drop-placement behavior | `talma_c1/FREEZE_READINESS.md`, `talma_c2/FREEZE_READINESS.md` | Carried, open; fixtures/library use alias binds and non-tail let shapes | owner compiler/RC ownership tier; reproducer `errCode` helper `MFL 1 0 1` in `talma_c1/FREEZE_READINESS.md` |
| c3 T18 reuse non-fire on nonrecursive single-variant `Array`/`Buffer` cells | `talma_c3` STOP; `talma_c3/FREEZE_READINESS.md` | Open; c3 drops fired reuse gate; no T18 reuse claim for c3-c7 cells | owner compiler/reuse tier; reproducer `talma_c3/test/arr_rebuild.talma`; ARC-PROPOSAL §7/§8 |
| F3 data-without-malloc latent crash and `ptr` field drop rule | strings closure; ARC-PROPOSAL §2.4/§7 | Carried as constraint and designed around; every data module declares `malloc`; `ptr` fields unowned | owner compiler/F3 tier; reproducers in `talma_c1/FREEZE_READINESS.md` and ARC-PROPOSAL §2.4 |
| `bufPushDec` i64-min literal defect | strings closure; ARC-PROPOSAL §7 | Carried, not fixed; c1-c7 fixtures use runtime arithmetic/bound literals | owner next lexer/literal tier; reproducer in `talma_strings/ARC-CLOSURE.md` |
| F1 lexer `errNonAscii` unreachable | strings closure; ARC-PROPOSAL §7 | Carried, not fixed; fixtures use ASCII literals/runtime bytes | owner next lexer/literal tier; reproducer strings proposal §2.1 |
| F2 UTF-8-only byte transport | strings closure; ARC-PROPOSAL §7 | Carried fixture constraint; non-UTF8/embedded-NUL bytes built at runtime | owner assembler/lexer tier; reproducer strings proposal §2.2; c7 fixtures use runtime `storeI8` |
| `stringCopy` API reconciliation | strings closure; ARC-PROPOSAL §7 | Carried; used at documented boundary (c2 `bufToString` validates then copies) | owner boundary/API later tier; reproducers `talma_s3/test/u12_trunc.talma`, `talma_s1/test/copy_valid.talma` |
| boundary-aware views/slicing | strings closure; ARC-PROPOSAL §7 | Deferred; item 3 adds no view type and `bufCopyRange` is a copy API | owner `tajq`/later library; reproducers s2 view bounds fixtures |
| direct String-literal Valgrind temporaries | strings closure; ARC-PROPOSAL §7 | Carried fixture discipline; fixtures bind literals before calls | owner compiler/literal temporary tier; reproducers s3 `u2_wrappers`/`u4_decode` records |
| Long-as-universal bridge | strings/s2-m8 records; ARC-PROPOSAL §7 | Carried; collection/fallible code uses explicit i64/ptr FFI conventions | owner type-checker tier; inherited `tEq` bridge records |
| M9a poison byte-tail fix; M9b poison cost | strings closure; ARC-PROPOSAL §7 | Carried; no runtime prelude/poison change; raw backing stores outside Talma poison | owner runtime/perf tier; reproducers in strings closure/s1/s4 records |
| G10 fault algebra | strings closure; ARC-PROPOSAL §7 | Carried; no compiler cell/type/drop change; inherited G10/V9 fixtures stay green | owner RC/fault-test tier; inherited G10/V9 fixtures in `talma_m8/check-step.sh` |
| prelude-scan conservatism (`formsUseString`/`View`/`S3`/`Fmt`) | strings/stdlib closures; ARC-PROPOSAL §7 | Carried; no new compiler prelude name; c7 standalone/fixture prelude sets match inherited 12 base names | owner compiler/surface tier; scans at `talma_m8/src/compiler.talma:2555,2591,2629,2661` |
| `Stat` allocation cost | stdlib closure; ARC-PROPOSAL §7; `talma_c7` | Carried/documented; `statPathR`/`lstatPathR` allocate one 48-byte `Stat` per call, success transfers, error drops | owner phase-2 `tadu` measurement or item 6; reproducer `talma_c7/FREEZE_READINESS.md` MFL 37 37 0 and `stat_drop` LIVE=1 |
| noncharacter/normalization/collation policy | strings closure; ARC-PROPOSAL §7 | Carried; `bytesValid` accepts RFC 3629 noncharacters and does not normalize/collate | owner `tajq`/locale tier; reproducer s4 W1/noncharacter records |
| view `type_tag` unread; view reuse/transmute excluded | strings closure; ARC-PROPOSAL §7 | Carried/deferred; item 3 adds no view cell or String/View reuse | owner future dispatcher/reuse tier; ARC-PROPOSAL §7 |
| s4 capacity traps / no `Result` capacity channel | strings closure; ARC-PROPOSAL §7 | Carried; wrappers cover old `std/*` sentinels/status, not formatting builtins | owner later library/API tier if a tool needs non-trapping formatting; reproducer s4 W3/W4 |
| helper-call emission / A7-like overhead | strings closure; ARC-PROPOSAL §7 | Carried; no compiler emission change; collection code is library code and no timing claim is made | owner future performance tier; strings closure pointers |
| G5 Valgrind host condition; perf record host limit | strings/stdlib closures; ARC-PROPOSAL §7 | Carried host conditions; gates run memcheck when present and print explicit skip when absent; c7 run recorded valgrind 3.28.1 present | owner CI/host and phase-2 `tadu` measurement |
| hash map vs AVL trees | ARC-PROPOSAL §8 | Deferred; AVL settled for item 3; no measurement now | owner item 6/performance tier or later library proposal; trigger phase-2 `tadu`/`tajq` measurement |
| drop-tracked element arrays and Buffer/Array aliasing safety | ARC-PROPOSAL §8 | Deferred; arrays hold i64, single-owner explicit free, no element drop | owner later collection/ownership tier; trigger named tool need |
| Buffer/Array limits (4294967287) and zero-copy views | ARC-PROPOSAL §8 | Deferred; `bufToString` shares String cap and copies at validation boundary | owner later library tier; trigger tool exceeding limit or needing zero-copy slice |
| partial-write count and zero-progress error distinction | ARC-PROPOSAL §8; `talma_c7` | Carried/documented; old `writeAll` channel does not expose it; `writeAllR` preserves loop and zero-progress limit | owner later I/O API tier; reproducer `talma_c7/PROPOSAL.md` §3.4, `talma_c7/FREEZE_READINESS.md` |
| `envGetR` pointer lifetime | `talma_c7/PROPOSAL.md` §3.4 | Documented/carried; `Some ptr` is libc-owned `getenv` pointer with existing lifetime, not copied/retained; single-threaded | owner item 6/API later if needed; `talma_c7/PROPOSAL.md` §3.4 |
| comparator contract error | `talma_c5/PROPOSAL.md`, `talma_c6/PROPOSAL.md` | Documented; comparator total-order violation is a caller contract error and not memory-unsafe | owner caller contract/API docs; `talma_c5`/`talma_c6` records |
| closed-handle UB; single-threaded scratch | stdlib/dir records; ARC-PROPOSAL §3.7; `talma_c7` | Documented/carried; fixtures use in-range closed fd 999 EBADF and avoid double-close; old static scratch remains single-threaded | owner item 6 threads/API later; `talma_c7/FREEZE_READINESS.md` |
| JSON escape error reporting | s4 records; ARC-PROPOSAL §7 | Carried to item 5/`tajq`; item 3 provides `Error`/`Result` types but does not edit s3/s4 JSON library | owner item 5/`tajq`; reproducer `talma_s4/test/w4_bjq.talma` lone-surrogate rejection |
| c7 new: `exit` in non-tail if value with `i32` first parameter | `talma_c7` observation | Open; fixture `fallible_dir` routes through `badMode () i32` tail helper; no compiler change | owner compiler/emitter or verifier lowering tier; reproducer shape in `talma_c7/PROPOSAL.md` §7 and `talma_c7/FREEZE_READINESS.md` deviations |
| c7 deviation: `free` extern return type | charter wording vs c7 probe | Recorded; `(extern "free" ((p ptr)) noreturn)` changes inherited `%free` and makes `talmaFree` trap after call (SIGILL); fixtures use `ptr` as existing modules do | owner charter/fixture docs or compiler extern specialization tier; probe in `talma_c7/FREEZE_READINESS.md` deviations |
| c7 `envGetIntoR` `nameLen > 4095` old sentinel equals capacity `-3` | `talma_c7` gate design | Documented; precheck condition-disable arm would be dead because old returns `-3` mapped to same `InsufficientCapacity`; gate uses `envin_len_map` mapping arm plus other len>4095 disable arms | owner gate/maintainer note; `talma_c7/FREEZE_READINESS.md` deviations |

## Closure falsifier

Closure is refuted if any tier `talma_c1` through `talma_c7` lacks a gate
record, any inherited gate or the model corpus fails at `talma_c7`, any old
`std/*.talma` hash differs from `talma_collections/ARC-PROPOSAL.md` §2.1, any
wrapper mapping or collection fixture fails, any `talma_c7` source or seed
differs from `talma_c6`, or any carried finding lacks a disposition.

## Plan pointer

Phase 1 item 3 closes at `talma_c7/frozen.clif`. The next decisions and phase
order are recorded in `docs/TOOL_LANGUAGE_PLAN.md`.
