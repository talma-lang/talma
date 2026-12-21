# talma_m4 freeze-readiness: `std/sys` and `std/io`

Built, self-hosting, gates green from the `talma_m3` seed, with all inherited
gates and the model corpus green. This is the as-built record for
`talma_m4/PROPOSAL.md` and the m4 row of `talma_stdlib/ARC-PROPOSAL.md` §7.

- Source: `talma_m4/src/compiler.talma`, 12153 lines, byte-identical to
  `talma_m3/src/compiler.talma`, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- Parent seed: `talma_m3/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Frozen seed: `talma_m4/frozen.clif`, 1104842 bytes, byte-identical to
  `talma_m3/frozen.clif`, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Gate command: `bash talma_m4/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`.
- Libraries: `talma_stdlib/lib/std/sys.talma` (17 lines, sha256
  `1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7`);
  `talma_stdlib/lib/std/io.talma` (96 lines, sha256
  `fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499`).
- Fixtures: exactly `sys_constants.talma`, `io_streams.talma`,
  `io_files.talma`, `io_write_modes.talma`, `io_fdloop.talma`,
  `io_perm.talma`. No additional fixtures, no `RESULTS.md`, no performance
  claim.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd --version` =
  `ldd (Solus) 2.44` (glibc); `id -u` = `1000` (non-root); fixtures run under
  `umask 022` for the mode check.

## What landed

- **`std/sys`** (`sys.talma`): `(export lastError errnoIntr errnoNoEnt
  errnoBadFd errnoAcces oRdOnly oWrOnly oCreat oTrunc oAppend mode0644)` only;
  `(extern "__errno_location" () ptr)` at `:3`; `lastError` at `:5` calls it,
  loads i32 errno via `loadI32`, returns widened `i64`, neither clears nor
  sets errno; constants at `:8-17` with values `EINTR=4`, `ENOENT=2`,
  `EBADF=9`, `EACCES=13`, `O_RDONLY=0`, `O_WRONLY=1`, `O_CREAT=64`,
  `O_TRUNC=512`, `O_APPEND=1024`, `0644=420`. No allocation, bytes, data, or
  `use`.
- **`std/io`** (`io.talma`): exports exactly `fdStdin`, `fdStdout`, `fdStderr`,
  `readOnce`, `writeAll`, `openRead`, `openCreate`, `openAppend`, `closeFd`;
  exactly one `(use "std/sys")`; externs `read`, `write`, 3-arg `open`,
  `close` at `:5-8`; one private `(bytes ioPathScratch "...")` at `:10` of
  exactly 4096 ASCII bytes; helpers `fdValid :12`, `ioWriteGo :31`,
  `ioPathScanNul :54`, `ioCopyPath :61`, `ioOpenPath :67`; exported functions
  at `:15-17`, `:19`, `:43`, `:83`, `:86`, `:89`, `:92`.
  `readOnce`/`writeAll` fd validity `0..2147483647`; structural `-2` checks
  before libc; `writeAll` retries EINTR at same offset, treats `w==0` as
  immediate `-1` zero-progress guard, returns `0` on complete write; open
  wrappers validate path null/len<0 then NUL scan then `len > 4095 -> -3`,
  copy into 4096 scratch, store NUL, call `open` with flags 0 / 577 / 1089
  and mode 0 / 420 / 420; `closeFd` invalid fd `-1` without libc, valid fd
  closes once, returns 0/`-1`, no EINTR retry (fd state unspecified after
  interrupted close). No allocation, data, tuples, lambdas, or hidden scratch.
- **Compiler unchanged:** byte-identical source and seed to m3; no builtin,
  type/cell/prelude/drop/loader/emitter change; fixed point identical to m3
  (parent == child). `std/args`, `std/bytes`, `std/path`, `ARC-PROPOSAL.md`,
  prior tiers, model corpus, benchmarks, assembler, tools, and `STATE.md`
  unchanged.

## Baseline verification and auditor probe

Baseline `main` at `0be28483fa9e43b5b76fd39c07137688318d6817`, clean tree;
m3 frozen 1104842 / `390b27a0…`; m3 source sha `f0b7c6ac…`;
`.github/workflows/ci.yml:17` ran m3 gate; `lib/std` had `args.talma`,
`bytes.talma`, `path.talma`; `talma_m4`, `sys.talma`, `io.talma` absent.

Auditor baseline probe at `0be28483`: temporary `std/sys`+`std/io` with
`(extern "__errno_location" () ptr)`, 3-arg `open`, `read`/`write`/`close`, a
static `bytes` scratch, a module importing `std/sys`, and i32 libc results
compiled under the m3 seed with `-I`, linked, and ran; missing-path
`openRead` returned `-1` with `lastError == 2` (`ENOENT`); create/write/read/
close round-tripped `hello`. Probe removed by auditor.

## Inherited adaptations and diff summary

`talma_m4/check-step.sh` (4147 lines) copies `talma_m3/check-step.sh` with
only these non-header/header changes:

1. Header `SRC` -> `talma_m4/src/compiler.talma`, `PARENT_FROZEN` ->
   `talma_m3/frozen.clif`; echo/chain labels P(m3)/A(m4)/B(m4); step-1
   assembler fail label m3; gate (5) info m4; final size behavior unchanged.
2. Existing ancestor builds unchanged: `w6_P0` from `talma_s3/frozen.clif`;
   `s4gp` from `talma_s4/frozen.clif`; `m1gp` from `talma_m1/frozen.clif` for
   M2a before-failing wrong root `main`. No new ancestor compiler.
3. `M1i` and `M2c` seed paths/self-reproduction point to
   `talma_m4/frozen.clif`; M3c historical m3-vs-m2 identity and m3 seed
   checks left unchanged (still true because m4 source/seed equal m3).
4. Tier labels/comments naming parent m2/child m3 in M2a/M2b/M3a/M3b updated
   to P=m3/B=m4 (including M2b empty-`-I` absent `std/args.talma` comment and
   M3a/M3b empty-`-I` labels); m1/s4/s3 grandparent wording left accurate.
   Conditions, sed expressions, caps, timeouts, fixture paths, thresholds,
   model corpus call, and assertions unchanged.
5. Appended M4a-M4e before final size line.

`diff -u talma_m3/check-step.sh talma_m4/check-step.sh`: +619/-52 lines
(header/seed/label changes plus the 581-line appended M4 block).

## Gate evidence

Command `bash talma_m4/check-step.sh` exits 0 with final line `all checks
passed (.clif size: 1104842 bytes)`. Inherited gates (model corpus, s1 G1-G10,
s2 V1-V14, s3-model, U1-U13, W1-W9, bootstrap/fixed-point, M1a-M1k, M2a-M2c,
M3a-M3c) all pass.

### M4a: `std/sys` constants and `std/io` streams

- `sys_constants` and `io_streams` compiled/linked/ran exit 0 with P=m3 and
  B=m4 under `-I talma_stdlib/lib`; P/B emitted CLIF byte-identical
  (`m4_build_pair` `cmp -s`). `io_streams` normal runs wrote exact stdout
  `out-ok-2` and stderr `err-ok` with stdin file `abcdef`; both P/B runs
  checked.
- Before-failing empty `-I`: P and B both exit 1 with first lines
  `tier11: talma_m4/test/sys_constants.talma:1:1: module not found: module search: std/sys searched: talma_m4/test/ <emptyI>`
  and `tier11: talma_m4/test/io_streams.talma:1:1: module not found: module search: std/io searched: talma_m4/test/ <emptyI>`.
  These demonstrate the absent library files under empty `-I`, not a parent
  compiler limitation (parent m3 compiles the same fixtures with
  `-I talma_stdlib/lib`).
- Interposer: `sys_constants MFL: MFL 0 0 0`; `io_streams MFL: MFL 0 0 0`.
- Valgrind `3.25.0` (`valgrind --leak-check=full --error-exitcode=99
  --log-file=...`): `sys_constants` and `io_streams` exited 0, logs had
  `ERROR SUMMARY: 0 errors from 0 contexts`, no invalid access, no definite
  leak.
- Fault `sys_const`: scratch `sys.talma` sed
  `s/(defn errnoIntr () i64 4)/(defn errnoIntr () i64 5)/` matched nonempty;
  `sys_constants` failed (exit 1).

### M4b: files, modes, errors, width

- `io_files` compiled P/B with byte-identical CLIF; both P/B runs in hermetic
  `$SCRATCH/m4_work` exited 0 under `umask 022`; created file mode checked
  `644`. The non-UTF-8 path argument (byte `FF`) is constructed inside helper
  `$SCRATCH/m4_nonutf8_run.sh` and passed by `exec` to the fixture, so the
  `timeout` wrapper receives only ASCII arguments (GitHub runner `timeout`
  rejected raw non-UTF-8 argv with exit 125 on the first CI run; local run
  accepted it). The fixture still receives and uses the raw non-UTF-8 path.
- `io_perm` P/B compiled identically; uid 1000 non-root run exited 0
  (mode-0444 existing file, `openCreate` `-1`, `lastError == 13`), MFL
  `MFL 0 0 0`, valgrind clean. Root hosts skip `io_perm` run with explicit
  info (host condition recorded; assertion not removed).
- Interposer: `io_files MFL: MFL 0 0 0`; `io_perm MFL: MFL 0 0 0`.
- Valgrind `3.25.0` logs: `io_files` and `io_perm` `ERROR SUMMARY: 0 errors
  from 0 contexts`, no invalid access/definite leak.
- Fault seds (all match nonempty; `io_files` fails):
  - `sys_last_error`: `s/(loadI32 (__errno_location))/0/` -> fail exit 1.
  - `io_open_nul`: `s/(if (icmpEq (ioPathScanNul path len 0) 1)/(if 0/` -> fail.
  - `io_open_cap`: `/defn ioOpenPath/,/defn openRead/ s/^                  -3$/                  -2/` -> fail.
  - `io_open_error`: `/defn ioOpenPath/,/defn openRead/ s/^                            -1$/                            -2/` -> fail.
  - `io_read_error`: `/defn readOnce/,/defn ioWriteGo/ s/^                    -1$/                    -2/` -> fail.
  - `io_close_sentinel`: `s/(if (icmpEq r 0) 0 -1)/(if (icmpEq r 0) 0 -2)/` -> fail.

### M4c: `writeAll` partial, EINTR, zero-progress

`m4write.so` wraps `write` via `dlsym(RTLD_NEXT,"write")`, applies only to
fds >=3, reads `M4_WMODE`: `partial` delegates at most 1 byte per call and
returns actual count; `eintr` first call sets errno EINTR and returns -1 then
delegates; `zero` first call returns 0 without writing then delegates; destructor
prints `WRI <mode> <calls>` to stderr.

- `io_write_modes` P/B compile with byte-identical CLIF and normal runs exit 0.
- Modes (B): `write mode partial: WRI partial 12` (exit 0, exact 12-byte
  readback verified by fixture); `write mode eintr: WRI eintr 2` (exit 0,
  >=2 calls, exact readback); `write mode zero: WRI zero 1` (exit 0, writeAll
  `-1`, no hang).
- `io_write_modes MFL: MFL 0 0 0`; valgrind `3.25.0` log `ERROR SUMMARY: 0
  errors from 0 contexts`.
- Fault seds (match nonempty; interposed fixture fails):
  - `write_eintr`: `s/(if (icmpEq (lastError) (errnoIntr))/(if 0/` -> eintr
    run exit 1 with `WRI eintr 1`.
  - `write_partial`: `s/(ioWriteGo fd buf n (iadd off w))/0/` -> partial run
    exit 1 with `WRI partial 1`.
  - `write_zero`: `/defn ioWriteGo/,/defn writeAll/ s/^                -1$/                0/`
    -> zero run exit 1 with `WRI zero 1`.
- Optional `/dev/full` arm: `/dev/full` is present on this host; it was not
  exercised separately (normal write errors covered by `io_files` read-only
  and closed-fd `writeAll` cases; recorded as host-condition optional skip).

### M4d: fd interposer and loop

`m4fd.so` wraps `open`, `openat`, `close` via `dlsym(RTLD_NEXT,...)`; `OPEN`
counts successful opens (ret >=0); `CLOSE` counts successful closes (ret ==0);
a tracked fd set excludes failed opens and prevents failed/double closes from
decrementing `LIVE`; destructor prints `FDL <open> <close> <live>` to stderr.

- `io_fdloop` P/B emit-identical and exit 0 normally in hermetic temp workdir.
- Under `m4fd.so`: B exits 0 with exact `FDL 300 300 0` (100 iterations ×
  create/append/read successful opens/closes; missing open fails and is
  excluded; final double-close on already-closed fd returns -1 and is not
  counted as CLOSE). `LD_PRELOAD` is passed through `timeout 10 env
  LD_PRELOAD=...` so the timeout wrapper process is not preloaded and emits
  no second FDL destructor line (GitHub runner `timeout` closed 3 fds and
  printed `FDL 0 3 0` on the first CI run; local Solus timeout emitted none).
- Heap interposer: `io_fdloop MFL: MFL 0 0 0`; valgrind `3.25.0` log `ERROR
  SUMMARY: 0 errors from 0 contexts`, no invalid access/definite leak.
- Fault `close_skip`: scratch `io.talma` sed
  `s/(let r (close fd)/(let r (if (icmpEq fd 3) 0 (close fd))/` matched
  nonempty; mutated `closeFd` skips libc close for fd 3 and returns 0, other
  fds still close; binary exits 0 with `FDL 300 299 1` (LIVE > 0), so the
  handle leak is observable only to this fd interposer (heap/valgrind cannot
  see it).

### M4e: fixed point, identity, policy

- `cmp -s talma_m4/src/compiler.talma talma_m3/src/compiler.talma` exit 0;
  `cmp -s talma_m4/frozen.clif talma_m3/frozen.clif` exit 0; gate (5) `same`,
  gate (8) `clif_B == clif_C`, all 1104842 bytes; 24c/24d/24e preserved;
  frozen equals converged `clif_B`; size 1104842; sha256 equals
  `390b27a0…`; own CLIF zero prelude; compiler source no top-level
  `use`/`export`; frozen self-reproduction `B < talma_m4/src/compiler.talma`
  byte-identical. M3c historical m3-vs-m2 checks passed unchanged.
- Byte-check fault: scratch frozen copy with `%main` -> `%maiN` and scratch
  source copy with `(defn main ` -> `(defn main!` both changed one byte/matched
  nonempty; `cmp -s` against real files failed for both.
- Library policy check passed: `std/io` exactly one top-level `(use "std/sys")`;
  `std/sys` no `use`; extern names exactly `__errno_location` in `std/sys` and
  `read`/`write`/`open`/`close` in `std/io`; no forbidden `data`/`externData`/
  `malloc`/`free`; `std/io` one 4096-byte `ioPathScratch` bytes declaration;
  `std/sys` no bytes; export sets exactly the required 11 and 9 names; no
  `lastError` re-export from `std/io`.
- Policy fault: scratch `io.talma` with one dot removed from `ioPathScratch`
  (`s/^(bytes ioPathScratch "\./(bytes ioPathScratch "/`) matched nonempty;
  policy checker returned nonzero.

## Asymptotic analysis and instruments (as built)

| feature/pass | derived time | derived space | falsifier |
|---|---|---|---|
| `lastError`, constants | O(1) | O(1) | nonconst work/allocation |
| `readOnce` | O(1) checks + one libc read copying up to cap bytes | O(1) extra; caller buffer | hidden allocation; read beyond cap; EINTR retry |
| `writeAll` | O(1) checks + O(n) bytes + syscalls per partial progress/EINTR retry | O(1) extra; caller buffer | dropped bytes; unbounded zero-progress loop; hidden allocation; wrong sentinel |
| open wrappers | O(path len) scan/copy <=4095 + one open syscall | static 4096 scratch + O(1) stack; no allocation | OOB scratch write; allocation; accepting >4095; libc call on structural failure |
| `closeFd` | O(1) | O(1) | new handle state/leak; libc call on invalid fd |

No performance claim and no `talma_m4/RESULTS.md`. Instruments limits: heap
interposer counts malloc/free only; write interposer observes fds >=3 only
and reports calls per mode; fd interposer reports successful open/close and
live handle count only; valgrind cannot see fd handles or RC imbalance; none
measures time. Root permission arm skips explicitly with info; `/dev/full`
optional arm recorded as not separately exercised.

## Deviations from the charter

No API or gate-assertion deviations. Implementation choices/fault construction:
`close_skip` skips libc close for fd 3 (returns 0) while other closes still
call libc, satisfying both the required fixture exit 0 and LIVE > 0; optional
`/dev/full` arm not separately exercised; `writeAll` loop base uses
`off >= n` so an out-of-contract over-write cannot produce negative remaining
count (not relied on).

## Tracked findings (file and line)

- `assembler/README.md:11,33`: stale `talma_tier0`/Dart claims.
- `BASELINE.md:35,49`: large-live-set ratios / baseline row discrepancies.
- `talma_tier23/BENCHMARK_MATRIX.md:36,43`: churn prose "faster than Rust" vs
  table Talma 3.12s / Rust 2.36s (T/Rust 1.3×).
- `talma_strings/ARC-CLOSURE.md:16,76`: line 16 says `talma_s4` PR #12 is
  open/merge pending though merged at `0f1a54a`; line 76 has the typo
  "Predictors 0/1" for "Predicates".
- `docs/PERFORMANCE_DISCIPLINE.md:132-133`: P1b gate wall-clock wording
  remains (line 132 current-gate path updated to m4; line 133 unchanged).
- `talma_m1/FREEZE_READINESS.md:243`: "3.2x-3.2x" wording.
- `talma_benchmarks/strings/build_fmt/build_fmt_s4.talma:13-57`: handover
  claims `digGo`/`revRange`/`appNum` are dead; at 85f5924 that claim is
  contradicted because `main` calls `outGo` (which calls `appNum`, which calls
  `digGo` and `revRange`) and `recGo`/`ckGo` (`recGo` calls `appCstr`); all
  seven listed helpers are live. Handover dead-helper claim is stale/unverified;
  live helpers are not labeled dead.
- `bufPushDec` signed i64-min literal defect:
  `talma_s3/src/compiler.talma:962-967` and `:969-975` (carried in
  m1/m2/m3/m4; owner next lexer/literal tier).
- F1 `errNonAscii` unreachable: `talma_m2/src/compiler.talma:212,1357`
  (carried in m3/m4 copy; owner next lexer/literal tier).
- m1-scoped limitations carried: path-string identity/root basename
  (`talma_m1/PROPOSAL.md:114`, `talma_m1/FREEZE_READINESS.md:298`);
  `externData` outside loader rules (`talma_m1/PROPOSAL.md:156-160`);
  post-loader diagnostics line/column only (`talma_m1/PROPOSAL.md:324`).
- ARC-PROPOSAL PR #13 low notes: (1) §5.1 says `i64`/`String`/`ptr` cross-use
  is unrelied while §11 says `i64`/`String`/`StringView`; (2) §5.1 lists
  `argc` among libc extern widths though `argc` is the formal entry parameter;
  (3) `dirNextInto` invalid-handle rule names `-1`/`0` without stating whether
  all non-positive values return `-4`.
- m2 review low notes: (1) inherited `M1i` step name now checks the m2 frozen
  seed (M1i seed path now `talma_m4/frozen.clif` in copied gate); (2) `M2b`
  before-failing with empty `-I` demonstrates absent `std/args.talma` rather
  than a parent compiler limitation (also gate adaptation section); (3)
  `argCount(-n) = -2` shares the invalid-argument sentinel.
- m3 finding carried: inherited m2 compiler segfault in `emitFnDecls`/
  `fnEntrySig` (`talma_m2/src/compiler.talma:7895`) on user tuple/
  destructuring without `extern "malloc"`. Minimal reproducer:
  `(extern "exit" ((code i32)) noreturn) (defn f ((x i64)) i64 (let (a b)
  (tuple x 2) (iadd a b))) (defn main () i32 0)` -> exit 139 without malloc
  extern; compiles with `(extern "malloc" ((size i64)) ptr)`. Owner compiler/
  tuple lowering tier; m3/m4 libraries avoid tuple and make no compiler edit.
- New m4 design constraints/conditions: `closeFd` does not retry EINTR; an
  interrupted close leaves fd state unspecified and the caller must not reuse
  it; `ioPathScratch` is a single-threaded 4096-byte static buffer; root hosts
  skip `io_perm` with explicit info; optional `/dev/full` arm not separately
  exercised. No new compiler/library defect was discovered in m4.
