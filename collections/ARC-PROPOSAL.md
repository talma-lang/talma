# Talma collections and error paths arc proposal

**Status:** staged 2026-12-19. This is an arc proposal for
`docs/TOOL_LANGUAGE_PLAN.md` phase 1, item 3 (collections and error paths). It
is not a tier implementation and is not cleared; no compiler, stdlib, gate,
fixture, benchmark, assembler, toolchain, or CI change belongs to this
increment.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it. Every
load-bearing claim carries a falsifier. Source line numbers cite
`talma_m8/src/compiler.talma`, `talma_m8/check-step.sh`, and
`talma_stdlib/lib/std/*.talma` at baseline
`83873ee4a304f475327b6501966a51841f510072`.

---

## 1. Claim, scope, and what this increment is

**Claim.** Phase 1, item 3 delivers the collection and error-path surface as a
library-only arc under a fresh prefix `talma_c1` through `talma_c7`, with
`talma_m8/frozen.clif` as the parent seed of `talma_c1`. The arc supplies
`i64` arrays, growable byte buffers, generic ordered maps and sets, in-place
sorting, `Option`/`Result`/`Error` ADTs, and parallel `Result`/`Option`
wrappers for the current status/sentinel functions. It adds no compiler type,
builtin, surface form, or prelude helper; every new module is written in the
existing surface and lowers through the existing monomorphizer, type checker,
RC injection, drop synthesis, and emitter.

**In scope for the arc.**

- `std/option`, `std/result`, and `std/error`: ordinary generic/user `data`
  types and constructor names (`Some`/`None`, `Ok`/`Err`, `Error` variants).
- `std/buffer`: mutable growable byte storage with checked reads and writes,
  capacity and growth policy, explicit free, and conversion to/from
  `String` and caller byte slices with UTF-8 validation at the `String`
  boundary.
- `std/array`: `i64` arrays with length and capacity, checked indexing and
  update, growth, explicit free, and no element RC/drop.
- `std/compare` and `std/sort`: comparator functions and an in-place
  worst-case `O(n log n)` sort over `Array` using a caller comparator.
- `std/map` and `std/set`: generic ordered map and set types keyed by a
  caller comparator, with `Option` lookup and automatic RC drop of keys and
  values.
- `std/fallible`: parallel `Result`/`Option` wrappers for every current
  `std/*` exported function that uses a sentinel or status return.
- A tier ladder `talma_c1` through `talma_c7`, its gate plan, freeze
  artifacts, measurement obligations, and closure record
  `talma_collections/ARC-CLOSURE.md`.

**Explicitly excluded from this arc.**

- Item 4 (`docs/TOOL_LANGUAGE_PLAN.md:83-85`): brace-scoped surface or a
  decision to keep s-expressions for the first tools.
- Item 5 (`docs/TOOL_LANGUAGE_PLAN.md:86-88`): floats, numeric parsing and
  formatting libraries, JSON parser/serializer, regex or glob libraries.
- Item 6 (`docs/TOOL_LANGUAGE_PLAN.md:89-91`): T24 unroll depth, memchr/SIMD,
  threads.
- Phase 2 tools (`tadu`, `tafind`, `tajq`, `tagrep`), their workloads, peer
  baselines, and comparison thresholds (`docs/TOOL_LANGUAGE_PLAN.md:208-224`).
- Any change to existing `std/*` module source, exports, or signatures.
- Any change to `talma_m8` gates, fixtures, compiler source, seed,
  `talma_build.sh`, CI, benchmarks, or `BENCHMARKS.md`.

**Load-bearing design result.** The existing compiler already provides
generic `data`, generic `defn`, monomorphization, closures and `FnType`
parameters, `String`/`StringView` builtins, and the raw libc extern boundary.
The probes in §2 show that `Option`, `Result`, a recursive generic tree with
drop of `String` keys, a comparator passed as `FnType`, a 40-byte buffer cell
with a `ptr` backing store, and a caller-buffer byte conversion all compile
and run under the m8 seed with no compiler change. The arc therefore stages
library tiers only; the compiler source is copied byte-identically at every
tier and every fixed point is blind to these features.

**Module root decision forced by inherited gates.** The inherited m8 gate
checks that `talma_stdlib/lib/std/` contains exactly eight files
(`talma_m8/check-step.sh:5859-5861`) and checks exact exports, externs, and
declarations in each existing module (`:3534-3545`, `:4048-4099`,
`:4330-4355`, `:4668-4714`, `:5218-5255`). Adding a file to
`talma_stdlib/lib/std/` or adding an export to an existing module fails those
inherited assertions. To keep inherited gates unmodified and green, item 3
places its modules under a new root `talma_collections/lib/std/` and leaves
`talma_stdlib/lib/std/` byte-identical to baseline. This is a deviation from
the charter wording that named `talma_stdlib/lib/std/`; the alternative would
require editing an inherited assertion, which the STOP rule forbids. The
two-root supply is measured in §2.5 and `talma_build.sh` already appends the
default stdlib root after user `-I` roots.

This increment adds only `talma_collections/ARC-PROPOSAL.md` and the minimal
`README.md` status/layout/authoritative-document pointer update.

---

## 2. Baseline, findings, and what they change

### 2.1 Measured baseline identity and environment

All probes ran in a temporary directory outside the repository
(`/tmp/tc-probe-ocebwR`, removed after the probes). Talma compiler runs used
`ulimit -v 4000000`; the seed was assembled and linked with
`assembler/target/release/talma_assembler talma_m8/frozen.clif M8.o` and
`cc -o M8 M8.o`.

| fact | command | observed result |
|---|---|---|
| baseline commit | `git rev-parse HEAD` | `83873ee4a304f475327b6501966a51841f510072` |
| clean tree | `git status --porcelain` | empty |
| compiler source | `wc -l talma_m8/src/compiler.talma`; `sha256sum talma_m8/src/compiler.talma` | 12153 lines; `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f` |
| frozen seed | `wc -c talma_m8/frozen.clif`; `sha256sum talma_m8/frozen.clif` | 1104842 bytes; `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| seed-built compiler | assemble seed, `cc` | `M8` binary 351832 bytes; compile/run probes below |
| assembler pins | `assembler/Cargo.toml`, `assembler/Cargo.lock` | `cranelift-codegen`, `-module`, `-native`, `-object`, `-reader` all `0.137.1`; `target-lexicon 0.13` |
| toolchain | `rustc --version`; `cargo --version`; `cc --version`; `python3 --version` | rustc `1.99.1`, cargo `1.99.1`, cc `(Solus) 15.2.1 20260604`, Python `3.14.11` |
| host | `uname -a` | `Linux hakim-linux 7.3.8-378.current ... x86_64 GNU/Linux` |
| stdlib modules | `ls talma_stdlib/lib/std` | `args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma` |
| stdlib hashes | `sha256sum talma_stdlib/lib/std/*.talma` | 8 hashes in the block below |
| assembler gate | `bash assembler/check-step.sh` | exit 0; `assembler checks passed` (includes verifier error format and opt-level arms) |
| current correctness gate | `bash talma_m8/check-step.sh` | exit 0; `all checks passed (.clif size: 1104842 bytes)`; gate log records `(M8c) m8/m7 identity, fixed point, policies, closure token fault, driver faults ok`; valgrind 3.28.1 present and M3/M4/M5/M6 fixtures report clean where run |
| CI gate order | `.github/workflows/ci.yml` | Rust `1.99.1`, `cargo build --release --locked --manifest-path assembler/Cargo.toml`, `bash assembler/check-step.sh`, `bash talma_m8/check-step.sh`; 15-minute timeout |

Measured stdlib hashes (constant for the arc; old files must remain unchanged):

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

The current gate was rerun for this proposal; the gate's own output is the
source for the exit status and final line above.

### 2.2 Capability-gap probes

Each source was compiled with the seed-built `M8` under
`( ulimit -v 4000000; M8 < source > out.clif )`; generated files stayed in
the temporary directory and were removed.

| probe | source form | observed result |
|---|---|---|
| array type annotation | `(defn f ((a (Array i64))) i64 0)` | compile exit 1; `tier11: 1:13: unknown type` |
| array construction | `(defn main () i32 (let a (array 1 2 3) 0))` | compile exit 1; `tier11: 1:27: unknown function` |
| buffer construction | `(defn main () i32 (let b (bufNew 16) 0))` | compile exit 1; `tier11: 1:27: unknown function` |
| map type annotation | `(defn f ((m (Map String i64))) i64 0)` | compile exit 1; `tier11: 1:13: unknown type` |
| set type annotation | `(defn f ((s (Set i64))) i64 0)` | compile exit 1; `tier11: 1:13: unknown type` |
| `Result` type annotation | `(defn f ((r (Result i64 i64))) i64 0)` | compile exit 1; `tier11: 1:13: unknown type` |
| `Option` type annotation | `(defn f ((o (Option i64))) i64 0)` | compile exit 1; `tier11: 1:13: unknown type` |
| sort call | `(defn main () i32 (let x (sort nil) 0))` | compile exit 1; `tier11: 1:27: unknown function` |
| user generic `Option`/`Result` without malloc extern | `(data (Option A) ...)(data (Result A E) ...)` and main using `(some i64 42)`, `(ok i64 i64 7)` | compile exit 139 (latent F3 data-without-malloc crash), zero-byte `.clif` |
| same with `(extern "malloc" ((size i64)) ptr)` | same plus extern malloc | compile exit 0, 9815 bytes; assemble/link exit 0; run exit 42; emitted `%some$i64`, `%none$i64`, `%ok$i64$i64`, `%err$i64$i64`, `%talmaDropOption$i64`, `%talmaDropResult$i64$i64` |
| generic `Option`/`Result` across modules | module root with `std/opt.talma` `(export Option)`, `std/res.talma` `(export Result)`, root `(use ...)` | compile exit 0, 10123 bytes; assemble/link/run exit 42 |
| static byte storage | `(bytes b "abc")`, `storeI8`, `loadI8` in main | compile exit 0, 4464 bytes; run exit 90; `.clif` has `;@data b "abc"`, `store.i8`, `load.i8`; the current byte-list surface is a writable static data directive plus raw pointer operations, with no length/capacity/growth primitive |
| sentinel channel surface | `std/*` modules in §2.3 | exported `i64` status values with negative sentinel codes and `Stat.status`; no `Result`/`Option` type exists |

### 2.3 Sentinel and status inventory and runtime probes

The table lists every current `std/*` export that returns a sentinel or status.
Line numbers are in `talma_stdlib/lib/std/`.

| module / export | file:line | success return | sentinel/status conditions |
|---|---|---|---|
| `std/args.argCount` | `args.talma:14-15` | `argc >= 0` | `-2` for `argc < 0` |
| `std/args.argInto` | `args.talma:17-34` | byte length `>= 0` | `-2` for `argc < 0`, `argv == 0`, `out == 0`, `cap < 0`, or `argp == 0` (`:18-25`, `:29-30`); `-1` for `index < 0` or `index >= argc` (`:26-27`); `-3` for `len > cap` (`:32-33`) |
| `std/bytes.stringToBytes` | `bytes.talma:16-23` | byte length `>= 0` | `-1` for `cap < 0` or `out == 0` (`:3-8`); `-2` for `cap < n` (`:21-22`) |
| `std/io.readOnce` | `io.talma:19-29` | bytes read `>= 0`; `0` at EOF | `-2` for invalid fd (`:20-21`), `cap < 0` (`:22-23`), or `buf == 0` (`:24-25`); `-1` for `read < 0` (`:27-28`) |
| `std/io.writeAll` | `io.talma:43-52`, loop `:31-41` | `0` complete | `-2` for invalid fd (`:44-45`), `n < 0` (`:46-47`), or `buf == 0` (`:48-49`); `-1` for write error or zero progress (`:35-40`); loop retries `EINTR` (`:36-37`) and partial writes (`:41`) |
| `std/io.openRead`, `openCreate`, `openAppend` | `io.talma:83-90`, `ioOpenPath:67-81` | fd `>= 0` | `-2` for null path (`:68-69`), `len < 0` (`:70-71`), embedded NUL (`:72-73`); `-3` for `len > 4095` (`:74-75`); `-1` for `open < 0` (`:79-80`) |
| `std/io.closeFd` | `io.talma:92-97` | `0` | `-1` for invalid fd (`:93-94`) or `close != 0` (`:96-97`) |
| `std/env.envGet` | `env.talma:34-45` | libc pointer | returns `0` for null name (`:35-36`), `nameLen <= 0` (`:37-38`), embedded NUL (`:39-40`), `nameLen > 4095` (`:41-42`), or unset variable (result of `getenv`, `:45`); null conflates invalid and unset |
| `std/env.envGetInto` | `env.talma:47-72` | value byte length `>= 1` | `-2` for null name (`:48-49`), `nameLen < 0` (`:50-51`), `out == 0` (`:52-53`), `cap < 0` (`:54-55`), `nameLen == 0` (`:56-57`), or embedded NUL (`:58-59`); `-3` for `nameLen > 4095` (`:60-61`) or `vlen > cap` (`:70-71`); `-1` unset (`:65-66`); `0` set-empty (`:68-69`) |
| `std/path.pathJoin` | `path.talma:146-180` | byte length `>= 0` | `-1` invalid pointer/negative length/cap (`pathValidate2:32-49`); `-2` embedded NUL (`:45-48`); `-3` insufficient capacity (`:151-179`) |
| `std/path.pathNormalize` | `path.talma:182-191` | byte length `>= 0` | `-1` invalid args (`pathValidate1:19-30`); `-2` embedded NUL (`:28-29`); `-3` insufficient capacity (`:189-190`) |
| `std/path.pathBase` | `path.talma:193-211` | byte length `>= 0` | `-1` invalid args; `-2` NUL; `-3` capacity (`:198-199`, `:203-204`, `:208-209`) |
| `std/path.pathDir` | `path.talma:219-232` | byte length `>= 0` | `-1` invalid args; `-2` NUL; `-3` capacity (`:224-225`, `:229-230`) |
| `std/path.pathToCString` | `path.talma:234-242` | content byte length `>= 0` | `-1` invalid args; `-2` NUL; `-3` `cap <= pLen` (`:238-239`) |
| `std/stat.statPath`, `lstatPath` | `stat.talma:49-53`, `statPathGo:28-47` | `Stat` with `status = 0`, size/mode/blocks filled (`:42-46`) | `Stat` with `status = -1` and size/mode/blocks `0` for null path (`:29-30`), `len < 0` (`:31-32`), embedded NUL (`:33-34`), `len > 4095` (`:35-36`), or libc failure (`:47`); capacity/validation/libc conflated in one status |
| `std/dir.dirOpen` | `dir.talma:37-51` | positive pointer handle | `-2` for null path (`:38-39`), `len < 0` (`:40-41`), embedded NUL (`:42-43`); `-3` for `len > 4095` (`:44-45`); `-1` for `opendir` failure (`:49-50`) |
| `std/dir.dirNextInto` | `dir.talma:53-72` | packed `(len << 8) | d_type` with `len >= 1` | `-4` for `d <= 0` (`:54-55`); `-2` for `out == 0` (`:56-57`), `cap < 0` (`:58-59`), or `readdir` error when errno nonzero (`:62-65`); `-1` end-of-directory (`:62-65`); `-3` when `nlen > cap` (`:69-70`) |
| `std/dir.dirClose` | `dir.talma:74-78` | `0` | `-1` for `d <= 0` (`:75-76`) or `closedir != 0` (`:77-78`) |

`std/sys` has no sentinel/status exports: `lastError` (`sys.talma:5-6`) returns
the current errno value and `errnoIntr`/`errnoNoEnt`/`errnoBadFd`/`errnoAcces`
and open/mode constants are pure values (`sys.talma:8-17`). `std/io` fd
constants (`fdStdin`, `fdStdout`, `fdStderr`, `:15-17`) and the `std/stat`
mode predicates (`:55-62`) are pure and have no sentinel.

**Representative runtime probes.** Eight fixtures were compiled in file mode
with `M8 -I <repo>/talma_stdlib/lib <probe>.talma`,
assembled, linked with `cc`, and run in a temporary working directory. Each
fixture printed its return values with the existing `formatInt` builtin and a
raw `write` extern. Output sequences below map left to right to the probe
order.

| module probe | command conditions | observed output | mapping |
|---|---|---|---|
| `args_probe` | run `./args_probe hello`; `argc=2` | `2 -2 12 -1 -2 -3` | `argCount(argc)=2`; `argCount(-1)=-2`; `argInto` valid argv0 length 12; index 99 `-1`; cap `-1` `-2`; cap `0` `-3` |
| `bytes_probe` | `stringToBytes "abc"` into work buffer | `-1 -2 3` | cap `-1` -> `-1`; cap 2 -> `-2`; cap 3 -> `3` |
| `path_probe` | paths `a`, `/b`, `a/../b`, `/a/b`, `abc`, `ab` | `2 3 1 1 2 -3 3 -2 -1` | `pathJoin a,/b`=2; `a,b`=3; normalize=1; base=1; dir=2; `pathToCString` exact cap=3 -> `-3`; cap 4 -> `3`; embedded NUL -> `-2`; negative length -> `-1` |
| `io_probe` | working file created and rewritten with `abc`; missing path `missing_x` | `-1 1 0 -2 0 0 1 3 0 0 -1 -2 -2` | missing `openRead=-1`; `openCreate` >0; `writeAll 3=0`; negative `n=-2`; zero `n=0`; `closeFd=0`; `openRead`>0; `readOnce=3`; second read `0` EOF; `closeFd=0`; second close `-1`; invalid fd read `-2`; embedded NUL path `-2` |
| `env_probe` | `env -u TUNSET TVAL=v TEMPTY= ./env_probe` | `-1 0 1 -3 -2 -2 1 0 0` | `envGetInto` unset `-1`; set-empty `0`; value length `1`; cap 0 `-3`; embedded NUL `-2`; zero-length name `-2`; `(envGet ...) == 0` for unset `1`, empty `0`, value `0` |
| `stat_probe` | file `probe_file` held `abc` after `io_probe`; `statPath` on it and on missing path | `8 3 0 0 -1` | first `Stat`: blocks 8, size 3, status 0; missing `Stat`: size 0, status `-1` |
| `dir_probe` | directory `a` with only `.` and `..` | `-1 -4 -4 -1 1 -3 0 2 0` | `dirOpen` missing `-1`; `dirNextInto` handles 0 and -1 `-4`; `dirClose 0` `-1`; valid `dirOpen` positive; `dirNextInto` cap 0 `-3`; `dirClose` 0; count of positive entries in `a` is 2; `dirClose` 0 |
| `sys_probe` | `openRead` missing then `lastError` and constants | `-1 2 4 2 9 13 0 1 64 512 1024 420` | `openRead=-1`; `lastError=2` (`ENOENT`); `errnoIntr=4`, `errnoNoEnt=2`, `errnoBadFd=9`, `errnoAcces=13`; `oRdOnly=0`, `oWrOnly=1`, `oCreat=64`, `oTrunc=512`, `oAppend=1024`, `mode0644=420` |

The directory count probes use `.` and `..` membership/count only; they do not
assert readdir order. The probes do not establish that `-2` cases inside one
function are distinct; in particular `statPath` returns one `-1` status for
validation and libc failure (`stat.talma:29-47`), and `io.open*` returns `-2`
for several invalid-input cases (`io.talma:68-73`).

**Inherited m8 fixture calls that constrain migration.** The m8 app fixture
uses the old sentinel and status returns directly and passes under the current
gate:

- `talma_m8/test/app/main.talma:30-35`: `pathJoin` and `pathNormalize`
  positive lengths and bytes, `mustEq n 5`, `mustEq n2 3`.
- `talma_m8/test/app/main.talma:37`: `openCreate` `mustGe fd 0`, `writeAll`
  `mustEq 0`, `closeFd` `mustEq 0`, `openRead` `mustGe fd2 0`, `readOnce`
  `mustEq r 5` and second `readOnce` `mustEq 0` (EOF), final `closeFd 0`.
- `talma_m8/test/app/main.talma:39`: `statPath` matches `(MkStat st sz md bl)`,
  requires `st=0`, `sz=5`, regular file mode predicates, `bl >= 0`.
- `talma_m8/test/app/main.talma:41`: `dirNextInto` `r == -1` end, `r > 0`
  packed entry, `ishr r 8` name length.
- `talma_m8/test/app/main.talma:43`: `dirOpen` `mustGe h 0`, `dirClose` 0.
- `talma_m8/test/app/main.talma:45`: `writeAll fdStdout` returns 0.

The m2 through m7 gates also assert exact sentinels, exports, externs, scratch
sizes, and module declarations through `talma_m8/check-step.sh` policy blocks
at `:3534-3545` (bytes/path), `:4048-4099` (sys/io), `:4330-4355` (env),
`:4668-4714` (stat), `:5218-5255` (dir). These assertions are the reason the
migration keeps every old function signature and body unchanged.

### 2.4 Representation and runtime constraints

**A4 cell and header layout (measured).** The current layout is A4: a 16-byte
header `[rc u32@0 | type_tag u32@4 | size u32@8 | ctor_id u32@12]`, payload
pointer at `base+16`, and 8-byte payload slots. `emitTuple:8244` allocates
`16 + 8*arity` for a headered cell; `emitHeaderStores:8318` writes the header;
layout constants are `emitLayout`/`readLayout = layoutA4` at `:3846-3849` and
field bases at `:3865-3866`. A probe with one, two, and three fields
(`(data P1 (Mk1 (a i64)))`, `(data P2 (Mk2 (a i64) (b i64)))`,
`(data P3 (Mk3 ...))`) emitted `malloc` constants `24`, `32`, and `40`
bytes. The two-field `P2` constructor emitted:

```
v3 = iconst.i64 32
v4 = call %malloc(v3)
store.i32 ... 1, v4        ; rc = 1
store.i32 ... 101, v4+4    ; type_tag
store.i32 ... 16, v4+8     ; size = payload bytes
store.i32 ... ctor_id, v4+12
store.i64 v0, v4+16
store.i64 v1, v4+24
return iadd(v4, 16)
```

The plan's "32-byte layout" (`docs/TOOL_LANGUAGE_PLAN.md:242`) is the
two-field A4 cell size; the header itself is 16 bytes. The proposal keeps this
layout unchanged and uses ordinary data cells of 40 bytes for three-field
collection cells (16-byte header plus three 8-byte fields).

**String, StringView, and Stat shapes (measured).** The s1 layout fixture
`talma_s1/test/layout.talma` run under M8 printed
`1 0 11 0 3 195 169 65`, which is `rc=1`, `type_tag=0`, `size=11` (`len 3 +
8`), `ctor_id=0`, `len=3`, bytes `C3 A9 41`, matching the inline shape
`[header][len i64@16][bytes@24]` of `24 + len` bytes
(`strPrelude` in `talma_m8/src/compiler.talma:884`). The s2 fixture
`talma_s2/test/view_layout.talma` printed `1 0 24 0 2 0 0`: `rc=1`,
`type_tag=0`, `size=24`, `ctor_id=0`, view length 2, owner offset 0, byte
pointer offset 0; the view cell is 40 bytes with owner, bytes pointer, and
length fields (`viewPrelude`, `:884`). A `std/stat` probe using
`(use "std/stat")` and `statPath` emitted a `malloc(48)` for the four-field
`Stat` cell (`data Stat` at `stat.talma:10`) and returned exit 0; a one-field
`Stat`-shaped data cell is 24 bytes, a two-field cell 32 bytes, a four-field
cell 48 bytes.

**`ptr` field drop rule (F3, measured).** `isHeapTypeName:1628` returns 0 for
`i8`, `i32`, `i64`, `ptr`, and `noreturn`; `synthVariantDropChain:2096` skips
primitive fields. A probe with `(data W (Mk (n i64) (p ptr)))` emitted a
`%talmaDropW` whose `Mk` arm has no load or call on the `p` slot, while the
control `(data Outer (Mko (n i64) (p Inner)))` emitted `load.i64 v0+8` and
`call %talmaDropInner`. The `ptr` field is unowned under the current drop
synthesis.

**Data-without-malloc latent crash (measured).** Compiling a program with a
`(data ...)` form and no `(extern "malloc" ((size i64)) ptr)` crashed the
compiler with exit 139 and zero output bytes. Every fixture and module in this
arc that contains a `data` form must declare the `malloc` extern; the module
loader deduplicates identical externs across modules.

**Static reuse/transmute (measured).** The T18 fixtures reproduce the current
in-place reuse behavior. `talma_tier18/test/reuse/reuse_fires_clean.talma`
compiled with exit 0; `%mapId` contains 2 `store.i64` instructions (5 in the
whole `.clif`) and the program exits 7. `reuse_shared_nofire.talma` has 0
`store.i64` in `%mapId` and exits 5. The relevant gate is
`talma_m8/check-step.sh:520-541`; synthesis is
`buildTransmuteSet:4778` and `buildTransmuteStores:5156`. Reuse operates on
same-variant constructor reconstruction and writes fields at the A4 field
offsets; it does not inspect a `ptr` field's pointee or free backing memory.

**Instrument limits.** The malloc/free interposer counts libc `malloc` and
`free` calls and live count; it cannot attribute a missing free to a field or
see RC imbalance. Valgrind memcheck observes invalid accesses and definite
leaks; it does not see refcount imbalance that nets to zero. Poison and
dec-below-zero traps see Talma cell freeing and refcount underflow; they do not
poison bytes in raw malloc'd backing stores that library code frees with libc
`free`. These limits carry into every collection measurement below.

### 2.5 Surface and parser probes

No new lexer token, parser form, type constructor, builtin, or prelude helper
is proposed. The probes below establish that the chosen representations are
accepted by the current surface, and record the current failure for forms the
arc does not add.

| probe | observed result |
|---|---|
| generic `Option`/`Result` declarations and constructor calls with explicit type args (`(some i64 42)`, `(ok i64 i64 7)`) | compile exit 0, assemble/link/run exit 42; constructor and pattern names are lowercase-first call names (`some`, `none`, `ok`, `err`) and Pascal pattern names (`Some`, `None`, `Ok`, `Err`) |
| `(export Option)` module export unit | importing module compiles and runs; `(export Option Some None)` fails with `tier11: std/opt2.talma:1:16: duplicate export name: Some` because the data export unit already includes variants/constructors |
| local `(defn ok ...)` plus `(use "std/result")` | compile exit 1; `tier11: ...:1:1: import name collides with local or earlier import: ok` |
| local `(data (Option A) ...)` plus `(use "std/option")` | compile exit 1; `tier11: ...:1:1: import name collides with local or earlier import: Option` |
| local `(data (Option A) ...)` without the import | compile exit 0; user-declared names are allowed when the stdlib module is not imported |
| generic recursive map data `(data (Map K V) (MapEmpty) (MapNode (key K) (val V) (left (Map K V)) (right (Map K V)) (height i64)))` with String key and numeric comparator | compile exit 0, 18254 bytes; assemble/link/run exit 4; `MapNode` allocates 56 bytes; drop walker `%talmaDropMap$String$i64` calls `%talmaDropString` on the key and recursively drops both child maps; nullary `MapEmpty` emits an immediate/refcount guard path and frees no cell when live |
| **prior collision (before-failing observation):** `std/map` declares `(data (Map K V) (Empty) (Node ...))` and `std/set` declares `(data (Set K) (Empty) (Node ...))`; one root has `(use "std/map")` and `(use "std/set")` | compile exit 1, 0 bytes; `tier11: <temp>/old/root.talma:2:1: import name collides with local or earlier import: Empty` (the same collision applies to `Node` and synthesized constructor/accessor names) |
| **distinct variants, both modules in one root:** `std/map` declares `MapEmpty`/`MapNode`, `std/set` declares `SetEmpty`/`SetNode`; root imports `std/map`, `std/set`, and `std/option`, calls `mapInsert`/`mapLookup` and `setInsert`/`setContains` with a lambda comparator | compile exit 0, 22935 bytes; assemble/link/run exit 41 (`value 3` and membership `1`); `MapNode` allocates 56 bytes, `SetNode` 48 bytes; synthesized accessors are `mapNodeKey`/`mapNodeVal`/`mapNodeLeft`/`mapNodeRight`/`mapNodeHeight` and `setNodeKey`/`setNodeLeft`/`setNodeRight`/`setNodeHeight` (emitted under module prefixes, for example `%v$$std_2fmap$$MapNode$i64$i64Key` and `%v$$std_2fset$$SetNode$i64Key`); drop walkers `%talmaDropT$$std_2fmap$$Map$i64$i64` and `%talmaDropT$$std_2fset$$Set$i64` are emitted and no import collision occurs; the prior collision row is the before-failing observation |
| generic `(defn (pick A) ((f (FnType (A A) i64)) ...))` called with a lambda `(fn ((a i64) (b i64)) i64 ...)` | compile exit 0, 5634 bytes; assemble/link/run exit 4; a bare function name passed as a value fails earlier with `tier11: ...: unbound variable` |
| two-root module resolution: root imports `std/wrap` from root A, `std/wrap` imports `std/io` from root B, run with `M8 -I rootA -I rootB` | compile exit 0, 9253 bytes; run exit 49 (`42 + 7`), showing cross-root imports resolve in order |
| mini buffer module `(data Buffer (MkBuffer (len i64) (cap i64) (data ptr)))` with `malloc`/`free`/`memcpy`/`exit` externs, checked `bufNew`/`bufLen`/`bufByte`/`bufGrow`/`bufPushByte`/`bufFree`, `bytesValid` + `stringCopy` conversion to `String` | compile exit 0; cell `malloc` constant 40 bytes, String copy 24+len; assemble/link/run exit 201 (`3 + 65 + 66 + 67`), showing the arc's representation needs no new compiler feature |
| `bytes` directive mutation | `(bytes b "abc")` with `storeI8`/`loadI8` compiles and runs exit 90; static data symbol is writable in this host build |

**Reader enumeration status.** Because this arc adds no compiler type,
builtin, form, or prelude helper, there is no new compiler reader to add.
The baseline reader sites below remain unchanged and are recorded so a later
tier that adds a compiler surface re-derives the enumeration against this
baseline:

| category | baseline sites in `talma_m8/src/compiler.talma` |
|---|---|
| Type / CoreType | `Type` data `:730`; `CoreType` data `:743` |
| parsing | `parseUnit:1541`; `parseExpr`/`parseUnitGo` around `:1474`, `:1544`; `parseType:2754`; `parseTypeIdent:2759`; `parseFnTypeForm:2775` |
| header collection | `collectHeader:3024`; `collectHeaderGo:3031`; `expandDataDecls:2010` |
| elaboration | `elaborate:3755`; `elaboratePass1:3760`; `elaboratePass2:3766`; `elaborate` generic/mono consumers around the same section |
| type checking | `typeCheck:6555`; `typeCheckGo:6560` |
| monomorphization | `monoForms:10406`; template collection and mangling around `:9570-10420` |
| literal lowering | `lowerStringLits:2523`; `lowerStringLitsGo:2505`; `lexStringStep:1351`; `bufPushDec:971`; `bufPushDecGo:978` |
| prelude scans | `formsUseString:2555`; `formsUseView:2591`; `formsUseS3:2629`; `formsUseFmt:2661`; `injectRcPrelude:2295`; `mergePreludeForms:2299` |
| drop synthesis | `synthVariantDropChain:2096`; `synthDropBody:2187`; `synthDropWalker:2235`; `appendDropWalkers:2312`; `buildDropCall:5318`; `tyIsDropTracked:5299`; `isHeapTypeName:1628` |
| reuse/transmute | `buildTransmuteSet:4778`; `buildTransmuteStores:5156` |
| lookup/reference collection | `collectRefs:7554`; `collectRefsCases:7652`; `collectRefsArgs:7659`; `emitFnDecls:7895` |
| emission | `emitProgram:9505`; `emitTuple:8244`; `emitHeaderStores:8318`; `emitPayloadStores:8306`; `tagOf:3877`; `readFieldBase:3865`; `emitFieldBase:3866`; `vtTypeTag:4415` |
| entry | `main:12074` |

Mirror-hunt check: the synthesizers this arc exercises (`expandDataDecls`,
`monoForms`, `synthDropWalker`, and the prelude scans) have no paired new
recognizer because collection cells are ordinary data cells and collection
modules use existing forms. The fixed point stays blind because the compiler
source does not import or mention the new modules. Falsifier for "no compiler
reader changed": any required diff to `talma_m8/src/compiler.talma` or any
emitted `.clif` difference between parent and child on the same source.

### 2.6 Inherited gate coupling and the new library root

Measured and derived facts:

- `talma_m8/check-step.sh:5859-5861` computes
  `M8MOD=$(ls "$ROOT/talma_stdlib/lib/std" | sort | tr '\n' ' ')` and requires
  the exact string
  `"args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma "`.
  The baseline `ls` output matches that string exactly. Adding any file to
  `talma_stdlib/lib/std/` changes `M8MOD` and fails M8c.
- `talma_m8/check-step.sh:3534-3545` forbids top-level `(use ...)`, and
  `(extern|externData|malloc|free|data)` declarations in `bytes.talma` and
  `path.talma`.
- `talma_m8/check-step.sh:4048-4099` asserts exact `std/sys` and `std/io`
  export lists, externs, absence of data forms, and exact scratch-byte counts.
- `talma_m8/check-step.sh:4330-4355` asserts exact `std/env` export list,
  extern, absence of forbidden declarations, and exact scratch byte count.
- `talma_m8/check-step.sh:4668-4714` asserts exact `std/stat` export list,
  externs, one `Stat` data declaration, data layout, and exact scratch sizes.
- `talma_m8/check-step.sh:5218-5255` asserts exact `std/dir` export list,
  externs, absence of data/malloc/free, and exact scratch size.
- Each early tier's gate tests fault arms by mutating a scratch copy of the
  module with `sed` and rebuilding the fixture (`:3318`, `:3587-3589`,
  `:4300-4302`, `:4637-4639`, `:5147-5149`), so the old modules' source text is
  also load-bearing for those arms.

Derived consequence: any modification to an existing `std/*.talma` file or any
new file in `talma_stdlib/lib/std/` breaks inherited m8 gates without touching
the feature under test. The proposal therefore fixes the module root for item
3 at `talma_collections/lib/std/`, leaving `talma_stdlib/lib/std/`
byte-identical to the measured baseline hashes in §2.1. New tier test commands
pass both roots, for example `M8 -I talma_collections/lib -I
talma_stdlib/lib root.talma`; `talma_build.sh` already appends the default
`talma_stdlib/lib` root after user `-I` roots. The two-root probe in §2.5 shows
a new module in root A importing `std/io` from root B, exit 0/49.

Falsifier for the inherited-gate preservation claim: any inherited gate
reports a changed module set, export set, extern set, byte declaration, or
fault-arm `sed` match when only new-root modules are added; any old
`std/*.talma` hash differs from §2.1.

---

## 3. Decisions

### 3.1 Cell layout constants and shared constraints

All collection and error types are ordinary `data` declarations compiled by
the existing monomorphizer and `expandDataDecls`. No `CoreType`/`Type`
variant is added, no compiler source changes, and no existing String/View/Stat
cell shape changes. The A4 header remains 16 bytes with payload at `base+16`;
each field is an 8-byte slot. Every new module containing a `data` form
declares `(extern "malloc" ((size i64)) ptr)` (F3), and any module that calls
`free`, `memcpy`, or `exit` declares the corresponding libc extern; identical
extern declarations deduplicate through the module loader. No new `ptr` field
drop rule is added: a `ptr` field holds an unowned raw pointer and the
synthesized walker frees only the cell.

The collection cells below are ordinary data cells. Their `ptr` fields are not
dropped (F3). The cell itself is refcounted and freed by its synthesized drop
walker; backing stores are freed by explicit library calls (`arrFree`,
`bufFree`). This matches the existing `std/io`/`std/dir` caller-owned handle
convention.

**Measured T18 limitation for single-variant nonrecursive cells.** The
unchanged c2 compiler does not fire T18 same-variant reuse on the settled
`Array` or `Buffer` cells. In the `talma_c3` STOP reproducer
(`talma_c3/test/arr_rebuild.talma`, function `arrRebuild` matching `MkArray` and
reconstructing `mkArray len cap data`), compilation through the c2 seed
emitted 0 `store.i64` in `arrRebuild`, retained the `MkArray` constructor call,
and emitted `talmaIncRc` on the parameter; the same shape for `MkBuffer`
emitted 0 `store.i64` with `MkBuffer` retained. Mechanism: A4 match lowering
emits the tag read `(loadI32 (isub (tVar g) 4))` (`emitTagReadTerm` at
`talma_m8/src/compiler.talma:4467`); `paramEscapesFix`'s `TSwitch` arm
(`:4180`) skips the scrutinee walk only when `isImmediateTagExpr` (`:5669`)
accepts it, and `isImmediateTagExpr` matches only the R1 immediate-aware `TIf`
shape `(if (iand t 1) (ishr t 1) (getField t 0))`. The unknown
`loadI32`/`isub` builtins fall to `paramEscapesFixArgsAny`, which scores the
bare tag-read variable as escaping; `calleeParamEscapes` is then 1 and
`defnConsumeTransfers` (`:4525`) rejects the transfer. Collection cells are
not reused by T18 in this arc; reuse for these cells is deferred to a
compiler/reuse tier with the trigger in §8. The recursive `Lst` control
(`talma_tier18/test/reuse/reuse_fires_clean.talma`) through the same seed
still emits 2 `store.i64` in `mapId` and exits 7; T18 still fires on recursive
`Lst`, and the limitation is the single-variant nonrecursive shape and A4
tag-read classification.

### 3.2 Arrays

**Decision.** `Array` is a non-generic library `data` type with `i64`
elements:

```
(data Array (MkArray (len i64) (cap i64) (data ptr)))
```

Cell size is 40 bytes (16 header + three 8-byte fields). Backing storage is a
libc `malloc` block of `cap * 8` bytes; each element is an 8-byte `i64` slot
loaded/stored with `loadI64`/`storeI64`. Element width is fixed at 8 bytes;
`i8`/`i32` callers convert at the boundary. `len` and `cap` are `i64`.

Exports in `std/array`:

| export | signature | behavior |
|---|---|---|
| `arrNew` | `(cap i64) -> Array` | `cap < 0` or `cap > 1152921504606846975` (slot count keeping `cap * 8` in `i64`) traps `exit 136`; `cap == 0` returns a 40-byte cell with `data = 0` and allocates no backing; `cap > 0` allocates the 40-byte cell and `cap * 8` backing bytes (two allocations) |
| `arrLen` | `(a Array) -> i64` | returns `len`; no allocation |
| `arrCap` | `(a Array) -> i64` | returns `cap`; no allocation |
| `arrGet` | `(a Array) (i i64) -> i64` | checks `0 <= i < len`, traps `exit 136` before any load on violation; returns the 8-byte slot value; no allocation |
| `arrSet` | `(a Array) (i i64) (v i64) -> Array` | checks `0 <= i < len`, traps `exit 136` before any store on violation; writes the slot and returns the same handle; no allocation |
| `arrPush` | `(a Array) (v i64) -> Array` | checks `len < 1152921504606846975` else traps `exit 136` before `len+1` (overflow-safe); if `len < cap`, writes slot `len` and returns a new 40-byte cell with `len+1` (one cell allocation; old cell dropped by RC); if full, uses `candidate = if cap > 576460752303423487 then 1152921504606846975 else cap * 2`, then `newCap = max(8, candidate, len + 1)` (never multiplying past the slot limit; `len + 1` already checked), allocates `newCap * 8` bytes, copies `len * 8` bytes with `memcpy`, frees the old backing when non-null, writes the new element, and returns a new 40-byte cell with `len+1`, `newCap`, new pointer (one cell allocation, one backing allocation, one `free`) |
| `arrFree` | `(a Array) -> i64` | if `data != 0`, calls libc `free(data)`; returns `0`; does not free the 40-byte cell (RC drop does that when the cell dies) and does not touch elements |

**Capacity growth and overflow-safe checks.** Full arrays grow by doubling
with a floor of 8 slots and an exact fit only when `len + 1` exceeds the
doubled value. Starting from `cap == 0`, the first push allocates 8 slots.
`arrNew` checks `cap > 1152921504606846975` before `cap * 8`; `arrPush`
checks `len >= 1152921504606846975` before `len + 1`, and checks
`cap > 1152921504606846975 / 2` before doubling so `cap * 2` never overflows
`i64`. Every overflow check traps `exit 136` before allocation or address
arithmetic.

**Element RC/drop.** Elements are `i64` only. The array performs no element
inspection, no refcount increment, and no element drop. Drop-tracked element
types (`String`, `StringView`, `DataType`, `FnType`) are not supported in
`Array`; a caller stores plain `i64` keys, indices, counts, or offsets, and
keeps owned values in an ordinary `data` container or a buffer. `arrFree`
frees the backing store and nothing else. If a named tool needs drop-tracked
element arrays, that is a later decision with its own tier and reader
enumeration; currently `tajq` JSON arrays can be represented with existing
generic data lists or with `Map` values, and `tadu` sorts `i64` keys/indices.

**Ownership and aliasing.** An `Array` handle is a single-owner mutable handle:
`arrSet` mutates the shared backing store, `arrPush` may replace the backing
store, and `arrFree` frees it. The library does not enumerate aliases or
inspect the refcount. Using an old handle after a mutating or freeing call
through another alias is outside the contract; this is the same rule as
`std/io` file descriptors and `std/dir` handles, and it is enforced by gates
for linear use only. Gates do not claim safety for aliased mutation or double
free. No raw backing pointer is exported, so no raw pointer can be retained
across calls.

**Rejected alternatives.** (a) Compiler-native `Array` with element type and
automatic element drop: rejected because it requires `CoreType`/`Type`,
`parseType`, emit, drop synthesis, reuse, and prelude changes plus a reader
enumeration, and no item-3 tool needs drop-tracked elements. (b) Fixed-size
array only: rejected because `tadu` needs to append an unknown number of
entries and `std/buffer` shares the shape. (c) `(len, ptr)` without `cap`:
rejected because growth needs capacity and a long array would copy on every
push. (d) Generic `(Array A)` with caller-managed element lifetime: rejected
because a generic `arrGet`/`arrSet` would store drop-tracked values in raw
`i64` slots without increments, causing leaks or use-after-free; restricting
to `i64` makes the omission explicit. (e) Giving `ptr` fields a drop rule to
free backing stores automatically: rejected because F3 shows the classifier is
shared with every existing `ptr` field and changing it has a compiler-wide
blast radius; explicit free is local to the library.

### 3.3 Growable byte buffers

**Decision.** `Buffer` is a library `data` type with the same three-field
shape as `Array`:

```
(data Buffer (MkBuffer (len i64) (cap i64) (data ptr)))
```

Cell size is 40 bytes. Backing storage is `cap` bytes of libc `malloc` memory.
Bytes are arbitrary 0..255; no UTF-8 invariant is imposed on the backing store.
Exports in `std/buffer`:

| export | signature | behavior |
|---|---|---|
| `bufNew` | `(cap i64) -> Buffer` | `cap < 0` or `cap > 4294967287` traps `exit 136`; `cap == 0` returns cell with `len = 0`, `cap = 0`, `data = 0` (one allocation); `cap > 0` allocates cell and `cap` backing bytes (two allocations) |
| `bufEmpty` | `() -> Buffer` | shorthand for `bufNew 16`; cell plus 16-byte backing (two allocations) |
| `bufLen` | `(b Buffer) -> i64` | returns `len`; no allocation |
| `bufCap` | `(b Buffer) -> i64` | returns `cap`; no allocation |
| `bufByte` | `(b Buffer) (i i64) -> i64` | checks `0 <= i < len`, traps `exit 136` on violation; returns byte as `i64` 0..255; no allocation |
| `bufSetByte` | `(b Buffer) (i i64) (v i64) -> Buffer` | checks index and `0 <= v <= 255`, traps `exit 136` on violation; writes the byte and returns the same handle; no allocation |
| `bufPushByte` | `(b Buffer) (v i64) -> Buffer` | checks `0 <= v <= 255` and `len < 4294967287` (else traps `exit 136` before `len+1`); grows if needed, writes at `len`, returns a new 40-byte cell with `len+1` (one cell allocation; growth adds one backing allocation and one `free`) |
| `bufAppendBytes` | `(b Buffer) (src ptr) (n i64) -> Buffer` | `n < 0` traps `exit 136`; `n == 0` is a no-op returning a new cell with the same fields; `n > 0` requires `src != 0` else traps `exit 136`; checks `n > 4294967287 - len` (overflow-safe; no `len + n` computed first) and traps `exit 136`; grows once for `len + n` (now known <= max) if needed, copies arbitrary bytes with `memcpy`, no UTF-8 validation; returns a new cell |
| `bufAppendString` | `(b Buffer) (s String) -> Buffer` | copies `stringLen s` bytes with `stringByte` into the buffer without UTF-8 revalidation (the source `String` is already validated at its boundary); returns a new cell |
| `bufFromString` | `(s String) -> Buffer` | allocates a cell and backing of `max(16, stringLen s)` bytes (two allocations for `len > 0`, or a 16-byte backing for empty), copies the String bytes, returns a Buffer |
| `bufClear` | `(b Buffer) -> Buffer` | returns a new 40-byte cell with `len = 0` and the same `cap`/`data`; retains capacity, no backing allocation |
| `bufToBytes` | `(b Buffer) (out ptr) (cap i64) -> Result i64 Error` | copies `len` arbitrary bytes into caller buffer; `out == 0` or `cap < 0` -> `Err InvalidArgument`; `cap < len` -> `Err InsufficientCapacity` with no partial write; success `Ok len`; no UTF-8 validation |
| `bufCopyRange` | `(b Buffer) (off i64) (n i64) (out ptr) (cap i64) -> Result i64 Error` | precheck order: `off < 0` or `n < 0` -> `Err OutOfRange`; `off > len` -> `Err OutOfRange`; `n > len - off` -> `Err OutOfRange` (overflow-safe subtraction, no `off + n`); `out == 0` or `cap < 0` -> `Err InvalidArgument`; `cap < n` -> `Err InsufficientCapacity` with no partial write; copies `n` arbitrary bytes; success `Ok n` |
| `bufToString` | `(b Buffer) -> Result String Error` | if `len > 4294967287` -> `Err SizeLimit`; if `bytesValid(data, len) != 1` -> `Err InvalidUtf8` with no String allocated; otherwise calls `stringCopy(data, len)` and returns `Ok s` (one `24 + len` String cell); no partial output on error |
| `bufFree` | `(b Buffer) -> i64` | if `data != 0`, calls libc `free(data)`; returns `0`; does not free the 40-byte cell (RC drop does); consume-once contract |

**Growth policy and overflow-safe checks.** All 64-bit arithmetic checks run
before addition or multiplication. Callers that append check
`n > 4294967287 - len` (or `len >= 4294967287` for one byte) and trap
`exit 136` before computing `len + n` or `len + 1`. When `len + need > cap`,
the growth uses `candidate = if cap > 2147483643 then 4294967287 else cap * 2`
(so `cap * 2` never overflows), then `newCap = max(16, candidate, len + need)`;
if `newCap > 4294967287` the operation traps `exit 136` before allocation. The
growth allocates `newCap`, copies `len` bytes (`memcpy`), frees the old pointer
when non-null, and returns a new cell. Growth from a 16-byte initial capacity
doubles while below the exact needed length. `bufClear` retains capacity for
reuse; `bufFree` releases storage; a later `bufNew` allocates fresh storage.
`bufFromString` checks `stringLen s > 4294967287` before allocation and traps
`exit 136`; String cells are below that cap by construction.

**UTF-8 boundary and arbitrary bytes.** Buffer operations `bufPushByte`,
`bufSetByte`, `bufAppendBytes`, `bufCopyRange`, and `bufToBytes` accept and
return arbitrary bytes with no validation. `bufAppendString` and
`bufFromString` copy bytes from an already valid `String` and do not
revalidate. The only conversion from arbitrary bytes to `String` is
`bufToString`, which validates the whole range with the existing s3
`bytesValid` builtin (rejecting overlong, surrogate, truncated, and invalid
lead bytes per the strings model) and returns `Err InvalidUtf8` on failure
without trapping or allocating a String. A successful `bufToString` copies
bytes into a new immutable String cell; zero-copy aliasing of a mutable Buffer
as a String is excluded.

**Explicit free, leak freedom, and reuse.** The synthesized drop walker for
`Buffer` frees only the 40-byte cell because the backing field is `ptr` (F3).
Leak freedom holds for programs that call `bufFree` once on each owned Buffer;
a missing call leaks the backing store, which the malloc/free interposer
observes as `LIVE > 0`. The `c2` gate has a positive loop with `bufFree` that
requires `MALLOC == FREE` and `LIVE == 0`, and a fire-on-fault arm that removes
the free in a scratch copy and requires `LIVE > 0`. Valgrind observes invalid
accesses and definite leaks but not RC imbalance; the interposer observes
malloc/free counts but does not attribute a leak to a field. No raw backing
pointer is exported; `bufToBytes` and `bufCopyRange` copy into caller-owned
buffers, so no pointer into the buffer is retained across calls. `bufClear`
reuses capacity. The measured T18 limitation in §3.1 applies to `Buffer` as
well: a `bufRebuild` match that reconstructs `MkBuffer` through the c2 seed
emitted 0 `store.i64` in `bufRebuild` and retained the `MkBuffer` constructor
call, because the single-variant nonrecursive `MkBuffer` cell reaches the same
A4 tag-read classification. No fired `Buffer` reuse is claimed in this arc;
`Buffer` reuse has the same compiler/reuse owner and trigger in §8. `String`
cells are not transmuted into or from `Buffer` cells.

**Rejected alternatives.** (a) Compiler-native buffer cell with automatic
backing-store drop: rejected because it requires a new type or a `ptr` drop
rule, which changes existing `ptr` semantics and compiler readers; no item-3
tool requires automatic drop over explicit free and the `std/io`/`std/dir`
caller-owned handle convention already uses explicit close/free. (b) Fixed
caller buffer only: rejected because `tadu` output and `tajq` parsing need
unknown-length byte construction. (c) A `String` builder that appends to an
immutable cell: rejected because String cells are fixed `24 + len`; Buffer plus
`bufToString` serves the builder need without changing String layout. (d)
Exporting `bufData` as a raw pointer: rejected because the stdlib boundary
prohibits raw pointer retention across calls and exposes mutable bytes as an
unchecked pointer. (e) Buffers with a UTF-8 invariant on every write: rejected
because paths, argv, and general byte streams carry arbitrary non-UTF-8 bytes
(the item 2 fixtures and F2 demonstrate this); validation belongs at the
String boundary.

### 3.4 Maps and sets

**Decision: generic persistent AVL trees keyed by a caller comparator, not
hash tables.**

**Key domain and comparison.** `Map` and `Set` are generic over key type `K`
(and value type `V` for `Map`). Hashing is not used. Equality and ordering are
defined by a caller-supplied comparator parameter `cmp : (FnType (K K) i64)`
that returns a negative number when the first key is less, `0` when equal, and
a positive number when greater. `std/compare` exports:

- `cmpI64 (a i64) (b i64) -> i64`: numeric comparison, `-1`/`0`/`1`.
- `cmpBytes (a ptr) (aLen i64) (b ptr) (bLen i64) -> i64`: unsigned byte
  lexicographic comparison, shorter prefix less when equal up to its length.
- `cmpString (a String) (b String) -> i64`: byte lexicographic comparison of
  the UTF-8 bytes via `stringLen`/`stringByte`; equal strings compare `0`.

The comparator contract is a total order on the key domain: irreflexive for
non-equal, antisymmetric, transitive, and consistent across calls. `cmp == 0`
is key equality. A violation is a caller contract error; it can make lookup
miss or replacement ambiguous, but the AVL rotation invariant remains a
structural balance invariant and does not become memory-unsafe. Comparators
compose in source with lambdas, for example a `(dev, ino)` pair comparator
built from two `cmpI64` calls; `FnType` parameters in generic definitions were
measured in §2.5. Because a bare top-level function name is not a first-class
value under the current surface (measured `unbound variable`), comparator
arguments are passed as `(fn ((a K) (b K)) i64 ...)` lambda values that call
`cmpI64`/`cmpBytes`/`cmpString` or compare pair fields.

All four Map functions and three Set functions are generic `defn` templates
declared with their type parameters in the name position, for example
`(defn (mapLookup K V) ((m (Map K V)) (k K) (cmp (FnType (K K) i64)))
(Option V) ...)`, and called with explicit type arguments before value
arguments, for example `(mapLookup String i64 m k cmp)`. `std/map` imports
`std/option` for `Option`; comparator values are supplied by the caller (for
example lambdas calling `std/compare` functions).

**Map shape and operations.** `std/map` declares distinct variant names
`MapEmpty` and `MapNode`:

```
(data (Map K V)
  (MapEmpty)
  (MapNode (key K) (val V) (left (Map K V)) (right (Map K V)) (height i64)))
```

`MapEmpty` is a nullary constructor of a recursive type and follows the
existing R1 immediate representation (no cell allocation when it is a value);
its synthesized constructor is `mapEmpty`. `MapNode` is a five-field cell of
56 bytes (16 header + five 8-byte slots); its synthesized constructor is
`mapNode` and its synthesized accessors are `mapNodeKey`, `mapNodeVal`,
`mapNodeLeft`, `mapNodeRight`, and `mapNodeHeight`. A map owns its key and
value through the ordinary data-field drop chain; the measured
`%talmaDropMap$String$i64` walker drops the `String` key with
`%talmaDropString` and recursively drops `left` and `right` maps, and the
synthesized and prelude RC rules increment/drop shared subtrees. Exports:

| export | signature | behavior |
|---|---|---|
| `mapLookup` | `(m (Map K V)) (k K) (cmp (FnType (K K) i64)) -> (Option V)` | walks the tree comparing `k` with each node key; returns `(some V v)` when equal, `(none V)` when absent; O(height) comparisons; no mutation; allocates only the returned Option cell(s) (Option layout in §3.6) |
| `mapInsert` | `(m (Map K V)) (k K) (v V) (cmp (FnType (K K) i64)) -> (Map K V)` | persistent AVL insertion; when key exists, replaces the value and keeps the existing key, returning a new map path (old map remains valid; the new `k` value is dropped when its scope ends); when absent, adds a node and rebalances; path-copy allocates O(log n) nodes; keys and values are owned by the returned tree; old tree cells drop by RC |
| `mapRemove` | `(m (Map K V)) (k K) (cmp (FnType (K K) i64)) -> (Map K V)` | persistent AVL deletion with rebalancing; removing an absent key returns the input map unchanged with no new nodes; removing a present key returns a new path and drops the old key/value when the old tree is no longer shared |

No `mapSize`, `mapKeys`, fold, iteration, or clear export is added; no named
tool in item 3 requires them. Iteration order guarantee: any in-order
traversal of the returned tree (available because the exported `data` unit
exposes `MapEmpty`/`MapNode`) yields keys in ascending comparator order. Insertion
and removal do not preserve insertion order; the internal tree shape is not
part of the API contract. JSON objects are unordered under RFC 8259; `tajq`
does not require insertion-order iteration in item 3. `Map` lookup/remove
failure paths are `(none V)` / unchanged map for a missing key; there is no
recoverable error for a comparator contract violation and libc allocation
failure is not checked (same as every existing data constructor under the
memory cap).

**Set shape and operations.** `std/set` declares distinct variant names
`SetEmpty` and `SetNode`:

```
(data (Set K)
  (SetEmpty)
  (SetNode (key K) (left (Set K)) (right (Set K)) (height i64)))
```

`SetEmpty` is immediate for this recursive type; its synthesized constructor is
`setEmpty`. `SetNode` is a four-field cell of 48 bytes (16 header + four
8-byte slots); its synthesized constructor is `setNode` and its accessors are
`setNodeKey`, `setNodeLeft`, `setNodeRight`, and `setNodeHeight`. Keys are
owned and dropped through the existing drop chain. Exports:

| export | signature | behavior |
|---|---|---|
| `setContains` | `(s (Set K)) (k K) (cmp (FnType (K K) i64)) -> i64` | `1` when the key is present, `0` when absent; O(log n) comparisons; no allocation |
| `setInsert` | `(s (Set K)) (k K) (cmp (FnType (K K) i64)) -> (Set K)` | persistent AVL insertion; duplicate key returns the input set unchanged with no new nodes and retains the existing key; absent key adds a node path of O(log n) new nodes; owns key |
| `setRemove` | `(s (Set K)) (k K) (cmp (FnType (K K) i64)) -> (Set K)` | persistent AVL deletion; absent key returns the input set unchanged; present key returns a new path and drops the key when unshared |

Set iteration order is ascending comparator order by in-order traversal. No
other set operations are added. The distinct variant, constructor, and
accessor names let a single root import both `std/map` and `std/set` without
an import collision; the §2.5 both-import probe compiles and runs exit 41,
while the prior identical `Empty`/`Node` names are recorded there as the
before-failing compile error. Map and Set modules both import `std/option`
for their `Option` return values and export only their own type and function
names; imported data export units remain qualified at module resolution, so
`Option` is imported once at the root and no Map/Set collision occurs.

**Hash-table alternative, rejected.** A hash table would need a hash function
and equality callback, collision resolution, a load factor, growth with
rehashing, and a representation that stores entries in raw backing storage
where drop-tracked keys/values would face the F3/array element drop problem.
No item-3 tool has a measured need for expected `O(1)` lookup; the plan
explicitly forbids general-purpose features without a named tool need
(`docs/TOOL_LANGUAGE_PLAN.md:155-158`). Ordered AVL trees give deterministic
worst-case `O(log n)` operations, automatic RC drop of generic keys/values,
and no hash/equality duplication. If a phase-2 `tadu` or `tajq` measurement shows
tree cost blocks its comparison, a hash map is a later proposal with the
workload measurement and its own representation decision; it is not pre-built
here. The rejected table's load factor, collision rule, and growth policy are
therefore recorded as not applicable to the chosen tree map, not left
unspecified.

**Set tool requirement.** `setInsert`/`setContains`/`setRemove` are required by
`tadu`'s directory-walk path if the phase-2 workload counts hard-linked files
once (a membership test on the `(device, inode)` key; GNU `du` documents one
count per hard-linked file by default) and by duplicate-key detection in
`Map`/JSON work if needed. This is a derived requirement, not a measured
workload: the falsifier is a phase-2 `tadu` workload definition that excludes
hard-link counting and never needs key membership, in which case `Set` still
remains the minimal generic membership module named by the plan's "maps and
sets" (`docs/TOOL_LANGUAGE_PLAN.md:81`) with no operations beyond the three
above. `Map` has a direct named requirement from `tajq` JSON objects (`phase 1
item 5` JSON serializer/parser, `docs/TOOL_LANGUAGE_PLAN.md:86-88`, `tajq` as a
phase-2 target `:213`) and from `tadu`'s entry aggregation if it groups by path.

### 3.5 Sorting

**Decision.** `std/sort` provides in-place heapsort over `Array`:

- `sortI64 (a Array) -> Array`: sorts all `len` `i64` elements ascending by
  signed numeric value. Returns the same handle after mutating the array
  slots; no allocation.
- `sortBy (a Array) (cmp (FnType (i64 i64) i64)) -> Array`: sorts using a
  caller comparator with the same `<0`, `0`, `>0` contract as §3.4; returns the
  same handle; no allocation.

**Comparator and stability.** `sortBy` treats comparator `0` as equal; for
distinct equal comparisons the resulting order is unspecified because heapsort
is not stable. Elements are bare `i64` values with no attached payload, so
stability across equal values is indistinguishable for `sortI64`; for
`sortBy` on indices/keys with associated payloads, callers that need a
deterministic order add a tie-break to the comparator (for example size then
path position or entry index). No named tool requires stability for equal
comparator results; if one later does, a stable sort is a separate proposal.

**In-place, ownership, and complexity.** The sort reads and writes only the
existing `Array` backing store; elements are not moved between owners, no
element is created or dropped, and no temporary allocation is required. The
array handle remains owned by the caller and unchanged. Worst-case time is
`O(n log n)` comparisons and slot accesses (binary heap build `O(n)` plus
`n log n` sift-down), extra space `O(1)` scalar state, and allocation count 0.
`n = 0` and `n = 1` return without comparison.

**`tadu` sorting requirement.** `talma_m8` and item 2 supply directory
traversal and stat; `docs/TOOL_LANGUAGE_PLAN.md:210-211` names `tadu` as
"Directory traversal, stat, sizes, sorting, and output." `tadu` therefore needs
to order directory entries by at least size and path/name for its output and
tie-break; sorting an `Array` of `i64` keys or indices with a caller
comparator supplies that ordering without copying entry payloads. The
phase-2 `tadu` tier owns the exact output modes, workloads, peer baseline, and
thresholds (`:218-224`); this arc supplies the sort primitive and makes no
performance claim about it. Falsifier for the sorting claim: a `tadu` output
mode that needs a sort key not representable by an `i64` index/key plus a
comparator over accessible data, or a phase-2 `tadu` comparison that requires a
stable or `O(n)` allocation sort not provided here; then the missing sort
shape is named and brought back as a proposal.

**Rejected alternatives.** Merge sort requires an `O(n)` auxiliary buffer and
extra allocation, which the named workloads do not need; quicksort has
`O(n^2)` worst case without an introsort fallback; insertion sort is `O(n^2)`
on sorted/reverse entries; library sort over a generic element array would
need drop-tracked elements or raw pointer payloads. Heapsort has worst-case
`O(n log n)` and constant extra space, so it is chosen.

### 3.6 `Result`, `Option`, `Error`, and the error-channel migration

**Decision: ordinary generic `data` types under the existing monomorphizer,
not compiler types.** The probes in §2.2, §2.5 compile and run generic
`Option`/`Result`, cross-module exports, and drop walkers with no compiler
change. Modules live in the new root `talma_collections/lib/std/`:

- `std/option`: `(data (Option A) (Some (v A)) (None))`; type parameter order
  `(Option A)`; variant pattern names `Some`/`None`; constructor function
  names `some`/`none` (`synthCtorName` lowercases the first character).
- `std/result`: `(data (Result A E) (Ok (v A)) (Err (e E)))`; type parameter
  order `(Result A E)` (value type first, error type second); pattern names
  `Ok`/`Err`; constructor functions `ok`/`err`.
- `std/error`: `(data Error (IoError (errnoValue i64)) (InvalidArgument)
  (EmbeddedNul) (InvalidHandle) (OutOfRange) (InsufficientCapacity)
  (InvalidUtf8) (SizeLimit))`; pattern names as written; constructor functions
  `ioError`, `invalidArgument`, `embeddedNul`, `invalidHandle`, `outOfRange`,
  `insufficientCapacity`, `invalidUtf8`, `sizeLimit`.

All three modules declare `(extern "malloc" ((size i64)) ptr)` to satisfy F3.
Generic mangling is the existing P1a/P1b mangling: measured local names
include `Option$i64`, `Result$i64$i64`, `Map$String$i64`, and constructors
`some$i64`, `none$i64`, `ok$i64$i64`, `err$i64$i64`; type parameters are
uppercase-start single identifiers accepted by `errMonoTplParam`. Across
modules the loader's module prefix composes with the `$` separators; the
both-import probe in §2.5 emitted `D$$std_2fmap$$mapInsert$i64$i64`,
`D$$std_2fmap$$mapLookup$i64$i64`, `v$$std_2fmap$$MapNode$i64$i64Key`, and
`v$$std_2fset$$SetNode$i64Key` with no collisions. Exported data
units include type, variants, synthesized constructors/accessors, and pattern
names as one unit; `(export Option)` exports `Some`/`None` and their
constructors, and exporting them again is a duplicate-export error (measured).
Variant/constructor names collide with a user's local top-level names or
another import at module resolution, with the measured error `import name
collides with local or earlier import: <name>`; collision is a compile error,
not silent shadowing. A user program that does not import the stdlib module
may declare its own `Option`/`Result` (measured).

**Measured layout.** From the emitted `.clif` of the probe in §2.2:
`Option$i64` `None` allocates a 16-byte cell (rc header plus zero fields),
`Some$i64` allocates 24 bytes (one 8-byte slot); `Result$i64$i64` `Ok` and
`Err` each allocate 24 bytes (one field). `Error` follows the same data-cell
rule: nullary variants (`InvalidArgument`, etc.) are 16-byte cells and
`IoError` is 24 bytes. Non-recursive nullary ADTs are not immediate under the
current R1 rule, which applies to no-field constructors of recursive types.
This is a measured layout fact, not a claim that error construction is free.

**Error representation.** The structured `Error` ADT carries the error kind
and, for OS failures, the errno value in `IoError (errnoValue i64)`. `lastError`
and the errno constants in `std/sys` remain available and are read by wrappers
immediately after the underlying libc operation. Non-OS validation failures
use distinct variants. This preserves the distinctions in the current channel:

- unset environment variable -> `Ok None`; set-empty -> `Ok (Some 0)`;
  nonempty value -> `Ok (Some n)` in `envGetIntoR` (and `Ok None`/`Ok (Some
  ptr)` in `envGetR`).
- `readOnceR` returns `Ok 0` at EOF (and for a zero-capacity read, which the
  current primitive also cannot distinguish from EOF) and `Err` for an error.
- `dirNextIntoR` returns `Ok None` at end-of-directory and `Err` for error.
- invalid handles -> `Err InvalidHandle` for `dirNextIntoR`, `dirCloseR`,
  `closeFdR`, and for invalid fd prechecks in `readOnceR`/`writeAllR`.
- insufficient capacity -> `Err InsufficientCapacity` with no partial write.
- invalid path bytes with embedded NUL -> `Err EmbeddedNul` where the wrapper
  pre-validates (path functions and `open*`/`dirOpen` prevalidation); where an
  old sentinel conflated cases, the mapping table records the exact grouping.
- partial writes: `writeAllR` delegates to the existing `writeAll`, which
  loops over partial writes, retries `EINTR`, and treats zero progress as
  error; success is `Ok 0`, failure is `Err (IoError lastError)`. The current
  channel does not expose the number of bytes written before a failure or a
  distinct zero-progress code; the wrapper preserves that limit and records it
  as a carried limitation rather than inventing a new field. `writeAll` and
  `writeAllR` both write the same bytes on success.

**Parallel wrappers, not signature replacement.** Existing `std/*` modules
keep their names, signatures, bodies, and exports unchanged. The new module
`std/fallible` imports `std/option`, `std/result`, `std/error` and the old
`std/args`, `std/bytes`, `std/io`, `std/env`, `std/path`, `std/stat`, `std/dir`,
`std/sys` modules and exports the wrappers below. Consumers that pattern-match
a result import `std/result`/`std/option`/`std/error` as well; `std/fallible`
does not re-export them to avoid duplicate-import name collisions.

| old export | old sentinel/status | new wrapper | new return type | sentinel mapping |
|---|---|---|---|---|
| `argCount` | `-2` | `argCountR` | `Result i64 Error` | `-2` -> `Err InvalidArgument`; success -> `Ok argc` |
| `argInto` | `-2`, `-1`, `-3` | `argIntoR` | `Result i64 Error` | `-2` -> `Err InvalidArgument`; `-1` -> `Err OutOfRange`; `-3` -> `Err InsufficientCapacity`; success -> `Ok len` |
| `stringToBytes` | `-1`, `-2` | `stringToBytesR` | `Result i64 Error` | `-1` -> `Err InvalidArgument`; `-2` -> `Err InsufficientCapacity`; success -> `Ok n` |
| `readOnce` | `-2`, `-1`; `0` EOF | `readOnceR` | `Result i64 Error` | precheck invalid fd -> `Err InvalidHandle`; `-2` cap/buf -> `Err InvalidArgument`; `-1` -> `Err (IoError lastError)`; `0` -> `Ok 0`; success -> `Ok n` |
| `writeAll` | `-2`, `-1`; `0` complete | `writeAllR` | `Result i64 Error` | precheck invalid fd -> `Err InvalidHandle`; `-2` n/buf -> `Err InvalidArgument`; `0` -> `Ok 0`; `-1` -> `Err (IoError lastError)` (zero-progress limitation recorded) |
| `openRead` | `-2`, `-3`, `-1` | `openReadR` | `Result i64 Error` | prevalidate: null path or `len < 0` -> `Err InvalidArgument`; embedded NUL -> `Err EmbeddedNul`; `len > 4095` -> `Err InsufficientCapacity`; then call old: `-1` -> `Err (IoError lastError)`; success -> `Ok fd` |
| `openCreate` | `-2`, `-3`, `-1` | `openCreateR` | `Result i64 Error` | same prevalidation and mapping as `openReadR` |
| `openAppend` | `-2`, `-3`, `-1` | `openAppendR` | `Result i64 Error` | same prevalidation and mapping as `openReadR` |
| `closeFd` | `-1` | `closeFdR` | `Result i64 Error` | invalid fd precheck -> `Err InvalidHandle`; libc failure -> `Err (IoError lastError)`; `0` -> `Ok 0` |
| `envGet` | `0` for invalid/unset | `envGetR` | `Result (Option ptr) Error` | prevalidate name: null or `nameLen <= 0` -> `Err InvalidArgument`; embedded NUL -> `Err EmbeddedNul`; `nameLen > 4095` -> `Err InsufficientCapacity`; then call old: null result -> `Ok None` (unset); nonnull -> `Ok (Some ptr)` (set, including empty; pointer is libc-owned with the existing `envGet` lifetime) |
| `envGetInto` | `-2`, `-3`, `-1` unset, `0` empty, `>=1` value | `envGetIntoR` | `Result (Option i64) Error` | prevalidate: null name or `nameLen < 0` or `out == 0` or `cap < 0` or `nameLen == 0` -> `Err InvalidArgument`; embedded NUL -> `Err EmbeddedNul`; `nameLen > 4095` -> `Err InsufficientCapacity`; then call old: `-1` unset -> `Ok None`; `0` empty -> `Ok (Some 0)`; `>=1` -> `Ok (Some n)`; `-3` cap -> `Err InsufficientCapacity` |
| `pathJoin` | `-1`, `-2`, `-3` | `pathJoinR` | `Result i64 Error` | `-1` -> `Err InvalidArgument`; `-2` -> `Err EmbeddedNul`; `-3` -> `Err InsufficientCapacity`; success -> `Ok len` |
| `pathNormalize` | `-1`, `-2`, `-3` | `pathNormalizeR` | `Result i64 Error` | same mapping |
| `pathBase` | `-1`, `-2`, `-3` | `pathBaseR` | `Result i64 Error` | same mapping |
| `pathDir` | `-1`, `-2`, `-3` | `pathDirR` | `Result i64 Error` | same mapping |
| `pathToCString` | `-1`, `-2`, `-3` | `pathToCStringR` | `Result i64 Error` | same mapping |
| `statPath` | `Stat.status` `0`/`-1` | `statPathR` | `Result Stat Error` | prevalidate path null/negative -> `Err InvalidArgument`, embedded NUL -> `Err EmbeddedNul`, `len > 4095` -> `Err InsufficientCapacity`; libc failure -> `Err (IoError lastError)`; success -> `Ok Stat` (status 0 fields) |
| `lstatPath` | `Stat.status` `0`/`-1` | `lstatPathR` | `Result Stat Error` | same mapping |
| `dirOpen` | `-2`, `-3`, `-1` | `dirOpenR` | `Result i64 Error` | prevalidate: null path or `len < 0` -> `Err InvalidArgument`; embedded NUL -> `Err EmbeddedNul`; `len > 4095` -> `Err InsufficientCapacity`; then call old: `-1` -> `Err (IoError lastError)`; success -> `Ok handle` |
| `dirNextInto` | `-4`, `-2`, `-1` end, `-3`, packed `>=256` | `dirNextIntoR` | `Result (Option i64) Error` | precheck in order: `d <= 0` -> `Err InvalidHandle`; then `out == 0` or `cap < 0` -> `Err InvalidArgument`; then call old: `-1` -> `Ok None`; `-2` (now only readdir error) -> `Err (IoError lastError)`; `-3` -> `Err InsufficientCapacity`; packed -> `Ok (Some packed)` |
| `dirClose` | `-1`, `0` | `dirCloseR` | `Result i64 Error` | precheck `d <= 0` -> `Err InvalidHandle`; then call old: libc failure `-1` -> `Err (IoError lastError)`; `0` -> `Ok 0` |

**Wrapper precheck order (for conflated sentinels).** Where an old sentinel
conflates validation with a runtime failure, the wrapper performs these
checks in the listed order before calling the old function, so the
implementation and `talma_c7` tests are unambiguous. A precheck failure
returns `Err` without calling the old function or any libc operation.

1. `readOnceR`: (a) fd outside `[0, 2147483647]` (the `fdValid` rule in
   `io.talma:12-13`) -> `Err InvalidHandle`; (b) `cap < 0` or `buf == 0` ->
   `Err InvalidArgument`; (c) call old `readOnce`; `-1` -> `Err (IoError
   lastError)`; `0` -> `Ok 0`; positive -> `Ok n`.
2. `writeAllR`: (a) fd outside `[0, 2147483647]` -> `Err InvalidHandle`;
   (b) `n < 0` or `buf == 0` -> `Err InvalidArgument` (the old function
   rejects `buf == 0` even when `n == 0`); (c) call old `writeAll`; `0` ->
   `Ok 0`; `-1` -> `Err (IoError lastError)` (zero-progress limitation
   retained).
3. `openReadR`/`openCreateR`/`openAppendR`: (a) `path == 0` or `len < 0` ->
   `Err InvalidArgument`; (b) scan the first `len` bytes for NUL ->
   `Err EmbeddedNul`; (c) `len > 4095` -> `Err InsufficientCapacity`; (d)
   call old open wrapper; `-1` -> `Err (IoError lastError)`; success ->
   `Ok fd`. The precheck order matches `ioOpenPath:68-75` so combinations
   such as embedded NUL with `len > 4095` map to `Err EmbeddedNul`.
4. `closeFdR`: (a) fd outside `[0, 2147483647]` -> `Err InvalidHandle`;
   (b) call old `closeFd`; `-1` -> `Err (IoError lastError)`; `0` -> `Ok 0`.
5. `envGetR`: (a) `name == 0` or `nameLen <= 0` -> `Err InvalidArgument`;
   (b) scan `nameLen` bytes for NUL -> `Err EmbeddedNul`; (c) `nameLen >
   4095` -> `Err InsufficientCapacity`; (d) call old `envGet`; null ->
   `Ok None` (unset); nonnull -> `Ok (Some ptr)`.
6. `envGetIntoR`: (a) `name == 0` or `nameLen < 0` or `out == 0` or `cap < 0`
   or `nameLen == 0` -> `Err InvalidArgument`; (b) scan `nameLen` bytes for
   NUL -> `Err EmbeddedNul`; (c) `nameLen > 4095` -> `Err
   InsufficientCapacity`; (d) call old `envGetInto`; `-1` -> `Ok None`; `0`
   -> `Ok (Some 0)`; positive -> `Ok (Some n)`; `-3` (now only value > cap)
   -> `Err InsufficientCapacity`. The precheck order matches
   `env.talma:48-61`.
7. `statPathR`/`lstatPathR`: (a) `path == 0` or `len < 0` -> `Err
   InvalidArgument`; (b) scan `len` bytes for NUL -> `Err EmbeddedNul`; (c)
   `len > 4095` -> `Err InsufficientCapacity`; (d) call old `statPath` /
   `lstatPath`; status `-1` -> `Err (IoError lastError)`; status `0` -> `Ok
   Stat`. The precheck order matches `statPathGo:29-36`; the old function
   conflates all validation and libc failure in one `-1` status.
8. `dirOpenR`: (a) `path == 0` or `len < 0` -> `Err InvalidArgument`; (b)
   scan `len` bytes for NUL -> `Err EmbeddedNul`; (c) `len > 4095` -> `Err
   InsufficientCapacity`; (d) call old `dirOpen`; `-1` -> `Err (IoError
   lastError)`; success -> `Ok handle`. The order matches `dir.talma:38-45`.
9. `dirNextIntoR`: (a) `d <= 0` -> `Err InvalidHandle`; (b) `out == 0` or
   `cap < 0` -> `Err InvalidArgument`; (c) call old `dirNextInto`; `-1` ->
   `Ok None` (end); `-2` -> `Err (IoError lastError)` (readdir error only,
   after the old function resets errno); `-3` -> `Err InsufficientCapacity`;
   packed positive -> `Ok (Some packed)`. The precheck order matches
   `dir.talma:54-59` and isolates the `-2` readdir error from the old
   `-2` invalid `out`/`cap` cases.
10. `dirCloseR`: (a) `d <= 0` -> `Err InvalidHandle`; (b) call old
    `dirClose`; `-1` -> `Err (IoError lastError)`; `0` -> `Ok 0`.
11. `pathJoinR`, `pathNormalizeR`, `pathBaseR`, `pathDirR`, `pathToCStringR`:
    no wrapper precheck; the old path functions distinguish `-1`/`-2`/`-3`
    internally, so the wrapper maps them directly to `InvalidArgument`,
    `EmbeddedNul`, and `InsufficientCapacity`.
12. `argCountR`, `argIntoR`, `stringToBytesR`: no wrapper precheck; the old
    return value alone maps as in the table.

`std/sys.lastError` and errno/open/mode constants, the `std/io` fd constants,
and the `std/stat` predicates have no sentinel/status wrapper because they are
not fallible returns. The old sentinel channel and new wrappers are both
available; no old call site is forced to migrate in this arc.

**How inherited m8 gates and fixtures remain green.** The migration adds only
`talma_collections/lib/std/fallible.talma` (plus `option.talma`,
`result.talma`, `error.talma` it imports). Existing `std/*.talma` files are
not edited; their sha256 values remain the §2.1 hashes. The old root
`talma_stdlib/lib/std/` keeps exactly eight files, so M8c's module-set
assertion (`talma_m8/check-step.sh:5859-5861`) and every M2-M7 policy/fault
assertion remain unchanged and green. Every inherited fixture continues to
compile with `-I talma_stdlib/lib` and does not import the new modules. New
tier fixtures compile with both `-I talma_collections/lib` and `-I
talma_stdlib/lib` (or via `talma_build.sh ... -I talma_collections/lib`, which
appends the default root); the §2.5 two-root probe measures that resolution.
No assertion, threshold, case, or fault arm is weakened or deleted.

### 3.7 Surface syntax and stdlib module boundary

**No new tokens or parser forms.** All construction, indexing, update,
slicing/copying, collection, sorting, and type-annotation expressions are
existing s-expressions: `(arrNew cap)`, `(arrGet a i)`, `(arrSet a i v)`,
`(arrPush a v)`, `(arrFree a)`, `(bufNew cap)`, `(bufEmpty)`, `(bufByte b i)`,
`(bufSetByte b i v)`, `(bufPushByte b v)`, `(bufAppendBytes b src n)`,
`(bufAppendString b s)`, `(bufFromString s)`, `(bufCopyRange b off n out cap)`,
`(bufToBytes b out cap)`, `(bufToString b)`, `(bufFree b)`,
`(mapInsert String i64 m k v cmpStr)`-style calls with explicit type arguments
before value arguments, `(sortI64 a)`, `(sortBy a cmp)`, and type annotations
`(Array)`, `(Buffer)`, `(Map String i64)`, `(Set String)`, `(Option i64)`,
`(Result i64 Error)`. Slicing/copying for collections is the copy API
`bufCopyRange`/`bufToBytes`; no collection view type or zero-copy slice is
added, and existing `stringSlice`/`viewSlice` stay unchanged. The item 4
surface decision remains open and can respell these forms without changing
the library semantics.

**Reader enumeration condition.** No compiler type, builtin, form, or prelude
helper is added, so the reader enumeration required for a compiler addition is
empty; §2.5 records the unchanged baseline reader sites and the mirror-hunt
check. If a later tier adds a compiler feature, it must produce the full
enumeration over Type/CoreType, parsing, header collection, elaboration, type
checking, monomorphization, literal lowering, prelude scans, drop synthesis,
reuse/transmute, lookup/reference collection, and emission, with the
mirror-hunt check for any synthesizer/recognizer pair.

**New modules and exports** (root `talma_collections/lib/std/`):

| module | exports | ownership and assumptions |
|---|---|---|
| `std/option` | `Option` (plus `Some`/`None` constructors and accessors through data export unit) | ordinary data; RC drop automatic; single-threaded; declares `malloc` |
| `std/result` | `Result` (`Ok`/`Err` through export unit) | ordinary data; RC drop automatic; single-threaded; declares `malloc` |
| `std/error` | `Error` variants and constructors | ordinary data; RC drop automatic; single-threaded; declares `malloc` |
| `std/compare` | `cmpI64`, `cmpBytes`, `cmpString` | pure, no allocation, no retained pointers; single-threaded |
| `std/array` | `Array`, `arrNew`, `arrLen`, `arrCap`, `arrGet`, `arrSet`, `arrPush`, `arrFree` | i64 elements only; explicit free; backing pointer private; single-owner; bounds traps `exit 136`; single-threaded; declares `malloc`, `free`, `memcpy`, `exit` |
| `std/buffer` | `Buffer`, `bufNew`, `bufEmpty`, `bufLen`, `bufCap`, `bufByte`, `bufSetByte`, `bufPushByte`, `bufAppendBytes`, `bufAppendString`, `bufFromString`, `bufClear`, `bufToBytes`, `bufCopyRange`, `bufToString`, `bufFree` | arbitrary bytes; explicit free; backing pointer private; single-owner; max length `4294967287`; bounds/capacity traps `exit 136`; UTF-8 only at `bufToString`; single-threaded; declares `malloc`, `free`, `memcpy`, `exit` |
| `std/map` | `Map` (variants `MapEmpty`/`MapNode`, constructors/accessors via export unit), `mapLookup`, `mapInsert`, `mapRemove` | generic K/V owned by data cells; AVL persistent; comparator total-order contract; automatic RC drop; single-threaded; declares `malloc`; imports `std/option` |
| `std/set` | `Set` (variants `SetEmpty`/`SetNode`, constructors/accessors via export unit), `setContains`, `setInsert`, `setRemove` | generic K owned by data cells; AVL persistent; comparator total-order contract; automatic RC drop; single-threaded; declares `malloc` |
| `std/sort` | `sortI64`, `sortBy` | in-place over `Array`; no allocation; comparator contract; single-threaded |
| `std/fallible` | the 21 wrapper names in §3.6 | delegates to unchanged old stdlib; captures `lastError`; no static scratch except old modules; single-threaded; declares no new libc extern beyond those of its imports (the imported data modules carry the required `malloc` extern) |

**Default build-driver contract for the second root.** `talma_build.sh` is
unchanged in this arc. Its default roots are the root file directory and
`talma_stdlib/lib` only, so `talma_build.sh root.talma` does not resolve item 3
modules; a program importing `std/option`, `std/result`, `std/error`,
`std/compare`, `std/array`, `std/buffer`, `std/map`, `std/set`, `std/sort`, or
`std/fallible` must pass `-I talma_collections/lib`. Because the driver
appends its default `talma_stdlib/lib` after user `-I` roots, this single
option resolves both roots. Direct compiler use requires both
`-I talma_collections/lib -I talma_stdlib/lib`. Measured: with `TALMA_COMPILER`
set to the seed-built `M8`, `talma_build.sh root.talma` importing
`std/option` exits 1 with `module not found: ... searched: <rootdir>/
.../talma_stdlib/lib`; with `-I <new-root>` it exits 0 and the linked binary
exits 0. The root `README.md` Build section states this second-root contract
for item 3 modules, including the `talma_build.sh <root> -I
talma_collections/lib` and direct `M8 -I talma_collections/lib -I
talma_stdlib/lib` forms; examples are added when the first item 3 tier lands
(the proposal increment keeps the README change minimal). Adding
`talma_collections/lib` as a driver default is an explicit open decision owned
by a later build-driver/tooling tier, with trigger when a user-facing default
build command or the first tool needs to resolve item 3 modules without the
extra `-I`; changing `talma_build.sh` now would touch the inherited m8 driver
gates and is outside this arc's library-only scope.

No compiler-embedded stdlib is added. No collection API exposes a raw backing
pointer; `bufToBytes`/`bufCopyRange` copy into caller buffers, map/set values
are owned data cells, and array/buffer backing pointers never leave their
module. `envGetR` mirrors the existing `envGet` thin libc pointer and its
documented lifetime; no pointer returned by a stdlib call is retained after
the next call that invalidates it. Static scratch remains only in the existing item 2 modules and
is single-threaded; item 6 threads must revisit it. All new modules assume
single-threaded execution and 64-bit Linux x86_64 glibc from item 2.

---

## 4. Named tool requirements and `tadu` readiness

The plan's tool order (`docs/TOOL_LANGUAGE_PLAN.md:208-214`) is `tadu` first,
`tafind` second, `tajq` optional later, `tagrep` last. Item 3 requirements are
derived from those named workloads and the item 3 plan text
(`docs/TOOL_LANGUAGE_PLAN.md:80-82`), not asserted as general-purpose needs.

| named workload | item 3 requirement derived from the plan | owner |
|---|---|---|
| `tadu` (`docs/TOOL_LANGUAGE_PLAN.md:210-211`: "Directory traversal, stat, sizes, sorting, and output") | holds per-entry records/keys across traversal -> `Array` of i64 indices/keys and `Buffer` for path/name/output bytes; orders entries by size/path -> `std/sort` `sortBy`/`sortI64` with comparator; reports unreadable entries while continuing -> `Result`/`Error` wrappers; membership test for hard-linked files if the workload counts them once -> `Set` with `(dev, ino)` comparator (derived; falsifier in §3.4) | item 3 c1-c7 supplies collections and wrappers; item 2 supplies traversal/stat/path/I/O; phase 2 `tadu` owns workload definitions, tool implementation, GNU `du`/Rust `du` peer baseline, output equality, and comparison thresholds (`:216-224`) |
| `tafind` (`phase 2, next`, `:212`) | traverses/reads and may collect matching paths/offsets/names -> `Array` and `Buffer`; streams I/O and reports errors -> `Result`/`Error` wrappers; glob/regex only `item 5` if the chosen matcher needs it (`:86-88`) | item 3 supplies collection/error primitives; phase 2 owns tool and benchmark |
| `tajq` (`phase 2, optional later`, `:213`) | JSON objects need a map from string keys to values -> `Map` with `String` keys and `cmpString`/`cmpBytes`, owning keys and values through data drop; JSON input/output needs `Buffer` and `bufToString`/`bufAppendString` UTF-8 boundary; parse/escape errors and fallible I/O need `Result`/`Option`/`Error`; JSON itself and numeric formatting libraries belong to item 5 (`:86-88`) | item 3 supplies Map/Buffer/Result/Option/Error; item 5 owns JSON parser/serializer and number handling; phase 2 owns tool and benchmark |
| `tagrep` (`phase 2, last`, `:214`) | reads files/stdin and reports matches/errors -> existing `std/io` plus `Result`/`Error` wrappers; may collect match offsets/counts -> `Array`; large-buffer search may use `Buffer`; regex/glob belongs to item 5 if the chosen search needs it; memchr/SIMD belongs to item 6 only with a named measurement (`:89-91`) | item 3 supplies collections and error wrappers; item 5/6 only on named need; phase 2 owns tool and benchmark |
| stdlib/OS wrappers (`item 2` exports, plan `:80-82`) | every fallible file/env/stat/dir/path/args/bytes return becomes branchable as `Result`/`Option` without losing unset/empty, EOF/error, end/error, invalid handle, capacity, and errno distinctions | item 3 c7 `std/fallible`; old item 2 signatures remain for inherited fixtures |

**Modules/operations with no named need are kept minimal.** The Map operations
(`mapLookup`, `mapInsert`, `mapRemove`) are required by `tajq` objects and
`tadu` grouping; Set has the derived `tadu` hard-link/duplicate-membership
requirement above; no `mapSize`, `mapKeys`, fold, iteration helper, clear, or
Set algebra is added. Array adds no slice/view, pop, insert, delete, sort
builtin, or drop-tracked elements; Buffer adds no raw pointer accessor, peek
stream, or String builder type; Sort adds no stable or copy variant; Option
and Result add no combinator functions; Error adds no formatting; Compare
adds no hash function. Each omitted operation waits for a named tool need and
measurement, with owner later item 5/6 or phase 2.

**`tadu` readiness statement.** Item 3 supplies the collection primitives
`tadu` needs beyond item 2: `Array` for i64 keys/indices, `Buffer` for byte
paths and output accumulation, `std/compare` plus `std/sort` for ordering by
size/path, `Map`/`Set` for grouping/membership if the workload uses them, and
`Result`/`Option`/`Error` wrappers for readable error reporting. Item 2 already
supplies argv, byte paths, read/write, environment, stat, and directory
traversal. What remains after item 3 is owned by item 5 or phase 2: item 5 owns
any JSON/regex/glob/float library a `tadu` variant needs (the plan says `tadu`
needs no regex, floats, or JSON, `:211`), item 6 owns memchr/SIMD or threads
only if a measured `tadu` comparison needs them (`:89-91`), and the phase-2
`tadu` tier owns its concrete workloads, command lines and input corpora,
GNU `du` or Rust `du` peer with version and flags, machine, best-of-N, output
equality, wall time, peak RSS, binary size, and comparison thresholds
(`:216-224`). This proposal creates no `tadu` baseline and makes no performance
claim; `BENCHMARKS.md` is unchanged. Falsifier for the readiness claim: a
phase-2 `tadu` workload whose output cannot be produced with item 2 plus the
item 3 APIs above (for example, a required output mode needing a feature
outside these APIs or a drop-tracked array/JSON library), or a `tadu` benchmark
showing the missing capability is a performance primitive already owned by
item 6 with a measurement; the missing feature is then named and brought back
to the plan under `docs/TOOL_LANGUAGE_PLAN.md:225-231`, not added silently.

---

## 5. Tier staging

### 5.1 Ladder

The fresh prefix is `talma_c1` through `talma_c7`. Tier directories are
`talma_c1/` through `talma_c7/` at repository root; the arc records live in
`talma_collections/` and the library source in `talma_collections/lib/std/`.
The parent seed of `talma_c1` is `talma_m8/frozen.clif`; each subsequent tier's
parent seed is the previous tier's `frozen.clif`.

Because this arc adds no compiler source change, every tier copies the parent
`src/compiler.talma` byte-identically and its `frozen.clif` equals the parent
seed by construction (1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`). The
fixed point runs the full gate chain but is **blind** to library-only
features: no compiler function imports or mentions the new modules. External
fixtures carry feature correctness; the fixed point remains the
gate-too-loose backstop for the unchanged compiler. Falsifier for the blind
fixed-point claim: a compiler-source diff at any tier, or an emitted `.clif`
difference between parent and child on the same source.

| tier | one feature | parent seed | appended gate plan (beyond inherited) | measurement obligation |
|---|---|---|---|---|
| `talma_c1` | Error-path types: `std/option`, `std/result`, `std/error` ordinary data modules | `talma_m8/frozen.clif` | positive cross-module generic `Option`/`Result`/`Error` construction, pattern matching, and drop; fire-on-fault arm mutates a constructor/export or drop path in a scratch module copy and requires the fixture to fail; before-failing parent m8 lacks the modules (`module not found`); boundary nullary variants, nested `Option`/`Result`, `String` payload drop under interposer/valgrind; failure duplicate import collision and missing module; every module declares `malloc` | compiler unchanged so no compile-time scaling; derived layout/allocation record in `FREEZE_READINESS.md`; no performance claim |
| `talma_c2` | Growable byte `Buffer` (`std/buffer`) | `talma_c1/frozen.clif` | positive new/append/appendBytes/appendString/fromString/setByte/byte/grow/clear/copyRange/toBytes/toString/free with binary bytes and valid UTF-8; fire-on-fault arms for growth threshold, bounds/value guard, UTF-8 validation, and explicit free (mutate scratch module, require fixture failure or `LIVE > 0`); before-failing parent c1 lacks `std/buffer`; boundary empty, cap 0/1/exact/16 crossing/max limit, overflow-safe `n > max - len` and `off`/`n` near `i64` max, arbitrary non-UTF8 bytes, invalid UTF-8 boundary returns `Err InvalidUtf8` with no partial output; failure negative cap/null src/index/value traps 136, leak arm omits free; interposer positive `MALLOC == FREE`, `LIVE == 0`, valgrind clean, poison not available on raw backing noted | derived complexity and allocation counts; no runtime timing claim unless measured under discipline; existing five workloads/strings benchmarks unaffected because compiler/seed/old cells unchanged and no headline change |
| `talma_c3` | `i64` `Array` (`std/array`) | `talma_c2/frozen.clif` | positive new/get/set/push/grow/free and linear-owner loops; fire-on-fault arms for bounds guard, growth/copy/free and overflow guard; before-failing parent c2 lacks `std/array`; boundary empty, cap 0/8/exact/growth, index 0/len-1/-1/len, max slot overflow trap 136 (the T18 reuse/transmute non-fire on the single-variant nonrecursive cell is recorded as an open item in §7/§8; c3 has no fired reuse gate arm); failure negative/huge cap trap, OOB read/write trap, leak arm; interposer/valgrind | derived complexity and allocation counts; no performance claim; no change to existing five/strings workloads |
| `talma_c4` | Ordering: `std/compare` and in-place `std/sort` | `talma_c3/frozen.clif` | positive `cmpI64`/`cmpBytes`/`cmpString` matrix and `sortI64`/`sortBy` on empty, one, sorted, reverse, duplicate, negative/max values, custom comparator descending/tie-break; fire-on-fault arms mutate comparator branch and heap sift/compare branch in scratch module copies and require different order/failure; before-failing parent c3 lacks modules; failure/comparator boundary equal keys/tie-break; zero-allocation check with interposer on sort | derived `O(n log n)` comparison and zero-allocation record; no performance claim; if a timing claim is recorded it must follow `PERFORMANCE_DISCIPLINE.md` with three sizes, commands, machine, caps, N, variance, and instrument limits |
| `talma_c5` | Generic ordered `Map` (`std/map`) with `MapEmpty`/`MapNode` variants | `talma_c4/frozen.clif` | positive insert/lookup/replace/remove over `i64` and `String` keys with comparator lambdas, AVL rotation/balance path cases, ownership/drop of `String` keys/values and shared subtrees, exported `mapEmpty`/`mapNode` constructors and `mapNodeKey`/`mapNodeVal`/`mapNodeLeft`/`mapNodeRight`/`mapNodeHeight` accessors; fire-on-fault arms mutate comparator equality, rotation balance, variant/accessor name, and key/value drop path in scratch copies; before-failing parent c4 lacks `std/map`; boundary empty, ascending/descending/duplicate keys, missing lookup `None`, remove absent unchanged; failure comparator contract documented; interposer/valgrind for RC drop and flat shared-tree cases; poison/dec traps where applicable | derived `O(log n)` time and `O(log n)` path-copy cells, 56-byte MapNode; no performance claim; no hash map; tadu/tajq measurement later owns any hash decision |
| `talma_c6` | Generic ordered `Set` (`std/set`) with `SetEmpty`/`SetNode` variants and Map+Set coexistence | `talma_c5/frozen.clif` | positive contains/insert/remove, duplicate/missing boundaries, comparator composition, exported `setEmpty`/`setNode` constructors and `setNodeKey`/`setNodeLeft`/`setNodeRight`/`setNodeHeight` accessors, drop of keys and shared subtrees; positive both-import fixture: one root imports `std/map`, `std/set`, and `std/option` and calls Map and Set operations (measured probe shape §2.5, run 41); before-failing parent c5 lacks `std/set` and the old colliding `Empty`/`Node` variant names fail with `import name collides with local or earlier import: Empty`; fire-on-fault arms mutate comparator/rotation/drop and change a scratch `SetEmpty`/`SetNode` name to a colliding `Empty`/`Node` requiring the both-import fixture to fail; boundary empty, single, ascending/descending, string keys; failure comparator contract; interposer/valgrind | derived `O(log n)` time and `O(log n)` path-copy cells, 48-byte SetNode; no performance claim; record Set tool-requirement falsifier from §3.4 |
| `talma_c7` | Error-channel wrappers (`std/fallible`) | `talma_c6/frozen.clif` | positive matrix for all 21 wrappers over success and every sentinel/status arm, including unset/empty env, EOF/error, end-directory/error, invalid handle, insufficient capacity, invalid path/NUL, libc errno values, Stat success/error with drop; fire-on-fault arms mutate wrapper mappings/sentinel branches and prevalidation in scratch copies with match-nonempty `sed` assertions; before-failing parent c6 lacks `std/fallible`; failure cases for each wrapper; inherited old module hashes and M8c module-set/exports verified unchanged; valgrind/interposer on wrapper fixtures; no change to old fixtures | no compiler change/compile-time scaling; derived wrapper allocation overhead (`Result`/`Option`/`Error` cells); no performance claim; closure records all measurement pointers and limits |

**One feature per tier.** `talma_c1` settles the three error-path ADTs that
later tiers return; `talma_c2` settles byte storage before array storage
shares allocation patterns but not code; `talma_c3` adds `Array`; `talma_c4`
adds comparators and sorting over `Array`; `talma_c5` adds `Map`; `talma_c6`
adds `Set`; `talma_c7` adds the migration wrappers and closes the arc. Each
tier's `PROPOSAL.md` is staged before implementation and carries the
asymptotic analysis required by `docs/PERFORMANCE_DISCIPLINE.md`.

### 5.2 Inherited gates, freeze artifacts, and closure

- **Inherited gates.** Each `talma_cN/check-step.sh` copies the parent tier's
  `check-step.sh` body with only header path/label changes (`SRC`,
  `PARENT_FROZEN`, echo, step labels) and appends its own gate block. The
  inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, `(s1-model)`
  model corpus, and m1-m8 gates run unmodified and green. No threshold is
  loosened, no case deleted, no inherited `.talma` fixture edited.
- **Gate shape.** Every new tier gate has a positive arm, a fire-on-fault arm
  with a match-nonempty `sed` assertion that rebuilds from the parent/source
  state, a before-failing demonstration against the parent state (the parent
  lacks the new module or the expected mapping), and boundary and failure
  arms. The gate plan in §5.1 names each arm. Ownership/RC changes are fired
  under the interposer, poison/dec-below-zero, and valgrind where applicable;
  OS fixtures remain hermetic, temp-directory, and trap-cleaned.
- **CI.** The shared workflow stays one `check` job with the existing
  15-minute timeout: assembler build, `bash assembler/check-step.sh`, then the
  current tier's `check-step.sh`. Each tier repoints the CI gate line only at
  its implementation/freeze PR. No quiet-machine timing assertion enters
  required CI. If fixture growth approaches the timeout, the gate is reduced
  or split and the constraint is reported, not hidden.
- **Freeze artifacts.** Each tier freezes `PROPOSAL.md` (as built),
  `src/compiler.talma` (byte-identical copy), `frozen.clif` (size and sha256
  recorded), `check-step.sh`, `FREEZE_READINESS.md` (what landed, gates and
  fault arms, fixed-point evidence, measurements and limits, deviations,
  tracked findings), and `test/` fixtures. `talma_collections/lib/std/` holds
  the library source; any measurement record is named in the tier's
  `FREEZE_READINESS.md`, with `RESULTS.md` only if a tier records a benchmark
  measurement. Root `README.md` and `BENCHMARKS.md` update in the merged tier
  only when a merged tier changes the current gate, build/run commands, or
  headline numbers; `BENCHMARKS.md` stays unchanged for this proposal.
- **Closure.** The arc closes when all seven tiers are merged and frozen with
  `talma_c7/frozen.clif` as the final seed, every tier's inherited gates and
  model corpus are green, all `talma_collections/lib/std/` module hashes are
  recorded, the tier gate fault and before-failing arms are recorded, and
  `talma_collections/ARC-CLOSURE.md` exists. The closure record states merged
  PR/commit, seed sizes and sha256s, gate/model-corpus coverage, measurement
  pointers, findings disposition, `tadu` readiness, and the remaining item
  5/phase-2 obligations. Closure falsifier: any tier lacks a gate record, any
  inherited gate or model corpus fails, any old `std/*.talma` hash differs
  from §2.1, any wrapper mapping or collection fixture fails, or any carried
  finding lacks disposition.

---

## 6. Asymptotic analysis and measurement obligations

### 6.1 Derived complexity and falsifiers

All entries are derived from the decisions in §3. They are not measured
runtime claims. Each states premises, step, and falsifier.

| feature | derived time | derived space | falsifier |
|---|---|---|---|
| `Array` cell and access | `arrNew` O(1); `arrGet`/`arrSet` O(1) under bounds check; `arrPush` amortized O(1) per push over `n` pushes | cell 40 bytes; backing `cap * 8`; `arrNew cap>0` 2 allocations, `cap=0` 1 cell; `arrGet`/`arrSet` 0 allocation; `arrPush` 1 cell plus (on growth) 1 backing allocation and 1 old-backing free; `arrFree` 1 free | measured `arrPush` cost grows superlinearly beyond the growth-copy model, allocation count differs from the derived rule, or an OOB access does not trap 136 |
| `Buffer` cell and growth | `bufByte`/`bufSetByte` O(1); `bufPushByte`/`bufAppendBytes` amortized O(1) per byte copied; `bufToString` O(n) validation + O(n) copy; `bufToBytes`/`bufCopyRange` O(n) copy; `bufFree` O(1) | cell 40 bytes; backing `cap`; `bufNew cap>0` 2 allocations, cap 0 1 cell; per append 1 cell plus growth backing allocation/free; `bufToString` 1 String cell `24+n`; `bufCopyRange`/`bufToBytes` 0 allocation | measured append/byte scaling superlinear beyond `n` copy + growth, backing live count grows without bound on a `bufFree` loop, or `bufToString` accepts invalid UTF-8 |
| `Map` lookup/insert/remove | O(log n) comparator/key steps per lookup; O(log n) path copies plus constant rotations per insert/remove; drop of a unique `n`-node tree O(n) | MapNode 56 bytes; `MapEmpty` immediate 0; insert/remove allocate O(log n) new nodes and drop O(log n) old nodes when unshared; live tree O(n); no hash table, so no collision chain, load factor, or rehash term | measured height/operation count grows faster than `log n`, an AVL rotation fixture drops balance, or a `String` key/recursive subtree leaks under the interposer/valgrind |
| `Set` has/insert/remove | same AVL bound as `Map` with one key field | SetNode 48 bytes; `SetEmpty` immediate 0; path copy O(log n) nodes; live set O(n) | same as `Map` plus membership matrix failure or key drop leak |
| `sortI64`/`sortBy` | O(n log n) worst case comparisons and slot writes; O(n) build + `n log n` sift-down; 0 or 1 element no comparison | O(1) extra scalar state; 0 allocation; array backing unchanged | measured comparison/operation count superlinear beyond `n log n`, an allocation appears during sort, or the comparator is not called for every required pair in the fault arm |
| `std/fallible` wrappers | delegation O(1) plus pre-validation O(path/name length) byte scan where a sentinel conflated validation with libc error; allocation of `Result`/`Option`/`Error` cells per return | wrapper result cells as in the next row; no state retained across calls | measured wrapper time grows faster than `O(len)` prevalidation plus underlying call, or a wrapper loses a sentinel distinction in the mapping matrix |
| `Option`/`Result`/`Error` layout | construction/drop O(1) per cell | `Option$A` `None` 16 bytes, `Some` 24 bytes; `Result$A$E` `Ok`/`Err` 24 bytes each; `Error` nullary 16 bytes, `IoError` 24 bytes; wrapper `Result i64 Error` error path is two cells (for example `Err` 24 + `IoError` 24 = 48 bytes, or 24 + 16 = 40 for a nullary error) and `Ok` 24 (or `Ok (Some n)` 48) | measured cell size differs, or a nullary variant is assumed immediate without compiler support |
| compiler passes/prelude/drop emission | no compiler source change; existing passes process the new `data`/`defn` modules as ordinary forms; drop synthesis cost grows with the number of declared data types/fields at compile time only | no new compiler data structure; new modules' Rc/drop helpers are ordinary defn/data cells; no new prelude names (Buffer uses existing `bytesValid`/`stringCopy`, which existing scans recognize) | any required compiler-source diff, any new prelude function name in a compiled program from these modules, or a fixed-point/emit difference |

**Compiler pass cost statement.** No compiler pass changes in `talma_c1`
through `talma_c7`; therefore there is no changed compile-time complexity and
no three-size compile-time scaling set is required by the discipline. If a
tier discovers it must change `talma_m8/src/compiler.talma`, it stops, records
the required reader enumeration, and measures compile-time scaling at three
sizes before freeze.

### 6.2 Measurement plan and instruments

- **Per-tier measurement obligations.** `talma_c1` through `talma_c7` record
  derived complexity and functional instruments in `FREEZE_READINESS.md`.
  They make no performance claim unless they run a measurement that follows
  `docs/PERFORMANCE_DISCIPLINE.md`: exact command, machine, compiler flags,
  memory/time caps, best-of-N with N, minimum/median/variance across N, and
  instrument limits. If a tier measures library operations, it uses three or
  more input sizes and reports each size. No numbers are invented in this
  proposal.
- **Existing five workloads and strings benchmarks.** The arc changes no
  existing `String`, `StringView`, or `Stat` cell shape, no compiler source,
  no prelude, and no old stdlib source; existing five workloads and strings
  benchmark fixtures are not affected by the new library modules. They are not
  rerun for this proposal; a tier that claims an effect on them must run the
  affected suite under the discipline. `BENCHMARKS.md` stays unchanged because
  no tier has landed and no headline measurement changes.
- **Instruments and limits.** Use `perf stat`/`perf record` for cycles, cache
  and branch behavior; Valgrind memcheck for invalid accesses and definite
  leaks; callgrind or heaptrack where instruction or allocation counts matter;
  the existing interposer, poison, dec-below-zero, and header-guard instruments
  for RC and heap behavior; the fixed point only for self-hosting correctness.
  Memcheck does not see RC imbalance that nets to zero; the interposer counts
  malloc/free calls but cannot attribute a missing free to a field; perf
  samples cannot see a phase shorter than the window; poison does not cover
  raw backing-store bytes freed through libc; the fixed point measures no
  performance. Every tier states these limits with its own results.
- **Gates and timing.** No quiet-machine timing assertion is added to required
  CI; `check-step.sh` remains a correctness gate. Any quiet-machine benchmark
  is a freeze measurement with the instruments and conditions above.

---

## 7. Findings disposition

This table covers the carried findings from `talma_stdlib/ARC-CLOSURE.md` and
`talma_strings/ARC-CLOSURE.md` that touch item 3. Earlier tier records are not
edited.

| carried finding | source record | disposition for item 3 | owner / reproducer or pointer |
|---|---|---|---|
| growable string builder | `talma_strings/ARC-CLOSURE.md`; s4 proposal §14; stdlib closure | **Resolved for byte construction, deferred for a distinct String builder**: `std/buffer` supplies growable mutable bytes and `bufToString` validates/copies to an immutable `String`; no `StringBuilder` type is added without a named need | item 3 `talma_c2`; reproducer pointer: s4 `build_fmt` fixed-buffer need; buffer fixtures in c2 |
| `Result` interaction and error channel | `talma_strings/ARC-CLOSURE.md`; stdlib closure; s3/s4 predictor/decode/encode status matrix | **Resolved in item 3**: `Option`/`Result`/`Error` ADTs plus parallel `std/fallible` wrappers; old status/sentinel functions and inherited m8 fixtures remain unchanged and green | item 3 `talma_c1`/`talma_c7`; reproducer pointer: m4-m7 sentinel matrix and §2.3 probes |
| JSON escape error reporting | s4 records; strings closure | **Carried to item 5/tajq**: `jsonEscapeScalar` returns `-1` on lone surrogates; item 3 provides `Error`/`Result` types but does not edit s3/s4 library or JSON tooling | item 5/tajq; reproducer: `talma_s4/test/w4_bjq.talma` checks lone-surrogate rejection |
| `bufPushDec` `i64`-min literal emission defect | strings closure; s4 proposal §14; `talma_m8/src/compiler.talma:971,978` | **Carried, not fixed**: item 3 adds no lexer/literal lowering or signed minimum literal; its fixtures use runtime arithmetic where minimum values are needed | next lexer/literal tier; reproducer unchanged in `talma_strings/ARC-CLOSURE.md` (`/tmp/s4_minlit.talma` shape, compile exit 0, malformed CLIF, assembler error) |
| F1 lexer `errNonAscii` unreachable | strings closure; strings proposal §2.1; `talma_m8/src/compiler.talma:1351` | **Carried, not fixed**: item 3 adds no lexer change; all new fixtures use ASCII source literals and build arbitrary bytes at runtime | next lexer/literal tier; reproducer: strings proposal §2.1 two raw-byte measurements |
| `stringCopy` API reconciliation | strings closure; s3/s4 records | **Carried; used at its documented boundary**: `bufToString` validates with `bytesValid` then calls `stringCopy` for the copy; the unchecked `stringCopy` primitive remains unchanged, and a length above `4294967287` returns `Err SizeLimit` before the call. No new `stringCopy` surface | boundary/API later tier; reproducer pointer: `talma_s3/test/u12_trunc.talma` and `talma_s1/test/copy_valid.talma` |
| boundary-aware views/slicing | strings closure; s2-s4 records | **Deferred**: item 3 adds no view type and does not change `stringSlice`/`viewSlice`; `bufCopyRange` is a copy API, not a view | `tajq`/later library; reproducer pointer: s2 view bounds fixtures |
| F3 data-without-malloc latent crash and `ptr` field drop rule | strings closure; strings proposal §2.3; `talma_m8/src/compiler.talma:1628,2096` | **Carried as a constraint and partly designed around**: every new module with a `data` form declares `(extern "malloc" ((size i64)) ptr)`; `ptr` fields remain undropped, so `Array`/`Buffer` use explicit `arrFree`/`bufFree` and disallow drop-tracked elements; the latent crash itself is not fixed | compiler/F3 fix tier; reproducers: strings proposal §2.3 `W`/`Outer` walker probe and the §2.4 exit-139 compile probe |
| direct `String`-literal valgrind temporaries | strings closure; s3/s4 records | **Carried as fixture discipline**: item 3 fixtures bind string literals to let bindings before calls (or use byte buffers) so valgrind does not report the inherited literal temporary loss; no compiler fix | compiler/literal temporary tier; reproducer: s3 `u2_wrappers`/`u4_decode` valgrind records |
| Long-as-universal bridge | strings closure; s2-m8 records | **Carried and not newly relied on for cross-type confusion**: collection code uses explicit `i64` fields/values and libc `ptr` externs at the FFI/raw boundary; `i64`/`String`/`StringView` cross-use is not used in new library APIs; integer/pointer calls follow existing measured extern conventions | type-checker tier; reproducer pointer: inherited `tEq` bridge records; new library probe types are explicit |
| M9a general `talmaPoison` byte-tail fix; M9b poison cost | strings closure; s1-s4 records | **Carried**: item 3 changes no runtime prelude, poison, or `talmaRcDebug`; collection cells are ordinary data cells and use existing poison/drop; raw backing stores freed by libc are outside Talma poison and are covered by interposer/valgrind only for malloc/free and invalid access | runtime/perf tier; reproducer pointers in strings closure and s1/s4 freeze records |
| G10 fault algebra | strings closure; s1-s3 records | **Carried**: item 3 adds no compiler cell/type/drop; `Option`/`Result`/`Error`, `Map`/`Set` recursive trees, and `Array`/`Buffer` cells use existing drop synthesis; inherited G10/V9 fixtures stay green | RC/fault-test owner; reproducer: inherited G10/V9 fixtures in `talma_m8/check-step.sh` |
| prelude-scan conservatism (`formsUseString`/`View`/`S3`/`Fmt`) | strings closure; stdlib closure; `talma_m8/src/compiler.talma:2555,2591,2629,2661` | **Carried**: no new compiler prelude function names are added; `Buffer` uses existing `bytesValid`/`stringCopy`, which the existing scans recognize; false positive prelude injection remains, and a future new builtin spelling requires a list update | compiler/surface tier; reproducer pointer: scans at cited lines and buffer fixture emitted prelude check |
| `Stat` allocation cost | stdlib closure; `talma_m6/FREEZE_READINESS.md`; `stat.talma:28-47` | **Carried/documented**: `statPathR`/`lstatPathR` delegate to `statPath`/`lstatPath`, so each call still allocates one 48-byte `Stat` cell; the wrapper adds `Ok`/`Err`/`Error` cells (derived 24-48 bytes depending on variant); no non-allocating carrier is added | phase-2 `tadu` measurement or item 6; reproducer pointer: m6 stat cell measurement and §2.4 48-byte probe |
| inherited gate coupling (module set, exports, externs, scratch sizes, fault seds) | `talma_m8/check-step.sh:3534-3545,4048-4099,4330-4355,4668-4714,5218-5255,5859-5861` | **Resolved by location decision**: item-3 modules live in `talma_collections/lib/std/`; `talma_stdlib/lib/std/` stays byte-identical with eight files and unchanged exports; inherited m8 gates and fixtures stay unmodified and green. Charter's `talma_stdlib/lib/std/` location is superseded by this gate-preservation constraint | item 3 proposal/c1; evidence §2.6; if a future requirement moves modules into the old root, M8c's assertion must be revisited as a STOP-level change |
| F2 UTF-8-only byte transport | strings closure; s2-s4 records | **Carried as fixture constraint**: new fixtures build arbitrary/non-UTF8 bytes at runtime with `storeI8` into buffers, never as invalid UTF-8 source literals; source literals remain valid UTF-8 | assembler/lexer tier; reproducer: strings proposal §2.2 |
| noncharacter/normalization/collation policy | strings closure; s4 records | **Carried**: `bufToString` uses `bytesValid`, which accepts RFC 3629 noncharacters and does not normalize or collate; policy remains a `tajq`/locale decision | `tajq`/locale tier; reproducer pointer: s4 W1/noncharacter records |
| view `type_tag` unread; view reuse/transmute excluded | strings closure | **Carried/deferred**: item 3 adds no view cell or reuse for String/View | future dispatcher/reuse tier |
| s4 capacity traps / no `Result` capacity channel | strings closure; s4 proposal §14 | **Carried**: `formatInt`/`formatScalar` remain compiler builtins with their trap/sentinel behavior; item 3 wrappers cover `std/*` sentinel/status functions, not those builtins; no new wrapper is invented without a named need | later library/API tier if a tool needs non-trapping formatting; reproducer pointer: s4 W3/W4 |
| helper-call emission / A7-like overhead | strings closure; s4 RESULTS | **Carried**: item 3 adds no compiler emission change; collection operations are library code and any timing claim follows the discipline | future perf tier |
| G5 valgrind host condition; perf record host limit | strings/stdlib closures | **Carried as host conditions**: gates run memcheck when present and print explicit skip when absent; any perf measurement records the refusal/availability message; this proposal's gate rerun recorded valgrind 3.28.1 present | CI/host and phase-2 tadu measurement |
| Map/Set variant-name collision (review finding) | PR #26 auditor review; measured §2.5 prior-collision row | **Resolved in this proposal**: `std/map` uses `MapEmpty`/`MapNode` (`mapEmpty`/`mapNode`, `mapNode*` accessors) and `std/set` uses `SetEmpty`/`SetNode` (`setEmpty`/`setNode`, `setNode*` accessors); the both-import probe compiles and runs exit 41; `talma_c5`/`talma_c6` gate plans test both imports and the collision fault | item 3 `talma_c5`/`talma_c6`; before-failing reproducer: old `Empty`/`Node` modules produce `tier11: ...:2:1: import name collides with local or earlier import: Empty` |
| Default driver cannot resolve second root (review finding) | PR #26 auditor review; measured §3.7 driver probe | **Settled as an explicit `-I` contract and open decision**: `talma_build.sh` unchanged; item 3 modules require `-I talma_collections/lib`, and the driver appends the default `talma_stdlib/lib`; README Build section states the contract; a later build-driver/tooling tier may add a default root with its own gate update and tests | owner later build-driver/tooling tier; trigger first default-build or tool need; measured reproducer without `-I`: exit 1 `module not found ... searched: ...talma_stdlib/lib`; with `-I <new-root>`: exit 0, binary exit 0 |
| T18 reuse non-fire on nonrecursive single-variant `Array`/`Buffer` cells | `talma_c3` STOP; measured `talma_c3/test/arr_rebuild.talma` and `bufRebuild` through the c2 seed | **Open; c3 drops the fired reuse gate and this amendment corrects the arc claim**: `arrRebuild` and `bufRebuild` emit 0 `store.i64` and retain `MkArray`/`MkBuffer` constructor calls; `paramEscapesFix`'s `TSwitch` arm rejects the A4 tag-read shape `(loadI32 (isub (tVar g) 4))` because `isImmediateTagExpr` accepts only the R1 immediate `TIf` shape, so `calleeParamEscapes` is 1 and `defnConsumeTransfers` rejects the transfer; the recursive `Lst` control (`reuse_fires_clean.talma`) still emits 2 `store.i64` in `mapId` and exits 7 | compiler/reuse tier; trigger in §8; reproducers and commands in `talma_c3/FREEZE_READINESS.md` |

---

## 8. Open items and ownership boundaries

- **Item 4 surface presentation.** The s-expression spellings in §3.7 are
  existing forms; item 4 may change surface spelling or introduce brace-scoped
  syntax without changing the library types, comparator contract, or error
  semantics. Owner: item 4. Trigger: item 4 decision against the first tools'
  source code; reason: the plan reserves surface presentation.
- **Item 5 tool libraries.** Floats/numeric parsing, JSON parser/serializer,
  regex/glob, and any JSON-specific `Error` variants or ordered-map behavior
  are item 5. Owner: item 5/`tajq`/`tafind`. Trigger: chosen tool source code;
  reason: the plan places tool libraries in item 5. If `tajq` needs
  drop-tracked arrays of JSON values, that is a new named requirement; owner
  item 5/later tier; trigger: a concrete `tajq` object/array model; reason:
  item 3 arrays are `i64` only.
- **Hash maps versus AVL trees.** Owner: item 6/performance tier or later
  library proposal. Trigger: a phase-2 `tadu`/`tajq` measurement showing `O(log
  n)` tree cost prevents the recorded comparison; reason: no measurement now
  and no general-purpose feature without a named need. Hash collision, load
  factor, and growth decisions are deferred with that owner.
- **Drop-tracked element arrays and aliasing safety for Buffer/Array.** Owner:
  later collection or type/ownership tier. Trigger: a named tool needing
  element drop, or a measured need for alias checks/linear types; reason: item
  3 keeps array elements `i64` and handles single-owner explicitly, matching
  the existing caller-owned handle convention.
- **T18 reuse for single-variant nonrecursive collection cells (`Array`/`Buffer`).**
  Owner: compiler/reuse tier. Trigger: a compiler tier that fixes
  `paramEscapesFix`/`isImmediateTagExpr` handling of non-immediate tag reads (for
  example the A4 `(loadI32 (isub (tVar g) 4))` shape from `emitTagReadTerm`) or
  otherwise makes T18 fire on the settled `Array`/`Buffer` declarations. Reason:
  the measured `arrRebuild`/`bufRebuild` reproducers show 0 `store.i64` and
  retained constructor calls through the unchanged seed, so `talma_c3` drops its
  fired reuse gate; a later compiler tier reopens a fired reuse fixture and
  updates the arc claim when the declaration itself is not changed to force
  reuse.
- **Buffer/Array memory limits and zero-copy views.** Owner: later library
  tier if a tool needs a zero-copy view or larger limit. Trigger: a tool
  workload exceeding `4294967287` byte buffer length or requiring zero-copy
  slices; reason: `bufToString` shares the existing String length cap and
  copies at the validation boundary.
- **`Stat` allocation cost and non-allocating carrier.** Owner: phase-2 `tadu`
  measurement or item 6. Trigger: `tadu` benchmark showing per-stat allocation
  matters; reason: item 3 preserves `Stat` and wraps it in `Result`/`Error`.
- **Partial-write count and zero-progress error distinction.** Owner: later
  I/O API tier if a tool needs it. Trigger: a tool that must report bytes
  written on a failed write or distinguish zero progress from errno failure;
  reason: current `writeAll` channel does not carry it and the wrapper
  preserves current behavior.
- **F1, `bufPushDec`, and literal/lexer fixes.** Owner: next lexer/literal
  tier. Trigger: any tier touching lexer or literal lowering; reason: item 3
  adds no compiler or literal syntax and keeps the reproducers unchanged.
- **F3 data-without-malloc latent crash; poison byte-tail (M9a/M9b); RC fault
  algebra (G10); prelude-scan list maintenance.** Owner: compiler/runtime
  tiers as recorded in §7. Trigger: a compiler or runtime tier that adds data
  forms, poison behavior, or prelude names; reason: item 3 adds no compiler
  change and declares malloc externs in its data modules.
- **CI timeout and new fixture cost.** Owner: tier implementation PRs. Trigger:
  a tier gate approaching the existing 15-minute CI timeout; reason: the
  workflow timeout is unchanged and the tier records/reduces or reports the
  constraint rather than hiding it.
- **Module root and charter wording.** The proposal uses
  `talma_collections/lib/std/` to keep inherited M8c's exact module-set
  assertion unmodified. If a later decision requires modules in
  `talma_stdlib/lib/std/`, the M8c assertion is a required gate change and the
  STOP condition applies; owner: architect/auditor before implementation.
- **Default build-driver second root (`-I` contract).** `talma_build.sh root.talma`
  resolves only `talma_stdlib/lib` by default. The item 3 user contract is
  explicit: pass `-I talma_collections/lib` to `talma_build.sh` (which appends
  the default stdlib root), or pass both `-I talma_collections/lib -I
  talma_stdlib/lib` to direct `M8`; the root `README.md` Build section states
  this contract. Owner: later build-driver/tooling tier (after item 3). Trigger:
  the first user-facing default build command or first tool that must resolve
  item 3 modules without an extra `-I`, or a later proposal that changes
  `talma_build.sh`; reason: changing the inherited m8 driver/default roots now
  would touch inherited m8 driver gates and is outside this library-only arc.
- **No performance claim in this increment.** Owner: tier FREEZE_READINESS and
  phase-2 tool measurements. Trigger: any timing claim; reason: all claims
  here are derived or measured correctness facts, with commands and outputs
  in §2, and no tier has landed.
