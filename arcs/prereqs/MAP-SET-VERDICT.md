# Map and set prototype verdict

Status: current rule summary restored from
`pre-cleanup:arcs/prereqs/MAP-SET-VERDICT.md`. The full historical record and
its measurements are at that path. Current public modules are
`collections/lib/std/map.talma` and `collections/lib/std/set.talma`.

## Named tool requirements

Map and set alternatives are considered for `tadu` aggregation and hard-link
deduplication and for `tajq` object members and schema keys. A replacement needs a
named tool workload measured at three or more sizes with output equality. A
proxy workload alone does not trigger replacement.

## Prototype name contracts

A B-tree or CHAMP prototype stays under `arcs/prereqs/lib/std/pre/` until its
registry row and named consumer are recorded. Prototype names must not collide
with `std/map` or `std/set`. A public name is selected only by
`arcs/prereqs/STRUCTURE-REGISTRY.md`.

## B-tree contract

A B-tree alternative records its node order, key comparator, occupancy policy,
update and delete behavior, iteration order, and allocation contract. The key
contract uses the total order in `arcs/prereqs/NUMERIC-COMPARATOR.md`.

The historical prototype used a 2-3-4 tree with `B = 4`: one to three keys and
two to four children per internal node, with all leaves at the same depth.
Variants `BtEmpty`, `BtL1`/`BtL2`/`BtL3`, and `BtN1`/`BtN2`/`BtN3` carry a
`live` bitmask. Insertion is preemptive top-down splitting; deletion clears the
slot live bit and copies the path. Lookup and fold skip dead slots, equal-key
insert reactivates a dead slot while keeping the existing key cell and replacing
its value, and remove-absent returns the input unchanged. Ordered fold follows
the comparator.

Derived bounds are lookup/insert/remove `O(log_4 n)` with `O(4)` path copying,
space `O(n)` because tombstones are not reclaimed, and iteration `O(n)` in the
worst case. A measurement claim names the shape, size, operation mix, and peer.
A derived bound is not a timing result.

## CHAMP contract

A CHAMP alternative records its hash function, chunk width, collision rule,
occupancy policy, compaction behavior, and iteration order.

The historical prototype used a fixed 64-bit FNV-1a-style `hashString`: offset
basis `-3750763034362895579` signed (14695981039346656037 unsigned), prime
`1099511628211`, bytes folded in order with explicit `ixor` and `imul`, and no
normalization. Chunk width is 4 bits. At most 16 levels are used for 64 bits.
An internal node stores a 16-bit occupancy bitmap in `i64` plus a compact ordered
occupancy list of at most 16 items. Lookup scans the compact list by rank;
compaction removes empty nodes on delete.

For chunk level `level`, the historical slot is
`(iushr h (* 4 level)) & 15`; at most 16 levels represent a 64-bit hash. The
internal occupancy bitmap is 16 bits and the compact occupancy list has at most
16 entries. Fold is unordered.

At a leaf with equal full hash, the comparator decides the key: comparator zero
updates the value with one entry, nonzero insertion traps with exit 136 before
a partial entry, nonzero lookup returns `None`, and nonzero remove returns the
input unchanged. Distinct full-hash collision buckets are not implemented by
the historical prototype; a bucket that cannot represent a distinct key fails
closed rather than silently overwriting. Arbitrary distinct equal-full-hash
keys require a later named `tajq`/`tadu` workload and a compiler/ownership
decision.

## Proxy workloads and record

The historical proxy record used deterministic dense-code keys for `bdu_entry_map`,
`bjq_object_map`, `bdu_hardlink_set`, and `bjq_schema_set` across recorded
distributions and sizes. Pair encoding was fixed-width ASCII with `dev` and
`ino` fields and a deterministic checksum. Tree generation and verification were
outside the timed region.

The historical generator used sizes 1024/16384/262144 for `bdu_entry_map` and
`bjq_object_map`, and 512/8192/131072 for `bdu_hardlink_set` and
`bjq_schema_set`. Pair encoding was fixed-width ASCII with `dev` as 10 digits,
`:`, and `ino` as 10 digits; `cv = d*48271+7`, `dev = cv/100000000`, and
`ino = cv%100000000`. Tree generation and verification were outside the timed
region. `R5-CANON` was byte-identical across AVL/B-tree/CHAMP/control, with the
shape recorded only in `R5-ID`.

The restored record reports B-tree set faster than AVL beyond the recorded 10%
margin in four of six set configurations (-16.26%, -23.74%, -15.87%, -15.34%),
CHAMP map slower than AVL by +37.60% to +52.74%, and B-tree map spanning -8.45%
to +4.63%. These are historical prototype measurements under
`pre-cleanup:arcs/prereqs/MAP-SET-VERDICT.md`, not current workload results.
The full host, quiet-host, flags, caps, N=9, trial, variance, output-equality,
and instrument rows are at `pre-cleanup:tiers/talma_r5/RESULTS.md`.

## Verdict and replacement trigger

AVL remains the pinned baseline shape for `std/map` and `std/set`. The historical
proxy measurements do not replace it. The pre-stated replacement margin is a
10% median difference on the full operation mix at the largest recorded size,
with byte-identical output. A replacement requires a later measurement on a
named tool workload at three or more sizes with output equality and the
recorded replacement trigger satisfied. CHAMP was faster on some smaller set
rows, but ordered/canonicalization overhead and the map mixes did not justify a
pinned replacement. All three shapes met their derived bounds on the recorded
collision-free distributions.

Interposer evidence requires `MALLOC == FREE`, `LIVE == 0`, and `MALLOC > 0`.
Valgrind cannot see an RC imbalance that nets to zero; the interposer count is
the balance check. Poison does not cover raw libc backing stores. Fixed-point
checks establish self-reproduction, not runtime correctness.

A replacement decision names the selected shape, the named consumer, the peer
and flags, the host and N, the output-equality result, the wall and memory
records, and the registry row. A result that misses the derived bound or shows
an output mismatch keeps AVL in place and returns the issue to the structure
registry.

## Compiler-change trigger and falsifiers

A compiler change is required only when a named tool requirement cannot be met
by the library contract and the missing condition is in the compiler ownership,
hash, or representation path. A CHAMP requirement for arbitrary distinct
full-hash collision buckets is one example that needs an explicit decision.

Falsifiers are a hash-contract omission or change without a new verdict, a
distinct full-hash collision trap on a recorded corpus, a derived-bound
violation, an output mismatch, an unregistered public prototype, or a replacement
claim based only on a proxy workload.

## Non-claims

This decision does not add a JSON parser, a new public map or set module, a
phase-2 tool benchmark, or a timing gate. It does not change compiler source or
the seed.
