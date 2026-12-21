# Map and set prototype verdict

**Status:** frozen by `talma_r5`. Measurement, probe, and decision tier. No compiler, pinned library, runtime, seed, or old-root change; no item 5/6 or phase-2 tool performance claim.

## 1. Status and scope

`talma_r5` implements bounded immutable prototype map/set modules under `talma_prereqs/lib/std/pre/`: `hash.talma`, `btree_map.talma`, `btree_set.talma`, `champ_map.talma`, `champ_set.talma`. Compiler source `talma_r5/src/compiler.talma` and seed `talma_r5/frozen.clif` are byte-identical to `talma_r4` (`f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`, `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`). `bdu`/`bjq` proxy workloads are prerequisite structure measurements, not phase-2 tool benchmarks.

## 2. Named tool requirements

- `bdu`: directory-walk aggregation and ordering with String path keys and `i64` sizes; hard-link `(device, inode)` membership counted once.
- `bjq`: object and schema String member/field keys with insert, update, lookup, delete, and iteration.
- `bfd`/`bgrep`: shared structure use for path/name and match-key collections.

## 3. Prototype name contracts and talma_r10 registry amendments

| structure | registry amendment fields for `talma_r10` |
|---|---|
| `Map K V` | keep `talma_collections/lib/std/map.talma` `Map mapLookup mapInsert mapRemove`, immutable persistent, AVL baseline retained in r5; record `talma_r5` measurement verdict and replacement trigger |
| `Set K` | keep `talma_collections/lib/std/set.talma` `Set setContains setInsert setRemove`, immutable persistent, AVL baseline retained in r5; record `talma_r5` measurement verdict and replacement trigger |
| `B-tree prototype` | module `BTreeMap btMapEmpty btMapInsert btMapLookup btMapRemove btMapFold btMapFoldKeys`, `B = 4`, `BtEmpty`/`BtL1-3`/`BtN1-3`, `live` tombstone bitmasks, immutable persistent, automatic RC owned elements, no raw backing; provisional prototype |
| `CHAMP prototype` | module `ChampMap champMapEmpty champMapInsert champMapLookup champMapRemove champMapFold`, 4-bit chunks, compact occupancy list bounded by 16, immutable persistent, automatic RC, fail-closed collision `exit 136`; provisional prototype |
| `JSON/object key storage (provisional)` | item 5 owns concrete JSON names; record String key storage contract and fail-closed CHAMP ownership limit; no JSON parser or serializer implemented here |
| `bdu entry/hard-link key structures (provisional)` | record String pair-key `(dev i64, ino i64)` fixed-width ASCII encoding `dev` 10 digits `:` `ino` 10 digits and String path keys; no new public entry type |

## 4. B-tree contract

`B = 4` 2-3-4 tree: 1 to 3 keys and 2 to 4 children per internal node, all leaves at same depth; variants `BtEmpty`, `BtL1`/`BtL2`/`BtL3`, `BtN1`/`BtN2`/`BtN3` with `live` bitmask per node. Insertion uses preemptive top-down splitting: full root splits locally into a new one-key root with two one-key children; a full child splits locally with median promoted into the non-full parent; only public wrapper grows height; recursive calls return same-height nodes. No `BtUp1`/`BtUp2` wrappers. Tombstone deletion clears the slot live bit and copies the path; lookup/fold skip dead slots; equal-key insert reactivates dead slot keeping existing key cell and replacing value; remove-absent returns input unchanged. Ordered fold ascends by comparator. Derived bounds: lookup/insert/remove `O(log_4 inserted keys)` with `O(4)` path copying; space `O(inserted keys)` because tombstones are not reclaimed; iteration `O(inserted slots)` worst case. Falsifier: height/copy exceeds bound, ordering differs from comparator, leak/double-free, or named tool workload needs live-proportional memory or delete compaction; then a later bounded tier implements merge/borrow or compaction.

## 5. CHAMP contract

Fixed 64-bit FNV-1a-style `hashString`: offset basis `-3750763034362895579` signed (14695981039346656037 unsigned), prime `1099511628211`, bytes folded in order with explicit `ixor`/`imul`, no normalization. Chunk width 4 bits; `slot = (iushr h (* 4 level)) & 15`; at most 16 levels for 64 bits. Internal node stores 16-bit occupancy bitmap in `i64` plus compact ordered occupancy list at most 16 items; lookup scans compact list by rank bounded by 16; compaction removes empty nodes on delete; fold unordered. Collision rule fail-closed: insertion at leaf with equal full hash compares keys; comparator 0 updates value with one entry; comparator nonzero traps `exit 136` with no partial entry; lookup equal full hash comparator nonzero returns `None`; remove equal full hash comparator nonzero returns input unchanged. The arbitrary collision bucket is not implemented in r5; deferred finding owner `compiler/RC ownership tier`; conditional `talma_r9` trigger is a named `bjq`/`bdu` workload requiring distinct equal-full-hash keys (adversarial/full-hash-collision key distribution). Derived bounds: expected O(1) lookup/update/delete under collision-free recorded corpora, O(1) trap guard on distinct full-hash collision, memory O(n), unordered fold O(n). Falsifier: recorded corpus triggers `exit 136` on distinct keys, derived bound violated, or distinct equal-full-hash keys required; verdict invalid or reopened with compiler trigger.

## 6. Proxy workloads and record

Shared deterministic generator `talma_r5/test/proxy/lib/std/r5gen.talma` generates dense-code keys for `bdu_entry_map`, `bdu_hardlink_set`, `bjq_object_map`, `bjq_schema_set` across chartered distributions and sizes (1024/16384/262144 and 512/8192/131072). Pair encoding is fixed-width ASCII `dev` 10 digits `:` `ino` 10 digits with `cv = d*48271+7`, `dev = cv/100000000`, `ino = cv%100000000`. Operation mixes, dense-code mappings, checksum contract, verify/timed/iter modes, and output lines are in `talma_r5/PROPOSAL.md`; full host/quiet/flags/caps/N=9/min/median/population-variance tables, output equality, CHAMP mode1-minus-mode2 split, control floor, second baseline variance, instruments/limits are in `talma_r5/RESULTS.md`. `R5-CANON` is byte-identical across AVL/B-tree/CHAMP/control; shape appears only on `R5-ID`. Interposer counts libc malloc/free only and cannot attribute a missing free to a field; Valgrind cannot see RC imbalance that nets to zero; poison does not cover raw libc backing stores; perf samples miss shorter phases; fixed point measures correctness only; heaptrack absent; quiet-machine rule applied.

## 7. T18 reuse re-probe record

Control `talma_tier18/test/reuse/reuse_fires_clean.talma` compiled through unchanged seed-derived compiler: `mapId` emitted exactly 2 `store.i64`; exit 7. Candidate per-shape static CLIF counts and interposer/Valgrind evidence are in `talma_r5/RESULTS.md`. No fired allocation change on working proxy shape operations; no reuse claim is made for AVL/B-tree/CHAMP. Owner `compiler/reuse tier`; trigger: a later reuse probe showing a fired allocation change with clean soundness. Deferred CHAMP collision-bucket code is not probed or claimed; existing Array/Buffer non-fire and `talma_tier18` deferred items remain carried.

## 8. Verdict and replacement trigger

Per-role verdicts for `bdu_entry_map`, `bjq_object_map`, `bdu_hardlink_set`, `bjq_schema_set`: AVL (`std/map`/`std/set`) remains the pinned baseline shape in r5 because the pre-stated replacement trigger requires a later measurement on a named tool workload at three or more sizes, not a proxy alone. The committed table in `RESULTS.md` shows `btree_set_bench` faster than `avl_set_bench` by more than the pre-stated 10% margin at the largest recorded size in four of six set configurations, and `champ_set_bench` faster than AVL on some smaller set rows; map rows retain AVL/B-tree mixes and CHAMP map is slower in median on the recorded map mixes. Where shapes win/lose: B-tree set wins on the recorded larger set distributions/prefix ranges despite path-copy cost; CHAMP set wins on some smaller set rows but loses where canonicalization/iteration overhead dominates; CHAMP map loses to AVL/B-tree on the recorded map mixes. This proxy margin result does not silently replace pinned `std/set`; replacement requires a later named tool workload measurement under the protocol and a new verdict. Comparison to derived bounds: all three meet their derived operation bounds on the recorded collision-free distributions; no derived-bound violation was observed. Pre-stated replacement margin: 10% median on full operation mix at largest recorded size with output equality; measured deltas are recorded in `RESULTS.md`. Replacement trigger: a later measurement under this protocol on a named tool workload at three or more sizes where the chosen shape fails its derived bound, is slower by more than the pre-stated 10% margin, or the T18 reuse/allocation outcome changes the cost model; any replacement requires a new verdict with evidence and a falsifier and a new bounded library tier. No pinned `std/map`/`std/set` replacement occurs in r5.

## 9. Compiler-change trigger and falsifiers

No compiler change in r5. `talma_r9` trigger: a named tool requirement cannot be met without a compiler contract change, including a `bjq`/`bdu` workload requiring arbitrary distinct equal-full-hash collision buckets in CHAMP (adversarial/full-hash-collision distribution) or another ownership/reuse contract failure. Falsifiers: hash-contract omission or change without new verdict; distinct full-hash collision trap on a recorded proxy corpus; derived-bound violation; output mismatch; leak or UAF on a positive fixture; wrong verdict; validator mutation passing; mutation of the fail-closed collision rule or claim of an arbitrary bucket passing validation; any diff to compiler source, seed, pinned roots, or older tiers.

A hypothesis recorded for a later measurement is that CHAMP wins on random or duplicate-heavy hash-distributed sets once canonical ordering is excluded; the falsifier is a recorded workload where ordered or B-tree shape wins beyond the pre-stated margin.

## 10. Non-claims

No item 5 library, no JSON parser or serializer, no float type or operation, no phase-2 tool benchmark or performance claim, no quiet-machine gate timing assertion, no compiler or pinned-root change, and no arbitrary distinct full-hash collision bucket claim in r5.

## Measurement contract tokens

Interposer evidence requires `MALLOC == FREE`, `LIVE == 0`, and `MALLOC > 0`; timing reports `min`, `median`, and population `variance` on a `quiet` host; `output equality` is checked byte-for-byte; pre-stated `10%` replacement margin; `replacement trigger`; `no performance claim`; `T18` control; fail-closed `exit 136` collision; `occupancy` bounded by 16; `talma_r10` registry amendments; `fire-on-fault`, `before-failing`, `prototype-construction`, and `measured`, `derived`, `hypothesis` falsifiers.
