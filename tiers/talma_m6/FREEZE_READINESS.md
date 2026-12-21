# talma_m6 freeze-readiness: `std/stat`

Built, self-hosting, gates green from the `talma_m5` seed, with all inherited
gates and the model corpus green. This is the as-built record for
`talma_m6/PROPOSAL.md` and the m6 row of `talma_stdlib/ARC-PROPOSAL.md` §7.

- Source: `talma_m6/src/compiler.talma`, 12153 lines, byte-identical to
  `talma_m5/src/compiler.talma`, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- Parent seed: `talma_m5/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Frozen seed: `talma_m6/frozen.clif`, 1104842 bytes, byte-identical to
  `talma_m5/frozen.clif`, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Gate command: `bash talma_m6/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`.
- Library: `talma_stdlib/lib/std/stat.talma` (62 lines, sha256
  `8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392`);
  exports exactly `Stat statPath lstatPath statIsDir statIsReg statIsLink`
  (`:1`); externs `malloc`, `stat`, `lstat` (`:3-5`); bytes
  `statPathScratch` 4096 (`:7`) and `statStructScratch` 144 (`:8`); data
  `Stat` (`:10`); helpers `statByteAt :12`, `statHasNul :15`,
  `statCopyPath :22`, `statPathGo :28`; `statPath :49`, `lstatPath :52`,
  `statIsDir :55`, `statIsReg :58`, `statIsLink :61`.
- Fixtures: exactly `talma_m6/test/stat_api.talma` (190 lines, N = 30 stat
  calls) and `talma_m6/test/stat_perm.talma` (36 lines, N = 2). No
  additional fixtures, no `RESULTS.md`, no performance claim.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd --version` =
  `ldd (Solus) 2.44` (glibc); `id -u` = `1000` (non-root); `umask` = `0022`;
  workspace under `/tmp` with filesystem type `tmpfs`.

## What landed

- **`std/stat`** (`stat.talma`): library-only module; exports `Stat`,
  `statPath`, `lstatPath`, `statIsDir`, `statIsReg`, `statIsLink`; one
  `(data Stat (MkStat (status i64) (size i64) (mode i64) (blocks i64)))`;
  externs exactly `malloc`, `stat`, `lstat`; no `use`/`std/bytes`,
  `externData`, tuples/lambdas, or allocation except one `Stat` cell per
  call; private single-threaded `statPathScratch` 4096 ASCII bytes and
  `statStructScratch` 144 bytes.
- **`statPath`/`lstatPath`** share `statPathGo` validation/copy, with a
  follow flag selecting libc `stat` (1) or `lstat` (0). Null path or negative
  len -> error `Stat` without libc; empty path len 0 passes an empty C string
  to libc; embedded NUL scanned exactly `len` bytes -> error without libc;
  `len > 4095` -> error without libc/scratch write; len 4095 accepted and
  goes to libc; copy raw bytes to scratch, NUL terminate, call libc. Result 0
  -> `(mkStat 0 size mode blocks)` with `size = loadI64 scratch+48`,
  `mode = (iand (loadI32 scratch+24) 4294967295)`, `blocks = loadI64
  scratch+64` raw 512-byte units; nonzero -> `(mkStat -1 0 0 0)` without
  inspecting struct scratch. Structural invalid paths leave errno unchanged.
- **Predicates**: mask `(iand mode 61440)` compare 16384/32768/40960 for
  dir/reg/link; O(1), no allocation/libc; high bits ignored; unknown/0 -> 0.
- **Compiler unchanged:** source and frozen seed byte-identical to m5; no
  builtin, type, cell, prelude, drop, loader, or emitter change; fixed point
  identical to m5. Existing stdlib modules, `ARC-PROPOSAL.md`, prior tiers,
  model corpus, benchmarks, assembler, tools, and `STATE.md` unchanged.

## Baseline verification and auditor probe

Baseline `main` at `c86171aef979d884bf9cb1635dfa8832657bb171`, clean tree;
m5 frozen 1104842 / `390b27a0...`; m5 source sha `f0b7c6ac...`;
`.github/workflows/ci.yml:17` ran `bash talma_m5/check-step.sh`;
`talma_stdlib/lib/std/` had `args.talma`, `bytes.talma`, `env.talma`,
`io.talma`, `path.talma`, `sys.talma`; `talma_m6`, `stat.talma` absent.
Baseline m5 gate was reported green at the same tree: exit 0,
`all checks passed (.clif size: 1104842 bytes)`.

Charter baseline probe (auditor-reported): a temporary `std/stat`-style
module with `(data Stat (MkStat (status i64) (size i64) (mode i64)
(blocks i64)))`, `extern "malloc"`, `extern "stat"`, `extern "lstat"`,
path/struct scratch, and predicates compiled under the m5 seed with `-I`,
linked, and a fixture imported `std/stat` and pattern-matched the result; a
`Stat` in a non-tail let-value scope produced heap-interposer `MFL 1 1 0`.

## Workspace, helper script, ABI probe, and host conditions

Gate creates `$SCRATCH/m6_work` (`mktemp -d` under scratch, removed by
existing trap) with:

- `file.txt`: 100 bytes `'A'`, mode 0644;
- `empty.txt`: 0 bytes, mode 0644;
- `large.bin`: 1048576 bytes `'B'`, mode 0644;
- `dir`: directory mode 0755;
- `link -> file.txt`, `dirlink -> dir`, `dangling -> no_such_target`
  (relative targets inside workspace);
- `missing`: absent; `notdir` is `file.txt/child`;
- `closed/inner`: file `inner` content `x`; `closed` starts mode 0755 and is
  set mode 0000 only during the non-root permission arm (restored 0700 after
  runs before cleanup);
- non-UTF-8 file: `$M6WORK/m6_nu_` + raw byte `0xFF`, content `NONUTF8`
  (7 bytes), created inside the ASCII helper.

ASCII helper `$SCRATCH/m6_run_stat.sh` (exact body):

```sh
#!/bin/sh
mode=$1; work=$2; shift 2
nu="$work/m6_nu_$(printf '\377')"
printf 'NONUTF8' > "$nu"
case "$mode" in
  plain)
    fixture=$1; shift
    exec "$fixture" "$work/file.txt" "$work/empty.txt" "$work/large.bin" \
      "$work/dir" "$work/link" "$work/dirlink" "$work/dangling" \
      "$work/missing" "$work/file.txt/child" "$nu" "$@"
    ;;
  preload)
    so=$1; fixture=$2; shift 2
    exec env LD_PRELOAD="$so" "$fixture" "$work/file.txt" "$work/empty.txt" \
      "$work/large.bin" "$work/dir" "$work/link" "$work/dirlink" \
      "$work/dangling" "$work/missing" "$work/file.txt/child" "$nu" "$@"
    ;;
  valgrind)
    vg=$1; log=$2; fixture=$3; shift 3
    exec "$vg" --leak-check=full --error-exitcode=99 --log-file="$log" \
      "$fixture" "$work/file.txt" "$work/empty.txt" "$work/large.bin" \
      "$work/dir" "$work/link" "$work/dirlink" "$work/dangling" \
      "$work/missing" "$work/file.txt/child" "$nu" "$@"
    ;;
  *) exit 125 ;;
esac
```

`timeout` receives only ASCII helper/fixture/work arguments; the helper
constructs the raw byte path internally and execs the fixture with it.

C ABI probe `$SCRATCH/m6_abi.c` compiled with `cc` and run under
`timeout 10` and `ulimit -v 4000000`; measured exact output:

```
m6 ABI actual: sizeof=144 st_mode=24 st_size=48 st_blocks=64 S_IFMT=61440 S_IFDIR=16384 S_IFREG=32768 S_IFLNK=40960
m6 ABI expected: sizeof=144 st_mode=24 st_size=48 st_blocks=64 S_IFMT=61440 S_IFDIR=16384 S_IFREG=32768 S_IFLNK=40960
m6 ABI MATCH
```

Mismatch arm invoked with expected size 143 exited nonzero and printed:

```
m6 ABI actual: sizeof=144 st_mode=24 st_size=48 st_blocks=64 S_IFMT=61440 S_IFDIR=16384 S_IFREG=32768 S_IFLNK=40960
m6 ABI expected: sizeof=143 st_mode=24 st_size=48 st_blocks=64 S_IFMT=61440 S_IFDIR=16384 S_IFREG=32768 S_IFLNK=40960
m6 ABI MISMATCH
```

Gate requires mismatch nonzero plus `actual:`, `expected:`, and `MISMATCH`
text. Host/workspace measured: workspace under `/tmp` (`m6_work` scratch
path), `fs_type=tmpfs`, `large.bin st_size=1048576 st_blocks=2048
st_blksize=4096`; `file.txt` st_blocks 8. Raw 512-byte units distinguish
2048 from bytes 1048576 and blksize 4096. Fixture asserts `blocks` in
2048..3000 for `large.bin`.

## Inherited adaptations and diff summary

`talma_m6/check-step.sh` (4769 lines) copies `talma_m5/check-step.sh` (4410
lines) with only these adaptations:

1. Header `SRC` -> `talma_m6/src/compiler.talma`; `PARENT_FROZEN` ->
   `talma_m5/frozen.clif`; echo/chain labels P (m5), A (m6), B (m6); step-1
   assembler/cc fail labels m5; gate (5) info m6; final size behavior
   unchanged.
2. Existing ancestor builds unchanged: `w6_P0` from `talma_s3/frozen.clif`;
   `s4gp` from `talma_s4/frozen.clif`; `m1gp` from `talma_m1/frozen.clif`.
   No new ancestor compiler.
3. `M1i` frozen-seed comparisons and `M2c` seed comparisons/self-reproduction
   point to `talma_m6/frozen.clif`; inherited M3c (m3 vs m2), M4e (m4 vs
   m3), and M5c (m5 vs m4) historical checks left unchanged and true because
   m6 source/seed equal m5.
4. Tier labels/comments in M2a/M2b/M3a/M3b/M4a-M4d/M5a/M5b naming parent
   m4/child m5 updated to P=m5/B=m6; m1/s4/s3 grandparent wording left
   accurate; M3c/M4e/M5c historical checks left unchanged. No assertion,
   condition, sed, cap, timeout, fixture path, threshold, or model-corpus
   call changed.
5. Appended M6a-M6c before final size line.

`diff -u talma_m5/check-step.sh talma_m6/check-step.sh`: +435/-76 lines
(4769 lines vs 4410; header/seed/label changes plus appended M6 block).

## Gate evidence

Command `bash talma_m6/check-step.sh` exits 0 with final line `all checks
passed (.clif size: 1104842 bytes)`. Inherited gates (model corpus, s1
G1-G10, s2 V1-V14, s3-model, U1-U13, W1-W9, bootstrap/fixed-point, M1a-M1k,
M2a-M2c, M3a-M3c, M4a-M4e, M5a-M5c) all pass.

### M6a: positive matrix, P/B identity, before-failing, ABI, MFL, valgrind

- `stat_api` and `stat_perm` compiled/linked with P=m5 and B=m6 under `-I
  talma_stdlib/lib`; P/B emitted CLIF byte-identical (`cmp -s`; manual
  measure `stat_api` 57973 bytes each sha256
  `8ef97e781927622711a01c018b3ca8ae7e9f492e7fb9c1e81b916eaae6d9de04`,
  `stat_perm` 25314 bytes each; inherited `env_api` P/B emit identical
  45941 bytes each).
- `stat_api` P and B both exit 0 under the prepared workspace helper;
  `stat_perm` P and B both exit 0 on uid 1000 non-root (EACCES 13 observed
  for both `statPath` and `lstatPath`). Root hosts skip `stat_perm`
  run/interposer/valgrind with explicit info in gate; compile/emit identity
  still checked.
- Empty `-I` before-failing (manual commands with `/tmp/m6ev/emptyI`; gate
  uses its scratch empty dir):
  - P (m5) exit 1:
    `tier11: talma_m6/test/stat_api.talma:3:1: module not found: module search: std/stat searched: talma_m6/test/ /tmp/m6ev/emptyI`
  - B (m6) exit 1:
    `tier11: talma_m6/test/stat_api.talma:3:1: module not found: module search: std/stat searched: talma_m6/test/ /tmp/m6ev/emptyI`
  This demonstrates the absent `std/stat.talma` under empty `-I`, not a
  parent compiler limitation: parent m5 supports data/externs/modules and
  compiles the fixture with `-I talma_stdlib/lib` with byte-identical CLIF.
- ABI probe measured output above (`m6 ABI MATCH`); mismatch arm fired
  nonzero with `m6 ABI MISMATCH` and actual/expected output. Gate info line:
  `(M6a) workspace=/tmp/talma-t16i-step-.../m6_work fs_type=tmpfs large.bin
  st_size=1048576 st_blocks=2048 st_blksize=4096`.
- Heap interposer (`s1mc.so` via helper preload): `stat_api MFL: MFL 30 30
  0`; `stat_perm MFL: MFL 2 2 0`. Gate requires exact `30 30 0` and
  `2 2 0`; N = 30 and N = 2 match the fixture call counts and each call
  returns one dropped `Stat` cell.
- Valgrind `valgrind-3.25.0` (`--leak-check=full --error-exitcode=99
  --log-file=...` under helper/workspace): `stat_api` and `stat_perm` exit 0,
  logs `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)`, no
  `Invalid read/write`, no `definitely lost: [1-9]`. Gate info:
  `valgrind valgrind-3.25.0 clean on stat_api` and `... on stat_perm`.
- Stat values in fixtures: file reg status0 size100 mode low bits 420 blocks
  >=0; lstat file same; dir status0 dir predicate 1 mode low bits 493;
  link stat follows to reg size100; lstat link link predicate1 reg/dir 0;
  dirlink stat follows to dir; lstat dirlink link; dangling stat error -1 0
  0 0, lstat dangling link; empty stat/lstat status0 size0 reg mode420;
  large stat status0 size1048576 reg blocks 2048..3000; non-UTF-8 stat/lstat
  reg size7; missing stat/lstat error with `lastError == ENOENT` 2; notdir
  stat/lstat error -1 0 0 0; empty path error; null, negative, embedded NUL
  (file path + NUL + 'x'), len 4096 no NUL all error -1 0 0 0 while
  `lastError` remains ENOENT 2; len 4095 no NUL accepted through libc and
  `lastError` changes away from ENOENT (host 36 ENAMETOOLONG); NUL at len
  4096 error; predicates direct unit cases (0, 16384, 33188, 40960, 61440,
  493, 4295000064 high bits ignored, -1) all pass.

### M6b: match-nonempty faults

Each fault copies all `std/*.talma` to scratch, mutates only `stat.talma`,
verifies `cmp -s` differs nonempty, compiles `stat_api` with B and `-I
<scratch lib>`, and runs under the workspace helper with `timeout 10` and
`ulimit -v 4000000`. All nine mutations compiled and `stat_api` exited 1
(mismatch), gate info `stat_api exit 1 under mutation`:

| fault | exact sed expression | matched | observed |
|---|---|---|---|
| `stat_offset_size` | `s/(loadI64 (iadd (addrOf statStructScratch) 48))/(loadI64 (iadd (addrOf statStructScratch) 56))/` | nonempty | stat_api exit 1 |
| `stat_offset_mode` | `s/(loadI32 (iadd (addrOf statStructScratch) 24))/(loadI32 (iadd (addrOf statStructScratch) 28))/` | nonempty | stat_api exit 1 |
| `stat_offset_blocks` | `s/(loadI64 (iadd (addrOf statStructScratch) 64))/(loadI64 (iadd (addrOf statStructScratch) 56))/` | nonempty | stat_api exit 1 |
| `stat_mask` | `s/(iand (loadI32 (iadd (addrOf statStructScratch) 24)) 4294967295)/0/` | nonempty | stat_api exit 1 |
| `stat_error_status` | `s/^                            (mkStat -1 0 0 0)/                            (mkStat 1 0 0 0)/` | nonempty | stat_api exit 1 |
| `stat_lstat_swap` | `s/(statPathGo path len 0)/(statPathGo path len 1)/` | nonempty | stat_api exit 1 |
| `stat_nul` | `s/(if (icmpEq (statHasNul path len 0) 1)/(if 0/` | nonempty | stat_api exit 1 |
| `stat_pred` | `s/(icmpEq (iand mode 61440) 16384)/(icmpEq (iand mode 61440) 0)/` | nonempty | stat_api exit 1 |
| `stat_cap` | `s/(if (icmpGt len 4095)/(if (icmpGt len 4094)/` | nonempty | stat_api exit 1 |

### M6c: fixed point, source/seed identity, library policy, byte-check fault

- `cmp -s talma_m6/src/compiler.talma talma_m5/src/compiler.talma` exit 0;
  `cmp -s talma_m6/frozen.clif talma_m5/frozen.clif` exit 0; gate (5)
  `clif_A == clif_B`; gate (8) `clif_B == clif_C`; 24c/24d/24e byte identity
  pass; frozen equals converged `clif_B`; size 1104842; sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`; own
  CLIF zero prelude; compiler source no top-level use/export; frozen
  self-reproduction `B < talma_m6/src/compiler.talma` byte-identical. M3c,
  M4e, and M5c historical checks passed unchanged.
- Byte-check fault: scratch frozen `%main` -> `%maiN` and scratch source
  `(defn main ` -> `(defn main!` both matched nonempty; `cmp -s` detected
  both.
- `std/stat` policy check passed: export names exactly `Stat statPath
  lstatPath statIsDir statIsReg statIsLink`, one export form; exactly one
  `(data Stat (MkStat (status i64) (size i64) (mode i64) (blocks i64)))`
  under whitespace normalization, no other data/externData; no top-level
  `use`; no `std/bytes`; externs exactly `malloc`, `stat`, `lstat`; exactly
  two bytes declarations `statPathScratch` length 4096 and `statStructScratch`
  length 144; only export/extern/bytes/data/defn top-level forms; compiler
  source no top-level use/export.
- Policy fault: scratch `stat.talma` with one dot removed from
  `statPathScratch` via `sed 's/^(bytes statPathScratch "\./(bytes
  statPathScratch "/'` matched nonempty; policy checker returned nonzero
  (caught 4095 length).
- Inherited M4e sys/io and M5c env policy checks passed; model corpus
  `(s1-model)` passed with six cases and three rule-drops caught.
- Drop-walker constraint reproduced with the m5 compiler on a minimal tail
  let body:
  `(use "std/stat") (extern "exit" ((code i32)) noreturn) (bytes p
  "file.txt") (defn main () i32 (let s (statPath (addrOf p) 8) (exit 0)))`
  produced `MFL 1 0 1` (exit 0) in a workspace containing `file.txt`; the
  non-tail let-value helper pattern yields flat counts (`MFL 30 30 0` and
  `MFL 2 2 0`). No compiler or drop-walker edit was made.

## Asymptotic analysis and instruments (as built)

| feature/pass | derived time | derived space | falsifier |
|---|---|---|---|
| `statPath`/`lstatPath` | O(len) validate/NUL scan/copy + one libc `stat`/`lstat` syscall whose libc/kernel cost is not measured/separated | static 4096 path scratch + 144 struct scratch + one `Stat` cell per call; no other allocation | work beyond path bytes; OOB scratch; more than one cell allocation per call; leak/live cells after drop; wrong fields/units; partial side effect on structural invalid |
| `statIsDir`/`statIsReg`/`statIsLink` | O(1) | O(1), no allocation | libc call, allocation, wrong mask/constant |
| `Stat` drop | O(1) ordinary ADT drop of one cell | one cell reclaimed; no leak | `MFL` live nonzero or valgrind definite leak |

No performance claim and no `talma_m6/RESULTS.md`. Instruments limits: heap
interposer reports `MALLOC/FREE/LIVE` only (required 30 30 0 and 2 2 0);
valgrind memcheck clean when installed but cannot see RC imbalance details;
C ABI probe checks layout/constants and mismatch failure; no fd/handle
interposer owed because `stat`/`lstat` create no file descriptors/handles;
heap interposer/valgrind do not measure time or syscall latency. Host:
`Linux 7.3.8-378.current x86_64`, glibc `ldd (Solus) 2.44`, uid 1000,
umask 0022, workspace `/tmp/.../m6_work` tmpfs, `large.bin` st_size 1048576
st_blocks 2048 st_blksize 4096.

## Deviations from the charter

No API, assertion, or compiler deviations. Implementation choices and
conditions recorded: `statPathGo` shared follow-flag helper; `stat_api`
helpers each bind `Stat` in a non-tail let-value scope (N = 30) and
`stat_perm` N = 2; empty path calls libc with empty C string per contract;
len 4095 accepted goes to libc and changes errno (host ENAMETOOLONG) while
structural invalid paths leave errno unchanged; `stat_cap` fault uses that
observation; `stat_error_status` mutates the libc-failure return line; ABI
probe mismatch arm called with expected size 143; root hosts skip permission
run/interposer/valgrind with explicit info; filesystem `st_blocks` range
2048..3000 is a host condition; no `/dev/full`/fd interposer for stat.

## Tracked findings

All m5 tracked findings are carried; dynamic current-tier path references
are updated to m6 to stay accurate (no prior-tier files edited):

- `assembler/README.md:11,33`: stale `talma_tier0`/Dart claims.
- `BASELINE.md:35,49`: large-live-set ratios / baseline row discrepancies.
- `talma_tier23/BENCHMARK_MATRIX.md:36,43`: churn prose "faster than Rust" vs
  table Talma 3.12s / Rust 2.36s (T/Rust 1.3×).
- `talma_strings/ARC-CLOSURE.md:16,76`: line 16 says `talma_s4` PR #12 is
  open/merge pending though merged at `0f1a54a`; line 76 has the typo
  "Predictors 0/1" for "Predicates".
- `docs/PERFORMANCE_DISCIPLINE.md:132-133`: P1b gate wall-clock wording
  remains at line 133 (line 132 current-gate path updated to m6; line 133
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
  m1/m2/m3/m4/m5/m6; owner next lexer/literal tier).
- F1 `errNonAscii` unreachable: `talma_m2/src/compiler.talma:212,1357`
  (carried in m3/m4/m5/m6 copy; owner next lexer/literal tier).
- m1-scoped limitations carried: path-string identity/root basename
  (`talma_m1/PROPOSAL.md:114`, `talma_m1/FREEZE_READINESS.md:298`);
  `externData` outside loader rules (`talma_m1/PROPOSAL.md:156-160`);
  post-loader diagnostics line/column only (`talma_m1/PROPOSAL.md:324`).
- ARC-PROPOSAL PR #13 low notes: (1) §5.1 says `i64`/`String`/`ptr` cross-use
  is unrelied while §11 says `i64`/`String`/`StringView`; (2) §5.1 lists
  `argc` among libc extern widths though `argc` is the formal entry parameter;
  (3) `dirNextInto` invalid-handle rule names `-1`/`0` without stating whether
  all non-positive values return `-4`.
- m2 review low notes: (1) inherited `M1i` step name checks the current frozen
  seed (in the m6 copied gate the M1i seed path points to
  `talma_m6/frozen.clif`; m5 gate pointed to m5); (2) `M2b` before-failing
  with empty `-I` demonstrates absent `std/args.talma` rather than a parent
  compiler limitation (also gate adaptation section); (3) `argCount(-n) = -2`
  shares the invalid-argument sentinel.
- m3 finding carried: inherited m2 compiler segfault in `emitFnDecls`/
  `fnEntrySig` (`talma_m2/src/compiler.talma:7895`) on user tuple/
  destructuring without `extern "malloc"`. Minimal reproducer:
  `(extern "exit" ((code i32)) noreturn) (defn f ((x i64)) i64 (let (a b)
  (tuple x 2) (iadd a b))) (defn main () i32 0)` -> exit 139 without malloc
  extern; compiles with `(extern "malloc" ((size i64)) ptr)`. Owner compiler/
  tuple lowering tier; m3/m4/m5/m6 libraries avoid tuple and make no compiler
  edit.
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
- New m6 design constraints/conditions: `std/stat` needs two private
  single-threaded scratch buffers (`statPathScratch` 4096 and
  `statStructScratch` 144); one `Stat` cell allocation per call including
  errors; fixture `Stat` bindings use non-tail let-value scopes for
  drop-flat behavior, and a tail let body can leak (`MFL 1 0 1`) under the
  inherited compiler (minimal reproducer above); ABI layout/constant host
  condition; permission-dir root skip; filesystem `st_blocks` range host
  condition (measured 2048 on tmpfs); `st_size`/`st_mode`/`st_blocks`
  offset/mask/unit mapping fixed to Linux x86_64 glibc; no new
  compiler/library defect was discovered in m6.

## Remaining arc scope after m6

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
  derived O(entries) with one syscall per next; no performance claim; `bdu`
  baseline deferred.
- **`talma_m8` (`talma_build.sh`)**: POSIX shell root build driver integrating
  the compiler file/module CLI, assembler, and `cc`; before-failing parent
  lacks `talma_build.sh`; positive multi-module build/run using stdlib modules
  with `-I` and default stdlib path; missing module, syntax, undefined, and
  linker failures return nonzero and clean temp files; fault arm drops `-I` or
  ignores status; README/BENCHMARKS update; no new runtime measurement;
  integration acceptance. After m8 the item 2 arc closes; items 3-6 and phase
  2 tools remain outside this arc.
