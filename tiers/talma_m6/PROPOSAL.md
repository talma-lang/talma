# talma_m6 proposal: `std/stat` file metadata and `Stat` ADT

As-built record for the library-only m6 tier of the phase 1 item 2 arc
(`talma_stdlib/ARC-PROPOSAL.md` §5.1-§5.4, §7 m6 row `:683`). Baseline:
`main` at `c86171aef979d884bf9cb1635dfa8832657bb171`, working tree clean.
Parent seed: `talma_m5/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

Evidence labels: **measured** names command, conditions, and output;
**derived** names premises and step; **hypothesis** names the settling
observation. Load-bearing claims state a falsifier.

---

## 1. Claim, scope, and compiler decision

`talma_m6` adds one standard library module under
`talma_stdlib/lib/std/`: `stat.talma` (`std/stat`: the `Stat` data ADT,
`statPath`/`lstatPath`, and mode predicates `statIsDir`/`statIsReg`/
`statIsLink`) over Linux x86_64 glibc `stat`/`lstat`. It is library-only:
`talma_m6/src/compiler.talma` is byte-identical to
`talma_m5/src/compiler.talma` (12153 lines, sha256
`f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`) and
`talma_m6/frozen.clif` is byte-identical to `talma_m5/frozen.clif` (1104842
bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`). No
builtin, type, cell, prelude, drop, loader, or emitter change is made.

**Compiler baseline decision.** The m5 seed already supports a module `data`
declaration with export unit, synthesized constructor/tag/accessors, extern
`malloc` for a data cell, extern `stat`/`lstat`, static `bytes` scratch, and
pattern matching over an imported data type. The tuple/destructuring
no-malloc segfault finding is not a prerequisite (m6 has no tuple values).
The charter records the auditor arena baseline probe at the m5 seed: a
temporary `std/stat`-style module containing `(data Stat (MkStat (status i64)
(size i64) (mode i64) (blocks i64)))`, `extern "malloc"`, `extern "stat"`,
`extern "lstat"`, path/struct scratch, and exported predicates compiled under
`-I`, linked, and ran a fixture importing `std/stat` and pattern-matching the
result; a `Stat` bound in a non-tail let-value scope produced heap-interposer
`MFL 1 1 0` (one allocated and dropped `Stat` cell). Falsifier: the m5 seed
rejects `data Stat`, its export unit, the externs, or drop-flat result;
none observed. If a compiler prerequisite had appeared, implementation would
have stopped; none did.

**Scope.** Create `talma_m6/src/compiler.talma`, `talma_m6/frozen.clif`,
`talma_m6/check-step.sh`, `talma_m6/PROPOSAL.md`,
`talma_m6/FREEZE_READINESS.md`, `talma_m6/test/stat_api.talma`,
`talma_m6/test/stat_perm.talma`, and `talma_stdlib/lib/std/stat.talma`.
Modify only `README.md`, `BENCHMARKS.md`,
`docs/PERFORMANCE_DISCIPLINE.md:132`, and `.github/workflows/ci.yml:17`.
**Out of scope:** `std/dir`/`talma_build.sh` (m7-m8), other libc externs,
stdlib `use` imports, `externData`, tuples/lambdas, heap allocation except
the one `Stat` cell, changes to drop walker, portability layer, prior-tier
edits, `RESULTS.md`, benchmark runs.

---

## 2. Baseline verification

```
$ git rev-parse HEAD
c86171aef979d884bf9cb1635dfa8832657bb171
$ git status --short
(no output)
$ wc -c talma_m5/frozen.clif
1104842 talma_m5/frozen.clif
$ sha256sum talma_m5/frozen.clif talma_m5/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_m5/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_m5/src/compiler.talma
$ sed -n '17p' .github/workflows/ci.yml
      - run: bash talma_m5/check-step.sh
$ ls talma_stdlib/lib/std
args.talma bytes.talma env.talma io.talma path.talma sys.talma
$ ls talma_m6
ls: cannot access 'talma_m6': No such file or directory
```

The baseline `talma_m5/check-step.sh` was reported green at the same tree:
exit 0, final line `all checks passed (.clif size: 1104842 bytes)`.
Host measured at this run: `uname -srm` = `Linux 7.3.8-378.current x86_64`;
`ldd --version` = `ldd (Solus) 2.44` (glibc); `id -u` = `1000` (non-root);
`umask` = `0022`; `/tmp` filesystem type `tmpfs`.

---

## 3. Host assumptions, libc externs, and ABI probe

Host scope is 64-bit Linux x86_64 with glibc. `std/stat` declares exactly
three externs at `talma_stdlib/lib/std/stat.talma:3-5`:

```
(extern "malloc" ((size i64)) ptr)
(extern "stat" ((path ptr) (buf ptr)) i32)
(extern "lstat" ((path ptr) (buf ptr)) i32)
```

`malloc` is required by the F3 data-cell rule and is deduplicated by the
loader/prelude where applicable; `stat` and `lstat` have C signatures
`int stat(const char *, struct stat *)` and
`int lstat(const char *, struct stat *)`. No `free`, `memcpy`, or other
extern is declared; the compiler prelude supplies runtime support as in
existing data fixtures. `std/stat` has no `use` import; callers convert
`String` paths through `std/bytes.stringToBytes` themselves. No allocation
except the single `Stat` cell produced per call.

Host `struct stat` layout and constants verified by the gate C probe:
`sizeof(struct stat) = 144`; `st_mode` offset 24 (4-byte `mode_t`),
`st_size` offset 48 (8 bytes), `st_blocks` offset 64 (8 bytes, units of 512
bytes); type constants decimal `S_IFMT = 61440`, `S_IFDIR = 16384`,
`S_IFREG = 32768`, `S_IFLNK = 40960`. The gate compiles `$SCRATCH/m6_abi.c`,
runs it, checks all eight values, and runs a mismatch arm (expected size 143)
that must fail nonzero with actual/expected output. A mismatch on another
host must print actual/expected and fail the gate explicitly (non-Linux,
32-bit, musl, or differing ABI stops). Measured host output is recorded in
`FREEZE_READINESS.md`.

Filesystem/temp location: gate workspace `$SCRATCH/m6_work` under `mktemp -d`
on `/tmp` (`tmpfs`), removed by existing trap. `large.bin` is exactly
1048576 bytes; measured host `st_size=1048576`, `st_blocks=2048`,
`st_blksize=4096` (raw 512-byte units; 2048 is inside the fixture range
2048..3000). This separates raw 512-byte units from bytes, `st_blksize`
4096, and `st_size` 1048576. The fixture range is a host condition recorded
in `FREEZE_READINESS.md`.

---

## 4. As-built API contract

`talma_stdlib/lib/std/stat.talma` (62 lines, sha256
`8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392`) exports
exactly at `:1`:

```
(export Stat statPath lstatPath statIsDir statIsReg statIsLink)
```

`Stat` is an ordinary data ADT at `:10`:

```
(data Stat (MkStat (status i64) (size i64) (mode i64) (blocks i64)))
```

Pattern matching uses `(MkStat status size mode blocks)` and every `match`
ends with a `_` default arm. The synthesized constructor is `mkStat`
(exported with the data unit under inherited m1 rules along with type,
variant, tag, and field accessors). Private state: exactly two `(bytes ...)`
declarations at `:7-8`: `statPathScratch` 4096 ASCII bytes for NUL-terminated
path conversion and `statStructScratch` 144 bytes for the libc `struct stat`
output; both module-private and single-threaded. No other `bytes`, no
`data`/`externData` other than `Stat`, no tuples/lambdas, no `use`, no
`std/bytes` import, no heap allocation except the `Stat` constructor result.
Private helpers: `statByteAt :12`, `statHasNul :15`, `statCopyPath :22`,
`statPathGo :28`.

Signatures with file:line:

- `statPath ((path ptr) (len i64)) -> Stat` at `:49` (`stat`, follows
  symlinks; calls `statPathGo path len 1`).
- `lstatPath ((path ptr) (len i64)) -> Stat` at `:52` (`lstat`, does not
  follow symlinks; calls `statPathGo path len 0`).
- `statIsDir ((mode i64)) -> i64` at `:55`.
- `statIsReg ((mode i64)) -> i64` at `:58`.
- `statIsLink ((mode i64)) -> i64` at `:61`.

### 4.1 Path validation, conversion, and field mapping

`statPath`/`lstatPath` share validation and path conversion in `statPathGo`;
only the libc extern differs (`:39-41`). Validation order:

1. `path == 0` or `len < 0` -> error `Stat` `(mkStat -1 0 0 0)` without
   libc.
2. If `len == 0` (empty path, non-null pointer), it passes an empty C string
   to libc and returns the resulting error `Stat`.
3. Otherwise scan exactly `len` bytes for byte `0`; if found return error
   `Stat` without libc (NUL check precedes capacity; no read past `len`;
   arbitrary non-UTF-8 bytes accepted).
4. If `len > 4095` -> error `Stat` without libc/scratch write (4096-byte
   path scratch including terminator; `len == 4095` is accepted and goes to
   libc).
5. Copy `len` bytes verbatim into `statPathScratch`, store `0` at
   `scratch[len]`, call libc `stat`/`lstat(pathScratch, statStructScratch)`,
   and check the i32 result `== 0` (`scalar` bridge compares to 0).
6. On libc result 0, return `(mkStat 0 size mode blocks)`:
   - `status = 0`.
   - `size = loadI64 (statStructScratch + 48)` raw `st_size` in bytes, i64,
     no scaling or sign adjustment (`:44`).
   - `mode = (iand (loadI32 (statStructScratch + 24)) 4294967295)` low 32
     bits of `st_mode` zero-extended/masked to 32 bits; includes file type
     and permission bits; no 64-bit load including uid/adjacent fields
     (`:45`).
   - `blocks = loadI64 (statStructScratch + 64)` raw `st_blocks` in
     512-byte units; not multiplied by 512 or otherwise scaled; item 2
     exposes raw units and a later byte-count API may scale (`:46`).
7. On libc result nonzero (normally -1), return `(mkStat -1 0 0 0)`: status
   `-1`, size 0, mode 0, blocks 0; struct scratch is not inspected (`:47`).
   libc sets errno for libc failures (`lastError` in `std/sys` remains
   caller-readable; `std/stat` does not import `std/sys`); structural
   validation failures do not call libc and do not change errno.
8. Every call returns one `Stat` cell, including error and structural-invalid
   calls. Scratch is private and reused; result cells copy only four i64
   field values, so later scratch reuse does not affect a returned `Stat`.

Empty path, null path, negative length, embedded NUL, and length > 4095 all
yield `(MkStat -1 0 0 0)`. Missing path and `ENOTDIR` yield the same error
`Stat`. Permission-denied path yields the same error `Stat` on non-root hosts;
root hosts skip that arm with explicit `info`. Structural invalid paths leave
a prior `lastError` unchanged; accepted `len == 4095` calls libc and updates
`lastError` (on this host to `ENAMETOOLONG` 36), which the fixture observes
against a prior `ENOENT` 2 to distinguish the cap boundary.

### 4.2 Predicates

Each predicate masks type bits with `(iand mode 61440)` (high bits ignored)
and returns i64 `1` or `0`:

- `statIsDir`: mask equals `16384`.
- `statIsReg`: mask equals `32768`.
- `statIsLink`: mask equals `40960`.

Predicates allocate nothing, do not call libc, and return 0 for other/unknown
types and mode 0. They are mutually exclusive on a single type.

### 4.3 Ownership, drop pattern, and scratch rules

The returned `Stat` is a normal tracked data value with the synthesized
`talmaDropT...Stat` walker; no finalizer or handle is involved. Fixture design
constraint measured in the arena probe and reproduced in this tier: a `Stat`
binding in a tail-position let body can leave `LIVE > 0` (`MFL 1 0 1`), while
binding the result in a non-tail let-value scope (`(let v (let s (statPath
path len) (match s ((MkStat st sz md bl) ...) (_ 0))) ...)`) drops at scope
end and yields `MALLOC == FREE == N`, `LIVE == 0`. Fixtures use the non-tail
let-value pattern and keep `exit` outside the `Stat` binding scope; `stat_api`
has N = 30 calls and `stat_perm` has N = 2 calls, one allocated and dropped
cell per call including errors and structural invalids. No compiler or drop
walker edit is made; this inherited conservatism is a design constraint in
`FREEZE_READINESS.md`.

---

## 5. Inherited gate adaptations and diff summary

`talma_m6/check-step.sh` (4769 lines) copies `talma_m5/check-step.sh` (4410
lines) with only these adaptations; no inherited assertion, fixture, cap,
timeout, threshold, model-corpus call, or fault arm was changed:

1. Header paths/labels: `SRC="$ROOT/talma_m6/src/compiler.talma"`;
   `PARENT_FROZEN="$ROOT/talma_m5/frozen.clif"`; echo/chain labels P (m5),
   A (m6), B (m6); step-1 assembler/cc fail labels m5; gate (5) info m6;
   final size behavior unchanged.
2. Existing ancestor builds unchanged: W6 `$SCRATCH/w6_P0` from
   `talma_s3/frozen.clif`; `$SCRATCH/s4gp` from `talma_s4/frozen.clif`;
   `$SCRATCH/m1gp` from `talma_m1/frozen.clif`. No new ancestor compiler.
3. `M1i` frozen-seed comparisons and `M2c` seed comparisons/self-reproduction
   point to `talma_m6/frozen.clif`; inherited M3c (m3 vs m2), M4e (m4 vs m3),
   and M5c (m5 vs m4) historical checks left unchanged and true because m6
   source/seed equal m5.
4. Tier labels/comments in M2a/M2b/M3a/M3b/M4a-M4d/M5a/M5b naming parent
   m4/child m5 updated to P=m5/B=m6; m1/s4/s3 grandparent wording left
   accurate; M3c/M4e/M5c historical checks left unchanged. No assertion,
   condition, sed, cap, timeout, fixture path, threshold, or model-corpus call
   changed.
5. Appended M6a-M6c before final size line.

`diff -u talma_m5/check-step.sh talma_m6/check-step.sh`: +435/-76 lines
(4769 lines vs 4410; header/seed/label changes plus appended M6 block).

---

## 6. Fixtures, ABI probe, and gate plan

Fixtures (exactly two):

- `talma_m6/test/stat_api.talma` (190 lines): uses `std/stat` first, `std/args`,
  `std/sys`, and `exit`; static path buffers (256 bytes, `pathNul` 300 bytes,
  `bigName` 4096 `'a'` bytes); no `data`/`malloc`/String/lambdas/tuples; every
  `match` has `_`. Helpers `expectError`, `expectReg`, `expectDir`,
  `expectLink`, `expectPred` bind each `Stat` in a non-tail let-value scope;
  N = 30 stat calls: basic matrix 12 (file stat/lstat, dir, link stat/lstat,
  dirlink stat/lstat, dangling stat/lstat, empty stat/lstat, large), more 6
  (non-UTF-8 stat/lstat, missing stat/lstat with errno ENOENT checks, notdir
  stat/lstat), NUL path 3 (missing errno setup, NUL-after-valid stat/lstat
  with errno unchanged), validation 8 (missing errno setup, null, negative,
  len4096 no NUL, empty path stat/lstat with libc, missing errno setup,
  len4095 accepted with errno changed, NUL at len4096), predicates 0.
- `talma_m6/test/stat_perm.talma` (36 lines): same imports/constraints;
  receives inaccessible path `closed/inner`, calls `statPath` then `lstatPath`
  in non-tail let-value scopes, expects error `Stat -1 0 0 0` for both and
  `lastError == EACCES` (13) after each; N = 2.

Gate workspace `$SCRATCH/m6_work` created by Python from ASCII args: `file.txt`
100 `'A'` bytes mode 0644; `empty.txt` 0 bytes mode 0644; `large.bin`
1048576 `'B'` bytes mode 0644; `dir` mode 0755; symlinks `link -> file.txt`,
`dirlink -> dir`, `dangling -> no_such_target`; `closed/inner` with `closed`
mode 0755 initially then 0000 for the non-root permission arm; missing
`missing`; `notdir` is `file.txt/child`; non-UTF-8 file name created inside
ASCII helper `$SCRATCH/m6_run_stat.sh` as `$M6WORK/m6_nu_$(printf '\377')`
with content `NONUTF8` (7 bytes). The helper receives only ASCII arguments
from `timeout` and execs the fixture with the raw path argument plus the ten
workspace paths in modes `plain`, `preload` (`env LD_PRELOAD=...` for heap
interposer), and `valgrind` (`--leak-check=full --error-exitcode=99
--log-file=...`).

**M6a:** P=m5 and B=m6 compile/link both fixtures under `-I talma_stdlib/lib`;
emitted CLIF byte-identical; both run under the prepared workspace with
`stat_api` exit 0 for P and B, `stat_perm` exit 0 for P and B when non-root
(compiled/emit identity always checked; root skips run/interposer/valgrind
with explicit info). Empty `-I` P/B before-failing compile `stat_api` fails
`module not found` naming `std/stat`; child with `-I` passes. This
demonstrates the absent library file, not a parent compiler limitation: m5
supports data/externs/modules and compiles the fixture with `-I` identically.
C ABI probe validates layout/constants and its mismatch arm. Heap interposer
`stat_api`: exact `MFL 30 30 0`; `stat_perm` non-root: exact `MFL 2 2 0`.
Valgrind memcheck clean on both when installed (version/summary recorded;
info skip when absent). No fd/handle interposer is owed: `stat`/`lstat`
create no file descriptors/handles and `std/stat` does no open/close.
Valgrind cannot see syscall time or RC imbalance details; heap interposer
counts allocations, not time or OS handles.

**M6b:** for each fault, copy `talma_stdlib/lib/std/*.talma` to scratch
`std`, replace `stat.talma` with a sed mutation, verify `cmp -s` differs
nonempty, compile `stat_api` with B and `-I <scratch lib>`, and run under the
prepared workspace helper with `timeout 10` and `ulimit -v 4000000`. If
compilation fails the fault is caught; if it compiles, the binary must exit
nonzero (or timeout nonzero). Required faults: `stat_offset_size` (size load
48 -> 56), `stat_offset_mode` (mode load 24 -> 28), `stat_offset_blocks`
(blocks load 64 -> 56), `stat_mask` (mode mask to 0), `stat_error_status`
(libc-failure status -1 -> 1), `stat_lstat_swap` (`lstatPath` flag 0 -> 1),
`stat_nul` (disable embedded-NUL rejection), `stat_pred` (dir predicate
constant 16384 -> 0), `stat_cap` (`len > 4095` -> `len > 4094`). Exact seds
and observed failures are in `FREEZE_READINESS.md`.

**M6c:** inherited gate (5)/(8), 24c/24d/24e, own-CLIF zero-prelude check,
compiler source top-level `use`/`export` scan, seed equality/self-reproduction
remain with M1i/M2c seed paths m6; M3c/M4e/M5c historical checks unchanged.
Added explicit source/frozen `cmp -s` m6 vs m5; frozen equals converged
`clif_B`; size 1104842; sha256 `390b27a0...`; frozen self-reproduction;
byte-check fault mutates scratch frozen/source and requires `cmp -s` detect
both. `std/stat` policy check (Python in gate): export names exactly `Stat
statPath lstatPath statIsDir statIsReg statIsLink`, one export form; exactly
one `(data Stat (MkStat (status i64) (size i64) (mode i64) (blocks i64)))`
under whitespace normalization, no other data/externData; no top-level `use`;
no `std/bytes` import; extern names exactly `malloc`, `stat`, `lstat`;
exactly two bytes declarations `statPathScratch` 4096 and
`statStructScratch` 144; only export/extern/bytes/data/defn top-level forms;
compiler source no top-level `use`/`export`. Policy fault removes one dot
from `statPathScratch` and requires policy failure. Inherited M4e/M5c policies
still apply; model corpus `(s1-model)` unchanged.

---

## 7. Derived complexity and instruments

| feature/pass | derived time | derived space | falsifier |
|---|---|---|---|
| `statPath` / `lstatPath` | O(len) validation/NUL scan/copy + one libc `stat`/`lstat` syscall whose libc/kernel cost is not measured/separated | static 4096 path scratch + 144 struct scratch + one `Stat` cell allocation per call; no other allocation | work beyond path bytes; OOB scratch; more than one Stat cell allocation per call; leak/live cells after drop; wrong fields/units; partial side effect on structural invalid |
| `statIsDir`/`statIsReg`/`statIsLink` | O(1) | O(1), no allocation | libc call, allocation, wrong mask/constant |
| `Stat` drop | O(1) ordinary ADT drop of one cell | one cell reclaimed; no leak | `MFL` live nonzero or valgrind definite leak |

No performance claim and no `talma_m6/RESULTS.md`. Instruments: heap
interposer exact `30 30 0` on `stat_api` and `2 2 0` on `stat_perm` when run;
valgrind memcheck clean on fixtures when installed; C ABI layout/constant
probe; no fd/handle interposer owed (no file descriptors/handles); heap
interposer/valgrind do not measure time or syscall latency; valgrind cannot
see RC imbalance. Host measured: `Linux 7.3.8-378.current x86_64`, glibc
`ldd (Solus) 2.44`, uid 1000, umask 0022, `/tmp` tmpfs, `large.bin`
`st_blocks=2048`.

---

## 8. Deviations and tracked findings

**Deviations:** none from the API or gate contract. Implementation choices:
`statPathGo` uses a follow flag selecting `stat`/`lstat` so validation/copy
are shared; `stat_api` groups checks into helpers each with non-tail
let-value `Stat` binding; N = 30 and `stat_perm` N = 2 measured; `stat_error_status`
fault targets the libc-failure line's indentation; `stat_cap` fault uses the
fixture's prior `ENOENT` vs accepted-4095 `ENAMETOOLONG` observation to
distinguish the boundary. Empty path `len == 0` calls libc with an empty C string per contract;
structural invalid paths do not call libc. Host conditions: ABI layout/constants, tmpfs temp
location/st_blocks 2048, non-root permission arm (root skip explicit).

**Tracked findings carried unchanged** from `talma_m5/FREEZE_READINESS.md`
(full file/line list in `talma_m6/FREEZE_READINESS.md`): `assembler/README.md
:11,33`; `BASELINE.md:35,49`; `talma_tier23/BENCHMARK_MATRIX.md:36,43`;
`talma_strings/ARC-CLOSURE.md:16,76`; `docs/PERFORMANCE_DISCIPLINE.md:132-133`
(line 132 now m6, line 133 unchanged); `talma_m1/FREEZE_READINESS.md:243`;
`talma_benchmarks/strings/build_fmt/build_fmt_s4.talma:13-57` verified
correction; `bufPushDec` `talma_s3/src/compiler.talma:962-967,969-975`; F1
`errNonAscii` `talma_m2/src/compiler.talma:212,1357`; m1 limitations;
ARC-PROPOSAL PR #13 low notes; m2 review low notes; m3 tuple finding at
`talma_m2/src/compiler.talma:7895`; m4 design constraints/conditions; m5
design constraints/conditions. New m6 design constraints/conditions in
`FREEZE_READINESS.md`: two single-threaded private scratches (4096 + 144),
one `Stat` cell allocation per call including errors, fixture `Stat` bindings
must use non-tail let-value scopes for drop-flat behavior (tail let-body can
leak `MFL 1 0 1` under inherited compiler), host ABI layout/constant
condition, root permission-dir skip, filesystem `st_blocks` range condition,
no new compiler/library defect.

---

## 9. Remaining arc scope after m6

Item 2 still owes m7 and m8:

- **`talma_m7` (`std/dir`)**: `dirOpen`/`dirNextInto`/`dirClose`; positive
  pointer handle or `-1` with libc `0` mapped to `-1`; `dirNextInto` returns
  `-4` for invalid handle (`-1`/`0`) without libc, packed `(len << 8) |
  d_type` with `len >= 1`, `-1` end, `-2` error, `-3` insufficient cap with
  no partial write; `.`/`..` unfiltered and no ordering assumed; dirent ABI
  probe (`d_type` offset 18, `d_name` offset 19, max name 255,
  `DT_UNKNOWN=0` callers use `lstat`); `LD_PRELOAD` dir-handle interposer
  `opendir`/`closedir` positive N-iteration `LIVE == 0` and close-skip fault
  `LIVE > 0`; permission-denied root condition, missing/non-dir/long-name/
  empty/boundary matrix; before-failing/fault arms; valgrind/heap instruments;
  derived O(entries) with one syscall per next, no performance claim; `bdu`
  baseline deferred.
- **`talma_m8` (`talma_build.sh`)**: POSIX shell root build driver integrating
  the compiler file/module CLI, assembler, and `cc`; before-failing parent
  lacks `talma_build.sh`; positive multi-module build/run using stdlib modules
  with `-I` and default stdlib path; missing module, syntax, undefined, and
  linker failures return nonzero and clean temp files; fault arm drops `-I` or
  ignores status; README/BENCHMARKS update; no new runtime measurement;
  integration acceptance. After m8 the item 2 arc closes; items 3-6 and phase
  2 tools remain outside this arc.
