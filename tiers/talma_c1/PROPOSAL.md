# talma_c1 proposal: error-path types `std/option`, `std/result`, `std/error`

As-built record for the first tier of the phase 1 item 3 arc
(`talma_collections/ARC-PROPOSAL.md` §3.6 and §5.1). Baseline:
`main` at `572d6cbda52aed16bafbbf083f044b4ae6a73830`, working tree clean.
Parent seed: `talma_m8/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, and compiler decision

`talma_c1` adds three library modules under `talma_collections/lib/std/`:
`option.talma` (`std/option`), `result.talma` (`std/result`), and
`error.talma` (`std/error`). The modules declare ordinary generic and
non-generic `data` types. The compiler source and frozen seed remain
byte-identical copies of `talma_m8`. No compiler type, builtin, parser form,
prelude helper, cell shape, drop rule, loader rule, or old stdlib module is
added or changed.

**Compiler decision.** The existing compiler already provides generic `data`,
monomorphization, cross-module data export units, drop synthesis, and the
`malloc` extern requirement (F3). The probes in
`talma_collections/ARC-PROPOSAL.md` §2 and the c1 fixtures compile and run
through the m8 seed without a compiler change. Falsifier: any required diff
to `talma_m8/src/compiler.talma`, or an emitted `.clif` difference between the
parent m8 seed and the c1 child on the same source.

**Scope.** Create `talma_collections/lib/std/option.talma`,
`result.talma`, `error.talma`; copy `talma_m8/src/compiler.talma` and
`talma_m8/frozen.clif` byte-identically into `talma_c1/`; create
`talma_c1/PROPOSAL.md`, `talma_c1/FREEZE_READINESS.md`,
`talma_c1/check-step.sh`, and `talma_c1/test/` fixtures; update
`.github/workflows/ci.yml`, `README.md`, `docs/PERFORMANCE_DISCIPLINE.md`, and
`BENCHMARKS.md` only for the current gate and tier state. **Out of scope:**
later tiers `talma_c2` through `talma_c7` (`std/buffer`, `std/array`,
`std/compare`, `std/sort`, `std/map`, `std/set`, `std/fallible`), compiler
changes, old stdlib changes, `talma_m8` changes, `talma_build.sh`,
`talma_collections/ARC-PROPOSAL.md`, `RESULTS.md`, Fungal files, and any
performance claim.

---

## 2. Baseline and parent identity

Auditor-observed baseline at `572d6cbda52aed16bafbbf083f044b4ae6a73830`:

- `talma_m8/src/compiler.talma`: 12153 lines, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_m8/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- `talma_stdlib/lib/std/` contains exactly `args.talma`, `bytes.talma`,
  `dir.talma`, `env.talma`, `io.talma`, `path.talma`, `stat.talma`,
  `sys.talma` with the hashes recorded in
  `talma_collections/ARC-PROPOSAL.md` §2.1.
- `talma_collections/lib/std/` and `talma_c1/` do not exist.
- Current correctness gate: `bash talma_m8/check-step.sh`. CI runs Rust
  1.99.1, the assembler build, `bash assembler/check-step.sh`, and the current
  tier gate.

The gate measures the parent identity and the absence of the modules again
before and during the c1 run; `talma_c1/FREEZE_READINESS.md` records the
commands and outputs.

---

## 3. Module contract and library root decision

The settled contract is the arc proposal §3.6 text, unchanged:

`std/option`:
```
(export Option)
(extern "malloc" ((size i64)) ptr)
(data (Option A) (Some (v A)) (None))
```
Type parameter order is `(Option A)`; patterns are `Some`/`None`; constructors
are `some`/`none`. The data export unit carries the type, variants,
constructors, pattern names, and field accessors.

`std/result`:
```
(export Result)
(extern "malloc" ((size i64)) ptr)
(data (Result A E) (Ok (v A)) (Err (e E)))
```
Type parameter order is `(Result A E)` (value first, error second); patterns
are `Ok`/`Err`; constructors are `ok`/`err`.

`std/error`:
```
(export Error)
(extern "malloc" ((size i64)) ptr)
(data Error
  (IoError (errnoValue i64))
  (InvalidArgument)
  (EmbeddedNul)
  (InvalidHandle)
  (OutOfRange)
  (InsufficientCapacity)
  (InvalidUtf8)
  (SizeLimit))
```
Constructors are `ioError`, `invalidArgument`, `embeddedNul`,
`invalidHandle`, `outOfRange`, `insufficientCapacity`, `invalidUtf8`, and
`sizeLimit`. No helper functions or combinators are added in c1.

Each module declares `(extern "malloc" ((size i64)) ptr)` because it contains
a `data` form and the F3 data-without-malloc compiler crash applies otherwise.

**Library root decision.** The modules live only under
`talma_collections/lib/std/`. The old root `talma_stdlib/lib/std/` keeps its
eight baseline files and hashes. Inherited m8 gate policy blocks assert the
old root's exact eight-file module set and per-module exports, externs, and
declarations (`talma_m8/check-step.sh`); adding a file to the old root or
editing an old module would fail those assertions. Direct compiler fixtures
pass both roots: `-I talma_collections/lib -I talma_stdlib/lib`. The
`talma_build.sh <root> -I talma_collections/lib` contract works because the
driver appends the default `talma_stdlib/lib` root after user roots.
`talma_build.sh` is unchanged.

---

## 4. Derived layout, allocation, and complexity

**Derived cell rule.** The A4 header is 16 bytes with the payload pointer at
`base + 16`, and each field occupies an 8-byte slot. Derived from this rule:
`Option$A` `None` is a 16-byte cell and `Some` is a 24-byte cell;
`Result$A$E` `Ok` and `Err` are each 24-byte cells; `Error` nullary variants
are 16-byte cells and `IoError` is a 24-byte cell. A `String` payload adds one
`24 + len` String cell owned through the normal RC field drop chain. Cell
construction and drop are `O(1)` per cell. There is no compiler pass change,
so there is no compile-time scaling obligation.

**Falsifier.** Measured cell allocation sizes differ from these values, or a
nullary variant is emitted as an immediate without compiler support.

**Measured as built** (compiler built from `talma_c1/frozen.clif`, fixtures
compiled with `-I talma_collections/lib -I talma_stdlib/lib`, allocation
constants read from emitted `.clif`): `Option$i64` `Some` 24, `None` 16;
`Result$i64$i64` `Ok` 24, `Err` 24; `Error` `IoError` 24, `InvalidArgument`
16; `Option$String` `Some` 24, `None` 16; `Result$String$Error` `Ok` 24, `Err`
24; `talmaStrCopy` allocates `24 + len`. Commands and outputs are in
`talma_c1/FREEZE_READINESS.md`.

---

## 5. Gate plan and fixtures

`talma_c1/check-step.sh` copies the `talma_m8/check-step.sh` body, adapts only
the top-level `SRC`, `PARENT_FROZEN`, header/echo, and steps (1)-(8) tier
labels, keeps all inherited gate blocks unmodified, and appends a C1 block
before the final size line.

Fixtures under `talma_c1/test/`:

- `option_result_error.talma`: positive cross-module construction, pattern
  matching, constructors, `Error` accessor, i64 payloads, all `Error`
  variants, and a bound String payload.
- `boundary_nested.talma`: nullary boundary cases and nested `Option`/`Result`
  generic types.
- `string_payload.talma`: `Some`/`Ok`/`Err` with bound String literals,
  matched inline so the synthesized drop walkers free the payload; run under a
  c1 malloc/free interposer and Valgrind.
- `use_option.talma`, `use_result.talma`, `use_error.talma`: minimal
  single-module fixtures for before-failing (`module not found` with the old
  root or an empty root), malloc-extern removal, and standalone module checks.
- `fail_collision.talma`: local `(Option A)` plus `(use "std/option")` with a
  `malloc` extern so F3 does not hide the collision.
- `fail_missing.talma`: `(use "std/noSuchModule")`.

C1 gate arms:

- Before-failing: each `use_<module>` fixture fails with `module not found`
  naming the module when compiled with only the old root or an empty root.
  Baseline state: `talma_collections/lib/std/` did not exist at 572d6cb.
- Positive: compile, assemble, link, and run the positive fixture with both
  roots; require exit 0; verify emitted generic constructors, accessors, and
  drop walkers; verify module set and each module's `malloc` extern; verify
  the old root's eight files and baseline hashes.
- Fire-on-fault: match-nonempty `sed` mutations on scratch copies require
  positive-fixture failure for constructor/export changes, compile failure for
  removed `malloc` externs, and `LIVE > 0` or compile/run failure for corrupted
  payload field/drop declarations under the String-payload interposer.
- Boundary/failure: run boundary and positive fixtures; check duplicate-import
  collision diagnostic and missing-module diagnostic.
- Instrument: c1 interposer requires expected exit, `MALLOC == FREE`,
  `LIVE == 0`, and `MALLOC > 0`; Valgrind memcheck requires `ERROR SUMMARY: 0
  errors`, no invalid read/write, and no definite leak, with an explicit info
  skip and version record when absent. Instrument limits: the interposer
  counts malloc/free only and cannot attribute a missing free to a field;
  Valgrind does not see RC imbalance that nets to zero; the fixed point is
  blind to library-only modules.
- Identity: c1 source and seed equal `talma_m8` source and seed; fixed-point
  gates (5) and (8); seed size and sha256; zero prelude in own `.clif`; source
  has no top-level `use`/`export`; self-reproduction against `talma_c1/frozen.clif`.

---

## 6. Findings disposition

- F3 data-without-malloc: every c1 data module declares the `malloc` extern;
  the latent compiler crash is not fixed. Reproducer: removing a module's
  `malloc` extern in a scratch copy makes the single-module fixture compile
  fail (exit 139 observed).
- Direct String-literal valgrind temporaries: c1 fixtures bind String literals
  to `let` bindings and match inline so payload drops run; no compiler fix.
- Other carried findings in `talma_collections/ARC-PROPOSAL.md` §7 stay
  carried or deferred and are not fixed in c1.
- c1 adds no combinators, no formatting for `Error`, and no new surface.

---

## 7. Measurement statement

c1 records derived layout/allocation and functional instruments in
`talma_c1/FREEZE_READINESS.md` and makes no performance claim. The compiler
source, seed, old stdlib source, and existing cell shapes are unchanged, so
the existing five workloads and strings benchmarks are not affected and are
not rerun. No `RESULTS.md` is added. `BENCHMARKS.md` changes only the current
gate sentence and adds the c1 no-performance-claim note.

---

## 8. As-built results and deviations

All three modules are implemented at the contract text above and compile
standalone and cross-module through the m8 seed with no compiler change.
The parent seed and c1 seed are byte-identical (1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`), and the
c1 compiler source is byte-identical to `talma_m8/src/compiler.talma` (12153
lines, sha256
`f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`).

Measured results: `bash talma_c1/check-step.sh` exits 0 with final line
`all checks passed (.clif size: 1104842 bytes)` in about 1m32s; inherited m1
through m8 gates and the model corpus are green; `string_payload.talma`
reports `MFL 11 11 0` under the c1 interposer and Valgrind 3.28.1 reports
`ERROR SUMMARY: 0 errors`; fault arms fail as required (constructor mutations
fail to compile, malloc-extern removals compile-fail with exit 139, payload
field corruptions produce `LIVE=1`). Full fixture outputs, fault results,
module hashes, old-stdlib hashes, and instrument limits are recorded in
`talma_c1/FREEZE_READINESS.md`.

**Deviations and tracked findings.** The charter's settled module contract is
implemented verbatim. Generic field accessors (`Some$i64V`, `Ok$i64$i64V`,
`Err$i64$i64E`) are emitted and used by pattern-binder lowering, but a direct
surface call such as `(someV i64 a)` is rejected as `unknown function` after
generic monomorphization; the concrete `Error` accessor `ioErrorErrnoValue` is
callable. This is recorded as a compiler/monomorphization finding, not fixed
in c1. Passing let-bound `data` values (`Option i64`, `Error`) to user helper
functions leaks one cell under the interposer in the existing RC/drop
placement behavior; the String-payload instrument fixture matches inline so
drops fire and the required `LIVE == 0` evidence holds. Both findings are
recorded with minimal reproducers in `talma_c1/FREEZE_READINESS.md`. No
compiler, old stdlib, seed, build-driver, or gate assertion outside the c1
block was changed.
