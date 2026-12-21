# talma_o4 proposal: portable fallible wrappers over the new platform layer

As-built record for the fourth tier of the OS/platform abstraction arc
(`talma_platform/ARC-PROPOSAL.md` §3.1, §3.4, §3.5, §3.6, §3.7, §4, §5) and
the portable fallible wrapper contract settled in
`talma_collections/ARC-PROPOSAL.md` §3.6 and `talma_collections/lib/std/fallible.talma`.
Baseline: `main` at `e97d20ce9955149e58dec7ccd154f0b7555206bb`, working tree
clean. Parent seed: `talma_o3/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, compiler decision, and library roots

`talma_o4` is a library-only tier adding the portable module
`talma_platform/lib/std/plat/fallible.talma` over the new layer
(`std/plat/io`, `std/plat/env`, `std/plat/stat`, `std/plat/dir`,
`std/os`), reusing old pure `std/args`, `std/bytes`, `std/path` and c1
`std/option`, `std/result`, `std/error`, preserving the c7 21-wrapper
contract and precheck order, plus the `talma_o4` tier directory with
byte-identical copies of the o3 compiler source and frozen seed, the gate
`talma_o4/check-step.sh`, fixtures in `talma_o4/test/`, and this record plus
`FREEZE_READINESS.md`.

**Compiler decision.** The o3 seed compiles the module with the existing
surface: 11 `(use "...")` forms, exported and private `defn` forms, `ptr` in
`defn` signatures and `Option ptr` constructor type arguments, `let` chains,
`loadI8`, nested `Result`/`Option` type arguments, `match` over `Stat`, and
`i64`/`ptr` boundary calls. No compiler, seed, assembler, driver, `std/os`,
target root, prior portable module, or old module changed. Falsifier: any
required diff to `talma_o4/src/compiler.talma`, any new standalone prelude
name, a standalone compile failure, or a missing imported symbol. None
occurred; O4a measures the standalone compile, symbols, and prelude set, and
O4d measures compiler/seed identity.

**Library roots and `-I` contract.** `std/os` resolves from the target root
`talma_platform/lib/targets/linux-glibc-x86_64/`; `std/plat/*` resolve from
`talma_platform/lib/`; `std/option`, `std/result`, `std/error` resolve from
`talma_collections/lib/`; `std/args`, `std/bytes`, `std/path` resolve from
`talma_stdlib/lib/`. The settled direct roots order is:

```
-I talma_platform/lib/targets/linux-glibc-x86_64 -I talma_platform/lib -I talma_collections/lib -I talma_stdlib/lib
```

The old direct-compiler contract `-I talma_collections/lib -I talma_stdlib/lib`
and the driver contract `talma_build.sh <root> -I talma_collections/lib` are
unchanged. The old eight-file `talma_stdlib/lib/std/` root and the ten-file
`talma_collections/lib/std/` root remain byte-identical. The new root
`talma_platform/lib/` now contains the three o1 target-root files plus the
five portable modules `io.talma`, `env.talma`, `stat.talma`, `dir.talma`, and
`fallible.talma`. Programs that use only old modules still resolve them from
the old roots; equivalence old sides compile with only the old roots.

**Scope as built.** Created `talma_platform/lib/std/plat/fallible.talma`,
`talma_o4/` (`src/`, `frozen.clif`, `check-step.sh`, `test/`, this file,
`FREEZE_READINESS.md`), and updated `.github/workflows/ci.yml`,
`docs/PERFORMANCE_DISCIPLINE.md`, `README.md`, and `BENCHMARKS.md`. Unchanged:
`talma_o4/src/compiler.talma` and `talma_o4/frozen.clif` in content
(byte-identical to o3), the assembler, `talma_build.sh`, `std/os` and
target-root files, `std/plat/{io,env,stat,dir}`, old stdlib, collection
modules, `talma_c1`-`talma_c7`, `talma_o1`-`talma_o3`,
`docs/TOOL_LANGUAGE_PLAN.md`, `talma_platform/ARC-PROPOSAL.md`,
`docs/AUDITOR_HANDOVER.md`, `RESULTS.md`, `STATE.md`, benchmark fixtures, and
Fungal files. No aarch64 target or CLI `--target` (o5), or CI matrix/closure
record (o6) is added.

---

## 2. Baseline

Measured on clean `main` at `e97d20ce` before changes:

- `git rev-parse HEAD` = `e97d20ce9955149e58dec7ccd154f0b7555206bb`;
  `git status --short` was empty; `talma_platform/lib/std/plat/fallible.talma`
  and `talma_o4/` were absent.
- `talma_o3/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_o3/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Target-root hashes: `target-id`
  `b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5`,
  `std/os.talma`
  `6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3`,
  `probe/target_abi.c`
  `d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6`.
- Prior portable module hashes: `io.talma`
  `ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6`,
  `env.talma`
  `fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7`,
  `stat.talma`
  `8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52`,
  `dir.talma`
  `819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d`.
- Old stdlib hashes measured equal to the o3 baseline: `args.talma`
  `fb625fb9...`, `bytes.talma` `23240caa...`, `dir.talma` `0a4ff380...`,
  `env.talma` `3712355a...`, `io.talma` `fff1138a...`, `path.talma`
  `8a242a37...`, `stat.talma` `8d5f4d14...`, `sys.talma` `1f231c90...`.
- Collection hashes measured equal to the o3 baseline: `array.talma`
  `9c1d140d...`, `buffer.talma` `6957ae3f...`, `compare.talma`
  `98647fbc...`, `error.talma` `195f8cae...`, `fallible.talma`
  `52addbe1...`, `map.talma` `e811ea2c...`, `option.talma` `69e38f58...`,
  `result.talma` `35dd3b44...`, `set.talma` `d55677f5...`, `sort.talma`
  `f6f0f826...`. Full hashes are rechecked in O4a and O4d.
- Host: `Linux 7.3.8-378.current x86_64`; `ldd (Solus) 2.44`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`;
  `Python 3.14.11`; `valgrind-3.28.1`; `id -u` = 1000.

---

## 3. Module contract

### 3.1 `talma_platform/lib/std/plat/fallible.talma`

**Shape.** 265 lines, 10256 bytes, sha256
`491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b`.

- Exactly one export form with the 21 c7 wrapper names in order:
  `(export argCountR argIntoR stringToBytesR readOnceR writeAllR openReadR openCreateR openAppendR closeFdR envGetR envGetIntoR pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR statPathR lstatPathR dirOpenR dirNextIntoR dirCloseR)`.
- Exactly 11 `use` forms in this order: `std/option`, `std/result`,
  `std/error`, `std/os`, `std/args`, `std/bytes`, `std/path`,
  `std/plat/io`, `std/plat/env`, `std/plat/stat`, `std/plat/dir`. No old
  `std/io`, `std/env`, `std/stat`, `std/dir`, or `std/sys` import.
- Zero `extern`, `data`, and `bytes` forms; no `exit`/`malloc`/`free`/
  `memcpy` token; no `storeI`.
- Exact defn set (24): the 21 exports plus private helpers `fdInRange`,
  `hasNulGo`, `hasNul`.
- No platform identifier (`linux`, `glibc`, `x86_64`, `aarch64`, `musl`), no
  hardcoded capacity/fd literal (`4095`, `4096`, `2147483648`), no errno
  numeric literal (`2`, `4`, `5`, `9`, `13`), and no mode/flag/offset literal.
  Path/name capacity uses `(osPathMax)` at 8 call sites; errno pass-through
  uses `(osLastError)` at 11 call sites. Portable sentinels (`-1`, `-2`,
  `-3`, `0`, `1`, `3`), the byte mask `255`, and the allowed fd bound
  `2147483647` are the remaining numeric literals.
- `ptr` appears on `defn` signature lines and in five `Option ptr` constructor
  type-annotation lines inside `envGetR` (`(Option ptr)`, `(none ptr)`,
  `(some ptr p)`); the gate rejects `ptr` anywhere else (deviation recorded in
  §11 because Talma requires the concrete type argument on generic
  constructors).
- `statPathR` and `lstatPathR` each contain the exact alias-drop bind
  `(let old (if (icmpEq 1 1) s s) (err Stat Error (ioError (osLastError))))`
  on the status `-1` branch (2 occurrences checked).

### 3.2 Wrapper signatures and mappings

Every path/name precheck uses `len >= osPathMax` / `nameLen >= osPathMax`
(equivalent to the old wrapper's `> 4095`), and every failing new-layer call
reads `(osLastError)` immediately inside the `(ioError (osLastError))`
argument position.

| wrapper | signature | new-layer/old call, precheck order, and mapping |
|---|---|---|
| `argCountR` | `((argc i64)) (Result i64 Error)` | `(argCount argc)` (`std/args`): `-2` -> `Err InvalidArgument`; else `Ok argc`; no precheck; no errno |
| `argIntoR` | `((argc i64) (argv ptr) (index i64) (out ptr) (cap i64)) (Result i64 Error)` | `(argInto ...)`: `-1` -> `Err OutOfRange`, `-2` -> `Err InvalidArgument`, `-3` -> `Err InsufficientCapacity`, else `Ok len`; no precheck; no errno |
| `stringToBytesR` | `((s String) (out ptr) (cap i64)) (Result i64 Error)` | `(stringToBytes ...)` (`std/bytes`): `-1` -> `Err InvalidArgument`, `-2` -> `Err InsufficientCapacity`, else `Ok n`; no precheck; no errno |
| `readOnceR` | `((fd i64) (buf ptr) (cap i64)) (Result i64 Error)` | fd outside `[0,2147483647]` -> `Err InvalidHandle`; `cap < 0` or `buf == 0` -> `Err InvalidArgument`; `r = (readOnce fd buf cap)`; `r == -1` -> `Err (IoError (osLastError))`; else `Ok r` (`0` -> `Ok 0`) |
| `writeAllR` | `((fd i64) (buf ptr) (n i64)) (Result i64 Error)` | fd range -> `Err InvalidHandle`; `n < 0` or `buf == 0` -> `Err InvalidArgument`; `r = (writeAll fd buf n)`; `r == -1` -> `Err (IoError (osLastError))`; else `Ok 0` (EINTR/partial/zero-progress loop retained) |
| `openReadR`, `openCreateR`, `openAppendR` | `((path ptr) (len i64)) (Result i64 Error)` | `path == 0` or `len < 0` -> `Err InvalidArgument`; NUL in first `len` bytes -> `Err EmbeddedNul`; `len >= osPathMax` -> `Err InsufficientCapacity`; call `std/plat/io.openRead`/`openCreate`/`openAppend`; `fd < 0` -> `Err (IoError (osLastError))`; else `Ok fd` |
| `closeFdR` | `((fd i64)) (Result i64 Error)` | fd range -> `Err InvalidHandle`; `r = (closeFd fd)`; `r == -1` -> `Err (IoError (osLastError))`; else `Ok 0` |
| `envGetR` | `((name ptr) (nameLen i64)) (Result (Option ptr) Error)` | `name == 0` or `nameLen <= 0` -> `Err InvalidArgument`; NUL -> `Err EmbeddedNul`; `nameLen >= osPathMax` -> `Err InsufficientCapacity`; `p = (envGet name nameLen)`; `p == 0` -> `Ok (None ptr)`; else `Ok (Some ptr p)`; no errno |
| `envGetIntoR` | `((name ptr) (nameLen i64) (out ptr) (cap i64)) (Result (Option i64) Error)` | `name == 0` or `nameLen < 0` or `out == 0` or `cap < 0` or `nameLen == 0` -> `Err InvalidArgument`; NUL -> `Err EmbeddedNul`; `nameLen >= osPathMax` -> `Err InsufficientCapacity`; `r = (envGetInto name nameLen out cap)`; `r == -1` -> `Ok (None i64)`; `r == -3` -> `Err InsufficientCapacity`; `r == 0` -> `Ok (Some i64 0)`; positive -> `Ok (Some i64 r)`; no errno |
| `pathJoinR` | `((a ptr) (aLen i64) (b ptr) (bLen i64) (out ptr) (cap i64)) (Result i64 Error)` | no wrapper precheck; `(pathJoin ...)`: `-1` -> `Err InvalidArgument`, `-2` -> `Err EmbeddedNul`, `-3` -> `Err InsufficientCapacity`, else `Ok len`; no errno |
| `pathNormalizeR`, `pathBaseR`, `pathDirR`, `pathToCStringR` | `((p ptr) (pLen i64) (out ptr) (cap i64)) (Result i64 Error)` | no wrapper precheck; old `std/path` calls unchanged; same `-1`/`-2`/`-3` mapping; no errno |
| `statPathR`, `lstatPathR` | `((path ptr) (len i64)) (Result Stat Error)` | `path == 0` or `len < 0` -> `Err InvalidArgument`; NUL -> `Err EmbeddedNul`; `len >= osPathMax` -> `Err InsufficientCapacity`; `s = (statPath path len)` / `(lstatPath path len)` (`std/plat/stat`); match `MkStat st sz md bl`: `st == 0` -> `Ok Stat Error s` (cell transferred); else alias-bind old `Stat` (drop) and `Err Stat Error (ioError (osLastError))`; `_` -> `Err Stat Error (invalidArgument)` |
| `dirOpenR` | `((path ptr) (len i64)) (Result i64 Error)` | `path == 0` or `len < 0` -> `Err InvalidArgument`; NUL -> `Err EmbeddedNul`; `len >= osPathMax` -> `Err InsufficientCapacity`; `h = (dirOpen path len)` (`std/plat/dir`); `h < 0` -> `Err (IoError (osLastError))`; else `Ok h` |
| `dirNextIntoR` | `((d i64) (out ptr) (cap i64)) (Result (Option i64) Error)` | `d <= 0` -> `Err InvalidHandle`; `out == 0` or `cap < 0` -> `Err InvalidArgument`; `r = (dirNextInto d out cap)`; `r == -1` -> `Ok (None i64)`; `r == -2` -> `Err (IoError (osLastError))`; `r == -3` -> `Err InsufficientCapacity`; positive packed -> `Ok (Some i64 r)` |
| `dirCloseR` | `((d i64)) (Result i64 Error)` | `d <= 0` -> `Err InvalidHandle`; `r = (dirClose d)`; `r == -1` -> `Err (IoError (osLastError))`; else `Ok 0` |

**Both-module duplication boundary.** The wrapper repeats null/negative/NUL/
capacity prechecks that the new layer also performs. This preserves the c7
wrapper's precheck order and error variants (for example `openReadR` order
`InvalidArgument` before `EmbeddedNul` before `InsufficientCapacity`, and
`dirNextIntoR` `InvalidHandle` before `InvalidArgument`). The wrapper does
not read errno on precheck paths because it never calls the new layer there.

---

## 4. ABI and boundary unchanged

`talma_platform/lib/targets/linux-glibc-x86_64/{target-id,std/os.talma,probe/target_abi.c}`
are byte-identical to o1/o2/o3 and keep the hashes in §2. `std/os` still
exports the 72 settled names, 14 libc externs, and two private scratch bytes.
`std/plat/{io,env,stat,dir}` are byte-identical to o2/o3. `std/plat/fallible`
declares no extern, data, or bytes form and uses only existing new-layer
functions and `std/os` `osPathMax`/`osLastError`; it adds no boundary call and
no ABI field. The inherited O1b/O3b probes remain green unchanged.

---

## 5. Derived complexity and allocation

Derived from the module body and the c1/c7 cell layouts; none is a timing
claim.

| item | derived complexity and allocation | falsifier |
|---|---|---|
| `fdInRange`, `hasNul`/`hasNulGo` | O(1) fd range; O(len) masked byte scan for path/name prechecks, no allocation | scan beyond length, store, or allocation appears |
| `argCountR`, `argIntoR`, `stringToBytesR`, `pathJoinR`, `pathNormalizeR`, `pathBaseR`, `pathDirR`, `pathToCStringR` | O(1) wrapper dispatch plus the delegated old function; old modules own any byte work; no wrapper allocation beyond the returned `Result`/`Error` cell | wrapper loop beyond delegation, or extra cell |
| `readOnceR`, `writeAllR`, `openReadR`, `openCreateR`, `openAppendR`, `closeFdR`, `dirOpenR`, `dirCloseR` | O(len) precheck scan on path wrappers, O(1) on fd/handle wrappers, plus one delegated new-layer call; no wrapper allocation beyond returned cell | scan past length, extra libc call from a precheck, or extra cell |
| `envGetR`, `envGetIntoR`, `dirNextIntoR` | O(len) name precheck scan, then one delegated call; `dirNextIntoR` copies up to `cap` bytes in the delegated module; no wrapper allocation beyond nested `Option`/`Result` cells | work beyond precheck/delegation or missing drop |
| `Result i64 Error` returns | `Ok` 24 bytes; `Err` 24 + 16 bytes for a nullary `Error` variant or 24 + 24 bytes for `IoError` | emitted cell size differs or a nullary variant is assumed immediate |
| `Option` cells | `None` 16 bytes; `Some` 24 bytes | cell size differs |
| `Result (Option ptr) Error` | `Ok` 24 + `Option ptr` cell (`None` 16 -> 40, `Some` 24 -> 48); `Err` 40 or 48 | cell size differs |
| `Result (Option i64) Error` | `Ok` 24 + `Option i64` cell (`None` 16 -> 40, `Some` 24 -> 48); `Err` 40 or 48 | cell size differs |
| `Result Stat Error` | success `Ok` 24 + `Stat` 48 = 72 bytes transferred; error `Err` 24 + `Error` 24 (`IoError`) or 24 + 16 (nullary after precheck) returned after the `Stat` 48 cell is dropped through the alias bind | second `Stat` on success, missing drop on error, or different returned cell sizes |
| `Stat` allocation count | one `Stat` 48-byte cell per `statPathR`/`lstatPathR` call on success and error after prechecks; precheck `Err` returns allocate no `Stat` | measured `MFL` differs from one cell per delegated stat call, or leak on error path |
| fixture buffers | matrices own short buffers through `osMalloc`/`osFree` (args 64; io 16+16+4096+16+4096; env 4096+512; path 32+32+64; stat 4096+4096; dir 512+4096+8) and drop every returned cell through concrete root match helpers | `MALLOC != FREE`, `LIVE != 0`, or missing free |
| module/compiler | no compiler or seed change; `std/plat/fallible` adds no new tagged type and no retained state; single-threaded boundary scratch | compiler/seed diff, new prelude name, or retained state |

---

## 6. Gate plan and fixtures

`talma_o4/check-step.sh` copies `talma_o3/check-step.sh` with `SRC` set to
`talma_o4/src/compiler.talma`, `PARENT_FROZEN` set to `talma_o3/frozen.clif`,
the header and steps (1)-(8)/(5) labels adapted to o4/o3, the ten inherited
new-root list lines extended to the eight-file/five-module sets (six
`O1NEWFILES`/`O2NEWFILES`/`O3NEWFILES` lines and four
`O2PLATTREE`/`O3PLATTREE` lines), and the O4a-O4d block appended before the
final size line. Every other inherited c1-c7, O1, O2, and O3 assertion,
old-root list, hash list, policy block, and model-corpus call is unchanged.
The script is mode 755 and `bash -n` clean.

Fixtures under `talma_o4/test/`:

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/use_fallible.talma` | 38 | 935 | `b1a8abc506cf1ecc5da0afc606c201b5cfe998f2055177bc04bc955db955354d` |
| `test/fplat_args_bytes.talma` | 133 | 6044 | `cd59b1b49091a7d3f79e72a4aa0c4d74feebc78b1156f1d7d8cde5192c0c2e92` |
| `test/fplat_io.talma` | 219 | 9186 | `7b94722786ace4ca0b1438b01925bdf2f33741b818b332f6988a13031469f22d` |
| `test/fplat_env.talma` | 186 | 7877 | `14092fae0dc96cddf278ad42ac2bffd1f557d52117ec44f08aa8d98c0733244c` |
| `test/fplat_path.talma` | 253 | 11163 | `d96a61e3067856d541bcc1ab2dc782735bdbe4fc0f07cdda78614e8fbfe7fc70` |
| `test/fplat_stat.talma` | 127 | 4083 | `0db4109f9847579fcc40f7a7c4bd20efed6dc11e67206304fe62dda4dbb39d56` |
| `test/fplat_dir.talma` | 389 | 13781 | `037f2f27fd81f25a4a9635013bb601ed4ef97b4ae4281bc55d628a3f65e0ad17` |
| `test/fplat_equiv_ioenv.talma` | 253 | 13978 | `017c7977ec39efc551b5b4afb338ecdcb6e6041ca4e746fb1dc4f509eb575f2c` |
| `test/fplat_equiv_fs.talma` | 426 | 18172 | `7c8762c492442a7e4ad7b1e06a0b5d1e55a1db8b5fd7b49597ddb8fedccd4093` |

Each fixture defines concrete root `errCode`/`optI64`/`resI64` match helpers
and uses drop-friendly non-tail let shapes. Matrix fixtures allocate mutable
buffers with `osMalloc`/`osFree`; equivalence fixtures use `extern "malloc"`
and `extern "free"` so the old side compiles under unchanged old roots.

The gate prepares scratch work trees with `o4_file` containing `abc`,
`o4_missing` absent, `o4_dir/` with `o4_a` and `o4_sub/`, `o4_capdir/` with
`longentry`, and `o4_locked/inside` (no o4 permission arm; created 0755).
Fixtures run under `ulimit -v 4000000`, `ulimit -c 0`, and timeouts.

Gate arms:

- **O4a:** exact eight-file new-root set and eight hashes (seven prior hashes
  unchanged, fallible new); old-root eight/ten sets and hashes; exact contract
  (one export with 21 names, 11 imports in settled order, zero
  extern/data/bytes, 24 defns, no platform identifiers or hardcoded
  capacity/errno/mode literals, ptr only in signatures plus the five
  `Option ptr` constructor annotations, required new-layer call snippets,
  `osPathMax` count 8, `osLastError` count 11, two alias-drop binds); standalone
  compile with base string prelude only, all 24 `%D$$fallible$$` symbols, and
  imported `std/os`/`args`/`bytes`/`path`/`plat/io`/`plat/env`/`plat/stat`/`plat/dir`
  and c1 constructor/drop symbols; compile all nine fixtures with the four
  roots; run `use_fallible` exit 0; imported
  `%D$$std_2fplat_2ffallible$$...`, `std_2fos`, and `std_2fplat_2f*` symbol
  checks; before-failing `use_fallible` under target+old roots without the
  platform root, old roots only, and an empty root.
- **O4b:** normal runs of six matrices; `o4direrr.so` forced modes `r`/`c`
  (readdir NULL with errno EACCES, closedir -1 with errno EIO) requiring
  fixture-verified `Err (IoError 13)` / `Err (IoError 5)` and `DIRERR` calls
  >= 1; heap interposer `MFL` on all six matrices with `MALLOC == FREE`,
  `LIVE == 0`, `MALLOC > 0`; `stat_drop` mutation of the `statPathR` alias
  bind requiring `LIVE > 0`; Valgrind `--leak-check=full --error-exitcode=99`
  on five fixtures or explicit absence skip; 58 match-nonempty `sed`
  fire-on-fault arms (54 fixture arms plus 4 forced-mode arms) covering all
  21 wrappers plus precheck order, capacity, mappings, forced modes, and
  errno capture.
- **O4c:** six matrix runs; old/new `fplat_equiv_ioenv` and `fplat_equiv_fs`
  sides generated by match-nonempty `sed` import replacement and compiled
  against old roots only; exit 0/0, equal stdout, and equal `eq_iofile` side
  effect; wrapper coverage summary and instrument-limits info line.
- **O4d:** source/seed byte identity with o3; fixed points (5)/(8); seed
  equals converged `clif_B`; seed size 1104842 and sha256 `390b27a0...`;
  source sha256 `f0b7c6ac...`; zero prelude in own clif; no top-level
  use/export; self-reproduction equals `talma_o4/frozen.clif`; old-root
  eight/ten hashes and module sets; new-root exact eight-file set and all
  eight hashes; `ls` sets for `std/plat`, `std`, and `targets`.

---

## 7. Equivalence evidence

Measured in `bash talma_o4/check-step.sh` (exit 0, wall 117.82s):

- `fplat_equiv_ioenv` new and old sides exit 0/0, both have empty stdout
  (0 bytes), and both leave `eq_iofile` at 5 bytes (`abcde`). The fixture
  covers the 11 args/bytes/io/env wrappers over success and sentinel/error
  arms including `Err (IoError 2)` and `Err (IoError 9)`.
- `fplat_equiv_fs` new and old sides exit 0/0 and both have empty stdout
  (0 bytes). The fixture covers the 10 path/stat/dir wrappers over success and
  sentinel/error arms including `MkStat` status/size/blocks, missing stat/path
  `Err (IoError 2)`, dir drain membership/count/end, and invalid handles.
- Old sides were generated in scratch by replacing `(use "std/plat/fallible")`
  with `(use "std/fallible")`, and for the fs fixture also
  `(use "std/stat")` for `(use "std/plat/stat")`, checked by `cmp -s` to
  differ from the new side and by grep for the old import names. Both old
  sides compile with `-I talma_collections/lib -I talma_stdlib/lib` only.
- Falsifier: any old-side compile failure, exit-code difference, stdout
  difference, or output-file difference on a settled arm.

---

## 8. Standalone, errno, interposer, heap, Valgrind, and fault evidence

Measured lines (full O4 gate output in `FREEZE_READINESS.md`):

- Standalone compile of `fallible.talma` with the four roots exits 0 and emits
  a 137817-byte `.clif` containing all 24 `%D$$fallible$$...` defns. The
  standalone prelude set is exactly `talmaDecRc`, `talmaDropClosure`,
  `talmaDropString`, `talmaFree`, `talmaIncRc`, `talmaPoison`, `talmaRcDebug`,
  `talmaRcGuard`, `talmaRcMax`, `talmaStrByte`, `talmaStrCopy`,
  `talmaStrPoisonTail`, matching the c7 set; no format/view/utf8 prelude is
  added.
- Errno capture: `readOnceR`/`writeAllR`/`open*R`/`closeFdR`/
  `statPathR`/`lstatPathR`/`dirOpenR`/`dirNextIntoR`/`dirCloseR` read
  `(osLastError)` immediately in the `ioError` argument position after the
  failing new-layer call. Measured evidence is fixture-verified
  `Err (IoError 2)` (ENOENT), `Err (IoError 9)` (EBADF on closed fd 999),
  forced `readdir` EACCES `Err (IoError 13)`, forced `closedir` EIO
  `Err (IoError 5)`, and ten errno-capture fault arms that replace
  `(ioError (osLastError))` with `(ioError 0)` and make their fixtures fail.
  `envGetR`/`envGetIntoR` and the args/bytes/path wrappers do not read errno.
- Forced dir errors: `DIRERR r 1` with fixture-verified
  `Err (IoError 13)` and `osLastError == osErrnoAcces`; `DIRERR c 1` with
  fixture-verified `Err (IoError 5)` and `osLastError == osErrnoEio`.
- Heap interposer: `fplat_args_bytes MFL 35 35 0`, `fplat_io MFL 94 94 0`,
  `fplat_env MFL 68 68 0`, `fplat_path MFL 74 74 0`,
  `fplat_stat MFL 36 36 0`, `fplat_dir MFL 118 118 0`. All six have
  `MALLOC == FREE`, `LIVE == 0`, and `MALLOC > 0`.
- `stat_drop`: mutating the `statPathR` alias bind to `(let _ 0` (verified
  by `cmp -s`) and rebuilding `fplat_stat` yields `rc=0`, `LIVE=1` under the
  heap interposer.
- Valgrind 3.28.1 with `--leak-check=full --error-exitcode=99` reported
  `ERROR SUMMARY: 0 errors` with no invalid read/write and no definite leak
  on `fplat_io`, `fplat_env`, `fplat_path`, `fplat_stat`, and `fplat_dir`;
  the gate prints an explicit skip when Valgrind is absent.
- All 58 match-nonempty fault arms fired: 54 fixture arms (`rc=1`, with
  `dir_end` at `rc=4`) and 4 forced-mode arms (`rc=1`), covering every wrapper
  plus the named precheck/order/capacity/mapping arms and ten errno-capture
  arms. `stat_drop` is the separate heap arm (`rc=0`, `LIVE=1`). Exact
  mutations and results are in `FREEZE_READINESS.md`.

---

## 9. Measurement statement

`talma_o4` makes no performance claim. No runtime timing benchmark was run,
no benchmark fixture was changed, and the existing five workloads and strings
benchmarks were not rerun; `BENCHMARKS.md` numbers and historical records are
unchanged. No `RESULTS.md` is added. Derived complexity and allocation are in
§5; functional instruments, interposer modes, heap/Valgrind lines, fault arms,
and hashes are recorded in `FREEZE_READINESS.md`.

---

## 10. Findings disposition

- **Old/new duplicate fallible wrappers and reconciliation trigger** (new o4
  finding): old `std/fallible` remains frozen with hash `52addbe1...`. The new
  `std/plat/fallible` duplicates its fixture-visible wrapper behavior over the
  new layer so old-side and new-side behavior can be compared. Reconciliation
  (repointing inherited fixtures/driver defaults or deleting old OS-facing
  modules) belongs to a later tier permitted to update inherited pinned lists
  (`talma_o5`/`talma_o6` closure/driver tiers). o4 changes no old module.
- **Precheck duplication between fallible and `std/plat`** (new o4 finding):
  the wrapper repeats null/negative/NUL/capacity checks that `std/plat/{io,env,dir}`
  also performs. The wrapper prechecks preserve c7 error-variant order; after
  prechecks the new layer's own sentinel returns are mapped through the
  wrapper's error branches. No behavioral divergence was measured on the
  settled arms; equivalence pairs cover the overlap.
- **Errno capture after new-layer calls and preserved conflation** (new o4
  record): `std/plat/stat` still returns a conflated status `0`/`-1`; the
  wrapper reads `osLastError` after the status `-1` path. The measured
  `statPath`/`lstatPath` ENOENT arms return `Err (IoError 2)` on the baseline
  target, and the `errno_stat`/`errno_lstat`/`errno_diropen`/`errno_dirnext`/
  `errno_dirclose`/`errno_readonce`/`errno_write`/`errno_openread`/
  `errno_openappend`/`errno_closefd` arms show the fixtures observe the errno
  value. A future target where a `Stat` allocation clobbers errno would fail
  these arms and require a boundary change, not a wrapper change.
- **`writeAllR` zero-progress errno limit** (carried from c7): `std/plat/io`
  retains the `EINTR` retry and zero-progress error loop; a zero-progress
  return gives `-1` and the wrapper maps `Err (IoError (osLastError))`. The
  errno at that point may be stale; no partial byte count is exposed.
- **`envGetR`/`envGetIntoR` do not read errno** (new o4 record): env failures
  are sentinel/status arms (`Ok None` for unset, `Ok (Some 0)` for empty,
  `Err InsufficientCapacity` for capacity) and never produce `IoError`; the
  wrapper does not read `osLastError` on these paths.
- **`Stat` error-path drop and `Result Stat Error` ownership** (new o4
  record): `statPathR`/`lstatPathR` transfer the `Stat` cell into `Ok` on
  status `0`; on status `-1` the alias bind drops the old cell before
  returning `Err (IoError ...)`. Ownership of the success cell follows the
  c1 `Result`/`Stat` drop walkers; fixtures match through concrete root
  helpers and the heap interposer reports `LIVE == 0`. The `stat_drop`
  mutation makes `LIVE == 1`.
- **Forced-interposer and heap/Valgrind limits** (carried): forced `readdir`
  EACCES/`closedir` EIO modes force the libc failure path and do not test the
  kernel; the heap interposer counts `malloc`/`free` and cannot attribute a
  leak to a field; Valgrind cannot see RC imbalance that nets to zero; a
  single-run measurement is not a performance finding.
- **Fixtures define concrete root `Option`/`Result`/`Error` helpers** (new o4
  record): `std/plat/fallible` adds no new tagged type; the `vtFindByTag`
  cross-type collision finding is carried unchanged, and fixtures match
  `Result`/`Option`/`Error`/`Stat` through root concrete helpers with
  drop-friendly alias binds.
- **c1/c2 heap-data helper parameter/drop placement** (carried): fixtures use
  alias binds and non-tail let shapes; all six matrices report
  `MALLOC == FREE` and `LIVE == 0` under the heap interposer.
- **c7 `free` extern return type and `exit` non-tail shape** (carried):
  `std/os` still binds `free` with `ptr` return; fixtures use `(extern "exit"
  ((code i32)) noreturn)` only inside `i64`-first helpers and tail branches;
  no compiler or runtime change is requested.
- **T18 reuse, `Stat` allocation cost, single-threaded scratch,
  closed-handle UB, `envGetR` pointer lifetime, G5 Valgrind host condition,
  noncharacter/normalization, `stringCopy`, M9a/M9b, G10, prelude-scan
  conservatism, and String-literal Valgrind temporaries** (carried from
  o1-o3/c1-c7): o4 adds no new tagged type, uses only ordinary
  `Option`/`Result`/`Error`/`Stat` cells, keeps one `Stat` cell per
  `statPathR`/`lstatPathR` call, uses the single-threaded boundary scratch,
  and makes no reuse or performance claim. Owners are unchanged from the
  prior records.
- **Deferrals** (carried): no aarch64 target or CLI `--target` (o5), no CI
  matrix or `ARC-CLOSURE.md` (o6), no performance claim or `RESULTS.md`.

---

## 11. Deviations and limits

- **`ptr` outside signature lines.** The charter says `ptr` only in
  signatures, but the settled wrapper contract returns
  `(Result (Option ptr) Error)` from `envGetR` and Talma requires explicit
  type arguments on generic constructors. `fallible.talma` therefore has five
  non-signature `ptr` lines, all inside `envGetR` constructor type arguments
  (`(Option ptr)`, `(none ptr)`, `(some ptr p)`). The gate rejects `ptr`
  anywhere outside `defn` signature lines and those constructor annotation
  lines, and asserts the non-signature count is exactly 5. Falsifier: any
  `ptr` in a load/store/extern/data/bytes position fails O4a.
- **`envin_len` precheck masking.** Disabling the `envGetIntoR` `nameLen >=
  osPathMax` precheck would be masked because `std/plat/env.envGetInto`
  itself returns `-3` for `nameLen >= osPathMax`, which the wrapper maps to
  `InsufficientCapacity`. The gate therefore uses the mapped-variant arm
  `envin_len_map` (insufficientCapacity -> embeddedNul) plus the
  `envget_len_cap` disable arm for `envGetR`; `envin_len_map` fires `rc=1`.
  The `envGetR` disable arm also fires because `std/plat/env.envGet` returns
  `0` for capacity, which maps to `Ok None` instead of the precheck `Err`.
- **Capacity-boundary test design.** The path wrappers use 4095-byte existing
  paths (`./` x 2044 + `o4_file` or `o4_dir/`) to make 4095 reach libc and
  4096 return `InsufficientCapacity`; `openReadR`/`openCreateR`/`openAppendR`
  and `statPathR`/`lstatPathR`/`dirOpenR` fixtures test 4096 capacity and
  NUL+4096 order. Capacity fault arms disable the precheck (`(if 0)`) or
  mutate the mapped variant, avoiding out-of-bounds copies; every arm fires
  without a compiler/runtime change.
- **`stat_drop` LIVE count.** The mutation `(let old ...)` -> `(let _ 0)`
  produced `LIVE=1` in the gate run and `LIVE=2` in an independent `/tmp`
  probe of the same mutation; both are `> 0`. The gate requires `LIVE > 0`
  and records the gate value.
- **Equivalence fixture division.** `fplat_equiv_ioenv` covers the 11
  args/bytes/io/env wrappers and `fplat_equiv_fs` covers the 10
  path/stat/dir wrappers; together they cover all 21. Both old sides use
  `extern "malloc"`/`extern "free"` and literals so old roots suffice.
- **No permission arm in o4.** The scratch tree creates `o4_locked/inside`
  mode 0755; no o4 permission arm is required by the settled contract, and
  EACCES is exercised through the forced `o4direrr.so` readdir mode.
- **Host condition.** Host uid is 1000 and the scratch filesystem reports
  known `d_type` values (`osDtDir`/`osDtReg`) so the dir matrix requires them;
  a host whose filesystem reports `DT_UNKNOWN` for known entries would fail
  the dir matrix and trigger the STOP condition rather than silently weaken
  coverage.
- **No files changed outside scope.** No compiler, seed, assembler,
  `std/os`/target file, `std/plat/{io,env,stat,dir}`, old stdlib, collection
  module, `talma_o1`-`talma_o3`, `talma_c1`-`talma_c7`, `talma_build.sh`,
  `docs/TOOL_LANGUAGE_PLAN.md`, `talma_platform/ARC-PROPOSAL.md`,
  `docs/AUDITOR_HANDOVER.md`, `RESULTS.md`, `STATE.md`, benchmark fixture, or
  Fungal file changed.
- **No STOP condition fired.** The o3 seed compiled the module with the
  settled 11 imports and four roots; nested `Result` types and `MkStat`
  matching worked; errno values (2, 5, 9, 13) were captured through the new
  layer without changing `std/os` or `std/plat/stat`; old/new equivalence
  compiled and ran; heap, Valgrind, forced modes, and `stat_drop` reached
  their required results; all 58 match-nonempty fault arms fired (plus the
  separate `stat_drop` heap arm); the local gate took 117.82s, below the 15-minute CI timeout.
