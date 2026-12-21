# talma_m5 freeze-readiness: `std/env`

Built, self-hosting, gates green from the `talma_m4` seed, with all inherited
gates and the model corpus green. This is the as-built record for
`talma_m5/PROPOSAL.md` and the m5 row of `talma_stdlib/ARC-PROPOSAL.md` §7.

- Source: `talma_m5/src/compiler.talma`, 12153 lines, byte-identical to
  `talma_m4/src/compiler.talma`, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- Parent seed: `talma_m4/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Frozen seed: `talma_m5/frozen.clif`, 1104842 bytes, byte-identical to
  `talma_m4/frozen.clif`, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Gate command: `bash talma_m5/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`.
- Library: `talma_stdlib/lib/std/env.talma` (72 lines, sha256
  `3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b`);
  exports `envGet` (`:34`) and `envGetInto` (`:47`); extern `getenv` (`:3`);
  one 4096-byte `envNameScratch` (`:5`); helpers `envByteAt :7`,
  `envHasNul :10`, `envCopyName :17`, `envScanValLen :23`, `envCopyVal :28`.
- Fixture: exactly `talma_m5/test/env_api.talma` (164 lines). No additional
  fixtures, no `RESULTS.md`, no performance claim.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd --version` =
  `ldd (Solus) 2.44` (glibc); `id -u` = `1000` (non-root); `umask` = `0022`.

## What landed

- **`std/env`** (`env.talma`): exports exactly `envGet envGetInto` at `:1`;
  only `(extern "getenv" ((name ptr)) ptr)` at `:3`; no other extern, no
  top-level `use`, no `std/bytes` import, no `data`/`externData`/`malloc`/
  `free`, no tuple/lambda/allocation; exactly one `(bytes envNameScratch
  "...")` at `:5` with payload 4096 ASCII bytes; helpers tail-recursive and
  byte reads masked with `255`.
- **`envGet`** (`:34`): validation order null/nonpositive name -> 0, embedded
  NUL scan -> 0, `nameLen > 4095` -> 0, copy name to scratch, NUL terminate,
  call libc `getenv`, return the libc pointer (nonnull including set-empty;
  0 unset). No libc call on invalid names.
- **`envGetInto`** (`:47`): validation order `name == 0`, `nameLen < 0`,
  `out == 0`, `cap < 0` -> -2; empty name -> -2; embedded NUL -> -2 (before
  capacity); `nameLen > 4095` -> -3; copy name and call `getenv`; unset -> -1
  with no write; set-empty -> 0 with no write; scan value to NUL for `vlen`;
  `vlen > cap` -> -3 with no write; copy raw bytes with no trailing NUL and
  return `vlen`. `cap == vlen` succeeds; `cap == vlen - 1` -> -3; `out` must
  be nonnull even for cap 0 or set-empty.
- **Compiler unchanged:** source and frozen seed byte-identical to m4; no
  builtin, type, cell, prelude, drop, loader, or emitter change; fixed point
  identical to m4. Existing stdlib modules, `ARC-PROPOSAL.md`, prior tiers,
  model corpus, benchmarks, assembler, tools, and `STATE.md` unchanged.

## Baseline verification and auditor probe

Baseline `main` at `41e575685872b60b56fdfa4fa263bab1190feee3`, clean tree;
m4 frozen 1104842 / `390b27a0...`; m4 source sha `f0b7c6ac...`;
`.github/workflows/ci.yml:17` ran `bash talma_m4/check-step.sh`;
`talma_stdlib/lib/std/` had `args.talma`, `bytes.talma`, `io.talma`,
`path.talma`, `sys.talma`; `talma_m5`, `env.talma` absent. Baseline m4 gate
was reported green at the same tree: exit 0, `all checks passed (.clif size:
1104842 bytes)`.

Charter baseline probe (auditor-reported): a temporary `std/env`-style module
with `(extern "getenv" ((name ptr)) ptr)` compiled under the m4 seed with
`-I`, linked, and ran under `env -i M5TEST=hello M5EMPTY=`, returning a
nonnull pointer and length 5 for `hello` and a nonnull pointer to a zero byte
for set-empty; probe removed.

## Clean-environment helper and variables

Gate creates `$SCRATCH/m5_env.sh` (exact body):

```sh
#!/bin/sh
mode=$1; shift
NU=$(printf '\377\200A')
LONG=$(printf '%*s' 2048 '' | tr ' ' x)
case "$mode" in
  plain)
    exec env -i \
      TALMA_M5_VAL=value \
      TALMA_M5_EMPTY= \
      TALMA_M5_LONG="$LONG" \
      TALMA_M5_NU="$NU" \
      "$@"
    ;;
  preload)
    preload=$1; shift
    exec env -i \
      LD_PRELOAD="$preload" \
      TALMA_M5_VAL=value \
      TALMA_M5_EMPTY= \
      TALMA_M5_LONG="$LONG" \
      TALMA_M5_NU="$NU" \
      "$@"
    ;;
  valgrind)
    vg=$1; log=$2; shift 2
    exec env -i \
      TALMA_M5_VAL=value \
      TALMA_M5_EMPTY= \
      TALMA_M5_LONG="$LONG" \
      TALMA_M5_NU="$NU" \
      "$vg" --leak-check=full --error-exitcode=99 --log-file="$log" "$@"
    ;;
  *)
    exit 125
    ;;
esac
```

`timeout` receives only ASCII helper arguments; `NU` bytes `{0xFF, 0x80, 0x41}`
and the 2048 `x` bytes are constructed inside the helper. Gate verifies with
`sh "$SCRATCH/m5_env.sh" plain "$(command -v env)"`: measured dump contains
exactly the four variables `TALMA_M5_VAL=value`, `TALMA_M5_EMPTY=` (empty),
`TALMA_M5_LONG` 2048 bytes all `x`, `TALMA_M5_NU` bytes `255,128,65`;
`TALMA_M5_UNSET` absent. Gate info: `(M5a) env -i verified: only
TALMA_M5_VAL/EMPTY/LONG/NU (value, empty, 2048 x, ff8041)`. Fixed names and
actual lengths (including scratch NUL in parentheses): `TALMA_M5_VAL` 12
(13), `TALMA_M5_EMPTY` 14 (15), `TALMA_M5_LONG` 13 (14), `TALMA_M5_NU` 11
(12), `TALMA_M5_UNSET` 14 (15). The charter example phrase said lengths
14/16; the mandated names have lengths 11-14, recorded here as measured.

## Inherited adaptations and diff summary

`talma_m5/check-step.sh` (4410 lines) copies `talma_m4/check-step.sh` (4147
lines) with only these adaptations:

1. Header `SRC` -> `talma_m5/src/compiler.talma`; `PARENT_FROZEN` ->
   `talma_m4/frozen.clif`; echo/chain labels P (m4), A (m5), B (m5); step-1
   assembler/cc fail labels m4; gate (5) info m5; final size behavior
   unchanged.
2. Existing ancestor builds unchanged: `w6_P0` from `talma_s3/frozen.clif`;
   `s4gp` from `talma_s4/frozen.clif`; `m1gp` from `talma_m1/frozen.clif`.
   No new ancestor compiler.
3. `M1i` frozen-seed comparisons and `M2c` seed comparisons/self-reproduction
   point to `talma_m5/frozen.clif`; inherited M3c (m3 vs m2) and M4e (m4 vs
   m3) historical checks left unchanged and true because m5 source/seed equal
   m4.
4. Tier labels/comments in M2a/M2b/M3a/M3b/M4a-M4d naming parent m3/child m4
   updated to P=m4/B=m5; m1/s4/s3 grandparent wording left accurate; M3c/M4e
   historical checks left unchanged. No assertion, condition, sed, cap,
   timeout, fixture path, threshold, or model-corpus call changed.
5. Appended M5a-M5c before final size line.

`diff -u talma_m4/check-step.sh talma_m5/check-step.sh`: +332/-69 lines
(4410 lines vs 4147; header/seed/label changes plus appended M5 block).

## Gate evidence

Command `bash talma_m5/check-step.sh` exits 0 with final line `all checks
passed (.clif size: 1104842 bytes)`. Inherited gates (model corpus, s1 G1-G10,
s2 V1-V14, s3-model, U1-U13, W1-W9, bootstrap/fixed-point, M1a-M1k, M2a-M2c,
M3a-M3c, M4a-M4e) all pass.

### M5a: positive matrix, P/B identity, before-failing, instruments

- `env_api` compiled/linked with P=m4 and B=m5 under `-I talma_stdlib/lib`;
  P/B emitted CLIF byte-identical (`cmp -s`; manual measure: 45941 bytes each,
  sha256 `9e8fa6e4d2fee3ebf2866a7fdd4891717ac8966b063409b1be2c96b7fe63a528`).
  Both P and B binaries run under the helper environment exit 0.
- Inherited m4 fixtures P/B emit identity checked by `m4_build_pair` in gate;
  manual P/B compile comparison also matched for all six: `sys_constants`,
  `io_streams`, `io_files`, `io_write_modes`, `io_fdloop`, `io_perm`.
- Empty `-I` before-failing (manual commands with empty dir
  `/tmp/m5ev/emptyI`; gate uses its scratch empty dir):
  - P (m4) exit 1:
    `tier11: talma_m5/test/env_api.talma:1:1: module not found: module search: std/env searched: talma_m5/test/ /tmp/m5ev/emptyI`
  - B (m5) exit 1:
    `tier11: talma_m5/test/env_api.talma:1:1: module not found: module search: std/env searched: talma_m5/test/ /tmp/m5ev/emptyI`
  This demonstrates the absent `std/env.talma` under empty `-I`, not a parent
  compiler limitation: parent m4 supports `getenv` externs and modules and
  compiles the same fixture with `-I talma_stdlib/lib` with byte-identical CLIF.
- Heap interposer under helper (`s1mc.so`, mode `preload`): `env_api MFL:
  MFL 0 0 0`; gate requires exact line `MFL 0 0 0` (`MALLOC == FREE == LIVE ==
  0`).
- Valgrind `valgrind-3.25.0` (command via helper: `env -i ... valgrind
  --leak-check=full --error-exitcode=99 --log-file=<log> <env_api>` under
  `timeout 10` and `ulimit -v 4000000`): exit 0, log `ERROR SUMMARY: 0 errors
  from 0 contexts (suppressed: 0 from 0)`, no `Invalid read/write`, no
  `definitely lost: [1-9]`. Gate info: `valgrind valgrind-3.25.0 clean on
  env_api`.
- `envGet` pointer/byte observations in fixture under clean env: `VAL` pointer
  nonnull, immediate reads bytes `118,97,108,117,101` (`value`) and `0` at
  index 5; `EMPTY` pointer nonnull with first byte `0`; `UNSET` returns `0`;
  `LONG` pointer nonnull, all 2048 content bytes `120` (`x`), byte at index
  2048 is `0`; `NU` pointer nonnull bytes `255,128,65,0`. `envGet` returns
  the libc `getenv` pointer (`env.talma:45`), not scratch; pointer lifetime is
  tied to the libc environment, and m5 provides no environment mutation.
- `envGetInto`: unset returns `-1` with sentinel unchanged (cap 0 and 8);
  empty returns `0` with sentinel unchanged (cap 0 and 8), null out `-2`;
  `VAL` cap 5 and 8 returns 5, bytes exact, `out[5]` and tail sentinel
  unchanged; cap 4/0 returns `-3`, sentinel unchanged; cap -1/out null `-2`;
  `LONG` cap 2048 returns 2048 all `x`, sentinel at 2048 unchanged, cap 2047
  `-3`, cap -1/out null `-2`; `NU` cap 3 returns 3 bytes `255,128,65`, tail
  sentinel unchanged, cap 2/0 `-3`; name validation null/negative/empty/NUL/
  NUL-len-4096 `-2`, len 4096 no NUL `envGet 0`/`envGetInto -3`, len 4095 no
  NUL `envGet 0`/`envGetInto -1`; invalid/unset with out null or cap<0 `-2`.
  Output buffer 2100 sentinel bytes resets to `0x5A` before every case; long
  value cap-2047 mutation cannot write out of fixture bounds.

### M5b: match-nonempty faults

Each fault copies all `std/*.talma` to scratch, mutates only `env.talma`,
verifies `cmp -s` differs nonempty, compiles `env_api` with B and `-I
<scratch lib>`, and runs under the clean-env helper with `timeout 10` and
`ulimit -v 4000000`. All eight mutations compiled and `env_api` exited 1
(mismatch), with gate info `env_api exit 1 under mutation`:

| fault | exact sed expression | matched | observed |
|---|---|---|---|
| `env_unset` | `/if (icmpEq v 0)/{n;s/-1/0/;}` | nonempty | env_api exit 1 |
| `env_empty` | `/if (icmpEq vlen 0)/{n;s/0/-1/;}` | nonempty | env_api exit 1 |
| `env_cap` | `s/(if (icmpGt vlen cap)/(if (icmpGe vlen cap)/` | nonempty | env_api exit 1 |
| `env_name_nul` | `s/(if (icmpEq (envHasNul name nameLen 0) 1)/(if 0/` | nonempty | env_api exit 1 |
| `env_name_cap` | `/if (icmpGt nameLen 4095)/{n;s/-3/-2/;}` | nonempty | env_api exit 1 |
| `env_copy` | `/defn envCopyVal/,/defn envGet / s/(storeI8 (envByteAt src i) (iadd dst i))/(storeI8 0 (iadd dst i))/` | nonempty | env_api exit 1 |
| `env_thin` | `/defn envGet /,/defn envGetInto/ s/(getenv (addrOf envNameScratch))/0/` | nonempty | env_api exit 1 |
| `env_validate` | `/if (icmpEq out 0)/{n;s/-2/-1/;}` | nonempty | env_api exit 1 |

### M5c: fixed point, source/seed identity, library policy, byte-check fault

- `cmp -s talma_m5/src/compiler.talma talma_m4/src/compiler.talma` exit 0;
  `cmp -s talma_m5/frozen.clif talma_m4/frozen.clif` exit 0; gate (5)
  `clif_A == clif_B`; gate (8) `clif_B == clif_C`; 24c/24d/24e byte identity
  comparisons pass; frozen equals converged `clif_B`; size 1104842; sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`; own
  CLIF zero prelude; compiler source no top-level `use`/`export`; frozen
  self-reproduction `B < talma_m5/src/compiler.talma` byte-identical. M3c/M4e
  historical checks passed unchanged.
- Byte-check fault: scratch frozen copy with `%main` -> `%maiN` and scratch
  source copy with `(defn main ` -> `(defn main!` both matched nonempty;
  `cmp -s` against real files detected both changes.
- Library policy check passed: export names exactly `envGet envGetInto`, one
  `(export ...)` form; no top-level `(use` in `std/env`; no `std/bytes`
  import; exact extern `getenv`; no `(data`/`(externData`/`(malloc`/`(free`
  declarations; exactly one `(bytes ...)` declaration named `envNameScratch`
  with payload length 4096; compiler source no top-level `use`/`export`.
- Policy fault: scratch `env.talma` with one dot removed from `envNameScratch`
  via `sed 's/^(bytes envNameScratch "\./(bytes envNameScratch "/'` matched
  nonempty; policy checker returned nonzero (caught 4095 length).
- Inherited M4e sys/io library policy check passed; model corpus
  `(s1-model)` passed with six cases and three rule-drops caught.

## Asymptotic analysis and instruments (as built)

| feature/pass | derived time | derived space | falsifier |
|---|---|---|---|
| `envGet` | O(nameLen) validate/scan/copy + one libc `getenv` call whose internal search cost is inside libc and not measured/separated | O(1) extra plus single 4096 static scratch; no heap | work beyond name bytes; hidden allocation; OOB scratch; libc call on invalid name |
| `envGetInto` (invalid/unset) | O(nameLen) validation/copy; one libc call only for valid names | O(1) extra plus static scratch | libc call on invalid name; partial write; hidden allocation |
| `envGetInto` (set value) | O(nameLen) name work + O(value bytes) scan to NUL + O(vlen) copy; one libc `getenv` | O(1) extra plus static scratch; no heap | repeated scans beyond copy; OOB scratch; partial write on -3 |

No performance claim and no `talma_m5/RESULTS.md`. Instruments limits: heap
interposer reports `MALLOC/FREE/LIVE` only (required `MFL 0 0 0`); valgrind
memcheck clean when installed but cannot see RC imbalance; no fd/handle
interposer is owed because `std/env` has no I/O, file descriptors, or handles;
heap interposer/valgrind do not measure time or libc `getenv` search cost.
Host constants: no libc constants copied into m5; host conditions measured:
`Linux 7.3.8-378.current x86_64`, glibc `ldd (Solus) 2.44`, uid 1000
(non-root), umask 0022.

## Deviations from the charter

No API, assertion, or compiler deviations. Deviations/conditions recorded:
mandated variable names have lengths 11-14, not 14/16; empty name is invalid
in m5 (`envGet 0`, `envGetInto -2`); pointer returned by `envGet` is owned by
the libc environment and valid until environment mutation/process exit; the
single static name scratch assumes single-threaded use; `out` aliasing `name`
is not relied on; no `std/bytes` import. Optional host conditions: none for
m5 beyond valgrind skip when absent.

## Tracked findings

All m4 tracked findings are carried; two dynamic current-tier path references
are updated to m5 to stay accurate (no prior-tier files edited):

- `assembler/README.md:11,33`: stale `talma_tier0`/Dart claims.
- `BASELINE.md:35,49`: large-live-set ratios / baseline row discrepancies.
- `talma_tier23/BENCHMARK_MATRIX.md:36,43`: churn prose "faster than Rust" vs
  table Talma 3.12s / Rust 2.36s (T/Rust 1.3×).
- `talma_strings/ARC-CLOSURE.md:16,76`: line 16 says `talma_s4` PR #12 is
  open/merge pending though merged at `0f1a54a`; line 76 has the typo
  "Predictors 0/1" for "Predicates".
- `docs/PERFORMANCE_DISCIPLINE.md:132-133`: P1b gate wall-clock wording
  remains at line 133 (line 132 current-gate path updated to m5; line 133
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
  m1/m2/m3/m4/m5; owner next lexer/literal tier).
- F1 `errNonAscii` unreachable: `talma_m2/src/compiler.talma:212,1357`
  (carried in m3/m4/m5 copy; owner next lexer/literal tier).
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
  seed (in the m5 copied gate the M1i seed path points to
  `talma_m5/frozen.clif`; m4 gate pointed to m4); (2) `M2b` before-failing
  with empty `-I` demonstrates absent `std/args.talma` rather than a parent
  compiler limitation (also gate adaptation section); (3) `argCount(-n) = -2`
  shares the invalid-argument sentinel.
- m3 finding carried: inherited m2 compiler segfault in `emitFnDecls`/
  `fnEntrySig` (`talma_m2/src/compiler.talma:7895`) on user tuple/
  destructuring without `extern "malloc"`. Minimal reproducer:
  `(extern "exit" ((code i32)) noreturn) (defn f ((x i64)) i64 (let (a b)
  (tuple x 2) (iadd a b))) (defn main () i32 0)` -> exit 139 without malloc
  extern; compiles with `(extern "malloc" ((size i64)) ptr)`. Owner compiler/
  tuple lowering tier; m3/m4/m5 libraries avoid tuple and make no compiler
  edit.
- m4 design constraints/conditions carried: `closeFd` does not retry EINTR;
  an interrupted close leaves fd state unspecified and the caller must not
  reuse it; `ioPathScratch` is a single-threaded 4096-byte static buffer; root
  hosts skip `io_perm` with explicit info; optional `/dev/full` arm not
  separately exercised. No new compiler/library defect was discovered in m4.
- New m5 design constraints/conditions: empty name is invalid in m5
  (`envGet 0`, `envGetInto -2`); `envGet` returns a libc-owned pointer valid
  until environment mutation or process exit; `envGetInto` copies to caller
  buffer with no trailing NUL and no partial write on `-3`; `envNameScratch`
  is a single-threaded 4096-byte static buffer; arbitrary non-NUL non-UTF-8
  value bytes are preserved; `out` aliasing `name` is not relied on; mandated
  variable name lengths are 11-14. No new compiler/library defect was
  discovered in m5.

## Remaining arc scope after m5

Item 2 still owes m6-m8:

- **`talma_m6` (`std/stat`)**: `statPath`/`lstatPath`; `Stat` ADT fields
  `status`, `size`, `mode`, `blocks` mapped from Linux x86_64 glibc `struct
  stat` (status 0 copies `st_size` at offset 48, `st_mode` at 24 masked to 32
  bits, raw `st_blocks` at 64 in 512-byte units; status `-1` on error with
  other fields 0); `statIsDir`/`statIsReg`/`statIsLink`; symlink `stat` vs
  `lstat`; one static 144-byte scratch and one `Stat` cell allocation per call
  (`extern "malloc"` required by F3); ABI layout/constant probe failing
  explicitly on mismatch; before-failing/fault arms; valgrind/heap drop-flat
  evidence; derived O(1) syscall plus one Stat cell; no performance claim;
  `bdu` baseline deferred.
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
