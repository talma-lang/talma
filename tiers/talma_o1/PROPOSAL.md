# talma_o1 proposal: platform boundary contract and linux-glibc-x86_64 std/os

As-built record for the first tier of the OS/platform abstraction arc
(`talma_platform/ARC-PROPOSAL.md` §3.1, §3.2, §3.4, §3.5, §3.6, §3.7, §4,
§5). Baseline: `main` at `e72a51bcb5b1200a551ff350a8509136c3e6efb5`, working
tree clean. Parent seed: `talma_c7/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, compiler decision, and library root

`talma_o1` adds the target root
`talma_platform/lib/targets/linux-glibc-x86_64/` with `target-id`,
`std/os.talma`, and `probe/target_abi.c`, plus the `talma_o1` tier directory
with `src/compiler.talma`, `frozen.clif`, `check-step.sh`, `test/` fixtures,
and records. The compiler source and frozen seed are byte-identical copies of
`talma_c7`. No compiler, seed, assembler, `talma_build.sh`, old stdlib,
collection module, prior tier, portable platform module, second target root,
or CI matrix change.

**Compiler decision.** The c7 seed compiles `std/os.talma` with existing
surface: zero-argument `defn` constants, private `bytes` declarations with
4096 and 144 byte payloads, 14 libc `extern` forms, numeric width bridges for
`i32`/`i64` returns, and the inherited `i64`/`ptr` handle bridge used by old
`std/dir`. Falsifier: any required diff to `talma_o1/src/compiler.talma`, any
new prelude name in the standalone module clif, or a standalone compile
failure. None occurred; O1a and O1d measure the standalone compile and
identity.

**Library root and `-I` decision.** The new target root sits under
`talma_platform/lib/targets/linux-glibc-x86_64/`. The old roots
`talma_stdlib/lib/std/` and `talma_collections/lib/std/` keep their eight and
ten files and hashes. The old direct-compiler contract
`-I talma_collections/lib -I talma_stdlib/lib` and the driver contract
`talma_build.sh <root> -I talma_collections/lib` are unchanged. Programs that
import `std/os` pass `-I talma_platform/lib/targets/linux-glibc-x86_64`
(before the old roots for the direct compiler). The driver `--target` option,
portable `talma_platform/lib/std/plat/` modules, and the second target are o2
through o6 work.

**Scope as built.** Created `target-id`, `std/os.talma`, `probe/target_abi.c`,
`talma_o1/` (`src/compiler.talma`, `frozen.clif`, `check-step.sh`, `test/`,
this file, `FREEZE_READINESS.md`), and updated `.github/workflows/ci.yml`,
`docs/PERFORMANCE_DISCIPLINE.md`, `README.md`, and `BENCHMARKS.md`. Out of
scope and unchanged: old roots, prior tiers, `talma_build.sh`, assembler,
`docs/TOOL_LANGUAGE_PLAN.md`, `talma_platform/ARC-PROPOSAL.md`,
`docs/AUDITOR_HANDOVER.md`, `RESULTS.md`, `STATE.md`, benchmark fixtures, and
Fungal files.

---

## 2. Baseline

Measured on clean `main` at `e72a51b` before changes:

- `git rev-parse HEAD` = `e72a51bcb5b1200a551ff350a8509136c3e6efb5`;
  `git status --short` was empty; `talma_o1/` and `talma_platform/lib/` were
  absent; `talma_platform/ARC-PROPOSAL.md` was committed in `3be1973`.
- `talma_c7/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_c7/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Old stdlib hashes measured: `args.talma` `fb625fb9...`, `bytes.talma`
  `23240caa...`, `dir.talma` `0a4ff380...`, `env.talma` `3712355a...`,
  `io.talma` `fff1138a...`, `path.talma` `8a242a37...`, `stat.talma`
  `8d5f4d14...`, `sys.talma` `1f231c90...`.
- Collection hashes measured: `array.talma` `9c1d140d...`, `buffer.talma`
  `6957ae3f...`, `compare.talma` `98647fbc...`, `error.talma` `195f8cae...`,
  `fallible.talma` `52addbe1...`, `map.talma` `e811ea2c...`, `option.talma`
  `69e38f58...`, `result.talma` `35dd3b44...`, `set.talma` `d55677f5...`,
  `sort.talma` `f6f0f826...`.
- Host: `Linux 7.3.8-378.current x86_64`; `ldd (Solus) 2.44`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1`; `python3 3.14.11`;
  `valgrind-3.28.1`. A temporary C header probe compiled with host `cc`
  printed the descriptor values in §3.2 and `host=linux-glibc-x86_64`.

---

## 3. Module contract

### 3.1 Export, imports, externs, bytes, and helpers

`talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma` has exactly one
export form with the settled 72 names in this order:

```
(export osWordSize osPointerSize osPointerAlign osLongSize osLongAlign osIntSize osIntAlign osSizeTSize osSsizeTSize osOffTSize osOffTAlign osInoTSize osDevTSize osModeTSize osModeTAlign osTimeTSize osTimeTAlign osEndianLittle osPathMax osNameMax osPipeBuf osPageSize osErrnoIntr osErrnoNoEnt osErrnoBadFd osErrnoAcces osErrnoEio osLastError osErrnoClear osORdOnly osOWrOnly osORdWr osOCreat osOTrunc osOAppend osMode0644 osSIfmt osSIfdir osSIfreg osSIfsym osDtUnknown osDtDir osDtReg osDtLnk osStatSize osStatOffDev osStatOffIno osStatOffMode osStatOffSize osStatOffBlksize osStatOffBlocks osDirentSize osDirentOffType osDirentOffName osRead osWrite osOpen osClose osGetenv osMalloc osFree osMemcpy osCopyScratch osStatCall osStatReadSize osStatReadMode osStatReadBlocks osOpendir osReaddir osDirentType osDirentName osClosedir)
```

It has zero `use` forms, zero `data` forms, zero `Option`/`Result`/`Error`
type mentions, zero `loadPtr`/`storePtr` forms, and no `exit` or `memcmp`
extern. It has exactly 14 externs with these signatures:

```
(extern "malloc" ((size i64)) ptr)
(extern "free" ((p ptr)) ptr)
(extern "memcpy" ((dst ptr) (src ptr) (n i64)) ptr)
(extern "read" ((fd i32) (buf ptr) (n i64)) i64)
(extern "write" ((fd i32) (buf ptr) (n i64)) i64)
(extern "open" ((path ptr) (flags i32) (mode i32)) i32)
(extern "close" ((fd i32)) i32)
(extern "getenv" ((name ptr)) ptr)
(extern "stat" ((path ptr) (buf ptr)) i32)
(extern "lstat" ((path ptr) (buf ptr)) i32)
(extern "opendir" ((path ptr)) ptr)
(extern "readdir" ((d ptr)) ptr)
(extern "closedir" ((d ptr)) i32)
(extern "__errno_location" () ptr)
```

It has exactly two private `bytes` declarations, neither exported:
`osPathScratch` with a 4096-byte payload (`osPathMax`) and `osStatScratch`
with a 144-byte payload (`osStatSize`). The exact `defn` set is the 72
exports plus the one private copy helper `osCopyGo` (73 functions). The `ptr`
type name appears only in extern forms and `defn` signature lines of the
settled wrappers and `osCopyGo`.

### 3.2 Descriptor constants

Each constant is a zero-argument `(defn osName () i64 N)` form and equals the
measured `linux-glibc-x86_64` header value. The 52 enumerated constants are:

| group | constants and values |
|---|---|
| widths and alignment | `osWordSize` 64, `osPointerSize` 8, `osPointerAlign` 8, `osLongSize` 8, `osLongAlign` 8, `osIntSize` 4, `osIntAlign` 4, `osSizeTSize` 8, `osSsizeTSize` 8, `osOffTSize` 8, `osOffTAlign` 8, `osInoTSize` 8, `osDevTSize` 8, `osModeTSize` 4, `osModeTAlign` 4, `osTimeTSize` 8, `osTimeTAlign` 8, `osEndianLittle` 1 |
| limits | `osPathMax` 4096, `osNameMax` 255, `osPipeBuf` 4096, `osPageSize` 4096 |
| errno | `osErrnoIntr` 4, `osErrnoNoEnt` 2, `osErrnoBadFd` 9, `osErrnoAcces` 13, `osErrnoEio` 5 |
| open and mode | `osORdOnly` 0, `osOWrOnly` 1, `osORdWr` 2, `osOCreat` 64, `osOTrunc` 512, `osOAppend` 1024, `osMode0644` 420 |
| file and dirent types | `osSIfmt` 61440, `osSIfdir` 16384, `osSIfreg` 32768, `osSIfsym` 40960, `osDtUnknown` 0, `osDtDir` 4, `osDtReg` 8, `osDtLnk` 10 |
| `struct stat` layout | `osStatSize` 144, `osStatOffDev` 0, `osStatOffIno` 8, `osStatOffMode` 24, `osStatOffSize` 48, `osStatOffBlksize` 56, `osStatOffBlocks` 64 |
| `struct dirent` layout | `osDirentSize` 280, `osDirentOffType` 18, `osDirentOffName` 19 |

**Count note.** The charter says "54 constants" in the C-probe and gate
sections, but its enumerated descriptor-constant bullets list 52 names. The
54-name errno-inclusive descriptor export group adds `osLastError` and
`osErrnoClear`, which are functions with no C header constant value. The C
probe and Talma probe emit and compare all 52 enumerated constant keys; the
two accessors are exercised by `os_boundary` and are not compared to C
headers. This is recorded as a deviation, not a silent adjustment.

### 3.3 Boundary wrappers

The module defines these 20 wrapper/accessor functions with settled
signatures and semantics:

| name | signature | body and semantics |
|---|---|---|
| `osLastError` | `() i64` | `(loadI32 (__errno_location))`, identical to old `std/sys.lastError` |
| `osErrnoClear` | `() i64` | stores `0` to the errno location and returns `0` |
| `osRead` | `((fd i64) (buf ptr) (n i64)) i64` | libc `read(fd, buf, n)` result widened to `i64` |
| `osWrite` | `((fd i64) (buf ptr) (n i64)) i64` | libc `write(fd, buf, n)` result as `i64` |
| `osOpen` | `((path ptr) (flags i64) (mode i64)) i64` | narrows flags/mode to `i32`, 3-argument `open`, widens result to `i64` |
| `osClose` | `((fd i64)) i64` | narrows fd to `i32`, `close`, widens result to `i64` |
| `osGetenv` | `((name ptr)) ptr` | libc `getenv(name)` pointer unchanged (`0` when unset) |
| `osMalloc` | `((size i64)) ptr` | libc `malloc(size)` pointer |
| `osFree` | `((p ptr)) ptr` | libc `free(p)`; declared with `ptr` return, not `noreturn` |
| `osMemcpy` | `((dst ptr) (src ptr) (n i64)) ptr` | libc `memcpy(dst, src, n)` pointer |
| `osCopyScratch` | `((src ptr) (len i64)) ptr` | returns `0` if `len < 0`, `src == 0`, or `len >= osPathMax`; else copies `len` bytes with an 8-bit masked loop into `osPathScratch`, stores NUL at offset `len`, returns the scratch pointer; `len == 0` with non-null `src` returns nonzero with NUL at 0; `len == 4095` is accepted; `len == 4096` returns `0` |
| `osStatCall` | `((path ptr) (follow i64)) ptr` | `follow == 1` calls `stat`, otherwise `lstat`, into `osStatScratch`; returns `0` on libc failure, else the scratch pointer |
| `osStatReadSize` | `((p ptr)) i64` | `(loadI64 (iadd p osStatOffSize))` |
| `osStatReadMode` | `((p ptr)) i64` | `(iand (loadI32 (iadd p osStatOffMode)) 4294967295)` |
| `osStatReadBlocks` | `((p ptr)) i64` | `(loadI64 (iadd p osStatOffBlocks))` |
| `osOpendir` | `((path ptr)) i64` | libc `opendir` pointer as positive `i64` through the inherited bridge, `0` when null |
| `osReaddir` | `((d i64)) ptr` | libc `readdir(d)` through the inherited `i64` handle bridge, `0` at end or error |
| `osDirentType` | `((e ptr)) i64` | `(iand (loadI8 (iadd e osDirentOffType)) 255)` |
| `osDirentName` | `((e ptr)) ptr` | `(iadd e osDirentOffName)` |
| `osClosedir` | `((d i64)) i64` | libc `closedir(d)` through the bridge, result widened to `i64` |

No other data type, scratch accessor, or state exists beyond the two static
scratch bytes, and the scratch is single-threaded.

### 3.4 `target-id`

`talma_platform/lib/targets/linux-glibc-x86_64/target-id` is 19 bytes,
sha256 `b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5`,
containing exactly `linux-glibc-x86_64` followed by one newline:
`6c 69 6e 75 78 2d 67 6c 69 62 63 2d 78 38 36 5f 36 34 0a`.

### 3.5 C header probe `probe/target_abi.c`

The probe compiles with host `cc`. On the supported host it includes
`<sys/types.h>`, `<sys/stat.h>`, `<dirent.h>`, `<limits.h>`, `<fcntl.h>`,
`<errno.h>`, `<unistd.h>`, and `<time.h>`, and prints one `key=value` line for
each of the 52 constant keys derived from `sizeof`, `_Alignof`, `offsetof`,
header constants, and a one-byte endianness test, then prints
`host=linux-glibc-x86_64`. `osPageSize` is the one value obtained at probe
run time through `sysconf(_SC_PAGESIZE)` because no portable compile-time
page-size macro exists; the arc proposal §3.4 notes the runner-kernel
dependence for the page size. The probe does not hardcode expected x86_64
values as output. Marker checks on `__linux__`, `__GLIBC__`, and `__x86_64__`
before the supported branch print `UNSUPPORTED_HOST target=linux-glibc-x86_64
markers: ...` and exit nonzero on any other combination. The gate keeps no
separate expected table beyond the C header output and the `std/os` constants.

### 3.6 Talma descriptor probe and `os_boundary` fixtures

`talma_o1/test/os_abi_probe.talma` imports `std/os`, declares only
`(extern "exit" ((code i32)) noreturn)` for the injected formatting prelude,
and prints `target=linux-glibc-x86_64` plus one `key=value` line for each of
the 52 constants by calling the corresponding `std/os` export through
`formatInt` and `osWrite`. It uses `-I talma_platform/lib/targets/linux-glibc-x86_64`
only. Its emitted clif contains the imported `%D$$std_2fos$$...` symbols for
the 52 constants and `osWrite`, and the base, UTF-8, and formatting prelude
set recorded in `FREEZE_READINESS.md`. `talma_o1/test/os_boundary.talma`
exercises all 20 wrappers: `osMalloc`/`osMemcpy`/`osFree`; `osCopyScratch`
valid and invalid lengths and source; `osOpen`/`osWrite`/`osRead`/`osClose`
create/read/EOF/missing-path/errno clear; `osGetenv` unset and set names;
`osStatCall`/`osStatReadSize`/`osStatReadMode`/`osStatReadBlocks` follow and
no-follow; and `osOpendir`/`osReaddir`/`osDirentType`/`osDirentName`/
`osClosedir` over `.`, `..`, a known file, and a known directory without
assuming entry order. It closes every opened fd and directory handle and
exits 0 only when every check passes. `use_os.talma` is the minimal
before-failing fixture.

---

## 4. Derived complexity and allocation record

All entries are derived from the wrapper bodies and ABI layout; none is a
timing claim.

| item | derived complexity and allocation | falsifier |
|---|---|---|
| 52 descriptor constants, `osLastError`, `osErrnoClear` | O(1), no allocation | emitted cell or heap call appears |
| `osRead`, `osWrite`, `osOpen`, `osClose`, `osGetenv`, `osStatCall`, `osOpendir`, `osReaddir`, `osDirentType`, `osDirentName`, `osClosedir` | O(1) plus one libc call; no heap allocation by the wrapper | wrapper allocates or loops beyond one call |
| `osStatReadSize`, `osStatReadMode`, `osStatReadBlocks` | O(1) loads at one constant offset | load loop or heap use appears |
| `osCopyScratch` | O(len) bounded by 4095 with no heap; 8-bit masked copy into static `osPathScratch`; single-threaded shared scratch | copy cost grows faster than O(len), heap allocation appears, or two concurrent callers share scratch safely |
| `osMalloc`, `osFree`, `osMemcpy` | direct libc binding; allocation is the caller's `size` argument | wrapper adds a second allocation or copy |
| `osStatCall` and `osCopyScratch` scratch | static `osStatScratch` 144 bytes and `osPathScratch` 4096 bytes, single-threaded | scratch size differs from `osStatSize`/`osPathMax`, or state persists across calls besides scratch contents |
| `os_boundary` fixture | no Talma data cells; two `osMalloc` buffers freed by `osFree`; no `data`/`Option`/`Result`/`Error` type declarations; static byte literals and fixed loops | interposer `LIVE != 0`, `MALLOC != FREE`, or a Talma cell allocation appears |

The measured heap interposer line for `os_boundary` is `MFL 3 3 0` (three
malloc/libc calls balanced; two are the fixture `osMalloc` buffers and one
is libc-side). The measured fd/dir interposer line is `FDIR OPEN=2 CLOSE=2
OLIVE=0 DIR=1 DCLOSE=1 DLIVE=0`, matching two successful `osOpen` calls (one
create, one read), two `osClose` calls (the missing-path open fails and is
not counted as opened), one `osOpendir`, and one `osClosedir`.

---

## 5. ABI probe design, compare step, and instrument limits

The compare step is a Python 3 script embedded in `talma_o1/check-step.sh`
as `$SCRATCH/o1_compare.py` and invoked with the C output path, the Talma
output path, the `target-id` path, and the 52-key list. It validates the
target-id as exactly three lowercase `[a-z0-9_]+` components separated by
hyphens after stripping one trailing newline. On a malformed id it prints
`TARGET-ID INVALID rejected=<id>` and exits 2. On a valid id it parses both
`key=value` maps, requires the C `host` line and Talma `target` line to equal
the target id, checks unknown/duplicate keys, requires all 52 keys on both
sides, parses integer values, and compares each key. The C map is `actual`
and the Talma `std/os` map is `expected`. Success prints exactly
`ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64` and exits 0.
Any mismatch, missing key, duplicate key, parse failure, or host/target
disagreement prints exactly one line

```
ABI MISMATCH target=<id> host=<host-id> field=<name> actual=<c-value> expected=<talma-value>
```

and exits nonzero. A missing key uses `field=<key>_missing` and
`actual=missing` or `expected=missing`; a host disagreement uses
`field=host` with `actual=<host-id> expected=<target-id>`. There is no
default or fallback target or host.

**Instrument limits.** The ABI probe reads compile-time C headers and
constant expressions plus the `sysconf(_SC_PAGESIZE)` value; it does not
exercise libc function behavior, syscall return values, or kernel behavior.
It cannot see portable module behavior (none exist at o1), the second target
layout or runner (o5/o6), compiler/assembler/driver target selection (o5),
or dependency/protocol correctness of higher modules. A missing header,
compile failure, or nonzero probe run is a probe failure, not a match.

---

## 6. Gate plan and as-built fixtures

`talma_o1/check-step.sh` copies `talma_c7/check-step.sh` with only the
top-level `SRC` and `PARENT_FROZEN` paths, header echo, steps (1)-(8) tier
labels, and the (5) info strings adapted to o1/c7, then appends the O1a-O1d
block before the final size line. All inherited c1-c7 assertions, 13
collection-list strings, two old-list strings, hash lists, policy blocks,
ABI probes, model-corpus call, and paths are unchanged; no inherited list
extension was needed because no file was added to either pinned root. The
script is mode 755 and `bash -n` clean. The diff has three hunks: the two
label hunks and the appended O1 block.

Fixtures under `talma_o1/test/`:

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/use_os.talma` | 4 | 104 | `47ff1649c5f27da9e2ca688ea13d3176e4693b2c65cd89ff45a3d1755bd93d52` |
| `test/os_abi_probe.talma` | 201 | 14372 | `9efbbd79e64ff923df95bcae3d6c178c3cfa5867b58b3dbaeb71606474e9fc3e` |
| `test/os_boundary.talma` | 184 | 9915 | `0c9957c0b8d6defd9fb8ea657601899873a9c8cb4c2238716a817aef51791fc3` |

Gate arms:

- **O1a:** exact new-root file set and `target-id` bytes; old-root file sets
  and hashes rechecked; `std/os` contract (one exact 72-name export, zero
  `use`/`data`/type mentions, exact 14 externs, two private scratch bytes
  with payload lengths 4096/144, exact 73-defn set, 20 wrapper signatures,
  52 literal constant values, no `loadPtr`/`storePtr`, `ptr` confined to
  extern/defn signatures); standalone compile with exact base prelude and all
  72 export symbols plus `osCopyGo`; fixture compiles/runs and imported
  `%D$$std_2fos$$...` symbols; before-failing `use_os` under old roots and an
  empty root with `module not found` naming `std/os`.
- **O1b:** C probe compile/run; Talma probe compile/run; positive compare
  requiring `ABI MATCH`; `abi_talma_const` scratch `osStatOffMode` 24 to 25;
  `abi_c_override` scratch C `osPathMax` printed as 4095; `abi_host_mismatch`
  with `linux-glibc-aarch64` target id against the x86_64 host; malformed
  target-id arms `Linux/glibc/x86_64` and `linux-glibc`; missing-module root
  arms with a scratch root lacking `std/os.talma` and with
  `-I talma_platform/lib` alone. The o5 note records that compiler,
  assembler, and driver CLI `--target` failure arms are out of o1 scope.
- **O1c:** normal `os_boundary` run under scratch cwd and
  `env -u O1UNSET O1VAL=v`; heap interposer (`MALLOC == FREE`, `LIVE == 0`,
  `MALLOC > 0`); Valgrind memcheck clean or explicit skip; fd/dir interposer
  (`OLIVE == 0`, `DLIVE == 0`, positive counts, exact `DIR == 1`,
  `DCLOSE == 1`); eight boundary fire-on-fault arms (`copy_negative`,
  `copy_cap`, `copy_scratch`, `errno_clear`, `errno_read`,
  `stat_size_offset`, `stat_mode_mask`, `dirent_type`) plus three interposer
  fire-on-fault arms (`free_skip` `LIVE > 0`, `close_skip` `OLIVE > 0`,
  `closedir_skip` `DLIVE > 0`), each with match-nonempty `sed` and `cmp -s`
  no-op rejection; instrument-limits info line.
- **O1d:** `cmp -s` o1/c7 source and seed identity; gate (5) and (8) fixed
  points; seed equals converged `clif_B`; seed size 1104842 and sha256
  `390b27a0...`; source sha256 `f0b7c6ac...`; zero prelude in own clif; no
  top-level `use`/`export` in source; self-reproduction equals frozen seed;
  old-root hashes and module lists rechecked; new-root file set and hashes
  checked.

---

## 7. Measurement statement

`talma_o1` makes no performance claim. No runtime timing benchmark is required
or recorded. The compiler source, seed, old stdlib source, collection modules,
existing cell shapes, and existing five workloads are unchanged, so the
existing five workloads and the strings benchmarks are not affected and were
not rerun; their numbers in `BENCHMARKS.md` are unchanged. No `RESULTS.md` is
added. Derived complexity, allocation, ABI, interposer, and Valgrind evidence
are recorded in `talma_o1/FREEZE_READINESS.md`. `BENCHMARKS.md` changes only
the current-gate sentence and adds the o1 no-performance-claim note.

---

## 8. Findings disposition

- **`vtFindByTag` cross-type tag collision** (carried, open): `std/os` adds
  no tagged or data type; fixtures add no tagged type. Owner
  compiler/monomorphization tag lookup; no compiler change in o1.
- **c1 generic field-accessor direct surface calls** (carried, open): o1 adds
  no data type and no field accessor. Owner compiler/monomorphization.
- **c1/c2 heap-data helper parameter and drop-placement behavior** (carried,
  open): fixtures declare no data cell; `os_boundary` allocates and frees two
  raw `osMalloc` buffers and reports `MALLOC == FREE`, `LIVE == 0`. Owner
  compiler/RC ownership tier.
- **c3 T18 reuse non-fire** (carried, open): no T18 reuse claim in o1. Owner
  compiler/reuse tier.
- **F3 data-without-malloc latent crash and `ptr` field drop rule**
  (carried): `std/os` declares no data form; it declares the `malloc` extern,
  so later data modules that import `std/os` deduplicate it. No data type or
  `ptr` field is added in o1. Owner compiler/F3 tier.
- **`bufPushDec` i64-min literal defect / F1 lexer / F2 UTF-8-only transport**
  (carried): fixtures use ASCII literals and runtime byte stores; no lexer or
  literal-lowering change. Owner next lexer/literal tier.
- **`stringCopy` API reconciliation** (carried): o1 adds no `String` copy API
  and no `String` type in the boundary. Owner boundary/API later tier.
- **M9a/M9b poison** (carried): no runtime prelude or poison change; raw libc
  backing stores remain outside Talma poison. Owner runtime/perf tier.
- **G10 fault algebra** (carried): no compiler cell/type/drop change;
  inherited G10/V9 fixtures remain green. Owner RC/fault-test tier.
- **prelude-scan conservatism** (carried): no new compiler prelude name or
  builtin; `std/os` standalone uses base prelude only; `os_abi_probe` uses the
  existing `formatInt` builtin and records its injected UTF-8/format/view
  prelude set. Owner compiler/surface tier.
- **String-literal Valgrind temporaries** (carried fixture discipline):
  `os_boundary` uses static byte literals and raw buffers, not `String`
  literals; Valgrind reports 0 errors and no definite leak.
- **noncharacter/normalization/collation policy** (carried): o1 adds no text
  decoding or normalization; paths and names are byte strings.
- **`Stat` allocation cost** (carried/documented): o1 adds no `Stat` data cell;
  `osStatCall` uses the static 144-byte scratch and accessors. Owner o3 and
  phase-2 `bdu`/item 6.
- **single-threaded static scratch (item 6)** (carried): `osPathScratch` and
  `osStatScratch` are shared per process; item 6 threads must revisit them.
- **closed-handle UB** (carried/documented): `os_boundary` closes every opened
  fd and dir handle and does not double-close; missing open represents the
  error path. Owner item 6/API later.
- **`envGet` pointer lifetime** (carried/documented): `osGetenv` returns the
  libc-owned pointer unchanged; the fixture checks the first byte immediately
  and does not copy or retain it. Owner o2 env layer/API later.
- **`writeAll` zero-progress limit** (carried/documented): not added in o1;
  `osWrite` is the raw libc binding. Owner o2 portable I/O layer.
- **c7 `free` extern return type** (carried): `std/os` binds
  `(extern "free" ((p ptr)) ptr)`; no `noreturn` binding. Owner compiler
  extern specialization or docs.
- **c7 `exit` in non-tail if value with `i32` first parameter** (carried):
  fixtures use `i32`-code helpers whose first parameters are `i64` or absent
  and avoid the non-tail `i32`-first-param shape; no compiler change. Owner
  compiler/emitter or verifier lowering tier.
- **G5 Valgrind host condition; perf record host limit** (carried): Valgrind
  3.28.1 is present on this host and reports clean; the gate prints an explicit
  skip when absent; no perf measurement is claimed. Owner CI/host and phase-2
  measurement.
- **stdlib ARC §10 platform scope beyond 64-bit Linux/glibc and
  `__errno_location` portability** (resolved in design; o1 boundary part):
  `std/os` owns the glibc `__errno_location` binding and all target facts;
  the second target is o5. Owner o1 boundary/o5 second target.
- **`-I` second-root contract** (settled): old `-I` contract and default
  roots are unchanged; the new target root is explicit; driver `--target` and
  default-root reconciliation are o5/o6. Owner o5/o6 driver tier.
- **new finding: inherited m6/m7 ABI probes pin x86_64 and do not name
  host/target** (baseline): addressed for the new layer by the o1 probe
  naming target/host/field/actual/expected; inherited probes are unchanged.
  Owner platform tiers o1/o3/o5/o6.
- **new finding: compiler CLI has no target option, assembler uses host ISA
  only, `.clif` has no target marker** (baseline): deferred to o5 target
  selection (`--target` compiler marker, assembler target lookup, driver
  host-equals-target check); o1 records the note and performs no CLI target
  selection arm.
- **new finding: baseline host lacks aarch64/musl cross/emulation toolchain**
  (measured baseline): no cross or emulated execution is claimed; second
  target execution is deferred to o5/o6.
- **new finding: old OS modules duplicate platform facts across five files**
  (baseline): new layer consolidates them in one `std/os` boundary; old
  modules remain frozen with the arc proposal's reconciliation trigger.
- **new o1 finding: charter count says 54 descriptor constants while the
  enumerated list has 52**: the C and Talma probes emit and compare all 52
  enumerated constant keys; `osLastError` and `osErrnoClear` are functions
  exercised by `os_boundary`, not header constants. Recorded as a deviation.
- **new o1 deviation: `osPageSize` from `sysconf(_SC_PAGESIZE)`**: the other
  51 constant keys are compile-time header expressions; the probe reads the
  page size at run time and records the instrument limit.
- **new o1 deviation: safe fault mutations**: `copy_negative` mutates the
  negative-length branch result to a nonzero scratch pointer instead of
  weakening the guard to accept `len = -1`, which would store before the
  static scratch; `copy_cap` changes the accepted bound to reject `len = 4095`
  instead of accepting `len = 4096`, which would store out of bounds. Both
  match-nonempty arms fire without unsafe stores.
- **new o1 extension: `free_skip` heap interposer arm** added alongside the
  named arms to show the heap interposer sees an unbalanced `osFree` as
  `LIVE=2`.
- **No STOP condition fired**: the C header probe agreed with every
  enumerated descriptor value, the c7 seed compiled `std/os` without compiler
  changes, the ABI probe and fail-closed arms needed no driver or second
  expected table, inherited assertions outside the label hunks were unchanged,
  old-root hashes matched, `LIVE == 0`/Valgrind clean/`OLIVE == 0`/`DLIVE == 0`
  were reached, every fault arm fired with match-nonempty `sed`, and the local
  gate took 105.96s, well below the 15-minute CI timeout.

---

## 9. Deviations and tracked items

- Only `SRC`, `PARENT_FROZEN`, header echo, steps (1)-(8) labels, and the (5)
  info strings differ from `talma_c7/check-step.sh` before the appended O1
  block; no inherited assertion or list string changed.
- The 52-versus-54 constant count discrepancy above.
- The safe `copy_negative`/`copy_cap` mutations above and the added
  `free_skip` arm above.
- Compiler/assembler/driver CLI `--target` failure arms (unknown id,
  host != target, flag/directive mismatch before codegen or link) are o5
  deliverables and out of o1 scope per `talma_platform/ARC-PROPOSAL.md` §3.3
  and §3.7.
- No compiler source, seed, assembler, `talma_build.sh`, old stdlib,
  collection module, prior tier, portable platform module, second target root,
  CI matrix, closure record, `RESULTS.md`, benchmark fixture, or Fungal file
  changed.
