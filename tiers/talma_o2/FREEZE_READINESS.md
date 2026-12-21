# talma_o2 freeze-readiness: portable stream and environment modules over std/os

Built and self-hosting from the `talma_o1` seed, with all inherited c1-c7 and
O1a-O1d gates and the model corpus green. This is the as-built record for
`talma_o2/PROPOSAL.md` and the `talma_o2` row of
`talma_platform/ARC-PROPOSAL.md` §3.7.

- Source: `talma_o2/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_o1/src/compiler.talma` and its ancestors.
- Parent/frozen seed: `talma_o2/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_o1/frozen.clif` and prior seeds.
- Gate command: `bash talma_o2/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 115.01s,
  within the unchanged 15-minute CI timeout.
- Gate: `talma_o2/check-step.sh`, 10352 lines, 581732 bytes, mode 755, sha256
  `5bc51e565fab1355a34761e4e899e83029691c1a44700bec0e332032c836a77a`,
  `bash -n` clean.
- New portable modules:
  - `talma_platform/lib/std/plat/io.talma`, 84 lines, 2427 bytes, sha256
    `ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6`.
  - `talma_platform/lib/std/plat/env.talma`, 66 lines, 2211 bytes, sha256
    `fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7`.
- Unchanged target root
  `talma_platform/lib/targets/linux-glibc-x86_64/`:
  - `target-id`, 1 line, 19 bytes, sha256
    `b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5`.
  - `std/os.talma`, 150 lines, 9164 bytes, sha256
    `6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3`.
  - `probe/target_abi.c`, 103 lines, 3440 bytes, sha256
    `d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd (Solus) 2.44`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1`; `python3 3.14.11`;
  `valgrind-3.28.1`.

## Baseline verification

```
$ git rev-parse HEAD
f4e8e837d432dfdb99c7d2eed1ff16b8d7db6bda
$ git status --short
(empty)
$ wc -l talma_o1/src/compiler.talma
12153 talma_o1/src/compiler.talma
$ stat -c '%s %n' talma_o1/src/compiler.talma talma_o1/frozen.clif
626062 talma_o1/src/compiler.talma
1104842 talma_o1/frozen.clif
$ sha256sum talma_o1/frozen.clif talma_o1/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_o1/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_o1/src/compiler.talma
$ sha256sum talma_platform/lib/targets/linux-glibc-x86_64/target-id talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5  talma_platform/lib/targets/linux-glibc-x86_64/target-id
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3  talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6  talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
$ ls talma_platform/lib
targets
$ ls talma_platform/lib/std
ls: cannot access 'talma_platform/lib/std': No such file or directory
$ ls talma_o2
ls: cannot access 'talma_o2': No such file or directory
```

Old stdlib hashes measured at baseline and rechecked in O2a and O2d:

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

Collection hashes measured at baseline and rechecked in O2a and O2d:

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

Both modules have exactly one export form, one `(use "std/os")` import, zero
`extern`/`data`/`bytes` forms, zero `Option`/`Result`/`Error` mentions, no
platform identifiers or hardcoded platform/flag/mode literals, `ptr` only on
`defn` signature lines, and the exact defn sets:

- `std/plat/io` (13 defns): `fdStdin`, `fdStdout`, `fdStderr`, `readOnce`,
  `writeAll`, `openRead`, `openCreate`, `openAppend`, `closeFd`, `fdValid`,
  `ioWriteGo`, `ioPathScanNul`, `ioOpenPath`.
- `std/plat/env` (6 defns): `envGet`, `envGetInto`, `envByteAt`, `envHasNul`,
  `envScanValLen`, `envCopyVal`.

Measured with the seed-built compiler from `talma_o1/frozen.clif`:

| check | command condition | observed |
|---|---|---|
| standalone `std/plat/io` | `B -I talma_platform/lib/targets/linux-glibc-x86_64 -I talma_platform/lib talma_platform/lib/std/plat/io.talma` | exit 0, 28306-byte `.clif`, base prelude only |
| standalone `std/plat/env` | `B -I talma_platform/lib/targets/linux-glibc-x86_64 -I talma_platform/lib talma_platform/lib/std/plat/env.talma` | exit 0, 26257-byte `.clif`, base prelude only |
| standalone prelude | emitted `.clif` | exactly `talmaDecRc`, `talmaDropClosure`, `talmaFree`, `talmaIncRc`, `talmaPoison`, `talmaRcDebug`, `talmaRcGuard`, `talmaRcMax`; no format/string/view/UTF-8 prelude |
| imported prefixes | fixture `.clif` | `std/os` -> `%D$$std_2fos$$...`; `std/plat/io` -> `%D$$std_2fplat_2fio$$...`; `std/plat/env` -> `%D$$std_2fplat_2fenv$$...` |

Standalone emitted symbol lists (`%D$$io$$...` and `%D$$env$$...`), 13 and 6
symbols respectively:

```
%D$$io$$closeFd
%D$$io$$fdStderr
%D$$io$$fdStdin
%D$$io$$fdStdout
%D$$io$$fdValid
%D$$io$$ioOpenPath
%D$$io$$ioPathScanNul
%D$$io$$ioWriteGo
%D$$io$$openAppend
%D$$io$$openCreate
%D$$io$$openRead
%D$$io$$readOnce
%D$$io$$writeAll
```

```
%D$$env$$envByteAt
%D$$env$$envCopyVal
%D$$env$$envGet
%D$$env$$envGetInto
%D$$env$$envHasNul
%D$$env$$envScanValLen
```

Imported symbol checks in fixture clifs use the corresponding
`%D$$std_2fplat_2fio$$<name>` and `%D$$std_2fplat_2fenv$$<name>` names for all
13 and 6 defns. The standalone io clif contains imported `%D$$std_2fos$$...`
symbols for `osRead`, `osWrite`, `osOpen`, `osClose`, `osLastError`,
`osErrnoIntr`, `osPathMax`, `osCopyScratch`, `osORdOnly`, `osOWrOnly`,
`osOCreat`, `osOTrunc`, `osOAppend`, `osMode0644`; the standalone env clif
contains `osGetenv`, `osPathMax`, `osCopyScratch`.

The exact precheck orders, flag/mode composition, sentinel values, 4095/4096
path boundary behavior, runtime embedded-NUL behavior, output-untouched rules,
and `envGet` pointer lifetime are recorded in `PROPOSAL.md` §3 and measured by
`io_matrix`, `env_matrix`, `io_equiv`, `env_equiv`, and the O2b fault arms.

## Gate evidence

`bash talma_o2/check-step.sh` ran from the repository root in 115.01s and
exited 0 with final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, C1-C6, C7, and O1a-O1d all passed unchanged.
The O2 block printed (ANSI color escapes omitted):

```
  (O2a) o2 portable io/env: root, contracts, standalone, fixtures, before-failing(O2a) new-root set, contracts (io 9 exports/4 helpers/13 defns; env 2 exports/4 helpers/6 defns; std/os-only import; zero extern/data/bytes; no platform identifiers or hardcoded literals), base-prelude standalone, fixtures run, imported symbols, before-failing ok
(O2a before-failing use_io no_platform) tier11: <repo>/talma_o2/test/use_io.talma:1:1: module not found: module search: std/plat/io searched: <repo>/talma_o2/test/ <repo>/talma_platform/lib/targets/linux-glibc-x86_64 <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O2a before-failing use_io old_roots) tier11: <repo>/talma_o2/test/use_io.talma:1:1: module not found: module search: std/plat/io searched: <repo>/talma_o2/test/ <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O2a before-failing use_io empty) tier11: <repo>/talma_o2/test/use_io.talma:1:1: module not found: module search: std/plat/io searched: <repo>/talma_o2/test/ /tmp/talma-t16i-step-LpVmfV/o2_emptyI
(O2a before-failing use_env no_platform) tier11: <repo>/talma_o2/test/use_env.talma:1:1: module not found: module search: std/plat/env searched: <repo>/talma_o2/test/ <repo>/talma_platform/lib/targets/linux-glibc-x86_64 <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O2a before-failing use_env old_roots) tier11: <repo>/talma_o2/test/use_env.talma:1:1: module not found: module search: std/plat/env searched: <repo>/talma_o2/test/ <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O2a before-failing use_env empty) tier11: <repo>/talma_o2/test/use_env.talma:1:1: module not found: module search: std/plat/env searched: <repo>/talma_o2/test/ /tmp/talma-t16i-step-LpVmfV/o2_emptyI
ok
  (O2b) interposers, write modes, heap/Valgrind, fire-on-fault armsio_fdloop positive fd interposer: O2FD OPEN=16 CLOSE=16 LIVE=0
(O2b fault close_skip) io_fdloop rc=0 O2FD OPEN=16 CLOSE=0 LIVE=16
write mode ok: WRI ok 1 file=12 bytes
write mode partial: WRI partial 12 file=12 bytes
write mode eintr: WRI eintr 2 file=12 bytes
write mode zero: WRI zero 1 file=0 bytes
io_matrix MFL: MFL 1 1 0
env_matrix MFL: MFL 0 0 0
valgrind valgrind-3.28.1 clean on io_matrix (==25349== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on env_matrix (==25359== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on io_modes ok (==25369== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on io_equiv (==25379== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on env_equiv (==25389== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
(O2b fault open_flags_create) io_matrix failed rc=1 under mutation
(O2b fault openappend_flags) io_matrix failed rc=1 under mutation
(O2b fault write_eintr) io_modes eintr failed rc=1 under mutation [WRI eintr 1]
(O2b fault write_zero) io_modes zero failed rc=1 under mutation [WRI zero 1]
(O2b fault write_partial) io_modes partial failed rc=1 under mutation [WRI partial 1]
(O2b fault path_nul) io_matrix failed rc=1 under mutation
(O2b fault path_capacity) io_matrix failed rc=1 under mutation
(O2b fault fd_valid) io_matrix failed rc=1 under mutation
(O2b fault env_unset) env_matrix failed rc=1 under mutation
(O2b fault env_empty) env_matrix failed rc=1 under mutation
(O2b fault env_capacity) env_matrix failed rc=1 under mutation
(O2b fault env_name_nul) env_matrix failed rc=1 under mutation
(O2b fault env_len_cap) env_matrix failed rc=1 under mutation
ok
  (O2c) matrix runs, old/new equivalence, diagnostics(O2c) io_matrix normal exit 0: covers fd constants 0/1/2; writeAll 12 bytes, n==0, buf==0 with n==0 (-2 order), n<0, invalid fds -1/2147483648 (-2), closed in-range fd 999 (-1), readOnce bytes/EOF/second-EOF/cap0, precheck errors with buffer untouched, openCreate truncate, openAppend full concatenated bytes, missing paths, null path/negative len, runtime embedded NUL, len 4095 reaches libc (-1), len 4096 (-3), NUL+len 4096 (-2 order), closeFd valid/invalid, osMalloc/osFree buffer
(O2c) env_matrix normal exit 0: covers envGet null/nameLen<=0/embedded NUL/len4096; unset 0, empty non-null NUL byte, O2VAL v, O2LONG 300 bytes; envGetInto precheck order, NUL -2, len4096 -3, NUL+len4096 -2 order, unset -1, empty 0 untouched, cap boundaries 1/0/255/299/300, output sentinel untouched on every error/empty
(O2c) io_equiv new/old exit 0/0 stdout equal (11 bytes: io-equiv-ok) file equal (7 bytes)
(O2c) env_equiv new/old exit 0/0 stdout equal (0 bytes, empty)
(O2c) coverage/limits: matrices compare old fixture-visible behavior on the baseline target; fd interposer sees libc open/openat/close only; heap interposer counts malloc/free calls and cannot attribute field leaks; Valgrind cannot see RC imbalance that nets to zero; write-mode interposer forces libc write behavior and does not test the kernel; std/plat/io and std/plat/env contain no Talma RC cells or heap allocations; single-threaded boundary scratch; std/plat/stat, std/plat/dir, std/plat/fallible, and second-target behavior are o3-o6
ok
  (O2d) identity, fixed point, hashes, policies     (O2d) o2/o1 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root five-file set/hashes ok
ok
all checks passed (.clif size: 1104842 bytes)
```

`WALL=115.01` was measured around the successful gate run with
`date +%s.%N`. The O2 block output above is from that run.

**Before-failing diagnostics.** `use_io.talma` and `use_env.talma` failed to
compile under target + old roots without the platform root, under old roots
only, and under an empty root, with `module not found` naming `std/plat/io`
and `std/plat/env`. Verbatim lines are in the O2a portion of the gate output.

**Interposers, write modes, heap, Valgrind.** Measured lines:

- fd interposer positive: `O2FD OPEN=16 CLOSE=16 LIVE=0`; `close_skip` fault:
  `O2FD OPEN=16 CLOSE=0 LIVE=16` with fixture rc 0.
- write-mode interposer (`O2_WMODE`): `WRI ok 1` file 12 bytes; `WRI partial
  12` file 12 bytes; `WRI eintr 2` file 12 bytes; `WRI zero 1` file 0 bytes.
  Files for ok/partial/eintr compare byte-for-byte against `abcdefghijkl`.
- heap interposer: `io_matrix MFL 1 1 0` (one `osMalloc`/`osFree` buffer),
  `env_matrix MFL 0 0 0` (static buffers, no module heap calls).
- Valgrind 3.28.1 with `--leak-check=full --error-exitcode=99` reported
  `ERROR SUMMARY: 0 errors` with no invalid read/write and no definite leak on
  `io_matrix`, `env_matrix`, `io_modes` ok, `io_equiv`, and `env_equiv`; when
  absent the gate prints an explicit skip.

**Old/new equivalence.** Measured lines:

```
(O2c) io_equiv new/old exit 0/0 stdout equal (11 bytes: io-equiv-ok) file equal (7 bytes)
(O2c) env_equiv new/old exit 0/0 stdout equal (0 bytes, empty)
```

The old sides were compiled against `-I talma_collections/lib -I
talma_stdlib/lib` only after a match-nonempty `sed` import replacement.

**Fire-on-fault arms.** Each arm mutated a scratch copy of the target module
with a match-nonempty `sed` expression verified by `cmp -s` against the
original, then compiled the target fixture against the scratch module and
required failure. All 13 arms fired:

| fault | target fixture | mutation | measured result |
|---|---|---|---|
| `open_flags_create` | `io_matrix` | `openCreate` flags: `(osOTrunc)` replaced by `(osOCreat)` (drops truncate) | failed rc=1 |
| `openappend_flags` | `io_matrix` | `openAppend` flags: `(osOAppend)` replaced by `(osOCreat)` (drops append) | failed rc=1 |
| `write_eintr` | `io_modes` eintr | `(icmpEq (osLastError) (osErrnoIntr))` replaced by `(icmpEq (osLastError) 0)` | failed rc=1, `WRI eintr 1` |
| `write_zero` | `io_modes` zero | in `ioWriteGo`, zero-result branch return `-1` changed to `0` | failed rc=1, `WRI zero 1` |
| `write_partial` | `io_modes` partial | `(if (icmpEq w 0)` changed to `(if (ior (icmpEq w 0) (icmpLt w (isub n off)))` | failed rc=1, `WRI partial 1` |
| `path_nul` | `io_matrix` | `ioOpenPath` NUL scan branch `(if (icmpEq (ioPathScanNul path len 0) 1)` changed to `(if 0` | failed rc=1 |
| `path_capacity` | `io_matrix` | `(if (icmpGe len (osPathMax))` changed to `(if (icmpGe len (isub (osPathMax) 1))` (safe: rejects 4095) | failed rc=1 |
| `fd_valid` | `io_matrix` | `(icmpLe fd 2147483647)` changed to `(icmpLe fd 2147483648)` | failed rc=1 |
| `env_unset` | `env_matrix` | `envGetInto` `v == 0` return `-1` changed to `-3` | failed rc=1 |
| `env_empty` | `env_matrix` | `envGetInto` `vlen == 0` return `0` changed to `-1` | failed rc=1 |
| `env_capacity` | `env_matrix` | `envGetInto` `vlen > cap` return `-3` changed to `-2` (safe: no copy) | failed rc=1 |
| `env_name_nul` | `env_matrix` | `envGetInto` NUL scan branch changed to `(if 0` | failed rc=1 |
| `env_len_cap` | `env_matrix` | `envGetInto` `(if (icmpGe nameLen (osPathMax))` changed to `(if (icmpGe nameLen (isub (osPathMax) 1))` (safe: rejects 4095) | failed rc=1 |
| `close_skip` | `io_fdloop` | `closeFd` body `(let r (osClose fd)` changed to `(let r 0` (returns 0 without close) | rc=0, `O2FD OPEN=16 CLOSE=0 LIVE=16` |

**Inherited gate preservation.** `diff -u talma_o1/check-step.sh
talma_o2/check-step.sh` has four hunks: `SRC`/`PARENT_FROZEN`, header and
steps (1)-(8)/(5) labels, the three new-root list-line extensions, and the
appended O2a-O2d block. The non-appended portion of the diff is:

```
--- talma_o1/check-step.sh	2026-12-19 23:12:23.652387026 +0100
+++ talma_o2/check-step.sh	2026-12-19 23:21:43.211868903 +0100
@@ -45,8 +45,8 @@
 
 ROOT=$(cd "$(dirname "$0")/.." && pwd)
 ASM="$ROOT/assembler/target/release/talma_assembler"
-SRC="$ROOT/talma_o1/src/compiler.talma"
-PARENT_FROZEN="$ROOT/talma_c7/frozen.clif"
+SRC="$ROOT/talma_o2/src/compiler.talma"
+PARENT_FROZEN="$ROOT/talma_o1/frozen.clif"
 
 for f in "$ASM" "$SRC" "$PARENT_FROZEN"; do
   [ -f "$f" ] || { echo "missing: $f" >&2; exit 2; }
@@ -60,46 +60,46 @@
 fail() { printf '\033[31mFAIL\033[0m\n'; echo "$1" >&2; exit 1; }
 info() { printf '\033[33m%s\033[0m\n' "$1"; }
 
-echo "talma_o1 step check (platform boundary std/os; bootstrap from talma_c7/frozen.clif)"
+echo "talma_o2 step check (portable std/plat/io and std/plat/env; bootstrap from talma_o1/frozen.clif)"
 
 # T23 is layout-identical to T22 — no migration. T22.A builds directly from the
 # parent frozen seed and emits T23 source. (Steps 1-8 are the standard build
 # chain + fixed point; the inherited gates 9-23 are regression guards; the T23
 # feature gates 24a-h follow.)
 
-step "(1) build P (c7) from talma_c7/frozen.clif"
-"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on talma_c7/frozen.clif"
+step "(1) build P (o1) from talma_o1/frozen.clif"
+"$ASM" "$PARENT_FROZEN" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "assembler on talma_o1/frozen.clif"
 cc -o "$SCRATCH/P" "$SCRATCH/P.o" >/dev/null 2>&1 || fail "cc P"
 ok
 
-step "(2) P (c7) emits o1 source -> clif_A"
+step "(2) P (o1) emits o2 source -> clif_A"
 "$SCRATCH/P" < "$SRC" > "$SCRATCH/clif_A" 2>"$SCRATCH/err"
 [ -s "$SCRATCH/clif_A" ] || fail "clif_A empty: $(cat $SCRATCH/err | head -3)"
 ok
 
-step "(3) build A (o1) from clif_A"
+step "(3) build A (o2) from clif_A"
 "$ASM" "$SCRATCH/clif_A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "assembler on clif_A"
 cc -o "$SCRATCH/A" "$SCRATCH/A.o" >/dev/null 2>&1 || fail "cc A"
 ok
 
-step "(4) A (o1) emits o1 source -> clif_B"
+step "(4) A (o2) emits o2 source -> clif_B"
 "$SCRATCH/A" < "$SRC" > "$SCRATCH/clif_B" 2>"$SCRATCH/err"
 [ -s "$SCRATCH/clif_B" ] || fail "clif_B empty: $(cat $SCRATCH/err | head -3)"
 ok
 
 step "(5) clif_A == clif_B (signal, not a gate)"
 if cmp -s "$SCRATCH/clif_A" "$SCRATCH/clif_B"; then
-  info "same (EXPECTED for o1 — compiler source unchanged from c7; parent==child fixed point, blind to module/library-only code)"
+  info "same (EXPECTED for o2 — compiler source unchanged from o1; parent==child fixed point, blind to module/library-only code)"
 else
-  info "differ (investigate — a compiler-source construct hit a changed c7 emit path; fixed-point expectation violated)"
+  info "differ (investigate — a compiler-source construct hit a changed o1 emit path; fixed-point expectation violated)"
 fi
 
-step "(6) build B (o1) from clif_B"
+step "(6) build B (o2) from clif_B"
 "$ASM" "$SCRATCH/clif_B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "assembler on clif_B"
 cc -o "$SCRATCH/B" "$SCRATCH/B.o" >/dev/null 2>&1 || fail "cc B"
 ok
 
-step "(7) B (o1) emits o1 source -> clif_C"
+step "(7) B (o2) emits o2 source -> clif_C"
 "$SCRATCH/B" < "$SRC" > "$SCRATCH/clif_C"
 ok
 
@@ -8831,11 +8831,11 @@
 printf 'known' > "$O1WORK/o1file"
 rm -f "$O1WORK/o1scratch.txt" "$O1WORK/o1missing_xyz"
 O1LIBTREE=$(ls "$O1LIB" | sort | tr '\n' ' ')
-[ "$O1LIBTREE" = "targets " ] || fail "(O1a) talma_platform/lib entries differ: $O1LIBTREE"
+[ "$O1LIBTREE" = "std targets " ] || fail "(O1a) talma_platform/lib entries differ: $O1LIBTREE"
 O1TARGETS=$(ls "$O1LIB/targets" | sort | tr '\n' ' ')
 [ "$O1TARGETS" = "linux-glibc-x86_64 " ] || fail "(O1a) talma_platform/lib/targets entries differ: $O1TARGETS"
 O1NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O1NEWFILES" = "talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O1NEWFILES" = "talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O1a) new-root file set differs: $O1NEWFILES"
 printf 'linux-glibc-x86_64\n' | cmp -s - "$O1TARGET/target-id" \
   || fail "(O1a) target-id content differs from one line linux-glibc-x86_64"
@@ -9487,10 +9487,866 @@
 [ "$O1COLMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
   || fail "(O1d) collection module set differs: $O1COLMOD"
 O1NEWFILES=$(cd "$ROOT" && find talma_platform/lib -type f | sort | tr '\n' ' ')
-[ "$O1NEWFILES" = "talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
+[ "$O1NEWFILES" = "talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id " ] \
   || fail "(O1d) new-root file set differs: $O1NEWFILES"
 O1TARGETS=$(ls "$O1LIB/targets" | sort | tr '\n' ' ')
 [ "$O1TARGETS" = "linux-glibc-x86_64 " ] || fail "(O1d) target root set differs: $O1TARGETS"
 info "(O1d) o1/c7 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root files/hashes ok"
 ok
```

The remainder of the last hunk (lines 96 onward of the diff, 866 added lines)
is the appended O2 block before the final size line. All other inherited
c1-c7 and O1 assertions, list strings, hash lists, `O1TARGETS`,
`O1D_NEWHASHES`, and policies are unchanged.

**Identity checks.** `cmp -s` exits 0 for `talma_o2/src/compiler.talma` vs
`talma_o1/src/compiler.talma` and for `talma_o2/frozen.clif` vs
`talma_o1/frozen.clif`; gate (5) and gate (8) match; `talma_o2/frozen.clif`
equals converged `clif_B`; seed size 1104842 and sha256 `390b27a0...`; source
sha256 `f0b7c6ac...`; own clif has zero prelude functions; compiler source has
no top-level `use`/`export`; seed self-reproduction equals
`talma_o2/frozen.clif`; old eight/ten hashes and module sets match; new-root
set is exactly the five files with the five hashes in O2a/O2d;
`talma_platform/lib/std` contains only `plat` and `std/plat` contains only
`env.talma` and `io.talma`.

## Fixture records

All fixtures are committed text; no binaries are committed.

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/use_io.talma` | 4 | 108 | `12be82ea272ff477ded261191023ba4ba4f051206f8aa21a5cd9aadcc1edee10` |
| `test/use_env.talma` | 4 | 76 | `843818091ab540d4fae67e0743f7c332926bd68b53bef0029e26d0bfe7fca9ba` |
| `test/io_matrix.talma` | 126 | 11692 | `d83dc5bf86636e2eb2505a71d021bb3dd165fb828e341fa0b458f91ed27f88ee` |
| `test/env_matrix.talma` | 91 | 9403 | `f779652098bfd2582f301c6408c63e7697bc09126a685e1764a3824f9e9884c5` |
| `test/io_equiv.talma` | 87 | 5139 | `b329642dc30c94e4d4a27995b91905dba31247a0ea91c7561c49af9e43dd77c2` |
| `test/env_equiv.talma` | 91 | 9403 | `f779652098bfd2582f301c6408c63e7697bc09126a685e1764a3824f9e9884c5` |
| `test/io_modes.talma` | 47 | 2791 | `f228ab427e6e230deacd398b8b2f4fa5a270d95cb3ed982b58a2e70acbeba7f9` |
| `test/io_fdloop.talma` | 27 | 1300 | `867a26f7fe48e29dd4ff3d57594d207fe7c6c96d394cd1ecc32d85415cb3115d` |

## What the o2 gate can and cannot see

The gate sees the module contract shape, base-prelude standalone compiles,
positive io and env matrices, old/new behavior on the overlapping exports over
the baseline target, libc `open`/`openat`/`close` and `malloc`/`free` balance,
forced libc `write` partial/EINTR/zero return shapes, Valgrind memory errors
and leaks on five fixtures, module absence and root selection, and all 14
match-nonempty fault arms (13 fixture arms plus `close_skip`). It cannot see
kernel write behavior beyond the interposed libc call, heap leaks attributed
to fields, RC imbalance that nets to zero, threads sharing the single boundary
scratch, second-target layout or execution (o5/o6), compiler/assembler/driver
target selection (o5), `std/plat/stat`/`dir`/`fallible` (o3/o4), or an API
retry bound above the settled `writeAll` loop.

## Measurements and limits

`talma_o2` makes no performance claim. No benchmark was rerun and no
`RESULTS.md` was added. Derived complexity and allocation are in
`PROPOSAL.md` §5. Measured functional evidence is the O2 gate output above:
`MFL 1 1 0` for `io_matrix`, `MFL 0 0 0` for `env_matrix`, `O2FD OPEN=16
CLOSE=16 LIVE=0`, write-mode counts `ok 1`, `partial 12`, `eintr 2`, `zero 1`,
and five Valgrind clean summaries. Instrument limits are recorded in
`PROPOSAL.md` §9 and repeated in O2c's info line.

## Deviations and limitations

- The `openAppend` missing-path arm uses a missing parent directory path
  because the settled flags include `osOCreat` and old `std/io` creates a
  missing file in an existing directory; old/new equivalence covers the
  overlapping behavior. Recorded in `PROPOSAL.md` §9-§10.
- `env_matrix.talma` and `env_equiv.talma` share the same check source; the
  old equivalence side is generated by a match-nonempty `sed` import
  replacement and compiled with old roots only.
- The heap interposer requires `LIVE == 0` and `MALLOC == FREE` and records the
  actual counts; `env_matrix` measures `0 0 0`.
- Safe fault mutations avoid out-of-bounds stores or accepts as recorded in
  the fault table and `PROPOSAL.md` §10.
- No compiler, seed, assembler, `std/os`/target file, old stdlib, collection
  module, `talma_c1`-`talma_c7`, `talma_o1`, `talma_build.sh`,
  `docs/TOOL_LANGUAGE_PLAN.md`, `talma_platform/ARC-PROPOSAL.md`, `RESULTS.md`,
  `STATE.md`, benchmark fixture, or Fungal file changed.
- No STOP condition fired: the o1 seed compiled both modules with the settled
  roots and no surface change; inherited assertions beyond the three new-root
  list lines and labels were unchanged; old/new equivalence compiled old sides
  against unchanged old modules; interposers, heap/Valgrind, and write modes
  reached their positive and fault results; every fault arm fired safely; the
  local gate took 115.01s.
