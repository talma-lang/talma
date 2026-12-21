# Deep-stack-safety strategy

**Status:** frozen by `talma_r7`. This file freezes the deep-stack-safety decision for the representation and sequencing prerequisite arc in `talma_prereqs/ARC-PROPOSAL.md` §7 and §8.2 `talma_r7`. It is a decision and probe tier; it changes no compiler source, seed, pinned root, runtime, assembler, driver, or old tier. No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool, no concurrency or region work, no general-purpose feature, and no new `.talma` module under `talma_prereqs/lib/` is added. `talma_r7/src/compiler.talma` (12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`) and `talma_r7/frozen.clif` (1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`) are byte-identical copies of the r6 source and seed. No performance claim and no compile-time scaling set are recorded.

**Evidence labels.** A claim is `(measured)` when it names the command, instrument, conditions, and output; `(derived)` when it names premises and the step; `(hypothesis)` when it names the observation that would settle it. Load-bearing claims carry a falsifier. Exact run lines, MFL lines, Valgrind summaries, commands, and instrument limits are in `talma_r7/RESULTS.md` and `talma_r7/FREEZE_READINESS.md`.

## 1. Status and scope

This record settles the deep-stack-safety strategy for the four named tool requirements `bdu`, `bjq`, `bfd`, and `bgrep` using caged deep-nesting probes at a fixed depth ladder. The tier is a decision and probe tier. `talma_r7/src/compiler.talma` and `talma_r7/frozen.clif` are byte-identical to the r6 copies; no compiler source, seed, pinned root, runtime, assembler, driver, or old tier changes are made. Frozen prerequisite records, the five prototype modules plus README under `talma_prereqs/lib/std/pre/`, `talma_r6/`, `talma_r5/`, older tiers, `assembler/`, `talma_build.sh`, and archived paths are unchanged. The only new module is the fixture-local probe helper `talma_r7/test/lib/std/deepwork.talma` (`std/deepwork`), which is not under `talma_prereqs/lib/` and has no name collision with an existing `std/*` or `std/pre/*` module.

No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool benchmark, and no performance claim or compile-time scaling set are part of this record. `STATE.md` is unchanged from `main` (`Open findings: None.`); the r7 gate dependency fix removes inherited R3c assertions on the merge-maintained ledger file so gates assert only on committed tier records, code, and fixtures. No compiler behavior change is made.

Falsifier for the scope claim: any diff to a compiler source, seed, pinned root, frozen prerequisite record, old-tier file, `talma_prereqs/lib/std/pre/` file, `assembler/`, or archived path caused by r7, or any new `.talma` file under `talma_prereqs/lib/`.

## 2. Named tool requirements and surrogate shapes

The named tool requirements are `bdu` deep directory walks and accumulation, `bjq` deeply nested JSON objects/arrays, `bfd` deep path and error data, and `bgrep` deep input boundaries. The probe fixtures commit one surrogate shape per requirement at depth `d`, with 0-based index `i` in `[0, d)`. All methods fold the same two `i64` values `(count, sum)`, so the success line `RESULT <shape> <depth> <count> <sum>` is byte-comparable across `rec`, `work`, `flat`, and `bounded`.

| shape | surrogate | payload formula | count | sum |
|---|---|---|---|---|
| `bdu` | depth-`d` directory/entry chain | `size(i) = 1000 + (i mod 8)`, `plen(i) = 1 + (i mod 5)` | `d` | `sum(size(i) + plen(i))` |
| `bjq` | depth-`d` alternating object/array wrapper chain | `value(i) = 10 + (i mod 13)`, `klen(i) = 1 + (i mod 3)`; object for even `i`, array for odd `i` | `d` | `sum(value(i))` |
| `bfd` | depth-`d` path-segment/error-record chain | `segLen(i) = 2 + (i mod 5)`, `errCode(i) = 3 + (i mod 4)` | `d` | `sum(segLen(i) + errCode(i))` |
| `bgrep` | depth-`d` match/chunk boundary chain | `matchFlag(i) = 1` for even `i` else `0`, `checksum(i) = 1 + (i mod 251)` | `sum(matchFlag(i))` | `sum(checksum(i))` |

The `work` and `bounded` representations use 32-byte raw heap nodes (`a` at +0, `b` at +8, `next` pointer at +16, `kind` at +24; `kind = 0` is the end sentinel, `kind = 1` is a payload node except `bjq` object `2` and array `3`). Raw nodes have explicit iterative release and no automatic RC drop recursion. The `flat` representation stores three `i64` slots `(a, b, kind)` per depth index in one `malloc` table with explicit `free`. The `build` and `drop` observation modes construct a per-shape recursive ADT with a non-nullary end variant and payload variants, so the compiler's automatic recursive drop walker is exercised; the construction uses non-tail recursion `mk`.

All arithmetic is `i64`-safe through depth 1048576. The largest sum is `bdu` at 1055391742, below `2^31`; the packed pair `count * 2^32 + sum` stays below `2^53`.

Expected output formats are fixed:

- success: `RESULT <shape> <depth> <count> <sum>` with exit `0`
- bounded over limit `L = 4096`: `LIMIT <shape> <depth> 4096` with exit `64`
- build observation: `BUILD <shape> <depth> <count> <sum>` with exit `0`
- drop observation: `DROPPED <shape> <depth> <count> <sum>` with exit `0`

No JSON parser or serializer is implemented; `bjq` is a wrapper/value-chain surrogate only.

## 3. Options and selected strategy

The options from `talma_prereqs/ARC-PROPOSAL.md` §7 are:

- option (a): explicit worklist or flat walker iteratively processing nested data with a caller/stack buffer or heap list;
- option (b): frame-eliminated continuations, which require compiler work;
- option (c): bounded recursion with an explicit depth limit and a recorded `Error`/`SizeLimit` or documented sentinel and exit bound.

Selected option: option (a), explicit heap worklist or flat iterative walker with explicit release, plus bounded recursion (option (c)) as the fallback for nested ADT operations. Option (b) is deferred to the conditional `talma_r9` trigger. The exact selected contract is:

1. Tool-library data uses a flat depth-indexed table or raw explicit-release nodes with an iterative tail-recursive walker/worklist; input depth never drives non-tail recursion. `work` is an explicit heap worklist of `(d+1)` pointer slots over a raw nested chain; `flat` is a single `malloc` table of `(3*d + 1)` `i64` slots; both release every allocation explicitly.
2. Nested ADT operations are bounded by an explicit `depth >= 4096` guard checked before descent, with the sentinel check first so `d = 4096` succeeds. The overflow path returns a documented sentinel `-1`, prints `LIMIT <shape> <depth> 4096`, and exits `64` with no crash.
3. Automatic recursive drop of nested ADT chains is observed by `build` and `drop` modes. The r7 disposition is flat representation/worklist for tool libraries and bounded depth guard for nested ADT operations. A conditional `talma_r9` trigger covers an iterative drop walker or explicit-release flat representation only if a named tool requirement needs unbounded nested ADT release.

Rationale from the measured matrix: `work` and `flat` return identical `RESULT` lines and exit `0` at every recorded ladder rung through 1048576, including depth 65536, with `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, and clean Valgrind on the representative depths. The non-tail recursive baseline `rec` succeeds through depth 65536 and fails by stack overflow (`139`) at depth 262144 and 1048576 under the 8 MB run stack cap, so absence of failure at shallow rungs is not stack safety. `bounded` succeeds through depth 4096 and exits `64` at 4097 and deeper. Option (a) with the bounded fallback meets the recorded output, depth, and cap bounds for all four surrogates; option (b) is not required by the measured evidence.

Falsifier for the selection: a recorded ladder rung where `work` or `flat` crashes, exceeds the stack/vmem/time cap, changes output, or leaks under instruments; a bounded rung where `d = 4096` fails or `d = 4097` succeeds; or a named tool requirement that cannot be met by option (a) plus the bounded guard without a compiler change.

## 4. Depth ladder and caps

Recorded before running the caged probe matrix:

- Depth ladder: `0, 1, 16, 256, 4096, 4097, 65536, 262144, 1048576`. The required coverage is `0, 1, 16, 256, 4096, 4097, 65536`; `262144` and `1048576` are recorded escalation rungs so the non-tail recursive baseline is required to fail under the 8 MB stack cap instead of being inferred from absence of failure at 65536.
- Compile caps: `ulimit -c 0; ulimit -v 4000000; timeout 60` (4 GB vmem, 60 s per compile).
- Run caps: `ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60` (32 GB vmem, 8 MB stack, 60 s per run).
- Host and kernel: `uname -srm` = `Linux 7.3.8-378.current x86_64`; Solus 4.9 Serenity; 32 cores.
- Toolchain and instruments: `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1`; `ldd (Solus) 2.44`; `valgrind-3.28.1`; `perf version 7.3.9`; `heaptrack` absent; `Python 3.14.11`.
- Default stack limit before capping: `ulimit -s` = 16384 KB. The run cap sets 8192 KB (8 MB), below the host default.

Falsifier for the cap record: a run outside the recorded caps, a different default stack limit hidden by the cap, or a ladder rung evaluated only at a shallower depth than recorded.

## 5. Probe matrix and output or failure bounds

Methods are passed as `argv[1]` (`rec`, `work`, `flat`, `bounded`, `build`, `drop`) and decimal depth as `argv[2]`. The matrix runs every shape (`bdu`, `bjq`, `bfd`, `bgrep`) at every recorded ladder rung.

| method | representation | expected output and failure bound |
|---|---|---|
| `rec` | raw nested chain; non-tail recursive walk without a guard | exact `RESULT` line and exit `0` at shallow/medium rungs; measured success through `65536` and measured failure exit `139` at `262144` and `1048576` under the 8 MB stack cap; failure class is nonzero stack-overflow signal or cap timeout (`139`, `134`, `135`, or `124`), never success and never `136` |
| `work` | raw nested chain; explicit heap worklist of `(d+1)` pointer slots; tail-recursive loop; explicit iterative release | exact `RESULT` line and exit `0` at every ladder rung including `65536`, `262144`, and `1048576`; no output change relative to formula |
| `flat` | flat depth-indexed `malloc` table of `(3*d + 1)` `i64` slots; iterative fill and walk; explicit `free` | exact `RESULT` line and exit `0` at every ladder rung including `65536`, `262144`, and `1048576`; single `malloc`/`free` pair per run |
| `bounded` | raw nested chain; recursive walk with `depth >= 4096` checked before descending into a payload node and sentinel check first; explicit iterative release | exact `RESULT` line and exit `0` for `d <= 4096`; `LIMIT <shape> <depth> 4096` and exit `64` at depth 4097 and every deeper rung, with no crash (not `128+signal`, not `134`/`135`/`136`) |
| `build` | nested ADT chain constructed by non-tail `mk`, then `exit 0` before scope-end drop | exact `BUILD` line and exit `0` where construction fits; measured exit `139` at `262144` and `1048576` with no line, recording construction stack failure |
| `drop` | nested ADT chain constructed by non-tail `mk`, scope ended so automatic recursive drop runs, then `DROPPED` line | exact `DROPPED` line and exit `0` where construction and release fit; measured exit `139` at `262144` and `1048576` with no line because construction fails before release |

Boundary and failure coverage: empty depth `0`, one-level `1`, shallow `16`, medium `256`, limit `4096`, limit+1 `4097`, original deepest rung `65536`, escalation rungs `262144` and `1048576`, and the cap-exhaustion/timeout class `124` accepted only as a cap failure class. Positive equality: for every shape and depth where `rec` or `bounded` succeeds, `work` and `flat` return the identical count and sum and match the formula. Instrument positives are `work`, `flat`, and `bounded` within limit: `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`; requested bytes for `work` and `flat` at representative depths are recorded in `talma_r7/RESULTS.md`. Valgrind memcheck runs on representative depths depth 16, depth 256, and depth 4096 for each shape and successful method, with `ERROR SUMMARY: 0 errors`, no `Invalid read`/`Invalid write`, and no `definitely lost`; depth 65536 under Valgrind is recorded or skipped with the instrument/cap limit stated. Crash and guard-failure probes are exit-code arms only and are not interposer/Valgrind-clean arms.

Falsifier for the matrix: a caged depth in the ladder crashes `work` or `flat`, exceeds the recorded stack or memory cap, or returns output outside the recorded formula bound; `rec` succeeds at the deepest rung; `bounded` returns success at 4097 or crashes instead of exit `64`.

## 6. Nested ADT construction/release observation

The per-shape `build` and `drop` modes isolate nested ADT construction from traversal and automatic RC drop. Both modes construct the same nested ADT chain with non-tail `mk`; `build` calls `exit 0` after emitting `BUILD` so scope-end drop is bypassed, while `drop` returns through scope end so the synthesized recursive `talmaDrop` walker runs, then emits `DROPPED`.

Measured result: `build` and `drop` both exit `0` with exact `BUILD`/`DROPPED` lines at every ladder rung through `65536` for all four shapes; `drop` is interposer-clean at representative construction rungs (recorded in `talma_r7/RESULTS.md`). At `262144` and `1048576`, both `build` and `drop` fail with exit `139` and no output line for all four shapes, so the non-tail `mk` construction recursion fails before scope-end release and before the `DROPPED` line. No automatic recursive drop overflow was observed at a rung where construction succeeded: at `65536` the recursive drop walker survived, and construction fails at the next recorded rung. The measured boundary is therefore construction stack failure at `>=262144`, with no isolated deep drop failure within the recorded ladder.

R7 disposition: flat representation and explicit-release worklist for tool libraries; bounded depth guard (`L = 4096`) for nested ADT operations. The conditional `talma_r9` trigger for an iterative drop walker or explicit-release flat representation remains recorded for a named tool requirement that needs unbounded nested ADT release. No compiler change is made.

Falsifier for the "no isolated deep drop failure" claim: a clean iterative nested ADT construction at depth at least `262144` that succeeds under the 8 MB cap while its automatic recursive drop overflows before `DROPPED`, or a recorded rung where `build` succeeds and `drop` crashes or omits `DROPPED`. The related carried `compiler/RC ownership tier` finding on heap-data helper parameter and drop-placement behavior (`MFL 5 1 4`) is not changed or claimed fixed by this observation.

## 7. Worklist and bounded-recursion contracts

The fixture-local helper module `talma_r7/test/lib/std/deepwork.talma` (`std/deepwork`) provides the probe-local helpers. Public mutability is none; the module is fixture-local under `talma_r7/test/lib/`, not under `talma_prereqs/lib/`, and exports no public API for item 5. Names and signatures as built:

- `dwMethod ((argc i64) (argv ptr)) i64` and `dwDepth ((argc i64) (argv ptr)) i64`: argument decode; returns `-1` on invalid input.
- `dwBuildRaw ((shape i64) (i i64) (d i64) (acc ptr)) ptr`: tail-recursive raw-node chain construction with an end sentinel.
- `dwFreeRaw ((cur ptr)) i64`: tail-recursive explicit release of raw nodes.
- `dwPackRec ((shape i64) (cur ptr)) i64`: non-tail recursive baseline without a guard.
- `dwWorkWalk ((shape i64) (wl ptr) (sp i64) (pack i64)) i64`, `dwRunWork ((shape i64) (d i64)) i64`: explicit heap worklist push/pop/visit loop with tail recursion and explicit release.
- `dwFlatFill ((shape i64) (tbl ptr) (i i64) (d i64)) i64`, `dwFlatWalk ((shape i64) (tbl ptr) (i i64) (d i64) (pack i64)) i64`, `dwRunFlat ((shape i64) (d i64)) i64`: flat depth-indexed table fill/walk with one explicit `free`.
- `dwPackBound ((shape i64) (cur ptr) (depth i64) (limit i64)) i64`, `dwRunBounded ((shape i64) (d i64)) i64`: recursive walk with sentinel check first and `depth >= limit` guard before descent; `limit = 4096`.
- `dwRunRaw ((shape i64) (method i64) (d i64)) i64`: dispatch for `rec`, `work`, `flat`, `bounded`.
- `dwA`, `dwB`, `dwKindFor`, `dwPackOne`, `dwExpectedPack`: deterministic surrogate payload and count/sum fold.
- `dwEmitResult`, `dwEmitLimit`, `dwEmitBuild`, `dwEmitDropped`: fixed output line writers.

Loop and stack safety rules: no non-tail recursion on input depth in `work`, `flat`, or `bounded`; those drivers use tail-recursive loops with explicit worklist/table state; the bounded guard compares `depth >= limit` without arithmetic overflow (`depth` increments from 0 to at most `limit`) and checks the end sentinel first so `d = 4096` succeeds; the failure channel is the documented sentinel `-1` from the recursive guard, the `LIMIT <shape> <depth> 4096` line, and exit code `64`. The recursive baseline `rec` deliberately uses non-tail recursion without a guard and is expected to fail at the recorded deep rungs.

Derived bounds:

- `(derived)` `work`: premises are one 32-byte raw node per depth plus one sentinel, one `(d+1) * 8` byte worklist, one visit per node, and one explicit free per node; step is the tail-recursive worklist loop and release loop, so `O(n)` time and `O(n)` heap/auxiliary space with explicit release. Falsifier: requested bytes are not linear in `d`, visits are not `d`, or interposer shows `MALLOC != FREE` or `LIVE != 0`.
- `(derived)` `flat`: premises are one `malloc` of `(3*d + 1) * 8` bytes, `d` fill iterations, `d` walk iterations, and one `free`; step is the iterative fill/walk, so `O(n)` time and `O(n)` flat storage with explicit release. Falsifier: table bytes are not `24*d + 8`, walk iterations are not `d`, or release is omitted.
- `(derived)` `bounded recursion`: premises are at most `limit = 4096` recursive payload levels and iterative release of all `d` nodes; step is the guard before descent, so `O(limit)` stack with clean failure (`exit 64`, sentinel `-1`) beyond `limit`, and `O(d)` heap. Falsifier: recursion depth exceeds `limit`, `d = 4096` returns the sentinel, or `d = 4097` returns success.
- `(derived)` recursive baseline: premises are one non-tail call per payload node; step is standard stack-frame accumulation, so `O(depth)` stack. Falsifier: recorded `rec` succeeds at `1048576` under the 8 MB stack cap or its stack use is constant in depth.

## 8. Compiler-change trigger and `talma_r9`

No compiler change occurs in r7. The recorded trigger for the conditional `talma_r9` tier is: a named tool requirement (`bdu`, `bjq`, `bfd`, or `bgrep`) cannot meet the recorded output, depth, and cap bounds with the worklist/flat-walker contract plus bounded guard, for example because it requires unbounded nested ADT release through an iterative drop walker, frame-eliminated continuations, or a compiler depth/limit feature. Minimal reproducer for the nested ADT release observation is the committed `drop`/`build` modes in `talma_r7/test/{bdu_deep,bjq_deep,bfd_deep,bgrep_deep}.talma`: construction and automatic drop succeed through depth `65536` and construction fails with exit `139` at `262144`, so no rung yet isolates an automatic drop overflow; a clean iterative nested ADT build at `>=262144` would be the reproducer if the compiler drop-placement limitation is lifted.

Trigger decision: does not fire for r7. All four named surrogates meet the recorded output, depth, and cap bounds at every ladder rung using `work`/`flat` plus the bounded recursion guard (`bounded` succeeds through 4096 and exits `64` at 4097 and deeper; `work` and `flat` succeed through 1048576). No compiler continuation/limit feature is required by the measured evidence. Because the trigger does not fire, no new compiler-related finding is appended to `STATE.md`; the conditional trigger is recorded here and in `talma_r7/FREEZE_READINESS.md`. The carried `compiler/RC ownership tier` findings remain open and owned as recorded.

Falsifier for the trigger decision: a named surrogate cannot satisfy the formula output, ladder rungs, or caps with the work/ flat/bounded contract, or a future named tool requirement needs unbounded nested ADT drop/continuations beyond the recorded bounds.

## 9. `talma_r10` registry amendment fields

No edit is made to `talma_prereqs/STRUCTURE-REGISTRY.md` in r7. For `talma_r10` consolidation, the proposed registry amendment rows use these fields:

| field | proposed row |
|---|---|
| role | explicit worklist and flat-walker prototype helpers and bounded depth guard for deep-stack-safety probes |
| name contract | fixture-local helper `std/deepwork` at `talma_r7/test/lib/std/deepwork.talma`; exported probe-local names `dwRunRaw`, `dwPackRec`, `dwWorkWalk`, `dwRunWork`, `dwFlatWalk`, `dwRunFlat`, `dwPackBound`, `dwRunBounded`, `dwBuildRaw`, `dwFreeRaw`, `dwBuildChain`, `dwPackOne`, `dwExpectedPack`, `dwMethod`, `dwDepth`, `dwEmitResult`, `dwEmitLimit`, `dwEmitBuild`, `dwEmitDropped`; public mutability none; no item 5 public API |
| algorithm verdict | selected option (a): explicit heap worklist or flat depth-indexed table with tail-recursive walk and explicit release, plus bounded recursion limit `4096` and sentinel/exit `64` failure channel; option (b) continuations deferred to conditional `talma_r9` |
| evidence | measured caged matrix in `talma_r7/RESULTS.md` at ladder `0, 1, 16, 256, 4096, 4097, 65536, 262144, 1048576`; `work` and `flat` exact output and exit `0` through 1048576; `bounded` exit `0` through 4096 and exit `64` at 4097 and deeper; `rec` failure `139` at 262144 and 1048576 under 8 MB stack cap; interposer `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`; Valgrind clean on representative depths |
| replacement trigger | a named tool requirement cannot meet the recorded depth/output/cap bounds with the worklist/flat-walker contract plus bounded guard, or a compiler `talma_r9` tier adds iterative drop/continuation support that changes the selected contract; owner `talma_r10` registry amendment or later bounded tier |

Falsifier for the registry amendment proposal: a missing field, a name contract absent from the fixture-local module, or a public API/mutability claim not supported by the measured fixtures.

## 10. Falsifiers and non-claims

§7 falsifiers recorded explicitly: a caged depth in the ladder crashes the process, exceeds the recorded stack or memory cap, or returns output outside the recorded formula bound; a worklist or flat prototype changes output or leaks under instruments; or a chosen strategy needs a compiler change not bounded in `talma_r9`. Each has a negative test in `talma_r7/check-step.sh`: `rec` failure and bounded guard exit `64` are pinned, output equality and formula are pinned across all four shapes and methods, interposer balance/live and Valgrind summaries are pinned, and the bounded/work/flat fault arms mutate the helper and require output or limit-boundary failure.

Instrument limits: the libc interposer counts `malloc`/`free` calls and requested bytes only and cannot attribute a missing free to a field or see non-libc storage; Valgrind memcheck cannot see reference-count imbalance that nets to zero and does not cover raw libc backing stores through Talma poison; the fixed point measures self-hosting correctness only; `perf` is not used because r7 records no timing claim; `heaptrack` is absent; crash and guard-failure probes are exit-code arms only and are not interposer- or Valgrind-clean; the 60 s run/compile cap means a timeout class `124` is a cap failure, not a stack measurement; Valgrind cells at depth `65536` are recorded or skipped within the cap and the skip limit is stated in `talma_r7/RESULTS.md`.

Non-claims: no item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool benchmark, no performance claim or timing, no compile-time scaling set, no quiet-machine gate assertion, no compiler change, no new shared module under `talma_prereqs/lib/std/pre/`, no new `.talma` module under `talma_prereqs/lib/`, no surface decision, no concurrency or region/bulk-lifetime work, and no general-purpose feature. The surrogate fixtures are not phase-2 tool benchmarks, and the derived bounds above are not measured timings.
