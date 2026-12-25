# Bottleneck measurement and closure record

This record closes or re-justifies the seven bottleneck rows `F004`, `F008`,
`F011`, `F029`, `F035`, `F072`, and `F074` under the closure evidence rules of
`arcs/closure/ARC-PROPOSAL.md` and the resumed scope of
`arcs/closure/ARC-AMENDMENT.md`. No compiler source, seed, or workload timing
behavior changes in `talma_k6`. Each row records its disposition class,
measurement or derivation, command, instrument, caps, variance, instrument
limits, owner, trigger, reopen condition, falsifier, and smallest
counterexample check. No timing value is a shared-CI pass/fail rule.

## At a glance

| finding | disposition class | evidence summary | status |
|---|---|---|---|
| `F004` | out-of-scope deferral with owner and trigger | Committed r5 proxy deltas: B-tree set faster than AVL at the largest size in four of six set configurations (-16.26%, -23.74%, -15.87%, -15.34%); CHAMP map slower than AVL by +37.60% to +52.74%; B-tree map spans -8.45% to +4.63%. Current-seed functional cross-check reproduces byte-equal `R5-CANON` lines across shapes and control. | resolved with reopen trigger |
| `F008` | measured tradeoff | One `statPath` call allocates one 48-byte `Stat` cell; `MFL 1 1 0` and requested bytes 48 on `current/test/f078_stat_binding_drop.talma`. `dir_walk` at 1024 files outputs `1024 40 50200` with `MFL 1108 1108 0` and requested bytes 1437844; at 4096 files outputs `4096 40 200677` with `MFL 4180 4180 0` and requested bytes 1585300; the requested-bytes delta is `48 * 3072 = 147456`. | resolved with reopen trigger |
| `F011` | proven constraint | `arrRebuild` and `bufRebuild` emit zero in-place `store.i64`; both reproducers exit 0. The positive control `reuse_fires_clean.talma` emits two `store.i64` in `mapId` and exits 7. The `Array`/`Buffer` raw `ptr` field exclusion and eligibility gate reject transmute. The measured 40-byte leak on `reuse_buffer_nofire` was tracked as open finding `F079` (`closure:3`) in `talma_k6` and resolved in `talma_k16`, and was not accepted under `F011`. | resolved with reopen trigger |
| `F029` | proven constraint (out-of-scope deferral to item 6 threads or API later tier) | `Stat` is one 48-byte cell per call; `osPathScratch` and `osStatScratch` are module-private single-threaded scratch bytes on both Linux target modules. No thread-safety claim. | resolved with reopen trigger |
| `F035` | measured tradeoff | `format_ops` helper calls versus pattern-specific raw control: instruction delta is 340200766, 3402000934, and 34020033744 at 200000, 2000000, and 20000000 records, a constant 1701.0 instructions per record. Outputs match byte-for-byte; `w8_format_pure` allocates `0 0 0 0`. | resolved with reopen trigger |
| `F072` | measured operational record | CI runs: k5 merge `check` 602 s and `platform-arm64` 111 s; k4 merge 520 s and 106 s; ledger and baseline docs-only fast-path runs 7-8 s. Local gate and projection recorded below. CI timeouts stay 20 minutes and 15 minutes; no timing pass/fail assertion exists. | resolved with reopen trigger |
| `F074` | derived constraint with measured cross-check | Derived `O(M^2)` graph and `O(N)` lookup/rewrite bounds; fixed total N=1000 definitions at K=10, 20, and 40 modules gives medians 0.096290 s, 0.094073 s, and 0.096337 s with step ratios 0.98x and 1.02x. Committed module and single-file rows at the same total definition count are close. | resolved with reopen trigger |

## Conditions

Host and tool conditions for the current-seed measurements:

| item | value |
|---|---|
| host | hakim-linux |
| kernel | Linux 7.3.8-378.current x86_64 |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| distro | Solus 4.9 Serenity |
| toolchain | cc (Solus) 15.2.1 20260604; gcc (Solus) 15.2.1 20260604; Python 3.14.11; valgrind-3.28.1; perf 7.3.9 |
| seed | `current/frozen.clif` (1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`) |
| compiler build | `assembler/target/release/talma_assembler current/frozen.clif B.o; cc -o B B.o` |
| self-emit equality | `B -I current/lib current/src/compiler.talma` equals `current/frozen.clif` (`cmp` exit 0) |
| compile caps | 4 GB vmem (`ulimit -v 4000000`) and 60 s per process |
| run caps | 32 GB vmem (`ulimit -v 32000000`) and 60 s per process |
| timing instrument | `python3 time.perf_counter` around one exec, one warm-up and N=9 timed runs |
| instruction instrument | `perf stat -e instructions:u`, minimum of 3 runs |
| allocation instrument | `LD_PRELOAD` inline libc `malloc`/`free` interposer printing `MFL <malloc> <free> <live>` and `MFLB <malloc> <free> <live> <requested_bytes>` |
| memory instrument | Valgrind memcheck `--leak-check=full --error-exitcode=99` where available |
| quiet check | no process above 5% CPU at start |
| variance | population variance over N=9 timed runs; exact counts where allocation counts are deterministic; functional checks are single runs |
| seed for committed workload record | `benchmarks/workloads/RESULTS.md` used the k4 seed `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60` (1275431 bytes) |
| seed for committed compiler record | `current/COMPILER_BENCHMARK.md` uses `current/frozen.clif` (1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`) |

Instrument limits:

- The interposer counts libc `malloc`/`free` calls and requested bytes only.
  It cannot attribute allocation sites, see overreads, or observe non-libc
  storage.
- Valgrind sees definite leaks and invalid accesses under its runtime; it
  cannot see live compiler refcount internals or an RC imbalance that nets to
  zero, and its slowdown bars timing claims.
- `perf stat` counts retired user instructions for the whole process including
  loader startup and has no phase attribution.
- Wall time includes process start and cannot separate read, load, parse,
  typecheck, or emit phases, nor user from system time.
- `dir_walk` timing is filesystem and page-cache sensitive.
- All values are single-host, single-session measurements and make no phase-2 tool or throughput claim beyond the recorded conditions.

## F004 map and set shapes

Disposition class: out-of-scope deferral with owner and trigger (recorded
re-justification; AVL retained as the pinned shape; no pinned `std/map` or
`std/set` replacement).

Measurement (committed r5 record, `(measured)` in `tiers/talma_r5/RESULTS.md`):
The r5 proxy record measured AVL, B-tree, CHAMP, and control at three sizes
per workload and distribution under the r5 protocol: seed
`tiers/talma_r5/frozen.clif` (1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`), quiet
check passed, N=9 best-of-N with population variance, compile caps 4 GB vmem
and 60 s, run caps 32 GB vmem and 60 s, byte-equal `R5-CANON` output across
AVL, B-tree, CHAMP, and control before timing, and no CHAMP collision trap
fired. Recorded largest-size median deltas against AVL (negative means the
alternative is faster):

- B-tree set faster than AVL beyond the 10% margin in four of six set
  configurations: wl 1 d 0 -16.26%, wl 1 d 1 -23.74%, wl 3 d 0 -15.87%, and
  wl 3 d 1 -15.34%; the remaining set rows are -6.26% and -4.52%.
- CHAMP map slower than AVL by +37.60% to +52.74% on the recorded largest-size
  map rows.
- B-tree map spans -8.45% to +4.63% on the recorded largest-size map rows.
- All three shapes meet their derived operation bounds on the recorded
  collision-free distributions.

Current-seed functional cross-check (`(measured)`, functional only, not a new
timing claim): the compiler `B` built from `current/frozen.clif` compiled the
seven retained proxy roots `avl_map_bench`, `btree_map_bench`,
`champ_map_bench`, `avl_set_bench`, `btree_set_bench`, `champ_set_bench`, and
`control_bench` with
`-I tiers/talma_r5/test/proxy/lib -I arcs/prereqs/lib -I collections/lib -I stdlib/lib`.
Verify-mode runs `0 <wl> 0 64` for wl 0, 1, 2, and 3 produced byte-equal
`R5-CANON` lines across each shape and the control; representative line for wl
0 d 0: `R5-CANON workload=0 n=64 dist=0 survive=58 sum=11127
checksum=609322838439004562`. Interposer on `avl_set_bench 0 1 0 64` gave exit
0 and `MFL 607 607 0` (requested bytes 28710); Valgrind on
`avl_map_bench 0 0 0 64` gave `ERROR SUMMARY: 0 errors from 0 contexts`.

Command: `bash tiers/talma_r5/run.sh` recorded the committed table; the
current-seed cross-check compiled each proxy with
`B -I tiers/talma_r5/test/proxy/lib -I arcs/prereqs/lib -I collections/lib -I stdlib/lib <root>`
then assembled and linked with `talma_assembler` and `cc`, ran
`<proxy> 0 <wl> 0 64` under 32 GB vmem and 60 s caps, and ran the interposer
and Valgrind passes above.

Instrument: r5 used bash `EPOCHREALTIME` with no Python spawn inside the
measured interval; the cross-check used the inline interposer and Valgrind
3.28.1. r5 instrument limits: the interposer counts libc `malloc`/`free` only
and cannot attribute a missing free to a field; Valgrind cannot see RC
imbalance that nets to zero; `perf` samples miss shorter phases; `heaptrack`
is absent; the fixed point measures correctness only. Timing includes process
start; proxy results are not a phase-2 tool benchmark.

Caps: r5 compile caps 4 GB vmem and 60 s; r5 run caps 32 GB vmem and 60 s;
cross-check caps 4 GB vmem and 60 s for compile, 32 GB vmem and 60 s for run.

Variance: r5 records population variance per row in `tiers/talma_r5/RESULTS.md`;
the largest-size set rows range from 4.043e-05 to 2.210e-04 and the map rows
range from 1.907e-05 to 5.985e-04; the cross-check is a single functional run
size and makes no timing claim.

Instrument limits: proxy-to-tool transfer is a labeled hypothesis; the proxy
corpus does not measure `bdu` or `bjq` key distributions and cannot establish
named-tool behavior.

Owner: phase-2 `bdu`/`bjq` measurement or a later library tier.

Trigger: the first named tool workload measurement at three or more sizes
under the recorded protocol, or the pre-application performance milestone.

Reopen condition: the chosen shape fails its derived bound on a named tool
workload, is slower by more than the 10% margin at the largest size on that
workload, or the `T18` reuse/allocation outcome changes the cost model.

Falsifier: a chosen shape fails its derived bound or is slower by more than
10% at the largest size on a named tool workload, or an output mismatch or leak
appears on the compared shapes.

Smallest counterexample check: one proxy fixture and size shows byte-equal
canonical output across AVL, B-tree, CHAMP, and control, and the recorded
largest-size delta rows show the stated set and map ranges; no pinned
`std/map` or `std/set` replacement occurs.

## F008 one-cell `Stat` allocation

Disposition class: measured tradeoff (recorded re-justification with owner and
reopen trigger; the original `F078` leak is fixed on the current seed).

Measurement (`(measured)`): `current/test/f078_stat_binding_drop.talma`
compiled with `B -I collections/lib -I stdlib/lib`, assembled, linked, and run
under the inline interposer exits 0 with `MFL 1 1 0` and `MFLB 1 1 0 48`: one
48-byte `Stat` allocation for one `statPath` call. The emitted CLIF defines
`%v$$std_2fstat$$MkStat` with `v5 = iconst.i64 48` followed by
`v6 = call fn0(v5)` where `fn0 = %malloc`, confirming the emitted `%malloc`
size for `Stat` is 48 bytes.

`(derived)` `stdlib/lib/std/stat.talma:10` declares
`(data Stat (MkStat (status i64) (size i64) (mode i64) (blocks i64)))`. Under
the A4 layout recorded in `arcs/prereqs/FAILURE-CHANNEL.md` §8, a 16-byte A4
header plus four 8-byte fields gives `16 + 4 * 8 = 48` bytes per cell. Each
`statPath` or `lstatPath` call constructs one `MkStat` cell on every path
(`stdlib/lib/std/stat.talma:28-53`).

`(measured)` `benchmarks/workloads/dir_walk/dir_walk.talma` compiled with
`B -I stdlib/lib -I collections/lib`, assembled, and linked, on a
deterministic tree generated by the `write_tree` shape from
`benchmarks/workloads/run.sh`:

| files | output | exit | MFL | requested bytes |
|---:|---|---:|---|---:|
| 1024 | `1024 40 50200` | 0 | `MFL 1108 1108 0` | 1437844 |
| 4096 | `4096 40 200677` | 0 | `MFL 4180 4180 0` | 1585300 |

The MFL delta is `4180 - 1108 = 3072` calls and the requested-bytes delta is
`1585300 - 1437844 = 147456 = 48 * 3072`, so every added `statPath` call
allocates one 48-byte `Stat` cell; 84 allocations at 1024 files are non-`Stat`
allocations. The committed `benchmarks/workloads/RESULTS.md` record (k4 seed
`b56c69f7...`, 1275431 bytes) records `dir_walk` Talma medians at 1024, 4096,
and 16384 files of 0.003896 s, 0.007925 s, and 0.032148 s, with C-O0 medians
0.001847/0.003872/0.016122 s, C-O2 0.001842/0.003868/0.016053 s, and Rust
0.001818/0.003881/0.016100 s; those values include process start, are
filesystem/page-cache sensitive, and are not a phase-2 tool claim.

Command: `assembler/target/release/talma_assembler current/frozen.clif B.o; cc -o B B.o`;
`B -I collections/lib -I stdlib/lib current/test/f078_stat_binding_drop.talma > f078.clif`;
`talma_assembler f078.clif f078.o; cc -o f078 f078.o`;
`LD_PRELOAD=mc.so f078`; `B -I stdlib/lib -I collections/lib benchmarks/workloads/dir_walk/dir_walk.talma > dir_walk.clif`;
`talma_assembler dir_walk.clif dir_walk.o; cc -o dir_walk dir_walk.o`;
`LD_PRELOAD=mc.so dir_walk tree_1024` and `... tree_4096`.

Instrument: inline libc `malloc`/`free` interposer with `MFL` and `MFLB`
lines, emitted CLIF inspection, and the committed `dir_walk` record. The
interposer cannot attribute allocation sites or see non-libc storage; the
committed timing record includes process start and is filesystem/page-cache
sensitive; Valgrind cannot see live RC internals. Current-seed balance is
`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0` on both fixtures.

Caps: compile 4 GB vmem (`ulimit -v 4000000`) and 60 s; run 32 GB vmem
(`ulimit -v 32000000`) and 60 s; quiet check passed before timing.

Variance: the committed `dir_walk` record has population variance 4.738e-09
at 1024, 1.063e-09 at 4096, and 4.421e-05 at 16384; the current-seed
allocation counts are exact integers with no run variance.

Instrument limits: the interposer counts libc allocations only; the committed
timing record cannot isolate `statPath` cost and used the earlier k4 seed;
`Stat` allocation is a layout fact, not a wall-clock claim.

Owner: phase-2 `bdu` measurement or item 6 / API later tier.

Trigger: a phase-2 `bdu` workload where per-stat allocation is measured to
block comparison, or item 6 threads/API revisits the `Stat` carrier and
single-threaded scratch.

Reopen condition: a phase-2 `bdu` workload shows per-stat allocation blocks a
comparison, or item 6 threads/API revisits `Stat` carrier or scratch, or a
measured `statPath` call no longer allocates one 48-byte cell.

Falsifier: one `statPath` call yields not one 48-byte `Stat` allocation, a
clean fixture shows `MALLOC != FREE` or `LIVE > 0`, or `dir_walk` output
differs.

Smallest counterexample check: `current/test/f078_stat_binding_drop.talma`
yields exactly one 48-byte `Stat` allocation with `MFL 1 1 0` and balanced
counts; `F078`'s original leak is fixed on the current seed.

## F011 `Array`/`Buffer` reuse non-fire

Disposition class: proven constraint (recorded non-fire mechanism; no reuse
claim; owner and trigger recorded).

Measurement (`(measured)`): compiled with `B -I collections/lib`, assembled,
and linked:

| fixture | compile output | exit | MFL | requested bytes | Valgrind |
|---|---|---:|---|---:|---|
| `tiers/talma_c3/test/arr_rebuild.talma` | `arrRebuild` in-place `store.i64` count 0 | 0 | `MFL 4 4 0` | 136 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma` | `bufRebuild` in-place `store.i64` count 0 | 0 | `MFL 3 2 1` | 82 | `definitely lost: 40 bytes in 1 blocks`, one error, no `Invalid read` or `Invalid write` |

The `reuse_buffer_nofire` measurement records `MFL 3 2 1` and Valgrind
`definitely lost: 40 bytes in 1 blocks` with one error and no invalid access.
That 40-byte leak is a measured defect that was tracked as open finding `F079`
(`closure:3`, kind `leak`, owner compiler/RC ownership tier) in `talma_k6`
and resolved in `talma_k16` in `docs/FINDINGS.md` and
`arcs/closure/ARC-CLOSURE.md`; it was not accepted as an exception under
resolved `F011`, `F027`, or `F065`. Its before-failing evidence is `MFL 3 2 1`
plus Valgrind `definitely lost: 40 bytes in 1 blocks` (historical record in
`tiers/talma_r8/RESULTS.md` with requested bytes 82); its after-passing
requirement is `MALLOC == FREE`, `LIVE == 0`, Valgrind clean, `MFL 3 3 0`,
and a fire-on-fault arm, with closure evidence in
`current/FREEZE_READINESS.md`, `current/BOTTLENECK_RESULTS.md`, and the two new
fixtures. The current seed gives `MFL 4 4 0` on
`arr_rebuild`, while retained `tiers/talma_r8/RESULTS.md` recorded
`MFL 4 3 1 136` before the `talma_k5` drop-placement change. Neither rebuild
function emits a fired transmute store.

Positive control (`(measured)`): `tiers/talma_tier18/test/reuse/reuse_fires_clean.talma`
compiled with `B -I collections/lib`, assembled, and linked; `mapId` emits
exactly two `store.i64` instructions and the binary exits 7, so the gate can
fire on its control. Interposer on the control records `MFL 7 0 7` because the
program exits directly at the requested exit code.

Mechanism trace (`(derived)` from `current/lib/cmp/reuse.talma`):
`typeHasPtrField` (lines 66-67) scans the type table through
`typeHasPtrFieldGo` (lines 70-77) and `fieldsHavePtr` (lines 80-86) and
returns 1 when a field's type identifier is `ptr`. `defnConsumeTransfers`
(lines 89-106) admits a definition only when the single parameter is
drop-tracked and borrow-classified, `typeHasPtrField` is 0 (lines 99-101), and
`ctBodyShape` (lines 109-127) matches the canonical `TLet`/`TSwitch` match
lowering with same-variant reconstruct arms via `resultIsCtorOf` (lines
27-32), `armTransmutes` (lines 40-44), and `defArmOk` (lines 136-147).
`buildTransmuteSetGo` (lines 366-374) pushes only definitions that pass both
GATE-A and GATE-B, and `transmuteBody` (lines 404 onward) rewrites only those
definitions. `collections/lib/std/array.talma:6` and
`collections/lib/std/buffer.talma:7` declare `(data Array (MkArray (len i64)
(cap i64) (data ptr)))` and `(data Buffer (MkBuffer (len i64) (cap i64)
(data ptr)))`, so `typeHasPtrField` returns 1 and GATE-A rejects in-place
transmute for both shapes. `arcs/prereqs/OWNERSHIP-MODEL.md:72` also records
the earlier bare A4 tag-read path as a second non-fire reason; both reject
before any store rewrite.

Command: `B -I collections/lib tiers/talma_c3/test/arr_rebuild.talma > arr_rebuild.clif`;
`B -I collections/lib tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma > reuse_buffer_nofire.clif`;
`B -I collections/lib tiers/talma_tier18/test/reuse/reuse_fires_clean.talma > reuse_fires_clean.clif`;
assemble each with `talma_assembler`, link with `cc`, run under
`LD_PRELOAD=mc.so` and Valgrind, and count `store.i64` inside `arrRebuild`,
`bufRebuild`, and `mapId` in the emitted CLIF.

Instrument: emitted CLIF inspection, inline interposer, and Valgrind 3.28.1.
The interposer counts libc allocations only and cannot attribute a missing
free to a helper cell; Valgrind cannot see live RC internals; static CLIF
counts are not runtime allocation measurements.

Caps: compile 4 GB vmem and 60 s; run 32 GB vmem and 60 s.

Variance: functional runs; exit codes and store counts are deterministic; the
`reuse_buffer_nofire` 40-byte leak was tracked as open finding `F079` in
`talma_k6` and resolved in `talma_k16`, and is not a reuse fire.

Instrument limits: Valgrind reported the `F079` 40-byte leak at the `talma_k6` freeze
(resolved in `talma_k16`) but no invalid access; interposer cannot attribute the leak to reuse; static store
counts show absence of transmute emission for these fixtures only.

Owner: compiler/reuse tier; retained `talma_r5`/`talma_r8`.

Trigger: a named tool requirement needing reuse on `Array`/`Buffer`, or a
later fired-reuse probe with recorded soundness evidence.

Reopen condition: a named tool requirement needs reuse on `Array`/`Buffer`, or
a later fired-reuse probe records clean soundness evidence including output
equality and clean balance for the fixture.

Falsifier: reuse fires on `Array`/`Buffer` without recorded soundness
evidence, the positive control stops firing, or a named tool requirement stays
unmet without a recorded decision.

Smallest counterexample check: the two committed reproducers emit zero fired
allocation stores and exit 0, and the control emits two `store.i64` in `mapId`
and exits 7. `reuse_buffer_nofire` reproduces the before-failing `F079`
40-byte leak; no reuse claim is made and `F079` was tracked open at that freeze and resolved in `talma_k16`.

## F029 one-cell `Stat` and single-threaded scratch

Disposition class: proven constraint (out-of-scope deferral to item 6 threads
or API later tier; no thread-safety claim).

Measurement and derivation: the `Stat` layout and allocation evidence in the
`F008` section apply here: `Stat` is one 48-byte cell per call
(`stdlib/lib/std/stat.talma:10,28-53`; emitted CLIF `%v$$std_2fstat$$MkStat`
allocates `iconst.i64 48` through `%malloc`; `current/test/f078_stat_binding_drop.talma`
records `MFL 1 1 0` and 48 requested bytes). Scratch storage is module-private
`bytes`:

- `platform/lib/targets/linux-glibc-x86_64/std/os.talma:18-19` declares
  `(bytes osPathScratch ...)` and `(bytes osStatScratch ...)`;
  lines 111-117 `osCopyScratch` writes into `(addrOf osPathScratch)` and
  returns that address; lines 119-125 `osStatCall` passes
  `(addrOf osStatScratch)` to `stat` or `lstat` and returns the same pointer on
  success.
- `platform/lib/targets/linux-glibc-aarch64/std/os.talma:18-19` declares the
  same two module-private scratch bytes; lines 111-117 and 119-125 have the
  same `osCopyScratch` and `osStatCall` shape.
- `stdlib/lib/std/stat.talma:7-8` declares `statPathScratch` and
  `statStructScratch`; `statPathGo` (lines 28-47) copies the path into
  `statPathScratch`, calls `stat` or `lstat` into `statStructScratch`, and
  reads fields from that shared scratch before returning a new 48-byte `Stat`
  cell.

`(derived)` Because the scratch bytes are module-private mutable buffers with
no per-call allocation and no thread-local or lock discipline, concurrent calls
would share them. Current code is single-threaded by contract; this record does
not claim thread safety. `current/frozen.clif` is byte-identical to retained
`tiers/talma_k5/frozen.clif` (copy identity 20/20, seed delta 0; seed 1277522
bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`).

Command: layout and scratch reads of `platform/lib/targets/linux-glibc-x86_64/std/os.talma`,
`platform/lib/targets/linux-glibc-aarch64/std/os.talma`, and
`stdlib/lib/std/stat.talma`; the `F008` compile and interposer commands above.

Instrument: source line inspection, emitted CLIF inspection, and the inline
interposer. Source inspection cannot prove absence of races; the single-
threaded constraint is a recorded contract limit. The interposer cannot see
non-libc storage or thread races across scratch buffers.

Caps: compile 4 GB vmem and 60 s; run 32 GB vmem and 60 s.

Variance: layout constants and scratch addresses are deterministic; the `F008`
run measurements carry the recorded variance above.

Instrument limits: no thread-race instrument is run because no concurrent
contract exists; Valgrind cannot see live RC internals; the interposer cannot
detect shared-scratch data races.

Owner: phase-2 `bdu` / item 6 threads / API later tier.

Trigger: item 6 threads or phase-2 `bdu` measurement revisits `Stat` carrier
and scratch storage.

Reopen condition: item 6 threads or a phase-2 `bdu` workload requires a
non-allocating `Stat` carrier or thread-safe scratch storage, or a measured
call changes the 48-byte `Stat` allocation.

Falsifier: a recorded `statPath` call yields not one 48-byte `Stat` allocation,
a clean fixture leaks or shows `MALLOC != FREE`, `dir_walk` output differs, or
this record is read as a thread-safety claim.

Smallest counterexample check: the single-call fixture allocates one 48-byte
`Stat` cell with balanced `MFL 1 1 0`, and both target modules declare
module-private `osPathScratch` and `osStatScratch` bytes with no locking.

## F035 A6/A7 helper overhead

Disposition class: measured tradeoff (helper-call emission is direct
`formatScalar`/`formatInt` calls on the fixture; raw control is
pattern-specific and not a general formatter).

Measurement (`(measured)`): `benchmarks/strings/format_ops/format_ops.talma`
and `benchmarks/strings/format_ops_raw.talma` substituted at
`(let m 200000` to 200000, 2000000, and 20000000 records in scratch, compiled
with `B`, assembled, and linked, with outputs compared byte-for-byte before
timing. Outputs match at all three sizes: `11800000 39936`,
`118000000 6144`, and `1180000000 61440`. The emitted `format_ops` CLIF binds
`fn0 = %talmaFormatScalar` and `fn1 = %talmaFormatInt` and calls them directly
in `recGo`.

`perf stat -e instructions:u`, minimum of 3 runs per binary:

| records | format_ops instructions | raw instructions | delta | delta per record |
|---:|---:|---:|---:|---:|
| 200000 | 598935413 | 258734647 | 340200766 | 1701.004 |
| 2000000 | 5988135823 | 2586134889 | 3402000934 | 1701.000 |
| 20000000 | 59880239174 | 25860205430 | 34020033744 | 1701.002 |

Wall time, one warm-up and N=9 timed runs with `python3 time.perf_counter`,
seconds:

| records | binary | min | median | population variance |
|---:|---|---:|---:|---:|
| 200000 | format_ops | 0.031852 | 0.032053 | 6.233e-09 |
| 200000 | raw | 0.031885 | 0.032026 | 5.987e-09 |
| 2000000 | format_ops | 0.264475 | 0.264595 | 5.584e-04 |
| 2000000 | raw | 0.214350 | 0.214463 | 4.658e-09 |
| 20000000 | format_ops | 2.718017 | 2.768146 | 5.003e-03 |
| 20000000 | raw | 1.817188 | 1.867405 | 2.787e-03 |

Interposer at 200000 records: both binaries exit 0 with `MFL 2 2 0` and
requested bytes 14400128; Valgrind on both gives `ERROR SUMMARY: 0 errors from
0 contexts`. `tiers/talma_s4/test/w8_format_pure.talma` compiled with `B` exits
0 with `MFL 0 0 0` and requested bytes 0.

Retained `tiers/talma_s4/RESULTS.md` records a constant 1725.000
instructions/record on the s4 seed `916453` bytes sha256
`bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b` under s4
conditions (valgrind-3.25.0, perf 7.3.8, rustc 1.93.0): 603735416 versus
258734645 at 200000, 6036135818 versus 2586134897 at 2000000, and 60360141020
versus 25860138464 at 20000000. The current-seed measurement records a
constant 1701.0 instructions/record; both show a constant per-record delta
across sizes.

Command: substitute `(let m 200000` to each size; `B <substituted>.talma > <name>.clif`;
`talma_assembler <name>.clif <name>.o; cc -o <name> <name>.o`; compare stdout
bytes; `perf stat -e instructions:u -x, -o perf.out -- <name>` three times;
`python3 time.perf_counter` best-of-9 after one warm-up;
`LD_PRELOAD=mc.so <name>`; `valgrind --leak-check=full --error-exitcode=99 <name>`.

Instrument: `perf stat` instruction counter, `python3 time.perf_counter` wall
clock, inline interposer, and Valgrind 3.28.1. `perf stat` counts the full
process including loader startup and has no phase attribution; wall time
includes process start and neither isolates microarchitecture effects; the
interposer counts libc allocations only; Valgrind cannot see RC imbalance and
its slowdown bars timing claims; the raw control writes a fixed pattern and is
not a general formatter.

Caps: compile 4 GB vmem and 60 s; run 32 GB vmem and 60 s; quiet check passed
before timing.

Variance: population variance is reported in the wall table; the 2000000 and
20000000 rows show larger variance from intermittent host noise while the
instruction minimum remains stable; the instruction delta per record varies by
0.004 instructions/record across sizes.

Instrument limits: no phase attribution; raw control is pattern-specific; a
timing value is not a shared-CI pass/fail rule.

Owner: later library/API or performance tier.

Trigger: the pre-application performance milestone or a named tool workload
where formatting helper overhead is measured to matter.

Reopen condition: a named tool workload or the pre-application milestone shows
formatting helper overhead matters, or the instruction delta per record varies
with record count, or outputs diverge.

Falsifier: delta per record varies with record count, output mismatch occurs,
or a claim is made without the command and conditions.

Smallest counterexample check: `w8_format_pure` allocates `0 0 0 0`; the
200000-record helper and raw outputs match and the instruction delta is
constant 1701.0 per record across the three sizes.

## F072 CI duration

Disposition class: measured operational record (CI duration closure with
recorded durations and reopen trigger; no timing pass/fail assertion).

Measurement (`(measured)` via `gh run view <run> --json databaseId,headSha,event,conclusion,jobs`):

| run | head | context | check start to end | check duration | platform-arm64 start to end | arm64 duration |
|---:|---|---|---|---:|---|---:|
| 51197663069 | `32df7a7d86a6c32613743178f8f14beb9f5bb8a3` | k5 merge push | 2026-12-22T23:27:35Z to 2026-12-22T23:37:37Z | 602 s (10m02s) | 2026-12-22T23:27:34Z to 2026-12-22T23:29:25Z | 111 s (1m51s) |
| 51197675427 | `733378eb76ac3e47f43d2c3eccd42071568d75dc` | ledger push, docs-only fast path | 2026-12-22T23:27:41Z to 2026-12-22T23:27:48Z | 7 s | 2026-12-22T23:27:38Z to 2026-12-22T23:27:45Z | 7 s |
| 51206474042 | `7fa8ada3a9f6cacf7ab22852ad566e7934f348e3` | baseline head push, docs-only fast path | 2026-12-23T00:17:11Z to 2026-12-23T00:17:19Z | 8 s | 2026-12-23T00:17:08Z to 2026-12-23T00:17:15Z | 7 s |
| 51183798596 | `33a7f741bdd53965c1bcaca8a549036c4197ae79` | k4 merge push | 2026-12-22T22:14:37Z to 2026-12-22T22:23:17Z | 520 s (8m40s) | 2026-12-22T22:14:36Z to 2026-12-22T22:16:22Z | 106 s (1m46s) |

All four runs report `conclusion: success`. `.github/workflows/ci.yml` keeps
`timeout-minutes: 20` for `check` and `timeout-minutes: 15` for
`platform-arm64`; 80% ceilings are 16 minutes (960 s) for `check` and 12
minutes (720 s) for `platform-arm64`. The current tier records local gate
timings in `current/FREEZE_READINESS.md`: `/usr/bin/time -p bash current/check-step.sh`
reports real 292.47 s (earlier passing run real 322.29 s) and `bash
current/check-docs.sh` reports real 0.25 s. The retained `talma_k5` local gate
baseline is 293.90 s and retained `talma_k4` is 281.41 s, so the latest k6
local full-gate addition is -1.43 s against k5 (11.06 s against k4) and the
earlier passing run was 28.39 s against k5 (40.88 s against k4); both measured
runs stay under the 30-second local-addition bound.

Projection method: the k5 full-path merge run gives the 602 s `check` baseline
and 111 s `platform-arm64` baseline; the projected k6 `check` is that baseline
plus the larger observed local k6 full-gate addition (602 + 28.39 = 630.39 s,
about 10m30s), and projected `platform-arm64` is that baseline plus the
measured static docs addition (0.25 s versus the 0.20 s k5 static time, 111 s).
Projected `check` stays at or below 13 minutes (780 s) under the 16-minute 80%
ceiling, and projected `platform-arm64` stays at or below 2 minutes (120 s)
under the 12-minute 80% ceiling.

Command: `gh run view <run> --json databaseId,headSha,event,conclusion,jobs`;
`/usr/bin/time -p bash current/check-step.sh`; `bash current/check-docs.sh`;
`python3 current/test/ci_policy.py .github/workflows/ci.yml`; scratch mutation
of the workflow with an inserted `wall-clock` comment and with
`timeout-minutes: 20` changed to `timeout-minutes: 25` rejects with
`CI POLICY FAIL: forbidden token present: wall-clock` and
`CI POLICY FAIL: job check timeout-minutes is ['25']`.

Instrument: GitHub run job timestamps, local `/usr/bin/time -p`, workflow
policy checker `current/test/ci_policy.py`. GitHub job durations include
runner setup and checkout and have no phase attribution; local timings are
single-host measurements and include process start; neither is a CI
pass/fail threshold.

Caps: local full gate uses the repository gate caps (4 GB vmem and 60 s per
compile; 32 GB vmem and 60 s for workload runs); CI containers keep the
workflow timeouts above.

Variance: CI durations are single observations per commit; the ledger and
baseline head docs-only fast-path runs are 7-8 s; local timing is one measured
run recorded in `current/FREEZE_READINESS.md`.

Instrument limits: GitHub timestamps cannot separate checkout, cache restore,
assembler build, or gate steps; local host timing cannot predict shared-runner
variance; no timing assertion is added to CI.

Owner: gate maintainer.

Trigger: `check` approaches the 14m00s warning reference or the 16-minute 80%
ceiling, a timeout failure occurs, or an assertion would be dropped or
weakened to fit.

Reopen condition: a CI timeout failure, a projected `check` above 13 minutes,
a projected `platform-arm64` above 2 minutes, or any assertion dropped or
weakened.

Falsifier: a timeout failure occurs, an assertion is weakened or dropped, or
`timeout-minutes` changes beyond 20 or 15.

Smallest counterexample check: `current/test/ci_policy.py` accepts the
unmodified workflow and rejects a scratch mutation inserting a `wall-clock`
token and a scratch mutation changing `timeout-minutes: 20` to 25.

## F074 loader scaling

Disposition class: derived constraint with measured cross-check (no throughput
claim).

Derivation (`(derived)` from `arcs/compiler/ARC-PROPOSAL.md` §4.4 and
`tiers/talma_x7/test/module_manifest.tsv`): with `M` modules, `N` namespace
entries per module, `S` source bytes, `A` AST nodes, `U` imports, `R` search
roots, and `B` global rewrites, module graph find/cycle work is `O(M^2)` worst
case; namespace lookup and collision/export checks are `O(N)` per lookup;
rewrite work is `O(A)` copies plus `O(N)` per global reference, worst
`O(A * N)`; memory is `O(S + A + M + exports)`. The manifest has 18 `cmp/*`
module rows plus the root row (19 rows total; `M = 18` for the graph bound,
with `18^2 = 324` per full graph scan).

Measurement (`(measured)`): generated scratch fixtures with K=10, 20, and 40
modules and fixed total N=1000 definitions (per module 100, 50, and 25) in the
`gen_modules` shape from `benchmarks/compiler/run.sh`; each fixture compiled
twice with `B` and produced byte-identical CLIF before timing (K=10: 193787
bytes sha256 `49d5b18ea0ddcfb9bafe8693c54a068381b907a3395559dc332e2da7217f3be8`;
K=20: 196257 bytes sha256
`66454936d493c86dde2a0863559a6279c15cc38b8af817db682228e1850ce944`; K=40:
198250 bytes sha256
`ef9c6a113b80cc839c0bc4509b6f28b22d2e6c64bf8e29989f6ff27afb6f0bb4`, matching
the committed `modules K=40 per=25` row). One warm-up and N=9 timed compiles
with `python3 time.perf_counter`:

| modules | per module | total definitions | min (s) | median (s) | population variance | step median ratio |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 100 | 1000 | 0.095523 | 0.096290 | 2.469e-07 | base |
| 20 | 50 | 1000 | 0.093282 | 0.094073 | 1.008e-06 | 0.98x |
| 40 | 25 | 1000 | 0.095360 | 0.096337 | 9.089e-07 | 1.02x |

Committed `current/COMPILER_BENCHMARK.md` rows (`(measured)` in that record):
module rows `modules K=10 per=25` 0.015838 s, `modules K=20 per=25` 0.032387 s,
and `modules K=40 per=25` 0.114589 s; single-file rows `single M=250` 0.016225
s, `single M=500` 0.032316 s, and `single M=1000` 0.114601 s. At the same
total definition count, module-count medians and single-file medians are close:
N=250 0.015838 versus 0.016225 s, N=500 0.032387 versus 0.032316 s, and N=1000
0.114589 versus 0.114601 s; the growth tracks total definitions across the
recorded range.

Command: `gen_modules(root_dir, k, per)` from `benchmarks/compiler/run.sh` for
`(k, per)` in `(10, 100)`, `(20, 50)`, and `(40, 25)`;
`B <fixture>/main.talma > clif` twice with `cmp`; one warm-up and N=9 timed
compiles under 4 GB vmem (`RLIMIT_AS`) and 60 s (`RLIMIT_CPU`).

Instrument: `python3 time.perf_counter` around one process exec; emitted CLIF
byte comparison for determinism; quiet check passed before timing.

Caps: 4 GB vmem and 60 s per compile; quiet check passed.

Variance: population variance reported in the table; medians stay in the
0.094-0.096 s range at fixed total N=1000 across K=10-40; the measurement
includes process start.

Instrument limits: timing includes process start and cannot separate load,
parse, typecheck, or emit phases, and three module counts support an
observation of scaling, not an isolated loader bound; the single-file rows do
not isolate loader work either.

Owner: loader tier or measurement owner.

Trigger: any performance claim or a measured superlinear bound violation.

Reopen condition: a performance claim is made, a measured step ratio violates
the derived `O(M^2)`/`O(N)` bound, or the module layout changes.

Falsifier: a claim without the full record or a measured step ratio violating
the derived bound.

Smallest counterexample check: the smallest generated module fixture compiles
deterministically across two runs; a measured three-size step above the
derived `M^2`/`N` bound would refute this closure.

## F079 buffer rebuild temporary drop closure

`(measured)` Added in `talma_k16` without changing the `F011`, `F049`, or
`F070` dispositions or the `T-C3`/`T-C4` text. Before-failing parent compiler from
`tiers/talma_k14/frozen.clif` on
`tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma` and
`current/test/f079_buffer_rebuild_drop.talma` exits 0 with empty stdout,
interposer `MFL 3 2 1 82`, and Valgrind `definitely lost: 40 bytes in 1 blocks`
with no invalid access. After-passing child compiler from `current/frozen.clif` on the same
fixtures exits 0 with byte-identical output (empty stdout), interposer `MFL 3 3 0 82`
(`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`), and Valgrind
`ERROR SUMMARY: 0 errors from 0 contexts` with no invalid access. Bound-let
control `current/test/f079_buffer_rebuild_control.talma` gives `MFL 3 3 0 82`
and Valgrind clean on both parent and child. The emitted-CLIF structural guard
positive and fault compilers for disabled fix, corrupted drop target, and
overbroad bare-TVar drop compile, assemble, link, run, and are rejected by
`K16b`. `tiers/talma_c3/test/arr_rebuild.talma` records `MFL 4 4 0 136` on
both parent k14 and child k16 without claiming `F011` or `arr_rebuild` closed.
`F079` is resolved in `docs/FINDINGS.md` with `closure:3`, and the register
keeps `rows=79` and `closure=3`.

## Non-claims

- No phase-2 tool benchmark is claimed; no phase-2 tool benchmark is
  implemented, and no `bdu`, `bfd`, `bjq`, or `bgrep` measurement is claimed.
- No performance claim is made beyond the recorded measurements and their
  conditions.
- No timing threshold and no timing pass/fail rule is asserted in CI or in
  this record; the record carries no timing threshold.
- No compiler source, seed, or workload timing behavior change occurs in
  `talma_k6`; the compiler source and seed are byte-identical to retained
  `tiers/talma_k5/` (copy identity 20/20, seed delta 0).
- No reuse claim is made for `Array` or `Buffer`; the 40-byte leak on
  `reuse_buffer_nofire` was open finding `F079` (`closure:3`) at the `talma_k6`
  freeze, is resolved in `talma_k16`, and was not closed in `talma_k6`; no thread-safety claim is made for `Stat` or the shared
  platform scratch bytes.

## talma_k17 instruction cost note

The `talma_k17` record-only fixed-input instruction cost instrument
(`current/test/perf_instructions.py`, record `current/INSTRUCTION_COST.md`,
checker `current/test/instruction_cost_policy.py` emitting
`INSTRUCTION COST POLICY OK`) changes no compiler source, seed, or workload
source and adds no timing threshold and no CI timing assertion. `F079` remains
resolved with `closure:3`; `F011`, `F049`, `F070`, and all carried rows keep
their recorded status and dispositions; `T-C3`/`T-C4` remain not met under the
unchanged `F049`/`F070` process-lifetime tradeoff; `docs/FINDINGS.md` stays at
`rows=79` and `closure=3`.
