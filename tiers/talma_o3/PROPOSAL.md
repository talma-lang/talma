# talma_o3 proposal: portable filesystem modules over std/os

As-built record for the third tier of the OS/platform abstraction arc
(`talma_platform/ARC-PROPOSAL.md` §3.1, §3.4, §3.5, §3.6, §3.7, §4, §5).
Baseline: `main` at `6956d42ef0f16cc2673daeeeb563d265f95d043a`, working tree
clean. Parent seed: `talma_o2/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, compiler decision, and library roots

`talma_o3` is a library-only tier adding the portable modules
`talma_platform/lib/std/plat/stat.talma` and
`talma_platform/lib/std/plat/dir.talma` over the `std/os` boundary, plus the
`talma_o3` tier directory with byte-identical copies of the o2 compiler source
and frozen seed, the gate `talma_o3/check-step.sh`, fixtures in
`talma_o3/test/`, and this record plus `FREEZE_READINESS.md`.

**Compiler decision.** The o2 seed compiles both modules with the existing
surface: `(use "std/os")`, exported and private `defn` forms, `ptr` types in
function signatures only, `let` chains, `loadI8`/`storeI8`, `data Stat` in
`stat.talma`, and i64/ptr boundary calls. `stat.talma` compiles standalone
with the imported `std/os` `malloc` extern, satisfying F3 without a
module-local extern. Falsifier: any required diff to
`talma_o3/src/compiler.talma`, any new prelude name in a standalone module
clif, a standalone compile failure, or a missing `malloc` declaration in the
standalone stat clif. None occurred; O3a measures standalone compiles and O3d
measures compiler identity.

**Library roots and `-I` contract.** `std/os` resolves from the target root
`talma_platform/lib/targets/linux-glibc-x86_64/`; `std/plat/stat` and
`std/plat/dir` resolve from `talma_platform/lib/`. The settled direct roots
order is:

```
-I talma_platform/lib/targets/linux-glibc-x86_64 -I talma_platform/lib -I talma_collections/lib -I talma_stdlib/lib
```

The old direct-compiler contract `-I talma_collections/lib -I talma_stdlib/lib`
and the driver contract `talma_build.sh <root> -I talma_collections/lib` are
unchanged. The old eight-file `talma_stdlib/lib/std/` root and the ten-file
`talma_collections/lib/std/` root remain byte-identical. The new root
`talma_platform/lib/` now contains the three o1 target-root files plus the four
portable modules `io.talma`, `env.talma`, `stat.talma`, and `dir.talma`.
Programs that use only the old modules still resolve them from the old roots;
old-side equivalence fixtures compile with only the old roots.

**Scope as built.** Created the two portable modules, `talma_o3/` (`src/`,
`frozen.clif`, `check-step.sh`, `test/`, this file, `FREEZE_READINESS.md`),
and updated `.github/workflows/ci.yml`, `docs/PERFORMANCE_DISCIPLINE.md`,
`README.md`, and `BENCHMARKS.md`. Unchanged: `talma_o3/src/compiler.talma`
and `talma_o3/frozen.clif` in content (byte-identical to o2), the assembler,
`talma_build.sh`, `std/os` and target-root files, `std/plat/{io,env}`, old
stdlib, collection modules, `talma_c1`-`talma_c7`, `talma_o1`, `talma_o2`,
`docs/TOOL_LANGUAGE_PLAN.md`, `talma_platform/ARC-PROPOSAL.md`,
`docs/AUDITOR_HANDOVER.md`, `RESULTS.md`, `STATE.md`, benchmark fixtures, and
Fungal files. No `std/plat/fallible` (o4), second target or CLI `--target`
(o5), or CI matrix/closure record (o6) is added.

---

## 2. Baseline

Measured on clean `main` at `6956d42e` before changes:

- `git rev-parse HEAD` = `6956d42ef0f16cc2673daeeeb563d265f95d043a`;
  `git status --short` was empty; `talma_o3/`,
  `talma_platform/lib/std/plat/stat.talma`, and
  `talma_platform/lib/std/plat/dir.talma` were absent.
- `talma_o2/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_o2/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Target-root hashes: `target-id`
  `b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5`,
  `std/os.talma`
  `6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3`,
  `probe/target_abi.c`
  `d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6`.
- Portable module hashes: `io.talma`
  `ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6`,
  `env.talma`
  `fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7`.
- Old stdlib hashes measured equal to the o2 baseline: `args.talma`
  `fb625fb9...`, `bytes.talma` `23240caa...`, `dir.talma` `0a4ff380...`,
  `env.talma` `3712355a...`, `io.talma` `fff1138a...`, `path.talma`
  `8a242a37...`, `stat.talma` `8d5f4d14...`, `sys.talma` `1f231c90...`.
- Collection hashes measured equal to the o2 baseline: `array.talma`
  `9c1d140d...`, `buffer.talma` `6957ae3f...`, `compare.talma`
  `98647fbc...`, `error.talma` `195f8cae...`, `fallible.talma`
  `52addbe1...`, `map.talma` `e811ea2c...`, `option.talma` `69e38f58...`,
  `result.talma` `35dd3b44...`, `set.talma` `d55677f5...`, `sort.talma`
  `f6f0f826...`. Full hashes are rechecked in O3a and O3d.
- Host: `Linux 7.3.8-378.current x86_64`; `ldd (Solus) 2.44`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1`; `python3 3.14.11`;
  `valgrind-3.28.1`; `id -u` = 1000. A compiled copy of
  `probe/target_abi.c` printed `osStatSize=144`,
  `osStatOffDev=0`, `osStatOffIno=8`, `osStatOffMode=24`,
  `osStatOffSize=48`, `osStatOffBlksize=56`, `osStatOffBlocks=64`,
  `osDirentSize=280`, `osDirentOffType=18`, `osDirentOffName=19`,
  `osSIfmt=61440`, `osSIfdir=16384`, `osSIfreg=32768`, `osSIfsym=40960`,
  `osDtUnknown=0`, `osDtDir=4`, `osDtReg=8`, `osDtLnk=10`, `osPathMax=4096`,
  and `host=linux-glibc-x86_64`.

---

## 3. Module contracts

### 3.1 `talma_platform/lib/std/plat/stat.talma`

**Shape.** 50 lines, 1570 bytes, sha256
`8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52`.

- Exactly one export form:
  `(export Stat statPath lstatPath statIsDir statIsReg statIsLink)`.
- Exactly one `use` form: `(use "std/os")`.
- Zero `extern` and `bytes` forms. Exactly one `data` form:
  `(data Stat (MkStat (status i64) (size i64) (mode i64) (blocks i64)))`,
  with constructor `mkStat`, pattern `MkStat`, and synthesized drop walker.
- Zero `Option`/`Result`/`Error` mentions.
- Exact defn set (8): `statPath`, `lstatPath`, `statIsDir`, `statIsReg`,
  `statIsLink`, `statPathGo`, `statHasNul`, `statByteAt`. No other helpers.
- No platform identifier (`linux`, `glibc`, `x86_64`, `aarch64`, `musl`), no
  hardcoded platform numbers (no errno literals, no `4095`/`4096`/`144`/`280`,
  no stat offsets, no `S_IF*` masks). Numeric literals are the byte mask
  `255`, the follow selector `0`/`1`, and the error status `-1` with zero
  fields.
- `ptr` appears only in `defn` signature lines.
- Boundary names used: `osStatCall`, `osStatReadSize`, `osStatReadMode`,
  `osStatReadBlocks`, `osSIfmt`, `osSIfdir`, `osSIfreg`, `osSIfsym`,
  `osPathMax`, `osCopyScratch`. The module does not mention `osLastError`,
  `osErrno*`, `osDt*`, `osMalloc`, `osFree`, or `osMemcpy`.

**Semantics.** Derived from the module body and matching old `std/stat` on the
baseline target:

- `statByteAt p i` loads one byte masked with `255`.
- `statHasNul p n i` returns `1` when any of the first `n` bytes is NUL,
  else `0`.
- `statPathGo path len follow`: precheck order is `path == 0` -> error Stat,
  `len < 0` -> error Stat, NUL in the first `len` bytes -> error Stat,
  `len >= osPathMax` -> error Stat, `osCopyScratch path len == 0` -> error
  Stat. Then `osStatCall sp follow`; `0` -> error Stat; otherwise
  `MkStat 0 (osStatReadSize p) (osStatReadMode p) (osStatReadBlocks p)`.
  Every error result is `(mkStat -1 0 0 0)`. The order makes embedded NUL with
  `len >= osPathMax` return an error Stat before the capacity check; `len ==
  4095` reaches `osCopyScratch` and libc, and `len == 4096` returns an error
  Stat.
- `statPath path len` calls `statPathGo path len 1` (`stat`, follow).
  `lstatPath path len` calls `statPathGo path len 0` (`lstat`, no follow).
- `statIsDir/statIsReg/statIsLink mode` compare
  `(iand mode (osSIfmt))` with `osSIfdir`, `osSIfreg`, and `osSIfsym`.
- One `Stat` cell is allocated per call on both success and error paths,
  matching old `std/stat`. The module itself declares no libc `malloc`; the
  data constructor allocation uses the `malloc` extern supplied by the
  imported `std/os` (F3 deduplication).
- **No errno read** (new record): old `std/stat` returned only the conflated
  status `0` or `-1` with zero fields. Although the arc module table lists
  `osLastError` for `std/plat/stat`, the settled module semantics expose no
  errno value, so `stat.talma` does not read errno. The gate rejects any
  `osLastError`/`osErrno*` mention in the module.

**F3 evidence.** Measured standalone compile with the o2 seed and the settled
roots produced a 27178-byte clif with the base prelude
(`talmaDecRc`, `talmaDropClosure`, `talmaFree`, `talmaIncRc`, `talmaPoison`,
`talmaRcDebug`, `talmaRcGuard`, `talmaRcMax`) plus the `Stat` drop walker; the
clif contains `;@externfunc malloc (i64) -> i64`, `%malloc` call sites, and
the data symbols `%v$$stat$$MkStat`, `%tagV$$stat$$MkStat`,
`%v$$stat$$MkStatStatus`, `%v$$stat$$MkStatSize`, `%v$$stat$$MkStatMode`,
`%v$$stat$$MkStatBlocks`, and `%talmaDropT$$stat$$Stat`. No module-local
`extern` is declared.

### 3.2 `talma_platform/lib/std/plat/dir.talma`

**Shape.** 71 lines, 2153 bytes, sha256
`819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d`.

- Exactly one export form: `(export dirOpen dirNextInto dirClose)`.
- Exactly one `use` form: `(use "std/os")`.
- Zero `extern`, `data`, and `bytes` forms.
- Zero `Option`/`Result`/`Error` mentions.
- Exact defn set (7): `dirOpen`, `dirNextInto`, `dirClose`, `dirByteAt`,
  `dirHasNul`, `dirNameLen`, `dirCopyName`. The old `dirCopyPath` helper is
  dropped because `osCopyScratch` owns path copying.
- No platform identifier and no hardcoded platform numbers (no errno
  literals, no offsets, no `4095`/`4096`/`280`, no `DT_*` numeric constants).
  Numeric literals are the byte mask `255`, sentinels `-1`, `-2`, `-3`, `-4`,
  and comparison values `0` and `1`.
- `ptr` appears only in `defn` signature lines.
- Boundary names used: `osOpendir`, `osReaddir`, `osDirentType`,
  `osDirentName`, `osClosedir`, `osErrnoClear`, `osLastError`, `osPathMax`,
  `osCopyScratch`. The module does not mention `osStat*`, `osSIf*`, `osDt*`,
  `osMalloc`, `osFree`, or `osMemcpy`. It does not need `osDt*` constants
  because it passes the packed `d_type` byte through; the matrix fixture uses
  the constants.
- `osLastError` is compared only with the literal `0` (the settled end/error
  discriminator). The gate rejects comparison with any nonzero literal; the
  charter wording about not comparing `osLastError` to a numeric literal is
  reconciled this way in §11.
- **Comment and `DT_UNKNOWN` fallback.** The module comment (no platform
  identifiers) states that entries are returned unfiltered (`.` and `..`
  included) in no assumed order, and that a caller seeing `DT_UNKNOWN` uses
  `statPath` or `lstatPath` for type fallback. The module itself passes the
  `osDirentType` byte through unchanged in the packed return value, so
  `DT_UNKNOWN` reaches the caller for fallback.

**Semantics.** Derived from the module body and matching old `std/dir` on the
baseline target:

- `dirByteAt p i` loads one byte masked with `255`.
- `dirHasNul p n i` returns `1` when any of the first `n` bytes is NUL, else
  `0`.
- `dirNameLen p i` returns the byte offset of the first NUL starting at `i`.
- `dirCopyName src dst i n` copies `n` bytes with an 8-bit store loop and
  returns `n`.
- `dirOpen path len`: precheck order is `path == 0` -> `-2`, `len < 0` ->
  `-2`, NUL in the first `len` bytes -> `-2`, `len >= osPathMax` -> `-3`,
  `osCopyScratch path len == 0` -> `-3`. Then `osOpendir sp`: `0` -> `-1`,
  else the positive handle as `i64`. Embedded NUL with `len >= osPathMax`
  returns `-2` before the capacity check; `len == 4095` reaches libc and
  `len == 4096` returns `-3`.
- `dirNextInto d out cap`: precheck order is `d <= 0` -> `-4`, `out == 0` ->
  `-2`, `cap < 0` -> `-2`. Then ignores the result of `osErrnoClear`, calls
  `osReaddir d`, and if the result is `0`: `(osLastError) == 0` -> `-1`
  (end), else `-2` (error). Otherwise `dt = osDirentType e`,
  `name = osDirentName e`, `nlen = dirNameLen name 0`; `nlen > cap` -> `-3`
  with no partial write; else copies `nlen` bytes to `out` and returns
  `(ior (ishl nlen 8) dt)`. `.` and `..` are returned unfiltered; no ordering
  is assumed.
- `dirClose d`: `d <= 0` -> `-1`; else `osClosedir d` result `0` -> `0`, any
  other result -> `-1`.
- No Talma data cell or module heap allocation exists. The module uses the
  boundary's single-threaded `osPathScratch` through `osCopyScratch`.

---

## 4. ABI and boundary unchanged

`talma_platform/lib/targets/linux-glibc-x86_64/{target-id,std/os.talma,probe/target_abi.c}`
are byte-identical to o1/o2 and keep the hashes in §2. `std/os` still exports
the 72 settled names, 14 libc externs, and two private scratch bytes. The o3
modules add no extern form and no new boundary call; they use existing
`std/os` wrappers and constants only. The inherited O1b positive ABI compare
(`ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64`) covers all 52
descriptor constants including `osStat*`/`osDirent*`. O3b adds two scratch
`std/os` mutation arms through the inherited compare script and verifies
`field=osDirentOffType actual=18 expected=19` and
`field=osStatOffSize actual=48 expected=49`. No ABI change or boundary
addition is introduced.

---

## 5. Derived complexity and allocation

All entries are derived from the module bodies; none is a timing claim.

| item | derived complexity and allocation | falsifier |
|---|---|---|
| `statByteAt`/`statHasNul`; `dirByteAt`/`dirHasNul`/`dirNameLen`/`dirCopyName` | O(len) or O(nameLen) masked byte loops, no allocation, bounded by the caller's length or the NUL terminator | a load beyond the caller length/NUL, or allocation, appears |
| `osCopyScratch` copy in `statPathGo`/`dirOpen` | O(len) masked copy into the boundary's static 4096-byte `osPathScratch`, no heap allocation | copy cost grows faster than O(len), allocation appears, or the boundary copy is bypassed |
| `osStatCall` plus boundary accessors in `statPath`/`lstatPath` | one libc `stat`/`lstat` call through the boundary plus constant-time field reads through `osStatReadSize/Mode/Blocks`; one 48-byte `Stat` cell per call on success and error paths | more than one libc stat call per wrapper call, a second cell, or a missing drop appears |
| `statIsDir`/`statIsReg`/`statIsLink` | O(1) bit mask and compare, no allocation | loop or allocation appears |
| `dirOpen` | O(len) NUL scan and scratch copy plus one libc `opendir`; no Talma data cell or module `malloc` | work beyond path bytes, a Talma cell, or an OOB scratch write appears |
| `dirNextInto` | O(1) prechecks plus one libc `readdir` plus O(nameLen) scan/copy with `nameLen` at most the NUL-terminated name length; no Talma allocation | copy past `cap` or past the NUL, an OOB read of the dirent, or allocation appears |
| `dirClose` | O(1) check plus one libc `closedir`; no allocation | loop or allocation appears |
| both modules | single-threaded boundary scratch (`osPathScratch`/`osStatScratch`); `Stat` drop uses the synthesized walker; `std/plat/dir` has no data form | heap interposer LIVE nonzero, `MALLOC != FREE`, module data/extern, or shared scratch claimed thread-safe |

Measured allocation evidence: `stat_alloc` makes 8 calls and reports
`MFL 8 8 0`; `stat_matrix` makes 15 calls and reports `MFL 15 15 0`;
`dir_matrix` makes 7 successful `dirOpen` calls and reports `MFL 7 7 0`.
The `dir_matrix` count is libc's internal `DIR` allocation, one per successful
`opendir` (the same 1:1 visibility recorded for old `std/dir` in
`talma_m7/FREEZE_READINESS.md`), not a Talma module cell. The gate requires
`MALLOC == FREE` and `LIVE == 0` for all three fixtures, and `MALLOC > 0` for
`stat_alloc`.

---

## 6. Gate plan and fixtures

`talma_o3/check-step.sh` copies `talma_o2/check-step.sh` with `SRC` set to
`talma_o3/src/compiler.talma`, `PARENT_FROZEN` set to
`talma_o2/frozen.clif`, the header and steps (1)-(8)/(5) labels adapted to
o3/o2, six inherited new-root list lines extended to the seven-file set
(`O1a` and `O1d` `O1NEWFILES`; `O2a` and `O2d` `O2NEWFILES`; `O2a` and `O2d`
`O2PLATTREE`), and the O3a-O3d block appended before the final size line.
Every other inherited c1-c7, O1, and O2 assertion, old-root list, hash list,
policy block, and model-corpus call is unchanged. The script is mode 755 and
`bash -n` clean.

Fixtures under `talma_o3/test/`:

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/use_stat.talma` | 4 | 82 | `1b92c01546784e94e82964d560131c82db02ec40b13b3cdb7fae5c330e5020f3` |
| `test/use_dir.talma` | 4 | 78 | `82124d9854cef92be5f24401dc69bbd321121d2fb9dc46fc7a2d8ef1fc5fd5bf` |
| `test/stat_matrix.talma` | 119 | 8988 | `0c24a104f00e5b83f3db52f4620ce16b1fb2fc538fd0827d9a54a90fc54e6a3a` |
| `test/stat_equiv.talma` | 119 | 8988 | `0c24a104f00e5b83f3db52f4620ce16b1fb2fc538fd0827d9a54a90fc54e6a3a` |
| `test/stat_alloc.talma` | 79 | 3092 | `de05d6fc9615e0771cb5621af7f53919363712ab30d17f2c6a76a5facbf2ef5f` |
| `test/stat_perm.talma` | 23 | 838 | `d9cb25ec92bb518c0724b7af419fd5515a88bd8c5d2a366d3242213b6b4bca01` |
| `test/dir_matrix.talma` | 243 | 15032 | `a08ab7431f6ada79432744cfd8b0fbcdee356f9a6ac97664a10723d20358ea8f` |
| `test/dir_equiv.talma` | 213 | 14004 | `f5858ab179af38417f01160b79ce04b71f62fa87d47d2efc39435903968bfa0c` |
| `test/dir_fdloop.talma` | 20 | 876 | `8eefce6d088e3e92e6ee4e5a132d831431d84c03044c44cb40c800496eba78ce` |
| `test/dir_perm.talma` | 8 | 275 | `19fef74ea84da7e8c0f44453b0a176d82d0ed18804088e62a6a5b09f56fc7170` |

The gate prepares three identical scratch work trees with `o3_file` (3
bytes), `o3_empty` (0 bytes), `o3_large` (1048576 bytes), `o3_dir/` with
`o3_a` and `o3_sub/`, `o3_slink` -> `o3_file`, `o3_capdir/` with `longentry`,
and `o3_locked/inside` for the host-condition permission arm. Symlinks and
permission changes live inside the scratch tree only. Fixtures run under
`ulimit -v 4000000` and `ulimit -c 0` with timeouts.

Gate arms:

- **O3a:** exact seven-file new-root set and seven hashes (five prior hashes
  unchanged, stat/dir new); old-root eight/ten sets and hashes; exact module
  contracts (exports, one `(use "std/os")`, zero extern/bytes,
  `Option`/`Result`/`Error`, stat's one exact `Stat` data form and dir's zero
  data, exact defn sets, no platform identifiers or hardcoded platform
  numbers, required boundary names, forbidden names, `ptr` only in defn
  signatures, signature and body snippets); standalone compiles with base
  prelude only and all standalone symbols; `stat.talma` `malloc` declaration
  and `Stat` constructor/accessor/drop symbols; dir standalone has no data or
  drop walker; fixture compiles/runs with settled roots; imported
  `%D$$std_2fplat_2fstat$$`/`%D$$std_2fplat_2fdir$$` symbol checks;
  before-failing `use_stat`/`use_dir` under target + old roots without platform
  root, old roots only, and empty root.
- **O3b:** two `std/os` scratch mutation arms through the inherited ABI compare
  (`osDirentOffType` 18->19, `osStatOffSize` 48->49); `o3dir.so`
  opendir/closedir interposer positive run and `dirclose_skip` fault; forced
  `o3direrr.so` readdir EACCES / closedir EIO modes running `dir_matrix` r/c;
  heap interposer `MFL` on `stat_alloc`/`dir_matrix`/`stat_matrix`; Valgrind
  `--leak-check=full --error-exitcode=99` on six fixtures or explicit absence
  skip; match-nonempty `sed` fire-on-fault arms (`stat_offset_size`,
  `stat_mode_mask`, `stat_nul_scan`, `stat_capacity`, `dir_name_accessor`,
  `dir_type_accessor`, `dir_error_end_swap`, `dir_cap_bound`, `dir_nul_scan`,
  `dir_capacity`, `dir_open_map`) plus `dirclose_skip`.
- **O3c:** normal `stat_matrix`, `dir_matrix`, `stat_alloc`, `dir_fdloop`
  runs; old/new `stat_equiv` and `dir_equiv` pairs in identically prepared
  scratch trees with old sides generated by match-nonempty `sed` import
  replacement and compiled against old roots only; host-condition permission
  arm for non-root (`statPath`/`lstatPath` on `o3_locked/inside` status `-1`
  and `dirOpen` on mode-000 `o3_locked` `-1`) or explicit root skip; coverage
  and limits info line.
- **O3d:** source/seed byte identity with o2; fixed points (5)/(8); seed equals
  converged `clif_B`; seed size 1104842 and sha256 `390b27a0...`; source
  sha256 `f0b7c6ac...`; zero prelude in own clif; no top-level use/export;
  self-reproduction equals `talma_o3/frozen.clif`; old-root eight/ten hashes
  and module sets; new-root exact seven-file set and all seven hashes;
  `ls talma_platform/lib/std/plat` and `std` and `targets` expected sets.

---

## 7. Equivalence evidence

Measured in `bash talma_o3/check-step.sh` (exit 0, local wall time 112.41s):

- `stat_equiv` new and old sides exit 0/0 and both have empty stdout (0
  bytes). `dir_equiv` new and old sides exit 0/0 and both have empty stdout
  (0 bytes).
- The old sides were generated by replacing only `(use "std/plat/stat")` with
  `(use "std/stat")` and `(use "std/plat/dir")` with `(use "std/dir")` in
  scratch copies, checked by `cmp -s` to differ from the new side, then
  compiled with `-I talma_collections/lib -I talma_stdlib/lib` against the
  unchanged old modules. New and old sides run in two identically prepared
  scratch trees with the same file, empty, large, directory, symlink, cap-dir,
  missing, NUL-prefix, and long-path cases.
- Falsifier: any old-side compile failure, exit-code difference, stdout
  difference, or behavior divergence on a settled matrix arm.

The equivalence fixtures cover the overlapping old exports
(`statPath`/`lstatPath`/`statIsDir`/`statIsReg`/`statIsLink` and
`dirOpen`/`dirNextInto`/`dirClose`). `stat_matrix.talma` and
`stat_equiv.talma` share the same source; `dir_matrix` additionally imports
`std/os` for `osDt*`/errno constants and the optional mode argument, while
`dir_equiv` uses only the old API and literal expected `d_type` values `4`/`8`
(with `0` accepted for `.`/`..`). Old modules remain frozen.

---

## 8. ABI mismatch, interposer, heap, Valgrind, and fault evidence

Measured lines (full gate output in `FREEZE_READINESS.md`):

- ABI mismatch arms:
  `ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osDirentOffType actual=18 expected=19`
  and
  `ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osStatOffSize actual=48 expected=49`.
- Dir-handle interposer: `dir_fdloop` positive
  `DIRH OPEN=16 CLOSE=16 LIVE=0`; `dirclose_skip` fault
  `dir_fdloop rc=0 DIRH OPEN=16 CLOSE=0 LIVE=16`.
- Forced-error interposer: `DIRERR r 1` with fixture verification
  `(osLastError) == (osErrnoAcces)` (13) and `DIRERR c 1` with fixture
  verification `(osLastError) == (osErrnoEio)` (5).
- Heap interposer: `stat_alloc MFL 8 8 0`, `dir_matrix MFL 7 7 0`,
  `stat_matrix MFL 15 15 0`.
- Valgrind 3.28.1 with `--leak-check=full --error-exitcode=99` reported
  `ERROR SUMMARY: 0 errors` with no invalid read/write and no definite leak
  on `stat_matrix`, `stat_alloc`, `stat_equiv`, `dir_matrix`, `dir_equiv`,
  and `dir_fdloop`; the gate prints an explicit skip when Valgrind is absent.
- All 12 match-nonempty fault arms fired: 11 generic fixture-failure arms plus
  `dirclose_skip` under the dir interposer. Exact mutations and results are in
  `FREEZE_READINESS.md`.

---

## 9. Measurement statement

`talma_o3` makes no performance claim. No runtime timing benchmark is required
or recorded, no benchmark fixture was changed, and the existing five workloads
and strings benchmarks were not rerun; `BENCHMARKS.md` numbers and historical
records are unchanged. No `RESULTS.md` is added. Derived complexity and
allocation are in §5; functional instruments, interposer lines, Valgrind
lines, fault arms, and hashes are recorded in `FREEZE_READINESS.md`.

---

## 10. Findings disposition

- **Old/new duplicate stat/dir wrappers and reconciliation trigger** (new o3
  finding): old `std/stat` and `std/dir` remain frozen with their pinned
  hashes. The new portable modules duplicate their fixture-visible behavior
  over `std/os` so old-side and new-side behavior can be compared. The arc's
  reconciliation trigger is the later closure/driver tier (o5/o6) when all
  portable modules and target selection exist; o3 does not modify old modules
  or redirect imports automatically. Owner o5/o6 arc closure.
- **`stat` error conflation and no errno read** (new o3 record): old
  `std/stat` returned only status `0` or `-1` with zero fields and did not
  expose errno. `std/plat/stat` preserves that behavior and does not read
  `osLastError` even though the arc module table lists it; errno-preserving
  wrappers are o4 `std/plat/fallible` work. Owner o4.
- **`dir` end/error errno protocol** (carried, now implemented): `dirNextInto`
  clears errno before `osReaddir`, returns `-1` when the null result has errno
  `0`, and `-2` when errno is nonzero. The module compares `osLastError` only
  with literal `0`; the `o3direrr.so` interposer forces libc `readdir` EACCES
  and `closedir` EIO, and `dir_matrix` modes `r`/`c` verify `-2`/13 and
  `-1`/5. Kernel error behavior beyond the interposed libc call is not tested.
  Owner later API/error tier.
- **`Stat` allocation cost** (carried, now implemented): `statPath`/
  `lstatPath` allocates one 48-byte `Stat` cell per call on success and error
  paths, matching old `std/stat`; the synthesized drop walker frees it. Heap
  evidence is `MFL 8 8 0` for 8 calls (`stat_alloc`) and `MFL 15 15 0` for 15
  calls (`stat_matrix`). Owner phase-2 `bdu` measurement or item 6 for a
  non-allocating carrier.
- **`std/plat/dir` module allocation** (new o3 record): the module source has
  zero data/extern/bytes and allocates no Talma cell. The heap interposer
  observes libc's internal `DIR` allocation 1:1 (`MFL 7 7 0` for 7 successful
  `dirOpen` calls), as old `std/dir` did. The gate requires only
  `MALLOC == FREE` and `LIVE == 0` and records the count.
- **`DT_UNKNOWN` fallback and host d_type condition** (new o3 record): the
  module passes the `d_type` byte through unchanged and documents the caller
  fallback to `statPath`/`lstatPath`. Measured host scratch filesystem
  (`tmpfs`) reported `DT_DIR=4` for `.`/`..`/`o3_sub` and `DT_REG=8` for
  `o3_a`/`longentry`; the matrix requires known types for the named entries
  and accepts `DT_DIR` or `DT_UNKNOWN` for `.`/`..`. If a host filesystem
  reports `DT_UNKNOWN` for known entries, the matrix fails and the STOP
  condition records the host condition rather than claiming deterministic
  coverage. Fallback code in callers is o4/later work.
- **Single-threaded boundary scratch** (carried): both modules use
  `osCopyScratch` and the shared `osPathScratch` plus the boundary
  `osStatScratch`; concurrent callers would race on those buffers. Item 6
  threads must revisit the boundary storage.
- **Closed-handle UB** (carried/documented): fixtures use `0`/negative
  sentinels for invalid handles and never reuse a just-closed real handle.
  `dirclose_skip` intentionally omits `closedir` while the fixture still sees
  return `0`; the process exits after the check, and the interposer records
  `LIVE=16`. A caller reusing a closed handle still depends on OS/libc reuse
  behavior.
- **Boundary accessor/layout use** (carried, now implemented):
  `osStatCall`, `osStatReadSize/Mode/Blocks`, `osDirentType`, and
  `osDirentName` own stat/dirent layout and width adaptation. The portable
  modules contain no offsets, sizes, or type constants; O1b compares the
  five-target descriptor table and O3b mutates stat/dirent offsets in scratch
  `std/os` copies to prove the compare is live.
- **Permission arm host condition** (new o3 record): this host runs as uid
  1000, so `stat_perm` and `dir_perm` run with `o3_locked` mode 000 and
  exit 0; the gate prints an explicit root skip on uid 0 hosts.
- **Carried compiler/runtime findings** (`vtFindByTag` cross-type tag
  collision, c1 generic field-accessor direct surface, c1/c2 heap-data helper
  parameter/drop placement, c3 T18 reuse non-fire, F3 data-without-malloc and
  `ptr` field drop, `bufPushDec`/F1/F2, `stringCopy`, M9a/M9b, G10,
  prelude-scan conservatism, String-literal Valgrind temporaries,
  noncharacter/normalization, c7 `free` return type and `exit` non-tail
  shape): the o3 modules add no new tagged type, use only `Stat`/`MkStat` and
  ordinary `defn`/`let` shapes, declare no module-local `extern`, use ASCII
  static byte buffers, and keep fixtures' `Stat` drops in non-tail let
  scopes. Owners are unchanged from the o1/o2 records.
- **G5 Valgrind host condition and perf record host limit** (carried):
  Valgrind 3.28.1 is present and clean on this host on the six listed
  fixtures; no perf measurement is claimed.
- **`stdlib` platform scope, `__errno_location` portability, and `-I`
  second-root contract** (resolved for o3): `std/os` owns errno and target
  facts; the settled direct roots order is unchanged; old `-I` and driver
  contracts are unchanged. Second target and driver `--target` remain o5/o6.
- **`std/plat/fallible`, second target, CI matrix/closure deferrals**
  (carried): no `std/plat/fallible` (o4), no aarch64 target or CLI `--target`
  (o5), no CI matrix or `ARC-CLOSURE.md` (o6), no performance claim or
  `RESULTS.md`.

---

## 11. Deviations and limits

- **4095-length directory path arithmetic.** The charter's example
  `"./"` x 2046 + `"o3_dir"` has length 4098, not 4095; the stat example
  `"./"` x 2044 + `"o3_file"` is 4095. `stat_matrix` therefore builds
  `"./"` x 2044 + `"o3_file"` (4095) and a 4096-byte variant with an extra
  byte; `dir_matrix`/`dir_equiv` build `"./"` x 2044 + `"o3_dir/"` (4095)
  and `"./"` x 2045 + `"o3_dir"` (4096). Both 4095 paths reach libc and
  succeed; both 4096 paths are rejected by `len >= osPathMax` (stat status
  `-1`, dir `-3`).
- **NUL-prefix lengths.** The runtime NUL buffers hold `"o3_file" + NUL +
  "junk"` (12 bytes) and `"o3_dir" + NUL + "junk"` (11 bytes). The fixtures
  pass `len 11` and `len 10` as stated in the charter; both lengths include
  the embedded NUL and the prefix before it, so disabling the NUL scan makes
  the libc call succeed (`o3_file` stat status `0`, `o3_dir` open positive)
  and the fixture fails.
- **`dir.talma` `osLastError` comparison.** The settled semantics compare
  `osLastError` with `0` to distinguish end (`-1`) from error (`-2`). The
  module therefore contains `(icmpEq (osLastError) 0)`; the gate rejects any
  nonzero numeric literal comparison. The charter sentence about not
  comparing to a numeric literal is read as no errno-value literals.
- **`dir_matrix` heap count.** `MFL 7 7 0` reflects libc's one `DIR`
  allocation per successful `dirOpen` (7 successful opens), not a Talma
  module allocation. The gate requires `LIVE == 0` and `MALLOC == FREE` and
  records the count; it does not require `MFL 0 0 0`.
- **Permission arm fixture split.** `stat_perm.talma` and `dir_perm.talma`
  are separate fixtures rather than arms inside the matrices; the gate runs
  them only on non-root hosts and prints an explicit root skip otherwise.
- **Extra fault arm.** `dir_open_map` (mutating `dirOpen`'s `h == 0` return
  from `-1` to `0`) is included in addition to the named fault list; all arms
  use match-nonempty `sed` and `cmp -s` assertions. `stat_capacity` and
  `dir_capacity` tighten the bound to reject 4095 rather than removing the
  bound, which avoids out-of-bounds scratch access; previous `osCopyScratch`
  boundary checks still reject 4096 in the unmutated module.
- **Equivalence fixture sources.** `stat_matrix.talma` and `stat_equiv.talma`
  share identical source (same sha256) so the equivalence pair covers the same
  arms; `dir_matrix.talma` imports `std/os`, while `dir_equiv.talma` uses only
  old `std/dir` and literal expected `d_type` values. Old sides are
  `sed`-generated scratch copies compiled against unchanged old roots.
- **Host condition record.** `id -u` = 1000 on this host, so the permission
  arms ran and exited 0. `tmpfs` scratch files reported known `d_type` values
  (`4`/`8`), so the `DT_UNKNOWN` fallback is documented and not forced; a host
  where known entries report `DT_UNKNOWN` fails the matrix and triggers the
  STOP condition.
- **No files changed outside scope.** No compiler, seed, assembler, `std/os`
  or target file, `std/plat/{io,env}`, old stdlib, collection module,
  `talma_o1`, `talma_o2`, `talma_c1`-`talma_c7`, `talma_build.sh`,
  `docs/TOOL_LANGUAGE_PLAN.md`, `talma_platform/ARC-PROPOSAL.md`,
  `docs/AUDITOR_HANDOVER.md`, `RESULTS.md`, `STATE.md`, benchmark fixture, or
  Fungal file changed. No STOP condition fired: the o2 seed compiled both
  modules with the settled roots and no surface change; inherited assertions
  beyond the six new-root list lines and labels were unchanged; old/new
  equivalence compiled old sides against unchanged old modules; interposers,
  heap/Valgrind, permission arms, and every fault arm reached their required
  results; the local gate took 112.41s, below the 15-minute CI timeout.
