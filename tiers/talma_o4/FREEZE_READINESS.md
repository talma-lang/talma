# talma_o4 freeze-readiness: portable fallible wrappers over the new platform layer

Built and self-hosting from the `talma_o3` seed, with all inherited c1-c7,
O1a-O1d, O2a-O2d, and O3a-O3d gates and the model corpus green. This is the
as-built record for `talma_o4/PROPOSAL.md` and the `talma_o4` row of
`talma_platform/ARC-PROPOSAL.md` §3.7.

- Source: `talma_o4/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_o3/src/compiler.talma` and its ancestors.
- Parent/frozen seed: `talma_o4/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_o3/frozen.clif` and prior seeds.
- Gate command: `bash talma_o4/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 117.82s,
  within the unchanged 15-minute CI timeout.
- Gate: `talma_o4/check-step.sh`, 11944 lines, 675131 bytes, mode 755, sha256
  `d85961de35f3a833c3c68cf7692624516f49ad19b9089275cf00a4e5ed7d3c4e`,
  `bash -n` clean.
- New portable module: `talma_platform/lib/std/plat/fallible.talma`, 265
  lines, 10256 bytes, sha256
  `491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b`.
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
  `fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7`,
  `stat.talma` sha256
  `8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52`,
  `dir.talma` sha256
  `819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd (Solus) 2.44`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`;
  `Python 3.14.11`; `valgrind-3.28.1`; `id -u` = 1000.

## Baseline verification

```
$ git rev-parse HEAD
e97d20ce9955149e58dec7ccd154f0b7555206bb
$ git status --short
(empty)
$ wc -l talma_o3/src/compiler.talma
12153 talma_o3/src/compiler.talma
$ stat -c '%s %n' talma_o3/src/compiler.talma talma_o3/frozen.clif
626062 talma_o3/src/compiler.talma
1104842 talma_o3/frozen.clif
$ sha256sum talma_o3/frozen.clif talma_o3/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_o3/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_o3/src/compiler.talma
$ ls talma_platform/lib/std/plat
dir.talma
env.talma
io.talma
stat.talma
$ test ! -e talma_platform/lib/std/plat/fallible.talma && test ! -e talma_o4 && echo fallible-o4-absent
fallible-o4-absent
```

Target-root hashes measured at baseline and rechecked in O4a/O4d:

```
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5  talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3  talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6  talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
```

Old stdlib hashes measured at baseline and rechecked in O4a and O4d:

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

Collection hashes measured at baseline and rechecked in O4a and O4d:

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

## Module contract and emitted symbols

`fallible.talma` has one 21-name export form, 11 imports in the settled order,
zero extern/data/bytes forms, 24 defns (21 exports plus `fdInRange`, `hasNul`,
`hasNulGo`), no platform identifiers or hardcoded capacity/errno/mode
literals, 8 `(osPathMax)` call sites and 11 `(osLastError)` call sites, and
two alias-drop binds (one each in `statPathR` and `lstatPathR`). `ptr` appears
on `defn` signature lines and in five `Option ptr` constructor annotation
lines inside `envGetR`; O4a asserts that split.

Measured with the seed-built compiler from `talma_o3/frozen.clif`:

| check | command condition | observed |
|---|---|---|
| standalone `std/plat/fallible` | `B -I talma_platform/lib/targets/linux-glibc-x86_64 -I talma_platform/lib -I talma_collections/lib -I talma_stdlib/lib talma_platform/lib/std/plat/fallible.talma` | exit 0, 137817-byte `.clif` |
| standalone defn symbols | `%D$$fallible$$<name>(` for the 24 defns | all 24 present |
| standalone prelude | filtered emitted `%talma...` functions | `talmaDecRc talmaDropClosure talmaDropString talmaFree talmaIncRc talmaPoison talmaRcDebug talmaRcGuard talmaRcMax talmaStrByte talmaStrCopy talmaStrPoisonTail ` (no format/view/utf8 prelude) |
| imported symbols | standalone `.clif` | `std_2fos` (`osPathMax`, `osLastError`, `osRead`, `osWrite`, `osOpen`, `osClose`, `osGetenv`, `osCopyScratch`, `osStatCall`, `osOpendir`, `osReaddir`, `osClosedir`), `std_2fargs`, `std_2fbytes`, `std_2fpath`, `std_2fplat_2f{io,env,stat,dir}`, c1 `Option`/`Result`/`Error` constructors, `MkStat`, and `%talmaDropT$$std_2fplat_2fstat$$Stat` |
| fixture imported symbols | all nine fixture `.clif` files | `%D$$std_2fplat_2ffallible$$<wrapper>(` for the wrappers each fixture calls, plus `%D$$std_2fos$$...` and `%D$$std_2fplat_2f...` symbols |
| standalone defn symbols list | — | `argCountR`, `argIntoR`, `closeFdR`, `dirCloseR`, `dirNextIntoR`, `dirOpenR`, `envGetIntoR`, `envGetR`, `fdInRange`, `hasNul`, `hasNulGo`, `lstatPathR`, `openAppendR`, `openCreateR`, `openReadR`, `pathBaseR`, `pathDirR`, `pathJoinR`, `pathNormalizeR`, `pathToCStringR`, `readOnceR`, `statPathR`, `stringToBytesR`, `writeAllR` |

The wrapper signatures, precheck orders, new-layer calls, errno capture
positions, nested `Result` mappings, and `Stat` alias-drop shape are recorded
in `PROPOSAL.md` §3 and checked by O4a and the fault arms below.

## Gate evidence

`bash talma_o4/check-step.sh` ran from the repository root in 117.82s and
exited 0 with final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, C1-C6, C7, O1a-O1d, O2a-O2d, and O3a-O3d
all passed unchanged. The O4 block printed (ANSI color escapes omitted):

```
  (O4a) o4 portable fallible: root, contracts, standalone, fixtures, before-failing(O4a) new-root eight-file set/hashes, old-root hashes/lists, contract (21 exports/11 imports in order/24 defns/zero extern-data-bytes/no platform identifiers/errno or mode literals/osPathMax 8 sites/osLastError 11 sites/alias-drop bind), base-prelude standalone and imported symbols, all nine fixtures compile, use_fallible exit 0, imported fallible/std_2fos/std_2fplat symbols ok
(O4a before-failing use_fallible no_platform) tier11: <repo>/talma_o4/test/use_fallible.talma:1:1: module not found: module search: std/plat/fallible searched: <repo>/talma_o4/test/ <repo>/talma_platform/lib/targets/linux-glibc-x86_64 <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O4a before-failing use_fallible old_roots) tier11: <repo>/talma_o4/test/use_fallible.talma:1:1: module not found: module search: std/plat/fallible searched: <repo>/talma_o4/test/ <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O4a before-failing use_fallible empty) tier11: <repo>/talma_o4/test/use_fallible.talma:1:1: module not found: module search: std/plat/fallible searched: <repo>/talma_o4/test/ /tmp/talma-t16i-step-VCdwob/o4_emptyI
ok
  (O4b) matrices, forced dir errors, heap, Stat drop, Valgrind, fire-on-fault arms(O4b) fplat_args_bytes normal exit 0
(O4b) fplat_io normal exit 0
(O4b) fplat_env normal exit 0
(O4b) fplat_path normal exit 0
(O4b) fplat_stat normal exit 0
(O4b) fplat_dir normal exit 0
(O4b direrr r) DIRERR r 1 (fixture verified Err IoError 13 = osErrnoAcces and osLastError 13)
(O4b direrr c) DIRERR c 1 (fixture verified Err IoError 5 = osErrnoEio and osLastError 5)
(O4b) fplat_args_bytes MFL: MFL 35 35 0
(O4b) fplat_io MFL: MFL 94 94 0
(O4b) fplat_env MFL: MFL 68 68 0
(O4b) fplat_path MFL: MFL 74 74 0
(O4b) fplat_stat MFL: MFL 36 36 0
(O4b) fplat_dir MFL: MFL 118 118 0
(O4b fault stat_drop) fplat_stat fired rc=0 LIVE=1
valgrind valgrind-3.28.1 clean on fplat_io (==16001== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fplat_env (==16011== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fplat_path (==16021== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fplat_stat (==16031== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fplat_dir (==16041== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
(O4b fault argcount_sentinel) fplat_args_bytes failed rc=1 under mutation
(O4b fault arginto_out_of_range) fplat_args_bytes failed rc=1 under mutation
(O4b fault bytes_invalid_arg) fplat_args_bytes failed rc=1 under mutation
(O4b fault readonce_fd_range) fplat_io failed rc=1 under mutation
(O4b fault readonce_io_err) fplat_io failed rc=1 under mutation
(O4b fault readonce_eof) fplat_io failed rc=1 under mutation
(O4b fault write_fd_range) fplat_io failed rc=1 under mutation
(O4b fault write_err) fplat_io failed rc=1 under mutation
(O4b fault openread_mapping) fplat_io failed rc=1 under mutation
(O4b fault openread_nul_order) fplat_io failed rc=1 under mutation
(O4b fault openread_nul_scan) fplat_io failed rc=1 under mutation
(O4b fault openread_len_cap) fplat_io failed rc=1 under mutation
(O4b fault opencreate_precheck) fplat_io failed rc=1 under mutation
(O4b fault openappend_mapping) fplat_io failed rc=1 under mutation
(O4b fault closefd_fd_range) fplat_io failed rc=1 under mutation
(O4b fault closefd_err) fplat_io failed rc=1 under mutation
(O4b fault envget_name_rules) fplat_env failed rc=1 under mutation
(O4b fault envget_nul_scan) fplat_env failed rc=1 under mutation
(O4b fault envget_len_cap) fplat_env failed rc=1 under mutation
(O4b fault envget_unset) fplat_env failed rc=1 under mutation
(O4b fault envin_name_rules) fplat_env failed rc=1 under mutation
(O4b fault envin_nul_scan) fplat_env failed rc=1 under mutation
(O4b fault envin_len_map) fplat_env failed rc=1 under mutation
(O4b fault envin_unset) fplat_env failed rc=1 under mutation
(O4b fault envin_empty) fplat_env failed rc=1 under mutation
(O4b fault envin_cap_err) fplat_env failed rc=1 under mutation
(O4b fault pathjoin_mapping) fplat_path failed rc=1 under mutation
(O4b fault pathnorm_invalid_map) fplat_path failed rc=1 under mutation
(O4b fault pathbase_cap_map) fplat_path failed rc=1 under mutation
(O4b fault pathdir_nul_map) fplat_path failed rc=1 under mutation
(O4b fault pathtocstr_success) fplat_path failed rc=1 under mutation
(O4b fault stat_status) fplat_stat failed rc=1 under mutation
(O4b fault stat_nul_scan) fplat_stat failed rc=1 under mutation
(O4b fault stat_len_cap) fplat_stat failed rc=1 under mutation
(O4b fault stat_precheck) fplat_stat failed rc=1 under mutation
(O4b fault lstat_len_cap) fplat_stat failed rc=1 under mutation
(O4b fault diropen_nul_scan) fplat_dir failed rc=1 under mutation
(O4b fault diropen_len_cap) fplat_dir failed rc=1 under mutation
(O4b fault diropen_mapping) fplat_dir failed rc=1 under mutation
(O4b fault dir_handle_order) fplat_dir failed rc=1 under mutation
(O4b fault dir_handle_weaken) fplat_dir failed rc=1 under mutation
(O4b fault dir_out_cap) fplat_dir failed rc=1 under mutation
(O4b fault dir_end) fplat_dir failed rc=4 under mutation
(O4b fault dir_cap) fplat_dir failed rc=1 under mutation
(O4b fault dir_err) fplat_dir mode r failed rc=1 under mutation
(O4b fault dirclose_handle) fplat_dir failed rc=1 under mutation
(O4b fault dirclose_success) fplat_dir failed rc=1 under mutation
(O4b fault dirclose_err) fplat_dir mode c failed rc=1 under mutation
(O4b fault errno_readonce) fplat_io failed rc=1 under mutation
(O4b fault errno_write) fplat_io failed rc=1 under mutation
(O4b fault errno_openread) fplat_io failed rc=1 under mutation
(O4b fault errno_openappend) fplat_io failed rc=1 under mutation
(O4b fault errno_closefd) fplat_io failed rc=1 under mutation
(O4b fault errno_stat) fplat_stat failed rc=1 under mutation
(O4b fault errno_lstat) fplat_stat failed rc=1 under mutation
(O4b fault errno_diropen) fplat_dir failed rc=1 under mutation
(O4b fault errno_dirnext) fplat_dir mode r failed rc=1 under mutation
(O4b fault errno_dirclose) fplat_dir mode c failed rc=1 under mutation
ok
  (O4c) matrix runs, old/new equivalence, diagnostics(O4c) six matrices normal exit 0: 21 wrappers covered over success and every settled sentinel/status arm (args/bytes success+OutOfRange+InvalidArgument+InsufficientCapacity; io create/write/append/read/EOF/close, ENOENT 2, EBADF 9, invalid handles, capacity 4096, NUL order, output untouched, writeAll buf-0 n-0 order; env unset/empty/value/long, NUL/4096 order, cap boundaries, output sentinel untouched; path five wrappers success/sentinels; stat success/missing ENOENT 2/prechecks; dir drain/end/cap-0/cap-2/cap-9/cap-255/invalid handles/missing ENOENT 2)
(O4c) fplat_equiv_ioenv new/old exit 0/0 stdout equal (0 bytes, empty) file eq_iofile equal (5 bytes)
(O4c) fplat_equiv_fs new/old exit 0/0 stdout equal (0 bytes, empty)
(O4c) coverage/limits: matrices/equivalence compare old/new wrapper behavior on the baseline target; errno read from std/os immediately after the failing new-layer call; forced interposers force libc failure behavior without testing the kernel; heap interposer counts malloc/free and cannot attribute field leaks; Valgrind cannot see RC imbalance that nets to zero; Stat cells allocate per statPathR/lstatPathR call on success and error and drop via synthesized walker/alias bind; writeAllR zero-progress errno limit retained; envGetR/envGetIntoR do not read errno; single-threaded boundary scratch; second target/CI matrix/closure remain o5/o6
ok
  (O4d) identity, fixed point, hashes, policies     (O4d) o4/o3 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root eight-file set/hashes ok
ok
all checks passed (.clif size: 1104842 bytes)
```

**Before-failing diagnostics.** `use_fallible.talma` failed to compile under
target + old roots without the platform root, under old roots only, and under
an empty root, with `module not found` naming `std/plat/fallible`. Verbatim
lines are in the O4a portion of the gate output above.

**Forced libc errors, heap, Valgrind, and `stat_drop`.** Measured lines from
the O4b portion:

```
(O4b direrr r) DIRERR r 1 (fixture verified Err IoError 13 = osErrnoAcces and osLastError 13)
(O4b direrr c) DIRERR c 1 (fixture verified Err IoError 5 = osErrnoEio and osLastError 5)
(O4b) fplat_args_bytes MFL: MFL 35 35 0
(O4b) fplat_io MFL: MFL 94 94 0
(O4b) fplat_env MFL: MFL 68 68 0
(O4b) fplat_path MFL: MFL 74 74 0
(O4b) fplat_stat MFL: MFL 36 36 0
(O4b) fplat_dir MFL: MFL 118 118 0
(O4b fault stat_drop) fplat_stat fired rc=0 LIVE=1
valgrind valgrind-3.28.1 clean on fplat_io (==16001== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fplat_env (==16011== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fplat_path (==16021== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fplat_stat (==16031== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fplat_dir (==16041== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
```

**Old/new equivalence.** Measured lines:

```
(O4c) fplat_equiv_ioenv new/old exit 0/0 stdout equal (0 bytes, empty) file eq_iofile equal (5 bytes)
(O4c) fplat_equiv_fs new/old exit 0/0 stdout equal (0 bytes, empty)
```

**Fire-on-fault arms.** Each arm mutated a scratch copy of
`std/plat/fallible.talma` with a match-nonempty `sed` expression (verified by
`cmp -s` against the original), compiled the named fixture against the scratch
root, and required the fixture to fail (nonzero exit or compile failure; all
58 ran and failed at runtime). Mutation and measured result:

| fault | fixture | mode | mutation | measured result |
|---|---|---|---|---|
| `argcount_sentinel` | `fplat_args_bytes` | - | `/^(defn argCountR /,/^(defn argIntoR /s/(if (icmpEq r -2)/(if (icmpEq r -3)/` | fplat_args_bytes failed rc=1 under mutation |
| `arginto_out_of_range` | `fplat_args_bytes` | - | `/^(defn argIntoR /,/^(defn stringToBytesR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fplat_args_bytes failed rc=1 under mutation |
| `bytes_invalid_arg` | `fplat_args_bytes` | - | `/^(defn stringToBytesR /,/^(defn readOnceR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fplat_args_bytes failed rc=1 under mutation |
| `readonce_fd_range` | `fplat_io` | - | `/^(defn readOnceR /,/^(defn writeAllR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/` | fplat_io failed rc=1 under mutation |
| `readonce_io_err` | `fplat_io` | - | `/^(defn readOnceR /,/^(defn writeAllR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fplat_io failed rc=1 under mutation |
| `readonce_eof` | `fplat_io` | - | `/^(defn readOnceR /,/^(defn writeAllR /s/(ok i64 Error r)/(ok i64 Error (if (icmpEq r 0) 1 r))/` | fplat_io failed rc=1 under mutation |
| `write_fd_range` | `fplat_io` | - | `/^(defn writeAllR /,/^(defn openReadR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/` | fplat_io failed rc=1 under mutation |
| `write_err` | `fplat_io` | - | `/^(defn writeAllR /,/^(defn openReadR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fplat_io failed rc=1 under mutation |
| `openread_mapping` | `fplat_io` | - | `/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpLt fd 0)/(if 0/` | fplat_io failed rc=1 under mutation |
| `openread_nul_order` | `fplat_io` | - | `/^(defn openReadR /,/^(defn openCreateR /s/(icmpEq (hasNul path len) 1)/(iand (icmpEq (hasNul path len) 1) (icmpLt len (osPathMax)))/` | fplat_io failed rc=1 under mutation |
| `openread_nul_scan` | `fplat_io` | - | `/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpEq (hasNul path len) 1)/(if 0/` | fplat_io failed rc=1 under mutation |
| `openread_len_cap` | `fplat_io` | - | `/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpGe len (osPathMax))/(if 0/` | fplat_io failed rc=1 under mutation |
| `opencreate_precheck` | `fplat_io` | - | `/^(defn openCreateR /,/^(defn openAppendR /s/(if (icmpGe len (osPathMax))/(if 0/` | fplat_io failed rc=1 under mutation |
| `openappend_mapping` | `fplat_io` | - | `/^(defn openAppendR /,/^(defn closeFdR /s/(if (icmpLt fd 0)/(if 0/` | fplat_io failed rc=1 under mutation |
| `closefd_fd_range` | `fplat_io` | - | `/^(defn closeFdR /,/^(defn envGetR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/` | fplat_io failed rc=1 under mutation |
| `closefd_err` | `fplat_io` | - | `/^(defn closeFdR /,/^(defn envGetR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fplat_io failed rc=1 under mutation |
| `envget_name_rules` | `fplat_env` | - | `/^(defn envGetR /,/^(defn envGetIntoR /s/(icmpLe nameLen 0)/(icmpLe nameLen -99)/` | fplat_env failed rc=1 under mutation |
| `envget_nul_scan` | `fplat_env` | - | `/^(defn envGetR /,/^(defn envGetIntoR /s/(if (icmpEq (hasNul name nameLen) 1)/(if 0/` | fplat_env failed rc=1 under mutation |
| `envget_len_cap` | `fplat_env` | - | `/^(defn envGetR /,/^(defn envGetIntoR /s/(if (icmpGe nameLen (osPathMax))/(if 0/` | fplat_env failed rc=1 under mutation |
| `envget_unset` | `fplat_env` | - | `/^(defn envGetR /,/^(defn envGetIntoR /s/(ok (Option ptr) Error (none ptr))/(ok (Option ptr) Error (some ptr 0))/` | fplat_env failed rc=1 under mutation |
| `envin_name_rules` | `fplat_env` | - | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(icmpEq nameLen 0)/(icmpEq nameLen -99)/` | fplat_env failed rc=1 under mutation |
| `envin_nul_scan` | `fplat_env` | - | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(if (icmpEq (hasNul name nameLen) 1)/(if 0/` | fplat_env failed rc=1 under mutation |
| `envin_len_map` | `fplat_env` | - | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(err (Option i64) Error (insufficientCapacity))/(err (Option i64) Error (embeddedNul))/` | fplat_env failed rc=1 under mutation |
| `envin_unset` | `fplat_env` | - | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(ok (Option i64) Error (none i64))/(ok (Option i64) Error (some i64 0))/` | fplat_env failed rc=1 under mutation |
| `envin_empty` | `fplat_env` | - | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(ok (Option i64) Error (some i64 0))/(ok (Option i64) Error (none i64))/` | fplat_env failed rc=1 under mutation |
| `envin_cap_err` | `fplat_env` | - | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/` | fplat_env failed rc=1 under mutation |
| `pathjoin_mapping` | `fplat_path` | - | `/^(defn pathJoinR /,/^(defn pathNormalizeR /s/(err i64 Error (embeddedNul))/(err i64 Error (invalidArgument))/` | fplat_path failed rc=1 under mutation |
| `pathnorm_invalid_map` | `fplat_path` | - | `/^(defn pathNormalizeR /,/^(defn pathBaseR /s/(err i64 Error (invalidArgument))/(err i64 Error (embeddedNul))/` | fplat_path failed rc=1 under mutation |
| `pathbase_cap_map` | `fplat_path` | - | `/^(defn pathBaseR /,/^(defn pathDirR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/` | fplat_path failed rc=1 under mutation |
| `pathdir_nul_map` | `fplat_path` | - | `/^(defn pathDirR /,/^(defn pathToCStringR /s/(if (icmpEq r -2)/(if (icmpEq r -99)/` | fplat_path failed rc=1 under mutation |
| `pathtocstr_success` | `fplat_path` | - | `/^(defn pathToCStringR /,/^(defn statPathR /s/(ok i64 Error r)/(ok i64 Error (isub r 1))/` | fplat_path failed rc=1 under mutation |
| `stat_status` | `fplat_stat` | - | `/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpEq st 0)/(if (icmpEq st -1)/` | fplat_stat failed rc=1 under mutation |
| `stat_nul_scan` | `fplat_stat` | - | `/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpEq (hasNul path len) 1)/(if 0/` | fplat_stat failed rc=1 under mutation |
| `stat_len_cap` | `fplat_stat` | - | `/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpGe len (osPathMax))/(if 0/` | fplat_stat failed rc=1 under mutation |
| `stat_precheck` | `fplat_stat` | - | `/^(defn statPathR /,/^(defn lstatPathR /s/(icmpLt len 0)/(icmpLt len -99)/` | fplat_stat failed rc=1 under mutation |
| `lstat_len_cap` | `fplat_stat` | - | `/^(defn lstatPathR /,/^(defn dirOpenR /s/(if (icmpGe len (osPathMax))/(if 0/` | fplat_stat failed rc=1 under mutation |
| `diropen_nul_scan` | `fplat_dir` | - | `/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpEq (hasNul path len) 1)/(if 0/` | fplat_dir failed rc=1 under mutation |
| `diropen_len_cap` | `fplat_dir` | - | `/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpGe len (osPathMax))/(if 0/` | fplat_dir failed rc=1 under mutation |
| `diropen_mapping` | `fplat_dir` | - | `/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpLt h 0)/(if 0/` | fplat_dir failed rc=1 under mutation |
| `dir_handle_order` | `fplat_dir` | - | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpLe d 0)/(if (iand (icmpLe d 0) (icmpNe out 0))/` | fplat_dir failed rc=1 under mutation |
| `dir_handle_weaken` | `fplat_dir` | - | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpLe d 0)/(if 0/` | fplat_dir failed rc=1 under mutation |
| `dir_out_cap` | `fplat_dir` | - | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (ior (icmpEq out 0) (icmpLt cap 0))/(if 0/` | fplat_dir failed rc=1 under mutation |
| `dir_end` | `fplat_dir` | - | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fplat_dir failed rc=4 under mutation |
| `dir_cap` | `fplat_dir` | - | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/` | fplat_dir failed rc=1 under mutation |
| `dir_err` | `fplat_dir` | mode r | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -2)/(if (icmpEq r -99)/` | fplat_dir mode r failed rc=1 under mutation |
| `dirclose_handle` | `fplat_dir` | - | `/^(defn dirCloseR /,$s/(if (icmpLe d 0)/(if 0/` | fplat_dir failed rc=1 under mutation |
| `dirclose_success` | `fplat_dir` | - | `/^(defn dirCloseR /,$s/(ok i64 Error 0)/(ok i64 Error 1)/` | fplat_dir failed rc=1 under mutation |
| `dirclose_err` | `fplat_dir` | mode c | `/^(defn dirCloseR /,$s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fplat_dir mode c failed rc=1 under mutation |
| `errno_readonce` | `fplat_io` | - | `/^(defn readOnceR /,/^(defn writeAllR /s/(ioError (osLastError))/(ioError 0)/` | fplat_io failed rc=1 under mutation |
| `errno_write` | `fplat_io` | - | `/^(defn writeAllR /,/^(defn openReadR /s/(ioError (osLastError))/(ioError 0)/` | fplat_io failed rc=1 under mutation |
| `errno_openread` | `fplat_io` | - | `/^(defn openReadR /,/^(defn openCreateR /s/(ioError (osLastError))/(ioError 0)/` | fplat_io failed rc=1 under mutation |
| `errno_openappend` | `fplat_io` | - | `/^(defn openAppendR /,/^(defn closeFdR /s/(ioError (osLastError))/(ioError 0)/` | fplat_io failed rc=1 under mutation |
| `errno_closefd` | `fplat_io` | - | `/^(defn closeFdR /,/^(defn envGetR /s/(ioError (osLastError))/(ioError 0)/` | fplat_io failed rc=1 under mutation |
| `errno_stat` | `fplat_stat` | - | `/^(defn statPathR /,/^(defn lstatPathR /s/(ioError (osLastError))/(ioError 0)/` | fplat_stat failed rc=1 under mutation |
| `errno_lstat` | `fplat_stat` | - | `/^(defn lstatPathR /,/^(defn dirOpenR /s/(ioError (osLastError))/(ioError 0)/` | fplat_stat failed rc=1 under mutation |
| `errno_diropen` | `fplat_dir` | - | `/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(ioError (osLastError))/(ioError 0)/` | fplat_dir failed rc=1 under mutation |
| `errno_dirnext` | `fplat_dir` | mode r | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(ioError (osLastError))/(ioError 0)/` | fplat_dir mode r failed rc=1 under mutation |
| `errno_dirclose` | `fplat_dir` | mode c | `/^(defn dirCloseR /,$s/(ioError (osLastError))/(ioError 0)/` | fplat_dir mode c failed rc=1 under mutation |

`stat_drop` is the separate heap arm above (mutation
`(let old (if (icmpEq 1 1) s s)` -> `(let _ 0` in `statPathR`).

**Inherited gate preservation.** `diff -u talma_o3/check-step.sh
talma_o4/check-step.sh` has 8 hunks: `SRC`/`PARENT_FROZEN`, header and steps
(1)-(8)/(5) labels, the six new-root file-list line extensions (`O1a`, `O1d`,
`O2a`, `O2d`, `O3a`, `O3d`), the four `std/plat` tree-line extensions (`O2a`,
`O2d`, `O3a`, `O3d`), and the appended O4a-O4d block in the last hunk. The
non-appended portion of the diff is:

```diff
--- talma_o3/check-step.sh	2026-12-19 23:56:16.610743169 +0100
+++ talma_o4/check-step.sh	2026-12-20 00:05:16.637303882 +0100
@@ -45,8 +45,8 @@
 
 ROOT=$(cd "$(dirname "$0")/.." && pwd)
 ASM="$ROOT/assembler/target/release/talma_assembler"
-SRC="$ROOT/talma_o3/src/compiler.talma"
-PARENT_FROZEN="$ROOT/talma_o2/frozen.clif"
+SRC="$ROOT/talma_o4/src/compiler.talma"
+PARENT_FROZEN="$ROOT/talma_o3/frozen.clif"
 
 for f in "$ASM" "$SRC" "$PARENT_FROZEN"; do
   [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
@@ -60,46 +60,46 @@
 fail() { printf '\033[31mFAIL\033[0m\n'; echo "$1" >&2; exit 1; }
 info() { printf '\033[33m%s\033[0m\n' "$1"; }
 
-echo "talma_o3 step check (portable std/plat/stat and std/plat/dir; bootstrap from talma_o2/frozen.clif)"
+echo "talma_o4 step check (portable std/plat/fallible; bootstrap from talma_o3/frozen.clif)"
 
 # T23 is layout-identical to T22 — no migration. T22.A builds directly from the
 # parent frozen seed and emits T23 source. (Steps 1-8 are the standard build
 # chain + fixed point; the inherited gates 9-23 are regression guards; the T23
 # feature gates 24a-h follow.)
 
-step "(1) build P (o2) from talma_o2/frozen.clif"
-"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on talma_o2/frozen.clif"
+step "(1) build P (o3) from talma_o3/frozen.clif"
+"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on talma_o3/frozen.clif"
 cc -o "$SCRATCH/P" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "cc P"
 ok
 
-step "(2) P (o2) emits o3 source -> clif_A"
+step "(2) P (o3) emits o4 source -> clif_A"
 "$SCRATCH/P" < "$SRC" > "$SCRATCH/clif_A" 2>"$SCRATCH/err"
 [ -s "$SCRATCH/clif_A" ] || fail "clif_A empty: $(cat $SCRATCH/err | head -3)"
 ok
 
-step "(3) build A (o3) from clif_A"
+step "(3) build A (o4) from clif_A"
 "$ASM" "$SCRATCH/clif_A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "assembler on clif_A"
 cc -o "$SCRATCH/A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "cc A"
 ok
 
-step "(4) A (o3) emits o3 source -> clif_B"
+step "(4) A (o4) emits o4 source -> clif_B"
 "$SCRATCH/A" < "$SRC" > "$SCRATCH/clif_B" 2>"$SCRATCH/err"
 [ -s "$SCRATCH/clif_B" ] || fail "clif_B empty: $(cat $SCRATCH/err | head -3)"
 ok
 
 step "(5) clif_A == clif_B (signal, not a gate)"
 if cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B"; then
-  info "same (EXPECTED for o3 — compiler source unchanged from o2; parent==child fixed point, blind to module/library-only code)"
+  info "same (EXPECTED for o4 — compiler source unchanged from o3; parent==child fixed point, blind to module/library-only code)"
 else
-  info "differ (investigate — a compiler-source construct hit a changed o2 emit path; fixed-point expectation violated)"
+  info "differ (investigate — a compiler-source construct hit a changed o3 emit path; fixed-point expectation violated)"
 fi
 
-step "(6) build B (o3) from clif_B"
+step "(6) build B (o4) from clif_B"
 "$ASM" "$SCRATCH/clif_B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "assembler on clif_B"
 cc -o "$SCRATCH/B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "cc B"
 ok
 
-step "(7) B (o3) emits o3 source -> clif_C"
+step "(7) B (o4) emits o4 source -> clif_C"
 "$SCRATCH/B" < "$SRC" > "$SCRATCH/clif_C"
 ok
 
@@ -8835,7 +8835,7 @@
 O1TARGETS=$(ls "$O1LIB/targets" | sort | tr '\n' ' ')
 [ "$O1TARGETS" = "linux-glibc-x86_64 " ] || fail "(O1a) talma_platform/lib/targets entries differ: $O1TARGETS"
 O1NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O1NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O1NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O1a) new-root file set differs: $O1NEWFILES"
 printf 'linux-glibc-x86_64\n' | cmp -s - "$O1TARGET/target-id" \
   || fail "(O1a) target-id content differs from one line linux-glibc-x86_64"
@@ -9487,7 +9487,7 @@
 [ "$O1COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
   || fail "(O1d) collection module set differs: $O1COLMOD"
 O1NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O1NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O1NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O1d) new-root file set differs: $O1NEWFILES"
 O1TARGETS=$(ls "$O1LIB/targets" | sort | tr '\n' ' ')
 [ "$O1TARGETS" = "linux-glibc-x86_64 " ] || fail "(O1d) target root set differs: $O1TARGETS"
@@ -9608,9 +9608,9 @@
 O2STDTREE=$(ls "$O2LIB/std" | sort | tr '\n' ' ')
 [ "$O2STDTREE" = "plat " ] || fail "(O2a) talma_platform/lib/std entries differ: $O2STDTREE"
 O2PLATTREE=$(ls "$O2LIB/std/plat" | sort | tr '\n' ' ')
-[ "$O2PLATTREE" = "dir.talma env.talma io.talma stat.talma " ] || fail "(O2a) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
+[ "$O2PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O2a) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
 O2NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O2NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O2NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O2a) new-root file set differs: $O2NEWFILES"
 if command -v sha256sum >/dev/null 2>&1; then
   while read -r want file; do
@@ -10341,12 +10341,12 @@
 [ "$O2COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
   || fail "(O2d) collection module set differs: $O2COLMOD"
 O2NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O2NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O2NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O2d) new-root file set differs: $O2NEWFILES"
 O2STDTREE=$(ls "$O2LIB/std" | sort | tr '\n' ' ')
 [ "$O2STDTREE" = "plat " ] || fail "(O2d) talma_platform/lib/std entries differ: $O2STDTREE"
 O2PLATTREE=$(ls "$O2LIB/std/plat" | sort | tr '\n' ' ')
-[ "$O2PLATTREE" = "dir.talma env.talma io.talma stat.talma " ] || fail "(O2d) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
+[ "$O2PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O2d) talma_platform/lib/std/plat entries differ: $O2PLATTREE"
 info "(O2d) o2/o1 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root five-file set/hashes ok"
 ok
 # ===========================================================================
@@ -10496,9 +10496,9 @@
 O3STDTREE=$(ls "$O3LIB/std" | sort | tr '\n' ' ')
 [ "$O3STDTREE" = "plat " ] || fail "(O3a) talma_platform/lib/std entries differ: $O3STDTREE"
 O3PLATTREE=$(ls "$O3LIB/std/plat" | sort | tr '\n' ' ')
-[ "$O3PLATTREE" = "dir.talma env.talma io.talma stat.talma " ] || fail "(O3a) talma_platform/lib/std/plat entries differ: $O3PLATTREE"
+[ "$O3PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O3a) talma_platform/lib/std/plat entries differ: $O3PLATTREE"
 O3NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O3NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O3NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O3a) new-root file set differs: $O3NEWFILES"
 printf 'linux-glibc-x86_64\n' | cmp -s - "$O3TARGET/target-id" \
   || fail "(O3a) target-id content differs from one line linux-glibc-x86_64"
@@ -11144,14 +11144,801 @@
 [ "$O3COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
   || fail "(O3d) collection module set differs: $O3COLMOD"
 O3NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O3NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O3NEWFILES" = "talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O3d) new-root file set differs: $O3NEWFILES"
 O3STDTREE=$(ls "$O3LIB/std" | sort | tr '\n' ' ')
 [ "$O3STDTREE" = "plat " ] || fail "(O3d) talma_platform/lib/std entries differ: $O3STDTREE"
 O3PLATTREE=$(ls "$O3LIB/std/plat" | sort | tr '\n' ' ')
-[ "$O3PLATTREE" = "dir.talma env.talma io.talma stat.talma " ] || fail "(O3d) talma_platform/lib/std/plat entries differ: $O3PLATTREE"
+[ "$O3PLATTREE" = "dir.talma env.talma fallible.talma io.talma stat.talma " ] || fail "(O3d) talma_platform/lib/std/plat entries differ: $O3PLATTREE"
 O3TARGETS=$(ls "$O3LIB/targets" | sort | tr '\n' ' ')
 [ "$O3TARGETS" = "linux-glibc-x86_64 " ] || fail "(O3d) talma_platform/lib/targets entries differ: $O3TARGETS"
 info "(O3d) o3/o2 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root seven-file set/hashes ok"
 ok
```

The remainder of the last hunk is the appended O4a-O4d block before the final
size line. All other inherited c1-c7, O1, O2, and O3 assertions, list strings,
hash lists, policy blocks, and the model corpus call are unchanged.

**Identity checks.** `cmp -s` exits 0 for `talma_o4/src/compiler.talma` vs
`talma_o3/src/compiler.talma` and for `talma_o4/frozen.clif` vs
`talma_o3/frozen.clif`; gate (5) and gate (8) match; `talma_o4/frozen.clif`
equals converged `clif_B`; seed size 1104842 and sha256 `390b27a0...`; source
sha256 `f0b7c6ac...`; own clif has zero prelude functions; compiler source has
no top-level `use`/`export`; seed self-reproduction equals
`talma_o4/frozen.clif`; old eight/ten hashes and module sets match; new-root
set is exactly the eight files with the eight hashes in O4a/O4d;
`talma_platform/lib/std/plat` contains `dir.talma`, `env.talma`,
`fallible.talma`, `io.talma`, `stat.talma`; `talma_platform/lib/std` contains
only `plat`; `talma_platform/lib/targets` contains only `linux-glibc-x86_64`.

## Fixture records

All fixtures are committed text; no binaries are committed.

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/fplat_args_bytes.talma` | 133 | 6044 | `cd59b1b49091a7d3f79e72a4aa0c4d74feebc78b1156f1d7d8cde5192c0c2e92` |
| `test/fplat_dir.talma` | 389 | 13781 | `037f2f27fd81f25a4a9635013bb601ed4ef97b4ae4281bc55d628a3f65e0ad17` |
| `test/fplat_env.talma` | 186 | 7877 | `14092fae0dc96cddf278ad42ac2bffd1f557d52117ec44f08aa8d98c0733244c` |
| `test/fplat_equiv_fs.talma` | 426 | 18172 | `7c8762c492442a7e4ad7b1e06a0b5d1e55a1db8b5fd7b49597ddb8fedccd4093` |
| `test/fplat_equiv_ioenv.talma` | 253 | 13978 | `017c7977ec39efc551b5b4afb338ecdcb6e6041ca4e746fb1dc4f509eb575f2c` |
| `test/fplat_io.talma` | 219 | 9186 | `7b94722786ace4ca0b1438b01925bdf2f33741b818b332f6988a13031469f22d` |
| `test/fplat_path.talma` | 253 | 11163 | `d96a61e3067856d541bcc1ab2dc782735bdbe4fc0f07cdda78614e8fbfe7fc70` |
| `test/fplat_stat.talma` | 127 | 4083 | `0db4109f9847579fcc40f7a7c4bd20efed6dc11e67206304fe62dda4dbb39d56` |
| `test/use_fallible.talma` | 38 | 935 | `b1a8abc506cf1ecc5da0afc606c201b5cfe998f2055177bc04bc955db955354d` |

## What the o4 gate can and cannot see

The gate sees the module contract shapes, standalone compile symbols and
prelude set, imported fallible/new-layer/`std/os` symbols in all nine fixture
clifs, six matrices over all 21 wrappers and their settled sentinel/status
arms, old/new wrapper behavior on the baseline target with equal stdout and
equal file side effect, forced libc `readdir` EACCES 13 and `closedir` EIO 5
modes with fixture-verified `Err (IoError ...)` and `osLastError`, libc
`malloc`/`free` balance and live counts across all six matrices, the
`Stat`-drop fire-on-fault (`LIVE=1`), Valgrind memory errors and leaks on five
fixtures, before-failing module absence, and all 58 match-nonempty fault arms
including ten errno-capture arms. It cannot see kernel behavior beyond the
host scratch filesystem, libc internal allocation attribution, field-level
leaks beyond the interposer's call count, RC imbalance that nets to zero,
threads sharing the single boundary scratch, second-target layout or
execution, compiler/assembler/driver target selection, CI matrix/closure, or
closed-handle reuse after close.

## Measurements and limits

`talma_o4` makes no performance claim. No benchmark was rerun and no
`RESULTS.md` was added. Derived complexity and allocation are in
`PROPOSAL.md` §5. Measured functional evidence is the O4 gate output above:
`MFL 35 35 0`, `94 94 0`, `68 68 0`, `74 74 0`, `36 36 0`, and `118 118 0`
across the six matrices; `stat_drop` `LIVE=1`; `DIRERR r 1` and `DIRERR c 1`
with errno 13/5 verification; equivalence exit 0/0 with equal empty stdout and
equal 5-byte output file; and five Valgrind clean summaries. Instrument limits
are recorded in `PROPOSAL.md` §10 and in O4c's info line.

## Deviations and limitations

- **`ptr` outside signature lines.** The settled `envGetR` return type
  `(Result (Option ptr) Error)` requires `Option ptr` constructor type
  arguments inside the body, so five non-signature lines mention `ptr` in
  `envGetR`. O4a rejects `ptr` outside `defn` signature lines and those
  constructor annotation lines, and requires the non-signature count to be
  exactly 5.
- **`envin_len` precheck masking.** Disabling the `envGetIntoR` `nameLen >=
  osPathMax` precheck is masked by `std/plat/env.envGetInto` returning `-3`
  for the same bound; the gate uses `envin_len_map` (mapped variant) plus
  `envget_len_cap` (unmasked on `envGetR`); both fire.
- **Capacity arms avoid out-of-bounds copies.** Capacity fault arms disable
  prechecks or tighten the bound to reject 4095; fixtures test the 4095 valid
  path and 4096 rejected path with buffers of the stated sizes, and all arms
  fire.
- **`stat_drop` LIVE value.** The gate run reports `LIVE=1`; an independent
  `/tmp` probe of the same mutation reported `LIVE=2`. Both are `> 0`; the gate
  asserts `LIVE > 0`.
- **Equivalence fixture split and old-side externs.** `fplat_equiv_ioenv`
  covers 11 wrappers and `fplat_equiv_fs` covers 10 wrappers; both old sides
  use `extern "malloc"`/`extern "free"` and literals so unchanged old roots
  suffice.
- **No o4 permission arm.** `o4_locked/inside` is created 0755; EACCES is
  exercised through the forced interposer mode.
- **Host condition.** Host uid is 1000 and scratch `d_type` values are known
  (`osDtDir`/`osDtReg`); a host reporting `DT_UNKNOWN` for known entries would
  fail the dir matrix and trigger STOP rather than weaken coverage.
- **No files changed outside scope.** No compiler, seed, assembler, `std/os`/
  target file, `std/plat/{io,env,stat,dir}`, old stdlib, collection module,
  `talma_o1`-`talma_o3`, `talma_c1`-`talma_c7`, `talma_build.sh`,
  `docs/TOOL_LANGUAGE_PLAN.md`, `talma_platform/ARC-PROPOSAL.md`,
  `docs/AUDITOR_HANDOVER.md`, `RESULTS.md`, `STATE.md`, benchmark fixture, or
  Fungal file changed.
- **No STOP condition fired.** The o3 seed compiled the module with the
  settled 11 imports and four roots; nested `Result` types and `MkStat`
  matching worked; errno 2/5/9/13 was captured through the new layer without
  changing `std/os` or `std/plat/stat`; old/new equivalence compiled and ran;
  heap, Valgrind, forced modes, and `stat_drop` reached their required
  results; all 58 match-nonempty fault arms fired (plus the separate `stat_drop`
  heap arm); the
  local gate took 117.82s, below the 15-minute CI timeout.
