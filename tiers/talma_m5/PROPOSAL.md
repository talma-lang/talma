# talma_m5 proposal: `std/env` environment access

As-built record for the library-only m5 tier of the phase 1 item 2 arc
(`talma_stdlib/ARC-PROPOSAL.md` §5.1-§5.4, §7 m5 row `:682`). Baseline:
`main` at `41e575685872b60b56fdfa4fa263bab1190feee3`, working tree clean.
Parent seed: `talma_m4/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

Evidence labels: **measured** names command, conditions, and output;
**derived** names premises and step; **hypothesis** names the settling
observation. Load-bearing claims state a falsifier.

---

## 1. Claim, scope, and compiler decision

`talma_m5` adds one standard library module under
`talma_stdlib/lib/std/`: `env.talma` (`std/env`: `envGet` and
`envGetInto`), over the existing libc `getenv` boundary. It is library-only:
`talma_m5/src/compiler.talma` is byte-identical to
`talma_m4/src/compiler.talma` (12153 lines, sha256
`f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`) and
`talma_m5/frozen.clif` is byte-identical to `talma_m4/frozen.clif` (1104842
bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`). No
builtin, type, cell, prelude, drop, loader, or emitter change is made.

**Compiler baseline decision.** The m4 seed already supplies the module loader,
extern declarations returning `ptr`, pointer/byte builtins, `icmpEq` against
`0`, and static `bytes` declarations. No new compiler feature is required.
The charter records the auditor baseline probe at `41e57568`: a temporary
`std/env`-style module with `(extern "getenv" ((name ptr)) ptr)` compiled
under the m4 seed with `-I`, linked, and ran under
`env -i M5TEST=hello M5EMPTY=`, returning a nonnull pointer and length 5 for
the set value and a nonnull pointer to a zero byte for the set-empty value;
the probe was removed. Falsifier: the m4 seed rejects a required extern,
pointer return, static scratch, or imported `std/env`; none observed.

**Scope.** Create `talma_m5/src/compiler.talma`, `talma_m5/frozen.clif`,
`talma_m5/check-step.sh`, `talma_m5/PROPOSAL.md`,
`talma_m5/FREEZE_READINESS.md`, `talma_m5/test/env_api.talma`, and
`talma_stdlib/lib/std/env.talma`. Modify only `README.md`, `BENCHMARKS.md`,
`docs/PERFORMANCE_DISCIPLINE.md:132`, and `.github/workflows/ci.yml:17`.
**Out of scope:** `std/stat`/`std/dir`/`talma_build.sh` (m6-m8), other libc
externs, `std/bytes` import, `data`, `externData`, tuple values, lambdas,
`malloc`/`free`, environment mutation, `Result`/`Option`, portability layer,
prior-tier edits, `RESULTS.md`, benchmark runs.

---

## 2. Baseline verification

```
$ git rev-parse HEAD
41e575685872b60b56fdfa4fa263bab1190feee3
$ git status --short
(no output)
$ wc -c talma_m4/frozen.clif
1104842 talma_m4/frozen.clif
$ sha256sum talma_m4/frozen.clif talma_m4/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_m4/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_m4/src/compiler.talma
$ sed -n '17p' .github/workflows/ci.yml
      - run: bash talma_m4/check-step.sh
$ ls talma_stdlib/lib/std
args.talma bytes.talma io.talma path.talma sys.talma
$ ls talma_m5
ls: cannot access 'talma_m5': No such file or directory
```

The baseline `talma_m4/check-step.sh` was reported green at the same tree
with exit 0 and final line `all checks passed (.clif size: 1104842 bytes)`
(charter baseline verification); host measured at this run:
`uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd --version` =
`ldd (Solus) 2.44` (glibc); `id -u` = `1000` (non-root).

---

## 3. Host assumptions and libc extern boundary

Host scope is 64-bit Linux with glibc. `std/env` declares exactly one extern
at `talma_stdlib/lib/std/env.talma:3`:

```
(extern "getenv" ((name ptr)) ptr)
```

No other extern, no `std/bytes` import, no `data`, `externData`, tuple values,
lambdas, `malloc`/`free`, or heap allocation. Callers with `String` names
convert through `std/bytes.stringToBytes` first; `std/env` takes byte slices
`(name ptr, nameLen i64)`. `getenv` returns a pointer into the libc
environment or `0`; m5 does not rely on errno or modify the environment.
Names and values are byte strings; values cannot contain NUL because libc
stores NUL-terminated environment strings; arbitrary non-NUL non-UTF-8 bytes
are accepted and preserved. Names containing `=` are passed to libc and
normally return unset; no additional `=` validation is added.

---

## 4. As-built API contract

`talma_stdlib/lib/std/env.talma` (72 lines, sha256
`3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b`) exports
exactly `envGet` and `envGetInto` at `:1`. Private helpers: `envByteAt :7`,
`envHasNul :10`, `envCopyName :17`, `envScanValLen :23`, `envCopyVal :28`.
Private state: one `(bytes envNameScratch "...")` static buffer at `:5` of
exactly 4096 ASCII bytes (single-threaded assumption; no caller access; no
truncation; no allocation).

Signatures:

- `envGet ((name ptr) (nameLen i64)) -> ptr` at `:34`.
- `envGetInto ((name ptr) (nameLen i64) (out ptr) (cap i64)) -> i64` at
  `:47`.

### 4.1 `envGet` (thin view)

Validation and action order:

1. `name == 0` or `nameLen <= 0` -> `0` without libc. `nameLen <= 0` includes
   negative lengths and the empty name (`nameLen == 0`); the empty name is an
   invalid name in m5 rather than a libc lookup.
2. Scan exactly `nameLen` bytes for byte `0`; if found -> `0` without libc.
3. `nameLen > 4095` -> `0` without libc (4096-byte scratch including
   terminator).
4. Copy `nameLen` bytes verbatim into scratch, store `0` at
   `scratch[nameLen]`, call `getenv(scratch)`.
5. Return the libc pointer: nonnull for a set variable, including set-empty
   (points to a zero first byte); `0` for unset. Invalid names and unset both
   return `0`; `envGetInto` distinguishes invalid (`-2`/`-3`) from unset
   (`-1`).

Pointer lifetime and ownership: the returned pointer is owned by the libc
environment, not by `std/env`; it is valid until the environment is mutated or
the process exits. m5 adds no environment mutation API; callers must not modify
or free the pointer and must copy the value with `envGetInto` if it must
survive future environment changes. No allocation is performed; the name
scratch is reused by later calls and the returned pointer does not point into
it.

### 4.2 `envGetInto` (caller-buffer copy)

Sentinels: `-1` unset; `0` set-empty; `>= 1` value byte length; `-2` invalid
argument/name/embedded NUL; `-3` insufficient capacity (name scratch or output
buffer), with no partial write.

Validation and action order:

1. `-2`: `name == 0`, `nameLen < 0`, `out == 0`, or `cap < 0`; checked before
   dereference and without libc. `out == 0` or `cap < 0` returns `-2` even
   when the variable is unset or the name is invalid/empty.
2. `-2`: `nameLen == 0` (empty name invalid; no libc).
3. `-2`: scan exactly `nameLen` bytes for embedded byte `0`; if found -> `-2`
   without libc. NUL rejection precedes name capacity; no read past `nameLen`.
   Names with NUL and `nameLen > 4095` therefore return `-2`, not `-3`.
4. `-3`: `nameLen > 4095`; no libc call, no scratch write, output untouched.
5. Copy `nameLen` bytes verbatim into scratch, store `0` at
   `scratch[nameLen]`, call `getenv(scratch)`.
6. If the value pointer is `0` (unset), return `-1` with no write to `out`; no
   trailing NUL is added and sentinel bytes remain unchanged.
7. If the value pointer is nonnull, scan from it until its terminating NUL to
   compute `vlen >= 0`. Set-empty has `vlen == 0`; no UTF-8 validation or
   normalization is applied; arbitrary non-NUL bytes are counted.
8. If `vlen > cap`, return `-3` with no write to `out`; sentinel bytes remain
   byte-identical (no partial write). `cap == 0` with set-empty succeeds;
   `cap == 0` with nonempty returns `-3`.
9. Copy `vlen` raw bytes to `out`, add no trailing NUL, leave bytes at
   `out[vlen..]` unchanged, and return `vlen`. `cap == vlen` succeeds;
   `cap == vlen - 1` returns `-3`. `out` must be nonnull even when `cap == 0`
   or the value is empty (null `out` returns `-2` at step 1).
10. Inputs/outputs are distinct caller buffers in fixtures; aliasing `out`
    with `name` is not relied on.

Validation-order examples: null name/negative `nameLen` -> `envGet 0`,
`envGetInto -2`; empty name -> `envGet 0`, `envGetInto -2`; NUL name ->
`envGet 0`, `envGetInto -2`; NUL name with length 4096 -> `-2`; length 4096
without NUL -> `envGet 0`, `envGetInto -3`; length 4095 without NUL (no such
variable) -> `envGet 0`, `envGetInto -1` (scratch accepts 4095); unset with
`out == 0` or `cap < 0` -> `-2`; unset with valid `out`/`cap >= 0` -> `-1`
sentinel unchanged; set-empty -> `envGet` nonnull pointing at zero,
`envGetInto 0` sentinel unchanged; set nonempty -> `envGet` nonnull C string,
`envGetInto` length/copy or `-3` on too-small cap.

---

## 5. Inherited gate adaptations and diff summary

`talma_m5/check-step.sh` (4410 lines) copies `talma_m4/check-step.sh` with
only these adaptations; no inherited assertion, fixture, cap, timeout,
threshold, model-corpus call, or fault arm was changed:

1. Header paths/labels: `SRC` -> `talma_m5/src/compiler.talma`;
   `PARENT_FROZEN` -> `talma_m4/frozen.clif`; echo/chain labels P (m4),
   A (m5), B (m5); step-1 assembler/cc fail labels m4; gate (5) info m5;
   final size behavior unchanged.
2. Existing ancestor builds unchanged: W6 `$SCRATCH/w6_P0` from
   `talma_s3/frozen.clif`; `$SCRATCH/s4gp` from `talma_s4/frozen.clif`;
   `$SCRATCH/m1gp` from `talma_m1/frozen.clif`. No new ancestor compiler.
3. `M1i` frozen-seed comparisons and `M2c` seed comparisons/self-reproduction
   point to `talma_m5/frozen.clif`. Inherited M3c (m3 vs m2) and M4e (m4 vs
   m3) historical checks left unchanged; they remain true because m5
   source/seed equal m4.
4. Tier labels/comments in inherited M2a/M2b/M3a/M3b/M4a-M4d naming parent
   m3/child m4 updated to P=m4/B=m5; m1/s4/s3 grandparent wording left
   accurate; M3c/M4e historical checks left unchanged. No assertion,
   condition, sed, cap, timeout, fixture path, threshold, or model-corpus call
   changed.
5. Appended M5a-M5c before the final size line.

`diff -u talma_m4/check-step.sh talma_m5/check-step.sh`: +332/-69 lines
(4410 lines vs 4147; header/seed/label changes plus appended M5 block).

---

## 6. Fixtures, clean environment, and gate plan

Fixture `talma_m5/test/env_api.talma` (164 lines): uses `std/env` only plus
`(extern "exit" ((code i32)) noreturn)`; static `bytes`, integers, pointers,
functions; no `String`, `data`, tuples, lambdas, or allocation; `main () i32`
returns 0 on success or exits 1 on mismatch. Static buffers: names at `:3-7`,
`smallNul :8` (13-byte buffer with NUL store at index 12), `bigName :9`
(4096 `'a'` bytes), `outbuf :10` (2100 sentinel bytes). Helpers
`b8 :12`, `mustEq :15`, `resetOut :18`, `sentinelFrom :24`, `allByte :31`,
`expectOut :38`; drivers `test_thin :44`, `test_val_ok :68`,
`test_val_cap8 :80`, `test_long_ok :89`, `test_nu_ok :97`,
`test_out_null :107`, `test_validation :116`, `test_into :140`, `main :161`.
The fixture resets the whole output buffer to `0x5A` before each case and
checks all bytes after expected content or on errors.

Fixed names and actual lengths (including scratch NUL): `TALMA_M5_VAL` 12
(NUL at 12), `TALMA_M5_EMPTY` 14, `TALMA_M5_LONG` 13, `TALMA_M5_NU` 11,
`TALMA_M5_UNSET` 14; `TALMA_M5_UNSET` is absent. The charter's example said
lengths 14/16; the mandated variable names have the exact lengths 11-14, and
the fixture records those exact lengths and covers 4095/4096 name cases.

Gate helper `$SCRATCH/m5_env.sh` (created ASCII-only; exact copy in
`FREEZE_READINESS.md`): takes mode `plain`, `preload <so>`, or
`valgrind <vg> <log>`; constructs `NU=$(printf '\377\200A')` and
`LONG=$(printf '%*s' 2048 '' | tr ' ' x)` inside the helper and runs
`env -i` with only `TALMA_M5_VAL=value`, `TALMA_M5_EMPTY=`,
`TALMA_M5_LONG="$LONG"`, `TALMA_M5_NU="$NU"` before executing the command.
The gate also dumps the environment through the helper and verifies exactly
those four byte-name/value pairs and absence of any other variable.

**M5a:** P=m4 and B=m5 compile/link `env_api` under `-I talma_stdlib/lib`;
P/B emitted CLIF byte-identical; both run under the helper environment exit 0.
Before-failing P and B with empty `-I` fail `module not found` naming
`std/env`; child with `-I` passes. This demonstrates the absent library file
under empty `-I`, not a parent compiler limitation: m4 supports `getenv`
externs/modules and compiles the same fixture with `-I` identically. Heap
interposer `s1mc.so` under the helper requires `MFL 0 0 0`. Valgrind memcheck
under the helper checks `ERROR SUMMARY: 0 errors`, no invalid access, no
definite leak when installed (info skip otherwise), recording version and
summary. No fd/handle interposer is owed: `std/env` has no I/O, file
descriptors, or handles (`getenv` only). Instruments cannot see time, RC
imbalance, or libc environment scan cost.

**M5b:** for each fault, copy `talma_stdlib/lib/std/*.talma` to scratch
`std`, replace `env.talma` with a sed mutation, check `cmp -s` differs
nonempty, compile `env_api` with B and `-I <scratch lib>`, and run under the
helper with `timeout 10` and `ulimit -v 4000000`. If compilation fails, the
fault is caught; if it compiles, the binary must exit nonzero (or timeout is
nonzero). Required faults: `env_unset` (-1 -> 0 unset sentinel), `env_empty`
(set-empty 0 -> -1), `env_cap` (`>` -> `>=` capacity), `env_name_nul`
(disable embedded-NUL rejection), `env_name_cap` (name-too-long -3 -> -2),
`env_copy` (value copy store writes 0), `env_thin` (`envGet` returns 0),
`env_validate` (out==0 sentinel -2 -> -1). Exact seds and observed failures
are in `FREEZE_READINESS.md`.

**M5c:** inherited gate (5)/(8), 24c/24d/24e, own-CLIF zero-prelude check,
compiler source top-level `use`/`export` scan, seed equality/self-reproduction
remain with M1i/M2c seed paths m5; M3c/M4e historical checks unchanged.
Added explicit source/frozen `cmp -s` m5 vs m4; frozen equals converged
`clif_B`; size 1104842; sha256 equals `390b27a0...`; frozen self-reproduction;
byte-check fault mutates scratch frozen/source and requires `cmp -s` to detect
both. `std/env` policy check (Python in gate) checks export names exactly
`envGet envGetInto`, one export form, no top-level use, externs exactly
`getenv`, no forbidden declarations, exactly one bytes declaration
`envNameScratch` of payload length 4096, no `std/bytes` import, and compiler
source no top-level `use`/`export`; scratch-length policy fault removes one dot
and requires policy failure. Inherited M4e sys/io policy still applies; model
corpus `(s1-model)` unchanged.

---

## 7. Derived complexity and instruments

| feature/pass | derived time | derived space | falsifier |
|---|---|---|---|
| `envGet` | O(nameLen): validate/scan name, copy name to scratch, one libc `getenv` call whose internal environment search is inside libc and not measured/separated | O(1) extra plus single static 4096-byte scratch; no heap | work beyond name bytes; hidden allocation; OOB scratch access; libc call on invalid name |
| `envGetInto` (unset/invalid) | O(nameLen) validation and name copy; one libc call only for valid names | O(1) extra plus static scratch | libc call on invalid name; partial output write; hidden allocation |
| `envGetInto` (set value) | O(nameLen) name validate/copy + O(value bytes) scan to NUL + O(vlen) copy; one libc `getenv` | O(1) extra plus static scratch; no heap | repeated scans of value beyond copy; OOB scratch; partial write on -3 |

No performance claim and no `talma_m5/RESULTS.md`. Instruments: inherited
heap interposer `s1mc.so` reports `MFL 0 0 0` on `env_api`; valgrind memcheck
is clean when installed; no fd/handle interposer is owed because `std/env`
has no I/O, file descriptors, or handles; heap interposer/valgrind do not
measure time, RC imbalance, or libc `getenv` search cost. Host measured at
this run: `Linux 7.3.8-378.current x86_64`, glibc `ldd (Solus) 2.44`, uid
1000 (non-root).

---

## 8. Deviations and tracked findings

**Deviations:** no API, assertion, or compiler deviations. The mandated
variable names have actual byte lengths 11-14 (not 14/16 as the charter
example phrase said); fixture records and tests those exact lengths and
4095/4096. Empty name is an API resolution in m5 (`envGet 0`, `envGetInto
-2`); `getenv` pointer lifetime and single-threaded static scratch are
documented constraints, not prior-tier edits.

**Tracked findings carried unchanged** (full file/line list in
`talma_m5/FREEZE_READINESS.md`): all items from
`talma_m4/FREEZE_READINESS.md`, including `assembler/README.md:11,33`;
`BASELINE.md:35,49`; `talma_tier23/BENCHMARK_MATRIX.md:36,43`;
`talma_strings/ARC-CLOSURE.md:16,76`; `docs/PERFORMANCE_DISCIPLINE.md:132-133`
(line 132 now m5, line 133 unchanged); `talma_m1/FREEZE_READINESS.md:243`;
`talma_benchmarks/strings/build_fmt/build_fmt_s4.talma:13-57` verified
correction; `bufPushDec` `talma_s3/src/compiler.talma:962-967,969-975`; F1
`errNonAscii` `talma_m2/src/compiler.talma:212,1357`; m1 limitations;
ARC-PROPOSAL PR #13 low notes; m2 review low notes; m3 tuple finding at
`talma_m2/src/compiler.talma:7895`; m4 design constraints/conditions. New m5
design constraints/conditions recorded in FREEZE: empty-name resolution,
`getenv` pointer lifetime tied to libc environment, static scratch
single-threaded, non-UTF-8 value preservation, `out`/`name` aliasing not
relied on, and variable name lengths 11-14.

---

## 9. Remaining arc scope after m5

Item 2 still owes m6-m8 after m5:

- **`talma_m6` (`std/stat`)**: `statPath`/`lstatPath`, `Stat` ADT with
  `status`, `size`, `mode`, `blocks` fields mapped from Linux x86_64 glibc
  `struct stat` (status 0 copies `st_size` at offset 48, `st_mode` at 24
  masked to 32 bits, raw `st_blocks` at 64 in 512-byte units; status `-1` on
  error with other fields 0), `statIsDir`/`statIsReg`/`statIsLink`
  predicates, symlink `stat` vs `lstat` behavior, one static 144-byte scratch
  and one `Stat` cell allocation per call (`extern "malloc"` required by F3),
  ABI layout/constant probe that fails explicitly on mismatch,
  before-failing/fault arms, valgrind/heap drop-flat evidence, derived O(1)
  syscall plus one Stat cell, no performance claim; `bdu` baseline deferred.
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
