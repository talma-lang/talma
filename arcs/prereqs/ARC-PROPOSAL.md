# Representation and sequencing prerequisites: arc proposal

**Status:** staged arc proposal for objective 4, the representation and
sequencing prerequisites that must be settled before phase 1 item 5 tool
libraries. This increment creates this proposal and a minimal `README.md`
pointer update. It is not a tier implementation. No compiler source, seed,
library module, benchmark corpus, gate script, fixture, CI file, old root, or
archived path changes in this increment.

**Authority.** The obligations are in `docs/TOOL_LANGUAGE_PLAN.md`,
`### Prerequisites before item 5` (lines 93-124), with item 5 and item 6 at
lines 126-132, the named phase-2 tools at lines 232-258, the cross-cutting arcs
at lines 134-177, and the scope decisions at lines 179-203. Measurement rules
are in `docs/PERFORMANCE_DISCIPLINE.md`. The baseline is commit
`55627d2ab9d960706e6f7e3d3ee26c2ddef1b511` with a clean working tree. Prior
arc records cited here are `talma_strings/ARC-CLOSURE.md`,
`talma_stdlib/ARC-CLOSURE.md`, `talma_collections/ARC-CLOSURE.md`,
`talma_platform/ARC-CLOSURE.md`, their proposals, and the tier records named
in each section.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it. Every
load-bearing claim carries a falsifier.

---

## 1. Status and authority

This is a staged arc proposal for objective 4. It defines the arc claim,
scope, baseline inventory, structure and mutability policy draft, structure
registry draft, measured map/set alternative design with a T18 reuse re-probe,
decisions to settle in later increments, a bounded tier ladder, evidence
obligations, findings disposition, and explicit non-claims.

The proposal does not implement a tier and does not claim any prerequisite
settled. The current correctness gate remains `bash talma_o6/check-step.sh`,
the current seed remains `talma_o6/frozen.clif` (1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`), and the
compiler source remains `talma_o6/src/compiler.talma` (12208 lines, 629075
bytes, sha256
`f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`).

Falsifier for the scope claim: any diff to a compiler source, seed, library
module, old root, tier gate, benchmark corpus, CI file, archived path, or
`docs/*` file in this increment.

---

## 2. Claim, scope, and exclusions

**Arc claim.** Before phase 1 item 5 tool libraries start, the arc settles the
structure and mutability policy, the structure registry, the measured map/set
algorithm verdict (AVL against B-tree and CHAMP shapes under proxy `bdu` and
`bjq` workloads with a T18 reuse re-probe), the owned and drop-tracked element
storage contract, the collection failure channel, `StringView`/slice and
boundary-aware view semantics, the numeric/float model and comparator total
order, the deep-stack-safety strategy, the single-sourced ownership model, and
the compiler-as-customer contract. Each obligation maps to the named tools
below. The arc stages a fresh tier prefix `talma_r1` through `talma_r10` and
its final closure record at `talma_prereqs/ARC-CLOSURE.md`; the proposal does
not implement that ladder.

| obligation | `bdu` requirement | `bjq` requirement | `bfd` requirement | `bgrep` requirement |
|---|---|---|---|---|
| structure/mutability policy and registry | entry records, path keys, hard-link membership only if the workload counts hard links once | object/schema key storage, string keys, build/filter state | path/stat/I/O record storage and error results | byte/string views over read buffers |
| measured map/set alternatives | directory walk key aggregation, size/path ordering, `(device, inode)` membership only if counted once | JSON object member lookup, insertion/update, build/filter workloads | shared map/set structures for path and metadata keys | no primary map/set need beyond shared structure use |
| owned/drop-tracked element storage | entry rows, path strings, `Stat` records | JSON values, member names, arrays/objects in build/filter | path/name byte records and error payloads | input buffers and match records only if a search fixture needs them |
| collection failure channel | unreadable entries, stat/open errors, capacity and boundary failures | malformed JSON, schema mismatch, capacity and boundary failures | I/O and path failures with the same channel | read/search boundary failures and malformed input handling |
| `StringView`/slice and boundary-aware views | path and name byte ranges; no copy for traversal keys | string keys and JSON slices; UTF-8 boundary-aware slices for escapes and values | path component views and file byte searches | byte/string view consumers over large input and deep input boundaries |
| numeric/float model and comparator total order | size, mode, inode ordering; no float requirement in the plan workload | JSON number model and deterministic key ordering | ordering of traversal results and error records | ordering and comparison in search output only |
| deep-stack-safety strategy | deep directory walks and accumulation | deep nested JSON objects/arrays | deep path/error data | deep input boundaries in read/search workloads |
| single-sourced ownership model and compiler-as-customer | shared value/drop rules across traversal, collections, and compiler records | shared value/drop rules across JSON, collections, and compiler records | shared ownership across I/O and collections | shared ownership for input records and collections |

**In scope for the arc.**

- The eleven obligation areas in `docs/TOOL_LANGUAGE_PLAN.md:93-124`.
- A new library/probe module root and namespace for prerequisite prototypes
  and probes, preserving every gate-pinned old root.
- A bounded tier ladder from `talma_o6/frozen.clif` with one feature, probe,
  or decision per tier, gate plans, freeze artifacts, measurement obligations,
  and the closure record `talma_prereqs/ARC-CLOSURE.md`.

**Explicitly excluded from this arc.**

- Item 5 tool libraries themselves: floats, numeric parsing and formatting, the
  JSON parser and serializer, and regex or glob libraries.
- Item 6 performance primitives: T24 unroll depth, memchr or SIMD primitives,
  and threads.
- Phase 2 tools, their workloads, peer baselines, and comparison thresholds.
  Proxy `bdu` and `bjq` fixtures in this arc are not phase-2 tool benchmarks or
  performance claims for either tool.
- The phase 1 item 4 surface decision. The proposal does not choose surface
  syntax and does not change existing forms.
- Compiler self-modularization and region or bulk-lifetime arcs. This proposal
  records the compiler as a customer of the policy and names the separate arc;
  it changes no compiler source.
- Concurrency and threading. The existing single-threaded scratch and handles
  remain in their current ownership model.
- General-purpose features without a named tool requirement. P2, GADTs, HKT,
  typeclasses, associated types, effect rows, and refinement types remain
  parked or deferred under `docs/TOOL_LANGUAGE_PLAN.md:179-203`; WASM remains
  unscheduled.

---

## 3. Baseline inventory and pins

### 3.1 Baseline identity and environment

Measured in the repository root on the baseline commit:

| fact | command | observed result |
|---|---|---|
| baseline commit | `git rev-parse HEAD` | `55627d2ab9d960706e6f7e3d3ee26c2ddef1b511` |
| clean tree | `git status --short` | empty |
| frozen seed | `wc -c talma_o6/frozen.clif`; `sha256sum talma_o6/frozen.clif` | 1111902 bytes; `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| compiler source | `wc -l talma_o6/src/compiler.talma`; `wc -c talma_o6/src/compiler.talma`; `sha256sum talma_o6/src/compiler.talma` | 12208 lines; 629075 bytes; `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| compiler defn count | `grep -c '^(defn' talma_o6/src/compiler.talma` | 873 |
| compiler module forms | `grep -nE '^\((use\|export)([[:space:]]\|\()' talma_o6/src/compiler.talma` | no match (single-file compiler with no top-level `use`/`export`) |
| old stdlib root | `ls talma_stdlib/lib/std \| wc -l`; `ls talma_stdlib/lib/std` | 8 files: `args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma` |
| old collections root | `ls talma_collections/lib/std \| wc -l`; `ls talma_collections/lib/std` | 10 files: `array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma` |
| old platform tree | `find talma_platform -type f \| wc -l`; `find talma_platform -type f \| sort` | 14 files: `ARC-CLOSURE.md`, `ARC-PROPOSAL.md`, five `lib/std/plat/*.talma` modules, six target-root files, `probe/host_id.c` |
| host conditions | `uname -srm`; `nproc` | `Linux 7.3.8-378.current x86_64`; 32 |
| instruments on this host | `command -v valgrind perf heaptrack`; `valgrind --version`; `perf version` | `valgrind-3.28.1` at `/usr/bin/valgrind`; `perf version 7.3.9` at `/usr/bin/perf`; `heaptrack` absent |
| CI shape | `.github/workflows/ci.yml` | two jobs with 15-minute timeouts: `check` on `ubuntu-latest` runs Rust 1.99.1, assembler build, `bash assembler/check-step.sh`, `bash talma_o6/check-step.sh`; `platform-arm64` on `ubuntu-24.04-arm` runs Rust 1.99.1, assembler build, `bash assembler/check-step.sh`, `bash talma_o6/check-platform.sh` |
| current gate | `bash talma_o6/check-step.sh` | exit 0 in 151 s wall; final line `all checks passed (.clif size: 1111902 bytes)`; model corpus line `(s1-model) talma_strings/model/run.sh: exit 0, six PASS, three rule-drops caught` |

The benchmark records use a different host and toolchain
(`BENCHMARKS.md:11-37`): AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores,
Linux 7.3.8-378.current, Solus 4.9 Serenity, gcc 15.2.1 20260604, rustc
1.93.0, valgrind-3.25.0, perf 7.3.8. Measurement tiers record the host,
toolchain, and instrument versions at measurement time; the baseline identities
above are not performance results.

### 3.2 Pinned roots, exact module sets, and gate locations

The current gate pins the old roots by exact module list and sha256. The
observed pin locations in `talma_o6/check-step.sh` are:

- `talma_stdlib/lib/std/` exact list at `:5859-5861`; also checked as
  `C1OLDMOD` at `:5963-5965` and `O5D_OLDHASHES` at `:13061-13072`.
- `talma_collections/lib/std/` exact list at `:5956-5957`, repeated across
  C1-C7 and O1-O4; `O5D_COLHASHES` at `:13074-13087`.
- `talma_platform` file count 14 and tree entries at `:12009-12019`;
  `O5A_PLATHASHES` at `:12020-12039`.
- Current seed/source sizes and hashes at `:13007-13013`; pinned fixtures,
  assembler, driver, snapshots, and platform hashes at `:13015-13059`.
- README gate tokens at `:13118-13124`: `talma_o6/check-step.sh`,
  `talma_o6/frozen.clif`, and `linux-glibc-aarch64` are required in
  `README.md`; `BENCHMARKS.md`, `docs/PERFORMANCE_DISCIPLINE.md`, and the CI
  file are also token-checked.
- Old root exact assertions in `talma_o6/check-step.sh` include the M8 module
  set (`:5859-5861`), old stdlib hashes (`:5963-5967`), and collection module
  set assertions at `:5956-5957`, `:6279`, `:6579`, `:6679`, `:6968`,
  `:7052`, `:7344`, `:7416`, `:7727`, `:7800`, `:8208`, `:8358`, `:8719`,
  `:8844-8847`, and later O1-O4 repeats.

Measured old-root hashes at baseline:

```
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8  talma_stdlib/lib/std/args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d  talma_stdlib/lib/std/bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553  talma_stdlib/lib/std/dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b  talma_stdlib/lib/std/env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499  talma_stdlib/lib/std/io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667  talma_stdlib/lib/std/path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392  talma_stdlib/lib/std/stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7  talma_stdlib/lib/std/sys.talma
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c  talma_collections/lib/std/array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4  talma_collections/lib/std/buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3  talma_collections/lib/std/compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38  talma_collections/lib/std/error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b  talma_collections/lib/std/fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9  talma_collections/lib/std/map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7  talma_collections/lib/std/option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb  talma_collections/lib/std/result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e  talma_collections/lib/std/set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60  talma_collections/lib/std/sort.talma
e0fec004d4abbce27e73f13bc2cff4b0217fe710fa50293ef6f691d43468704d  talma_platform/ARC-CLOSURE.md
1a4717d1d30bae87a5e4489cfa1af7d38509fdc70938d55c5b9e3fff05550902  talma_platform/ARC-PROPOSAL.md
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d  talma_platform/lib/std/plat/dir.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7  talma_platform/lib/std/plat/env.talma
491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b  talma_platform/lib/std/plat/fallible.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6  talma_platform/lib/std/plat/io.talma
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52  talma_platform/lib/std/plat/stat.talma
68a8066cafe5fbe432d28f332c07ecd3cb88e99b650c6b2614f1bff03886cc94  talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c
38cad9a4da9be2f755f4ee87ec3f1b0ffb78f69b6686ade2a499ac8b08c52477  talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma
afe0e6b2cf3359081e221934a1eb7d7d39fb56d3d96dc29712c2c320894af67d  talma_platform/lib/targets/linux-glibc-aarch64/target-id
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6  talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3  talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5  talma_platform/lib/targets/linux-glibc-x86_64/target-id
9596570b94c1641ac29790ae108d0782dfa9e12e31844cf7ab3cba1465943a25  talma_platform/probe/host_id.c
```

Derived consequence: adding a file to `talma_stdlib/lib/std/`,
`talma_collections/lib/std/`, or `talma_platform`, or editing any pinned file,
changes inherited exact-list or hash assertions and requires a gate change
outside this arc. The new prerequisite module root and namespace must therefore
sit outside all three old roots. Falsifier: any inherited gate reports a
changed module set, file count, or hash when only new-root modules are added;
any pinned hash above differs from a fresh `sha256sum`; any new module name
collides with an existing `std/*` module name.

### 3.3 Existing public types, APIs, and mutability baseline

Measured by `grep -n '^(export\|^(data\|^(defn\|^(extern'` over the pinned
modules:

| module | public type(s) | exported operations and constructors | current mutability/ownership |
|---|---|---|---|
| `talma_collections/lib/std/array.talma` | `Array` with `MkArray (len i64) (cap i64) (data ptr)` | `arrNew`, `arrLen`, `arrCap`, `arrGet`, `arrSet`, `arrPush`, `arrFree` | exposed mutable i64 array; `ptr` backing is undropped under F3; explicit `arrFree`; bounds/capacity traps `exit 136` |
| `talma_collections/lib/std/buffer.talma` | `Buffer` with `MkBuffer (len i64) (cap i64) (data ptr)` | `bufNew`, `bufEmpty`, `bufLen`, `bufCap`, `bufByte`, `bufSetByte`, `bufPushByte`, `bufAppendBytes`, `bufAppendString`, `bufFromString`, `bufClear`, `bufToBytes`, `bufCopyRange`, `bufToString`, `bufFree` | exposed mutable byte buffer; explicit `bufFree`; growth policy; bounds/capacity traps `exit 136`; max length 4294967287 |
| `talma_collections/lib/std/map.talma` | `Map K V` with `MapEmpty`/`MapNode` | `mapLookup`, `mapInsert`, `mapRemove` | persistent ordered AVL; keys/values owned by data cells; automatic RC drop; comparator total-order contract |
| `talma_collections/lib/std/set.talma` | `Set K` with `SetEmpty`/`SetNode` | `setContains`, `setInsert`, `setRemove` | persistent ordered AVL; keys owned; automatic RC drop |
| `talma_collections/lib/std/option.talma` | `Option A` with `Some`/`None` | data export unit supplies constructors/accessors; constructors `some`/`none` | immutable ADT; automatic RC drop |
| `talma_collections/lib/std/result.talma` | `Result A E` with `Ok`/`Err` | data export unit; constructors `ok`/`err` | immutable ADT; automatic RC drop |
| `talma_collections/lib/std/error.talma` | `Error` with `IoError`, `InvalidArgument`, `EmbeddedNul`, `InvalidHandle`, `OutOfRange`, `InsufficientCapacity`, `InvalidUtf8`, `SizeLimit` | data export unit | immutable ADT; automatic RC drop |
| `talma_collections/lib/std/compare.talma` | none | `cmpI64`, `cmpBytes`, `cmpString` | pure functions; no allocation; comparator total-order contract |
| `talma_collections/lib/std/sort.talma` | none | `sortI64`, `sortBy` | in-place over `Array`; heap sort; caller comparator contract; no allocation |
| `talma_collections/lib/std/fallible.talma` | none (returns `Result`/`Option`/`Error`/`Stat`) | 21 wrappers: `argCountR` through `dirCloseR` | library wrappers over old sentinel functions; prechecks and errno mapping |
| `talma_stdlib/lib/std/args.talma` | none | `argCount`, `argInto` | sentinel status returns |
| `talma_stdlib/lib/std/bytes.talma` | none | `stringToBytes` | sentinel status returns; copies bytes |
| `talma_stdlib/lib/std/dir.talma` | none | `dirOpen`, `dirNextInto`, `dirClose` | i64 handle / packed `(len << 8) \| d_type`; sentinel statuses |
| `talma_stdlib/lib/std/env.talma` | none | `envGet`, `envGetInto` | libc-owned pointer lifetime or caller buffer |
| `talma_stdlib/lib/std/io.talma` | none | `fdStdin`, `fdStdout`, `fdStderr`, `readOnce`, `writeAll`, `openRead`, `openCreate`, `openAppend`, `closeFd` | i64 fd handles; caller-owned handles; sentinel statuses; zero-progress limit |
| `talma_stdlib/lib/std/path.talma` | none | `pathJoin`, `pathNormalize`, `pathBase`, `pathDir`, `pathToCString` | caller byte buffers; sentinel statuses |
| `talma_stdlib/lib/std/stat.talma` | `Stat` with `MkStat (status i64) (size i64) (mode i64) (blocks i64)` | `statPath`, `lstatPath`, `statIsDir`, `statIsReg`, `statIsLink` | four-field 48-byte data cell; one cell per call; `status`/fields; mode predicates |
| `talma_stdlib/lib/std/sys.talma` | none | `lastError`, errno/open/mode constants | host constants; no allocation |
| `talma_platform/lib/std/plat/{io,env,stat,dir,fallible}.talma` | `Stat` in `plat/stat.talma` | same portable names as old modules plus 21 wrappers | portable layer over `std/os`; one 48-byte `Stat` cell per call; single-threaded scratch in boundary |
| `talma_platform/lib/targets/{linux-glibc-x86_64,linux-glibc-aarch64}/std/os.talma` | none | 72 exports (constants, wrappers, layout accessors) | target descriptor; 14 libc externs; two private `bytes` scratch symbols (`osPathScratch`, `osStatScratch`) |

Measured `grep` commands also confirmed: `Array` and `Buffer` exports are the
only public mutable collection APIs; `Map`, `Set`, `Option`, `Result`, `Error`,
and `String`/`StringView` operations are pure or return new values; `Stat`
fields are exposed through the data export unit; handles are i64 values with
explicit close; static scratch remains internal to old/std platform modules and
single-threaded.

### 3.4 Views, failure conventions, compiler, T18, and benchmark baseline

- **String and view behavior (measured in the strings arc records).**
  `String` is an immutable primitive cell shape (b) with an inline byte
  payload: header plus `len` and bytes (`24 + len` bytes; `talma_s1` layout
  fixture printed `1 0 11 0 3 195 169 65`). Literal construction validates
  UTF-8 at compile time; `stringLen` and `stringByte` trap `exit 136` out of
  bounds. `StringView` is a 40-byte cell with owner pointer, byte pointer, and
  length; `stringSlice` and `viewSlice` check `off < 0`, `len < 0`,
  `off > owner_len`, `len > owner_len - off` in that order before
  `talmaIncRc` and allocation, and trap `exit 136` on violation. A view may
  split a UTF-8 scalar; `viewByte` returns masked byte `0..255` and traps
  `exit 136` out of range. A child view owns its own reference to the owner
  `String`; view drop decrements the view cell and releases the owner on the
  last reference. `viewDecodeAt` treats a view as an independent byte range;
  a view starting inside a scalar returns `-1` at index 0, and a truncated
  tail returns `-1`. No boundary-aware slice operation exists; boundary-aware
  slicing is deferred to a library over scalar iteration (`talma_s3/PROPOSAL.md`
  §6). View `type_tag` is 0 and unread; view reuse/transmute is excluded;
  inline `viewByte` remains deferred; view poison extent is fixed 40 bytes;
  `stringCopy` remains unchecked and its API reconciliation is carried.
  Noncharacters are accepted under RFC 3629; normalization and collation are
  not implemented.
- **Collection failure conventions (measured in item 3 closure).** Old
  `std/*` functions report `i64` sentinel/status values and `Stat.status`
  (`-1`, `-2`, `-3`, `-4`, `0`, packed entries). `std/fallible` provides 21
  parallel `Result`/`Option`/`Error` wrappers with a recorded precheck order
  and sentinel mapping; it does not replace old signatures. `Array`/`Buffer`
  bounds, capacity, allocation-limit, and value guards trap `exit 136`;
  `Map`/`Set` return `None` or an unchanged map for missing keys, and a
  comparator total-order violation is a caller contract error that can make
  lookup/replacement ambiguous without becoming memory-unsafe. Allocation
  failure is unchecked under the memory cap. JSON escape helpers return `-1`
  on lone surrogates; validator/decode predicates return 0/1 or `-1`; s4
  capacity guards trap `exit 136` and scalar validation returns 0.
- **Compiler structure facts (measured at baseline).** The compiler is one
  file, `talma_o6/src/compiler.talma` (12208 lines, 873 `defn` forms), with no
  top-level `use`/`export`. Its internal data forms include `Token` (:552),
  `Surface` (:562), `Term` (:605), `FnSig` (:641), `FnEntry` (:644),
  `DataEntry` (:647), `DefnEntry` (:692), `Program` (:700), `Type` (:730),
  `CoreType` (:743), and `CallConv` (:765). It declares libc externs at
  :164-176 and internal mutable buffer helpers from `bufNew` (:904) through
  `bufPushDecGo` (:978). Compiler self-modularization is a separate arc
  (`docs/TOOL_LANGUAGE_PLAN.md:152-160`); this proposal changes no compiler
  source.
- **T18 reuse findings (measured in `talma_c3`, `talma_tier18`, and item 3
  closure).** T18 fires on recursive same-variant reconstruction:
  `talma_tier18/test/reuse/reuse_fires_clean.talma` emits 2 `store.i64` in
  `mapId` and exits 7; `talma_tier18/FREEZE_READINESS.md` records measured
  allocation reductions (`mapInc` 102000 to 51000, `mapT` 254000 to 127000,
  `reconstruct_churn_partial` 102000 to 51000, flat heap). T18 does not fire
  on the single-variant nonrecursive `Array`/`Buffer` cells: `arrRebuild` and
  `bufRebuild` emit 0 `store.i64`, retain the constructor call, and emit
  `talmaIncRc` on the parameter; the recorded mechanism is the A4 tag-read
  `(loadI32 (isub (tVar g) 4))` being rejected by
  `paramEscapesFix`/`isImmediateTagExpr`, which makes `calleeParamEscapes` 1
  and `defnConsumeTransfers` rejects the transfer. `talma_tier18` carries
  deferred items: dynamic-`dropru` fallback, site-1 over-inc, cross-size-class
  reuse, and the polymorphic/GADT re-probe. Reuse is not claimed for
  collection/fallible/platform cells.
- **Benchmark and proxy baseline.** `BENCHMARKS.md` holds the legacy
  five-workload matrix (`talma_tier23/BENCHMARK_MATRIX.md`) and strings
  benchmark rows (`talma_benchmarks/strings/RESULTS.md`,
  `talma_s1`-`talma_s4/RESULTS.md`). The existing run protocol
  (`talma_benchmarks/strings/run.sh`) checks a quiet machine (no process above
  5% CPU at start), times best-of-9 with `python3 time.perf_counter`, reports
  minimum, median, and population variance, caps runs at 32 GB vmem and 60 s
  per process (4 GB for compiles), checks output equality with `cmp`, records
  peak RSS, interposer counts, `perf stat`/`perf record`, and Valgrind when
  present. No `bdu` or `bjq` proxy workload, no map/set alternative
  measurement, and no `talma_prereqs` benchmark exist at baseline. Instrument
  limits from the arcs carried here: the malloc/free interposer counts libc
  calls and cannot attribute a missing free to a field; Valgrind memcheck
  cannot see RC imbalance that nets to zero and does not cover raw backing
  stores through Talma poison; poison/dec-below-zero traps do not cover raw
  libc backing stores; `perf` sample windows miss shorter phases;
  `heaptrack` is absent on this host; Valgrind memcheck/callgrind is available
  through `valgrind`; the fixed point measures self-hosting correctness only.

### 3.5 Records and line ranges inspected

- `docs/TOOL_LANGUAGE_PLAN.md:93-124` (prerequisites), `:126-132` (items 5 and
  6), `:134-177` (cross-cutting arcs), `:179-203` (scope decisions),
  `:205-230` (working principles), `:232-258` (phase 2), `:294-311` (open
  items).
- `docs/PERFORMANCE_DISCIPLINE.md:1-148` in full.
- `talma_o6/check-step.sh:5859-5861`, `:5956-5967`, `:11950-11951`,
  `:12009-12039`, `:13007-13087`, `:13109-13124`, `:13369`.
- `talma_collections/ARC-PROPOSAL.md` §§1-8; `talma_collections/ARC-CLOSURE.md`
  §§Delivered tiers-Findings disposition.
- `talma_strings/ARC-PROPOSAL.md` §§1-11; `talma_strings/ARC-CLOSURE.md`
  §§Delivered tiers-`bufPushDec` reproducer; `talma_s2/PROPOSAL.md` §§4-11;
  `talma_s3/PROPOSAL.md` §6 and open items; `talma_s4/PROPOSAL.md` open items.
- `talma_stdlib/ARC-CLOSURE.md` §§Delivered tiers-Findings disposition;
  `talma_stdlib/ARC-PROPOSAL.md` findings and open items; `talma_platform/ARC-PROPOSAL.md`
  §§3.7-3.11; `talma_platform/ARC-CLOSURE.md` in full;
  `talma_o6/PROPOSAL.md`, `talma_o6/FREEZE_READINESS.md`.
- `talma_c3/PROPOSAL.md` §§7-8; `talma_c3/FREEZE_READINESS.md` T18 non-fire
  section; `talma_tier18/FREEZE_READINESS.md` in full.
- `BENCHMARKS.md` in full; `talma_benchmarks/strings/README.md` and `run.sh`;
  `talma_tier23/BENCHMARK_MATRIX.md` reference row; `archive/README.md` in
  full.
- `talma_o6/src/compiler.talma` data/extern/defn inventory at the lines named
  in §3.4; `talma_collections/lib/std/*.talma`,
  `talma_stdlib/lib/std/*.talma`, `talma_platform/lib/std/plat/*.talma`, and
  `talma_platform/lib/targets/*/std/os.talma` exports and data forms.

No scratch probe under `/tmp` was run for this proposal. All baseline facts
above come from read-only inspection commands and the recorded gate run.

---

## 4. Structure and mutability policy draft

### 4.1 Policy

This is a draft policy; it is not claimed settled by this proposal. The arc
freezes it in `talma_r1`.

- Public collections are immutable by default. A public operation returns a
  new value or a value in `Option`/`Result`; it does not mutate a value the
  caller can still observe through another binding.
- Internal transients that never escape are allowed behind module boundaries.
  An internal mutable buffer or builder must not be returned, stored in a
  public value field, or exposed through a public accessor.
- Exposed mutable types are named and their mutability is frozen explicitly in
  the structure registry. Each row names the public type, its module, its
  mutating operations, its resource-release rule, and its compatibility rule.
- Persistent APIs and linear or transient mutable builders sit behind module
  boundaries. A transient builder that cannot be expressed as a pure public
  value is private to its module; its caller receives a new immutable value or
  an explicit ownership handle.
- The arc does not assume lifetimes or type-level linearity will solve reuse
  or alias safety soon. Ownership and alias safety must be stated by the
  module contract and checked with runtime instruments before any compiler
  type-level feature is proposed.
- One ownership model is single-sourced across the compiler and libraries.
  A library cell, a compiler internal structure, and an extern boundary handle
  follow the same rules for who incs, who drops, who frees backing storage, and
  who owns raw pointers.
- The compiler is a customer of the same policy. Its internal buffers,
  surface/term/program data, and drop/reuse behavior are covered by the policy
  inventory; compiler self-modularization and region or bulk-lifetime ideas
  are separate bounded arcs and are not folded into this arc.

Falsifier for the policy draft: a new public type or operation that mutates a
shared value without a registry row and frozen mutability rule; a public
operation exposing an internal transient builder or raw backing pointer; or a
compiler/library pair with contradictory inc/drop/free responsibilities in a
measured probe.

### 4.2 Classification of existing types

| type or handle | category | mutability classification | current ownership and release |
|---|---|---|---|
| `Array` | public collection | exposed mutable type; mutability frozen explicitly in the registry | caller-owned handle; `arrSet` returns the same handle; `arrPush` returns a new cell; backing pointer is private and released by explicit `arrFree`; `i64` elements only; bounds/capacity traps |
| `Buffer` | public collection | exposed mutable type; mutability frozen explicitly in the registry | same single-owner explicit `bufFree` model; arbitrary bytes; capacity limit; UTF-8 validation only at `bufToString` |
| `Map K V` | public collection | immutable persistent value | ADT nodes with automatic RC drop of keys, values, and shared subtrees; caller comparator |
| `Set K` | public collection | immutable persistent value | ADT nodes with automatic RC drop of keys and shared subtrees; caller comparator |
| `String` | primitive value | immutable | compiler cell drop; owner reference count shared with views |
| `StringView` | primitive value | immutable borrowed view | view cell owns one reference to the owner `String`; drop releases view then owner on last reference |
| `Option A` | error-path ADT | immutable | automatic RC drop |
| `Result A E` | error-path ADT | immutable | automatic RC drop |
| `Error` | error-path ADT | immutable | automatic RC drop |
| `Stat` | metadata ADT | immutable data cell returned by a call | ordinary data drop; one 48-byte cell per stat call; explicit fields, no mutators |
| fd/dir handles (`i64`) | boundary handle | not a mutable type; caller-owned handle value | explicit close; invalid handle sentinels; closed-handle double-close is documented UB |
| raw `ptr` fields and externs | boundary | unowned under F3 drop rule | library backing stores released by explicit free; raw pointers never exposed by collection APIs |
| compiler internal structures (`Token`, `Surface`, `Term`, `Program`, `Type`, etc.) and `buf*` helpers | compiler internals | internal mutable helpers behind compiler file boundary | compiler-local inc/drop/free rules; no public library exposure; self-modularization is a separate arc |
| static scratch `bytes` in old/std platform modules | module-private mutable storage | internal single-threaded scratch | not exposed; item 6 threads must revisit or replace with caller buffers |

### 4.3 Compatibility and migration constraints for `Buffer` and `Array`

`Buffer` and `Array` are currently exposed mutable APIs in
`talma_collections/lib/std/`, which is a gate-pinned root with exact module
list and hashes. Their names, constructors/accessors, signatures, traps,
explicit-free rules, and limits cannot change inside this arc without breaking
inherited gates and fixtures. New owned-element containers or transient
builders therefore go under the new prerequisite root and namespace, not by
editing `buffer.talma` or `array.talma`. Any migration of the public
`Buffer`/`Array` API is a later bounded tier with its own proposal, a named
tool need, a gate update plan, and before-failing/fire-on-fault arms for both
old and new behavior. Falsifier: any diff to the pinned collection modules in
this arc; any new prerequisite module importing or re-exporting a changed
`Array`/`Buffer` signature; any migration lacking old-root hash preservation
or a before-failing test against the current API.

### 4.4 Admission of a future public mutable type

A future public mutable type is admitted only with all of the following:
a registry row before implementation, a module boundary and namespace that
does not collide with pinned roots, an explicit frozen mutability rule naming
its mutating operations, an ownership/release rule including aliases and
backing storage, instrument obligations under
`docs/PERFORMANCE_DISCIPLINE.md`, and a named tool requirement from `bdu`,
`bjq`, `bfd`, `bgrep`, or a prerequisite decision. An internal transient that
never escapes stays private and needs no public mutability row, but its module
record states why it cannot escape. Falsifier: a public mutable type lands
without a registry row, or a row omits its mutating operations, release rule,
or compatibility rule.

---

## 5. Structure registry draft

### 5.1 Registry contract

Every public structure or probe prototype gets one row with role, name
contract, algorithm verdict, evidence, and replacement trigger. The name
contract covers: the public type name and type parameters; constructor,
variant, accessor, and operation names; the module path and namespace root;
public mutability classification; and compatibility rules for additive versus
replacement changes. Name collisions with existing `std/*` modules are
compile errors and require a new row. An additive operation extends the name
contract and is recorded in the same row; a changed type shape, name, module
boundary, mutability, or algorithm requires a new verdict or replacement
record. Every row is provisional until its evidence is measured or its
decision is recorded with a falsifier. No row is claimed settled by this
proposal.

### 5.2 Registry rows

| structure | role | name contract | algorithm verdict | evidence | replacement trigger |
|---|---|---|---|---|---|
| `Array` | growable `i64` sequence for keys, indices, and sort input | module `talma_collections/lib/std/array.talma`; type `Array`; constructor/accessor names from data export unit; operations `arrNew`, `arrLen`, `arrCap`, `arrGet`, `arrSet`, `arrPush`, `arrFree`; public mutability exposed mutable, explicit free | provisional: O(1) indexed access, amortized O(1) push, bounds/capacity traps 136; no element drop; T18 reuse non-fire on current declaration | `(measured)` c3 fixtures and derived complexity in `talma_c3/FREEZE_READINESS.md`; `(measured)` T18 non-fire in `talma_c3/FREEZE_READINESS.md`; `(derived)` element ownership pending `talma_r3` | measured workload needs drop-tracked elements, zero-copy slices, or an owned-element container, or T18 reuse becomes required and the compiler/reuse trigger fires; owner `talma_r3`/`talma_r8`/compiler-reuse tier |
| `Buffer` | growable arbitrary-byte storage for paths and output | module `talma_collections/lib/std/buffer.talma`; type `Buffer`; data-unit constructor/accessors; operations `bufNew` through `bufFree`; exposed mutable, explicit `bufFree` | provisional: amortized O(1) append, O(n) copy/validate for conversions, traps 136, max length 4294967287; T18 reuse non-fire | `(measured)` c2 fixtures, layout and allocation records; `(derived)` complexity in `talma_collections/ARC-PROPOSAL.md` §3.3 | measured workload needs owned elements, zero-copy view, or capacity above 4294967287; owner `talma_r3`/`talma_r6`/later library tier |
| `Map K V` | persistent ordered key/value map for `bjq` objects and `bdu` aggregation | module `talma_collections/lib/std/map.talma`; type `Map`; variants `MapEmpty`/`MapNode`; constructors/accessors `mapEmpty`/`mapNode`/`mapNode*`; operations `mapLookup`, `mapInsert`, `mapRemove`; immutable | pending: current AVL shape provisional until proxy `bdu`/`bjq` measurement compares AVL, B-tree, and CHAMP under `talma_r5` | `(measured)` c5 AVL correctness/allocation and `talma_c5/FREEZE_READINESS.md`; `(derived)` O(log n) AVL bound; measurement design §6; `(hypothesis)` B-tree/CHAMP wins on a measured workload/key distribution | measured proxy workload or key distribution where another shape beats the chosen shape under the recorded protocol; T18 reuse result or allocation count changes the verdict; owner `talma_r5` |
| `Set K` | persistent membership set for `bdu` hard-link dedup and schema fields | module `talma_collections/lib/std/set.talma`; type `Set`; variants `SetEmpty`/`SetNode`; constructors/accessors `setEmpty`/`setNode`/`setNode*`; operations `setContains`, `setInsert`, `setRemove`; immutable | pending: current AVL shape provisional until `talma_r5` comparison; `bdu` hard-link dedup applies only if the named workload counts hard links once | `(measured)` c6 AVL fixtures; `(derived)` O(log n) bound; `(hypothesis)` CHAMP/B-tree wins under measured set membership/update mix | same replacement trigger as `Map`; named `bdu` workload excluding hard-link counting removes that requirement but not the registry row; owner `talma_r5` |
| `String` | immutable UTF-8 byte string | primitive type `String`; builtins `stringLen`, `stringByte`, `stringSlice`, `stringCopy`, `stringCopyValid`, `stringValid`, `bytesValid`, `utf8DecodeAt`, `utf8ScalarLen`, `utf8Encode`, `formatInt`, `formatScalar`; immutable | provisional: shape (b) inline bytes, 24+len cell, compile-time literal validation, runtime traps 136; no boundary-aware slice; `stringCopy` API reconciliation pending | `(measured)` s1-s4 fixtures and layout records; `(derived)` O(1) len, O(1) byte check + trap, O(n) copy/validate | measured workload requires a different representation, boundary-aware slice contract, or `stringCopy` reconciliation; owner `talma_r6`/boundary API tier |
| `StringView` | immutable borrowed byte range over a `String` owner | primitive type `StringView`; builtins `stringSlice`, `viewSlice`, `viewLen`, `viewByte`; immutable view cell | provisional: 40-byte cell, no copy, owner RC reference, byte-range slices may split UTF-8 scalar, traps 136; boundary-aware ops absent; reuse/transmute excluded | `(measured)` s2-s4 view fixtures and layout; `(deferred)` boundary-aware views in `talma_strings/ARC-CLOSURE.md` and `talma_s3/PROPOSAL.md` §6 | `talma_r6` decides boundary-aware view and partial/deep view contract; a later workload needs field/type_tag use or reuse; owner `talma_r6`/reuse tier |
| `Option A` | optional value and missing-key result | module `talma_collections/lib/std/option.talma`; type `Option`; variants `Some`/`None`; constructors `some`/`none`; immutable | current shape accepted for collection/failure channels; no algorithm cost beyond cell allocation | `(measured)` c1 layout and drop fixtures; `(derived)` 16/24-byte cells; failure-channel decision pending `talma_r4` | `talma_r4` selects a different accessor/error convention or a measured failure path requires a non-allocating carrier; owner `talma_r4` |
| `Result A E` | fallible return value for collection and boundary operations | module `talma_collections/lib/std/result.talma`; type `Result`; variants `Ok`/`Err`; constructors `ok`/`err`; immutable | current shape accepted for wrappers; collection failure channel pending `talma_r4` | `(measured)` c1/c7 wrapper fixtures; `(derived)` 24-byte `Ok`/`Err` cells | `talma_r4` changes collection failure channel or error variants; owner `talma_r4` |
| `Error` | structured failure kind | module `talma_collections/lib/std/error.talma`; type `Error`; variants `IoError`, `InvalidArgument`, `EmbeddedNul`, `InvalidHandle`, `OutOfRange`, `InsufficientCapacity`, `InvalidUtf8`, `SizeLimit`; immutable | current variants cover old sentinel mapping; JSON/float/collection variants pending | `(measured)` c7 mapping matrix; `(derived)` nullary 16-byte and `IoError` 24-byte cells | `talma_r4` or item 5 needs additional error variants; owner `talma_r4`/item 5 |
| `Stat` | file metadata result cell | module `talma_stdlib/lib/std/stat.talma` and `talma_platform/lib/std/plat/stat.talma`; type `Stat`; `MkStat` fields; operations `statPath`, `lstatPath`, `statIsDir`, `statIsReg`, `statIsLink`; immutable data cell | provisional: four fields, 48-byte cell per call; one allocation per stat call; no non-allocating carrier | `(measured)` m6/o3/c7 fixtures, MFL counts and `Stat` drop; `(derived)` 48-byte cell | measured phase-2 `bdu` workload where per-stat allocation blocks comparison, or item 6 decides a non-allocating carrier; owner phase-2 `bdu`/item 6 |
| map/set B-tree prototype | planned `bdu`/`bjq` alternative shape | planned new root `talma_prereqs/lib/std/pre/`; module names to be fixed in `talma_r5/PROPOSAL.md`; no collision with `std/map`/`std/set`; prototype API mirrors build/lookup/update/delete/iterate/aggregate | pending measurement; derived O(log_B n) height with node-copy cost O(B) per node | `(derived)` in §6.3; `(hypothesis)` wins on clustered/shared-prefix keys or ordered iteration; measurement protocol §6.2 | measurement at three or more sizes shows no advantage or a bound violation; row retires to evidence record; owner `talma_r5` |
| map/set CHAMP prototype | planned `bdu`/`bjq` alternative hash-trie shape | planned new root `talma_prereqs/lib/std/pre/`; prototype module names fixed in `talma_r5/PROPOSAL.md`; hash contract, collision rule, and occupancy policy recorded before timing | pending measurement; derived expected O(1) lookup/update and O(log_32 n) trie depth under the chosen hash contract | `(derived)` in §6.3; `(hypothesis)` wins on random/short string keys or duplicate-heavy updates; measurement protocol §6.2 | adversarial hash/collision distribution or ordered-iteration requirement removes the advantage; row retires to evidence record; owner `talma_r5` |
| JSON/object key storage (provisional item 5 consumer) | `bjq` object member map and schema key set | no public name is selected by this proposal; item 5 owns JSON types and names; registry row is provisional and must be added before item 5 implementation | pending: depends on `talma_r5` map/set verdict, `talma_r4` failure channel, and `talma_r8` owned-storage probe; no JSON parser or serializer implemented here | `(hypothesis)` string keys with shared prefixes and duplicate updates stress ordered vs hash shapes; evidence to be recorded in `talma_r5`/`talma_r8` | item 5 concrete JSON object model or `bjq` proxy measurement changes the chosen key storage; owner item 5 with prereq records |
| `bdu` entry/hard-link key structures (provisional) | directory entry records, size/path ordering keys, `(device, inode)` membership only if hard links counted once | no new public name selected by this proposal; uses existing `Array`, `Buffer`, `Map`, `Set`, `String` and prototypes in `talma_r5`; hard-link key representation fixed in `talma_r5` proposal | pending: ordered aggregation and membership; hard-link dedup only under named workload statement | `(derived)` from item 3 `bdu` readiness and platform contract; `(hypothesis)` key distribution from proxy fixture §6.1 | named phase-2 `bdu` workload excludes or requires hard-link counting, or `talma_r5` measurement changes key shape; owner `talma_r5`/phase 2 `bdu` |

---

## 6. Measured map/set alternatives and T18 reuse re-probe

### 6.1 Proxy workload shapes

The measurement compares the current AVL `std/map`/`std/set` against B-tree
and CHAMP prototype shapes under deterministic proxy workloads shaped by
`bdu` and `bjq`. The proxy fixtures are new files under the new prerequisite
root and tier test directory; no probe binary is committed. The actual
comparison runs in `talma_r5`; this proposal records the required design and
no exploratory baseline.

| proxy workload | key and value shape | key distributions | operation mix | input sizes |
|---|---|---|---|---|
| `bdu_entry_map` | `String` path-like ASCII key (`dirNNNN/fileNNNNNN`, lengths 8-64 bytes) and `i64` size value | random paths; shared-prefix sorted paths; reverse-sorted paths | build `N` inserts; lookup all `N` keys; update `N/10` keys; delete `N/10` keys; ordered iterate and aggregate size sum; canonical output check | `N = 1024, 16384, 262144` |
| `bdu_hardlink_set` | pair key `(dev i64, ino i64)` represented by a two-field data key or a fixed byte encoding chosen before measurement; set membership only | sequential pairs; random pairs; duplicate-heavy pairs with 25% repeated references | build set from `N` generated pairs; contains all `N`; delete `N/10`; iterate count and aggregate | `N = 1024, 16384, 262144` |
| `bjq_object_map` | `String` JSON member name key (ASCII and UTF-8 scalar ranges) and `i64` tagged value payload; no JSON parser or serializer is used | short unique names; prefix-shared names (`field000001` style); long names up to 1024 bytes; duplicate-heavy update names | build object `N` inserts; lookup all `N`; update `N/10` values; delete `N/10`; iterate canonical sorted key/value sequence and aggregate | `N = 512, 8192, 131072` |
| `bjq_schema_set` | `String` schema field names | short unique; prefix-shared; duplicate-heavy | build `N` inserts; contains all `N`; delete `N/10`; iterate count and sorted key list | `N = 512, 8192, 131072` |

For each ordered shape (AVL and B-tree), ordered iteration output is compared
directly against the canonical key order. For the CHAMP shape, iteration order
is unspecified; the fixture computes a canonical sorted key/value sequence with
a common comparator after iteration, and records the CHAMP iteration-only cost
separately from the canonicalization sort cost. Output equality is checked
before timing for every shape, including aggregate sums and surviving
key/value sequences. The fixture generator, seed, key bytes, and operation
order are recorded in `talma_r5/RESULTS.md`; key generation is deterministic
and independent of shape.

The proxy workloads are not phase-2 tool benchmarks and make no performance
claim about `bdu` or `bjq`. They isolate map/set shape behavior on key
distributions and operation mixes named by the prerequisite obligation.

### 6.2 Measurement protocol and conditions

`talma_r5` follows `docs/PERFORMANCE_DISCIPLINE.md`:

- **Baseline and controls.** AVL is the baseline (`std/map`/`std/set`
  compiled from the pinned collection root). B-tree and CHAMP prototypes are
  compiled from the new prerequisite root with the same seed, flags, input
  data, operation order, and output canonicalization. A no-op or identity
  control fixture records the process/instrument floor; a second run of the
  baseline at the largest size checks variance. If the CHAMP prototype needs
  a hash function, the tier proposal fixes the hash contract, collision rule,
  and occupancy policy before timing and records them with the results;
  without that contract the comparison is invalid and `talma_r5` stops.
- **Output equality.** Each fixture prints a deterministic canonical output
  (for example key/value sequence and aggregate checksum); the tier compares
  it byte-for-byte across AVL, B-tree, CHAMP, and the baseline control before
  any timing. A mismatch is a correctness failure, not a performance result.
- **Quiet machine.** The tier checks for no process above 5% CPU at start and
  records the check, load, and machine conditions. Timing on a busy machine is
  not recorded.
- **Caps and N.** Runs use a 32 GB vmem cap (`RLIMIT_AS`) and 60 s per-process
  cap per run; compiles use the 4 GB vmem cap. Best-of-N uses `N = 9` with
  `N` recorded. Report minimum, median, and population variance (or the exact
  variance definition), not a single run.
- **Scaling.** Every workload runs at all three listed sizes; report each
  size. Two points are insufficient for a scaling claim.
- **Flags and host.** Record the exact seed path, seed size and sha256,
  compiler/assembler/driver commands, `TALMA_ASM_OPT_LEVEL` value (default
  `speed`), linker `cc` flags, `TALMA_COMPILER` if used, machine model, kernel,
  distribution, core count, compiler versions, and quiet-machine check. Use
  an optimized build; a debug or unoptimized build is not recorded as a
  performance result.
- **Instruments and limits.** Use `perf stat`/`perf record` for cycles, cache
  and branch behavior where available; Valgrind memcheck for invalid
  accesses/leaks; callgrind for instruction counts or the heap interposer for
  allocation counts; the existing poison, dec-below-zero, and header-guard
  instruments for RC behavior. Record availability and refusal messages
  (`perf record` host limit, Valgrind host condition, absent `heaptrack`).
  State the limits: the interposer counts libc `malloc`/`free` and cannot
  attribute a missing free to a field; memcheck cannot see RC imbalance that
  nets to zero; poison does not cover raw libc backing stores; perf samples
  miss shorter phases; the fixed point measures correctness only. A missing
  leak in memcheck does not clear an RC imbalance the interposer sees.

### 6.3 Derived complexity premises and falsifiers

These are derived bounds, not measured results. Each names premises, the step
that derives the bound, and a falsifier.

| shape | derived time and space premises | step | falsifier |
|---|---|---|---|
| AVL (`std/map`/`std/set`) | balanced tree height `h <= 1.44 log2(n+1)`; comparison cost depends on key comparator; persistent insert/remove path-copies `O(h)` nodes of 56 bytes (`MapNode`) or 48 bytes (`SetNode`); lookup allocates only the returned `Option`; drop of unique tree is `O(n)` | height bound from AVL rotations; path copy follows the search path; node size from A4 layout | measured operation count or height grows faster than `log n`; rotation fixture loses balance; allocation count differs from `O(log n)` per update; String key or subtree leaks under interposer/memcheck |
| B-tree prototype | fixed node capacity `B` chosen in `talma_r5/PROPOSAL.md`; height `O(log_B n)`; insertion/deletion copies `O(B)` slots per node on a path; entry storage includes owned keys/values under `talma_r3` contract; ordered iteration is `O(n)` | each level holds up to `B` keys and `B+1` children, so depth grows as `log_B n`; node copy cost is bounded by `B`; ordered traversal visits each entry once | node height exceeds derived bound on a fixture; measured operation count grows faster than `B log_B n`; owned key/value drop leaks or double-frees under interposer/poison/Valgrind; ordered iteration output differs from AVL |
| CHAMP prototype | hash contract fixed before timing; expected lookup/update/delete `O(1)` under the recorded hash distribution; trie depth bounded by hash width (for example 64-bit hash with 5-bit chunks gives at most `ceil(64/5)` levels), collision node cost `O(k)` for a bucket of `k` keys; memory `O(n)`; unordered iteration is `O(n)` | trie path consumes chunks of hash bits; each node is indexed by chunk; collision bucket handles equal hash prefix | adversarial or duplicate hash distribution produces measured superlinear operation growth; collision bucket or trie depth exceeds recorded bound; canonical output after common sort differs; hash contract is missing or changed without a new verdict |
| T18 reuse re-probe | candidate functions must meet the recorded T18 eligibility conditions (`defnConsumeTransfers`, `calleeParamEscapes`, `gateBHolds`); reuse rewrites same-variant constructor reconstruction into in-place `store.i64` and suppresses caller drop of consumed binding | static eligibility in compiler; emitted CLIF store/constructor counts; heap interposer allocation counts; UAF instruments | candidate emits no reuse where eligibility conditions hold; a reused shape shows a retained allocation, leak, double-free, or UAF under interposer/poison/Valgrind; a non-eligible shape is transmuted |

### 6.4 T18 reuse re-probe

`talma_r5` runs a T18 reuse re-probe on the chosen map/set shapes and the
prototype shapes. The probe records:

- Static reuse verdict: compile each candidate fixture through the unchanged
  `talma_o6/frozen.clif`-derived seed, inspect the emitted CLIF for the
  candidate function, and record `store.i64` counts, retained constructor
  calls, and `talmaIncRc`/drop calls. The recursive control
  `talma_tier18/test/reuse/reuse_fires_clean.talma` is measured in the same
  run and must emit its known 2 `store.i64` in `mapId` and exit 7; a control
  failure invalidates the probe.
- Allocation evidence: run the fixture under the existing malloc/free
  interposer (`MFL` malloc/free/live counts), recording `LIVE == 0` and
  allocation counts per size. Runtime instruments, not source hand-tests or
  hand-built CLIF, are the evidence for ownership/RC claims.
- Soundness evidence: run alias/shared controls and the chosen shapes under
  poison, dec-below-zero, and Valgrind memcheck where available; record
  instrument limits. A reuse claim is not made without a fired allocation
  change and a clean soundness run.
- Non-fire or deferred disposition: if reuse does not fire on a chosen shape,
  record the emitted evidence and the mechanism trace, name the owner
  (compiler/reuse tier) and trigger in the findings disposition, and make no
  reuse claim for that shape. Existing `Array`/`Buffer` non-fire and
  `talma_tier18` deferred items (dynamic-`dropru`, site-1 over-inc,
  cross-size-class, polymorphic/GADT re-probe) remain carried.

### 6.5 Verdict record and replacement trigger

`talma_r5` records a verdict in `talma_r5/RESULTS.md` and
`talma_r5/FREEZE_READINESS.md`: chosen shape per map/set role, key
distributions and operation mixes where each shape wins or loses, recorded
commands, conditions, caps, N, min/median/variance, output equality, and
instrument limits. The default replacement trigger is a later measurement
under this protocol on a named tool workload at three or more sizes in which
the chosen shape fails its derived bound, or is slower by more than a
pre-stated margin recorded before the `talma_r5` timing run (initial candidate
margin: 10% median on the full operation mix at the largest recorded size with
output equality), or the T18 reuse/allocation outcome changes the recorded
cost model. Any replacement requires a new verdict with evidence and a
falsifier; a proxy result alone does not create a phase-2 tool performance
claim.

---

## 7. Decisions to settle in later increments

Each decision below names the tool requirement, options, evidence that
settles it, falsifier, and the tier that owns it. `talma_r1` through
`talma_r4` must settle before the `talma_r5` measurement because the
measurement needs a frozen policy/registry, a comparator/key contract, an
owned-element storage contract for String keys/values and prototype nodes,
and a collection failure convention for missing-key and trap behavior. `talma_r6`
through `talma_r8` settle in later prerequisite tiers. `talma_r9` is the
bounded compiler tier when a selected option requires a compiler change. No
decision is claimed settled by this proposal.

### Owned and drop-tracked element storage

- **Named tool requirement:** `bjq` JSON objects/arrays carry owned strings and
  values; `bdu` entry records carry path strings and `Stat`-like metadata;
  `bfd` path/error records and `bgrep` match records consume the same storage
  if their fixtures use owned elements.
- **Options:** (a) keep raw `i64`/byte `Array`/`Buffer` backing storage with
  explicit free and no element drop, and represent owned-element containers as
  ordinary ADT nodes or wrapper cells with automatic RC drop behind module
  boundaries; (b) add drop-tracked raw backing storage through a compiler
  ownership/drop mechanism, with a new public type and a migration plan for
  pinned `Array`/`Buffer`; (c) use explicit-release linear/transient builders
  that never escape and are converted to immutable values at the boundary.
- **Evidence that settles it:** `talma_r3` probes of owned `String`/ADT keys
  and values in node containers versus raw backing storage, alias/move/drop
  fixtures, interposer `MALLOC`/`FREE`/`LIVE == 0`, poison/dec-below-zero,
  Valgrind, and the existing `talma_c3` non-fire and c1/c2 drop-placement
  findings. The record states which option the probes support and whether a
  compiler change is required.
- **Falsifier:** a probe leaks, double-frees, drops a live alias, or loses a
  key/value under the runtime instruments; a raw-backing option cannot be
  implemented without an unbounded compiler change or changing a pinned root;
  or a node/wrapper option fails the named `bjq`/`bdu` fixture's output and
  allocation bounds.
- **Tier:** `talma_r3`; compiler option (b) triggers `talma_r9` with the named
  tool requirement.

### Collection failure channel

- **Named tool requirement:** `bjq` reports malformed JSON, schema mismatch,
  capacity and boundary failures; `bdu` reports unreadable entries and stat
  errors; `bfd` and `bgrep` consume the same channel for I/O, path, and input
  boundary failures.
- **Options:** (a) retain trapping accessors (`exit 136`) for bounds and
  capacity and add recoverable `Option`/`Result` accessors or wrappers where
  recovery matters; (b) switch collection accessors wholesale to
  `Result`/`Option`; (c) add error variants and precondition checks that map
  sentinels into `Error` at the boundary. Consider `std/option`,
  `std/result`, `std/error`, and `std/fallible` compatibility and old
  sentinel-to-error mapping.
- **Evidence that settles it:** `talma_r4` probe matrix over existing
  collection operations and boundary wrappers, positive and failure arms,
  sentinel-to-error mapping, precondition order, and bounded/no-partial-write
  behavior; derived cell allocation and no-change compatibility with pinned
  `std/option`, `std/result`, `std/error`, `std/fallible`.
- **Falsifier:** a wrapper loses a sentinel distinction or changes an existing
  pinned old signature; a trap returns a recoverable value without an error
  channel; a recoverable operation allocates or reports failure outside the
  recorded contract; or an existing `std/fallible` mapping fixture fails.
- **Tier:** `talma_r4`.

### `StringView`, slice, and boundary-aware view semantics

- **Named tool requirement:** `bjq` needs UTF-8 scalar and escape boundaries
  for JSON strings; `bdu`/`bfd` need path/name byte ranges; `bgrep` needs
  read/search byte views and deep input boundaries.
- **Options:** (a) keep s2 `stringSlice`/`viewSlice` byte-range behavior and
  add boundary-aware helpers over `viewDecodeAt`/`viewValid`; (b) add a
  boundary-aware slice operation or representation change; (c) add a deep or
  partial view representation with explicit owner/offset/length fields and
  copy-versus-view rules. Borrowed view lifetime and alias rules must state
  how owner RC is held, how overlapping views behave, and why no write path
  can invalidate a view; copy operations (`bufCopyRange`, `stringCopy`)
  remain distinct from views.
- **Evidence that settles it:** `talma_r6` fixtures for empty/end/inside/
  multibyte-split slices, `viewDecodeAt` continuation and truncated tails,
  nested `viewSlice`, overlapping views, owner drop orders, deep/partial view
  construction, interposer/Valgrind/poison checks, and inherited V1-V14
  behavior. Existing s3 records show byte views may split scalars and return
  `-1` for split scalar starts.
- **Falsifier:** a boundary-aware helper reads past the view length, returns a
  scalar at a continuation start, or changes inherited V1-V14 byte-view
  behavior; a view outlives its owner or double-drops the owner; copy and view
  operations are conflated; or a deep/partial view representation cannot be
  bounded without an unstated compiler change.
- **Tier:** `talma_r6`.

### Numeric and float model and comparator total order

- **Named tool requirement:** `bdu` orders sizes, modes, and inodes; `bjq`
  needs a JSON number model and deterministic ordering; `bfd` and `bgrep`
  consume ordering and comparison results. The plan records that `bdu` needs
  no floats; float parsing/formatting belongs to item 5 when a chosen tool
  needs it.
- **Options:** (a) keep the integer model `i64` with explicit arithmetic and
  boundary conventions and settle a total-order contract over `i64`, bytes,
  and strings; defer floats to item 5 until a named tool needs them; (b) adopt
  an IEEE-754 binary representation (width and rounding recorded) with
  explicit `NaN`, signed zero, infinity, comparison, equality, and total-order
  rules distinct from IEEE comparisons; (c) adopt another integer width or
  decimal model only with a named tool requirement. Parsing and formatting
  boundaries stay with item 5.
- **Evidence that settles it:** `talma_r2` comparator fixtures for
  irreflexivity, antisymmetry, transitivity, equality consistency, tie-breaks,
  negative/zero/max values, byte and string order, and order-violation fault
  arms; for a float option, a recorded model decision and a bounded compiler
  tier plan under `talma_r9` with a named tool requirement. Existing
  `cmpI64`/`cmpBytes`/`cmpString` and `sortBy` comparator fault arms are
  baseline evidence.
- **Falsifier:** any comparator fixture shows a violation of the recorded
  total order, an order-dependent result on equal keys, or a map/set lookup
  inconsistency; a float option lacks explicit `NaN`, signed-zero, infinity,
  or equality semantics; parsing/formatting enters item 5 without a named
  tool need; or a float implementation is claimed without a bounded compiler
  tier and fixed-point plan.
- **Tier:** `talma_r2`; float implementation in item 5 and `talma_r9` only if
  the model selects a compiler type.

### Deep-stack-safety strategy

- **Named tool requirement:** `bdu` deep directory walks, `bjq` deeply nested
  JSON, `bfd` deep path/error data, and `bgrep` deep input boundaries.
- **Options:** (a) explicit worklist or flat walker iteratively processing
  nested data with caller/stack buffer or heap list; (b) frame-eliminated
  continuations (requires compiler work); (c) bounded recursion with an
  explicit depth limit and a recorded `Error`/`SizeLimit` or trap bound.
- **Evidence that settles it:** `talma_r7` caged deep-nesting probes with an
  explicit depth ladder (for example `16, 256, 4096, 65536`), memory and time
  caps, expected output or failure bounds, and stack/instrument observations
  on ADT nesting and JSON-shaped surrogate fixtures for the four tool shapes.
  The tier records whether the library worklist option suffices or whether a
  compiler continuation/limit feature is required.
- **Falsifier:** a caged depth in the ladder crashes the process, exceeds the
  recorded stack or memory cap, or returns output outside the recorded bound;
  a worklist prototype changes output or leaks under instruments; or a chosen
  strategy needs a compiler change not bounded in `talma_r9`.
- **Tier:** `talma_r7`; compiler option (b) triggers `talma_r9`.

### Single-sourced ownership model and compiler as customer

- **Named tool requirement:** `bdu`, `bjq`, `bfd`, and `bgrep` share
  collections, handles, I/O buffers, and error values; the compiler consumes
  the same structures, drops, and reuse contracts for its source records and
  internal `buf*` helpers.
- **Options:** (a) one model across compiler and libraries: public persistent
  values with RC, private transients behind module boundaries, explicit
  release for raw backing/handles, and conservative reuse gates; (b) separate
  library and compiler ownership rules; (c) compiler-level linearity/lifetime
  changes as a separate arc. Record which compiler structures and contracts
  consume the policy (`Token`, `Surface`, `Term`, `Program`, `Type`,
  `CoreType`, `buf*` helpers, prelude/drop/reuse paths) and keep compiler
  self-modularization and region/bulk-lifetime work separate.
- **Evidence that settles it:** `talma_r8` probes of generic and JSON-shaped
  containers against the ownership policy, a T18 reuse re-probe on generic and
  JSON shapes, alias/move/drop fixtures, interposer/poison/dec-below-zero/
  Valgrind records, and a read-only compiler structure consumption inventory.
- **Falsifier:** compiler and library disagree on inc/drop/free responsibility
  in a measured fixture; a reuse gate admits an unsafe alias or misses a
  required reuse on a named tool shape without a recorded trigger; a compiler
  source change enters the arc without a named tool requirement, fixed-point
  plan, and new seed/hash; or self-modularization or region/bulk-lifetime work
  is folded into this arc.
- **Tier:** `talma_r8`; any required compiler ownership change triggers
  `talma_r9` as one bounded contract change.

### Map/set algorithm verdict and replacement trigger

- **Named tool requirement:** `bdu` directory-walk aggregation/ordering and
  hard-link membership only if counted once; `bjq` JSON object and schema
  lookups/updates.
- **Options:** current AVL, B-tree, CHAMP, or a later proposed shape; the
  measurement protocol in §6 compares the first three under the recorded key
  distributions and operation mixes.
- **Evidence that settles it:** `talma_r5` measurement record with commands,
  conditions, caps, N, min/median/variance, output equality, baseline/controls,
  and instrument limits, plus T18 reuse re-probe evidence and derived bounds
  from §6.3.
- **Falsifier:** a recorded workload violates a derived bound, output equality
  fails, an instrument shows a leak/UAF, or a measured regime exceeds the
  pre-stated replacement margin recorded before timing.
- **Tier:** `talma_r5`; replacement is a later bounded library tier with a new
  verdict, not an unrecorded swap.

### New module root and namespace

- **Named tool requirement:** prerequisite probe/measurement modules and later
  prerequisite library prototypes must compile without changing pinned roots.
- **Options:** (a) new root `talma_prereqs/lib/` with module namespace
  `std/pre/`; (b) a root under a tier directory; (c) an old root
  (`talma_stdlib/lib/std/`, `talma_collections/lib/std/`, or
  `talma_platform/lib/`), which is excluded by the exact list/hash pins in
  §3.2.
- **Evidence that settles it:** `talma_r1` records the chosen root and checks
  by running the inherited gate block plus a new-root fixture; the exact
  pinned lists in `talma_o6/check-step.sh` stay unchanged.
- **Falsifier:** any inherited gate reports a changed old-root module set,
  file count, or hash; a new module name collides with an existing
  `std/*` module; or a proposed module requires editing `talma_build.sh` or
  the old roots.
- **Tier:** `talma_r1`; chosen root is used by `talma_r5`-`talma_r8` and the
  running tier tests.

---

## 8. Arc shape and bounded tier ladder

### 8.1 Root, namespace, and gate preservation

The proposed fresh tier prefix is `talma_r1` through `talma_r10`, with tier
directories at the repository root. The prerequisite library/probe module
root is `talma_prereqs/lib/` with module namespace `std/pre/` (for example
proposed module paths such as `talma_prereqs/lib/std/pre/*.talma`; exact
prototype names are fixed in `talma_r5/PROPOSAL.md`). This root is outside
`talma_stdlib/lib/std/` (8 files), `talma_collections/lib/std/` (10 files), and
`talma_platform` (14 files), so the exact lists and hashes in
`talma_o6/check-step.sh` stay unchanged. Test fixtures live under
`talma_rN/test/`; arc records live in `talma_rN/`; the closure record is the
planned path `talma_prereqs/ARC-CLOSURE.md`.

Every tier follows the existing tier discipline:

- `src/compiler.talma` and `frozen.clif` are copied byte-identically from the
  parent for library/probe/decision tiers. The parent seed chain starts at
  `talma_o6/frozen.clif` (1111902 bytes, sha256
  `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`) and
  remains that seed unless `talma_r9` is entered. Every seed size and sha256
  is recorded.
- Each tier's `check-step.sh` copies the parent tier's body with only header
  path/label changes and appends its own gate block. Inherited gates, the
  model corpus, and old-root hash/set assertions run unmodified and green. No
  threshold, case, fixture, or assertion is weakened or deleted.
- Every appended gate block has a positive arm, a fire-on-fault arm with a
  match-nonempty mutation on a scratch copy/build that requires failure, a
  before-failing arm against the parent state, boundary cases, and failure
  cases. Ownership/RC changes are fired under the interposer, poison,
  dec-below-zero, and Valgrind where applicable. No quiet-machine wall-clock
  assertion enters shared CI.
- Each tier freezes `PROPOSAL.md`, `FREEZE_READINESS.md`, `check-step.sh`,
  `test/`, `src/compiler.talma`, and `frozen.clif`; measurement/probe records
  use `RESULTS.md` where timing or probe tables exist. No probe binary is
  committed.

### 8.2 Tier ladder

The ladder is bounded to one feature, probe, or decision per tier. `talma_r1`
through `talma_r8` and `talma_r10` are library/probe/decision/closure tiers and
make no compiler source change. `talma_r9` is the single conditional
compiler-changing tier: it is entered at most once only if a decision in
`talma_r1` through `talma_r8` records a named tool requirement that no
library-only contract satisfies. If no trigger fires, `talma_r9` is skipped
with that recorded rationale; the parent seed chain proceeds directly to
`talma_r10`. If `talma_r9` is entered, it changes one bounded compiler contract,
uses the standard P -> A -> B -> C fixed-point chain (P parent seed, A child
source compiled by P, B child compiled by A, C child compiled by B; hard gate
`clif_B == clif_C`; gate (5) is a signal), records the new source/seed sizes and
sha256s, and preserves every inherited gate and old-root assertion.

#### `talma_r1`: policy, registry, and module-root decision

- **Feature/decision:** freeze the structure and mutability policy draft, the
  registry contract, the existing public-type classification, and the new
  module root/namespace decision using read-only inventory checks.
- **Parent seed:** `talma_o6/frozen.clif`.
- **Gate plan:** positive arm checks that every public type/export in the
  pinned old roots and the new root has one registry row with role, name
  contract, algorithm verdict, evidence, replacement trigger, and mutability
  class; fire-on-fault mutates a scratch registry/fixture row (for example
  removes a row or marks a mutable type without a freeze rule) and requires
  the check to fail; before-failing parent o6 lacks the registry records and
  check; boundary/failure covers duplicate names, unregistered mutable type,
  old-root hash/set drift, and root/namespace resolution.
- **Freeze artifacts:** `talma_r1/PROPOSAL.md`, `FREEZE_READINESS.md`,
  `check-step.sh`, `test/`, byte-identical compiler source/seed.
- **Measurement obligation:** no runtime or pass complexity changes; records
  the static inventory and "no performance claim" statement.
- **Closure contribution:** frozen policy and registry contract; module root
  and namespace constraints; decision list owners.

#### `talma_r2`: numeric/float model and comparator total order

- **Decision/probe:** settle the numeric and float model statement and the
  total-order contract for comparators over the named key domains, with
  property fixtures on existing `cmpI64`, `cmpBytes`, `cmpString`, `sortBy`,
  and map/set lookup/update.
- **Parent seed:** `talma_r1/frozen.clif` (byte-identical to `talma_o6`).
- **Gate plan:** positive arm checks irreflexivity, antisymmetry, transitivity,
  equality consistency, tie-break, negative/zero/max values, and byte/string
  order; fire-on-fault mutates a scratch comparator/fixture branch to violate
  order and requires failure; before-failing parent r1 lacks the comparator
  fixtures/decision record; boundary/failure covers equal keys, missing keys,
  malformed comparator outputs, and any float-model boundary statement.
- **Freeze artifacts:** tier records, fixtures, byte-identical source/seed.
- **Measurement obligation:** comparator checks are correctness/derived; if a
  timing claim is made it follows `docs/PERFORMANCE_DISCIPLINE.md`; no float
  implementation claim.
- **Closure contribution:** comparator total-order contract and numeric/float
  model decision with falsifier; trigger for item 5 floats or `talma_r9`.

#### `talma_r3`: owned and drop-tracked element storage

- **Decision/probe:** probe owned `String`/ADT keys and values in node/wrapper
  containers against raw backing storage, define alias/move/drop behavior, and
  record the migration constraint for pinned `Array`/`Buffer`.
- **Parent seed:** `talma_r2/frozen.clif`.
- **Gate plan:** positive arm verifies owned key/value drop, alias bindings,
  move/borrow shapes, `MALLOC == FREE`, `LIVE == 0` under the interposer, and
  clean Valgrind/poison/dec arms; fire-on-fault removes a drop or ownership
  guard in a scratch fixture/module and requires a leak/UAF/failure; before-
  failing parent r2 lacks the probes/contract; boundary/failure covers empty,
  duplicate, shared, aliased, and error-path values.
- **Freeze artifacts:** tier records, probe fixtures, byte-identical
  source/seed.
- **Measurement obligation:** interposer allocation/live counts, poison/dec
  and Valgrind results, derived storage complexity and allocation per
  operation; no timing claim.
- **Closure contribution:** owned-element storage contract, migration
  constraints, compiler-change trigger if any.

#### `talma_r4`: collection failure channel

- **Decision/probe:** probe `Option`/`Result` accessors against trapping APIs,
  error variants, preconditions, sentinel-to-error mapping, no-partial-write
  behavior, and compatibility with `std/option`, `std/result`, `std/error`,
  `std/fallible`.
- **Parent seed:** `talma_r3/frozen.clif`.
- **Gate plan:** positive arm covers success, missing key, boundary, capacity,
  malformed input, and wrapper mapping paths; fire-on-fault mutates a scratch
  mapping/precondition branch and requires failure; before-failing parent r3
  lacks the channel fixtures/record; boundary/failure covers empty input,
  overflow, invalid handles, embedded NUL, and partial-write limits.
- **Freeze artifacts:** tier records, fixtures, byte-identical source/seed.
- **Measurement obligation:** derived allocation/trap behavior and
  correctness instruments; no performance claim.
- **Closure contribution:** collection failure channel decision with
  compatibility and precondition rules.

#### `talma_r5`: measured map/set alternatives and T18 reuse re-probe

- **Probe/decision:** implement bounded AVL baseline fixtures and B-tree/CHAMP
  prototype modules under the new root; run §6 proxy `bdu`/`bjq` workloads at
  three sizes with output equality, baseline/controls, quiet-machine rule,
  caps, `N = 9`, min/median/variance, flags, host conditions, derived bounds,
  and instrument limits; run the T18 reuse re-probe and record the verdict and
  replacement trigger.
- **Parent seed:** `talma_r4/frozen.clif`.
- **Gate plan:** positive arm compiles and runs each prototype and baseline,
  checks output equality and deterministic canonical output, and records
  allocation/instrument checks; fire-on-fault mutates a prototype operation
  (comparator equality, rotation/balance, hash/occupancy, or key comparison)
  in a scratch copy with a match-nonempty assertion and requires output or
  fixture failure; before-failing parent r4 lacks the prototype modules and
  measurement record; boundary/failure covers empty, one-key, duplicate,
  missing, delete-absent, sorted/reverse/random/prefix distributions, and
  output mismatch.
- **Freeze artifacts:** `talma_r5/PROPOSAL.md`, `RESULTS.md`,
  `FREEZE_READINESS.md`, `check-step.sh`, `test/`, prototype modules under
  `talma_prereqs/lib/std/pre/`, byte-identical source/seed.
- **Measurement obligation:** the full §6 protocol; no phase-2 tool
  performance claim; record T18 static/CLIF, interposer, poison/dec,
  Valgrind, and instrument limits.
- **Closure contribution:** map/set algorithm verdict and replacement
  trigger; T18 reuse re-probe record; prototype evidence.

#### `talma_r6`: `StringView`, slice, and boundary-aware view semantics

- **Probe/decision:** settle borrowed view lifetime/alias rules, checked
  bounds and overflow safety, boundary-aware scalar slicing over
  `viewDecodeAt`/`viewValid`, copy-versus-view operations, and deep/partial
  view representation, preserving inherited s2 byte-view behavior.
- **Parent seed:** `talma_r5/frozen.clif`.
- **Gate plan:** positive arm covers full/empty/end/multibyte-split/nested
  views, boundary helpers, overlapping views, owner drop orders, deep/partial
  views, and inherited V1-V14 behavior; fire-on-fault mutates a scratch bounds
  or boundary check and requires failure; before-failing parent r5 lacks the
  view probe/record; boundary/failure covers negative/overflow offsets,
  truncated tails, continuation starts, and invalid UTF-8 views.
- **Freeze artifacts:** tier records, fixtures, optional new-root helper
  module, byte-identical source/seed.
- **Measurement obligation:** derived O(1) slice and O(n) boundary scan bounds,
  interposer/Valgrind/poison results, no performance claim without full record.
- **Closure contribution:** view/slice semantics decision and deferred-item
  disposition.

#### `talma_r7`: deep-stack-safety strategy

- **Decision/probe:** run caged deep-nesting probes with explicit depth ladder
  (`16, 256, 4096, 65536` or a ladder recorded before running), memory/time
  caps, expected output/failure bounds for `bdu` walk, `bjq` nested JSON
  surrogate, `bfd`, and `bgrep` shapes; compare worklist/flat walker against
  bounded recursion and record any compiler-continuation trigger.
- **Parent seed:** `talma_r6/frozen.clif`.
- **Gate plan:** positive arm verifies the chosen library-only walker or
  bounded-recursion behavior at the ladder with recorded caps and outputs;
  fire-on-fault mutates a worklist/limit branch and requires failure or output
  bound violation; before-failing parent r6 lacks the probes/decision;
  boundary/failure covers empty, one-level, deepest ladder, cap exhaustion,
  and expected failure codes.
- **Freeze artifacts:** tier records, cage fixtures, byte-identical
  source/seed.
- **Measurement obligation:** record depth ladder, caps, host conditions,
  observed stack/memory/time or failure bounds; no timing claim without full
  record; state instrument limits.
- **Closure contribution:** deep-stack strategy decision, tool-shape coverage,
  and compiler tier trigger if required.

#### `talma_r8`: single-sourced ownership model and compiler as customer

- **Decision/probe:** consolidate the ownership model across compiler and
  libraries, probe generic and JSON-shaped containers, re-probe T18 reuse on
  those shapes, record conservative reuse gates, and inventory compiler
  structures/contracts that consume the policy without editing compiler
  source.
- **Parent seed:** `talma_r7/frozen.clif`.
- **Gate plan:** positive arm checks generic/JSON shape ownership, alias/move/
  drop, reuse re-probe evidence, and compiler inventory completeness;
  fire-on-fault mutates a scratch drop/alias or reuse-gate fixture and
  requires leak/UAF/failure; before-failing parent r7 lacks the probes/record;
  boundary/failure covers shared subtrees, alias shapes, empty values, and
  compiler-record mapping.
- **Freeze artifacts:** tier records, fixtures, byte-identical source/seed.
- **Measurement obligation:** interposer/poison/dec/Valgrind and reuse
  CLIF/heap evidence; derived bounds; no compiler-source performance claim.
- **Closure contribution:** single-sourced ownership model, compiler-as-
  customer contract, and `talma_r9` trigger decision.

#### `talma_r9`: conditional compiler contract tier

- **Entry condition:** entered at most once only when a triggered decision in
  `talma_r2` through `talma_r8` records a named tool requirement that no
  library/probe/decision option satisfies. If absent, the tier is skipped with
  the recorded trigger check and no seed change.
- **Content:** one bounded compiler contract change for the named tool
  requirement (for example a reuse/ownership classification or a view/float
  contract if a selected option requires it). No general-purpose feature, no
  concurrency, no region/bulk-lifetime arc, and no compiler self-modularization
  enters here.
- **Parent seed:** the last frozen seed before entry (otherwise
  `talma_o6/frozen.clif` if earlier tiers are library-only; if entry occurs
  after `talma_r8`, the parent is the last library-only seed).
- **Fixed-point and gate plan:** standard P -> A -> B -> C chain: build P from
  the parent seed; P emits the child source to `clif_A`; build A from `clif_A`;
  A emits child source to `clif_B`; build B from `clif_B`; B emits child source
  to `clif_C`; hard gate `clif_B == clif_C`; gate (5) is a signal. Record the
  new `src/compiler.talma` line/byte count and sha256, new `frozen.clif` size
  and sha256, and self-reproduction equality. Append a gate block to the
  parent gate script, keeping every inherited gate, model corpus, old-root
  hash/set, and fixture unmodified. Positive/fire-on-fault arms mutate a
  scratch compiler copy to drop the contract and require failure; before-
  failing against the parent compiler proves the feature is absent; boundary/
  failure cases cover the named tool shape and RC/ownership instruments.
- **Freeze artifacts:** tier records, changed compiler source, new seed,
  gate, fixtures.
- **Measurement obligation:** compile-time scaling at three or more source
  sizes or module counts with commands, 4 GB compile cap, host conditions, N,
  variance, and limits; runtime instruments for any ownership change; no
  performance claim without full record.
- **Closure contribution:** bounded compiler contract change and its evidence,
  or recorded skip rationale.

#### `talma_r10`: consolidation, policy/registry freeze, and closure record

- **Decision/closure:** consolidate the final policy and registry, record
  every measurement and decision with commands, conditions, and instrument
  limits, record findings disposition, and create `talma_prereqs/ARC-CLOSURE.md`.
- **Parent seed:** `talma_r9/frozen.clif` if entered, otherwise
  `talma_r8/frozen.clif` (byte-identical to `talma_o6/frozen.clif`).
- **Gate plan:** positive arm checks the closure record contains delivered
  tiers, final policy/registry, measurements with commands/conditions/
  instrument limits, decisions with falsifiers, findings disposition, closure
  criteria/falsifier, and plan pointer; fire-on-fault mutates a scratch
  closure/registry copy (for example deletes a decision or falsifier) and
  requires failure; before-failing parent lacks the closure record; boundary/
  failure checks missing tier, missing gate record, changed old-root hash,
  missing retained finding, and missing plan pointer.
- **Freeze artifacts:** `talma_r10/` records, final policy/registry in the
  closure record, byte-identical source/seed from parent.
- **Measurement obligation:** no new runtime measurement applies beyond
  carrying the records; states "no performance claim" for decision/documentation
  tiers and defers phase-2 measurements.
- **Closure contribution:** complete closure record and plan pointer.

### 8.3 Closure record contents and criteria

The planned closure record `talma_prereqs/ARC-CLOSURE.md` contains: delivered
tiers with merge commits and frozen seed sizes/sha256s; the final structure
and mutability policy and structure registry; measurements with exact
commands, conditions, caps, N, variance, baseline/controls, output equality,
and instrument limits; each decision with its evidence and falsifier; findings
disposition with no finding deleted; old-root hash verification; the closure
criteria and falsifier; and the plan pointer to `docs/TOOL_LANGUAGE_PLAN.md`.
Closure criteria: every tier `talma_r1` through `talma_r10` (or the recorded
skip for `talma_r9`) has a gate record; every inherited gate, model corpus,
and fixed point is green; every old root hash and exact list is unchanged;
every obligation in `docs/TOOL_LANGUAGE_PLAN.md:93-124` has a recorded decision
or measured verdict with evidence and falsifier; every carried finding has a
disposition; and no performance claim lacks the full record. Closure falsifier:
a missing tier gate, a red inherited gate or model corpus, a changed old-root
hash/set, a decision without a falsifier or evidence, an unowned carried
finding, or a performance claim without the required conditions.

---

## 9. Evidence requirements and measurement discipline

Every tier and every new or changed structure or pass follows
`docs/PERFORMANCE_DISCIPLINE.md`.

- **Derived complexity.** Every new or changed structure or compiler pass
  states its time and space complexity with premises and the step that derives
  the bound, and a falsifier. Derived bounds are separate from measured
  results; a timing number does not replace a derivation.
- **Measured claims.** Every measured claim records the exact command,
  instrument, machine and host conditions, compiler/assembler/linker flags,
  memory and time caps, best-of-N with `N`, minimum, median, and variance,
  baseline/controls, output equality check, and what the instrument cannot see.
  Scaling runs use three or more input sizes where the workload applies.
  Quiet-machine rule applies to timing; shared CI keeps no wall-clock timing
  assertion.
- **Runtime instruments.** Use the heap interposer, poison traps,
  dec-below-zero traps, header guards, Valgrind memcheck, callgrind or
  heaptrack where available, and `perf stat`/`perf record` where available.
  Record host availability/refusal and instrument limits. Ownership/RC changes
  are fired under the appropriate runtime instruments; source hand-tests and
  hand-built CLIF are not runtime evidence.
- **Correctness arms.** Every behavior change or new fixture has a positive
  arm and a fire-on-fault arm with a match-nonempty mutation; every new tier
  records before-failing evidence against its parent and covers boundaries and
  failure modes (empty, maximum, minimum, invalid/malformed input, overflow,
  out-of-bounds, leak, UAF, poison where applicable). No inherited test,
  threshold, case, or gate is weakened or deleted.
- **No performance claim without the record.** A decision-only, policy, or
  documentation tier states that no runtime or pass complexity changed and
  makes no performance claim. A measurement tier records all of the above
  before any claim. Proxy workloads are not phase-2 tool benchmarks.

---

## 10. Findings disposition and carried constraints

No finding is deleted. This table covers the findings carried into the
prerequisite arc from the strings, stdlib, collections, platform, and o5/o6
records that touch its obligations. Earlier records and closure records remain
authoritative for full detail.

| finding | source record | disposition for objective 4 | owner / trigger or pointer |
|---|---|---|---|
| boundary-aware views and slicing | `talma_strings/ARC-CLOSURE.md`; `talma_s2/PROPOSAL.md`; `talma_s3/PROPOSAL.md` §6; `talma_collections/ARC-CLOSURE.md` | deferred; settled in `talma_r6` as a library decision over scalar iteration; inherited s2 byte views stay unchanged | `talma_r6`; trigger named `bjq`/view library need; pointer strings closure, `talma_s3/PROPOSAL.md` §6 |
| `StringView` reuse/transmute excluded; `type_tag=0` unread; inline `viewByte` deferred; view poison extent fixed 40 | `talma_strings/ARC-CLOSURE.md`; `talma_s2/PROPOSAL.md` §11 | carried/deferred; no view cell or reuse change in this arc; `talma_r6` reviews field/tag/reuse contract | `talma_r6`/reuse tier; pointer `talma_s2/PROPOSAL.md` §11 |
| `stringCopy` API reconciliation | `talma_strings/ARC-CLOSURE.md`; `talma_s3/test/u12_trunc.talma`; `talma_s1/test/copy_valid.talma` | carried; `talma_r6` records copy-versus-view contract; unchecked primitive unchanged | boundary/API later tier or `talma_r6`; pointer strings closure |
| hash map versus AVL trees | `talma_collections/ARC-PROPOSAL.md` §8; `talma_collections/ARC-CLOSURE.md` | deferred; owned by `talma_r5` measurement against B-tree/CHAMP; trigger measured proxy workload | `talma_r5` |
| owned/drop-tracked element arrays and `Buffer`/`Array` aliasing safety | `talma_collections/ARC-PROPOSAL.md` §8; `talma_collections/ARC-CLOSURE.md` | deferred; owned by `talma_r3` storage contract and `talma_r8` ownership probe; pinned `Array`/`Buffer` stay unchanged | `talma_r3`/`talma_r8`; trigger named `bjq`/`bdu` owned element need |
| comparator contract error | `talma_c5/PROPOSAL.md`; `talma_c6/PROPOSAL.md`; `talma_collections/ARC-CLOSURE.md` | documented; `talma_r2` settles the total-order contract and order-violation falsifier | `talma_r2` |
| JSON error channel and `Result` interaction; JSON escape error reporting without `Result` | `talma_strings/ARC-CLOSURE.md`; `talma_s4/test/w4_bjq.talma`; `talma_collections/ARC-CLOSURE.md` | carried to item 5/`bjq`; `talma_r4` settles the collection failure channel and compatibility | item 5/`bjq` with `talma_r4`; pointer s4 W4 |
| `Stat` allocation cost | `talma_stdlib/ARC-CLOSURE.md`; `talma_m6/FREEZE_READINESS.md`; `talma_c7/FREEZE_READINESS.md`; `talma_platform/ARC-CLOSURE.md` | carried/documented; one 48-byte `Stat` cell per call; no non-allocating carrier in this arc | phase 2 `bdu` measurement or item 6; pointer platform closure |
| deep structural recursion stack safety | `docs/TOOL_LANGUAGE_PLAN.md:57-59`; open items `:320-323` | open; settled by `talma_r7` caged probes; candidate worklist/flat walker or bounded recursion; compiler continuation only if bounded in `talma_r9` | `talma_r7`; trigger parser/JSON/tree tool need |
| compiler single-file self-modularization | `docs/TOOL_LANGUAGE_PLAN.md:152-160`; `talma_platform/ARC-PROPOSAL.md` §3.2 | separate later arc; compiler is a customer only in this arc; no compiler source change here | compiler self-modularization arc; trigger module base stable |
| T18 reuse non-fire on `Array`/`Buffer`; tier18 deferred dynamic-`dropru`, site-1 over-inc, cross-size-class, polymorphic/GADT re-probe | `talma_c3/FREEZE_READINESS.md`; `talma_tier18/FREEZE_READINESS.md`; `talma_collections/ARC-CLOSURE.md` | open; `talma_r5` re-probes chosen map/set shapes and `talma_r8` re-probes generic/JSON shapes; non-fire records mechanism, owner, trigger; no reuse claim without measured evidence | compiler/reuse tier; `talma_r5`/`talma_r8`; reproducer `talma_c3/test/arr_rebuild.talma` |
| parent snapshot and historical gate constraints; exact old-root lists; README gate tokens | `talma_platform/ARC-CLOSURE.md` inherited o5 historical gate row; `talma_o6/check-step.sh:5859-5861,5956-5967,12009-12039,13015-13087,13118-13124`; `talma_o6/FREEZE_READINESS.md` | carried as gate constraint; new root/namespace and appended gate blocks preserve every old hash/list/token; no gate weakening | `talma_r1`-`talma_r10` gate plans; pointer o6 closure |
| F3 data-without-malloc latent crash and `ptr` field drop rule | `talma_strings/ARC-PROPOSAL.md` §2.3; `talma_collections/ARC-PROPOSAL.md` §2.4; `talma_platform/ARC-CLOSURE.md` | carried; every new module with a `data` form declares `malloc`; `ptr` fields remain unowned; probes use node ownership or explicit free | compiler/F3 tier; pointers strings/collections proposals |
| `bufPushDec` `i64`-min literal defect | `talma_strings/ARC-CLOSURE.md`; `talma_c7/PROPOSAL.md` §7 | carried; no lexer/literal change; fixtures use runtime arithmetic and ASCII literals | next lexer/literal tier; reproducer strings closure |
| F1 lexer `errNonAscii` unreachable | `talma_strings/ARC-PROPOSAL.md` §2.1; `talma_strings/ARC-CLOSURE.md` | carried; no lexer change; fixtures use ASCII source and runtime bytes | next lexer/literal tier |
| F2 UTF-8-only byte transport | `talma_strings/ARC-PROPOSAL.md` §2.2; `talma_strings/ARC-CLOSURE.md` | carried fixture constraint; arbitrary bytes built with runtime stores; source literals stay valid UTF-8 | assembler/lexer tier |
| M9a poison byte-tail fix; M9b poison cost | `talma_strings/ARC-CLOSURE.md`; `talma_s2/PROPOSAL.md` §11 | carried; no runtime prelude/poison change; raw backing stores remain outside Talma poison | runtime/perf tier; strings closure |
| G10 fault algebra | `talma_strings/ARC-CLOSURE.md`; `talma_c7/PROPOSAL.md` §7 | carried; no compiler cell/type/drop change; inherited G10/V9 fixtures stay green | RC/fault-test tier |
| prelude-scan conservatism (`formsUseString`/`View`/`S3`/`Fmt`) | `talma_strings/ARC-CLOSURE.md`; `talma_collections/ARC-PROPOSAL.md` §7 | carried; no new compiler prelude name in this arc; later compiler tier updates scans | compiler/surface tier; scans in `talma_o6/src/compiler.talma` |
| direct String-literal Valgrind temporaries | `talma_strings/ARC-CLOSURE.md`; `talma_c7/PROPOSAL.md` §7 | carried fixture discipline; fixtures bind literals before calls | compiler/literal temporary tier |
| noncharacter/normalization/collation policy | `talma_strings/ARC-CLOSURE.md`; `talma_s4/test/w4_bjq.talma` | carried; RFC 3629 noncharacters accepted; no normalization/collation; `bjq`/item 5 decision | item 5/`bjq`/locale tier |
| validator/JSON error channel and `Result` interaction | `talma_strings/ARC-CLOSURE.md`; `talma_c7/FREEZE_READINESS.md` | carried; `talma_r4` settles collection channel; JSON error reporting stays item 5 work | `talma_r4`/item 5 |
| Long-as-universal bridge | `talma_strings/ARC-CLOSURE.md`; `talma_collections/ARC-PROPOSAL.md` §7 | carried; prerequisite probes use explicit types and FFI conventions | type-checker tier |
| view `type_tag` unread; collection/Buffer aliasing and reuse exclusions | `talma_strings/ARC-CLOSURE.md`; `talma_collections/ARC-CLOSURE.md` | carried/deferred; no new tagged type or reused collection cell claim; `talma_r6`/`talma_r8` record | `talma_r6`/`talma_r8`; prior closure pointers |
| `vtFindByTag` cross-type tag collision | `talma_collections/ARC-CLOSURE.md`; `talma_c5`/`talma_c6` records | carried/open; probes use ordinary `Option`/`Result`/`Error` shapes and root match helpers; no new recursive/immediate tagged type unprobed | compiler/monomorphization; anchor arms in c5/c6/c7 |
| c1 generic field-accessor direct surface calls | `talma_c1/FREEZE_READINESS.md`; `talma_collections/ARC-CLOSURE.md` | carried/open; probes use pattern matches; no new direct generic accessor reliance | compiler/monomorphization |
| c1/c2 heap-data helper parameter and drop-placement behavior | `talma_c1/FREEZE_READINESS.md`; `talma_c2/FREEZE_READINESS.md` | carried/open; ownership probes use alias binds, non-tail let shapes, and interposer `LIVE == 0`; recorded for `talma_r3`/`talma_r8` | compiler/RC ownership tier; reproducer `errCode` in c1 records |
| `bufPushDec`/F1/M9/G10/prelude findings combined fixture discipline | prior strings/collections records | carried; no runtime prelude or lexer change in this arc; `talma_r2`-`talma_r8` fixtures follow the recorded fixture disciplines | owners as listed above |
| `Stat` allocation and closed-handle/single-threaded scratch constraints | `talma_stdlib/ARC-CLOSURE.md`; `talma_m6`/`talma_m7`/`talma_c7` records; `talma_platform/ARC-CLOSURE.md` | carried/documented; `talma_r1` registry records one-cell `Stat` and single-threaded scratch; item 6 threads must revisit | phase-2 `bdu`/item 6/API later tier |
| `envGetR` pointer lifetime; `writeAll` zero-progress and partial-write count; closed-handle UB | `talma_c7/PROPOSAL.md` §3.4; `talma_c7/FREEZE_READINESS.md`; `talma_platform/ARC-CLOSURE.md` | carried/documented; failure-channel decision `talma_r4` records compatibility and limits; no old signature change | later I/O API tier or item 6; pointers c7/platform records |
| c7 `exit` in non-tail if value with `i32` first parameter; c7 `free` extern return type; c7 `envGetIntoR` sentinel conflation | `talma_c7/PROPOSAL.md` §7; `talma_c7/FREEZE_READINESS.md` deviations; `talma_collections/ARC-CLOSURE.md` | carried/open or documented; fixtures avoid the shapes; no compiler/extern change in this arc | compiler/emitter/extern specialization or gate-maintainer note |
| G5 Valgrind host condition; perf record host limit; instrument availability | `talma_strings/ARC-CLOSURE.md`; `talma_c7/FREEZE_READINESS.md`; `talma_platform/ARC-CLOSURE.md` | carried host condition; gates print explicit skips; measurement tiers record availability/refusal; baseline host has valgrind-3.28.1, perf 7.3.9, no heaptrack | CI/host and `talma_r5`-`talma_r8` measurement records |
| default build-driver second root (`-I` contract) | `talma_collections/ARC-PROPOSAL.md` §3.7/§8; `talma_platform/ARC-PROPOSAL.md` §3.11 | settled as explicit `-I` contract; prerequisite modules use explicit `-I talma_prereqs/lib` plus existing roots; driver unchanged | later build-driver/tooling tier; pointers collections/platform proposals |
| s4 capacity traps / no `Result` capacity channel; helper-call emission/A7 overhead | `talma_strings/ARC-CLOSURE.md`; `talma_s4/RESULTS.md`; `talma_collections/ARC-CLOSURE.md` | carried; no formatting trap or emission change; `talma_r4` failure channel does not silently change s4 builtins | later library/API or performance tier |
| API/module-root and old-root gate constraints | `talma_collections/ARC-PROPOSAL.md` §2.6/§3.7; `talma_o6/check-step.sh`; `talma_platform/ARC-CLOSURE.md` | carried; new root `talma_prereqs/lib/` with `std/pre/` avoids every pinned old-root assertion; any migration of old roots requires its own gate plan | `talma_r1` and tier gate plans |
| phase-2 tool benchmarks, thresholds, and `bdu` readiness | `docs/TOOL_LANGUAGE_PLAN.md:232-258`; `talma_collections/ARC-CLOSURE.md`; `talma_platform/ARC-CLOSURE.md` | not created here; proxy workloads are not tool benchmarks; phase 2 owns peers, workloads, output equality, wall/RSS/binary size, thresholds | phase 2 `bdu`/`bfd`/`bjq`/`bgrep`; no performance claim in this arc |

---

## 11. Explicit non-claims

This proposal makes no runtime performance claim. It implements no tier and
adds no library, compiler, benchmark, gate, fixture, or CI file. It settles no
undecided policy, algorithm verdict, storage contract, failure channel, view
semantics, numeric/float model, deep-stack strategy, or ownership rule; each
remains assigned to a later bounded tier with evidence and a falsifier. It
changes no existing module, pinned root, compiler source, seed, gate, or
archived path. It does not pre-empt phase 1 item 4 or item 5, phase 2 tools,
item 6 performance primitives, compiler self-modularization, region or
bulk-lifetime work, or concurrency. The proxy `bdu`/`bjq` workload design in §6
is a measurement plan for prerequisite structures and is not a phase-2 tool
baseline or a performance claim for any tool.
