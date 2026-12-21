# talma_c7 freeze-readiness: error-channel wrappers (`std/fallible`)

Built and self-hosting from the `talma_c6` seed, with all inherited gates and
the model corpus green. This is the as-built record for
`talma_c7/PROPOSAL.md`, the `talma_c7` row of
`talma_collections/ARC-PROPOSAL.md` §5.1, and the item 3 closure
`talma_collections/ARC-CLOSURE.md`.

- Source: `talma_c7/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_c6/src/compiler.talma`.
- Parent/frozen seed: `talma_c7/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c6/frozen.clif`.
- Gate command: `bash talma_c7/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 1m44.46s
  (104.46s), within the unchanged 15-minute CI timeout.
- Gate: `talma_c7/check-step.sh`, 8725 lines, 492450 bytes, mode 755, sha256
  `e483332dacf1e9f6f393c8041addf5790ae84639333765215ac49bf7e72a3b53`,
  `bash -n` clean.
- Records: `talma_c7/PROPOSAL.md`, this file, and
  `talma_collections/ARC-CLOSURE.md`.
- Library module (`talma_collections/lib/std/`):
  - `fallible.talma`, 265 lines, 10159 bytes, sha256
    `52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b`.
  - Prior modules unchanged: `option.talma` `69e38f58...`; `result.talma`
    `35dd3b44...`; `error.talma` `195f8cae...`; `buffer.talma` `6957ae3f...`;
    `array.talma` `9c1d140d...`; `compare.talma` `98647fbc...`; `sort.talma`
    `f6f0f826...`; `map.talma`
    `e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9`;
    `set.talma`
    `d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `valgrind-3.28.1`; `python3 3.14.11`; seed-built compiler binary
  351832 bytes.

## Baseline verification

```
$ git rev-parse HEAD
64fc38fe6a05f271c75dc98259c851139ac572ed
$ git status --short
(empty before changes)
$ wc -l talma_c6/src/compiler.talma
12153 talma_c6/src/compiler.talma
$ wc -c talma_c6/src/compiler.talma talma_c6/frozen.clif
626062 talma_c6/src/compiler.talma
1104842 talma_c6/frozen.clif
$ sha256sum talma_c6/src/compiler.talma talma_c6/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_c6/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_c6/frozen.clif
$ ls talma_collections/lib/std
array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma
$ ls talma_stdlib/lib/std
args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma
```

The old stdlib hashes from `ARC-PROPOSAL.md` §2.1 and the c1-c6 module hashes
are rechecked inside C1a, C2a, C2d, C3a, C3d, C4a, C4d, C5a, C5d, C6a, C6d,
C7a, and C7d; all matched. `talma_c7/` and `fallible.talma` were absent
before changes. `talma_c7/src/compiler.talma` and `talma_c7/frozen.clif` were
copied with `cp` and checked with `cmp -s`; both comparisons exited 0.

Measured module hashes after implementation:

```
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c  array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4  buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3  compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38  error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b  fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9  map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7  option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb  result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e  set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60  sort.talma
```

Old stdlib hashes measured unchanged: `args.talma` `fb625fb9...`, `bytes.talma`
`23240caa...`, `dir.talma` `0a4ff380...`, `env.talma` `3712355a...`, `io.talma`
`fff1138a...`, `path.talma` `8a242a37...`, `stat.talma` `8d5f4d14...`,
`sys.talma` `1f231c90...`. The old stdlib module set and exports are also
covered by the inherited M2-M7 policy blocks and stay unchanged.

## Module contract, compile/run, and emitted layout

`talma_collections/lib/std/fallible.talma` has one export form equal to the
settled 21-name list, 11 `use` forms in the settled order, zero `extern`,
zero `data`, and zero `bytes` forms, and the exact 24-function set: the 21
wrappers plus private `fdInRange`, `hasNul`, and `hasNulGo`. No wrapper or
helper adds `storeI`, `memcpy`, `malloc`, `free`, or a raw backing surface.
The module declares no tagged type; it returns imported `Option`, `Result`,
`Error`, and `Stat` values.

Measured with the seed-built compiler (`talma_c7/frozen.clif` assembled to
`M8`) and both roots `-I talma_collections/lib -I talma_stdlib/lib`:

| check | command condition | observed |
|---|---|---|
| standalone fallible compile | `M8 -I talma_collections/lib -I talma_stdlib/lib talma_collections/lib/std/fallible.talma` | exit 0, 141843-byte `.clif`; 21 wrapper symbols `%D$$fallible$$<name>` plus private helpers |
| standalone imported symbols | emitted `.clif` | `%v$$std_2ferror$$IoError/InvalidArgument/EmbeddedNul/InvalidHandle/OutOfRange/InsufficientCapacity`, `%v$$std_2fresult$$Ok/Err` for `i64$Error`, `Option$ptr$Error`, `Option$i64$Error`, `Stat$Error`, `%v$$std_2foption$$Some/None` for `ptr` and `i64` |
| prelude set in fallible clif | base `%talma` functions | exactly the inherited 12 functions (`talmaRcDebug`, `talmaRcMax`, `talmaRcGuard`, `talmaPoison`, `talmaFree`, `talmaIncRc`, `talmaDecRc`, `talmaDropClosure`, `talmaStrCopy`, `talmaStrByte`, `talmaStrPoisonTail`, `talmaDropString`) plus generated drop walkers; no format/UTF-8/view prelude function |
| minimal `use_fallible` | compile/run with both roots | exit 0; under c6-only, old, and empty roots: exit 1 `module not found` naming `std/fallible` |
| `fallible_args_bytes` | compile/run with `alpha beta` | exit 0; `argCountR`, `argIntoR`, `stringToBytesR` success and every sentinel arm, output-untouched checks |
| `fallible_io` | compile/run in scratch cwd | exit 0; `readOnceR`, `writeAllR`, `openReadR`, `openCreateR`, `openAppendR`, `closeFdR` success, ENOENT 2, EBADF 9, invalid-handle, invalid-argument, embedded-NUL, capacity, and NUL+4096 order arms |
| `fallible_env` | compile/run under `env -u C7UNSET C7VAL=v C7EMPTY=` | exit 0; `envGetR`/`envGetIntoR` unset/empty/value, capacity, precheck, embedded-NUL, and NUL+4096 arms |
| `fallible_path` | compile/run | exit 0; five path wrappers success bytes/len and `-1`/`-2`/`-3` arms with output untouched on every error |
| `fallible_stat` | compile/run in scratch cwd | exit 0; `statPathR`/`lstatPathR` success fields (status 0, size 3, regular, blocks >= 0), ENOENT 2 missing-path error, precheck arms, Stat cell transfer/drop |
| `fallible_dir` | compile/run in scratch cwd with `alpha`/`beta` | exit 0; `dirOpenR`/`dirNextIntoR`/`dirCloseR` drain, packed decode, end `Ok None`, precheck-order arms, invalid-arg/NUL/capacity/ENOENT arms, small-cap consumed-entry check |
| `fallible_dir` forced errors | `LD_PRELOAD=c7err.so C7_DIRERR=r|c` and mode arg | exit 0; forced `readdir` NULL with `EACCES` (13) -> `Err (IoError 13)`; forced `closedir` -1 with `EIO` (5) -> `Err (IoError 5)` |

**Emitted cell layout (derived from the A4 16-byte header and 8-byte slots,
matching c1 and ARC-PROPOSAL §2.4/§3.6).** `Option` `None` 16 / `Some` 24;
`Error` nullary 16 / `IoError` 24; `Result i64 Error` `Ok` 24, `Err` 40
(nullary error) or 48 (`IoError`); `Result (Option ptr) Error` and
`Result (Option i64) Error` `Ok` 40 (None) or 48 (Some), `Err` 40/48; `Stat`
48; `Result Stat Error` success `Ok` 24 + old `Stat` 48 = 72 (transferred),
error old `Stat` 48 dropped plus returned `Err` 24 + `IoError` 24 = 48. The
`fallible_stat` missing-path allocation count (`MFL 37 37 0`) matches the
derived count with both `Stat` error cells dropped; the `stat_drop` mutation
removes the alias bind and reports `LIVE=1`.

**Drop-friendly shapes.** Every fixture defines concrete `Option`/`Result`/
`Error` match helpers at root before wrapper calls; helpers use alias binds
`(let x (if (icmpEq 1 1) x x) ...)` on dead heap parameters and fields,
fixtures use non-tail `let` shapes and bound String literals, and the six
matrix fixtures allocate and free their own buffers with `malloc`/`free`.
`fallible_stat` success transfers the old `Stat` cell into `Ok Stat`; the
error branch uses the alias bind `(let old (if (icmpEq 1 1) s s) ...)` so the
old cell drops. Falsifier for these shapes: nonzero interposer `LIVE` or a
Valgrind definite leak/invalid access; both measured clean.

## Gate evidence

`bash talma_c7/check-step.sh` ran from the repository root in 1m44.46s and
exited 0 with the final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, C1, C2, C3, C4, C5, and C6 all passed with
the 11 recorded module-set list extensions. The C7 block printed:

```
  (C7a) c7 modules: fallible, contracts, standalone, hashes, fixtures, before-failing(C7a before-failing c6only) tier11: <repo>/talma_c7/test/use_fallible.talma:1:1: module not found: module search: std/fallible searched: <repo>/talma_c7/test/ /tmp/talma-t16i-step-j25ZKe/c7_c6only
(C7a before-failing old) tier11: <repo>/talma_c7/test/use_fallible.talma:1:1: module not found: module search: std/fallible searched: <repo>/talma_c7/test/ <repo>/talma_stdlib/lib
(C7a before-failing empty) tier11: <repo>/talma_c7/test/use_fallible.talma:1:1: module not found: module search: std/fallible searched: <repo>/talma_c7/test/ /tmp/talma-t16i-step-j25ZKe/c7_emptyI
(C7a) c7 modules, contracts, standalone, ten-module/eight-old hashes, fixtures, emitted symbols, before-failing module ok
ok
  (C7b) interposer, Valgrind, forced libc errors, fire-on-fault arms(C7b) instrument limits: interposer counts malloc/free only and cannot attribute a missing free to a field; valgrind cannot see RC imbalance that nets to zero; libc-failure interposers force the failure path of the old function and do not test libc itself; fixed point is blind to library-only modules; poison does not cover raw libc backing stores; old Stat cell is allocated per stat call; envGetR pointer is libc-owned; writeAll zero-progress limit retained; T18 reuse not claimed; std/fallible adds no new tagged type or anchor
fallible_args_bytes MFL: MFL 35 35 0
fallible_io MFL: MFL 82 82 0
fallible_env MFL: MFL 45 45 0
fallible_path MFL: MFL 74 74 0
fallible_stat MFL: MFL 37 37 0
fallible_dir MFL: MFL 52 52 0
(C7b) forced readdir error: errno=EACCES(13), wrapper Err IoError 13, DIRERR 1 1
(C7b) forced closedir error: errno=EIO(5), wrapper Err IoError 5, DIRERR 0 1
(C7b) write read error arms use in-range closed fd 999 EBADF(9) in fallible_io; no read-1 EIO force used
(C7b fault argcount_sentinel) fallible_args_bytes failed rc=1 under mutation
(C7b fault arginto_out_of_range) fallible_args_bytes failed rc=1 under mutation
(C7b fault bytes_invalid_arg) fallible_args_bytes failed rc=1 under mutation
(C7b fault readonce_fd_range) fallible_io failed rc=1 under mutation
(C7b fault readonce_io_err) fallible_io failed rc=1 under mutation
(C7b fault readonce_eof) fallible_io failed rc=1 under mutation
(C7b fault write_fd_range) fallible_io failed rc=1 under mutation
(C7b fault write_err) fallible_io failed rc=1 under mutation
(C7b fault openread_mapping) fallible_io failed rc=1 under mutation
(C7b fault openread_nul_order) fallible_io failed rc=1 under mutation
(C7b fault openread_nul_scan) fallible_io failed rc=1 under mutation
(C7b fault openread_len_cap) fallible_io failed rc=1 under mutation
(C7b fault opencreate_precheck) fallible_io failed rc=1 under mutation
(C7b fault openappend_mapping) fallible_io failed rc=1 under mutation
(C7b fault closefd_fd_range) fallible_io failed rc=1 under mutation
(C7b fault closefd_err) fallible_io failed rc=1 under mutation
(C7b fault envget_name_rules) fallible_env failed rc=1 under mutation
(C7b fault envget_nul_scan) fallible_env failed rc=1 under mutation
(C7b fault envget_len_cap) fallible_env failed rc=1 under mutation
(C7b fault envget_unset) fallible_env failed rc=1 under mutation
(C7b fault envin_name_rules) fallible_env failed rc=1 under mutation
(C7b fault envin_nul_scan) fallible_env failed rc=1 under mutation
(C7b fault envin_len_map) fallible_env failed rc=1 under mutation
(C7b fault envin_unset) fallible_env failed rc=1 under mutation
(C7b fault envin_empty) fallible_env failed rc=1 under mutation
(C7b fault envin_cap_err) fallible_env failed rc=1 under mutation
(C7b fault pathjoin_mapping) fallible_path failed rc=1 under mutation
(C7b fault pathnorm_invalid_map) fallible_path failed rc=1 under mutation
(C7b fault pathbase_cap_map) fallible_path failed rc=1 under mutation
(C7b fault pathdir_nul_map) fallible_path failed rc=1 under mutation
(C7b fault pathtocstr_success) fallible_path failed rc=1 under mutation
(C7b fault stat_status) fallible_stat failed rc=1 under mutation
(C7b fault stat_nul_scan) fallible_stat failed rc=1 under mutation
(C7b fault stat_len_cap) fallible_stat failed rc=1 under mutation
(C7b fault stat_precheck) fallible_stat failed rc=1 under mutation
(C7b fault lstat_len_cap) fallible_stat failed rc=1 under mutation
(C7b fault diropen_nul_scan) fallible_dir failed rc=1 under mutation
(C7b fault diropen_len_cap) fallible_dir failed rc=1 under mutation
(C7b fault diropen_mapping) fallible_dir failed rc=1 under mutation
(C7b fault dir_handle_order) fallible_dir failed rc=1 under mutation
(C7b fault dir_handle_weaken) fallible_dir failed rc=1 under mutation
(C7b fault dir_out_cap) fallible_dir failed rc=1 under mutation
(C7b fault dir_end) fallible_dir failed rc=4 under mutation
(C7b fault dir_cap) fallible_dir failed rc=1 under mutation
(C7b fault dir_err) fallible_dir mode r failed rc=1 under mutation
(C7b fault dirclose_handle) fallible_dir failed rc=1 under mutation
(C7b fault dirclose_success) fallible_dir failed rc=1 under mutation
(C7b fault dirclose_err) fallible_dir mode c failed rc=1 under mutation
(C7b fault stat_drop) fallible_stat fired rc=0 LIVE=1
ok
  (C7c) matrix normal/interposer, Valgrind, diagnosticsvalgrind valgrind-3.28.1 clean on fallible_io (==25654== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fallible_env (==25662== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fallible_path (==25670== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fallible_stat (==25678== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on fallible_dir (==25686== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
(C7c) 21 wrappers covered over success and every sentinel/status arm; precheck-order arms verified; interposer MALLOC==FREE LIVE==0 MALLOC>0 on six matrix fixtures and stat error path drops old Stat; forced libc errors readdir EACCES(13)/closedir EIO(5) and EBADF(9) closed-fd arms verified; no new compiler/tag type; old stdlib/prior module hashes unchanged; no trap fixtures for fallible (wrappers map sentinels; libc failure is not an errno trap); single-threaded
ok
  (C7d) fixed point, c7/c6 source/seed identity, policies(C7d) c7/c6 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, ten-module/eight-old hashes ok
ok
all checks passed (.clif size: 1104842 bytes)
```

**Before-failing diagnostics.** `use_fallible.talma` compiles and runs exit 0
with both current roots. Under the c6-only scratch root, the old stdlib root,
and an empty root, it fails with `module not found` naming `std/fallible`:

```
$ M8 -I /tmp/c6only talma_c7/test/use_fallible.talma
tier11: talma_c7/test/use_fallible.talma:1:1: module not found: module search: std/fallible searched: talma_c7/test/ /tmp/c6only
$ M8 -I talma_stdlib/lib talma_c7/test/use_fallible.talma
tier11: talma_c7/test/use_fallible.talma:1:1: module not found: module search: std/fallible searched: talma_c7/test/ talma_stdlib/lib
$ M8 -I /tmp/emptyroot talma_c7/test/use_fallible.talma
tier11: talma_c7/test/use_fallible.talma:1:1: module not found: module search: std/fallible searched: talma_c7/test/ /tmp/emptyroot
```

The gate run's verbatim c6-only/old/empty diagnostics are in the C7 output
above; the direct commands above show the same first-line format with local
scratch paths.

**Interposer and Valgrind.** The c7 interposer (`$SCRATCH/c7mc.so`) counts
libc `malloc` and `free` calls and prints `MFL <malloc> <free> <live>`. The
six matrix fixtures report:

- `fallible_args_bytes`: `MFL 35 35 0`, exit 0.
- `fallible_io`: `MFL 82 82 0`, exit 0.
- `fallible_env`: `MFL 45 45 0`, exit 0.
- `fallible_path`: `MFL 74 74 0`, exit 0.
- `fallible_stat`: `MFL 37 37 0`, exit 0 (both `Stat` error paths drop the old
  cell; `stat_drop` mutation reports `LIVE=1` with rc 0).
- `fallible_dir`: `MFL 52 52 0`, exit 0.

Valgrind 3.28.1 with `--leak-check=full --error-exitcode=99` reports
`ERROR SUMMARY: 0 errors from 0 contexts`, no invalid read/write, and no
definite leak on `fallible_io`, `fallible_env`, `fallible_path`,
`fallible_stat`, and `fallible_dir` (with the controlled env/args/cwd the
gate uses). When Valgrind is absent the gate prints an explicit skip.

The c7 errno interposer (`c7err.so`) forces `readdir` NULL with `EACCES` (13)
for `dirNextIntoR` (`Err (IoError 13)`) and `closedir` -1 with `EIO` (5) for
`dirCloseR` (`Err (IoError 5)`); the fixture asserts both. Write/read failure
mapping is exercised by in-range closed fd 999 `EBADF` (9) in `fallible_io`;
no `read` `EIO` force is used. Instrument limits: the interposer counts
malloc/free calls only and cannot attribute a missing free to a field;
Valgrind cannot see RC imbalance that nets to zero; the libc-failure
interposers force the failure path of the old function and do not test libc
itself; the fixed point is blind to library-only modules; poison does not
cover raw libc backing stores; old `Stat` is allocated per call; `envGetR`'s
pointer is libc-owned; `writeAllR` preserves the zero-progress limit; T18
reuse is not claimed; `std/fallible` adds no new tagged type or anchor.

**Fire-on-fault arms.** Each arm uses a match-nonempty `sed` assertion checked
with `cmp -s` between the original and mutated `fallible.talma`, compiles the
target fixture against a scratch library copy, and requires a compile failure
or nonzero exit; `stat_drop` requires nonzero exit or `LIVE > 0`. All 49 arms fired:

| fault | target fixture | mutation | measured result |
|---|---|---|---|
| `argcount_sentinel` | `fallible_args_bytes` | `/^(defn argCountR /,/^(defn argIntoR /s/(if (icmpEq r -2)/(if (icmpEq r -3)/` | fallible_args_bytes failed rc=1 under mutation |
| `arginto_out_of_range` | `fallible_args_bytes` | `/^(defn argIntoR /,/^(defn stringToBytesR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fallible_args_bytes failed rc=1 under mutation |
| `bytes_invalid_arg` | `fallible_args_bytes` | `/^(defn stringToBytesR /,/^(defn readOnceR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fallible_args_bytes failed rc=1 under mutation |
| `readonce_fd_range` | `fallible_io` | `/^(defn readOnceR /,/^(defn writeAllR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/` | fallible_io failed rc=1 under mutation |
| `readonce_io_err` | `fallible_io` | `/^(defn readOnceR /,/^(defn writeAllR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fallible_io failed rc=1 under mutation |
| `readonce_eof` | `fallible_io` | `/^(defn readOnceR /,/^(defn writeAllR /s/(ok i64 Error r)/(ok i64 Error (if (icmpEq r 0) 1 r))/` | fallible_io failed rc=1 under mutation |
| `write_fd_range` | `fallible_io` | `/^(defn writeAllR /,/^(defn openReadR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/` | fallible_io failed rc=1 under mutation |
| `write_err` | `fallible_io` | `/^(defn writeAllR /,/^(defn openReadR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fallible_io failed rc=1 under mutation |
| `openread_mapping` | `fallible_io` | `/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpLt fd 0)/(if 0/` | fallible_io failed rc=1 under mutation |
| `openread_nul_order` | `fallible_io` | `/^(defn openReadR /,/^(defn openCreateR /s/(icmpEq (hasNul path len) 1)/(iand (icmpEq (hasNul path len) 1) (icmpLe len 4095))/` | fallible_io failed rc=1 under mutation |
| `openread_nul_scan` | `fallible_io` | `/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpEq (hasNul path len) 1)/(if 0/` | fallible_io failed rc=1 under mutation |
| `openread_len_cap` | `fallible_io` | `/^(defn openReadR /,/^(defn openCreateR /s/(if (icmpGt len 4095)/(if 0/` | fallible_io failed rc=1 under mutation |
| `opencreate_precheck` | `fallible_io` | `/^(defn openCreateR /,/^(defn openAppendR /s/(if (icmpGt len 4095)/(if 0/` | fallible_io failed rc=1 under mutation |
| `openappend_mapping` | `fallible_io` | `/^(defn openAppendR /,/^(defn closeFdR /s/(if (icmpLt fd 0)/(if 0/` | fallible_io failed rc=1 under mutation |
| `closefd_fd_range` | `fallible_io` | `/^(defn closeFdR /,/^(defn envGetR /s/(if (icmpEq (fdInRange fd) 0)/(if 0/` | fallible_io failed rc=1 under mutation |
| `closefd_err` | `fallible_io` | `/^(defn closeFdR /,/^(defn envGetR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fallible_io failed rc=1 under mutation |
| `envget_name_rules` | `fallible_env` | `/^(defn envGetR /,/^(defn envGetIntoR /s/(icmpLe nameLen 0)/(icmpLe nameLen -99)/` | fallible_env failed rc=1 under mutation |
| `envget_nul_scan` | `fallible_env` | `/^(defn envGetR /,/^(defn envGetIntoR /s/(if (icmpEq (hasNul name nameLen) 1)/(if 0/` | fallible_env failed rc=1 under mutation |
| `envget_len_cap` | `fallible_env` | `/^(defn envGetR /,/^(defn envGetIntoR /s/(if (icmpGt nameLen 4095)/(if 0/` | fallible_env failed rc=1 under mutation |
| `envget_unset` | `fallible_env` | `/^(defn envGetR /,/^(defn envGetIntoR /s/(ok (Option ptr) Error (none ptr))/(ok (Option ptr) Error (some ptr 0))/` | fallible_env failed rc=1 under mutation |
| `envin_name_rules` | `fallible_env` | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(icmpEq nameLen 0)/(icmpEq nameLen -99)/` | fallible_env failed rc=1 under mutation |
| `envin_nul_scan` | `fallible_env` | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(if (icmpEq (hasNul name nameLen) 1)/(if 0/` | fallible_env failed rc=1 under mutation |
| `envin_len_map` | `fallible_env` | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(err (Option i64) Error (insufficientCapacity))/(err (Option i64) Error (embeddedNul))/` | fallible_env failed rc=1 under mutation |
| `envin_unset` | `fallible_env` | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(ok (Option i64) Error (none i64))/(ok (Option i64) Error (some i64 0))/` | fallible_env failed rc=1 under mutation |
| `envin_empty` | `fallible_env` | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(ok (Option i64) Error (some i64 0))/(ok (Option i64) Error (none i64))/` | fallible_env failed rc=1 under mutation |
| `envin_cap_err` | `fallible_env` | `/^(defn envGetIntoR /,/^(defn pathJoinR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/` | fallible_env failed rc=1 under mutation |
| `pathjoin_mapping` | `fallible_path` | `/^(defn pathJoinR /,/^(defn pathNormalizeR /s/(err i64 Error (embeddedNul))/(err i64 Error (invalidArgument))/` | fallible_path failed rc=1 under mutation |
| `pathnorm_invalid_map` | `fallible_path` | `/^(defn pathNormalizeR /,/^(defn pathBaseR /s/(err i64 Error (invalidArgument))/(err i64 Error (embeddedNul))/` | fallible_path failed rc=1 under mutation |
| `pathbase_cap_map` | `fallible_path` | `/^(defn pathBaseR /,/^(defn pathDirR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/` | fallible_path failed rc=1 under mutation |
| `pathdir_nul_map` | `fallible_path` | `/^(defn pathDirR /,/^(defn pathToCStringR /s/(if (icmpEq r -2)/(if (icmpEq r -99)/` | fallible_path failed rc=1 under mutation |
| `pathtocstr_success` | `fallible_path` | `/^(defn pathToCStringR /,/^(defn statPathR /s/(ok i64 Error r)/(ok i64 Error (isub r 1))/` | fallible_path failed rc=1 under mutation |
| `stat_status` | `fallible_stat` | `/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpEq st 0)/(if (icmpEq st -1)/` | fallible_stat failed rc=1 under mutation |
| `stat_nul_scan` | `fallible_stat` | `/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpEq (hasNul path len) 1)/(if 0/` | fallible_stat failed rc=1 under mutation |
| `stat_len_cap` | `fallible_stat` | `/^(defn statPathR /,/^(defn lstatPathR /s/(if (icmpGt len 4095)/(if 0/` | fallible_stat failed rc=1 under mutation |
| `stat_precheck` | `fallible_stat` | `/^(defn statPathR /,/^(defn lstatPathR /s/(icmpLt len 0)/(icmpLt len -99)/` | fallible_stat failed rc=1 under mutation |
| `lstat_len_cap` | `fallible_stat` | `/^(defn lstatPathR /,/^(defn dirOpenR /s/(if (icmpGt len 4095)/(if 0/` | fallible_stat failed rc=1 under mutation |
| `diropen_nul_scan` | `fallible_dir` | `/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpEq (hasNul path len) 1)/(if 0/` | fallible_dir failed rc=1 under mutation |
| `diropen_len_cap` | `fallible_dir` | `/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpGt len 4095)/(if 0/` | fallible_dir failed rc=1 under mutation |
| `diropen_mapping` | `fallible_dir` | `/^(defn dirOpenR /,/^(defn dirNextIntoR /s/(if (icmpLt h 0)/(if 0/` | fallible_dir failed rc=1 under mutation |
| `dir_handle_order` | `fallible_dir` | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpLe d 0)/(if (iand (icmpLe d 0) (icmpNe out 0))/` | fallible_dir failed rc=1 under mutation |
| `dir_handle_weaken` | `fallible_dir` | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpLe d 0)/(if 0/` | fallible_dir failed rc=1 under mutation |
| `dir_out_cap` | `fallible_dir` | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (ior (icmpEq out 0) (icmpLt cap 0))/(if 0/` | fallible_dir failed rc=1 under mutation |
| `dir_end` | `fallible_dir` | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fallible_dir failed rc=4 under mutation |
| `dir_cap` | `fallible_dir` | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -3)/(if (icmpEq r -99)/` | fallible_dir failed rc=1 under mutation |
| `dir_err` | `fallible_dir mode r` | `/^(defn dirNextIntoR /,/^(defn dirCloseR /s/(if (icmpEq r -2)/(if (icmpEq r -99)/` | fallible_dir mode r failed rc=1 under mutation |
| `dirclose_handle` | `fallible_dir` | `/^(defn dirCloseR /,$s/(if (icmpLe d 0)/(if 0/` | fallible_dir failed rc=1 under mutation |
| `dirclose_success` | `fallible_dir` | `/^(defn dirCloseR /,$s/(ok i64 Error 0)/(ok i64 Error 1)/` | fallible_dir failed rc=1 under mutation |
| `dirclose_err` | `fallible_dir mode c` | `/^(defn dirCloseR /,$s/(if (icmpEq r -1)/(if (icmpEq r -99)/` | fallible_dir mode c failed rc=1 under mutation |
| `stat_drop` | `fallible_stat` | `/^(defn statPathR /,/^(defn lstatPathR /s/(let old (if (icmpEq 1 1) s s)/(let _ 0/` | fallible_stat fired rc=0 LIVE=1 |

**Inherited gate preservation.** `diff -u talma_c6/check-step.sh
talma_c7/check-step.sh` for the inherited portion (before the appended C7
block) contains the top-level `SRC`/`PARENT_FROZEN`, header/echo, and steps
(1)-(8) label adaptations; the 11 module-set list extensions; and no other
change. The appended C7 block precedes the final size line. No other inherited
assertion, fixture, cap, timeout, threshold, model-corpus call, or older-tier
path reference is changed. The 11 list extensions are exactly:

```
-[ "$C1MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C1MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C2MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C2MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C2DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C2DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C3MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C3MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C3DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C3DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C4MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C4MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C4DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C4DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C5MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C5MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C5DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C5DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C6MOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C6MOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
-[ "$C6DMOD" = "array.talma buffer.talma compare.talma error.talma map.talma option.talma result.talma set.talma sort.talma " ] \
+[ "$C6DMOD" = "array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma " ] \
```

**Identity checks.** `cmp -s` verifies `talma_c7/src/compiler.talma` equals
`talma_c6/src/compiler.talma` and `talma_c7/frozen.clif` equals
`talma_c6/frozen.clif`; fixed-point gates (5) `clif_A == clif_B` and (8)
`clif_B == clif_C` match; `talma_c7/frozen.clif` equals converged `clif_B`,
size 1104842, sha256 `390b27a0...`; c7 source sha256 `f0b7c6ac...`; own
`.clif` has zero prelude functions; source has no top-level `use`/`export`;
seed self-reproduction (`B` emitting `$SRC`) equals `talma_c7/frozen.clif`;
old stdlib and ten collection module hashes match the values above;
`talma_collections/lib/std` contains exactly `array.talma buffer.talma
compare.talma error.talma fallible.talma map.talma option.talma result.talma
set.talma sort.talma`.

## Measurement evidence: commands and outputs

Representative checks used the seed-built compiler with both roots, then ran
directly or under `LD_PRELOAD` with the c7 interposer source embedded in
`talma_c7/check-step.sh`:

```
$ M8 -I talma_collections/lib talma_collections/lib/std/fallible.talma > /tmp/c7work/fallible_alone.clif
$ wc -c /tmp/c7work/fallible_alone.clif
141843 /tmp/c7work/fallible_alone.clif
$ M8 -I talma_collections/lib -I talma_stdlib/lib talma_c7/test/fallible_stat.talma > /tmp/c7work/fallible_stat.clif
$ assembler/target/release/talma_assembler /tmp/c7work/fallible_stat.clif /tmp/c7work/fallible_stat.o && cc -o /tmp/c7work/fallible_stat /tmp/c7work/fallible_stat.o
$ ( cd /tmp/c7work/work && LD_PRELOAD=/tmp/c7work/c7mc.so /tmp/c7work/fallible_stat )
MFL 37 37 0
$ valgrind --leak-check=full --error-exitcode=99 /tmp/c7work/fallible_stat
ERROR SUMMARY: 0 errors from 0 contexts
$ ( cd /tmp/c7work/dirwork && LD_PRELOAD=/tmp/c7work/c7err.so C7_DIRERR=r /tmp/c7work/fallible_dir r )
DIRERR 1 1
$ ( cd /tmp/c7work/dirwork && LD_PRELOAD=/tmp/c7work/c7err.so C7_DIRERR=c /tmp/c7work/fallible_dir c )
DIRERR 0 1
```

`fallible_stat` performs 20 precheck result allocations, 3 creation result
allocations, 4 success `Stat`/`Ok` allocations, 6 missing-path
`Stat`/`Err`/`Error` allocations, and 4 fixture buffer allocations (37 total,
37 frees); the missing-path error arm drops both old `Stat` cells. The
`stat_drop` fault removes the `statPathR` alias bind and measures `LIVE=1` at
rc 0. These observations match the derived allocation rules in `PROPOSAL.md`
§4. Falsifier: any matrix fixture reporting unequal `MALLOC`/`FREE`, nonzero
`LIVE`, a Valgrind definite leak or invalid access, a missing forced-errno arm,
or a fault arm whose target still passes.

## Measurement statement

`talma_c7` makes no performance claim. The compiler source, seed, old stdlib
source, and existing cell shapes are unchanged, so the existing five workloads
and the strings benchmarks are not affected and were not rerun. No
`talma_c7/RESULTS.md` is added. `BENCHMARKS.md` changes only the current-gate
sentence and adds the c7 no-performance-claim note; all benchmark numbers and
historical records are unchanged. If a wrapper timing measurement is recorded
later, it must follow `docs/PERFORMANCE_DISCIPLINE.md` with at least three
input sizes, exact commands, machine, caps, N, minimum/median/variance, flags,
instrument limits, and `RESULTS.md`.

## Deviations and limitations

- The only inherited assertions changed are the 11 module-set list lines
  recorded above. `talma_c1` through `talma_c6` files, c1-c6 module source,
  old stdlib, `talma_m8`, `talma_build.sh`, `talma_collections/ARC-PROPOSAL.md`,
  `RESULTS.md`, benchmark fixtures, and Fungal files are untouched.
- Fixtures declare `(extern "free" ((p ptr)) ptr)` instead of the charter's
  `noreturn` spelling. Declaring `free` with `noreturn` changes the inherited
  prelude `%free` signature and appends a trap after the libc call in
  `talmaFree`, producing SIGILL (rc 132) at the first Talma cell drop in a
  minimal probe; existing modules use `ptr`.
- `fallible_dir` routes the unknown-mode exit through a `badMode () i32` helper
  because a non-tail `if` with an `exit` branch and an `i64` sibling branch in
  a function whose first parameter is `i32` emitted a verifier-invalid
  `jump block(v0)` with the `i32` argument into an `i64` block. The helper
  keeps the `exit` call in tail position. This is a new tracked finding with
  owner compiler/emitter or verifier lowering tier; no compiler change in c7.
- The `envin_len_map` arm mutates the mapped error variant of the
  `envGetIntoR` `nameLen > 4095` precheck because the old `envGetInto`
  returns `-3` for `nameLen > 4095`, the same sentinel as value capacity;
  disabling that condition alone would still map to `Err InsufficientCapacity`
  and would be a dead arm. The other `len > 4095` precheck-disable arms fire.
- The optional `read` `EIO` force is not used; write/read failure mapping is
  exercised by in-range closed fd 999 `EBADF` (9), and the forced interposer
  arms are `readdir` `EACCES` (13) and `closedir` `EIO` (5).
- No trap fixtures are added for `std/fallible`; the wrappers map sentinels
  and status values and libc failure is carried in `Err (IoError lastError)`.
- `use_fallible.talma` is the minimal before-failing fixture and has no heap
  buffer; the six matrix fixtures allocate and free their own buffers.

## Findings disposition

- **`std/fallible` error channel** (resolved in item 3): all 21 wrappers and
  sentinel/status arms measured; old stdlib unchanged. See `PROPOSAL.md` §7.
- **`vtFindByTag` cross-type tag collision** (carried, open): `std/fallible`
  adds no new tagged type; `Option`/`Result`/`Error` are nonrecursive and the
  bare tag read stays correct; fixtures keep concrete root match helpers;
  `mapBootstrapEmpty`/`setBootstrapEmpty` stay. Owner
  compiler/monomorphization tag lookup; no compiler change in c7.
- **c1 generic field-accessor direct surface calls** (carried, open): wrappers
  and fixtures use pattern matches only. Owner compiler/monomorphization.
- **c1/c2 heap-data helper parameter and drop-placement behavior** (carried,
  open): alias binds, non-tail lets, bound literals, and inline/helper match
  shapes achieve `MALLOC == FREE` and `LIVE == 0`; no compiler fix. Owner
  compiler/RC ownership tier.
- **c3 T18 reuse non-fire on nonrecursive single-variant cells** (carried,
  open): no T18 reuse claim for fallible; owner compiler/reuse tier;
  reproducer `talma_c3/test/arr_rebuild.talma`.
- **F3 data-without-malloc latent crash** (carried): imported c1 modules
  declare `malloc`; fallible declares no data/extern; latent crash not fixed.
- **`bufPushDec`/F1, F2, `stringCopy` reconciliation, M9a/M9b poison tail, G10
  fault algebra, prelude-scan conservatism, String-literal valgrind
  temporaries, noncharacter/normalization policy** (carried): fixtures use
  ASCII literals, bound literals, runtime byte stores, and byte buffers; no
  compiler, runtime, poison, drop, or scan change; poison does not cover raw
  libc backing stores.
- **`Stat` allocation cost, `writeAll` zero-progress/byte-count limit,
  `envGetR` pointer lifetime, closed-handle UB, single-threaded scratch**
  (carried/documented): `statPathR`/`lstatPathR` still allocate one 48-byte
  `Stat` cell per call and transfer/drop it; `writeAllR` preserves the old
  loop limit; `envGetR` returns the libc-owned pointer; fixtures avoid
  double-close UB and use in-range closed fd 999; library is single-threaded.
- **c7 new finding: `exit` in non-tail if value with `i32` first parameter**
  (new, worked around): described above; owner compiler/emitter or verifier
  lowering tier.
- **c7 deviation: `free` extern return type** (recorded above): fixtures use
  `ptr`, matching existing modules; `noreturn` triggers SIGILL in `talmaFree`.
- **No performance claim**: explicit in this file, `PROPOSAL.md`, and
  `BENCHMARKS.md`; no benchmark rerun or headline change.
- **No STOP condition fired**: nested types compile/run through the c6 seed;
  no compiler/seed/prelude/cell/drop/loader/old-module change; `Stat` error
  drop, interposer `LIVE == 0`, Valgrind clean, inherited gate preservation,
  old hashes, and gate wall time all met the acceptance conditions.

## Fixture records

All fixtures are committed text; no binaries are committed.

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/use_fallible.talma` | 38 | 930 | `ca9454665258e6e4a53b4c2fcfa77498179f4c724ddab7500eb8651d18c7c0dd` |
| `test/fallible_args_bytes.talma` | 133 | 5964 | `fa09670720fb5b2090ab55b9f760fdc1cf3b66b2fb2d6e462a3b160b2028390a` |
| `test/fallible_io.talma` | 194 | 10074 | `089f9d9c871ac26aa807a105a3e0d3d5a3f6a0027229debc1ab0ec87a309e690` |
| `test/fallible_env.talma` | 172 | 6466 | `b460e1bb04d76da891e2e8af2fd81c0358508104aa2355404acb088f727c83f2` |
| `test/fallible_path.talma` | 254 | 11196 | `81e486f19c8090907f6b9f9ce6db97528a591cb55c84da7b15a69ea8472a26f7` |
| `test/fallible_stat.talma` | 128 | 5497 | `3d0aaaad0210fbe949d18fbca757feaec63f1966b883a67fa94bb8c342612da0` |
| `test/fallible_dir.talma` | 204 | 7651 | `e42189b0d25bfb264d79393703a26975c7a4aa7dc8aeb844e6d2a43df2db37a3` |
