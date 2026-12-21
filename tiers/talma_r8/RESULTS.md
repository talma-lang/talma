# talma_r8 results: single-sourced ownership model and compiler as customer

Probe and measurement record for `talma_r8/PROPOSAL.md`, `talma_r8/FREEZE_READINESS.md`, and `talma_prereqs/OWNERSHIP-MODEL.md`. Claims are `(measured)` where a command, instrument, conditions, and output are recorded, `(derived)` where premises and step are recorded, and `(hypothesis)` where an observation would settle them; each load-bearing claim carries a falsifier. Compiler source and frozen seed are byte-identical to `talma_r7`; no compiler pass changed. This is a correctness-only probe tier: no runtime benchmark, no timing, no compile-time scaling set, and no performance claim are recorded. The fixtures and reuse probes are not phase-2 tool benchmarks.

## At a glance

- Source and seed: `talma_r8/src/compiler.talma` 12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`; `talma_r8/frozen.clif` 1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`; both `cmp -s` equal to `talma_r7`.
- Ownership/generic/JSON/mixed positives (measured): `generic_box_pair` `RESULT 28` `MFL 4 4 0 113`; `generic_list` `RESULT 23` `MFL 4 4 0 121`; `generic_tree` `RESULT 24` `MFL 4 4 0 136`; `owned_map_roots` `RESULT 19` `MFL 42 42 0 1534`; `owned_set_roots` `RESULT 5` `MFL 14 14 0 550`; `json_surrogate` `RESULT 62` `MFL 30 30 0 797`; `compiler_mixed_record` `RESULT 65` `MFL 3 3 0 73`. Every positive exits 0 with `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0` and Valgrind memcheck `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no `Invalid read`/`Invalid write`, and no `definitely lost`.
- T18 control (measured): `talma_tier18/test/reuse/reuse_fires_clean.talma` through the unchanged seed-derived compiler emits exactly 2 `store.i64` in `mapId` and exits 7.
- T18 fire/control pairs (measured): generic `reuse_generic_fire` emits 2 `store.i64` in `gmap$i64`, `RESULT 10`, `MFL 4 4 0 128`; matched control `reuse_generic_control` emits 0 `store.i64`, `RESULT 10`, `MFL 8 8 0 256` (4 more allocated cells, 128 more requested bytes). JSON-shaped `reuse_json_fire` emits 2 `store.i64` in `jmap`, `RESULT 28`, `MFL 7 7 0 224`; control `reuse_json_control` emits 0 `store.i64`, `RESULT 28`, `MFL 14 14 0 448` (7 more allocated cells, 224 more requested bytes). Output equality holds byte-for-byte; both fire shapes are Valgrind clean; reuse is claimed only for these shapes under the conservative gate.
- Non-fire controls (measured): `reuse_shared_alias_nofire` `RESULT 10` `MFL 8 8 0 256` stores 0; `reuse_escape_nofire` `RESULT 10` `MFL 4 4 0 128` stores 0; `reuse_variant_change_nofire` `RESULT 0` `MFL 4 4 0 128` stores 0; `reuse_multi_param_nofire` `RESULT 14` `MFL 8 8 0 256` stores 0; `reuse_generic_poly_nofire` `RESULT 1` `MFL 9 9 0 288` stores 0 (second instantiation non-fire due to `vtFindByTag` tag lookup); all Valgrind clean. `reuse_buffer_nofire` stores 0, exit 0, `MFL 3 2 1 82`, Valgrind one 40-byte definitely-lost cell (carried c1/c2 helper exception, no invalid read/write); existing `talma_c3/test/arr_rebuild.talma` stores 0, exit 0, `MFL 4 3 1 136`, no invalid read/write. No reuse claim is made for Array/Buffer or the polymorphic second instantiation.
- Compiler inventory: `talma_r8/COMPILER-INVENTORY.md` passes `inventory_check.py` with 139 required source symbols, 142 rows, exact line references against the pinned 12208-line compiler source.
- `bash talma_r8/check-step.sh` exits 0 with final line `all checks passed (.clif size: 1111902 bytes)`; observed local gate duration `real 3m22s` (`201.56 s`) on the recorded host, also recorded in `talma_r8/FREEZE_READINESS.md`. `bash assembler/check-step.sh` exits 0 with `assembler checks passed`; `bash talma_o6/check-platform.sh` exits 0.
- Validator outputs: `python3 talma_r8/test/decision_check.py talma_prereqs/OWNERSHIP-MODEL.md` prints `DECISION CHECK OK`; `python3 talma_r8/test/inventory_check.py talma_r8/COMPILER-INVENTORY.md talma_r7/src/compiler.talma` prints `INVENTORY CHECK OK`; `python3 talma_r5/test/pre_root_check.py --root .` prints `PRE ROOT CHECK OK`; `python3 talma_r8/test/ci_policy.py .github/workflows/ci.yml` prints `CI POLICY OK` for jobs `check` and `platform-arm64`.

## Host conditions, flags, commands, and caps

```
host: Linux 7.3.8-378.current x86_64
distro: Solus 4.9 Serenity
cores: 32
cc: cc (Solus) 15.2.1 20260604
rustc: rustc 1.99.1 (58cf8f9c3 2026-10-13)
ldd: ldd (Solus) 2.44
valgrind: valgrind-3.28.1
perf: perf version 7.3.9
heaptrack: absent
python3: Python 3.14.11
default_stack_limit_before_cap: 16384 KB (ulimit -s)
seed: talma_r8/frozen.clif size=1111902 sha256=2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b
compiler_source: talma_r8/src/compiler.talma lines=12208 size=629075 sha256=f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77
parent_seed: talma_r7/frozen.clif size=1111902 sha256=2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b
compile_caps: ulimit -c 0; ulimit -v 4000000 (4 GB vmem); timeout 60
run_caps: ulimit -c 0; ulimit -v 32000000 (32 GB vmem); timeout 60
```

Exact build/link/compile commands:

```
assembler/target/release/talma_assembler talma_r8/frozen.clif /tmp/r8run/B.o
cc -o /tmp/r8run/B /tmp/r8run/B.o
( ulimit -c 0; ulimit -v 4000000; timeout 60 /tmp/r8run/B \
    -I talma_r8/test/lib -I talma_prereqs/lib \
    -I talma_collections/lib -I talma_stdlib/lib \
    talma_r8/test/<fixture>.talma > /tmp/r8run/<fixture>.clif )
assembler/target/release/talma_assembler /tmp/r8run/<fixture>.clif /tmp/r8run/<fixture>.o
cc -o /tmp/r8run/<fixture> /tmp/r8run/<fixture>.o
( ulimit -c 0; ulimit -v 32000000; timeout 60 /tmp/r8run/<fixture> )
( ulimit -c 0; ulimit -v 32000000; timeout 60 \
    env LD_PRELOAD=/tmp/r8run/r8_mc.so /tmp/r8run/<fixture> )
( ulimit -c 0; ulimit -v 32000000; timeout 60 \
    valgrind --leak-check=full --error-exitcode=99 /tmp/r8run/<fixture> )
```

The gate compiles through the gate-built child B (identical emission to the seed-derived compiler; gate (5) reports `same` and gate (8) passes the fixed point) with the same include roots and compile caps. The interposer is a scratch C `LD_PRELOAD` library counting libc `malloc`, `free`, live blocks, and requested bytes (`MFL <malloc> <free> <live> <bytes>`).

## Ownership, generic, and JSON-shaped fixture details

Every fixture was compiled with the seed-derived compiler B, linked with `cc`, run under the deterministic caps, and checked for exact stdout and exit 0. The exact measured rows:

| fixture | output | exit | interposer line | Valgrind summary |
|---|---|---:|---|---|
| `generic_box_pair.talma` | `RESULT 28` | 0 | `MFL 4 4 0 113` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no `Invalid read`/`Invalid write`, no `definitely lost` |
| `generic_list.talma` | `RESULT 23` | 0 | `MFL 4 4 0 121` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no `Invalid read`/`Invalid write`, no `definitely lost` |
| `generic_tree.talma` | `RESULT 24` | 0 | `MFL 4 4 0 136` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no `Invalid read`/`Invalid write`, no `definitely lost` |
| `owned_map_roots.talma` | `RESULT 19` | 0 | `MFL 42 42 0 1534` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no `Invalid read`/`Invalid write`, no `definitely lost` |
| `owned_set_roots.talma` | `RESULT 5` | 0 | `MFL 14 14 0 550` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no `Invalid read`/`Invalid write`, no `definitely lost` |
| `json_surrogate.talma` | `RESULT 62` | 0 | `MFL 30 30 0 797` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no `Invalid read`/`Invalid write`, no `definitely lost` |
| `compiler_mixed_record.talma` | `RESULT 65` | 0 | `MFL 3 3 0 73` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no `Invalid read`/`Invalid write`, no `definitely lost` |

Coverage details (measured by fixture exit/output, not timing): `generic_box_pair` builds `Box String`, live alias `b1alias b1`, reads both, builds `Box i64` empty value, and builds `Pair String String` with live alias; `generic_list` builds a two-node `GList String` with two live aliases and shared tail, checks both aliases, empty `GNil`, and move-style non-tail `glmove gl2`; `generic_tree` builds a tree with empty `GLeaf`, alias `t1alias`, shared subtree under a second root, move-style non-tail `moved shared`, and checks both old and moved values; `owned_map_roots` covers `Map String i64`, `Map String (Option String)`, `Map String (Result String i64)`, empty lookup, insert, update with duplicate equal key `k1`/`k1b`, persistent old binding `m1`/`m1alias`, shared subtrees, remove hit/absent, equal-key keep-existing behavior; `owned_set_roots` covers `Set String` empty, insert, duplicate equal key `k2`/`k2b`, remove hit/absent, aliases; `json_surrogate` covers `JNull`, `JBool`, `JInt`, `JStr`, empty array (`JArr (JNil JVal 0)`), empty object, nested array/object with owned member-name `String` keys, shared subtree in two object roots, alias `obj1alias`/`arr1alias`, persistent update old binding (`obj1` still 7 after `obj2` new value 9), move-style `arrmove`, inner-scope owner end (`innercheck`), output fold 62; `compiler_mixed_record` constructs `SrcRec` with owned `String` field and raw `ptr`/`len` into caller-owned `malloc` buffer, checks owned length 5 and raw bytes/length, drops inner record while outer raw buffer remains readable, explicitly frees raw buffer with `free`, and checks total 3 allocations/3 frees.

Root separation: `owned_map_roots.talma` and `owned_set_roots.talma` include no local `(data ...)`, no `std/error`, and no `std/sort`; `json_surrogate.talma` includes no `std/map`, `std/set`, `std/error`, or `std/sort` and defines only the JSON surrogate `JVal`/`JList`/`JPair` types; generic and mixed fixtures include no `std/map` or `std/set`. The JSON surrogate uses non-nullary `JNil (mark i64)` to avoid the carried `vtFindByTag` immediate-aware tag collision; a recursive nullary mixed local root is constrained to a separate root and is recorded as a `talma_r9` trigger if a named requirement needs it.

## T18 reuse re-probe

Control compile/run command:

```
( ulimit -c 0; ulimit -v 4000000; timeout 60 /tmp/r8run/B \
    -I talma_r8/test/lib -I talma_prereqs/lib \
    -I talma_collections/lib -I talma_stdlib/lib \
    talma_tier18/test/reuse/reuse_fires_clean.talma > /tmp/r8run/t18ctl.clif )
sed -n '/function %D.*\$\$mapId(/,/^}/p' /tmp/r8run/t18ctl.clif | grep -c 'store.i64'
# observed: 2
# run exit observed: 7
```

Measured CLIF and allocation evidence:

| fixture | function | textual `store.i64` count in function | output | interposer line | Valgrind |
|---|---|---:|---|---|---|
| `reuse_generic_fire.talma` | `gmap$i64` | 2 | `RESULT 10` | `MFL 4 4 0 128` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no invalid read/write, no definitely lost |
| `reuse_generic_control.talma` | `gmap$i64` | 0 | `RESULT 10` | `MFL 8 8 0 256` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no invalid read/write, no definitely lost |
| `reuse_json_fire.talma` | `jmap` | 2 | `RESULT 28` | `MFL 7 7 0 224` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no invalid read/write, no definitely lost |
| `reuse_json_control.talma` | `jmap` | 0 | `RESULT 28` | `MFL 14 14 0 448` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no invalid read/write, no definitely lost |
| `reuse_shared_alias_nofire.talma` | `gmap$i64` | 0 | `RESULT 10` | `MFL 8 8 0 256` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, clean |
| `reuse_escape_nofire.talma` | `escId` | 0 | `RESULT 10` | `MFL 4 4 0 128` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, clean |
| `reuse_variant_change_nofire.talma` | `mapToNil` | 0 | `RESULT 0` | `MFL 4 4 0 128` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, clean |
| `reuse_multi_param_nofire.talma` | `mapAddK` | 0 | `RESULT 14` | `MFL 8 8 0 256` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, clean |
| `reuse_generic_poly_nofire.talma` | `gmap` nested `GList` | 0 | `RESULT 1` | `MFL 9 9 0 288` | `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, clean |
| `reuse_buffer_nofire.talma` | `bufRebuild` | 0 | empty, exit 0 | `MFL 3 2 1 82` | no `Invalid read`/`Invalid write`; one 40-byte definitely-lost cell (carried c1/c2 helper exception) |
| `talma_c3/test/arr_rebuild.talma` | `arrRebuild` | 0 | empty, exit 0 | `MFL 4 3 1 136` | no `Invalid read`/`Invalid write`; carried c1/c2 helper exception recorded |

Output equality: `cmp -s` of `reuse_generic_fire.out` and `reuse_generic_control.out` is equal (`RESULT 10`); `cmp -s` of `reuse_json_fire.out` and `reuse_json_control.out` is equal (`RESULT 28`). Allocation deltas: generic fire has 4 fewer `malloc`/`free` calls and 128 fewer requested bytes than its matched control; JSON fire has 7 fewer calls and 224 fewer requested bytes. A static textual `store.i64` count is not a runtime allocation claim; the claim uses both emitted in-place store evidence and measured interposer allocation change plus clean Valgrind and output equality.

Mechanism and gate notes: `reuse_generic_poly_nofire` is a second instantiation of the same generic `GList` type; `vtFindByTag` returns the first instantiation's variant entry across the variant table, so `armTransmutes` compares the reconstruct constructor name against the other instantiation and rejects GATE-A; emitted stores are 0 and no reuse claim is made. Owner `compiler/reuse tier`; trigger a named tool requirement needing reuse on a second generic/polymorphic instantiation. `Array`/`Buffer` non-fire uses the bare A4 tag-read path `(loadI32 (isub t 4))`, which `paramEscapesFix` does not recognize as the immediate-aware `TIf` tag expression (`isImmediateTagExpr`), so the parameter is classified escaping and GATE-A rejects; owner `compiler/reuse tier`; trigger a named tool requirement needing reuse on Array/Buffer. The one-cell leak in the Array/Buffer non-fire controls is the carried c1/c2 helper-parameter/drop-placement finding (`MFL 5 1 4`, owner `compiler/RC ownership tier`), not a reuse fault; no reuse is claimed.

## Compiler inventory evidence

`python3 talma_r8/test/inventory_check.py talma_r8/COMPILER-INVENTORY.md talma_r7/src/compiler.talma` output:

```
INVENTORY CHECK OK: talma_r8/COMPILER-INVENTORY.md (139 symbols, 142 rows, source 12208 lines sha256 f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77)
```

The inventory covers all eleven compiler data structures, `buf*` and `list*` helpers, RC/string/view/UTF-8/format preludes and injectors, `formsUse*` scans, drop synthesis and placement, borrow fixpoint and masks, T18 reuse detection/rewrite/gates, `vtFindByTag` and immediate-tag paths, top-level externs, raw source-slice lifetime, `readAll`, and `main`, with exact line references and reader/mirror mappings. Known compiler-local gaps recorded without edits: `bufGrow`/`listGrow` old backing-block leaks (source comments lines 779 and 1055), carried `bufPushDec` i64-min defect (lines 971-976), carried c1/c2 helper/drop-placement and CHAMP path-copy findings, `vtFindByTag` cross-type collision and second-instantiation reuse non-fire, and the A4 tag-read Array/Buffer non-fire path.

## Fire-on-fault and before-failing observations

- R8a source/seed identity and mutation: `cmp -s` equal to r7; fixed point (5)/(8) same; source mutation `(defn main` -> `(defn mainMut` and seed mutation `%main` -> `%mainMut` both matched nonempty and were detected.
- R8b decision record: `DECISION CHECK OK`; 12 mutations (section, generic fixture, JSON token, control name, GATE-B, compiler inventory pointer, `talma_r9`, `talma_r10`, falsifier, non-claims, instrument limits, `consumedByTransmute`) all matched nonempty and printed `DECISION CHECK FAIL`.
- R8c inventory: `INVENTORY CHECK OK`; row removal (`vtFindByTag`), reader-field token removal, and line-reference alteration all matched nonempty and printed `INVENTORY CHECK FAIL`.
- R8d ownership positives: exact outputs above, interposer balance/live/`MALLOC > 0`, Valgrind clean on positives when present.
- R8e reuse: control 2 `store.i64` exit 7; fire/control deltas 4 and 7 cells with equal output; non-fire shared/escape/variant/multi-param/poly stores 0 and clean; Array/Buffer stores 0 with recorded carried helper leak.
- R8f before-failing: parent-like path set produced `R8 PRESENCE FAIL`; missing decision record produced `DECISION CHECK FAIL: missing decision record`; missing inventory produced `INVENTORY CHECK FAIL: missing inventory`; r7 tree carries no r8 paths and r7 gate carries no `R8a`/`talma_r8/test` reference.
- R8g ownership release fault: scratch `compiler_mixed_record.talma` with `(free rawp)` replaced by `(iadd 0 0)` compiled/linked, ran exit 0, and interposer showed `MFL 3 2 1 73` (leak detected). Generic alias oracle mutation `(mustEq tie2 9)` -> `8` compiled/linked and exited nonzero. Reuse variant-change mutation `(gCons A h (gmap A t))` -> `(gNil A)` compiled/linked, emitted `store.i64=0`, and failed output/exit. Reuse shared/read-after mutation inserted a read of `xs` after the map, compiled/linked, emitted `store.i64=0`, fell back to `MFL 8 8 0 256` and matched control output `RESULT 10`. Inventory, decision, and CI stale-gate mutations all failed validators. Source/seed identity remained intact. Every mutation matched nonempty; no compile/link failure was accepted as a runtime rejection.
- R8h pins/docs/CI: `CI POLICY OK` for the two jobs; stale `bash talma_r8/check-step.sh` -> `bash talma_r7/check-step.sh` failed with `CI POLICY FAIL`; old-root manifest 33 hashes unchanged; retargeted ledger-rule check passed; all 29 `R8_HASHES` rows match and `FREEZE_READINESS.md` table rows match; r7 gate facts 16459 lines, 964521 bytes, sha256 `a013581a...` unchanged; no new `.talma` under `talma_prereqs/lib/`; r8 source/seed equal r7; no performance claim.

## Instrument availability, results, and limits (instrument limits)

```
instrument limits: the libc interposer counts libc malloc/free calls and requested bytes only and cannot attribute a missing free to a field or observe non-libc storage; Valgrind memcheck cannot see reference-count imbalance that nets to zero and does not cover raw libc backing stores through Talma poison; poison/dec-below-zero/header-guard arms are inherited from prior tiers and run unchanged in the inherited gate; the fixed point measures self-hosting correctness only; perf was not used because r8 records no timing claim; heaptrack is absent; static textual store.i64 counts are not runtime allocation claims; one 40-byte definitely-lost cell in the Array/Buffer non-fire controls is the carried c1/c2 helper-parameter finding, not a positive ownership or reuse-fire fixture; no timing claim, no quiet-machine assertion, and no compile-time scaling set are recorded.
interposer: all seven ownership/generic/JSON/mixed positives show MALLOC == FREE, LIVE == 0, MALLOC > 0 with the exact lines recorded above; generic and JSON reuse fire/control pairs show the measured allocation deltas above; non-fire shared/escape/variant/multi-param/poly controls show MALLOC == FREE, LIVE == 0, MALLOC > 0; Array/Buffer non-fire controls record the carried helper leak line.
valgrind: valgrind-3.28.1 reports ERROR SUMMARY: 0 errors from 0 contexts on all seven ownership positives and all reuse fire/control and clean non-fire controls, with no Invalid read/write and no definitely lost.
inherited_poison_dec: inherited s2 V and s3 U blocks, poison, dec-below-zero, and header-guard fixtures remain green in the inherited gate blocks; r8 adds no compiler or runtime change.
```

No timing, quiet-machine measurement, or performance claim is recorded in r8. The gate is correctness-only with no wall-clock timing assertion. The ownership and reuse probes are not phase-2 tool benchmarks.

## Non-claims

No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool benchmark, no performance claim or timing, no compile-time scaling set, no quiet-machine gate timing assertion, no compiler source/seed/pinned-root/runtime/assembler/driver/old-tier change, no new shared module under `talma_prereqs/lib/std/pre/`, no new `.talma` module under `talma_prereqs/lib/`, no surface decision, no concurrency or region/bulk-lifetime work, and no general-purpose feature.
