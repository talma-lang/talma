# talma_c1 freeze-readiness: error-path types `std/option`, `std/result`, `std/error`

Built and self-hosting from the `talma_m8` seed, with all inherited gates and
the model corpus green. This is the as-built record for
`talma_c1/PROPOSAL.md` and the `talma_c1` row of
`talma_collections/ARC-PROPOSAL.md` §5.1. `talma_c1` is the first tier of
phase 1 item 3; `talma_c2` through `talma_c7` remain.

- Source: `talma_c1/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_m8/src/compiler.talma`.
- Parent/frozen seed: `talma_c1/frozen.clif`, 1104842 bytes, 41931 lines,
  sha256 `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_m8/frozen.clif`.
- Gate command: `bash talma_c1/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 1m31.6s,
  within the unchanged 15-minute CI timeout.
- Gate: `talma_c1/check-step.sh`, 6200 lines, 343530 bytes, mode 755,
  sha256 `9c0b9b022a26531679b02d88e319359bb08b9938a76f99056535365e24b4d73f`,
  `bash -n` clean.
- Records: `talma_c1/PROPOSAL.md`, 262 lines, 12647 bytes, sha256
  `ff2206c65f9df3e7b520fd9793a58c6f8a7c06b55db0a19f42cae751b7694098`;
  this file.
- Library modules (`talma_collections/lib/std/`):
  - `option.talma`, 3 lines, 89 bytes, sha256
    `69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7`.
  - `result.talma`, 3 lines, 94 bytes, sha256
    `35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb`.
  - `error.talma`, 11 lines, 216 bytes, sha256
    `195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38`.
- Fixtures (committed, no binaries):
  - `test/option_result_error.talma`, 59 lines, 1865 bytes, sha256
    `6f5ba3512e41392513ca4af73f12d89ead0fcd9c5096c223cd87cf45dc757e43`.
  - `test/boundary_nested.talma`, 67 lines, 3337 bytes, sha256
    `601da25def02f8d721593e32250447f0ab5185474fbe4716afbde337847f9194`.
  - `test/string_payload.talma`, 46 lines, 1628 bytes, sha256
    `49745ecd43c9903af88aa4c488be22a25a8d1a320c737b9bc667746a1b2e665d`.
  - `test/use_option.talma`, 3 lines, 104 bytes, sha256
    `131148586fcf5987e4670099de6f9dcfea87392b4cb93f844def637c67b13afd`.
  - `test/use_result.talma`, 3 lines, 108 bytes, sha256
    `f1aaab419abfaaab4cd626cb08d7606c1f9e30165c90d10d7bd43332d59cc376`.
  - `test/use_error.talma`, 3 lines, 93 bytes, sha256
    `8218c7a2193e4b389a220586edba83a10a68d0f5b0695572fdd45930c86354fd`.
  - `test/fail_collision.talma`, 4 lines, 113 bytes, sha256
    `25a3a87b932d1717968513e80847bb88aaa75879b53181dcc105fe4874296be4`.
  - `test/fail_missing.talma`, 2 lines, 46 bytes, sha256
    `c9f4d4956ea79c05c5f5cf968569a839bbe1a0f084f1fecc4ba8569c24111394`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `valgrind-3.28.1`; `sha256sum (GNU coreutils) 9.12`;
  seed-built binary 351832 bytes.

## Baseline verification

```
$ git rev-parse HEAD
572d6cbda52aed16bafbbf083f044b4ae6a73830
$ git status --short
(empty before changes)
$ wc -l talma_m8/src/compiler.talma
12153 talma_m8/src/compiler.talma
$ sha256sum talma_m8/src/compiler.talma talma_m8/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_m8/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_m8/frozen.clif
$ wc -c talma_m8/frozen.clif
1104842 talma_m8/frozen.clif
$ git ls-tree -r --name-only 572d6cb talma_collections
talma_collections/ARC-PROPOSAL.md
$ git cat-file -e 572d6cb:talma_collections/lib
(talma_collections/lib absent at baseline)
$ git cat-file -e 572d6cb:talma_c1
(talma_c1 absent at baseline)
```

`talma_stdlib/lib/std/` still contains exactly the eight baseline files with
the arc proposal §2.1 hashes; the c1 gate checks each hash:

```
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8  args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d  bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553  dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b  env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499  io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667  path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392  stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7  sys.talma
```

The source and seed copies were checked with `cmp -s` against `talma_m8`;
both exited 0.

## Module contract, compile/run, and emitted layout

Modules contain only the settled export, `malloc` extern, and `data` forms:

```
option.talma: (export Option) / (extern "malloc" ((size i64)) ptr) /
              (data (Option A) (Some (v A)) (None))
result.talma: (export Result) / (extern "malloc" ((size i64)) ptr) /
              (data (Result A E) (Ok (v A)) (Err (e E)))
error.talma:  (export Error) / (extern "malloc" ((size i64)) ptr) /
              (data Error (IoError (errnoValue i64)) (InvalidArgument)
                (EmbeddedNul) (InvalidHandle) (OutOfRange)
                (InsufficientCapacity) (InvalidUtf8) (SizeLimit))
```

Measured with the seed-built compiler
(`talma_c1/frozen.clif` assembled to `/tmp/c1meas/M8`) and fixtures compiled
with `-I talma_collections/lib -I talma_stdlib/lib`:

| check | command condition | observed |
|---|---|---|
| standalone module compile | `M8 -I talma_collections/lib std/<m>.talma` | `option` exit 0, 4068-byte `.clif`; `result` exit 0, 4068 bytes; `error` exit 0, 11286 bytes |
| minimal per-module fixtures | `use_option` / `use_result` / `use_error` | compile exit 0 (7363 / 7544 / 12029 bytes `.clif`), run exit 0 |
| positive fixture | `option_result_error.talma` | compile exit 0 (31060-byte `.clif`), run exit 0 |
| boundary/nested fixture | `boundary_nested.talma` | compile exit 0 (49115-byte `.clif`), run exit 0 |
| String-payload fixture | `string_payload.talma` | compile exit 0 (30887-byte `.clif`), run exit 0 |

Positive fixture emitted symbols (grep -F verified in the gate): constructors
`%v$$std_2foption$$Some$i64`, `%v$$std_2foption$$None$i64`,
`%v$$std_2fresult$$Ok$i64$i64`, `%v$$std_2fresult$$Err$i64$i64`, and all
eight `%v$$std_2ferror$$*` constructors; accessors
`%v$$std_2ferror$$IoErrorErrnoValue` (called directly in the fixture) plus
generic accessors `%v$$std_2foption$$Some$i64V`,
`%v$$std_2fresult$$Ok$i64$i64V`, `%v$$std_2fresult$$Err$i64$i64E` (used by
pattern-binder lowering); drop walkers
`%talmaDropT$$std_2foption$$Option$i64`,
`%talmaDropT$$std_2fresult$$Result$i64$i64`,
`%talmaDropT$$std_2ferror$$Error`. The boundary fixture emits nested symbols
including `%v$$std_2foption$$Some$T$$std_2foption$$Option$i64`,
`%talmaDropT$$std_2foption$$Option$T$$std_2foption$$Option$i64`, and
`%talmaDropT$$std_2fresult$$Result$T$$std_2foption$$Option$i64$T$$std_2ferror$$Error`.
The String fixture emits `%v$$std_2foption$$Some$String`,
`%v$$std_2fresult$$Ok$String$T$$std_2ferror$$Error`,
`%v$$std_2fresult$$Err$String$T$$std_2ferror$$Error`, `%talmaDropString`, and
the `Option$String` / `Result$String$Error` drop walkers.

**Derived layout rule and measured values.** From the A4 header (16 bytes,
payload at `base + 16`, 8-byte field slots) the derived cell sizes are
`Option$A` `None` 16 and `Some` 24; `Result$A$E` `Ok`/`Err` 24; `Error`
nullary 16 and `IoError` 24; a `String` payload adds one `24 + len` String
cell. Allocation constants read from the emitted `.clif` match: `Option$i64`
`Some` 24, `None` 16; `Result$i64$i64` `Ok` 24, `Err` 24; `Error` `IoError`
24, `InvalidArgument` 16; `Option$String` `Some` 24, `None` 16;
`Result$String$Error` `Ok` 24, `Err` 24; `talmaStrCopy` allocates
`24 + len` (`iconst 24; add len; malloc`). Falsifier: any measured constant
size differing from these values, or a nullary variant emitted as an
immediate without compiler support.

## Gate evidence

`bash talma_c1/check-step.sh` ran from the repository root in 1m31.6s and
exited 0 with the final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the `(s1-model)`
model corpus, and m1-m8 all passed; the new C1 block printed:

```
(C1a) c1 modules, malloc, old stdlib hashes, positive/boundary, before-failing ok
(C1b) string_payload MFL: MFL 11 11 0
(C1b) valgrind valgrind-3.28.1 clean on string_payload (==7953== ERROR SUMMARY: 0 errors from 0 contexts)
(C1b fault opt_ctor) positive fixture failed to compile under Some->Sum
(C1b fault res_ctor) positive fixture failed to compile under Ok->Good
(C1b fault err_ctor) positive fixture failed to compile under InvalidArgument->BadArgument
(C1b fault malloc_option) compile failed under malloc removal
(C1b fault malloc_result) compile failed under malloc removal
(C1b fault malloc_error) compile failed under malloc removal
(C1b fault opt_drop) string_payload rc=0 LIVE=1
(C1b fault res_drop) string_payload rc=0 LIVE=1
(C1c) collision diagnostic ok: tier11: .../fail_collision.talma:3:1: import name collides with local or earlier import: Option
(C1c) missing-module diagnostic ok: tier11: .../fail_missing.talma:1:1: module not found: module search: std/noSuchModule searched: ...
(C1c) boundary/nested, Error nullary/IoError, String payload arms ran exit 0
(C1d) c1/m8 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction ok
```

**Before-failing arms.** Each `use_<module>.talma` compiles and runs exit 0
with both roots; with `-I talma_stdlib/lib` only and with an empty `-I` root
each fails nonzero with `module not found` and `std/<module>` in stderr.
Baseline at 572d6cb had `talma_collections/lib/` and `talma_c1/` absent, so
no fixture could import the modules before this tier.

**Positive and boundary arms.** Module set in `talma_collections/lib/std` is
exactly `error.talma option.talma result.talma`; each module declares
`(extern "malloc" ((size i64)) ptr)`; old root module set is exactly the
eight baseline files with the hashes above. Positive fixture
`option_result_error.talma` covers cross-module construction, pattern
matching, constructors (`some`, `none`, `ok`, `err`, and all eight `Error`
constructors), the `ioErrorErrnoValue` accessor, i64 payloads, and a bound
String payload, and exits 0 only when all checks pass. Boundary fixture
`boundary_nested.talma` covers nullary `None`/`Error` variants, `IoError`,
and nested `Option`/`Result` types (`Option (Option i64)`,
`Result (Option i64) Error`, `Option (Result i64 Error)`) and exits 0 only on
success.

**String-payload drop, interposer, and Valgrind.** `string_payload.talma`
binds literals to `let` bindings, constructs `Some`/`Ok`/`Err` with String
payloads, and matches inline so the synthesized drop walkers free the String
cells. The c1-owned malloc/free interposer reports `MFL 11 11 0`:
`MALLOC == FREE`, `LIVE == 0`, and `MALLOC = 11 > 0`. Valgrind 3.28.1 with
`--leak-check=full --error-exitcode=99` exits 0 and reports
`ERROR SUMMARY: 0 errors from 0 contexts`, no invalid reads/writes, and no
definite leak. When Valgrind is absent the gate prints an explicit info skip;
this host has it. Instrument limits: the interposer counts libc `malloc`/`free`
calls only and cannot attribute a missing free to a field; Valgrind does not
see RC imbalance that nets to zero; the fixed point is blind to library-only
modules.

**Fire-on-fault arms** (all use match-nonempty `sed` assertions checked with
`cmp -s`; faults run on scratch library copies):

| fault | mutation | measured result |
|---|---|---|
| option constructor | `(Some (v A))` -> `(Sum (v A))` | positive fixture compile exit 1 (`unknown variant in match pattern`); gate fails if it compiles |
| result constructor | `(Ok (v A))` -> `(Good (v A))` | positive fixture compile fails; gate fails if it compiles |
| error constructor | `(InvalidArgument)` -> `(BadArgument)` | positive fixture compile fails; gate fails if it compiles |
| malloc extern removed | delete `(extern "malloc" ((size i64)) ptr)` from each module in turn | single-module fixture compile exits 139 with zero-byte `.clif` (F3 crash, core disabled with `ulimit -c 0`); gate requires nonzero |
| option payload/drop | `(Some (v A))` -> `(Some (v i64))` | String fixture compiles and runs, interposer `LIVE=1`; gate requires `LIVE > 0` or failure |
| result payload/drop | `(Err (e E))` -> `(Err (e i64))` | String fixture compiles and runs, interposer `LIVE=1`; gate requires `LIVE > 0` or failure |

**Failure diagnostics.** `fail_collision.talma` (local `(data (Option A) ...)`
plus `(use "std/option")` with a `malloc` extern) exits nonzero with
`import name collides with local or earlier import: Option`.
`fail_missing.talma` exits nonzero with `module not found` naming
`std/noSuchModule`. Importing a c1 module without the new `-I` root is the
before-failing arm above (old root and empty root both fail).

**Identity checks.** `cmp -s` verifies `talma_c1/src/compiler.talma` equals
`talma_m8/src/compiler.talma` and `talma_c1/frozen.clif` equals
`talma_m8/frozen.clif`; fixed-point gates (5) `clif_A == clif_B` and (8)
`clif_B == clif_C` match; `talma_c1/frozen.clif` equals converged `clif_B`,
size 1104842, sha256 `390b27...`; c1 source sha256 `f0b7c6...`; own `.clif`
has zero prelude functions; source has no top-level `use`/`export`; seed
self-reproduction (`B` emitting `$SRC`) equals `talma_c1/frozen.clif`.

## Inherited gate preservation

`diff -u talma_m8/check-step.sh talma_c1/check-step.sh` contains only three
hunks: the header `SRC`/`PARENT_FROZEN` paths, the echo and steps (1)-(7)
tier labels plus gate (5) info, and the appended C1 block before the final
size line (6200 lines vs 5903, +292 lines after `@@ -5899,5 +5899,302 @@`).
No inherited assertion, fixture, cap, timeout, threshold, model-corpus call,
or existing `talma_m8`/earlier-tier path reference was changed; inherited m8
path assertions stay green because `talma_m8` files remain and the c1 source
and seed are byte-identical.

## Derived layout, allocation, and complexity

- `Option`/`Result`/`Error` construction and drop are `O(1)` per cell; a
  `String` payload adds one `24 + len` String cell dropped through the
  generated walker.
- No compiler pass changes, so no compile-time complexity changes and no
  three-size compile-time scaling set applies.
- Falsifier for layout/allocation: a measured cell size differing from the
  table above, a String payload not dropped (`LIVE > 0` in the instrument
  fixture), or a required compiler-source diff.
- Falsifier for the fixed-point blindness claim: a c1/m8 compiler-source diff
  or a parent/child emit difference on the same source.

## Measurement statement

`talma_c1` makes no performance claim. The compiler source, seed, old stdlib
source, and existing cell shapes are unchanged, so the existing five workloads
and strings benchmarks are not affected and were not rerun. No
`talma_c1/RESULTS.md` is added. `BENCHMARKS.md` changes only the current-gate
sentence and adds the c1 no-performance-claim note; all benchmark numbers and
historical records are unchanged.

## Findings disposition

- **F3 data-without-malloc latent crash** (carried from strings closure): all
  three c1 modules declare `(extern "malloc" ((size i64)) ptr)`; the compiler
  crash is not fixed. Reproducer: removing a module's `malloc` extern makes
  the single-module fixture compile exit 139 with zero output.
- **Direct String-literal Valgrind temporaries** (carried as fixture
  discipline): c1 fixtures bind String literals to `let` bindings and use
  non-tail continuation shapes so drops emit; no compiler fix. The
  String-payload instrument fixture is clean under both interposer and
  Valgrind.
- **Generic field accessor surface** (new tracked finding): generic
  monomorphization mangles variant names before accessor synthesis
  (`Some$i64V`, `Ok$i64$i64V`, `Err$i64$i64E`); these accessors are emitted
  and used by pattern-binder lowering, but a direct surface call such as
  `(someV i64 a)` fails with `unknown function`. The concrete `Error`
  accessor `ioErrorErrnoValue` is callable. Owner: compiler/monomorphization
  tier; reproducer: `(use "std/option")(defn main () i32 (let a (some i64 42)
  (if (icmpEq (someV i64 a) 42) 0 1)))` compile exit 1 `unknown function`.
- **Heap data parameter drop leak** (new tracked finding): passing a
  let-bound heap `data` value such as `Option i64` or `Error` to a user helper
  function leaks one cell under the interposer
  (`(defn errCode ((e Error)) i64 (match e ((IoError n) n) (_ 0)))` plus main
  `(let e (ioError 2) (let n (errCode e) (if (icmpEq n 2) 0 1)))` reports
  `MFL 1 0 1`). Inline matching reports `LIVE=0`. This is existing compiler
  RC/drop-placement behavior, not changed in c1; the String-payload
  instrument fixture matches inline. Owner: compiler/RC ownership tier.
- **Lexing/drop-shape condition** (observed as part of the same behavior):
  `(let s "hello" (if (icmpEq (stringLen s) 5) 0 1))` reports `MFL 1 0 1`,
  while binding the length to an intermediate `let` reports `MFL 1 1 0`;
  c1 fixtures use the latter shape.
- Other carried findings in `talma_collections/ARC-PROPOSAL.md` §7 remain
  carried or deferred and are not fixed in c1. c1 adds no combinators, no
  `Error` formatting, and no new surface.

## Deviations and limitations

- No deviation from the settled module contract or the allowed file list.
- The gate's malloc-removal faults trigger the inherited F3 compiler crash
  (exit 139) and print a shell `Segmentation fault (core dumped)` message;
  the gate runs those compiles with `ulimit -c 0` in the scratch directory and
  requires nonzero exit. No core file is left in the repository.
- The local full gate run took 1m31.6s, well within the unchanged 15-minute
  CI timeout; no gate split or reduction was needed.
- C1 fixtures compile with `-I talma_collections/lib -I talma_stdlib/lib` (or
  `talma_build.sh <root> -I talma_collections/lib`); `talma_build.sh` is
  unchanged.
