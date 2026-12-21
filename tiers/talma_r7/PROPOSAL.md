# talma_r7 proposal: deep-stack-safety strategy

As-built proposal, probe, and decision tier for `talma_prereqs/ARC-PROPOSAL.md` §7 and §8.2 `talma_r7`. Baseline `main` is `9e28cba980e367f315571d6fd9386eb4293881cd`. Parent seed `talma_r6/frozen.clif` is 1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`; parent compiler source `talma_r6/src/compiler.talma` is 12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`. Parent gate facts: `talma_r6/check-step.sh` is 15972 lines, 930298 bytes, sha256 `dbc8c09289ca19744c8da86d4124eee15fbf4f72140384484b552a6ae8459f2b`.

`talma_r7/src/compiler.talma` and `talma_r7/frozen.clif` are byte-identical copies of the r6 source and seed (`cmp -s` exit 0; recorded hashes and sizes above). No compiler, seed, pinned-root, runtime, assembler, driver, or old-tier edit is made. The frozen decision record is `talma_prereqs/DEEP-STACK.md`. The tier adds no item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool benchmark, no performance claim, and no compile-time scaling set.

**Evidence labels.** A claim is `(measured)` when it names the command, instrument, conditions, and output; `(derived)` when it names premises and the step; `(hypothesis)` when it names the observation that would settle it. Load-bearing claims carry a falsifier.

## Scope and baseline

Scope as built: `talma_r7/{src/compiler.talma,frozen.clif,PROPOSAL.md,RESULTS.md,FREEZE_READINESS.md,check-step.sh,R7_HASHES,test/}`, `talma_prereqs/DEEP-STACK.md`, `.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`, `archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, and `docs/TOOL_LANGUAGE_PLAN.md`. `STATE.md` is unchanged from `main` (`Open findings: None.`). Frozen prerequisite records, `talma_prereqs/lib/std/pre/`, old roots, `talma_r6/`, `talma_r5/`, older tiers, `assembler/`, `talma_build.sh`, and archived paths are unchanged. No new `.talma` module is added under `talma_prereqs/lib/`; the probe helper is fixture-local at `talma_r7/test/lib/std/deepwork.talma` (`std/deepwork`), with no collision with an existing `std/*` or `std/pre/*` name.

### Gate dependency fix

Main CI failed on post-merge ledger commits (`docs: update development ledger`) that set `STATE.md` `Open findings` back to `None.`, because inherited R3c asserted on `$ROOT/STATE.md`. The folded r7 gate fix removes the ledger dependency at its root: the diagnostic measured-line loop now iterates only `"$R3RESULTS" "$R3FREEZE"` (keeping the `MFL 5 1 4` check on both `talma_r3/RESULTS.md` and `talma_r3/FREEZE_READINESS.md`); when `R3L -gt 0` it checks the owner string `compiler/RC ownership tier` in `$R3RESULTS` and `$R3FREEZE` instead of `STATE.md`, with the failure message naming the r3 record; and the gate carries the rule comment that gates assert on committed tier records, code, and fixtures, never on ledger files whose contents are maintained by the merge process (`STATE.md`). R7f enforces that rule on non-comment gate lines. `STATE.md` is reverted to `origin/main` with `Open findings: None.` and no `Updated`/merge-row change or trailing blank line.

## Named tool requirements and surrogate shapes

The four surrogate shapes cover the named tool requirements: `bdu` deep directory walks, `bjq` deeply nested JSON, `bfd` deep path and error data, and `bgrep` deep input boundaries. Each fixture builds a depth-`d` chain with 0-based index `i` in `[0, d)`. Every method folds the same two integers `(count, sum)`, so `rec`, `work`, `flat`, and `bounded` are byte-comparable on the success line `RESULT <shape> <depth> <count> <sum>\n`.

| shape | surrogate record and payload | count | sum |
|---|---|---|---|
| `bdu` | directory entry: `size(i) = 1000 + (i mod 8)`, `plen(i) = 1 + (i mod 5)` | `d` | `sum(size(i) + plen(i))` |
| `bjq` | alternating object/array wrapper: scalar `value(i) = 10 + (i mod 13)`, key length `klen(i) = 1 + (i mod 3)`; wrapper kind alternates object for even `i`, array for odd `i` | `d` | `sum(value(i))` |
| `bfd` | path segment/error record: `segLen(i) = 2 + (i mod 5)`, `errCode(i) = 3 + (i mod 4)` | `d` | `sum(segLen(i) + errCode(i))` |
| `bgrep` | match/chunk boundary record: `matchFlag(i) = 1` for even `i` else `0`, `checksum(i) = 1 + (i mod 251)` | `sum(matchFlag(i))` | `sum(checksum(i))` |

The `work` and `bounded` representations use raw heap nodes of 32 bytes (`a` at +0, `b` at +8, `next` pointer at +16, `kind` at +24, with `kind = 0` for the end sentinel and `kind = 1` for payload nodes except `bjq` object `2` and array `3`). Raw nodes have explicit iterative release and no automatic RC drop recursion. The `flat` representation stores three `i64` slots `(a, b, kind)` per depth index in one `malloc` table with explicit `free`. The nested ADT observation modes (`build` and `drop`) construct a per-shape recursive ADT with a non-nullary end variant (`End` carries a marker `i64`) and payload variants, so the compiler's automatic recursive drop walker is exercised; the construction uses non-tail recursion `mk`.

All arithmetic is `i64`-safe at depth 1048576: the largest sum is `bdu` at 1055391742, below `2^31`, and the packed pair `count * 2^32 + sum` stays below `2^53`.

Output line formats:

- success: `RESULT <shape> <depth> <count> <sum>`
- bounded over limit `L = 4096`: `LIMIT <shape> <depth> 4096` with exit code `64`
- build observation: `BUILD <shape> <depth> <count> <sum>` with exit code `0`
- drop observation: `DROPPED <shape> <depth> <count> <sum>` with exit code `0`

## Probe matrix and expected output/failure bounds

Pre-stated before running the caged probe matrix. Methods are passed as `argv[1]` (`rec`, `work`, `flat`, `bounded`, `build`, `drop`) and depth as `argv[2]` decimal.

| method | representation | expected result |
|---|---|---|
| `rec` | raw nested chain, non-tail recursive walk without a guard | exact `RESULT` line and exit `0` at shallow/medium rungs through 4096 (and through 65536 if the frame fits); expected stack failure at or beyond the recorded 4096 boundary and required failure at the deepest rung 1048576; failure class is stack-overflow signal or timeout (`139`, `134`, `135`, or `124`), not success |
| `work` | raw nested chain, explicit heap worklist of `(d+1)` pointer slots, tail-recursive loop, explicit iterative release | exact `RESULT` line and exit `0` at every ladder rung including 1048576 |
| `flat` | flat depth-indexed `malloc` table of `3*d + 1` `i64` slots, iterative fill and walk, explicit `free` | exact `RESULT` line and exit `0` at every ladder rung including 1048576 |
| `bounded` | raw nested chain, recursive walk with guard `depth >= 4096` checked before descending into a payload node and sentinel checked first; explicit iterative release | exact `RESULT` line and exit `0` for `d <= 4096`; at `d = 4097` and every deeper rung, `LIMIT` line and exit `64` with no crash (not `128+signal`, not `134`/`135`/`136`) |
| `build` | nested ADT chain constructed by non-tail `mk`, then `exit 0` before scope-end drop | exact `BUILD` line and exit `0` at depths where construction fits; observed failure records construction stack failure |
| `drop` | nested ADT chain constructed by non-tail `mk`, scope ended so automatic recursive `talmaDrop` runs, then `DROPPED` line | exact `DROPPED` line and exit `0` at depths where construction and release fit; failure before the `DROPPED` line with `build` also failing records construction failure; failure after construction and before `DROPPED` would record automatic drop recursion failure |

Boundary and failure coverage: empty depth `0`, one-level `1`, shallow `16`, medium `256`, limit `4096`, limit+1 `4097`, deepest original ladder `65536`, and recorded escalation rungs `262144` and `1048576` if the non-tail recursive baseline survives `65536` under the 8 MB stack cap. Expected failure classes: recursive baseline signal failure; bounded guard exact exit `64`; work/flat never fail on the ladder; instrument/fault arms are separate.

## Depth ladder and caps recorded before running

Depth ladder: `0, 1, 16, 256, 4096, 4097, 65536, 262144, 1048576`. The recorded ladder includes the required `0, 1, 16, 256, 4096, 4097, 65536` rungs and the escalation rungs `262144` and `1048576` so the non-tail recursive baseline is required to fail rather than being inferred from absence of failure at 65536.

Compile caps: `ulimit -c 0; ulimit -v 4000000; timeout 60` (4 GB vmem, 60 s).

Run caps: `ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60` (32 GB vmem, 8 MB stack, 60 s).

Host conditions recorded before running: `uname -srm` = `Linux 7.3.8-378.current x86_64`; Solus 4.9 Serenity; 32 cores; `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1`; `ldd (Solus) 2.44`; `valgrind-3.28.1`; `perf version 7.3.9`; `heaptrack` absent; `Python 3.14.11`. Default stack limit before capping: `ulimit -s` = 16384 KB. The run cap sets 8192 KB (8 MB), below the host default; the default is recorded so the cap and host condition are separable.

Instrument plan: interposer counts libc `malloc`/`free`/live/requested bytes (`MFL <malloc> <free> <live> <bytes>`). Positive methods `work`, `flat`, and `bounded` within limit are run at every ladder success rung under the interposer and require `MALLOC == FREE`, `LIVE == 0`, and `MALLOC > 0`; requested bytes are recorded at representative depths. Valgrind memcheck runs on representative depths `16`, `256`, and `4096` for each shape and each successful method (`rec`, `work`, `flat`, and `bounded` within limit), requires `ERROR SUMMARY: 0 errors`, no `Invalid read`/`Invalid write`, and no `definitely lost`; depth `65536` under Valgrind is attempted and recorded, or skipped with the instrument/cap limit stated. Crash and guard-failure probes (`rec` failures, `bounded` over limit) are exit-code arms only and are not run as interposer/Valgrind-clean arms. No wall-clock timing assertion or performance claim is made.

## Planned decision

The planned decision is option (a): explicit worklist or flat walker iteratively processing nested data with an explicit heap worklist/table and explicit release, plus bounded recursion (option (c)) with explicit depth limit `L = 4096` as the fallback for nested ADT operations. Selected option: option (a). Option (b), frame-eliminated continuations, requires compiler work and is deferred to the conditional `talma_r9` trigger, which fires only if a named tool requirement cannot meet the recorded output, depth, and cap bounds with the worklist/flat-walker contract plus bounded guard. Nested ADT construction and automatic drop are observed in `build` and `drop` modes; if automatic recursive drop overflows the stack at a ladder rung, the record states the measured finding with minimal reproducer, owner (`compiler/RC ownership tier`), and a `talma_r9` trigger for an iterative drop walker or explicit-release flat representation, with r7 disposition flat/worklist for tool libraries and bounded guard for nested ADT operations. The bounded guard exits with exit 64 beyond the limit; the non-tail recursive baseline failure class is expected to be exit 139 under the 8 MB stack cap, and the proposed `talma_r10` registry amendment fields are recorded in `talma_prereqs/DEEP-STACK.md` §9. No compiler source or seed is changed in r7.

## Gate plan as built

`talma_r7/check-step.sh` copies the r6 gate body with documented header/current-path adaptations and appends R7a-R7f before the final size line. The standard chain builds parent P (r6) from `talma_r6/frozen.clif`, P emits r7 source to `clif_A`, A emits to `clif_B`, B emits to `clif_C`; gate (5) reports `same` and gate (8) is the hard fixed point `clif_B == clif_C`.

- **R7a:** source/seed identity to r6, fixed point (5)/(8), self-reproduction, zero marker/prelude, no top-level `use`/`export`, source/seed mutation arms with match-nonempty assertions, and exact fixture list coverage.
- **R7b:** `decision_check.py` positive output `DECISION CHECK OK`, plus record mutations removing/altering required sections and ladder/cap/shape/method/bounded/drop/`talma_r9`/falsifier/non-claim tokens requiring `DECISION CHECK FAIL`.
- **R7c:** compile helper and all four shape fixtures with child B and fixed include roots; run the recorded ladder and methods under exact caps; verify formula outputs and equality; assert recursive failure class at the recorded deeper rungs; assert bounded guard exit `64` at limit+1 and deeper and exit `0` through limit; interposer balance/live/bytes on positives; Valgrind clean on required representative positives; build/drop observation arms; `pre_root_check.py` `PRE ROOT CHECK OK`; fixture list exact coverage.
- **R7d:** before-failing against parent r6: r6 tree lacks `DEEP-STACK.md`, r7 records, fixtures, validators, and helper; scratch parent-like presence check fails with `R7 PRESENCE FAIL`; `decision_check.py` on missing record prints `DECISION CHECK FAIL: missing decision record`; r6 gate has no R7 references.
- **R7e:** fire-on-fault arms on scratch helper/fixture copies: worklist push/pop/visit mutation; flat walker index/bounds mutation; flat release branch mutation; bounded guard mutation (`depth >= limit` weakened or removed) must fail the limit-boundary fixture and must not exit `0` at 4097; decision-record mutation through `decision_check.py`; stale CI gate mutation rejected by `talma_r7/test/ci_policy.py`; every mutation asserts match nonempty, compile/assemble/link success, and runtime/output failure; inherited compiler/s2/s3/poison/dec arms remain unchanged and green.
- **R7f:** pins, docs, CI, executable checks, old-root manifest, `R7_HASHES` pinning all r7 files, `DEEP-STACK.md`, fixtures, helper, and validators with exact rows in `FREEZE_READINESS.md`; r6 gate facts pinned; no new `.talma` under `talma_prereqs/lib/`; r7 source/seed equal to r6; no performance claim.

Falsifier for gate completeness: a mutation matched empty, a compile/link failure was accepted as a runtime fault, an inherited test or assertion was weakened, or R7c missed a committed fixture or a ladder cell.

## Derived bounds

`(derived)` Premises: a nested shape of `d` payload nodes plus one end sentinel; `rec` makes one non-tail call per payload node and so retains one stack frame per level. Step: `rec` uses `O(d)` stack and `O(d)` time; falsifier: `rec` succeeds at 1048576 under the 8 MB stack cap or its stack use is constant in `d`.

`(derived)` Premises: `work` allocates one 32-byte raw node per depth plus one sentinel, one `(d+1) * 8` byte worklist, and visits each node once; release visits each node once. Step: `work` is `O(d)` time and `O(d)` heap with explicit release; falsifier: work allocation bytes or visit count are not linear in `d`, or interposer `LIVE != 0`/`MALLOC != FREE`.

`(derived)` Premises: `flat` allocates `(3*d + 1) * 8` bytes in one table, fills `d` entries once, walks `d` entries once, and frees once. Step: `flat` is `O(d)` time and `O(d)` flat storage with explicit release; falsifier: table bytes are not `24*d + 8` or release does not balance.

`(derived)` Premises: `bounded` constructs the `d`-node chain, checks the sentinel first and `depth >= limit` before each descent, and recurses at most `limit` payload levels; release is iterative. Step: `bounded` uses `O(limit)` stack, `O(d)` heap, `O(d)` time, returns success for `d <= limit` and the recorded sentinel/exit `64` beyond; falsifier: recursion depth exceeds `limit`, `d = 4096` fails, or `d = 4097` returns success.

## Non-claims

No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool benchmark, no performance claim or timing, no compile-time scaling set, no quiet-machine gate assertion, no compiler change, no new shared module under `talma_prereqs/lib/std/pre/`, no new `.talma` module under `talma_prereqs/lib/`, no surface decision, no concurrency or region/bulk-lifetime work, and no general-purpose feature.
