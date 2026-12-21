# talma_o2 proposal: portable stream and environment modules over std/os

As-built record for the second tier of the OS/platform abstraction arc
(`talma_platform/ARC-PROPOSAL.md` §3.1, §3.5, §3.6, §3.7, §4, §5). Baseline:
`main` at `f4e8e837d432dfdb99c7d2eed1ff16b8d7db6bda`, working tree clean.
Parent seed: `talma_o1/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, compiler decision, and library roots

`talma_o2` is a library-only tier adding the portable modules
`talma_platform/lib/std/plat/io.talma` and
`talma_platform/lib/std/plat/env.talma` over the `std/os` boundary, plus the
`talma_o2` tier directory with byte-identical copies of the o1 compiler source
and frozen seed, the gate `talma_o2/check-step.sh`, fixtures in `talma_o2/test/`,
and this record plus `FREEZE_READINESS.md`.

**Compiler decision.** The o1 seed compiles both portable modules with the
existing surface: `(use "std/os")`, exported and private `defn` forms, `ptr`
types in function signatures only, `let` chains, `storeI8`/`loadI8`, and
i64/ptr boundary calls. Falsifier: any required diff to
`talma_o2/src/compiler.talma`, any new prelude name in a standalone module
clif, or a standalone compile failure. None occurred; O2a measures standalone
compiles and exact base-prelude sets, and O2d measures compiler identity.

**Library roots and `-I` contract.** `std/os` resolves from the target root
`talma_platform/lib/targets/linux-glibc-x86_64/`; `std/plat/io` and
`std/plat/env` resolve from `talma_platform/lib/`. The settled direct roots
order is:

```
-I talma_platform/lib/targets/linux-glibc-x86_64 -I talma_platform/lib -I talma_collections/lib -I talma_stdlib/lib
```

The old direct-compiler contract `-I talma_collections/lib -I talma_stdlib/lib`
and the driver contract `talma_build.sh <root> -I talma_collections/lib` are
unchanged. The old eight-file `talma_stdlib/lib/std/` root and the ten-file
`talma_collections/lib/std/` root remain byte-identical. The new root
`talma_platform/lib/` now contains the three o1 target-root files plus the two
o2 portable modules. Programs that use only the old modules still resolve them
from the old roots; old-side equivalence fixtures compile with only the old
roots.

**Scope as built.** Created the two portable modules, `talma_o2/` (`src/`,
`frozen.clif`, `check-step.sh`, `test/`, this file, `FREEZE_READINESS.md`),
and updated `.github/workflows/ci.yml`, `docs/PERFORMANCE_DISCIPLINE.md`,
`README.md`, and `BENCHMARKS.md`. Unchanged: `talma_o2` and `talma_o1`
compiler sources and seeds in content (`cmp -s` exit 0), the assembler,
`talma_build.sh`, `std/os` and target-root files, old stdlib, collection
modules, `talma_c1`-`talma_c7`, `talma_o1`, `docs/TOOL_LANGUAGE_PLAN.md`,
`talma_platform/ARC-PROPOSAL.md`, `RESULTS.md`, `STATE.md`, benchmark
fixtures, and Fungal files.

---

## 2. Baseline

Measured on clean `main` at `f4e8e83` before changes:

- `git rev-parse HEAD` = `f4e8e837d432dfdb99c7d2eed1ff16b8d7db6bda`;
  `git status --short` was empty; `talma_platform/lib/std/` and `talma_o2/`
  were absent.
- `talma_o1/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_o1/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- New-root baseline files: `target-id` sha256
  `b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5`,
  `std/os.talma` sha256
  `6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3`,
  `probe/target_abi.c` sha256
  `d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6`.
- Old stdlib hashes measured equal to the o1 baseline: `args.talma`
  `fb625fb9...`, `bytes.talma` `23240caa...`, `dir.talma` `0a4ff380...`,
  `env.talma` `3712355a...`, `io.talma` `fff1138a...`, `path.talma`
  `8a242a37...`, `stat.talma` `8d5f4d14...`, `sys.talma` `1f231c90...`.
- Collection hashes measured equal to the o1 baseline: `array.talma`
  `9c1d140d...`, `buffer.talma` `6957ae3f...`, `compare.talma`
  `98647fbc...`, `error.talma` `195f8cae...`, `fallible.talma`
  `52addbe1...`, `map.talma` `e811ea2c...`, `option.talma` `69e38f58...`,
  `result.talma` `35dd3b44...`, `set.talma` `d55677f5...`, `sort.talma`
  `f6f0f826...`. Full hashes are rechecked in O2a and O2d.
- Host: `Linux 7.3.8-378.current x86_64`; `ldd (Solus) 2.44`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1`; `python3 3.14.11`;
  `valgrind-3.28.1`. The target-id file contains `linux-glibc-x86_64` plus
  one newline.

---

## 3. Module contracts

### 3.1 `talma_platform/lib/std/plat/io.talma`

**Shape.** 84 lines, 2427 bytes, sha256
`ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6`.

- Exactly one export form:
  `(export fdStdin fdStdout fdStderr readOnce writeAll openRead openCreate openAppend closeFd)`.
- Exactly one `use` form: `(use "std/os")`.
- Zero `extern`, `data`, `bytes`, `Option`, `Result`, and `Error` forms.
- Exact defn set (13): the nine exports plus private helpers `fdValid`,
  `ioWriteGo`, `ioPathScanNul`, `ioOpenPath`.
- No platform identifier (`linux`, `glibc`, `x86_64`, `aarch64`, `musl`), no
  hardcoded platform numbers or flag/mode literals. The numeric literals are
  the derived fd constants `0`, `1`, `2`, the control sentinels `-1`, `-2`,
  `-3`, `0`, `1`, and the i32 fd-range upper bound `2147483647` in `fdValid`.
- `ptr` appears only in `defn` signature lines.
- Boundary names used: `osRead`, `osWrite`, `osOpen`, `osClose`,
  `osLastError`, `osErrnoIntr`, `osPathMax`, `osCopyScratch`, `osORdOnly`,
  `osOWrOnly`, `osOCreat`, `osOTrunc`, `osOAppend`, `osMode0644`. The module
  does not mention `osMalloc`, `osFree`, `osGetenv`, or `osMemcpy`.

**Semantics.** Derived from the module body and matching old `std/io` on the
baseline target:

- `fdStdin () i64 0`, `fdStdout () i64 1`, `fdStderr () i64 2`.
- `fdValid fd` is `(iand (icmpGe fd 0) (icmpLe fd 2147483647))`.
- `readOnce fd buf cap`: `fdValid` false, `cap < 0`, or `buf == 0` returns
  `-2`; otherwise `osRead fd buf cap`, returning `-1` on a negative libc
  result and otherwise the count (`0` at EOF; `cap == 0` calls libc `read`
  with length zero).
- `writeAll fd buf n`: `fdValid` false, `n < 0`, or `buf == 0` returns `-2`
  in that check order, so `buf == 0` with `n == 0` returns `-2`; then `n == 0`
  returns `0`; otherwise `ioWriteGo fd buf n 0`.
- `ioWriteGo fd buf n off`: returns `0` when `off >= n`. Otherwise calls
  `osWrite fd (iadd buf off) (isub n off)`. A negative result retries at the
  same offset when `osLastError` equals `osErrnoIntr`, else returns `-1`. A
  zero result returns `-1`. A positive result recurses with `off + w`.
- `ioPathScanNul p n i`: returns `1` if any of the first `n` bytes is NUL,
  else `0`; each byte load is masked with `255`.
- `ioOpenPath path len flags mode`: precheck order is `path == 0` -> `-2`,
  `len < 0` -> `-2`, NUL found in the first `len` bytes -> `-2`,
  `len >= osPathMax` -> `-3`, `osCopyScratch path len == 0` -> `-3`, then
  `osOpen sp flags mode` returning `-1` for a negative result or the `fd`.
  The NUL scan precedes the capacity check, so an embedded NUL with
  `len >= osPathMax` returns `-2`; `len == 4095` is passed to libc and
  `len == 4096` returns `-3`.
- `openRead path len` calls `ioOpenPath` with `(osORdOnly)` and mode `0`.
- `openCreate path len` uses flags `(ior (ior (osOWrOnly) (osOCreat))
  (osOTrunc))` and mode `(osMode0644)`.
- `openAppend path len` uses flags `(ior (ior (osOWrOnly) (osOCreat))
  (osOAppend))` and mode `(osMode0644)`.
- `closeFd fd`: `fdValid` false -> `-1`; otherwise `osClose fd`, returning
  `0` when the libc result is `0` and `-1` otherwise.

No allocation, data cell, errno read beyond `writeAll`'s `osErrnoIntr` retry
check, or private scratch exists in this module. Path conversion uses the
boundary's `osCopyScratch` and its shared `osPathScratch`.

### 3.2 `talma_platform/lib/std/plat/env.talma`

**Shape.** 66 lines, 2211 bytes, sha256
`fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7`.

- Exactly one export form: `(export envGet envGetInto)`.
- Exactly one `use` form: `(use "std/os")`.
- Zero `extern`, `data`, `bytes`, `Option`, `Result`, and `Error` forms.
- Exact defn set (6): the two exports plus private helpers `envByteAt`,
  `envHasNul`, `envScanValLen`, `envCopyVal`.
- No platform identifier or hardcoded platform number/flag/mode literal.
  Numeric literals are only `0`, `1`, `-1`, `-2`, `-3`.
- `ptr` appears only in `defn` signature lines.
- Boundary names used: `osPathMax`, `osGetenv`, `osCopyScratch`. The module
  does not mention `osLastError`, `osErrno*`, `osMalloc`, `osFree`, or
  `osMemcpy`; `std/plat/env` does not read errno because old `std/env`
  returned only its sentinels.

**Semantics.** Derived from the module body and matching old `std/env` on the
baseline target:

- `envByteAt p i` loads one byte masked with `255`.
- `envHasNul p n i` returns `1` when any of the first `n` bytes is NUL, else
  `0`.
- `envScanValLen p i` returns the byte length up to the first NUL.
- `envCopyVal src dst i n` copies `n` bytes with masked 8-bit loads/stores and
  returns `n`.
- `envGet name nameLen`: `name == 0` -> `0`; `nameLen <= 0` -> `0`; NUL in
  the first `nameLen` bytes -> `0`; `nameLen >= osPathMax` -> `0`;
  `osCopyScratch name nameLen == 0` -> `0`; otherwise returns `(osGetenv sp)`.
  The returned pointer is the libc-owned `getenv` pointer and is not copied
  or retained by the module.
- `envGetInto name nameLen out cap`: precheck order is `name == 0` -> `-2`,
  `nameLen < 0` -> `-2`, `out == 0` -> `-2`, `cap < 0` -> `-2`,
  `nameLen == 0` -> `-2`, NUL in the first `nameLen` bytes -> `-2`,
  `nameLen >= osPathMax` -> `-3`, `osCopyScratch name nameLen == 0` -> `-3`.
  Then `v = osGetenv sp`: `v == 0` (unset) -> `-1`; `vlen = envScanValLen v 0`;
  `vlen == 0` (empty) -> `0`; `vlen > cap` -> `-3`; otherwise copies `vlen`
  bytes to `out` via `envCopyVal` and returns `vlen`. The output buffer is
  untouched on every error and on the empty (`0`) return. Embedded NUL with
  `nameLen == 4096` returns `-2` because the NUL scan precedes the capacity
  check; `nameLen == 4095` is passed to libc `getenv`.

No allocation, data cell, private scratch, or errno read exists in this
module. Name conversion uses the boundary's `osCopyScratch` and its shared
`osPathScratch`.

---

## 4. ABI and boundary unchanged

`talma_platform/lib/targets/linux-glibc-x86_64/{target-id,std/os.talma,probe/target_abi.c}`
are byte-identical to o1 and keep the hashes in §2. `std/os` still exports the
72 settled names, 14 libc externs, and two private scratch bytes. The o2
modules add no extern form and no new boundary call; they use existing `std/os`
wrappers and constants only. The o1 ABI compare and mismatch/host/target/
module arms run unchanged in the inherited O1b block. No ABI change or
boundary addition is introduced.

---

## 5. Derived complexity and allocation

All entries are derived from the module bodies; none is a timing claim.

| item | derived complexity and allocation | falsifier |
|---|---|---|
| `ioPathScanNul` | O(len) masked byte loads, no allocation, bounded by caller's `len` | a load beyond `len` or heap use appears |
| `osCopyScratch` copy in `ioOpenPath`/`envGet`/`envGetInto` | O(len) masked copy into the boundary's static 4096-byte `osPathScratch`, no heap allocation | copy cost grows faster than O(len), allocation appears, or `osCopyScratch` is bypassed |
| `readOnce` | O(1) prechecks plus one `osRead` syscall, no allocation | extra loop over `cap` bytes or allocation appears |
| `writeAll`/`ioWriteGo` | O(n) bytes written; at most one `osWrite` syscall per progress step, plus retries while `osLastError == osErrnoIntr` at the same offset; no allocation | more than one syscall per progress step, a lost EINTR retry, or allocation appears |
| `openRead`/`openCreate`/`openAppend` | O(len) NUL scan plus O(len) scratch copy plus one `osOpen` syscall, no allocation | loop beyond `len`, missing precheck, or allocation appears |
| `closeFd` | O(1) validity check plus one `osClose` syscall, no allocation | loop or allocation appears |
| `envGet` | O(nameLen) NUL scan plus O(nameLen) scratch copy plus one libc `getenv` call, no allocation | extra scan beyond `nameLen`, allocation, or retained pointer copy appears |
| `envGetInto` | O(nameLen + valueLen) scans/copies plus one libc `getenv` call, no allocation; output copy is bounded by `cap` after `vlen > cap` check | copy past `cap` or past `vlen`, allocation, or output write on error/empty appears |
| both modules | zero Talma data cells, zero `Option`/`Result`/`Error`, zero heap allocations, single-threaded shared boundary scratch, no `Stat` cell | heap interposer `MALLOC > 0` for module work, a Talma RC cell, or shared scratch used across threads safely |

Measured allocation evidence: `io_matrix` uses one `osMalloc 32` read buffer
freed with `osFree`, and its heap interposer line is `MFL 1 1 0`; `env_matrix`
uses only static buffers and its line is `MFL 0 0 0`. The modules themselves
add no heap calls.

---

## 6. Gate plan and fixtures

`talma_o2/check-step.sh` copies `talma_o1/check-step.sh` with `SRC` set to
`talma_o2/src/compiler.talma`, `PARENT_FROZEN` set to
`talma_o1/frozen.clif`, the header and steps (1)-(8)/(5) labels adapted to
o2/o1, three inherited new-root list lines extended to the five-file set
(`O1LIBTREE` and the O1a/O1d `O1NEWFILES` expectations), and the O2a-O2d block
appended before the final size line. Every other inherited c1-c7 and O1
assertion, all old-root lists and hashes, `O1TARGETS`, `O1D_NEWHASHES`, and
policy blocks are unchanged. The script is mode 755 and `bash -n` clean.

Fixtures under `talma_o2/test/`:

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

Gate arms:

- **O2a:** new-root exact set (`std/plat/{env,io}.talma` plus three o1 files)
  and five hashes; old-root eight/ten file sets and hashes rechecked; exact
  module contracts for both modules (exports, one `std/os` use, zero
  extern/data/bytes and type mentions, exact defn sets, no platform
  identifiers or hardcoded platform/flag/mode literals, required boundary
  names, `ptr` confined to defn signatures); standalone compiles with the base
  eight-name prelude only and all standalone and `std_2fos` symbols; fixture
  compiles/runs with the settled roots; imported symbol checks for all module
  defns in every fixture clif; before-failing `use_io`/`use_env` under target
  + old roots without the platform root, old roots only, and an empty root,
  each naming `std/plat/io` or `std/plat/env` with `module not found`.
- **O2b:** `o2fd.so` open/openat/close interposer positive run of `io_fdloop`
  requiring `OPEN == CLOSE`, `LIVE == 0`, `OPEN > 0`; `close_skip` fault arm
  requiring `LIVE > 0`; `o2write.so` `O2_WMODE` partial/EINTR/zero modes with
  `WRI` counts and file-content checks; heap interposer `MFL` on `io_matrix`
  (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`) and `env_matrix` (`LIVE == 0`,
  recorded counts); Valgrind memcheck or explicit absence skip on `io_matrix`,
  `env_matrix`, `io_modes` ok, `io_equiv`, `env_equiv`; 13 match-nonempty
  `sed` fire-on-fault arms (`open_flags_create`, `openappend_flags`,
  `write_eintr`, `write_zero`, `write_partial`, `path_nul`, `path_capacity`,
  `fd_valid`, `env_unset`, `env_empty`, `env_capacity`, `env_name_nul`,
  `env_len_cap`).
- **O2c:** normal `io_matrix`/`env_matrix` runs with coverage info; old/new
  `io_equiv` and `env_equiv` pairs in identically prepared scratch cwds and
  the controlled env; old side generated by match-nonempty `sed` of the import
  line and compiled against only the old roots; both exit 0 and stdout/file
  outputs compare equal; info line states coverage and instrument limits.
- **O2d:** source/seed byte identity with o1; fixed points (5)/(8); seed equals
  converged `clif_B`; seed size 1104842 and sha256 `390b27a0...`; source sha256
  `f0b7c6ac...`; zero prelude in own clif; no top-level use/export;
  self-reproduction equals `talma_o2/frozen.clif`; old-root eight/ten hashes
  and sets; new-root five-file set and all five hashes; `ls` of
  `talma_platform/lib/std` and `std/plat`.

---

## 7. Equivalence evidence

Measured in `bash talma_o2/check-step.sh` (exit 0, local wall time 115.01s):

- `io_matrix` and `env_matrix` exit 0; their check arms are listed in the
  gate output and in `FREEZE_READINESS.md`.
- `io_equiv` new and old sides exit 0 and print the same 11-byte stdout
  `io-equiv-ok`; the created `eq_io_file` contents compare equal (7 bytes).
- `env_equiv` new and old sides exit 0 under
  `env -u O2UNSET O2EMPTY= O2VAL=v O2LONG=<300 x>` and both have empty stdout
  (0 bytes).
- The old sides were generated by replacing only `(use "std/plat/io")` with
  `(use "std/io")` and `(use "std/plat/env")` with `(use "std/env")` in scratch
  copies, checked by `cmp -s` to differ from the new side, then compiled with
  `-I talma_collections/lib -I talma_stdlib/lib` against the unchanged old
  modules. Falsifier: any old-side compile failure, exit-code difference,
  stdout difference, or file difference.

The equivalence fixtures test only the overlapping old exports and use only
portable calls (`fdStdin`, `fdStdout`, `fdStderr`, `readOnce`, `writeAll`,
`openRead`, `openCreate`, `openAppend`, `closeFd`; `envGet`, `envGetInto`).
They do not test `std/os`-only symbols, and the old modules remain frozen.

---

## 8. Measurement statement

`talma_o2` makes no performance claim. No runtime timing benchmark is required
or recorded, no benchmark fixture was changed, and the existing five workloads
and strings benchmarks were not rerun; `BENCHMARKS.md` numbers and historical
records are unchanged. No `RESULTS.md` is added. Derived complexity and
allocation are in §5; functional instruments, interposer lines, Valgrind
lines, fault arms, and hashes are recorded in `FREEZE_READINESS.md`.

---

## 9. Findings disposition

- **Old/new duplicate OS wrappers and reconciliation trigger** (new o2
  finding): old `std/io` and `std/env` remain frozen with their pinned hashes.
  The new portable modules duplicate their fixture-visible behavior over
  `std/os` so old-side and new-side behavior can be compared. The arc's
  reconciliation trigger is the later closure/driver tier (o5/o6) when all
  portable modules and target selection exist; o2 does not modify old modules
  or redirect imports automatically. Owner o5/o6 arc closure.
- **`envGet` pointer lifetime** (carried, now implemented): `envGet` returns
  the libc-owned `osGetenv` pointer unchanged. The module does not copy or
  retain it; `env_matrix` checks the returned bytes immediately. Owner API
  later for any copy/owned-string layer.
- **`writeAll` zero-progress and partial-write limits** (carried, now
  implemented): zero-progress returns `-1`; partial progress loops until
  `off >= n`; EINTR retries at the same offset while errno equals
  `osErrnoIntr`. The loop has no timeout or retry cap, and a libc that keeps
  returning EINTR retries without bound; the o2write interposer proves the
  partial, EINTR, and zero-progress paths on the baseline libc. Owner later
  driver/API policy if a bound is required.
- **Single-threaded boundary scratch** (carried): both modules use
  `osCopyScratch` and the single shared `osPathScratch`. Concurrent callers
  would race on that buffer; item 6 threads must revisit the boundary
  storage.
- **Closed-handle UB** (carried/documented): fixtures close each real fd
  once; `io_fdloop` writes to in-range closed numeric fd 999 rather than
  reusing a just-closed real fd, and `io_matrix`/`io_equiv`/`io_modes` test
  invalid and out-of-range fds without a second close of a live fd. A caller
  that reuses a numeric fd after close still depends on OS descriptor reuse.
- **`osErrnoIntr` retry path** (carried, now implemented): only `ioWriteGo`
  reads errno and only to compare against `osErrnoIntr`; the `write_eintr`
  fault arm (compare to `0`) fails `io_modes` eintr, and the positive
  interposer reports `WRI eintr 2`. Kernel behavior beyond the interposed libc
  write is not tested.
- **`std/plat/env` does not read errno** (new record): old `std/env` returned
  only `0`, `-1`, `-2`, `-3` sentinels. The new module uses only
  `osPathMax`, `osGetenv`, and `osCopyScratch`; the gate rejects any
  `osLastError`/`osErrno*` mention. Owner remains sentinel-only unless a later
  API changes the contract.
- **`openAppend` missing-path arm clarification** (new o2 finding/deviation):
  the settled contract and old `std/io` use `osOWrOnly | osOCreat | osOAppend`,
  so `openAppend` on a missing path in an existing directory creates the file.
  The `io_matrix` missing-path `-1` arm uses a path whose parent directory is
  missing for both `openRead` and `openAppend`; `io_equiv` compares the old
  and new behavior. The charter bullet phrasing was reconciled this way rather
  than weakening the settled flags.
- **`fd` interposer limits** (carried/documented): `o2fd.so` sees libc
  `open`/`openat`/`close` calls only; it counts successful opens and closes
  and reports `OPEN`, `CLOSE`, `LIVE = OPEN - CLOSE`. It cannot see Talma
  handle bookkeeping apart from those calls or kernel fd-table behavior. The
  positive line is `O2FD OPEN=16 CLOSE=16 LIVE=0`; `close_skip` reports
  `O2FD OPEN=16 CLOSE=0 LIVE=16`.
- **Heap interposer and Valgrind limits** (carried): the heap interposer
  counts libc `malloc`/`free` calls and cannot attribute leaks to fields;
  Valgrind cannot see RC imbalance that nets to zero. Both modules contain no
  Talma RC cells and no heap allocation; `io_matrix` measures `MFL 1 1 0`
  from its one `osMalloc`/`osFree` buffer, and `env_matrix` measures
  `MFL 0 0 0`. Valgrind 3.28.1 reports 0 errors on all five listed fixtures;
  the gate prints an explicit skip when Valgrind is absent.
- **Write-mode interposer limit** (carried): `o2write.so` forces libc `write`
  return shapes (partial one byte, one EINTR then real write, one zero then
  real write) and does not test kernel write behavior. It also reads
  `O2_WMODE` (the gate sets both `LD_PRELOAD` and `O2_WMODE`, not `M4_WMODE`).
- **`Stat` allocation cost** (carried): o2 adds no `Stat` cell or stat wrapper;
  o3 owns `std/plat/stat`.
- **Carried compiler/runtime findings** (`vtFindByTag`, c1 field accessors,
  c1/c2 heap-data drop placement, c3 T18 reuse, F3 data-without-malloc/`ptr`
  drop, `bufPushDec`/F1/F2, `stringCopy`, M9a/M9b, G10, prelude-scan
  conservatism, String-literal Valgrind temporaries, noncharacter/
  normalization, c7 `free` return type and `exit` non-tail shape): the o2
  modules and fixtures add no tagged/data type, no `String` API, no compiler
  cell/drop change, use ASCII static byte buffers, and declare no `extern`
  in the modules. Owners are unchanged from the o1 record.
- **G5 Valgrind host condition and perf record host limit** (carried):
  Valgrind 3.28.1 is present and clean on this host; no perf measurement is
  claimed.
- **`stdlib` platform scope and `__errno_location` portability** (resolved for
  o2): `std/os` owns the errno accessor and target constants; o2 modules call
  only boundary names. Second target is o5.
- **`-I` second-root contract** (settled): the old `-I` and driver contracts
  are unchanged; the settled direct order puts the target root before the
  platform root and old roots, and programs that import `std/plat/*` pass
  that order explicitly. Driver `--target` remains o5/o6.
- **`stat`/`dir`/`fallible` deferrals** (carried): no `std/plat/stat`,
  `std/plat/dir`, or `std/plat/fallible` module is added; those belong to
  o3/o4. No second target, CI matrix, or closure record is added (o5/o6).

---

## 10. Deviations and limits

- The `openAppend` missing-path fixture arm uses a missing parent directory
  path because the settled flags include `osOCreat` and old `std/io` creates a
  missing file in an existing directory; this preserves old/new behavior and
  the settled flag contract.
- `env_matrix.talma` and `env_equiv.talma` share identical check source (same
  sha256) so the equivalence pair exercises the same arms; the old side is a
  `sed` copy with the old import.
- `fdStderr` returns the required descriptor `2`; the gate allows the three
  descriptor constants `0`, `1`, `2` and rejects hardcoded platform/flag/mode
  literals.
- The heap interposer `env_matrix` arm requires `LIVE == 0` and
  `MALLOC == FREE` and records the actual counts; `MALLOC == 0` is expected
  from module work and observed (`MFL 0 0 0`), but the gate does not require a
  specific libc-side count because libc implementation may allocate.
- Safe fault mutations avoid out-of-bounds stores or accepts:
  `path_capacity` rejects `len == 4095` more tightly; `fd_valid` raises the
  upper bound to admit `2147483648`; `write_partial` returns `-1` on a short
  write without an infinite loop; `write_zero` changes the zero-result return
  from `-1` to `0`; `env_capacity` changes `-3` to `-2` without copying past
  `cap`; `env_len_cap` rejects `4095` earlier; `env_name_nul` disables the NUL
  scan; `env_unset` and `env_empty` change only their sentinel returns. Every
  arm is match-nonempty checked with `cmp -s`.
- No compiler, seed, assembler, `std/os`/target file, old stdlib, collection
  module, `talma_c1`-`talma_c7`, `talma_o1`, `talma_build.sh`,
  `docs/TOOL_LANGUAGE_PLAN.md`, `talma_platform/ARC-PROPOSAL.md`, `RESULTS.md`,
  `STATE.md`, benchmark fixture, or Fungal file changed.
- No STOP condition fired: the o1 seed compiled both modules with the settled
  roots and no surface change; inherited assertions beyond the three new-root
  list lines and labels were unchanged; old/new equivalence compiled old sides
  against unchanged old modules; interposers, heap/Valgrind, and write modes
  reached their positive and fault results; every fault arm fired safely; the
  local gate took 115.01s, well below the 15-minute CI timeout.
