# talma_m7 freeze-readiness: `std/dir`

Built, self-hosting, gates green from the `talma_m6` seed, with all inherited
gates and the model corpus green. This is the as-built record for
`talma_m7/PROPOSAL.md` and the m7 row of `talma_stdlib/ARC-PROPOSAL.md` §7.

- Source: `talma_m7/src/compiler.talma`, 12153 lines, byte-identical to
  `talma_m6/src/compiler.talma`, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- Parent seed: `talma_m6/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Frozen seed: `talma_m7/frozen.clif`, 1104842 bytes, byte-identical to
  `talma_m6/frozen.clif`, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Gate command: `bash talma_m7/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`.
- Library: `talma_stdlib/lib/std/dir.talma` (78 lines, sha256
  `0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553`);
  exports exactly `dirOpen dirNextInto dirClose` (`:1`); externs `opendir`,
  `readdir`, `closedir`, `__errno_location` (`:3-6`); `dirPathScratch` 4096
  (`:8`); helpers `dirByteAt :10`, `dirHasNul :13`, `dirCopyPath :20`,
  `dirNameLen :26`, `dirCopyName :31`; `dirOpen :37`, `dirNextInto :53`,
  `dirClose :74`.
- Fixtures: exactly `dir_api.talma` (74 lines, K = 10 successful open/close
  pairs), `dir_validate.talma` (17 lines), `dir_fdloop.talma` (17 lines,
  N = 100), `dir_err.talma` (14 lines), `dir_perm.talma` (9 lines). No
  additional fixtures, no `RESULTS.md`, no performance claim.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd --version` =
  `ldd (Solus) 2.44` (glibc); `id -u` = `1000` (non-root); `umask` = `0022`;
  workspace under `/tmp` with filesystem type `tmpfs`, `NAME_MAX = 255`.

## What landed

- **`std/dir`** (`dir.talma`): library-only module; exports `dirOpen`,
  `dirNextInto`, `dirClose`; externs exactly `opendir`, `readdir`,
  `closedir`, `__errno_location`; no `use`, `std/bytes`/`std/sys` import,
  `malloc`/`free`/`data`/`externData`, tuples/lambdas, or Talma heap
  allocation; one private single-threaded `dirPathScratch` of 4096 ASCII
  bytes.
- **`dirOpen`** (`:37`): null path or negative len -> `-2` without libc;
  embedded NUL scan exactly `len` bytes before capacity -> `-2`; `len > 4095`
  -> `-3` without libc/scratch write; len 4095 accepted; copy path, NUL
  terminate, call `opendir`; null -> `-1` with libc errno; nonnull pointer
  returned as positive i64 handle (`> 0`). Empty path len 0 calls libc with
  empty C string -> `-1`/ENOENT.
- **`dirNextInto`** (`:53`): `d <= 0` -> `-4` before checking out/cap
  (handle precedence); `out == 0` or `cap < 0` -> `-2` without libc;
  otherwise clears errno with `storeI32 0 (__errno_location)`, calls
  `readdir`; null de: errno 0 -> `-1` end, else `-2` error leaving errno;
  nonnull de: d_type = `(iand (loadI8 (de+18)) 255)`, name at `de+19`, scan
  NUL for len (1..255), `len > cap` -> `-3` no write (entry consumed, no
  rewind), else copy raw bytes no trailing NUL and return
  `(len << 8) | d_type`. No libc pointer exposed; output remains valid after
  close; `.`/`..` unfiltered.
- **`dirClose`** (`:74`): `d <= 0` -> `-1` without libc; otherwise call
  `closedir` once; 0 -> `0`, nonzero -> `-1` with errno; no retry; handle
  invalid after close; no finalizer; caller owns every handle.
- **Handle convention / ARC low note resolution:** all non-positive handles
  are invalid (`-4` for `dirNextInto`, `-1` for `dirClose`); positive handles
  are caller-owned pointers; closed-handle reuse is undefined and not tested.
  This resolves ARC-PROPOSAL PR #13 low note (3) without editing
  `ARC-PROPOSAL.md` or `std/sys`.
- **Compiler unchanged:** source and frozen seed byte-identical to m6; no
  builtin, type, cell, prelude, drop, loader, or emitter change; fixed point
  identical to m6. Existing stdlib modules, `ARC-PROPOSAL.md`, prior tiers,
  model corpus, benchmarks, assembler, tools, and `STATE.md` unchanged.

## Baseline verification and auditor probes

Baseline `main` at `bdf3c393b6829ed0b5fd2f1826efea2c148c5b89`, clean tree;
m6 frozen 1104842 / `390b27a0...`; m6 source sha `f0b7c6ac...`;
`.github/workflows/ci.yml:17` ran `bash talma_m6/check-step.sh`;
`talma_stdlib/lib/std/` had `args.talma`, `bytes.talma`, `env.talma`,
`io.talma`, `path.talma`, `stat.talma`, `sys.talma`; `talma_m7`, `dir.talma`
absent. Baseline m6 gate reported green at same tree: exit 0,
`all checks passed (.clif size: 1104842 bytes)`.

Charter baseline probes (auditor-reported): temporary `std/dir`-style module
with `opendir`/`readdir`/`closedir` pointer externs and i64 wrapper
signatures compiled, linked, and ran `dirOpen -> dirNextInto -> dirClose`
exit 0 under the m6 seed; a second probe confirmed duplicate identical
`__errno_location` externs in two stdlib modules deduplicate under the loader.
No compiler prerequisite appeared.

## Workspace, ABI probes, d_type, and host conditions

Gate creates `$SCRATCH/m7_work` from ASCII args by Python:

- `empty/`: empty directory (readdir yields `.` and `..`, count 2);
- `main/`: `alpha`, `beta`, `sub/`, symlink `link -> alpha`, raw-byte regular
  file `m7_nu_<0xff>` (7-byte name, expected entry set has 7 entries);
- `sub/`: `nested.txt` (entries count 3: `.`, `..`, `nested.txt`);
- `longdir/`: 255-byte `'a'` file (entries count 3; longest name 255);
- `closed/inner`: `closed` mode 0755 initially, 0000 only during non-root
  permission arm, restored 0700 before cleanup;
- `file.txt`: regular file for non-directory open test;
- `missing`: absent; no raw non-UTF8 argv is passed through `timeout`.

C ABI probe `$SCRATCH/m7_abi.c` compiled with `cc` and run under `timeout 10`
and `ulimit -v 4000000`; measured exact output:

```
m7 ABI actual: sizeof=280 d_type=18 d_name=19 NAME_MAX=255 DT_UNKNOWN=0 DT_DIR=4 DT_REG=8 DT_LNK=10
m7 ABI expected: sizeof=280 d_type=18 d_name=19 NAME_MAX=255 DT_UNKNOWN=0 DT_DIR=4 DT_REG=8 DT_LNK=10
m7 ABI MATCH
```

Mismatch arm invoked with expected size 279 exited nonzero and printed:

```
m7 ABI actual: sizeof=280 d_type=18 d_name=19 NAME_MAX=255 DT_UNKNOWN=0 DT_DIR=4 DT_REG=8 DT_LNK=10
m7 ABI expected: sizeof=279 d_type=18 d_name=19 NAME_MAX=255 DT_UNKNOWN=0 DT_DIR=4 DT_REG=8 DT_LNK=10
m7 ABI MISMATCH
```

Gate requires mismatch nonzero plus `actual:`, `expected:`, `MISMATCH`.
Filesystem measured: workspace under `/tmp` scratch path, `fs_type=tmpfs`,
`NAME_MAX=255`. Host d_type probe `$SCRATCH/m7_dtype.c` on `main`, `empty`,
`sub`, `longdir` observed (raw hex names from gate output):

```
M7DT observed: main dot=4 dotdot=4 alpha=8 beta=8 sub=4 link=10 nu=8
M7DT 0 4 2e; M7DT 0 4 2e2e; M7DT 0 8 6d375f6e755fff; M7DT 0 10 6c696e6b;
M7DT 0 8 62657461; M7DT 0 8 616c706861; M7DT 0 4 737562;
M7DT 1 4 2e; M7DT 1 4 2e2e;
M7DT 2 4 2e; M7DT 2 4 2e2e; M7DT 2 8 6e65737465642e747874;
M7DT 3 4 2e; M7DT 3 4 2e2e; M7DT 3 8 6161... (255 'a' bytes)
```

No required known entry returned `DT_UNKNOWN=0`; gate would fail explicitly
if one did (d_type assertions are not silently weakened).

Interposers:
- `$SCRATCH/m7dir.so` wraps `opendir`/`closedir` via `dlsym(RTLD_NEXT,...)`;
  counts successful opens/closes and live handles; destructor prints
  `DIRL <open> <close> <live>`. Loaded via `timeout 10 env
  LD_PRELOAD="$SCRATCH/m7dir.so"` so timeout is not preloaded.
- `$SCRATCH/m7err.so` wraps `readdir`; when env `M7_RERR=1` sets errno EACCES
  (13) and returns null, otherwise delegates; destructor prints `RERR <calls>`.
- `$SCRATCH/s1mc.so` inherited heap interposer counts malloc/free and prints
  `MFL <malloc> <free> <live>`; it observes libc's internal DIR allocation
  (baseline probe 1 open/close pair -> `MFL 1 1 0`), not charged to Talma
  library code.

## Inherited adaptations and diff summary

`talma_m7/check-step.sh` (5310 lines) copies `talma_m6/check-step.sh` (4769
lines) with only these adaptations:

1. Header `SRC` -> `talma_m7/src/compiler.talma`; `PARENT_FROZEN` ->
   `talma_m6/frozen.clif`; echo/chain labels P (m6), A (m7), B (m7); step-1
   assembler/cc fail labels m6; gate (5) info m7; final size unchanged.
2. Existing ancestor builds unchanged: `w6_P0` from `talma_s3/frozen.clif`;
   `s4gp` from `talma_s4/frozen.clif`; `m1gp` from `talma_m1/frozen.clif`.
   No new ancestor compiler.
3. `M1i`/`M2c` seed paths point to `talma_m7/frozen.clif`; inherited M3c
   (m3 vs m2), M4e (m4 vs m3), M5c (m5 vs m4), M6c (m6 vs m5) historical
   checks left unchanged and true because m7 source/seed equal m6.
4. Tier labels/comments in M2a/M2b/M3a/M3b/M4a-M4d/M5a/M5b/M6a/M6b updated
   to P=m6/B=m7; m1/s4/s3 grandparent wording left accurate; M3c/M4e/M5c/M6c
   historical checks unchanged. No assertion, condition, sed, cap, timeout,
   fixture path, threshold, or model-corpus call changed.
5. Appended M7a-M7c before final size line.

`diff -u talma_m6/check-step.sh talma_m7/check-step.sh`: +627/-86 lines
(5310 lines vs 4769; header/seed/label changes plus appended M7 block).

## Gate evidence

Command `bash talma_m7/check-step.sh` exits 0 with final line `all checks
passed (.clif size: 1104842 bytes)`. Inherited gates (model corpus, s1
G1-G10, s2 V1-V14, s3-model, U1-U13, W1-W9, bootstrap/fixed-point, M1a-M1k,
M2a-M2c, M3a-M3c, M4a-M4e, M5a-M5c, M6a-M6c) all pass.

### M7a: matrix, P/B identity, before-failing, ABI, instruments

- P/B emit identity for all five m7 fixtures (gate `cmp -s` and recorded
  sizes/sha256): `dir_api` 83370 bytes sha256
  `28edd5782bc7e25f102ef4b7ca9cefd57c8ab01682abe933777a3517576a64a8`;
  `dir_validate` 29904 bytes `9b53e371df82d11b9eb14e0e7bd5a00a929e9342bff6fa2de5b6199cf0d57a78`;
  `dir_fdloop` 25071 bytes `2f09c5db02aeff9466783885b411c20bceb07efbd3ad83e5d212a165be075304`;
  `dir_err` 25092 bytes `f5e512f535d37d4701099faf7e11e8eccb587caa2af3b60c5eea7a05fa9a6d02`;
  `dir_perm` 21420 bytes `b9ff17af454c9e435aa22fc7ad376fdb96ac154c6ea5a2492eb22eca6c3f4788`.
  Inherited m6 fixtures P/B emit identity is checked by inherited M6a gate
  (`stat_api`, `stat_perm`) and passes; all inherited m4/m5 fixtures likewise
  pass P/B emit identity.
- P/B runs: `dir_api`, `dir_validate`, `dir_fdloop`, `dir_err plain` and
  `dir_err err` all exit 0; `dir_perm` non-root P/B exit 0. `dir_err err`
  under `m7err.so` + `M7_RERR=1`: P `RERR 1`, B `RERR 1`; fixture observed
  `-2` and `lastError == EACCES` 13, closed 0.
- Empty-`-I` before-failing (manual commands with `/tmp/m7ev/emptyI`; gate
  uses scratch empty dir):
  - P (m6) exit 1:
    `tier11: talma_m7/test/dir_api.talma:2:1: module not found: module search: std/dir searched: talma_m7/test/ /tmp/m7ev/emptyI`
  - B (m7) exit 1:
    `tier11: talma_m7/test/dir_api.talma:2:1: module not found: module search: std/dir searched: talma_m7/test/ /tmp/m7ev/emptyI`
  This demonstrates the absent `std/dir.talma` under empty `-I`, not a parent
  compiler limitation: m6 supports modules/externs/pointer handles/static
  scratch and compiles the fixture with `-I` identically.
- ABI probe output/mismatch arm above; workspace `fs_type=tmpfs`,
  `NAME_MAX=255`; d_type observed values above (main dot=4, dotdot=4,
  alpha=8, beta=8, sub=4, link=10, nu=8; sub nested=8; long=8).
- Heap interposer exact lines: `dir_validate` `MFL 0 0 0`; `dir_api`
  `MFL 10 10 0`; `dir_fdloop` `MFL 100 100 0`; `dir_perm` non-root
  `MFL 0 0 0`. Gate requires exact lines; libc DIR allocation is visible 1:1
  and not charged to Talma code.
- Dir interposer exact lines: `dir_validate` `DIRL 0 0 0`; `dir_api`
  `DIRL 10 10 0`; `dir_fdloop` `DIRL 100 100 0`.
- Valgrind `valgrind-3.25.0` (`--leak-check=full --error-exitcode=99
  --log-file=...`): `dir_api`, `dir_validate`, `dir_fdloop`, `dir_err`
  (plain), and `dir_perm` (non-root) exit 0 with `ERROR SUMMARY: 0 errors
  from 0 contexts (suppressed: 0 from 0)`, no `Invalid read/write`, no
  `definitely lost: [1-9]`. Gate info records each clean summary.
- Permission condition: uid 1000 non-root `dir_perm` with `closed` mode 0000
  exits 0 with `dirOpen` `-1` and `lastError == EACCES` 13, `dirClose(-1)`
  `-1`; heap `MFL 0 0 0`; valgrind clean. Root hosts skip
  run/interposer/valgrind with explicit info; compile/emit identity remains.
- `dir_api` matrix observed: main 7 entries raw names with known d_type
  (`alpha`/`beta`/`m7_nu_\xff` 8, `sub` 4, `link` 10, `.`/`..` unfiltered),
  no duplicates/missing, second call after end `-1`, close 0; empty 2 entries;
  sub 3 entries; longdir cap 255 succeeds 3 entries with len 255 and sentinel
  at out[255] unchanged; cap 254 yields `-3` sentinel unchanged consumed and
  2 successes; cap 255 again records 3; cap 0 first `-3` then drain 2;
  buffer `out==0`/`cap<0` `-2`, cap0 `-3`; handle invalid `-4`, close invalid
  `-1`; dirOpen null/negative/NUL-after-valid/NUL-len4096/len4096-no-NUL/
  len4095-no-NUL/empty/missing/non-dir validations with errno checks
  (structural leaves ENOENT 2; len 4095 calls libc and changes errno away
  from 2; host ENAMETOOLONG; non-dir errno nonzero; host ENOTDIR 20).

### M7b: match-nonempty faults

Each fault copies all `std/*.talma`, mutates only `dir.talma`, verifies
`cmp -s` differs nonempty, compiles named fixture with B and scratch `-I`,
and runs with `timeout 10` and `ulimit -v 4000000`. Observed:

| fault | exact sed expression | matched | observed |
|---|---|---|---|
| `dir_type_offset` | `s/(iand (loadI8 (iadd de 18)) 255)/(iand (loadI8 (iadd de 17)) 255)/` | nonempty | dir_api exit 1 |
| `dir_name_offset` | `s/(let name (iadd de 19)/(let name (iadd de 20)/` | nonempty | dir_api exit 1 |
| `dir_cap` | `s/(if (icmpGt nlen cap)/(if 0/` | nonempty | dir_api exit 1 |
| `dir_open_nul` | `s/(if (icmpEq (dirHasNul path len 0) 1)/(if 0/` | nonempty | dir_api exit 1 |
| `dir_open_cap` | `s/(if (icmpGt len 4095)/(if (icmpGt len 4094)/` | nonempty | dir_api exit 1 |
| `dir_open_error` | `/if (icmpEq h 0)/{n;s/-1/1/;}` | nonempty | dir_api exit 1 |
| `dir_invalid_sentinel` | `s/^      -4$/      -2/` | nonempty | dir_validate exit 1 |
| `dir_close_sentinel` | `s/(if (icmpEq r 0) 0 -1)/(if (icmpEq r 0) 1 -1)/` | nonempty | dir_api exit 1 |
| `dir_close_invalid` | `s/^      -1$/      0/` | nonempty | dir_validate exit 1 |
| `dir_close_skip` | `s/(let r (closedir d)/(let r 0/` | nonempty | dir_fdloop exit 0; `DIRL 100 0 100` (LIVE > 0) |
| `dir_err_sentinel` | `/if (icmpEq (loadI32 (__errno_location)) 0)/{n;n;s/-2/-1/;}` | nonempty | dir_err err exit 1; `RERR 1` |

`dir_close_skip` is the arc-required handle-leak observable: binary exits 0
because `dirClose` returns 0 without libc close, and only `m7dir.so` reveals
`DIRL 100 0 100` (`LIVE > 0`); heap/valgrind cannot see the leaked handle.
`dir_err_sentinel` runs `dir_err` in err mode under `m7err.so M7_RERR=1`;
fixture expects `-2` and fails with exit 1 while `RERR 1` confirms error
injection.

### M7c: fixed point, source/seed identity, library policy, byte-check fault

- `cmp -s talma_m7/src/compiler.talma talma_m6/src/compiler.talma` exit 0;
  `cmp -s talma_m7/frozen.clif talma_m6/frozen.clif` exit 0; gate (5)
  `clif_A == clif_B`; gate (8) `clif_B == clif_C`; 24c/24d/24e byte identity
  pass; frozen equals converged `clif_B`; size 1104842; sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`; own
  CLIF zero prelude; compiler source no top-level use/export; frozen
  self-reproduction `B < talma_m7/src/compiler.talma` byte-identical. M3c,
  M4e, M5c, M6c historical checks passed unchanged.
- Byte-check fault: scratch frozen `%main` -> `%maiN` and scratch source
  `(defn main ` -> `(defn main!` both matched nonempty; `cmp -s` detected
  both.
- `std/dir` policy check passed: export names exactly `dirOpen dirNextInto
  dirClose`, one export form; no top-level `use`; no `std/bytes` or
  `std/sys`; externs exactly `opendir`, `readdir`, `closedir`,
  `__errno_location` in order; no `data`/`externData`/`malloc`/`free`;
  exactly one bytes declaration `dirPathScratch` length 4096; only
  export/extern/bytes/defn top-level forms; compiler source no top-level
  use/export.
- Policy fault: scratch `dir.talma` with one dot removed from
  `dirPathScratch` via `sed 's/^(bytes dirPathScratch "\./(bytes
  dirPathScratch "/'` matched nonempty; policy checker returned nonzero
  (caught 4095 length).
- Inherited M4e sys/io, M5c env, and M6c stat policies passed; model corpus
  `(s1-model)` passed with six cases and three rule-drops caught.

## Asymptotic analysis and instruments (as built)

| feature/pass | derived time | derived space | falsifier |
|---|---|---|---|
| `dirOpen` | O(len) validate/NUL scan/copy + one libc `opendir` call whose libc/kernel cost is not measured/separated | static 4096 path scratch; no Talma heap allocation | work beyond path bytes; OOB scratch; Talma allocation; libc call on malformed input; wrong handle/sentinel |
| `dirNextInto` | O(1) validation + one libc `readdir` call + O(nameLen) scan/copy with nameLen <=255 | caller output only; no Talma allocation; no retained libc pointer | OOB scratch; accepting malformed handle as valid; partial write on -3; wrong name/offset/type; end/error confusion; output beyond buffer |
| `dirClose` | O(1) validation + one libc `closedir` | O(1) | invalid handle libc call; missing close; handle leak |
| packed return | O(1) shift/or | O(1) | wrong packing/length/type |

No performance claim and no `talma_m7/RESULTS.md`. Instruments limits: heap
interposer observes libc's internal DIR allocation on this host (probe 1
successful open/close -> `MFL 1 1 0`) but cannot reliably observe a leaked
`DIR *` handle; valgrind memcheck cannot see handles or RC; `m7dir.so`
reports successful opendir/closedir counts and live handles only; `m7err.so`
is test-only error injection; m4 fd/m6 stat instruments do not see dir
handles; no time/throughput measurement. Host: `Linux 7.3.8-378.current
x86_64`, glibc `ldd (Solus) 2.44`, uid 1000, umask 0022, tmpfs workspace,
`NAME_MAX=255`, observed d_type values recorded above, root arm skipped.

## Deviations from the charter

No API, assertion, or compiler deviations. Implementation choices and
conditions: validation shared/inlined in `dirOpen`; `__errno_location`
cleared before each `readdir`; `dir_cap` fault disables capacity safely
because fixture output buffers are 512 bytes; `dir_open_error` sed changes
null mapping -1 to 1; `dir_close_skip` sed replaces `(closedir d)` with 0;
`dir_err_sentinel` sed changes error -2 to -1; dir_perm root skip explicit;
d_type/NAME_MAX/tmpfs host condition; no raw non-UTF8 argv through `timeout`.

## Tracked findings

All m6 tracked findings are carried; dynamic current-tier path references are
updated to m7 and the PR #20 low note is added (no prior-tier files edited):

- `assembler/README.md:11,33`: stale `talma_tier0`/Dart claims.
- `BASELINE.md:35,49`: large-live-set ratios / baseline row discrepancies.
- `talma_tier23/BENCHMARK_MATRIX.md:36,43`: churn prose "faster than Rust" vs
  table Talma 3.12s / Rust 2.36s (T/Rust 1.3×).
- `talma_strings/ARC-CLOSURE.md:16,76`: line 16 says `talma_s4` PR #12 is
  open/merge pending though merged at `0f1a54a`; line 76 has the typo
  "Predictors 0/1" for "Predicates".
- `docs/PERFORMANCE_DISCIPLINE.md:132-133`: P1b gate wall-clock wording
  remains at line 133 (line 132 current-gate path updated to m7; line 133
  unchanged).
- `talma_m1/FREEZE_READINESS.md:243`: "3.2x-3.2x" wording.
- `talma_benchmarks/strings/build_fmt/build_fmt_s4.talma:13-57`: handover
  claims `digGo`/`revRange`/`appNum` are dead; at 85f5924 that claim is
  contradicted because `main` calls `outGo` (which calls `appNum`, which calls
  `digGo` and `revRange`) and `recGo`/`ckGo` (`recGo` calls `appCstr`); all
  seven listed helpers are live. Handover dead-helper claim is stale/unverified;
  live helpers are not labeled dead.
- `bufPushDec` signed i64-min literal defect:
  `talma_s3/src/compiler.talma:962-967` and `:969-975` (carried in
  m1/m2/m3/m4/m5/m6/m7; owner next lexer/literal tier).
- F1 `errNonAscii` unreachable: `talma_m2/src/compiler.talma:212,1357`
  (carried in m3/m4/m5/m6/m7 copy; owner next lexer/literal tier).
- m1-scoped limitations carried: path-string identity/root basename
  (`talma_m1/PROPOSAL.md:114`, `talma_m1/FREEZE_READINESS.md:298`);
  `externData` outside loader rules (`talma_m1/PROPOSAL.md:156-160`);
  post-loader diagnostics line/column only (`talma_m1/PROPOSAL.md:324`).
- ARC-PROPOSAL PR #13 low notes: (1) §5.1 says `i64`/`String`/`ptr` cross-use
  is unrelied while §11 says `i64`/`String`/`StringView`; (2) §5.1 lists
  `argc` among libc extern widths though `argc` is the formal entry parameter;
  (3) `dirNextInto` invalid-handle rule names `-1`/`0` without stating whether
  all non-positive values return `-4` — **resolved by m7 contract: all
  `d <= 0` return `-4`; ARC-PROPOSAL unchanged**.
- m2 review low notes: (1) inherited `M1i` step name checks the current frozen
  seed (in the m7 copied gate the M1i seed path points to
  `talma_m7/frozen.clif`; m6 gate pointed to m6); (2) `M2b` before-failing
  with empty `-I` demonstrates absent `std/args.talma` rather than a parent
  compiler limitation (also gate adaptation section); (3) `argCount(-n) = -2`
  shares the invalid-argument sentinel.
- m3 finding carried: inherited m2 compiler segfault in `emitFnDecls`/
  `fnEntrySig` (`talma_m2/src/compiler.talma:7895`) on user tuple/
  destructuring without `extern "malloc"`. Minimal reproducer:
  `(extern "exit" ((code i32)) noreturn) (defn f ((x i64)) i64 (let (a b)
  (tuple x 2) (iadd a b))) (defn main () i32 0)` -> exit 139 without malloc
  extern; compiles with `(extern "malloc" ((size i64)) ptr)`. Owner compiler/
  tuple lowering tier; m3/m4/m5/m6/m7 libraries avoid tuple and make no
  compiler edit.
- m4 design constraints/conditions carried: `closeFd` does not retry EINTR;
  an interrupted close leaves fd state unspecified and the caller must not
  reuse it; `ioPathScratch` is a single-threaded 4096-byte static buffer; root
  hosts skip `io_perm` with explicit info; optional `/dev/full` arm not
  separately exercised. No new compiler/library defect was discovered in m4.
- m5 design constraints/conditions carried: empty name is invalid in m5
  (`envGet 0`, `envGetInto -2`); `envGet` returns a libc-owned pointer valid
  until environment mutation or process exit; `envGetInto` copies to caller
  buffer with no trailing NUL and no partial write on `-3`; `envNameScratch`
  is a single-threaded 4096-byte static buffer; arbitrary non-NUL non-UTF-8
  value bytes are preserved; `out` aliasing `name` is not relied on; mandated
  variable name lengths are 11-14. No new compiler/library defect was
  discovered in m5.
- m6 design constraints/conditions carried: `std/stat` needs two private
  single-threaded scratch buffers (`statPathScratch` 4096 and
  `statStructScratch` 144); one `Stat` cell allocation per call including
  errors; fixture `Stat` bindings use non-tail let-value scopes for
  drop-flat behavior, and a tail let body can leak (`MFL 1 0 1`) under the
  inherited compiler (minimal reproducer in m6 record); ABI layout/constant
  host condition; permission-dir root skip; filesystem `st_blocks` range host
  condition (measured 2048 on tmpfs); `st_size`/`st_mode`/`st_blocks`
  offset/mask/unit mapping fixed to Linux x86_64 glibc; no new
  compiler/library defect discovered in m6.
- PR #20 low non-blocking note carried: m6's helper-created non-UTF-8 file
  inherits umask and the m6 fixture mode-420 assertion assumes umask 0022;
  m6 record not edited.
- New m7 design constraints/conditions: `dirPathScratch` single-threaded
  4096; `__errno_location` declared in `std/dir` for readdir error-vs-end and
  dedup with `std/sys`; i64-to-ptr handle bridge; all non-positive handles
  invalid (`-4` dirNextInto, `-1` dirClose); positive/closed handle reuse is
  undefined and not tested; `dirNextInto -3` consumes the entry from the libc
  stream (no rewind); handle ownership/no finalizer/`dirClose` only; heap
  interposer sees libc DIR allocation; root permission skip; d_type/`NAME_MAX`
  host condition; no new compiler/library defect was discovered in m7.

## Remaining arc scope after m7

Item 2 still owes m8:

- **`talma_m8` (`talma_build.sh`)**: POSIX shell root build driver integrating
  the compiler file/module CLI, assembler, and `cc`; before-failing parent
  lacks `talma_build.sh`; positive multi-module build/run using stdlib modules
  with `-I` and default stdlib path; missing module, syntax, undefined, and
  linker failures return nonzero and clean temp files; fault arm drops `-I` or
  ignores status; README/BENCHMARKS update; no new runtime measurement;
  integration acceptance. After m8 the item 2 arc closes (record arc closure);
  items 3-6 and phase 2 tools remain outside this arc.
