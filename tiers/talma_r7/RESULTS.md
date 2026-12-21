# talma_r7 results: deep-stack-safety strategy

Probe and measurement record for `talma_r7/PROPOSAL.md`, `talma_r7/FREEZE_READINESS.md`, and `talma_prereqs/DEEP-STACK.md`. Claims are `(measured)` where a command, instrument, conditions, and output are recorded, `(derived)` where premises and step are recorded, and `(hypothesis)` where an observation would settle them; each load-bearing claim carries a falsifier. Compiler source and frozen seed are byte-identical to `talma_r6`; no compiler pass changed. This is a correctness-only probe tier: no runtime benchmark, no timing, no compile-time scaling set, and no performance claim are recorded. The deep-nesting surrogates are not phase-2 tool benchmarks.

## At a glance

- Source and seed: `talma_r7/src/compiler.talma` 12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`; `talma_r7/frozen.clif` 1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`; both `cmp -s` equal to `talma_r6`.
- `work` and `flat` return the exact formula `RESULT <shape> <depth> <count> <sum>` line and exit `0` at every recorded ladder rung `0, 1, 16, 256, 4096, 4097, 65536, 262144, 1048576` for all four shapes.
- `bounded` returns the exact `RESULT` line and exit `0` through depth 4096, and prints `LIMIT <shape> <depth> 4096` with exit 64 at depth 4097 and at every deeper recorded rung, with no crash.
- `rec` returns the exact `RESULT` line and exit `0` through depth 65536 and fails with exit `139` (stack overflow signal) and no output at depth 262144 and depth 1048576 under the 8 MB stack cap. Observed deepest successful rung: `65536`; first failing recorded rung: `262144`; deepest recorded rung: `1048576`.
- Nested ADT observation: `build` and `drop` both return exact `BUILD`/`DROPPED` lines and exit `0` through depth 65536, and both fail with exit `139` and no output at depth 262144 and depth 1048576; construction fails before scope-end release at those rungs, so no isolated deep automatic-drop overflow is observed on the ladder.
- Interposer: positives `work`, `flat`, and `bounded` within limit show `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0` at every measured success rung; `work` requested bytes are `40 * (d + 1)`, `flat` requested bytes are `24 * d + 8`, and `bounded` requested bytes are `32 * (d + 1)`. Representative lines are below.
- Valgrind memcheck on representative depths 16, 256, and 4096 for every shape and every successful method (`rec`, `work`, `flat`, `bounded`) reports `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no `Invalid read`, no `Invalid write`, and no `definitely lost`. Depth 65536 was also run under Valgrind for `rec`, `work`, and `flat` for all four shapes and was clean within the 60 s cap; `bounded` at 65536 is a guard-failure exit-64 arm and was not treated as a Valgrind-clean positive.
- `bash talma_r7/check-step.sh` exits 0 with final line `all checks passed (.clif size: 1111902 bytes)`; `bash assembler/check-step.sh` exits 0 with `assembler checks passed`; `bash talma_o6/check-platform.sh` exits 0.
- Decision record validation: `python3 talma_r7/test/decision_check.py talma_prereqs/DEEP-STACK.md` prints `DECISION CHECK OK`; `python3 talma_r5/test/pre_root_check.py --root .` prints `PRE ROOT CHECK OK`; `python3 talma_r7/test/ci_policy.py .github/workflows/ci.yml` prints `CI POLICY OK`.

## Host conditions, flags, commands, and caps

```
host: Linux 7.3.8-378.current x86_64
distro: Solus 4.9 Serenity
cores: 32
cc: cc (Solus) 15.2.1 20260604
rustc: rustc 1.99.1 (58cf8f9c3 2026-10-13)
ldd: ldd (Solus) 2.44
valgrind: valgrind-3.28.1 (/usr/bin/valgrind)
perf: perf version 7.3.9 (/usr/bin/perf)
heaptrack: absent
python3: Python 3.14.11
default_stack_limit_before_cap: 16384 KB (ulimit -s)
seed: talma_r7/frozen.clif size=1111902 sha256=2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b
compiler_source: talma_r7/src/compiler.talma size=629075 sha256=f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77
parent_seed: talma_r6/frozen.clif size=1111902 sha256=2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b
compile_caps: ulimit -c 0; ulimit -v 4000000 (4 GB vmem); timeout 60
run_caps: ulimit -c 0; ulimit -v 32000000 (32 GB vmem); ulimit -s 8192 (8 MB stack); timeout 60
```

Exact build/link/compile commands for the probe helper, a fixture, and the child compiler:

```
assembler/target/release/talma_assembler talma_r6/frozen.clif /tmp/r7work/P.o
cc -o /tmp/r7work/P /tmp/r7work/P.o
( ulimit -c 0; ulimit -v 4000000; timeout 60 /tmp/r7work/P \
    -I talma_r7/test/lib -I talma_prereqs/lib \
    -I talma_collections/lib -I talma_stdlib/lib \
    talma_r7/test/<fixture>.talma > /tmp/r7work/<fixture>.clif )
assembler/target/release/talma_assembler /tmp/r7work/<fixture>.clif /tmp/r7work/<fixture>.o
cc -o /tmp/r7work/<fixture> /tmp/r7work/<fixture>.o
( ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60 \
    /tmp/r7work/<fixture> <method> <depth> )
( ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60 \
    env LD_PRELOAD=/tmp/r7work/mc.so /tmp/r7work/<fixture> <method> <depth> )
( ulimit -c 0; ulimit -v 32000000; ulimit -s 8192; timeout 60 \
    valgrind --leak-check=full --error-exitcode=99 /tmp/r7work/<fixture> <method> <depth> )
```

The gate compiles the helper and the four fixtures with the gate-built child B (identical emission to the seed-derived compiler; gate (5) reports `same` and gate (8) passes the fixed point) using the same include roots and compile caps. The interposer is a scratch C `LD_PRELOAD` library counting libc `malloc`, `free`, live blocks, and requested bytes (`MFL <malloc> <free> <live> <bytes>`).

## Measured output and exit matrix

The expected formula and the observed output agree for every shape and depth. The `RESULT` lines below were observed identically from `rec` (through depth 65536), `work`, `flat`, and `bounded` (through depth 4096); every line ends with the newline shown as `\n`.

| shape | depth | observed `RESULT` line | `work`/`flat` exit | `rec` exit | `bounded` exit |
|---|---:|---|---:|---:|---:|
| `bdu` | 0 | `RESULT bdu 0 0 0` | 0 | 0 | 0 |
| `bdu` | 1 | `RESULT bdu 1 1 1001` | 0 | 0 | 0 |
| `bdu` | 16 | `RESULT bdu 16 16 16102` | 0 | 0 | 0 |
| `bdu` | 256 | `RESULT bdu 256 256 257662` | 0 | 0 | 0 |
| `bdu` | 4096 | `RESULT bdu 4096 4096 4122622` | 0 | 0 | 0 |
| `bdu` | 4097 | `RESULT bdu 4097 4097 4123624` | 0 | 0 | 64 (`LIMIT bdu 4097 4096`) |
| `bdu` | 65536 | `RESULT bdu 65536 65536 65961982` | 0 | 0 | 64 (`LIMIT bdu 65536 4096`) |
| `bdu` | 262144 | `RESULT bdu 262144 262144 263847934` | 0 | 139 | 64 (`LIMIT bdu 262144 4096`) |
| `bdu` | 1048576 | `RESULT bdu 1048576 1048576 1055391742` | 0 | 139 | 64 (`LIMIT bdu 1048576 4096`) |
| `bjq` | 0 | `RESULT bjq 0 0 0` | 0 | 0 | 0 |
| `bjq` | 1 | `RESULT bjq 1 1 10` | 0 | 0 | 0 |
| `bjq` | 16 | `RESULT bjq 16 16 241` | 0 | 0 | 0 |
| `bjq` | 256 | `RESULT bjq 256 256 4078` | 0 | 0 | 0 |
| `bjq` | 4096 | `RESULT bjq 4096 4096 65530` | 0 | 0 | 0 |
| `bjq` | 4097 | `RESULT bjq 4097 4097 65541` | 0 | 0 | 64 (`LIMIT bjq 4097 4096`) |
| `bjq` | 65536 | `RESULT bjq 65536 65536 1048561` | 0 | 0 | 64 (`LIMIT bjq 65536 4096`) |
| `bjq` | 262144 | `RESULT bjq 262144 262144 4194298` | 0 | 139 | 64 (`LIMIT bjq 262144 4096`) |
| `bjq` | 1048576 | `RESULT bjq 1048576 1048576 16777198` | 0 | 139 | 64 (`LIMIT bjq 1048576 4096`) |
| `bfd` | 0 | `RESULT bfd 0 0 0` | 0 | 0 | 0 |
| `bfd` | 1 | `RESULT bfd 1 1 5` | 0 | 0 | 0 |
| `bfd` | 16 | `RESULT bfd 16 16 134` | 0 | 0 | 0 |
| `bfd` | 256 | `RESULT bfd 256 256 2174` | 0 | 0 | 0 |
| `bfd` | 4096 | `RESULT bfd 4096 4096 34814` | 0 | 0 | 0 |
| `bfd` | 4097 | `RESULT bfd 4097 4097 34820` | 0 | 0 | 64 (`LIMIT bfd 4097 4096`) |
| `bfd` | 65536 | `RESULT bfd 65536 65536 557054` | 0 | 0 | 64 (`LIMIT bfd 65536 4096`) |
| `bfd` | 262144 | `RESULT bfd 262144 262144 2228222` | 0 | 139 | 64 (`LIMIT bfd 262144 4096`) |
| `bfd` | 1048576 | `RESULT bfd 1048576 1048576 8912894` | 0 | 139 | 64 (`LIMIT bfd 1048576 4096`) |
| `bgrep` | 0 | `RESULT bgrep 0 0 0` | 0 | 0 | 0 |
| `bgrep` | 1 | `RESULT bgrep 1 1 1` | 0 | 0 | 0 |
| `bgrep` | 16 | `RESULT bgrep 16 8 136` | 0 | 0 | 0 |
| `bgrep` | 256 | `RESULT bgrep 256 128 31641` | 0 | 0 | 0 |
| `bgrep` | 4096 | `RESULT bgrep 4096 2048 509256` | 0 | 0 | 0 |
| `bgrep` | 4097 | `RESULT bgrep 4097 2049 509337` | 0 | 0 | 64 (`LIMIT bgrep 4097 4096`) |
| `bgrep` | 65536 | `RESULT bgrep 65536 32768 8254711` | 0 | 0 | 64 (`LIMIT bgrep 65536 4096`) |
| `bgrep` | 262144 | `RESULT bgrep 262144 131072 33022594` | 0 | 139 | 64 (`LIMIT bgrep 262144 4096`) |
| `bgrep` | 1048576 | `RESULT bgrep 1048576 524288 132112977` | 0 | 139 | 64 (`LIMIT bgrep 1048576 4096`) |

The `rec` failure at depth 262144 and 1048576 is the expected nonzero stack-overflow signal class (`139`, signal 11); no final line is printed by the crashed process and the gate asserts the failure class and the absence of a success line. The observed deepest successful `rec` rung is `65536`; the deepest recorded rung is `1048576` and it fails. `work` and `flat` never fail on the ladder. `bounded` exits `64` with the exact `LIMIT` line at 4097 and deeper and never crashes.

## Nested ADT build/drop observation

The per-shape `build` and `drop` modes use the recursive ADT type in each fixture (`BduAdt`, `BjqAdt`, `BfdAdt`, `BgrepAdt`) constructed by non-tail `mk`. Observed exits and outputs:

| depth | `build` exit/output | `drop` exit/output |
|---:|---|---|
| 0 through 65536 (all rungs in `0, 1, 16, 256, 4096, 4097, 65536`) | `0`, exact `BUILD <shape> <depth> <count> <sum>` line | `0`, exact `DROPPED <shape> <depth> <count> <sum>` line |
| 262144 | `139`, no output line | `139`, no output line (fails before `DROPPED`) |
| 1048576 | `139`, no output line | `139`, no output line (fails before `DROPPED`) |

Measured interpretation: at depth 65536 both construction and the scope-end automatic recursive drop complete cleanly (`drop` interposer lines are clean below), so the automatic drop walker survives depth 65536. At depth 262144 construction itself overflows the 8 MB stack before release (`build` and `drop` both exit 139 and emit no line), so no recorded rung isolates an automatic recursive drop overflow after successful construction. The r7 disposition is flat representation/worklist for tool libraries and bounded depth guard (`L = 4096`) for nested ADT operations, with the conditional `talma_r9` trigger recorded for an iterative drop walker or explicit-release flat representation. Falsifier for the "no isolated deep drop failure" statement: a clean iterative nested ADT build at depth at least 262144 whose automatic drop overflows before `DROPPED`, or a rung where `build` succeeds and `drop` crashes or omits `DROPPED`.

## Interposer results and requested bytes

Measured with the `LD_PRELOAD` interposer under the run caps. The same allocation counts and requested bytes were observed for all four shapes at each method and depth because the representations have shape-independent layouts. Representative lines:

| method | depth | interposer line | exit | output line |
|---|---:|---|---:|---|
| `work` | 0 | `MFL 2 2 0 40` | 0 | `RESULT <shape> 0 0 0` |
| `work` | 16 | `MFL 18 18 0 680` | 0 | `RESULT <shape> 16 ...` |
| `work` | 256 | `MFL 258 258 0 10280` | 0 | `RESULT <shape> 256 ...` |
| `work` | 4096 | `MFL 4098 4098 0 163880` | 0 | `RESULT <shape> 4096 ...` |
| `work` | 65536 | `MFL 65538 65538 0 2621480` | 0 | `RESULT <shape> 65536 ...` |
| `flat` | 0 | `MFL 1 1 0 8` | 0 | `RESULT <shape> 0 0 0` |
| `flat` | 16 | `MFL 1 1 0 392` | 0 | `RESULT <shape> 16 ...` |
| `flat` | 256 | `MFL 1 1 0 6152` | 0 | `RESULT <shape> 256 ...` |
| `flat` | 4096 | `MFL 1 1 0 98312` | 0 | `RESULT <shape> 4096 ...` |
| `flat` | 65536 | `MFL 1 1 0 1572872` | 0 | `RESULT <shape> 65536 ...` |
| `bounded` | 0 | `MFL 1 1 0 32` | 0 | `RESULT <shape> 0 0 0` |
| `bounded` | 16 | `MFL 17 17 0 544` | 0 | `RESULT <shape> 16 ...` |
| `bounded` | 256 | `MFL 257 257 0 8224` | 0 | `RESULT <shape> 256 ...` |
| `bounded` | 4096 | `MFL 4097 4097 0 131104` | 0 | `RESULT <shape> 4096 ...` |
| `drop` observation | 0 | `MFL 1 1 0 24` | 0 | `DROPPED <shape> 0 0 0` |
| `drop` observation | 16 | `MFL 17 17 0 664` | 0 | `DROPPED <shape> 16 ...` |
| `drop` observation | 4096 | `MFL 4097 4097 0 163864` | 0 | `DROPPED <shape> 4096 ...` |
| `drop` observation | 65536 | `MFL 65537 65537 0 2621464` | 0 | `DROPPED <shape> 65536 ...` |

The gate also checks interposer balance at depths 4097, 262144, and 1048576: `work` has `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0` with requested bytes `40 * (d + 1)` (`41943080` at 1048576); `flat` has one `malloc`/`free` pair with requested bytes `24 * d + 8` (`25165832` at 1048576); `bounded` within limit has requested bytes `32 * (d + 1)` (`131104` at 4096). `bounded` over limit is a guard-failure arm and is not treated as an instrument-clean positive. `rec` at 262144 and 1048576 is a crash arm and is not run under the interposer as a clean positive. No `work` or `flat` positive changes the formula output or shows a live block.

## Valgrind results

Measured with `valgrind --leak-check=full --error-exitcode=99` under the run caps. For every shape (`bdu`, `bjq`, `bfd`, `bgrep`) and every successful method (`rec`, `work`, `flat`, `bounded`) at depths 16, 256, and 4096, the summary was `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` with exit `0`, no `Invalid read`, no `Invalid write`, and no `definitely lost` line with a nonzero count. At depth 65536, Valgrind was run for `rec`, `work`, and `flat` for all four shapes and reported the same clean summary with exit `0` within the 60 s cap; `bounded` at 65536 is a guard-failure exit-64 arm and was not run as a Valgrind-clean positive. The gate repeats the representative depths 16, 256, and 4096 for each shape and successful method and requires the same summaries, no `Invalid read`/`Invalid write`, and no `definitely lost`.

## Derived bounds

These are derived bounds, not measured timings. `(derived)` `work` allocates `d + 1` raw nodes of 32 bytes and a worklist of `(d + 1) * 8` bytes, visits each node once, and frees each node and the worklist once: `O(n)` time and `O(n)` heap/auxiliary space with explicit release. Falsifier: requested bytes are not `40 * (d + 1)`, visits are not `d + 1`, or interposer shows `MALLOC != FREE` or `LIVE != 0`.

`(derived)` `flat` allocates one table of `(3 * d + 1) * 8` bytes, fills `d` entries, walks `d` entries, and frees once: `O(n)` time and `O(n)` flat storage with explicit release. Falsifier: requested bytes are not `24 * d + 8`, walk iterations are not `d`, or the single free is omitted.

`(derived)` `bounded` constructs `d + 1` nodes, checks the sentinel first and `depth >= limit` before descending into a payload node with `limit = 4096`, and releases all nodes iteratively: `O(limit)` stack, `O(d)` heap, and `O(d)` time, with clean failure sentinel `-1`, `LIMIT` line, and exit `64` beyond the limit. Falsifier: recursion depth exceeds `limit`, `d = 4096` returns the sentinel, or `d = 4097` returns success.

`(derived)` the non-tail recursive baseline `rec` retains one stack frame per payload node: `O(depth)` stack and `O(depth)` time. Falsifier: `rec` succeeds at 1048576 under the 8 MB stack cap or its stack use is constant in depth.

## Gate dependency fix

Main CI failed on post-merge ledger commits that set `STATE.md` `Open findings` to `None.` because inherited R3c asserted on the merge-maintained ledger file. The r7 gate fixes this at the root: the diagnostic measured-line loop now iterates only `"$R3RESULTS" "$R3FREEZE"`, and the `R3L > 0` owner check reads `compiler/RC ownership tier` from those r3 records rather than `STATE.md`, with the failure message naming the r3 record. The gate carries the rule comment that gates assert on committed tier records, code, and fixtures, never on ledger files whose contents are maintained by the merge process (`STATE.md`), and R7f checks that non-comment gate lines do not assert on `STATE.md`. `STATE.md` matches `origin/main` (`Open findings: None.`) with no extra blank line or `Updated`/merge-row change; this fix is verified with that state. `talma_r7/R7_HASHES` pins all r7 files including `talma_r7/FREEZE_READINESS.md` and `talma_r7/check-step.sh`; `FREEZE_READINESS.md` records exact rows for all pinned files except itself, whose row lives in `R7_HASHES` because a file cannot contain its own sha256.

## Instrument availability, results, and limits (instrument limits)

```
instrument limits: the interposer counts libc malloc/free calls and requested bytes only and cannot attribute a missing free to a field or observe non-libc storage; Valgrind memcheck cannot see reference-count imbalance that nets to zero and does not cover raw libc backing stores through Talma poison; the fixed point measures self-hosting correctness only; perf was not used because r7 records no timing claim; heaptrack is absent; crash and guard-failure probes (rec failures and bounded over limit) are exit-code arms only and are not interposer- or Valgrind-clean; the 60 s compile/run caps mean a timeout exit 124 is a cap failure class, not a stack measurement; depth 65536 was run under Valgrind for rec work flat and skipped for bounded as a guard-failure arm; depth 262144 and 1048576 were not run under Valgrind because rec crashes and the 60 s cap makes the larger cells a cap-bound observation rather than a clean cell.
interposer: all work flat bounded-within-limit positives show MALLOC == FREE, LIVE == 0, MALLOC > 0 (representative lines above).
valgrind: valgrind-3.28.1 clean on all representative positives (ERROR SUMMARY: 0 errors from 0 contexts; no Invalid read/write; no definitely lost).
guard_failure_arms: bounded at 4097 and deeper exits 64 with LIMIT line; not interposer- or Valgrind-clean arms.
crash_arms: rec at 262144 and 1048576 exits 139; build/drop at 262144 and 1048576 exit 139; not interposer- or Valgrind-clean arms.
inherited_poison_dec: inherited s2 V and U blocks, poison, dec-below-zero, and header-guard fixtures remain green in the inherited gate blocks; r7 adds no compiler or runtime change.
```

No timing, quiet-machine measurement, or performance claim is recorded in r7. The gate is correctness-only with no wall-clock timing assertion. The deep-nesting probes are not phase-2 tool benchmarks.

## Non-claims

No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool benchmark, no performance claim or timing, no compile-time scaling set, no quiet-machine gate timing assertion, no compiler change, no new shared module under `talma_prereqs/lib/std/pre/`, no new `.talma` module under `talma_prereqs/lib/`, no surface decision, no concurrency or region/bulk-lifetime work, and no general-purpose feature.
