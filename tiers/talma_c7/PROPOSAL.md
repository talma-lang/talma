# talma_c7 proposal: error-channel wrappers (`std/fallible`)

As-built record for the seventh tier of the phase 1 item 3 arc
(`talma_collections/ARC-PROPOSAL.md` §2.3, §2.6, §3.6, §3.7, §4, §5.1
`talma_c7` row, §5.2, §6, §7, §8; `docs/TOOL_LANGUAGE_PLAN.md` phase 1 item 3;
`docs/PERFORMANCE_DISCIPLINE.md`). Baseline: `main` at
`64fc38fe6a05f271c75dc98259c851139ac572ed`, working tree clean. Parent seed:
`talma_c6/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, compiler decision, and library root

`talma_c7` adds the library module `talma_collections/lib/std/fallible.talma`
with 21 `Result`/`Option` wrappers over the unchanged old `std/*` sentinel and
status functions, and closes phase 1 item 3 with
`talma_collections/ARC-CLOSURE.md` in the same PR. The compiler source and
frozen seed are byte-identical copies of `talma_c6`. No compiler type, builtin,
parser form, prelude name, cell shape, drop rule, loader rule, old stdlib
module, `talma_build.sh`, prior tier, `ARC-PROPOSAL.md`, benchmark, or Fungal
file is changed.

**Compiler decision.** The c6 seed already compiles and runs ordinary generic
`Option`/`Result`/`Error` data, nested type arguments such as
`(Result (Option ptr) Error)` and `(Result (Option i64) Error)`, cross-module
export units, and `Result Stat Error` with the imported `Stat` data type.
`fallible.talma` uses only that existing surface: 21 concrete non-generic
functions, explicit type arguments on `ok`/`err`/`some`/`none` constructors,
`match` on the old `Stat` value, and private `fdInRange`/`hasNul` helpers (with
`hasNulGo` as the tail recursion inside `hasNul`). Falsifier: any required
diff to `talma_c7/src/compiler.talma`, any new prelude function name, or an
emitted `.clif` difference between the c6 parent seed and the c7 child on the
same source. None was observed; C7a and C7d measure the standalone compile and
source/seed identity.

**Scope as built.** Create `talma_collections/lib/std/fallible.talma`;
`talma_c7/src/compiler.talma` and `talma_c7/frozen.clif` as byte-identical
copies of c6; `talma_c7/PROPOSAL.md`, `talma_c7/FREEZE_READINESS.md`,
`talma_c7/check-step.sh`, and `talma_c7/test/` fixtures; create
`talma_collections/ARC-CLOSURE.md`; update `.github/workflows/ci.yml`,
`docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md` item 3
progress line, `README.md`, and `BENCHMARKS.md`. Compiler changes, old stdlib
changes, prior collection modules, `talma_c1` through `talma_c6`,
`talma_build.sh`, `talma_collections/ARC-PROPOSAL.md`, `RESULTS.md`, benchmark
fixtures, and timing claims are out of scope.

**Library root decision.** The module lives only under
`talma_collections/lib/std/`. The old root `talma_stdlib/lib/std/` keeps its
eight baseline files and hashes. Direct fixtures pass both roots:
`-I talma_collections/lib -I talma_stdlib/lib`. The unchanged driver contract
is `talma_build.sh <root> -I talma_collections/lib`, because the driver
appends `talma_stdlib/lib` after user roots.

**Tag-collision carry derivation.** The open c6 finding is that
`matchScrutineeMaybeImmediate` resolves the first match case's numeric tag
through `vtFindByTag`, which returns the first variant entry with that tag
across all instantiated types. `std/fallible` declares no new tagged type. It
constructs and returns only `Option`, `Result`, and `Error` from c1, which are
nonrecursive, so `typeHasImmediateVariant` stays 0 for their variant entries
and the bare tag read remains correct for them. Every c7 fixture defines its
concrete `Option`/`Result`/`Error` match helpers at root before the wrapper
calls (the c6 fixture shape), and no fixture instantiates a new recursive or
immediate-carrying tagged type. The `mapBootstrapEmpty` and `setBootstrapEmpty`
anchors in `map.talma` and `set.talma` remain unchanged and order Map/Set tag
entries before root-instantiated `Option` entries. Falsifier: a c7 fixture that
instantiates a new recursive or immediate-carrying tagged type without a
collision arm, or a c7 match whose value is mis-lowered; neither occurs. The
finding stays open with owner compiler/monomorphization tag lookup.

---

## 2. Baseline

Baseline confirmed on clean `main` at
`64fc38fe6a05f271c75dc98259c851139ac572ed` before changes:

- `talma_c6/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_c6/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to the earlier item-3 seeds.
- `talma_collections/lib/std/` contains exactly nine modules: `array.talma`,
  `buffer.talma`, `compare.talma`, `error.talma`, `map.talma`, `option.talma`,
  `result.talma`, `set.talma`, and `sort.talma`; `talma_c7/` and
  `fallible.talma` do not exist.
- `talma_stdlib/lib/std/` contains exactly `args.talma`, `bytes.talma`,
  `dir.talma`, `env.talma`, `io.talma`, `path.talma`, `stat.talma`, and
  `sys.talma` with the hashes in `talma_collections/ARC-PROPOSAL.md` §2.1.
- Current correctness gate: `bash talma_c6/check-step.sh`; CI builds the
  0.137.1 assembler under Rust 1.99.1, runs `bash assembler/check-step.sh`,
  then runs the current tier gate.

Measured new module hash after implementation: `fallible.talma`, 265 lines,
10159 bytes, sha256
`52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b`.

---

## 3. Module contract, precheck order, and errno mapping

### 3.1 `std/fallible` surface

`talma_collections/lib/std/fallible.talma` has one export form with exactly
these 21 names in this order:

```
(export argCountR argIntoR stringToBytesR readOnceR writeAllR openReadR openCreateR openAppendR closeFdR envGetR envGetIntoR pathJoinR pathNormalizeR pathBaseR pathDirR pathToCStringR statPathR lstatPathR dirOpenR dirNextIntoR dirCloseR)
```

It has exactly 11 imports in this order: `std/option`, `std/result`,
`std/error`, `std/args`, `std/bytes`, `std/io`, `std/env`, `std/path`,
`std/stat`, `std/dir`, `std/sys`. It has zero `extern`, zero `data`, and zero
`bytes` forms. The imported data modules carry the required `malloc` extern;
the loader deduplicates the identical externs. Byte prechecks use the built-in
`loadI8` on caller pointers, and the module calls no libc function directly.
The only private functions are `fdInRange` (the `io.talma:12-13` range
`0 <= fd <= 2147483647`), `hasNul` (a scan over `(p, n)` bytes), and its
recursive worker `hasNulGo`. `Option`, `Result`, `Error`, and the helpers are
not exported; consumers pattern-match by importing `std/result`, `std/option`,
and `std/error` themselves. The module has no `storeI`, `memcpy`, `malloc`,
`free`, or raw backing surface; it adds no tagged type and no state across
calls.

### 3.2 Wrapper signatures and mappings

Each wrapper takes the exact parameter list and order of its old export, calls
the old export unchanged, and returns the settled type. The arc proposal §3.6
table is authoritative; the measured fixtures check every row.

| wrapper | parameters | return type | sentinel/status mapping |
|---|---|---|---|
| `argCountR` | `(argc i64)` | `(Result i64 Error)` | `-2` -> `Err InvalidArgument`; else `Ok argc`; no precheck |
| `argIntoR` | `(argc i64) (argv ptr) (index i64) (out ptr) (cap i64)` | `(Result i64 Error)` | `-1` -> `Err OutOfRange`; `-2` -> `Err InvalidArgument`; `-3` -> `Err InsufficientCapacity`; else `Ok len`; no precheck |
| `stringToBytesR` | `(s String) (out ptr) (cap i64)` | `(Result i64 Error)` | `-1` -> `Err InvalidArgument`; `-2` -> `Err InsufficientCapacity`; else `Ok n`; no precheck |
| `readOnceR` | `(fd i64) (buf ptr) (cap i64)` | `(Result i64 Error)` | precheck fd -> `Err InvalidHandle`; precheck cap/buf -> `Err InvalidArgument`; old `-1` -> `Err (IoError lastError)`; `0` -> `Ok 0`; positive -> `Ok n` |
| `writeAllR` | `(fd i64) (buf ptr) (n i64)` | `(Result i64 Error)` | precheck fd -> `Err InvalidHandle`; precheck n/buf -> `Err InvalidArgument`; old `0` -> `Ok 0`; `-1` -> `Err (IoError lastError)` |
| `openReadR`, `openCreateR`, `openAppendR` | `(path ptr) (len i64)` | `(Result i64 Error)` | precheck path/len -> `Err InvalidArgument`; NUL scan -> `Err EmbeddedNul`; `len > 4095` -> `Err InsufficientCapacity`; old `-1` -> `Err (IoError lastError)`; success -> `Ok fd` |
| `closeFdR` | `(fd i64)` | `(Result i64 Error)` | precheck fd -> `Err InvalidHandle`; old `-1` -> `Err (IoError lastError)`; `0` -> `Ok 0` |
| `envGetR` | `(name ptr) (nameLen i64)` | `(Result (Option ptr) Error)` | precheck name/length -> `Err InvalidArgument`; NUL scan -> `Err EmbeddedNul`; `nameLen > 4095` -> `Err InsufficientCapacity`; old null -> `Ok None` (unset); nonnull -> `Ok (Some ptr)` (set, including empty; libc-owned existing lifetime) |
| `envGetIntoR` | `(name ptr) (nameLen i64) (out ptr) (cap i64)` | `(Result (Option i64) Error)` | precheck name/nameLen/out/cap rules -> `Err InvalidArgument`; NUL scan -> `Err EmbeddedNul`; `nameLen > 4095` -> `Err InsufficientCapacity`; old `-1` -> `Ok None`; `0` -> `Ok (Some 0)`; positive -> `Ok (Some n)`; `-3` -> `Err InsufficientCapacity` |
| `pathJoinR` | `(a ptr) (aLen i64) (b ptr) (bLen i64) (out ptr) (cap i64)` | `(Result i64 Error)` | no precheck; `-1` -> `Err InvalidArgument`, `-2` -> `Err EmbeddedNul`, `-3` -> `Err InsufficientCapacity`, else `Ok len` |
| `pathNormalizeR`, `pathBaseR`, `pathDirR`, `pathToCStringR` | `(p ptr) (pLen i64) (out ptr) (cap i64)` | `(Result i64 Error)` | no precheck; same `-1`/`-2`/`-3` mapping |
| `statPathR`, `lstatPathR` | `(path ptr) (len i64)` | `(Result Stat Error)` | precheck path/len -> `Err InvalidArgument`; NUL scan -> `Err EmbeddedNul`; `len > 4095` -> `Err InsufficientCapacity`; old status `0` -> `Ok Stat` transferring the old `Stat` cell; status `-1` -> `Err (IoError lastError)` and the old `Stat` cell drops |
| `dirOpenR` | `(path ptr) (len i64)` | `(Result i64 Error)` | precheck path/len -> `Err InvalidArgument`; NUL scan -> `Err EmbeddedNul`; `len > 4095` -> `Err InsufficientCapacity`; old `-1` -> `Err (IoError lastError)`; success -> `Ok handle` |
| `dirNextIntoR` | `(d i64) (out ptr) (cap i64)` | `(Result (Option i64) Error)` | precheck `d <= 0` -> `Err InvalidHandle`; precheck out/cap -> `Err InvalidArgument`; old `-1` -> `Ok None`; `-2` -> `Err (IoError lastError)`; `-3` -> `Err InsufficientCapacity`; positive packed -> `Ok (Some packed)` |
| `dirCloseR` | `(d i64)` | `(Result i64 Error)` | precheck `d <= 0` -> `Err InvalidHandle`; old `-1` -> `Err (IoError lastError)`; `0` -> `Ok 0` |

All error values use the c1 constructors: `invalidArgument`, `embeddedNul`,
`invalidHandle`, `outOfRange`, `insufficientCapacity`, and
`ioError (lastError)`.

### 3.3 Precheck order

A precheck failure returns `Err` without calling the old function or any libc
operation. The order matches `talma_collections/ARC-PROPOSAL.md` §3.6 items
1-12:

1. `readOnceR`: fd range -> `InvalidHandle`; `cap < 0` or `buf == 0` ->
   `InvalidArgument`; call old; `-1` -> `IoError lastError`; `0`/positive ->
   `Ok`.
2. `writeAllR`: fd range -> `InvalidHandle`; `n < 0` or `buf == 0` ->
   `InvalidArgument` (including `buf == 0` with `n == 0`); call old; `0` ->
   `Ok 0`; `-1` -> `IoError lastError`.
3. `openReadR`/`openCreateR`/`openAppendR`: `path == 0` or `len < 0` ->
   `InvalidArgument`; NUL in the first `len` bytes -> `EmbeddedNul`; `len >
   4095` -> `InsufficientCapacity`; call old.
4. `closeFdR`: fd range -> `InvalidHandle`; call old; `-1` -> `IoError
   lastError`; `0` -> `Ok 0`.
5. `envGetR`: `name == 0` or `nameLen <= 0` -> `InvalidArgument`; NUL scan ->
   `EmbeddedNul`; `nameLen > 4095` -> `InsufficientCapacity`; call old.
6. `envGetIntoR`: `name == 0` or `nameLen < 0` or `out == 0` or `cap < 0` or
   `nameLen == 0` -> `InvalidArgument`; NUL scan -> `EmbeddedNul`; `nameLen >
   4095` -> `InsufficientCapacity`; call old.
7. `statPathR`/`lstatPathR`: `path == 0` or `len < 0` -> `InvalidArgument`;
   NUL scan -> `EmbeddedNul`; `len > 4095` -> `InsufficientCapacity`; call old.
8. `dirOpenR`: `path == 0` or `len < 0` -> `InvalidArgument`; NUL scan ->
   `EmbeddedNul`; `len > 4095` -> `InsufficientCapacity`; call old.
9. `dirNextIntoR`: `d <= 0` -> `InvalidHandle`; `out == 0` or `cap < 0` ->
   `InvalidArgument`; call old; `-1` -> `Ok None`; `-2` -> `IoError
   lastError`; `-3` -> `InsufficientCapacity`; packed positive -> `Ok (Some
   packed)`.
10. `dirCloseR`: `d <= 0` -> `InvalidHandle`; call old; `-1` -> `IoError
    lastError`; `0` -> `Ok 0`.
11. `pathJoinR`, `pathNormalizeR`, `pathBaseR`, `pathDirR`, `pathToCStringR`:
    no wrapper precheck; old `-1`/`-2`/`-3` map directly.
12. `argCountR`, `argIntoR`, `stringToBytesR`: no wrapper precheck; old return
    value maps directly.

Measured order consequences in the fixtures: embedded NUL with `len 4096`
maps to `Err EmbeddedNul` for `open*R`, `envGetR`, `envGetIntoR`,
`statPathR`/`lstatPathR`, and `dirOpenR`; `dirNextIntoR 0 0 0` maps to
`Err InvalidHandle`; `writeAllR` with `buf == 0` and `n == 0` maps to
`Err InvalidArgument`; `readOnceR -1 0 -1` maps to `Err InvalidHandle`.

### 3.4 Errno mapping and limitations

- Wrappers read `(lastError)` immediately after the old call that returned its
  failure sentinel (`readOnce`, `writeAll`, `open*`, `closeFd`,
  `statPath`/`lstatPath`, `dirOpen`, `dirNextInto` readdir error, `dirClose`).
  No errno constants classify errors in the wrapper; the `Error` variant
  carries the kind and `IoError (errnoValue i64)` carries the observed errno.
- `writeAllR` preserves the old `writeAll` loop: partial writes and `EINTR`
  are retried, zero progress returns `-1`, and the wrapper returns `Err (IoError
  lastError)` on `-1`. The old channel does not expose bytes written before a
  failure or a distinct zero-progress code; this is a carried limitation and
  no field or variant is added.
- `envGetR`'s `Some ptr` is the libc-owned `getenv` pointer with the existing
  lifetime; the next `getenv`/`setenv` may invalidate it. The wrapper does not
  copy or retain it, and the library is single-threaded.
- `statPathR`/`lstatPathR` allocate the old `Stat` cell per call. Success
  transfers that cell into `Ok Stat`; the error path drops it through a
  drop-friendly alias bind so the fixture reports `LIVE == 0` under the
  interposer.
- `std/fallible` is single-threaded; old module static scratches are
  unchanged.

---

## 4. Derived complexity and allocation record

All entries are derived from the A4 layout (16-byte header, 8-byte payload
slots; `Stat` is 48 bytes) and the wrapper code; they are not timing claims.

| item | derived complexity / space | falsifier |
|---|---|---|
| wrapper delegation | O(1) call plus underlying old function; precheck scan O(len) bytes for `open*R`, `envGetR`, `envGetIntoR`, `statPathR`/`lstatPathR`, `dirOpenR`; path wrappers delegate their own O(len) validation; no state retained across calls; single-threaded | measured wrapper scaling beyond O(len) precheck plus underlying call, or a lost sentinel distinction in the matrix |
| `Option` cells | `None` 16 bytes; `Some` 24 bytes | emitted cell size differs from 16/24 |
| `Error` cells | nullary variants 16 bytes; `IoError` 24 bytes | emitted cell size differs from 16/24 |
| `Result i64 Error` | `Ok` 24 bytes (one field, no nested cell); `Err` 40 bytes (24 + nullary `Error` 16) or 48 bytes (24 + `IoError` 24) | emitted cell size differs, or a nullary variant is assumed immediate |
| `Result (Option ptr) Error` | `Ok` 24 + `Option ptr` cell (`None` 16 -> 40; `Some` 24 -> 48); `Err` 40 or 48 | same |
| `Result (Option i64) Error` | `Ok` 24 + `Option i64` cell (`None` 16 -> 40; `Some` 24 -> 48); `Err` 40 or 48 | same |
| `Result Stat Error` | success `Ok` 24 + old `Stat` 48 = 72 bytes transferred; error `Err` 24 + `Error` 24 (for `IoError`) = 48 bytes returned after the old `Stat` 48 is dropped; old `statPath` allocates the `Stat` 48 per call | measured success/error cell counts differ, old `Stat` leaks on error, or a success allocates a second `Stat` |
| `Stat` error path drop | old `Stat` 48 allocated by `statPath`/`lstatPath`, then freed by the wrapper's alias bind on status `-1`; returned `Err` 24 + `Error` 24 for `IoError` | nonzero interposer `LIVE` on `fallible_stat` missing path, or `stat_drop` mutation not firing |
| drop of returned results | each fixture matches the returned `Result`/`Option`/`Error` through concrete root helpers with drop-friendly alias binds; `MALLOC == FREE` and `LIVE == 0` on every matrix fixture | nonzero `LIVE`, unequal `MALLOC`/`FREE`, or a Valgrind definite leak/invalid access |
| compiler and benchmarks | no compiler source change, no prelude/drop/loader change, no benchmark change | any required compiler-source diff, new prelude name, or fixed-point/emit difference |

Measured as built: the six owned matrix fixtures report `fallible_args_bytes
MFL 35 35 0`, `fallible_io MFL 82 82 0`, `fallible_env MFL 45 45 0`,
`fallible_path MFL 74 74 0`, `fallible_stat MFL 37 37 0`, and
`fallible_dir MFL 52 52 0`. `fallible_stat` allocates 37 and frees 37 cells
including both `Stat` error paths (derived count: 20 precheck results + 3
creation results + 4 success `Stat` results + 6 missing-path `Stat`/`Err`/`Error`
cells + 4 fixture buffers = 37); the `stat_drop` mutation removes the alias
bind in `statPathR` and reports `LIVE=1` with rc 0, showing that the missing
`Stat` cell is the dropped cell.

---

## 5. Gate plan and as-built fixtures

`talma_c7/check-step.sh` copies `talma_c6/check-step.sh`, adapts the
top-level `SRC`, `PARENT_FROZEN`, header/echo, and steps (1)-(8) tier labels,
extends the 11 inherited module-set list strings from nine files to ten files
by adding `fallible.talma` at C1a, C2a, C2d, C3a, C3d, C4a, C4d, C5a, C5d,
C6a, and C6d, keeps every other inherited assertion, hash list, fixture, cap,
timeout, model-corpus call, and path unchanged, and appends a C7 block before
the final size line. The 11 list lines are the only inherited assertions
modified; inherited C5a/C5d/C6a/C6d hash lists name the prior nine modules
only and are unchanged, while C7a/C7d check all ten modules. The script is
mode 755 and `bash -n` clean.

Fixtures under `talma_c7/test/`:

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/use_fallible.talma` | 38 | 930 | `ca9454665258e6e4a53b4c2fcfa77498179f4c724ddab7500eb8651d18c7c0dd` |
| `test/fallible_args_bytes.talma` | 133 | 5964 | `fa09670720fb5b2090ab55b9f760fdc1cf3b66b2fb2d6e462a3b160b2028390a` |
| `test/fallible_io.talma` | 194 | 10074 | `089f9d9c871ac26aa807a105a3e0d3d5a3f6a0027229debc1ab0ec87a309e690` |
| `test/fallible_env.talma` | 172 | 6466 | `b460e1bb04d76da891e2e8af2fd81c0358508104aa2355404acb088f727c83f2` |
| `test/fallible_path.talma` | 254 | 11196 | `81e486f19c8090907f6b9f9ce6db97528a591cb55c84da7b15a69ea8472a26f7` |
| `test/fallible_stat.talma` | 128 | 5497 | `3d0aaaad0210fbe949d18fbca757feaec63f1966b883a67fa94bb8c342612da0` |
| `test/fallible_dir.talma` | 204 | 7651 | `e42189b0d25bfb264d79393703a26975c7a4aa7dc8aeb844e6d2a43df2db37a3` |

Each fixture defines concrete `Option`/`Result`/`Error` match helpers at root
before wrapper calls, uses drop-friendly non-tail `let` shapes and bound String
literals where a `String` is used, allocates its own buffers with `malloc` and
frees them with `free` (the six matrix fixtures; minimal `use_fallible` has no
buffer), and exits 0 only when every asserted arm matches. `fallible_io` runs
in the scratch cwd and creates `c7io.txt`; `fallible_stat` creates `c7file`;
`fallible_dir` runs in a scratch cwd containing `alpha` and `beta` and also
accepts `r`/`c` mode arguments for the forced readdir/closedir error arms;
`fallible_env` runs under `env -u C7UNSET C7VAL=v C7EMPTY=`; `fallible_args_bytes`
runs with `alpha beta`.

C7 gate arms:

- **C7a:** exact ten-file module set; hashes for all ten modules (nine prior
  plus `fallible.talma`) and eight old stdlib hashes; contract checks on
  `fallible.talma` (one exact export, 11 imports in order, zero
  extern/data/bytes, exact 24-function set with only `fdInRange`/`hasNul`/
  `hasNulGo` private, no raw backing); standalone compile with both roots and
  all 21 wrapper symbols plus imported `Option`/`Result`/`Error`/`Stat`
  constructors/accessors; standard prelude set only; every fixture compiles
  and runs exit 0 with both roots; imported wrapper symbols for each wrapper
  in its covering fixture; before-failing `use_fallible` under c6-only, old
  stdlib, and empty roots.
- **C7b:** c7 malloc/free interposer on the six matrix fixtures requiring exit
  0, `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`; embedded `c7err.so`
  interposer forcing `readdir` NULL with `EACCES` (13) and `closedir` -1 with
  `EIO` (5); 49 match-nonempty `sed` fire-on-fault arms on scratch copies of
  `fallible.talma`, including at least one per wrapper, the named
  precheck-order and precheck-weaken/mapping arms, and `stat_drop`; a
  no-passing arm check; instrument-limits statement.
- **C7c:** six matrix fixtures run normally exit 0; Valgrind memcheck on
  `fallible_io`, `fallible_env`, `fallible_path`, `fallible_stat`, and
  `fallible_dir` requiring `ERROR SUMMARY: 0 errors`, no invalid read/write,
  and no definite leak with explicit skip when absent; summary line recording
  wrapper/sentinel coverage, instruments, and limits.
- **C7d:** `cmp -s` c7 source and seed against c6; fixed-point gates (5)/(8);
  seed equals converged `clif_B`; seed size 1104842 and sha256 `390b27a0...`;
  source sha256 `f0b7c6ac...`; ten-module and eight-old hashes; zero prelude
  functions in own `.clif`; no top-level use/export in compiler source; seed
  self-reproduction; exact ten-file module set.

Measured gate result: `bash talma_c7/check-step.sh` exited 0 in 1m44.46s
(104.46s) with final line `all checks passed (.clif size: 1104842 bytes)`.
Full C7 output, before-failing diagnostics, fault-arm table, and instrument
outputs are in `talma_c7/FREEZE_READINESS.md`.

---

## 6. Measurement statement

`talma_c7` makes no performance claim. No runtime timing benchmark is required
or recorded. The compiler source, seed, old stdlib source, existing cell
shapes, and existing five workloads are unchanged, so the existing five
workloads and the strings benchmarks are not affected and were not rerun;
their numbers in `BENCHMARKS.md` are unchanged. No `RESULTS.md` is added.
Derived complexity, allocation, precheck order, and functional
interposer/Valgrind/structural evidence are recorded in
`talma_c7/FREEZE_READINESS.md`. If a wrapper timing measurement is recorded
later, it must follow `docs/PERFORMANCE_DISCIPLINE.md` with at least three
input sizes, exact commands, machine, caps, N, minimum/median/variance, flags,
instrument limits, and `RESULTS.md`.

---

## 7. Findings disposition

- **`std/fallible` wrappers and error channel** (resolved in item 3): the 21
  wrappers map all old sentinel/status arms to `Result`/`Option`/`Error`;
  old status/sentinel exports remain unchanged and green for inherited
  fixtures. Reproducer pointer: arc proposal §2.3 sentinel inventory and §3.6
  wrapper table; c7 fixtures and fault arms.
- **`vtFindByTag` cross-type tag collision** (carried, open, library shape):
  `std/fallible` adds no new tagged type; `Option`/`Result`/`Error` are
  nonrecursive so the bare tag read stays correct; fixtures define concrete
  match helpers at root before wrapper calls; `mapBootstrapEmpty`/
  `setBootstrapEmpty` stay. Owner: compiler/monomorphization tag lookup; no
  compiler change in c7.
- **c1 generic field-accessor direct surface** (carried, open): fallible
  wrappers and fixtures read imported constructors through pattern matches;
  no direct generic accessor call is used. Owner: compiler/monomorphization.
- **c1/c2 heap-data helper parameter and drop-placement behavior** (carried,
  open): fixture result/option helpers use alias binds on dead heap
  parameters/fields and non-tail let shapes; `MALLOC == FREE` and `LIVE == 0`
  on every matrix fixture; no compiler fix. Owner: compiler/RC ownership tier.
- **F3 data-without-malloc latent crash** (carried): the imported c1 modules
  declare `malloc`; `fallible.talma` declares no data form and no extern.
  Latent compiler crash not fixed. Owner: compiler/F3 tier.
- **`bufPushDec`/F1 lexer and literal defects** (carried): fixtures use ASCII
  literals and runtime byte stores; no lexer or literal-lowering change.
  Owner: next lexer/literal tier.
- **F2 UTF-8-only byte transport** (carried as fixture constraint): fixtures
  build embedded NUL and arbitrary bytes with runtime `storeI8`; no invalid
  UTF-8 source literal. Owner: assembler/lexer tier.
- **`stringCopy` reconciliation, M9a/M9b poison tail, G10 fault algebra,
  prelude-scan conservatism, String-literal Valgrind temporaries,
  noncharacter/normalization policy** (carried): no compiler, runtime,
  poison, drop, or scan change; fixtures bind literals and use byte buffers;
  interposer and Valgrind cover malloc/free and invalid access. Owners as in
  `talma_collections/ARC-PROPOSAL.md` §7.
- **`Stat` allocation cost** (carried/documented): `statPathR`/`lstatPathR`
  delegate to the old functions and still allocate one 48-byte `Stat` cell per
  call; success transfers it, error drops it; wrapper adds `Ok`/`Err`/`Error`
  cells (derived 24-48 bytes). Owner: phase-2 `bdu` measurement or item 6.
- **writeAll zero-progress/byte-count limit** (carried/documented): the old
  channel does not expose bytes written before failure or distinct zero
  progress; wrapper preserves it. Owner: later I/O API tier if a tool needs it.
- **`envGetR` pointer lifetime** (documented): `Some ptr` is libc-owned with
  the existing `getenv` lifetime, not copied or retained; single-threaded.
  Owner: item 6/API later if needed.
- **closed-handle UB / in-range closed numeric fd** (documented): fixtures use
  in-range closed numeric fd 999 for EBADF arms and never double-close a real
  fd; closed-handle libc behavior remains UB and untested. Owner: API/runtime
  later.
- **single-threaded scratch** (documented): old module static scratches remain
  single-threaded; item 6 threads must revisit if added.
- **c7 new finding: `exit` in non-tail if value with `i32` first parameter**
  (new, worked around in fixture): a non-tail `if` whose one branch calls the
  `noreturn` `exit` extern and whose other branch produces `i64` in a
  function whose first parameter is `i32` emits a join `jump block(v0)` with
  the `i32` argument into an `i64` block and fails the Cranelift verifier.
  Observed while writing `fallible_dir`; the fixture avoids it with a small
  `badMode () i32` helper that calls `exit` in tail position. Owner:
  compiler/emitter or verifier lowering tier; no compiler change in c7.
- **c7 deviation: `free` extern return type** (recorded): declaring
  `(extern "free" ((p ptr)) noreturn)` changes the inherited prelude
  `%free` signature and appends a trap after the libc call in `talmaFree`,
  which raises SIGILL on any Talma cell drop. Fixtures declare
  `(extern "free" ((p ptr)) ptr)` like the existing modules; this is a
  deviation from the charter parenthetical naming `noreturn`.
- **No STOP condition fired**: the nested types, `Stat` transfer/drop, tag
  shape, interposer `LIVE == 0`, Valgrind clean, inherited gate preservation,
  old hashes, and gate wall time all met the acceptance conditions.

---

## 8. Deviations and tracked findings

- The only inherited assertions changed are the 11 module-set list lines
  C1a, C2a, C2d, C3a, C3d, C4a, C4d, C5a, C5d, C6a, and C6d, each extended by
  `fallible.talma`; the extensions are recorded in
  `talma_c7/FREEZE_READINESS.md` and match the changed list strings exactly.
  The C7 block adds its own C7a/C7d list checks.
- Fixtures use `(extern "free" ((p ptr)) ptr)` instead of the charter's
  `noreturn` spelling because `noreturn` changes prelude `talmaFree` lowering
  and causes SIGILL on drops; existing modules use `ptr`.
- `fallible_dir` uses a `badMode` helper for the unknown-mode exit path
  because of the new c7 `exit`/join verifier finding above.
- The gate's `envin_len_map` arm mutates the mapped error variant of the
  `envGetIntoR` `nameLen > 4095` precheck instead of disabling the condition:
  the old `envGetInto` returns `-3` for `nameLen > 4095`, the same sentinel
  it uses for value capacity, so disabling the precheck alone would still
  map to `Err InsufficientCapacity` and would be a dead arm. The other
  `len > 4095` precheck-disable arms (`openReadR`, `envGetR`, `statPathR`,
  `lstatPathR`, `dirOpenR`) fire as written.
- The c7 interposer force arms cover `readdir` `EACCES` (13) and `closedir`
  `EIO` (5); write/read error arms use the in-range closed fd 999 `EBADF` (9)
  already exercised. The optional `read` `EIO` force is not used.
- No trap fixtures are added for `std/fallible`: the wrappers map sentinels
  and status values; libc failure is carried in `Err (IoError lastError)`,
  not an errno trap.
- `use_fallible.talma` is the minimal before-failing fixture and has no heap
  buffer; the six matrix fixtures allocate and free their own buffers and are
  run under the malloc/free interposer.
- No compiler source, seed, old stdlib, prior collection module, old tier,
  build driver, arc proposal, `RESULTS.md`, benchmark fixture, assembler, or
  Fungal file changed.
