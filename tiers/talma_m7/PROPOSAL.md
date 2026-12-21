# talma_m7 proposal: `std/dir` directory traversal

As-built record for the library-only m7 tier of the phase 1 item 2 arc
(`talma_stdlib/ARC-PROPOSAL.md` §5.1-§5.4, §7 m7 row `:684`). Baseline:
`main` at `bdf3c393b6829ed0b5fd2f1826efea2c148c5b89`, working tree clean.
Parent seed: `talma_m6/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

Evidence labels: **measured** names command, conditions, and output;
**derived** names premises and step; **hypothesis** names the settling
observation. Load-bearing claims state a falsifier.

---

## 1. Claim, scope, and compiler decision

`talma_m7` adds one standard library module under
`talma_stdlib/lib/std/`: `dir.talma` (`std/dir`: `dirOpen`, `dirNextInto`,
`dirClose`) over Linux x86_64 glibc `opendir`/`readdir`/`closedir`. It is
library-only: `talma_m7/src/compiler.talma` is byte-identical to
`talma_m6/src/compiler.talma` (12153 lines, sha256
`f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`) and
`talma_m7/frozen.clif` is byte-identical to `talma_m6/frozen.clif` (1104842
bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`). No
builtin, type, cell, prelude, drop, loader, or emitter change is made.

**Compiler baseline decision.** The m6 seed already supports extern
declarations returning/passing `ptr`, the i64-to-ptr 64-bit bridge for opaque
directory handles, byte/pointer builtins, static `bytes` scratch, and
duplicate identical `__errno_location` extern deduplication with `std/sys`.
The charter records the auditor arena probes at the m6 seed: a temporary
`std/dir`-style module with `(extern "opendir" ((path ptr)) ptr)`,
`(extern "readdir" ((d ptr)) ptr)`, `(extern "closedir" ((d ptr)) i32)`, i64
wrapper signatures, and pattern-free handle passing compiled, linked, and ran
(`dirOpen -> dirNextInto -> dirClose`, exit 0); a second probe confirmed
duplicate identical `__errno_location` externs in two stdlib modules
deduplicate under the loader. Falsifier: the m6 seed rejects the pointer
externs, i64 handle bridge, duplicate errno extern, scratch, or `std/dir`;
none observed. No compiler prerequisite appeared; no compiler edit was made.

**Scope.** Create `talma_m7/src/compiler.talma`, `talma_m7/frozen.clif`,
`talma_m7/check-step.sh`, `talma_m7/PROPOSAL.md`,
`talma_m7/FREEZE_READINESS.md`, five fixtures under `talma_m7/test/`
(`dir_api.talma`, `dir_fdloop.talma`, `dir_validate.talma`, `dir_err.talma`,
`dir_perm.talma`), and `talma_stdlib/lib/std/dir.talma`. Modify only
`README.md`, `BENCHMARKS.md`, `docs/PERFORMANCE_DISCIPLINE.md:132`, and
`.github/workflows/ci.yml:17`. **Out of scope:** `talma_build.sh` (m8),
`std/bytes`/`std/sys` imports, `malloc`/`free`/`data`/`externData`/tuple/
lambda, Talma heap allocation, hidden fd calls, compiler/drop-walker edits,
portability layer, prior-tier edits, `RESULTS.md`, benchmark runs.

---

## 2. Baseline verification

```
$ git rev-parse HEAD
bdf3c393b6829ed0b5fd2f1826efea2c148c5b89
$ git status --short
(no output)
$ wc -c talma_m6/frozen.clif
1104842 talma_m6/frozen.clif
$ sha256sum talma_m6/frozen.clif talma_m6/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_m6/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_m6/src/compiler.talma
$ sed -n '17p' .github/workflows/ci.yml
      - run: bash talma_m6/check-step.sh
$ ls talma_stdlib/lib/std
args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma
$ ls talma_m7
ls: cannot access 'talma_m7': No such file or directory
```

The baseline `talma_m6/check-step.sh` was reported green at the same tree:
exit 0, final line `all checks passed (.clif size: 1104842 bytes)`.
Host measured at this run: `uname -srm` = `Linux 7.3.8-378.current x86_64`;
`ldd --version` = `ldd (Solus) 2.44` (glibc); `id -u` = `1000` (non-root);
`umask` = `0022`; `/tmp` filesystem type `tmpfs`.

---

## 3. Host assumptions, libc externs, and ABI probe

Host scope is 64-bit Linux x86_64 with glibc. `std/dir` declares exactly
four externs at `talma_stdlib/lib/std/dir.talma:3-6`:

```
(extern "opendir" ((path ptr)) ptr)
(extern "readdir" ((d ptr)) ptr)
(extern "closedir" ((d ptr)) i32)
(extern "__errno_location" () ptr)
```

C signatures: `DIR *opendir(const char *)`, `struct dirent *readdir(DIR *)`,
`int closedir(DIR *)`; `__errno_location` returns a pointer to the thread's
`int` errno. Public API uses i64 handles; `opendir` pointer result is returned
as i64 and `readdir`/`closedir` take i64 handles passed to `ptr` parameters
through the inherited 64-bit bridge. `std/dir` declares `__errno_location`
privately to clear errno before `readdir` and distinguish end (`errno == 0`)
from error (`errno != 0`); the loader deduplicates this identical extern
against `std/sys` when both modules are linked. No `std/bytes` or `std/sys`
import, no `malloc`/`free`/`data`/`externData`/tuple/lambda, and no Talma heap
allocation. Hidden file descriptor inside `DIR *` is libc-owned and not
exposed; `std/dir` does no open/close fd calls.

Host `struct dirent` layout and constants verified by the gate C probe:
`sizeof(struct dirent) = 280`; `d_type` offset 18; `d_name` offset 19;
`NAME_MAX = 255`; `DT_UNKNOWN=0`, `DT_DIR=4`, `DT_REG=8`, `DT_LNK=10`. The
gate compiles `$SCRATCH/m7_abi.c`, runs it, checks all eight values, and runs
a mismatch arm with expected size 279 that must exit nonzero with
actual/expected and `M7 ABI MISMATCH`. A host mismatch stops explicitly.
Gate also compiles and runs `$SCRATCH/m7_dtype.c` on the temp workspace and
requires known entries on this host to have `DT_REG`/`DT_DIR`/`DT_LNK`
(`DT_UNKNOWN=0` for any required known entry fails explicitly; it is not
silently weakened). Measured workspace is under `/tmp` on `tmpfs` with
`NAME_MAX=255`.

---

## 4. As-built API contract

`talma_stdlib/lib/std/dir.talma` (78 lines, sha256
`0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553`)
exports exactly at `:1`:

```
(export dirOpen dirNextInto dirClose)
```

Private state: exactly one `(bytes dirPathScratch "...")` at `:8` of 4096
ASCII bytes for NUL-terminated path conversion; module-private and
single-threaded; no caller access; no truncation. Helpers `dirByteAt :10`,
`dirHasNul :13`, `dirCopyPath :20`, `dirNameLen :26`, `dirCopyName :31`.

Signatures with file:line:

- `dirOpen ((path ptr) (len i64)) -> i64` at `:37`.
- `dirNextInto ((d i64) (out ptr) (cap i64)) -> i64` at `:53`.
- `dirClose ((d i64)) -> i64` at `:74`.

### 4.1 `dirOpen`

Validation and action order:

1. `path == 0` or `len < 0` -> `-2` without libc/scratch write.
2. Scan exactly `len` bytes for byte `0`; if found -> `-2` without libc (NUL
   check precedes capacity; no read past `len`; arbitrary non-UTF8 accepted).
3. `len > 4095` -> `-3` without libc/scratch write (4096-byte scratch
   including terminator; `len == 4095` accepted and goes to libc).
4. Copy `len` bytes verbatim into `dirPathScratch`, store `0` at
   `scratch[len]`, call libc `opendir(scratch)`.
5. If result null (`0`) -> `-1`; libc sets errno (missing `ENOENT`,
   non-directory `ENOTDIR`, permission-denied `EACCES`). Nonnull returns the
   pointer widened to positive i64 handle (`> 0`).

Empty path (`len == 0`, non-null pointer) passes an empty C string to libc and
returns `-1` (`ENOENT` on Linux). Structural `-2`/`-3` failures do not call
libc and do not change errno. Handles are positive pointer values; negative
and zero values are sentinels/invalid, never valid handles.

### 4.2 `dirNextInto`

Sentinels: `-4` invalid handle; `-1` end of directory; `-2` libc readdir
error or structural invalid argument; `-3` insufficient capacity; success
returns packed `(len << 8) | d_type` with `len >= 1`, `d_type` in `0..255`
(success `>= 256`).

Validation and action order:

1. `d <= 0` (any non-positive handle: 0, -1, -2, or any negative) -> `-4`
   without libc; handle check takes precedence over `out`/`cap` validation.
   Positive values not returned by `dirOpen` and closed handles are caller
   misuse; no double-use tests.
2. `out == 0` or `cap < 0` -> `-2` without libc (structural invalid argument;
   no readdir call, stream position unchanged).
3. Clear errno: store i32 0 at `(__errno_location)`, call libc `readdir`.
4. If `readdir` returns null: read errno at `(__errno_location)`; zero ->
   `-1` end; nonzero -> `-2` error with lastError remaining the readdir errno.
   Repeated calls after end return `-1` again (errno cleared each call).
   `dirNextInto` does not close the handle on end or error.
5. If `readdir` returns nonnull `struct dirent *de`:
   - `d_type = (iand (loadI8 (iadd de 18)) 255)` from offset 18; callers
     handle `DT_UNKNOWN=0` through a `std/stat` `lstat`/`stat` fallback.
   - `d_name` begins at offset 19 and is NUL-terminated; `dirNameLen` scans
     from `de + 19` to byte 0; entries have `1 <= len <= 255`; `.` and `..`
     are returned unfiltered; no ordering is assumed; arbitrary non-UTF8 name
     bytes are preserved.
   - If `len > cap` -> `-3` with no write to `out` (bytes at `out[0..cap)`
     remain unchanged). The entry has already been returned by `readdir` and
     is consumed; there is no rewind, so a retry returns the next entry, not
     the skipped one. This is documented and tested with fresh handles.
   - If `len <= cap` -> copy `len` raw bytes from `de + 19` to `out`, add no
     trailing NUL (byte at `out[len]` and beyond remains unchanged), return
     `(len << 8) | d_type` using i64 shift/or. Exact cap `len` succeeds; cap
     `len - 1` returns `-3` with sentinel unchanged.
   - The libc `dirent` pointer is valid only until the next `readdir`/
     `closedir` on that handle; bytes are copied into `out` before returning
     and no pointer into libc storage is exposed. Output bytes remain valid
     after close.

### 4.3 `dirClose`

Validation/action order:

1. `d <= 0` -> `-1` without libc (invalid handle; errno unchanged).
2. Call libc `closedir(d)` once; return `0` if result 0, else `-1` with
   lastError from closedir and no retry. After `dirClose` the handle is
   invalid regardless of return value; the caller must not reuse it, and no
   double-close/call-after-close fixture is written (operating on a freed
   `DIR *` is undefined). `dirClose` is the only place the library closes a
   handle; the caller owns every handle returned by `dirOpen` and must close
   it after end/error or abort. No finalizer.

### 4.4 Handle convention and ARC low-note resolution

All non-positive handles are invalid: `dirNextInto` returns `-4` for any
`d <= 0`, and `dirClose` returns `-1` for any `d <= 0`. Positive handles are
caller-owned pointer values from `dirOpen`; closed-handle reuse is undefined
and not tested. This defines the ARC PR #13 low note about invalid-handle
values without editing `ARC-PROPOSAL.md` or `std/sys`.

---

## 5. Inherited gate adaptations and diff summary

`talma_m7/check-step.sh` (5310 lines) copies `talma_m6/check-step.sh` (4769
lines) with only these adaptations; no inherited assertion, fixture, cap,
timeout, threshold, model-corpus call, or fault arm was changed:

1. Header paths/labels: `SRC="$ROOT/talma_m7/src/compiler.talma"`;
   `PARENT_FROZEN="$ROOT/talma_m6/frozen.clif"`; echo/chain labels P (m6),
   A (m7), B (m7); step-1 assembler/cc fail labels m6; gate (5) info m7;
   final size behavior unchanged.
2. Existing ancestor builds unchanged: W6 `$SCRATCH/w6_P0` from
   `talma_s3/frozen.clif`; `$SCRATCH/s4gp` from `talma_s4/frozen.clif`;
   `$SCRATCH/m1gp` from `talma_m1/frozen.clif`. No new ancestor compiler.
3. `M1i` frozen-seed comparisons and `M2c` seed comparisons/self-reproduction
   point to `talma_m7/frozen.clif`; inherited M3c (m3 vs m2), M4e (m4 vs m3),
   M5c (m5 vs m4), and M6c (m6 vs m5) historical checks left unchanged and
   true because m7 source/seed equal m6.
4. Tier labels/comments in M2a/M2b/M3a/M3b/M4a-M4d/M5a/M5b/M6a/M6b naming
   parent m5/child m6 updated to P=m6/B=m7; m1/s4/s3 grandparent wording left
   accurate; M3c/M4e/M5c/M6c historical checks left unchanged. No assertion,
   condition, sed, cap, timeout, fixture path, threshold, or model-corpus call
   changed.
5. Appended M7a-M7c before final size line.

`diff -u talma_m6/check-step.sh talma_m7/check-step.sh`: +627/-86 lines
(5310 lines vs 4769; header/seed/label changes plus appended M7 block).

---

## 6. Fixtures, workspace, interposers, and gate plan

Fixtures (exactly five, all importing `std/dir` first plus `std/args` and
`std/sys`, with `exit`; no `data`/`malloc`/String/lambdas; no fixture
declares a successful libc call in validation except where intended):

- `dir_api.talma` (74 lines, K = 10 successful `dirOpen`/`dirClose` pairs):
  uses 256-byte path buffers, 300-byte NUL path, 4096-byte `bigName`, 512-byte
  output buffer reset to `0x5A` with tail sentinel checks. Covers main entry
  set 7 with raw-byte name classification (non-UTF-8 `m7_nu_\xff`), duplicate/
  missing detection and known d_type checks; empty 2 entries; sub 3 entries;
  longdir (255-byte name) cap 255 success, cap 254 skip/`-3` consumed and 2
  successes, cap 255 again, cap 0 skip then drain 2; buffer/cap validation on
  valid handle (`out==0`/`cap<0` `-2`, `cap 0` `-3`), invalid handles `-4`
  and invalid closes `-1`; `dirOpen` validation null/negative/NUL-after-valid/
  NUL-len-4096/len4096-no-NUL/len4095-no-NUL/empty/missing/non-dir with
  errno preservation and `ENAMETOOLONG` boundary change; final valid open.
- `dir_validate.talma` (17 lines): pure structural validation, no successful
  libc open/read/close; `dirOpen` structural `-2`/`-3` including NUL at 4095
  with len 4096 -> `-2`; `dirNextInto` non-positive handles `-4` (handle
  precedence over null/negative out/cap); `dirClose` non-positive `-1`;
  sentinel unchanged; exits 0. Heap `MFL 0 0 0`; dir interposer `DIRL 0 0 0`.
- `dir_fdloop.talma` (17 lines, N = 100): each iteration `dirOpen(main)` >0,
  one `dirNextInto`, `dirClose` 0, `dirOpen(missing)` `-1`, `dirOpen(file)`
  `-1`; exits 0. Heap `MFL 100 100 0`; dir interposer `DIRL 100 100 0`.
- `dir_err.talma` (14 lines): args main path and `plain`/`err`; plain drains
  to `-1` and closes 0; err calls `dirNextInto` once expecting `-2` and
  `lastError == EACCES` (13), then closes 0. Run plain normally/valgrind and
  err under `M7_RERR=1` plus `m7err.so`.
- `dir_perm.talma` (9 lines): receives inaccessible `closed` path; `dirOpen`
  `-1` with `lastError == EACCES` (13); `dirClose(-1)` `-1`; exits 0. Gate
  runs only non-root; root skips run/interposer/valgrind with explicit info.

Gate workspace `$SCRATCH/m7_work` created from ASCII args by Python:
`empty/`; `main/` containing `alpha`, `beta`, `sub/`, symlink `link -> alpha`,
and raw-byte file `m7_nu_<0xff>`; `sub/nested.txt`; `longdir/` with 255-byte
`'a'` file; `closed/inner` with `closed` restored after permission arm;
`file.txt`; absent `missing`. Paths passed to `timeout` are ASCII; the
non-UTF8 name exists only as a directory entry read through `dirNextInto`.

Gate C probes: `$SCRATCH/m7_abi.c` checks `sizeof(dirent)=280`, offsets 18/19,
`NAME_MAX=255`, DT constants and mismatch arm (expected size 279);
`$SCRATCH/m7_dtype.c` reads workspace entries and requires known
`d_type` values (fails explicitly on `DT_UNKNOWN` for required known entries;
measured values recorded in FREEZE). Interposers:
- `$SCRATCH/m7dir.so` wraps `opendir`/`closedir`, counts successful
  operations and live handles (`DIRL <open> <close> <live>`), and is loaded
  via `timeout 10 env LD_PRELOAD=...` so timeout is not preloaded.
- `$SCRATCH/m7err.so` wraps `readdir`; when `M7_RERR=1` sets errno EACCES and
  returns null, otherwise delegates; destructor prints `RERR <calls>`.

**M7a:** P=m6 and B=m7 compile/link all five fixtures under `-I
talma_stdlib/lib`; emitted CLIF byte-identical and sizes/hashes recorded;
positive fixtures run P/B exit 0 (dir_err plain normal and err under
`m7err.so` with `RERR >= 1`; dir_perm non-root P/B exit 0, root info skip).
Empty `-I` before-failing P/B compile `dir_api` fails `module not found`
naming `std/dir`; child with `-I` passes. This demonstrates the absent library
file, not a parent compiler limitation: m6 supports modules/externs/pointer
handles/static scratch and compiles the fixture with `-I` identically. Heap
interposer exact: dir_validate `MFL 0 0 0`, dir_api `MFL 10 10 0`, dir_fdloop
`MFL 100 100 0`, dir_perm non-root `MFL 0 0 0` (libc's internal DIR
allocation is visible 1:1; not charged to Talma library code). Dir interposer
exact: dir_validate `DIRL 0 0 0`, dir_api `DIRL 10 10 0`, dir_fdloop `DIRL
100 100 0`. Valgrind memcheck clean on dir_api/dir_validate/dir_fdloop/
dir_err/dir_perm when installed (version/summary recorded; info skip when
absent). Instruments limits: heap/valgrind cannot see leaked handles;
valgrind cannot see RC imbalance; no time/throughput measurement.

**M7b:** faults copy all `std/*.talma`, mutate only `dir.talma`, verify
`cmp -s` differs nonempty, compile named fixture with B and scratch `-I`, run
with `timeout 10` and `ulimit -v 4000000`; direct faults must exit nonzero
(or fail compile); required faults: `dir_type_offset` (d_type offset 18->17),
`dir_name_offset` (d_name 19->20), `dir_cap` (disable `len>cap`), `dir_open_nul`
(disable NUL check), `dir_open_cap` (4095->4094), `dir_open_error` (null
mapping -1->1), `dir_invalid_sentinel` (-4->-2), `dir_close_sentinel`
(close 0->1), `dir_close_invalid` (-1->0), `dir_close_skip` (skip closedir;
run dir_fdloop under m7dir.so; binary exit 0 with `LIVE > 0`), and
`dir_err_sentinel` (readdir error -2->-1; run dir_err err mode under
m7err.so; fixture fails). Exact seds and observed outcomes are recorded in
`FREEZE_READINESS.md`.

**M7c:** inherited gate (5)/(8), 24c/24d/24e, own-CLIF zero-prelude check,
compiler source top-level scan, seed equality/self-reproduction remain with
M1i/M2c seed paths m7; M3c/M4e/M5c/M6c historical checks unchanged. Added
source/frozen `cmp -s` m7 vs m6; frozen equals `clif_B`; size 1104842; sha256
`390b27a0...`; self-reproduction; byte-check fault mutates scratch
frozen/source and requires `cmp -s` detect both. `std/dir` policy check
(Python in gate): export names exactly `dirOpen dirNextInto dirClose`, one
export form; no top-level `use`; no `std/bytes`/`std/sys`; externs exactly
`opendir`, `readdir`, `closedir`, `__errno_location` in order; no
`data`/`externData`/`malloc`/`free`; exactly one bytes declaration
`dirPathScratch` length 4096; only export/extern/bytes/defn top-level forms;
compiler source no top-level use/export. Policy fault removes one dot from
`dirPathScratch` and policy fails. Inherited M4e/M5c/M6c policies still apply;
model corpus `(s1-model)` runs unchanged.

---

## 7. Derived complexity and instruments

| feature/pass | derived time | derived space | falsifier |
|---|---|---|---|
| `dirOpen` | O(len) validation/NUL scan/path copy + one libc `opendir` call whose libc/kernel cost is not measured/separated | static 4096 path scratch; no Talma heap allocation | work beyond path bytes; OOB scratch; Talma allocation; libc call on malformed input; wrong handle/sentinel |
| `dirNextInto` | O(1) validation + one libc `readdir` call + O(nameLen) scan/copy with nameLen <=255 | caller output only; no Talma allocation; no retained libc pointer | OOB scratch; accepting malformed handle; partial write on -3; wrong name/offset/type; end/error confusion; output beyond buffer |
| `dirClose` | O(1) validation + one libc `closedir` | O(1) | invalid handle libc call; missing close; handle leak |
| packed return | O(1) shift/or | O(1) | wrong bit packing/length/type |

No performance claim and no `talma_m7/RESULTS.md`. Instruments limits: heap
interposer observes libc's internal DIR allocation on this host (baseline
probe 1 successful open/close -> `MFL 1 1 0`) but cannot reliably observe a
leaked `DIR *` handle; valgrind memcheck cannot see handles or RC; `m7dir.so`
reports successful opendir/closedir counts and live handles only; `m7err.so`
is test-only error injection; m4 fd/m6 stat instruments do not see `DIR *`
handles; no time/throughput measurement. Host measured: `Linux
7.3.8-378.current x86_64`, glibc `ldd (Solus) 2.44`, uid 1000, umask 0022,
workspace tmpfs, `NAME_MAX=255`, known d_type values dir 4/reg 8/link 10.

---

## 8. Deviations and tracked findings

**Deviations:** none from the API or gate contract. Implementation choices:
path validation is inlined in `dirOpen`; `dirHasNul`
scans before capacity, `dirNameLen` scans the NUL-terminated name from offset
19; `dirNextInto` clears errno before each `readdir` and leaves readdir errno
on error; `dir_cap` fault disables the capacity test safely because all
fixture output buffers are 512 bytes; `dir_open_error` sed changes null
mapping -1 to 1; `dir_close_skip` sed replaces `(closedir d)` with 0 in
`let r` while preserving return 0; `dir_err_sentinel` sed changes error -2 to
-1; dir_perm root skip explicit. Host conditions: dirent ABI/NAME_MAX,
tmpfs d_type known values, non-root permission arm.

**Tracked findings carried unchanged** from `talma_m6/FREEZE_READINESS.md`
(full list in `talma_m7/FREEZE_READINESS.md`): `assembler/README.md:11,33`;
`BASELINE.md:35,49`; `talma_tier23/BENCHMARK_MATRIX.md:36,43`;
`talma_strings/ARC-CLOSURE.md:16,76`; `docs/PERFORMANCE_DISCIPLINE.md:132-133`
(line 132 now m7, line 133 unchanged); `talma_m1/FREEZE_READINESS.md:243`;
`talma_benchmarks/strings/build_fmt/build_fmt_s4.talma:13-57` verified
correction; `bufPushDec` `talma_s3/src/compiler.talma:962-967,969-975`; F1
`errNonAscii` `talma_m2/src/compiler.talma:212,1357`; m1 limitations;
ARC-PROPOSAL PR #13 low notes (the `dirNextInto` non-positive-handle rule is
resolved here: all `d <= 0` return `-4`; ARC file unchanged); m2 review low
notes; m3 tuple finding at `talma_m2/src/compiler.talma:7895`; m4/m5/m6
design constraints/conditions; the PR #20 low non-blocking note that m6's
helper-created non-UTF-8 file inherits umask and its mode-420 assertion
assumes umask 0022 (carried, m6 not edited). New m7 design
constraints/conditions: `dirPathScratch` single-threaded 4096;
`__errno_location` declared in `std/dir` for readdir error-vs-end and dedup
with `std/sys`; i64-to-ptr handle bridge; all non-positive handles invalid;
positive/closed handle reuse undefined and not tested; `dirNextInto -3`
consumes the entry from the libc stream (no rewind); handle ownership/no
finalizer/`dirClose` only; heap interposer sees libc DIR allocation; root
permission skip; d_type/`NAME_MAX` host condition; no new compiler/library
defect.

---

## 9. Remaining arc scope after m7

Item 2 still owes m8:

- **`talma_m8` (`talma_build.sh`)**: POSIX shell root build driver integrating
  the compiler file/module CLI, assembler, and `cc`; before-failing parent
  lacks `talma_build.sh`; positive multi-module build/run using stdlib modules
  with `-I` and default stdlib path; missing module, syntax, undefined, and
  linker failures return nonzero and clean temp files; fault arm drops `-I` or
  ignores status; README/BENCHMARKS update; no new runtime measurement;
  integration acceptance. After m8 the item 2 arc closes (record arc closure);
  items 3-6 and phase 2 tools remain outside this arc.
