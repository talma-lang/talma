# talma_m4 proposal: `std/sys` host constants and `std/io` streams and files

As-built record for the library-only m4 tier of the phase 1 item 2 arc
(`talma_stdlib/ARC-PROPOSAL.md` §5.1-§5.4, §7 m4 row `:681`). Baseline:
`main` at `0be28483fa9e43b5b76fd39c07137688318d6817`, working tree clean.
Parent seed: `talma_m3/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

Evidence labels: **measured** names command, conditions, and output;
**derived** names premises and step; **hypothesis** names the settling
observation. Load-bearing claims state a falsifier.

---

## 1. Claim, scope, and compiler decision

`talma_m4` adds two standard library modules under
`talma_stdlib/lib/std/`: `sys.talma` (`std/sys`: `lastError`, errno and host
constants) and `io.talma` (`std/io`: standard stream descriptors, `readOnce`,
`writeAll`, `openRead`, `openCreate`, `openAppend`, `closeFd`). It is
library-only: `talma_m4/src/compiler.talma` is byte-identical to
`talma_m3/src/compiler.talma` (12153 lines, sha256
`f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`) and
`talma_m4/frozen.clif` is byte-identical to `talma_m3/frozen.clif` (1104842
bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`). No
builtin, type, cell, prelude, drop, loader, or emitter change is made.

**Compiler baseline decision.** The m3 seed already supplies the extern
declaration path, i32/i64 numeric bridge, pointer arithmetic,
`loadI8`/`storeI8`/`loadI32`, and static `bytes` declarations needed by
`std/sys`/`std/io`; no new compiler feature is required. Auditor baseline
probe at `0be28483`: a temporary `std/sys`+`std/io` using
`(extern "__errno_location" () ptr)`, 3-arg `open`, `read`/`write`/`close`, a
static `bytes` scratch, a module importing `std/sys`, and i32 libc results
compiled with m3 seed `-I`, linked, and ran; missing-path `openRead` returned
`-1` with `lastError == 2`, and create/write/read/close round-tripped
`hello`. The probe was removed. Falsifier: m3 seed rejects a required extern,
bridge operation, static scratch, or imported `std/sys`; none observed.

**Scope.** Create `talma_m4/src/compiler.talma`, `talma_m4/frozen.clif`,
`talma_m4/check-step.sh`, `talma_m4/PROPOSAL.md`,
`talma_m4/FREEZE_READINESS.md`, `talma_m4/test/{sys_constants,io_streams,
io_files,io_write_modes,io_fdloop,io_perm}.talma`,
`talma_stdlib/lib/std/{sys,io}.talma`, plus README/BENCHMARKS/
`docs/PERFORMANCE_DISCIPLINE.md:132` and CI line 17. **Out of scope:**
`std/env`/`std/stat`/`std/dir`/`talma_build.sh` (m5-m8), `malloc`/`free`/
`memcpy`/`getenv`/`stat`/`lstat`/`opendir`/`readdir`/`closedir`, new
builtins/types/cells/drop, `Result`/`Option`, growable buffers, portability
layer, prior-tier edits, `RESULTS.md`.

---

## 2. Baseline verification

```
$ git rev-parse HEAD
0be28483fa9e43b5b76fd39c07137688318d6817
$ git status --short
(no output)
$ wc -c talma_m3/frozen.clif
1104842 talma_m3/frozen.clif
$ sha256sum talma_m3/frozen.clif talma_m3/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_m3/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_m3/src/compiler.talma
$ sed -n '17p' .github/workflows/ci.yml
      - run: bash talma_m3/check-step.sh
$ ls talma_stdlib/lib/std
args.talma bytes.talma path.talma
$ ls talma_m4
ls: cannot access 'talma_m4': No such file or directory
$ wc -l talma_m3/src/compiler.talma
12153 talma_m3/src/compiler.talma
```

Host measured at this run: `uname -srm` = `Linux 7.3.8-378.current x86_64`;
`ldd --version` = `ldd (Solus) 2.44` (glibc); `id -u` = `1000` (non-root);
fixtures run under `umask 022` for the created-file mode check.

---

## 3. Host assumptions and libc extern boundary

Host scope is 64-bit Linux with glibc. Extern declarations are exactly:

- `std/sys`: `(extern "__errno_location" () ptr)` at `sys.talma:3`.
- `std/io`: `read`, `write`, 3-arg `open`, `close` at `io.talma:5-8`:
  `read ((fd i32) (buf ptr) (n i64)) i64`;
  `write ((fd i32) (buf ptr) (n i64)) i64`;
  `open ((path ptr) (flags i32) (mode i32)) i32`;
  `close ((fd i32)) i32`.

C widths stay at the extern boundary: `fd`, flags, mode, and `open`/`close`
returns are `i32`; `read`/`write` return `ssize_t` as `i64`; errno is `i32` at
`*__errno_location()` widened to `i64` by `lastError`. Public signatures use
`i64`. Only stdlib modules declare libc externs; fixtures use `std/io`/
`std/sys` and only `(extern "exit" ((code i32)) noreturn)` for exits. No
`malloc`, `free`, `memcpy`, `getenv`, `stat`, `lstat`, `opendir`, `readdir`,
or `closedir` is declared in m4.

Host constants checked explicitly by `sys_constants.talma` (fail fixture when
a value differs; non-Linux/musl/32-bit/differing ABI fails explicitly; no
portability layer):

| export | value | export | value |
|---|--:|---|--:|
| `errnoIntr` | 4 | `oRdOnly` | 0 |
| `errnoNoEnt` | 2 | `oWrOnly` | 1 |
| `errnoBadFd` | 9 | `oCreat` | 64 |
| `errnoAcces` | 13 | `oTrunc` | 512 |
| `mode0644` | 420 | `oAppend` | 1024 |

---

## 4. As-built API contract

### 4.1 `std/sys` (`talma_stdlib/lib/std/sys.talma`, 17 lines)

`(export lastError errnoIntr errnoNoEnt errnoBadFd errnoAcces oRdOnly oWrOnly
oCreat oTrunc oAppend mode0644)` only. `lastError` at `:5` calls
`__errno_location`, loads i32 errno via `loadI32`, returns widened `i64`;
does not clear or set errno. Constants are zero-argument functions at
`:8-17`. No allocation, no `bytes`, no data declarations, no `use`.

### 4.2 `std/io` (`talma_stdlib/lib/std/io.talma`, 96 lines)

`(export fdStdin fdStdout fdStderr readOnce writeAll openRead openCreate
openAppend closeFd)` only; exactly one top-level `(use "std/sys")`; one
private `(bytes ioPathScratch "...")` at `:10` of exactly 4096 ASCII bytes
(single-threaded assumption; no caller access; no truncation); private
helpers `fdValid :12`, `ioWriteGo :31`, `ioPathScanNul :54`,
`ioCopyPath :61`, `ioOpenPath :67`.

Signatures:

- `fdStdin () -> i64 = 0` (`:15`), `fdStdout () -> i64 = 1` (`:16`),
  `fdStderr () -> i64 = 2` (`:17`).
- `readOnce ((fd i64) (buf ptr) (cap i64)) -> i64` (`:19`).
- `writeAll ((fd i64) (buf ptr) (n i64)) -> i64` (`:43`).
- `openRead ((path ptr) (len i64)) -> i64` (`:83`).
- `openCreate ((path ptr) (len i64)) -> i64` (`:86`).
- `openAppend ((path ptr) (len i64)) -> i64` (`:89`).
- `closeFd ((fd i64)) -> i64` (`:92`).

Valid fd range is `0 <= fd <= 2147483647`; outside values are structural
invalid and never narrowed into libc.

Sentinels and validation order:

| function | structural invalid (-2/-1) | scratch/cap | libc error | success |
|---|---|---|---|---|
| `readOnce` | `-2`: fd outside range, `cap < 0`, `buf == 0` | none | `-1` (lastError from read; EINTR not retried) | bytes read `>=0`; `0` EOF |
| `writeAll` | `-2`: fd outside range, `n < 0`, `buf == 0` | none | `-1` non-EINTR error; EINTR retried internally; `w == 0` zero-progress `-1` | `0` after all `n` bytes |
| `openRead`/`openCreate`/`openAppend` | `-2`: `path == 0`, `len < 0`, embedded NUL in `len` bytes | `-3`: `len > 4095` | `-1` (lastError from open) | fd `>=0` |
| `closeFd` | `-1`: fd outside range (no libc; errno unchanged) | none | `-1` (lastError from close; EINTR not retried) | `0` |

- **`readOnce`**: structural checks first; then exactly one libc `read` with
  count `cap` (including `cap == 0`, which returns 0 for a valid fd and `-1`
  for a closed fd). `buf` must be non-null even at cap 0. Negative libc result
  returns `-1` and leaves lastError from read; `EINTR` returned as `-1`, not
  retried. Nonnegative result returns `0..cap`; short reads returned as
  observed; `0` EOF.
- **`writeAll`**: structural checks first; `n == 0` returns `0` without libc;
  `n > 0` loops writing from `buf` at increasing offset. On `w < 0`, reads
  `lastError`; if `EINTR`, retries same offset/remaining without progress;
  otherwise returns `-1` with lastError from libc. `w == 0` returns `-1`
  immediately (no unbounded loop; errno unchanged/unspecified because libc did
  not set it). `w > 0` advances; complete returns `0`. Partial bytes written
  before a later error remain written; no rollback. A `write` returning more
  than requested is outside libc contract and not relied on (loop base uses
  `off >= n`).
- **Open wrappers**: validation order: (1) `path == 0` or `len < 0 -> -2`;
  (2) scan exactly `len` bytes for byte 0 -> `-2` (NUL check precedes capacity;
  non-UTF-8 accepted; no read past `len`); (3) `len > 4095 -> -3`; (4) copy
  `len` bytes verbatim into scratch, store 0 at `scratch[len]`, call 3-arg
  libc `open`; i32 result `<0 -> -1` (lastError from libc), else widened i64
  fd. Structural failures never call libc and do not change errno. Empty path
  `len == 0` passes empty C string -> `-1`/`ENOENT`. `len == 4095` accepted
  through scratch check and goes to libc; len 4096 returns `-3`.
- **Flags/modes**: `openRead`: `oRdOnly` (0), mode 0; `openCreate`:
  `oWrOnly|oCreat|oTrunc` = 1|64|512 = 577, mode `mode0644` (420);
  `openAppend`: `oWrOnly|oCreat|oAppend` = 1|64|1024 = 1089, mode 420.
  Created permissions are `0644 & ~umask`; gate runs under umask 022 and
  checks mode 644. `openCreate` truncates; `openAppend` appends/creates;
  `openRead` requires existing file (`-1`/ENOENT if missing).
- **`closeFd`**: fd outside range returns `-1` without libc (errno unchanged);
  otherwise calls libc `close` once; returns 0 for 0, `-1` otherwise with
  lastError from close. No retry on EINTR; a close interrupted by EINTR leaves
  fd state unspecified and the caller must not reuse it.
- **Ownership/padding**: fds are caller-owned i64 values with no finalizer;
  library never closes an fd except in `closeFd`; standard descriptors 0/1/2
  may be passed to read/write and are not closed by the library. No structs or
  padding added; static scratch is 4096 bytes with NUL at `scratch[len]`; byte
  buffers/file contents are exact with no implicit NULs. All validation and
  capacity checks precede scratch write/libc call; structural failures write
  nothing.
- `lastError` is exported from `std/sys`; `std/io` does not re-export it.

---

## 5. Inherited gate adaptations and diff summary

`talma_m4/check-step.sh` (4147 lines) copies `talma_m3/check-step.sh` with
only these adaptations; no inherited assertion, condition, sed, cap, timeout,
fixture path, threshold, or model-corpus call was changed:

1. Header `SRC` -> `talma_m4/src/compiler.talma`, `PARENT_FROZEN` ->
   `talma_m3/frozen.clif`; echo/chain labels P(m3)/A(m4)/B(m4); step-1
   assembler fail label m3; gate (5) info m4; final size behavior unchanged.
2. Existing ancestor builds unchanged: W6 `w6_P0` from `talma_s3/frozen.clif`;
   `s4gp` from `talma_s4/frozen.clif` for M1a/M1j/M1k; `m1gp` from
   `talma_m1/frozen.clif` for M2a before-failing wrong root `main` checks. No
   new ancestor compiler is needed.
3. `M1i` frozen-seed comparisons and `M2c` seed comparisons/self-reproduction
   point to `talma_m4/frozen.clif`. Inherited M3c historical m3-vs-m2 identity
   and m3 seed checks left unchanged; they remain true because m4 source/seed
   equal m3.
4. Tier labels/comments naming parent m2/child m3 in M2a/M2b/M3a/M3b updated
   to P=m3/B=m4 (including M2b absent-`std/args.talma` empty-`-I` comment and
   M3a/M3b empty-`-I` labels); m1/s4/s3 grandparent labels left accurate.
5. Appended M4a-M4e gates before final size line.

`diff -u talma_m3/check-step.sh talma_m4/check-step.sh`: +619/-52 lines
(header/seed/label changes plus 581-line appended M4 block).

---

## 6. Fixtures and gate plan

Fixtures (exactly six; no additional fixtures):

| fixture | lines | role |
|---|--:|---|
| `sys_constants.talma` | 6 | uses `std/sys` only; every constant table value; `lastError >= 0`, twice equal |
| `io_streams.talma` | 12 | fd constants; structural invalid read/write; stdin short reads/EOF/cap0; exact stdout/stderr writes |
| `io_files.talma` | 56 | create/read/append/truncate/missing/closed-fd/read-only/non-UTF-8/exact bytes/mode/flags/open path validation/len4095-vs-4096/NUL precedence/fd width boundaries |
| `io_write_modes.talma` | 18 | `ok` mode (`partial`/`eintr`) writes 12 bytes and verifies readback; `err` mode (`zero`) expects `writeAll == -1` |
| `io_fdloop.talma` | 18 | 100 iterations: openCreate+write+close, openAppend+write+close, openRead+read+close, missing openRead `-1`, plus final double-close `-1` on already-closed fd |
| `io_perm.talma` | 15 | existing mode-0444 file: `openCreate` returns `-1`, `lastError == errnoAcces` (13); gate runs only non-root, explicit info skip on root |

**M4a:** `sys_constants` and `io_streams` compile/link/run exit 0 with P=m3
and B=m4 under `-I talma_stdlib/lib`; P/B emitted CLIF byte-identical; heap
interposer `MFL 0 0 0` on both; valgrind clean when installed; before-failing
P and B with empty `-I` fail `module not found` naming `std/sys` and `std/io`
respectively. Fault `sys_const` mutates `errnoIntr` to 5 and breaks
`sys_constants`; `sys_last_error` mutates `lastError` to 0 and breaks
`io_files` (M4b).

**M4b:** `io_files` P/B emit identical and both run exit 0 under umask 022;
created file mode checked 644 (non-UTF-8 path argument built by a helper shell
script so `timeout` receives ASCII argv); heap `MFL 0 0 0`; valgrind clean; `io_perm`
non-root run passes, MFL `0 0 0`, valgrind clean (root host explicit info
skip); faults `sys_last_error`, `io_open_nul`, `io_open_cap`, `io_open_error`,
`io_read_error`, `io_close_sentinel` each match nonempty and make `io_files`
fail (compile failure or nonzero exit).

**M4c:** build `LD_PRELOAD` `m4write.so` wrapping `write` only for fd>=3 with
`M4_WMODE`:
- `partial`: each call delegates at most 1 byte and returns actual count;
- `eintr`: first call sets errno EINTR and returns -1; subsequent delegate;
- `zero`: first call returns 0 without writing; subsequent delegate;
destructor prints `WRI <mode> <calls>`.
`io_write_modes` compiles P/B emit-identical and normal runs exit 0; under
`M4_WMODE=partial`/`ok` (`WRI partial 12`), `eintr`/`ok` (`WRI eintr 2`,
>=2), `zero`/`err` (`WRI zero 1`, writeAll `-1` without hang) exit 0;
heap `MFL 0 0 0`; valgrind clean. Faults: `write_eintr` disables EINTR retry;
`write_partial` returns after first positive write; `write_zero` treats
`w==0` as success; each match nonempty and makes its interposed mode run
fail. Optional `/dev/full` arm is not separately exercised (normal write
errors covered by `io_files` read-only/closed fd; host condition recorded).

**M4d:** build `LD_PRELOAD` `m4fd.so` wrapping `open`, `openat`, `close`;
`OPEN` counts successful opens (ret >=0), `CLOSE` counts successful closes
(ret ==0), tracked fd set ensures error opens excluded and failed/double
closes do not decrement live; destructor prints `FDL <open> <close> <live>`.
`io_fdloop` P/B emit-identical and exit 0 normally; under `m4fd.so` requires
exact `FDL 300 300 0` (`LD_PRELOAD` passed via `timeout 10 env LD_PRELOAD=...`
so the timeout process itself is not preloaded); heap `MFL 0 0 0`; valgrind
clean. Fault `close_skip`
mutates `closeFd` to skip the libc close for fd 3 and return 0 (other fds
still close) so the fixture's final already-closed-fd `-1` check still passes;
binary exits 0 with `FDL 300 299 1` (LIVE > 0). Gate comments that handle leaks
are visible only to this fd interposer.

**M4e:** inherited gate (5)/(8), 24c/24d/24e, own-CLIF zero-prelude check,
source top-level `use`/`export` scan, seed equality/self-reproduction all
remain with M1i/M2c seed paths m4; M3c historical m3-vs-m2 checks unchanged.
Added explicit `cmp -s` m4 source vs m3 source and m4 frozen vs m3 frozen;
frozen equals converged `clif_B`; size 1104842; sha256 check when available
else info skip; frozen self-reproduction `B < talma_m4/src/compiler.talma`
byte-identical; byte-check fault mutates scratch frozen/source and requires
`cmp -s` to detect both. Library policy check verifies: `std/io` exactly one
top-level `(use "std/sys")`; `std/sys` no `use`; compiler source no top-level
`use`/`export`; extern names exactly `__errno_location` in `std/sys` and
`read`/`write`/`open`/`close` in `std/io`; no `(data`/`(externData`/
`(malloc`/`(free` in either; `std/io` exactly one `(bytes ...)` declaration
named `ioPathScratch` with 4096-byte payload; `std/sys` no bytes declarations;
exports exactly the 11 `std/sys` names and 9 `std/io` names (no `lastError`
re-export); scratch-length fault removes one dot from a scratch copy of
`io.talma` and requires the policy checker to fail. Inherited model corpus
`(s1-model)` unchanged.

---

## 7. Asymptotic analysis and instruments

| feature/pass | derived time | derived space | falsifier |
|---|---|---|---|
| `lastError`, constants | O(1) | O(1) | nonconst work/allocation |
| `readOnce` | O(1) checks + one libc read copying up to `cap` bytes | O(1) extra; caller buffer | hidden allocation; read beyond cap; retry EINTR |
| `writeAll` | O(1) checks + O(n) bytes + one or more syscalls proportional to partial progress/EINTR retries | O(1) extra; caller buffer | dropped bytes; unbounded zero-progress loop; hidden allocation; wrong error sentinel |
| open wrappers | O(path len) scan + copy (<=4095) + one open syscall | static 4096 scratch + O(1) stack; no allocation | OOB scratch write; allocation; accepting len>4095; calling libc on structural failure |
| `closeFd` | O(1) | O(1) | new handle state/leak; libc call on invalid fd |

No performance claim; no `talma_m4/RESULTS.md`; no timing measurement owed.
Instruments: inherited heap interposer `s1mc.so` (`MFL 0 0 0` on all m4
fixtures), `m4write.so` (WRI modes/counts), `m4fd.so` (FDL live handles),
valgrind memcheck clean on all fixtures run normally when installed. Valgrind
cannot see fd handles or RC imbalance; heap interposer cannot see handles; fd
interposer reports counts/live handles only. Root hosts skip `io_perm` with
explicit info; `/dev/full` optional arm recorded as not separately exercised.

---

## 8. Deviations and tracked findings

**Deviations:** none from the API contract. Implementation choices: static
`ioPathScratch` is a 4096-dot `bytes` declaration; open path capacity checks
`len > 4095` before copy and stores NUL at scratch[len]; path NUL scan uses
the shared `ioPathScanNul` helper; write loop base uses `off >= n` so an
out-of-contract over-write cannot drive a negative remaining count. Fault
`close_skip` skips libc close only for fd 3 (returning 0) so the fixture's
final double-close `-1` expectation still passes while LIVE becomes 1;
documented in gate and FREEZE. Optional `/dev/full` arm not separately run;
`io_files` covers read-only/closed-fd write errors. Gate portability fixes: the
non-UTF-8 fixture argument is built by a small shell helper invoked through
`timeout`, after the GitHub runner `timeout` rejected raw non-UTF-8 argv with
exit 125; local `timeout` accepted the raw argument. M4d fd-interposer runs
put `LD_PRELOAD` after `timeout` via `env`, after the GitHub runner `timeout`
emitted its own FDL destructor line (`FDL 0 3 0`) alongside the fixture line;
local Solus timeout emitted none. Fixture observations are unchanged.

**Tracked findings carried unchanged** (full file/line list in
`talma_m4/FREEZE_READINESS.md`): `assembler/README.md:11,33`;
`BASELINE.md:35,49`; `talma_tier23/BENCHMARK_MATRIX.md:36,43`;
`talma_strings/ARC-CLOSURE.md:16,76` (PR #12 stale open/pending; "Predictors"
typo for "Predicates"); `docs/PERFORMANCE_DISCIPLINE.md:132-133` P1b wording;
`talma_m1/FREEZE_READINESS.md:243` "3.2x-3.2x";
`talma_benchmarks/strings/build_fmt/build_fmt_s4.talma:13-57` with verified
correction that all seven helpers are live (handover dead-helper claim stale);
`bufPushDec` `talma_s3/src/compiler.talma:962-967,969-975`; F1 `errNonAscii`
`talma_m2/src/compiler.talma:212,1357`; m1 path-identity/`externData`/
late-diagnostic limits; ARC-PROPOSAL PR #13 low notes and m2 review low notes
(corrected specifics); m3 tuple/destructuring no-malloc segfault finding at
`talma_m2/src/compiler.talma:7895` with minimal reproducer and owner
compiler/tuple tier. New m4 design constraints/conditions recorded in FREEZE:
close EINTR leaves fd state unspecified and is not retried; static scratch is
single-threaded; root permission arm skipped with explicit info; `/dev/full`
optional arm not separately exercised.
