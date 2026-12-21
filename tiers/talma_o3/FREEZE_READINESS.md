# talma_o3 freeze-readiness: portable filesystem modules over std/os

Built and self-hosting from the `talma_o2` seed, with all inherited c1-c7,
O1a-O1d, and O2a-O2d gates and the model corpus green. This is the as-built
record for `talma_o3/PROPOSAL.md` and the `talma_o3` row of
`talma_platform/ARC-PROPOSAL.md` §3.7.

- Source: `talma_o3/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_o2/src/compiler.talma` and its ancestors.
- Parent/frozen seed: `talma_o3/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_o2/frozen.clif` and prior seeds.
- Gate command: `bash talma_o3/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 112.41s,
  within the unchanged 15-minute CI timeout.
- Gate: `talma_o3/check-step.sh`, 11157 lines, 626941 bytes, mode 755, sha256
  `edf096b27ce5d396a10b21e42c0c59a2a6eee429e0c416e5ef9c283b44913c4e`,
  `bash -n` clean.
- New portable modules:
  - `talma_platform/lib/std/plat/stat.talma`, 50 lines, 1570 bytes, sha256
    `8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52`.
  - `talma_platform/lib/std/plat/dir.talma`, 71 lines, 2153 bytes, sha256
    `819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d`.
- Unchanged target root `talma_platform/lib/targets/linux-glibc-x86_64/`:
  - `target-id`, 1 line, 19 bytes, sha256
    `b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5`.
  - `std/os.talma`, 150 lines, 9164 bytes, sha256
    `6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3`.
  - `probe/target_abi.c`, 103 lines, 3440 bytes, sha256
    `d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6`.
- Unchanged prior portable modules: `io.talma` sha256
  `ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6`,
  `env.talma` sha256
  `fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd (Solus) 2.44`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1`; `python3 3.14.11`;
  `valgrind-3.28.1`; `id -u` = 1000.

## Baseline verification

```
$ git rev-parse HEAD
6956d42ef0f16cc2673daeeeb563d265f95d043a
$ git status --short
(empty)
$ wc -l talma_o2/src/compiler.talma
12153 talma_o2/src/compiler.talma
$ stat -c '%s %n' talma_o2/src/compiler.talma talma_o2/frozen.clif
626062 talma_o2/src/compiler.talma
1104842 talma_o2/frozen.clif
$ sha256sum talma_o2/frozen.clif talma_o2/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_o2/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_o2/src/compiler.talma
$ ls talma_platform/lib/std/plat
env.talma
io.talma
$ ls talma_o3
ls: cannot access 'talma_o3': No such file or directory
$ test ! -e talma_platform/lib/std/plat/stat.talma && test ! -e talma_platform/lib/std/plat/dir.talma && echo stat-dir-absent
stat-dir-absent
```

Target-root hashes measured at baseline and rechecked in O3a/O3d:

```
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5  talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3  talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6  talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
```

Old stdlib hashes measured at baseline and rechecked in O3a and O3d:

```
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8  talma_stdlib/lib/std/args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d  talma_stdlib/lib/std/bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553  talma_stdlib/lib/std/dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b  talma_stdlib/lib/std/env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499  talma_stdlib/lib/std/io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667  talma_stdlib/lib/std/path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392  talma_stdlib/lib/std/stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7  talma_stdlib/lib/std/sys.talma
```

Collection hashes measured at baseline and rechecked in O3a and O3d:

```
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c  talma_collections/lib/std/array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4  talma_collections/lib/std/buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3  talma_collections/lib/std/compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38  talma_collections/lib/std/error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b  talma_collections/lib/std/fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9  talma_collections/lib/std/map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7  talma_collections/lib/std/option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb  talma_collections/lib/std/result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e  talma_collections/lib/std/set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60  talma_collections/lib/std/sort.talma
```

C header probe (`probe/target_abi.c` compiled with host `cc`) printed the
baseline descriptor values, including `osStatSize=144`, offsets
0/8/24/48/56/64, `osDirentSize=280`, offsets 18/19, masks
61440/16384/32768/40960, types 0/4/8/10, `osPathMax=4096`, errno 4/2/9/13/5,
and `host=linux-glibc-x86_64`.

## Module contract and emitted symbols

Both modules have exactly one export form, one `(use "std/os")` import,
zero `extern` and `bytes` forms, zero `Option`/`Result`/`Error` mentions, no
platform identifiers or hardcoded platform numbers, `ptr` only on `defn`
signature lines, and the exact defn sets:

- `std/plat/stat` (8 defns): `statPath`, `lstatPath`, `statIsDir`,
  `statIsReg`, `statIsLink`, `statPathGo`, `statHasNul`, `statByteAt`;
  one `data Stat (MkStat (status i64) (size i64) (mode i64) (blocks i64))`.
- `std/plat/dir` (7 defns): `dirOpen`, `dirNextInto`, `dirClose`,
  `dirByteAt`, `dirHasNul`, `dirNameLen`, `dirCopyName`; zero data forms.

Measured with the seed-built compiler from `talma_o2/frozen.clif`:

| check | command condition | observed |
|---|---|---|
| standalone `std/plat/stat` | `B -I talma_platform/lib/targets/linux-glibc-x86_64 -I talma_platform/lib talma_platform/lib/std/plat/stat.talma` | exit 0, 27178-byte `.clif`, base prelude plus `Stat` drop walker |
| standalone `std/plat/dir` | `B -I talma_platform/lib/targets/linux-glibc-x86_64 -I talma_platform/lib talma_platform/lib/std/plat/dir.talma` | exit 0, 26258-byte `.clif`, base prelude only |
| standalone prelude | emitted `.clif` | exactly `talmaDecRc`, `talmaDropClosure`, `talmaFree`, `talmaIncRc`, `talmaPoison`, `talmaRcDebug`, `talmaRcGuard`, `talmaRcMax` after filtering the `talmaDropT` drop walker; no format/string/view/UTF-8 prelude |
| F3 malloc evidence | stat standalone `.clif` | `;@externfunc malloc (i64) -> i64` at line 3 and `%malloc` call sites at lines 403/625 |
| imported prefixes | fixture `.clif` | `std/os` -> `%D$$std_2fos$$...`; `std/plat/stat` -> `%D$$std_2fplat_2fstat$$...`; `std/plat/dir` -> `%D$$std_2fplat_2fdir$$...` |

Standalone `stat` symbols (`%D$$stat$$...`, 8) and data/drop symbols:

```
%D$$stat$$lstatPath
%D$$stat$$statByteAt
%D$$stat$$statHasNul
%D$$stat$$statIsDir
%D$$stat$$statIsLink
%D$$stat$$statIsReg
%D$$stat$$statPath
%D$$stat$$statPathGo
%tagV$$stat$$MkStat
%v$$stat$$MkStat
%v$$stat$$MkStatBlocks
%v$$stat$$MkStatMode
%v$$stat$$MkStatSize
%v$$stat$$MkStatStatus
%talmaDropT$$stat$$Stat
```

Standalone `dir` symbols (`%D$$dir$$...`, 7):

```
%D$$dir$$dirByteAt
%D$$dir$$dirClose
%D$$dir$$dirCopyName
%D$$dir$$dirHasNul
%D$$dir$$dirNameLen
%D$$dir$$dirNextInto
%D$$dir$$dirOpen
```

Imported symbol checks in fixture clifs use the corresponding
`%D$$std_2fplat_2fstat$$<name>` and `%D$$std_2fplat_2fdir$$<name>` names for
all 8 and 7 defns. The standalone stat clif contains imported
`%D$$std_2fos$$...` symbols for `osStatCall`, `osStatReadSize`,
`osStatReadMode`, `osStatReadBlocks`, `osSIfmt`, `osSIfdir`, `osSIfreg`,
`osSIfsym`, `osPathMax`, `osCopyScratch`; the standalone dir clif contains
`osOpendir`, `osReaddir`, `osDirentType`, `osDirentName`, `osClosedir`,
`osErrnoClear`, `osLastError`, `osPathMax`, `osCopyScratch`.

The exact precheck orders, sentinel values, 4095/4096 path boundary behavior,
runtime embedded-NUL behavior, output-untouched rules, dir end/error errno
protocol, `DT_UNKNOWN` pass-through, and `Stat` cell allocation/drop are
recorded in `PROPOSAL.md` §3 and measured by the O3 fixtures and fault arms.

## Gate evidence

`bash talma_o3/check-step.sh` ran from the repository root in 112.41s and
exited 0 with final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, C1-C6, C7, O1a-O1d, and O2a-O2d all passed
unchanged. The O3 block printed (ANSI color escapes omitted):

```
  (O3a) o3 portable stat/dir: root, contracts, standalone, fixtures, before-failing(O3a) new-root seven-file set/hashes, old-root hashes/lists, module contracts (stat 6 exports/3 helpers/8 defns/1 Stat data; dir 3 exports/4 helpers/7 defns/0 data; std/os-only import; zero extern/bytes; no platform identifiers or hardcoded platform numbers), base-prelude standalone (stat F3 malloc/mkStat/drop walker; dir no data), fixture compiles/runs and imported symbols, before-failing ok
(O3a before-failing use_stat no_platform) tier11: <repo>/talma_o3/test/use_stat.talma:1:1: module not found: module search: std/plat/stat searched: <repo>/talma_o3/test/ <repo>/talma_platform/lib/targets/linux-glibc-x86_64 <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O3a before-failing use_stat old_roots) tier11: <repo>/talma_o3/test/use_stat.talma:1:1: module not found: module search: std/plat/stat searched: <repo>/talma_o3/test/ <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O3a before-failing use_stat empty) tier11: <repo>/talma_o3/test/use_stat.talma:1:1: module not found: module search: std/plat/stat searched: <repo>/talma_o3/test/ /tmp/talma-t16i-step-wBZzUL/o3_emptyI
(O3a before-failing use_dir no_platform) tier11: <repo>/talma_o3/test/use_dir.talma:1:1: module not found: module search: std/plat/dir searched: <repo>/talma_o3/test/ <repo>/talma_platform/lib/targets/linux-glibc-x86_64 <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O3a before-failing use_dir old_roots) tier11: <repo>/talma_o3/test/use_dir.talma:1:1: module not found: module search: std/plat/dir searched: <repo>/talma_o3/test/ <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O3a before-failing use_dir empty) tier11: <repo>/talma_o3/test/use_dir.talma:1:1: module not found: module search: std/plat/dir searched: <repo>/talma_o3/test/ /tmp/talma-t16i-step-wBZzUL/o3_emptyI
ok
  (O3b) ABI stat/dirent mismatches, interposers, heap, Valgrind, fire-on-fault arms(O3b abi_dirent_type) ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osDirentOffType actual=18 expected=19
(O3b abi_stat_size) ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osStatOffSize actual=48 expected=49
dir_fdloop positive dir interposer: DIRH OPEN=16 CLOSE=16 LIVE=0
(O3b fault dirclose_skip) dir_fdloop rc=0 DIRH OPEN=16 CLOSE=0 LIVE=16
(O3b direrr r) DIRERR r 1 (fixture verified osLastError == osErrnoAcces = 13)
(O3b direrr c) DIRERR c 1 (fixture verified osLastError == osErrnoEio = 5)
stat_alloc MFL: MFL 8 8 0
dir_matrix MFL: MFL 7 7 0
stat_matrix MFL: MFL 15 15 0
valgrind valgrind-3.28.1 clean on stat_matrix (==27209== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on stat_alloc (==27217== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on stat_equiv (==27225== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on dir_matrix (==27233== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on dir_equiv (==27241== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on dir_fdloop (==27249== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
(O3b fault stat_offset_size) stat_matrix failed rc=1 under mutation
(O3b fault stat_mode_mask) stat_matrix failed rc=1 under mutation
(O3b fault stat_nul_scan) stat_matrix failed rc=1 under mutation
(O3b fault stat_capacity) stat_matrix failed rc=1 under mutation
(O3b fault dir_name_accessor) dir_matrix failed rc=1 under mutation
(O3b fault dir_type_accessor) dir_matrix failed rc=1 under mutation
(O3b fault dir_error_end_swap) dir_matrix failed rc=1 under mutation
(O3b fault dir_cap_bound) dir_matrix failed rc=1 under mutation
(O3b fault dir_nul_scan) dir_matrix failed rc=1 under mutation
(O3b fault dir_capacity) dir_matrix failed rc=1 under mutation
(O3b fault dir_open_map) dir_matrix failed rc=1 under mutation
ok
  (O3c) matrix runs, old/new equivalence, diagnostics(O3c) stat_matrix normal exit 0: covers file/empty/large/dir/symlink fields, stat/lstat follow, missing path -1 zeros, null/negative len, runtime NUL-prefix, 4095 valid path, 4096 rejected, mode predicates, dropped Stat error cells
(O3c) dir_matrix normal exit 0: covers o3_dir drain (. / .. unfiltered, o3_a DT_REG, o3_sub DT_DIR) count 4, repeated -1 end, o3_capdir cap-2 -3 untouched then drain, cap-255 drain, cap-9 longentry equals-length success, invalid handles/args -4/-2, output untouched, dirClose sentinels, dirOpen missing/null/negative/NUL/4095/4096
(O3c) stat_alloc and dir_fdloop (16 open/next/close pairs plus missing open) normal exit 0
(O3c) stat_equiv new/old exit 0/0 stdout equal (0 bytes, empty)
(O3c) dir_equiv new/old exit 0/0 stdout equal (0 bytes, empty)
(O3c) permission arms non-root: statPath/lstatPath(o3_locked/inside) status -1 exit 0; dirOpen(o3_locked mode 000) -1 exit 0
(O3c) coverage/limits: matrices/equivalence compare old fixture-visible behavior on the baseline target; inherited O1b ABI probe covers descriptor constants and O3b mismatch arms target stat/dirent fields; dir-handle interposer sees libc opendir/closedir only and error-mode interposer forces libc failures without testing the kernel; heap interposer counts malloc/free and cannot attribute field leaks; Valgrind cannot see RC imbalance that nets to zero; Stat allocates one 48-byte cell per call on success and error paths (same as old) and drops via the synthesized walker; std/plat/dir module source allocates nothing (libc DIR allocation is visible 1:1 through the heap interposer); single-threaded boundary scratch; std/plat/fallible, second target, CI matrix/closure are o4-o6
ok
  (O3d) identity, fixed point, hashes, policies     (O3d) o3/o2 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root seven-file set/hashes ok
ok
all checks passed (.clif size: 1104842 bytes)
```

**Before-failing diagnostics.** `use_stat.talma` and `use_dir.talma` failed
to compile under target + old roots without the platform root, under old roots
only, and under an empty root, with `module not found` naming
`std/plat/stat` and `std/plat/dir`. Verbatim lines are in the O3a portion of
the gate output above.

**ABI mismatch arms.** Mutating scratch copies of `std/os.talma` and comparing
through the inherited `o1_compare.py` produced:

```
(O3b abi_dirent_type) ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osDirentOffType actual=18 expected=19
(O3b abi_stat_size) ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osStatOffSize actual=48 expected=49
```

The inherited positive compare printed
`ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64` over all 52
descriptor constants including `osStat*`/`osDirent*`.

**Interposers, heap, Valgrind, and permission condition.** Measured lines:

```
dir_fdloop positive dir interposer: DIRH OPEN=16 CLOSE=16 LIVE=0
(O3b fault dirclose_skip) dir_fdloop rc=0 DIRH OPEN=16 CLOSE=0 LIVE=16
(O3b direrr r) DIRERR r 1 (fixture verified osLastError == osErrnoAcces = 13)
(O3b direrr c) DIRERR c 1 (fixture verified osLastError == osErrnoEio = 5)
stat_alloc MFL: MFL 8 8 0
dir_matrix MFL: MFL 7 7 0
stat_matrix MFL: MFL 15 15 0
```

Valgrind 3.28.1 with `--leak-check=full --error-exitcode=99` reported
`ERROR SUMMARY: 0 errors` with no invalid read/write and no definite leak on
`stat_matrix`, `stat_alloc`, `stat_equiv`, `dir_matrix`, `dir_equiv`, and
`dir_fdloop`; when absent the gate prints an explicit skip. The host condition
`id -u` = 1000 ran the permission arms: `statPath`/`lstatPath` on
`o3_locked/inside` returned status `-1` and `dirOpen` on mode-000 `o3_locked`
returned `-1`, both exit 0. On a uid 0 host the gate prints an explicit root
skip instead. The scratch `tmpfs` reported known `d_type` values (`4`/`8`).

**Old/new equivalence.** Measured lines:

```
(O3c) stat_equiv new/old exit 0/0 stdout equal (0 bytes, empty)
(O3c) dir_equiv new/old exit 0/0 stdout equal (0 bytes, empty)
```

The old sides were compiled against `-I talma_collections/lib -I
talma_stdlib/lib` only after a match-nonempty `sed` import replacement, and
both sides ran in identically prepared scratch trees.

**Fire-on-fault arms.** Each arm mutated a scratch copy of the target module
with a match-nonempty `sed` expression verified by `cmp -s` against the
original, then compiled the target fixture against the scratch module and
required failure. All arms fired:

| fault | target fixture | mutation | measured result |
|---|---|---|---|
| `stat_offset_size` | `stat_matrix` | in `statPathGo`, `(osStatReadSize p)` replaced by `(osStatReadBlocks p)` | failed rc=1 |
| `stat_mode_mask` | `stat_matrix` | in `statIsReg`, `(osSIfreg)` replaced by `(osSIfdir)` | failed rc=1 |
| `stat_nul_scan` | `stat_matrix` | in `statPathGo`, `(if (icmpEq (statHasNul path len 0) 1)` replaced by `(if 0` | failed rc=1 |
| `stat_capacity` | `stat_matrix` | `(if (icmpGe len (osPathMax))` replaced by `(if (icmpGe len (isub (osPathMax) 1))` (safe: rejects 4095) | failed rc=1 |
| `dir_name_accessor` | `dir_matrix` | in `dirNextInto`, `(osDirentName e)` replaced by `(iadd e 0)` | failed rc=1 |
| `dir_type_accessor` | `dir_matrix` | in `dirNextInto`, `(osDirentType e)` replaced by `0` | failed rc=1 |
| `dir_error_end_swap` | `dir_matrix` | in `dirNextInto` `e == 0` branch, `-1`/`-2)` swapped to `-2`/`-1)` | failed rc=1 |
| `dir_cap_bound` | `dir_matrix` | `(icmpGt nlen cap)` replaced by `(icmpGe nlen cap)` (safe: rejects equal cap) | failed rc=1 |
| `dir_nul_scan` | `dir_matrix` | in `dirOpen`, `(if (icmpEq (dirHasNul path len 0) 1)` replaced by `(if 0` | failed rc=1 |
| `dir_capacity` | `dir_matrix` | `(if (icmpGe len (osPathMax))` replaced by `(if (icmpGe len (isub (osPathMax) 1))` (safe: rejects 4095) | failed rc=1 |
| `dir_open_map` | `dir_matrix` | in `dirOpen`, `h == 0` return `-1` replaced by `0` | failed rc=1 |
| `dirclose_skip` | `dir_fdloop` + `o3dir.so` | in `dirClose`, `(let r (osClosedir d)` replaced by `(let r 0` | rc=0, `DIRH OPEN=16 CLOSE=0 LIVE=16` |

**Inherited gate preservation.** `diff -u talma_o2/check-step.sh
talma_o3/check-step.sh` has six hunks: `SRC`/`PARENT_FROZEN`, header and
steps (1)-(8)/(5) labels, the six new-root list-line extensions, and the
appended O3a-O3d block in the last hunk. The non-appended portion of the diff
is:

```
--- talma_o2/check-step.sh	2026-12-19 23:34:07.687635737 +0100
+++ talma_o3/check-step.sh	2026-12-19 23:44:19.034379021 +0100
@@ -45,8 +45,8 @@
 
 ROOT=$(cd "$(dirname "$0")/.." && pwd)
 ASM="$ROOT/assembler/target/release/talma_assembler"
-SRC="$ROOT/talma_o2/src/compiler.talma"
-PARENT_FROZEN="$ROOT/talma_o1/frozen.clif"
+SRC="$ROOT/talma_o3/src/compiler.talma"
+PARENT_FROZEN="$ROOT/talma_o2/frozen.clif"
 
 for f in "$ASM" "$SRC" "$PARENT_FROZEN"; do
   [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
@@ -60,46 +60,46 @@
 fail() { printf '\033[31mFAIL\033[0m\n'; echo "$1" >&2; exit 1; }
 info() { printf '\033[33m%s\033[0m\n' "$1"; }
 
-echo "talma_o2 step check (portable std/plat/io and std/plat/env; bootstrap from talma_o1/frozen.clif)"
+echo "talma_o3 step check (portable std/plat/stat and std/plat/dir; bootstrap from talma_o2/frozen.clif)"
 
 # T23 is layout-identical to T22 — no migration. T22.A builds directly from the
 # parent frozen seed and emits T23 source. (Steps 1-8 are the standard build
 # chain + fixed point; the inherited gates 9-23 are regression guards; the T23
 # feature gates 24a-h follow.)
 
-step "(1) build P (o1) from talma_o1/frozen.clif"
-"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on talma_o1/frozen.clif"
+step "(1) build P (o2) from talma_o2/frozen.clif"
+"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on talma_o2/frozen.clif"
 cc -o "$SCRATCH/P" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "cc P"
 ok
 
-step "(2) P (o1) emits o2 source -> clif_A"
+step "(2) P (o2) emits o3 source -> clif_A"
 "$SCRATCH/P" < "$SRC" > "$SCRATCH/clif_A" 2>"$SCRATCH/err"
 [ -s "$SCRATCH/clif_A" ] || fail "clif_A empty: $(cat $SCRATCH/err | head -3)"
 ok
 
-step "(3) build A (o2) from clif_A"
+step "(3) build A (o3) from clif_A"
 "$ASM" "$SCRATCH/clif_A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "assembler on clif_A"
 cc -o "$SCRATCH/A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "cc A"
 ok
 
-step "(4) A (o2) emits o2 source -> clif_B"
+step "(4) A (o3) emits o3 source -> clif_B"
 "$SCRATCH/A" < "$SRC" > "$SCRATCH/clif_B" 2>"$SCRATCH/err"
 [ -s "$SCRATCH/clif_B" ] || fail "clif_B empty: $(cat $SCRATCH/err | head -3)"
 ok
 
 step "(5) clif_A == clif_B (signal, not a gate)"
 if cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B"; then
-  info "same (EXPECTED for o2 — compiler source unchanged from o1; parent==child fixed point, blind to module/library-only code)"
+  info "same (EXPECTED for o3 — compiler source unchanged from o2; parent==child fixed point, blind to module/library-only code)"
 else
-  info "differ (investigate — a compiler-source construct hit a changed o1 emit path; fixed-point expectation violated)"
+  info "differ (investigate — a compiler-source construct hit a changed o2 emit path; fixed-point expectation violated)"
 fi
 
-step "(6) build B (o2) from clif_B"
+step "(6) build B (o3) from clif_B"
 "$ASM" "$SCRATCH/clif_B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "assembler on clif_B"
 cc -o "$SCRATCH/B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "cc B"
 ok
 
-step "(7) B (o2) emits o2 source -> clif_C"
+step "(7) B (o3) emits o3 source -> clif_C"
 "$SCRATCH/B" < "$SRC" > "$SCRATCH/clif_C"
 ok
 
@@ -8835,7 +8835,7 @@
 O1TARGETS=$(ls "$O1LIB/targets" | sort | tr '\n' ' ')
 [ "$O1TARGETS" = "linux-glibc-x86_64 " ] || fail "(O1a) talma_platform/lib/targets entries differ: $O1TARGETS"
 O1NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O1NEWFILES" = "talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O1NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O1a) new-root file set differs: $O1NEWFILES"
 printf 'linux-glibc-x86_64\n' | cmp -s - "$O1TARGET/target-id" \
   || fail "(O1a) target-id content differs from one line linux-glibc-x86_64"
@@ -9487,7 +9487,7 @@
 [ "$O1COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
   || fail "(O1d) collection module set differs: $O1COLMOD"
 O1NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O1NEWFILES" = "talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O1NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O1d) new-root file set differs: $O1NEWFILES"
 O1TARGETS=$(ls "$O1LIB/targets" | sort | tr '\n' ' ')
 [ "$O1TARGETS" = "linux-glibc-x86_64 " ] || fail "(O1d) target root set differs: $O1TARGETS"
@@ -9608,9 +9608,9 @@
 O2STDTREE=$(ls "$O2LIB/std" | sort | tr '\n' ' ')
 [ "$O2STDTREE" = "plat " ] || fail "(O2a) talma_platform/lib/std entries differ: $O2STDTREE"
 O2PLATTREE=$(ls "$O2LIB/std/plat" | sort | tr '\n' ' ')
-[ "$O2PLATTREE" = "env.talma io.talma " ] || fail "(O2a) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
+[ "$O2PLATTREE" = "dir.talma env.talma io.talma stat.talma " ] || fail "(O2a) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
 O2NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O2NEWFILES" = "talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O2NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O2a) new-root file set differs: $O2NEWFILES"
 if command -v sha256sum >/dev/null 2>&1; then
   while read -r want file; do
@@ -10341,12 +10341,817 @@
 [ "$O2COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
   || fail "(O2d) collection module set differs: $O2COLMOD"
 O2NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O2NEWFILES" = "talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O2NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O2d) new-root file set differs: $O2NEWFILES"
 O2STDTREE=$(ls "$O2LIB/std" | sort | tr '\n' ' ')
 [ "$O2STDTREE" = "plat " ] || fail "(O2d) talma_platform/lib/std entries differ: $O2STDTREE"
 O2PLATTREE=$(ls "$O2LIB/std/plat" | sort | tr '\n' ' ')
-[ "$O2PLATTREE" = "env.talma io.talma " ] || fail "(O2d) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
+[ "$O2PLATTREE" = "dir.talma env.talma io.talma stat.talma " ] || fail "(O2d) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
 info "(O2d) o2/o1 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root five-file set/hashes ok"
 ok
```

The remainder of the last hunk is the appended O3a-O3d block before the final
size line. All other inherited c1-c7, O1, and O2 assertions, list strings,
hash lists, policy blocks, and the model corpus call are unchanged.

**Identity checks.** `cmp -s` exits 0 for `talma_o3/src/compiler.talma` vs
`talma_o2/src/compiler.talma` and for `talma_o3/frozen.clif` vs
`talma_o2/frozen.clif`; gate (5) and gate (8) match; `talma_o3/frozen.clif`
equals converged `clif_B`; seed size 1104842 and sha256 `390b27a0...`; source
sha256 `f0b7c6ac...`; own clif has zero prelude functions; compiler source has
no top-level `use`/`export`; seed self-reproduction equals
`talma_o3/frozen.clif`; old eight/ten hashes and module sets match; new-root
set is exactly the seven files with the seven hashes in O3a/O3d;
`talma_platform/lib/std/plat` contains only `dir.talma`, `env.talma`,
`io.talma`, and `stat.talma`; `talma_platform/lib/std` contains only `plat`;
`talma_platform/lib/targets` contains only `linux-glibc-x86_64`.

## Fixture records

All fixtures are committed text; no binaries are committed.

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

## What the o3 gate can and cannot see

The gate sees the module contract shapes, base-prelude standalone compiles,
`std/os` `malloc`/`Stat` constructor/drop symbols, the positive stat/dir
matrices, old/new behavior on the overlapping exports over the baseline
target, libc `opendir`/`closedir` handle balance and forced `readdir`
EACCES/`closedir` EIO error modes, libc `malloc`/`free` balance and live
counts including `Stat` cells, Valgrind memory errors and leaks on six
fixtures, host-condition permission arms or root skip, module absence and
root selection, ABI mismatch arms on stat/dirent fields, and all 12
match-nonempty fault arms. It cannot see kernel filesystem/`d_type` behavior
beyond the host scratch filesystem, libc internal `DIR` allocation
attribution (the heap interposer sees it 1:1, 7/7 for 7 successful opens),
heap leaks attributed to fields, RC imbalance that nets to zero, threads
sharing the single boundary scratch, second-target layout or execution
(o5/o6), compiler/assembler/driver target selection (o5),
`std/plat/fallible` (o4), `DT_UNKNOWN` fallback execution in caller modules
(not built yet), or closed-handle reuse after close.

## Measurements and limits

`talma_o3` makes no performance claim. No benchmark was rerun and no
`RESULTS.md` was added. Derived complexity and allocation are in
`PROPOSAL.md` §5. Measured functional evidence is the O3 gate output above:
`MFL 8 8 0` for 8 `statPath`/`lstatPath` calls (`stat_alloc`),
`MFL 15 15 0` for 15 calls (`stat_matrix`), `MFL 7 7 0` for 7 successful
`dirOpen` calls (`dir_matrix`, libc `DIR` allocation), `DIRH OPEN=16
CLOSE=16 LIVE=0`, `DIRH OPEN=16 CLOSE=0 LIVE=16` on `dirclose_skip`,
`DIRERR r 1`/`DIRERR c 1` with errno 13/5 verification, and six Valgrind
clean summaries. Instrument limits are recorded in `PROPOSAL.md` §10 and in
O3c's info line.

## Deviations and limitations

- **4095-length directory path arithmetic**: the charter's `"./"` x 2046 +
  `"o3_dir"` is 4098 bytes; the fixture uses `"./"` x 2044 + `"o3_dir/"` for
  the 4095 directory path and `"./"` x 2045 + `"o3_dir"` for 4096. The stat
  fixture uses `"./"` x 2044 + `"o3_file"` for 4095 and an extra byte for
  4096. Both 4095 paths succeed; both 4096 paths are rejected.
- **NUL lengths**: buffers hold full `"o3_file\0junk"` and
  `"o3_dir\0junk"`; the fixtures pass `len 11` and `len 10` as stated in the
  charter, both of which include the NUL and the valid prefix.
- **`dir.talma` `osLastError` comparison**: the module compares only with
  literal `0` for the settled end/error branch; the gate rejects any nonzero
  numeric literal comparison.
- **`dir_matrix` heap count**: `MFL 7 7 0` is libc's `DIR` allocation per
  successful `dirOpen`; the gate requires `LIVE == 0` and `MALLOC == FREE` and
  records the count rather than requiring `MFL 0 0 0`.
- **Permission fixtures**: `stat_perm.talma` and `dir_perm.talma` are separate
  fixtures run only on non-root hosts; this host (uid 1000) ran them and
  exited 0.
- **Extra fault arm**: `dir_open_map` is included beyond the named list; all
  fault mutations are match-nonempty `sed` checked with `cmp -s`, and the
  capacity arms tighten the bound rather than removing it, avoiding OOB
  scratch access.
- **Equivalence sources**: `stat_matrix.talma` and `stat_equiv.talma` share
  identical source; `dir_matrix.talma` imports `std/os` for constants and the
  mode argument, while `dir_equiv.talma` uses only old `std/dir` and literal
  expected `d_type` values.
- **Host condition**: `tmpfs` scratch reported known `d_type` (`4`/`8`), so
  the documented `DT_UNKNOWN` fallback is not forced; a host where known
  entries report `DT_UNKNOWN` fails the matrix and would trigger STOP.
- **No files changed outside scope**: no compiler, seed, assembler,
  `std/os`/target file, `std/plat/{io,env}`, old stdlib, collection module,
  `talma_o1`, `talma_o2`, `talma_c1`-`talma_c7`, `talma_build.sh`,
  `docs/TOOL_LANGUAGE_PLAN.md`, `talma_platform/ARC-PROPOSAL.md`,
  `docs/AUDITOR_HANDOVER.md`, `RESULTS.md`, `STATE.md`, benchmark fixture, or
  Fungal file changed.
- **No STOP condition fired**: the o2 seed compiled both modules with the
  settled roots and no surface change; inherited assertions beyond the six
  new-root list lines and labels were unchanged; old/new equivalence compiled
  old sides against unchanged old modules; interposers, heap/Valgrind,
  permission arms, ABI mismatch arms, and every fault arm reached their
  required results; the local gate took 112.41s, below the 15-minute CI
  timeout.
