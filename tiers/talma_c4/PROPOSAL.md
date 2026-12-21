# talma_c4 proposal: ordering (`std/compare` and in-place `std/sort`)

As-built record for the fourth tier of the phase 1 item 3 arc
(`talma_collections/ARC-PROPOSAL.md` §3.4, §3.5, §3.7, §4, §5.1, §5.2, §6, and
§7). Baseline: `main` at
`367b0de27856835c51dc55f014455c985d712bb8`, working tree clean. Parent seed:
`talma_c3/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, compiler decision, and library root

`talma_c4` adds the ordering surface as two library modules under
`talma_collections/lib/std/`: `std/compare` exports `cmpI64`, `cmpBytes`, and
`cmpString`; `std/sort` exports `sortI64` and `sortBy` (in-place binary
heapsort over `Array`). The compiler source and frozen seed are
byte-identical copies of `talma_c3`. No compiler type, builtin, parser form,
prelude name, cell shape, drop rule, loader rule, old stdlib module,
`talma_build.sh`, `talma_m8`, or Fungal file is changed.

**Compiler decision.** The measured c3 seed already provides ordinary `defn`
with `FnType` parameters, indirect closure calls, `String` builtins
`stringLen`/`stringByte`, integer comparisons, `idiv`, `loadI8`, and the
`Array` surface `arrLen`/`arrGet`/`arrSet`. Both modules compile standalone
and through fixtures with the c3 seed; `sortBy` takes an `FnType` parameter on
a non-generic `defn`, calls the supplied closure indirectly, and returns the
same `Array` handle with no compiler change. Falsifier: any required diff to
`talma_c3/src/compiler.talma`, any new prelude function name beyond existing
`stringLen`/`stringByte` support, or an emitted `.clif` difference between the
parent c3 seed and the child c4 seed on the same source. None was observed;
gates C4a and C4d measure the standalone compile and source/seed identity.

**Scope as built.** Create `talma_collections/lib/std/compare.talma` and
`talma_collections/lib/std/sort.talma`; `talma_c4/src/compiler.talma` and
`talma_c4/frozen.clif` as byte-identical copies of c3; `talma_c4/PROPOSAL.md`,
`talma_c4/FREEZE_READINESS.md`, `talma_c4/check-step.sh`, and `talma_c4/test/`
fixtures; update `.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`, and
`docs/PERFORMANCE_DISCIPLINE.md`. `std/map`, `std/set`, `std/fallible`, tiers
`talma_c5` through `talma_c7`, compiler changes, old stdlib changes, existing
c1-c3 module source, `talma_build.sh`, `talma_m8`,
`talma_collections/ARC-PROPOSAL.md`, `docs/TOOL_LANGUAGE_PLAN.md`,
`RESULTS.md`, Fungal files, and benchmark reruns are out of scope.

**Library root decision.** The two modules live only under
`talma_collections/lib/std/`. The old root `talma_stdlib/lib/std/` keeps its
eight baseline files and hashes. Direct fixtures pass both roots:
`-I talma_collections/lib -I talma_stdlib/lib`. The unchanged driver contract
is `talma_build.sh <root> -I talma_collections/lib`, because the driver
appends `talma_stdlib/lib` after user roots.

---

## 2. Baseline

Auditor-observed baseline at `367b0de27856835c51dc55f014455c985d712bb8` on
clean main, confirmed before implementation:

- `talma_c3/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_c3/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c2/frozen.clif`, `talma_c1/frozen.clif`, and
  `talma_m8/frozen.clif`.
- `talma_stdlib/lib/std/` contains exactly `args.talma`, `bytes.talma`,
  `dir.talma`, `env.talma`, `io.talma`, `path.talma`, `stat.talma`, and
  `sys.talma` with the hashes in `talma_collections/ARC-PROPOSAL.md` §2.1.
- `talma_collections/lib/std/` contains exactly `array.talma`, `buffer.talma`,
  `error.talma`, `option.talma`, and `result.talma`; `talma_c4/`,
  `compare.talma`, and `sort.talma` do not exist. The c3 module hashes are:
  `array.talma` `9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c`,
  `buffer.talma` `6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4`,
  `option.talma` `69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7`,
  `result.talma` `35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb`,
  `error.talma` `195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38`.
- Current correctness gate: `bash talma_c3/check-step.sh`; CI builds the
  0.137.1 assembler under Rust 1.99.1, runs `bash assembler/check-step.sh`,
  then runs the current tier gate.
- Branch `talma-c4-ordering` at baseline had no commits and no draft files.

The c4 gate rechecks old stdlib, c1, c2, and c3 module hashes, the absent
modules before this tier (c3-only, old, and empty roots), and the c3 identity;
commands and outputs are in `talma_c4/FREEZE_READINESS.md`.

---

## 3. Module contracts and behavior

### 3.1 `std/compare`

`talma_collections/lib/std/compare.talma` has exactly this public surface and
extern declaration:

```
(export cmpI64 cmpBytes cmpString)
(extern "exit" ((code i32)) noreturn)
```

The module has no `use` imports, no `data` declaration, one source extern
(`exit`), and no public allocation or retained-pointer surface. Private
helpers `cmpByteAt`, `cmpBytesGo`, and `cmpStringGo` stay private. The module
declares no `malloc`/`free`/`memcpy` externs because it has no data form and
performs no allocation. Because `cmpString` uses the existing `stringLen` and
`stringByte` builtins, the compiler injects the existing string/RC prelude
(including its `malloc`/`free`/`memcpy` externs) into emitted programs that
use `cmpString`; that prelude is compiler-owned and carries no compare module
data cell or compare allocation call. Falsifier: any source extern other than
`exit`, any data declaration, any import, or any allocation call in the three
public compare functions.

**Comparator contract.** Each function returns `-1` when `a < b`, `0` when
equal, and `1` when `a > b`, and defines a total order over its domain:

- `cmpI64 (a i64) (b i64) -> i64`: numeric comparison using `icmpLt` and
  `icmpGt`, with no subtraction, so `i64` min and max values do not overflow.
  Time is `O(1)`; allocation count is 0.
- `cmpBytes (a ptr) (aLen i64) (b ptr) (bLen i64) -> i64`: unsigned byte
  lexicographic comparison over `0..255` using `(iand (loadI8 ...) 255)`.
  When one byte sequence is a prefix of the other, the shorter sequence is
  less. Time is `O(min(aLen, bLen))`; extra space is `O(1)` scalar state;
  allocation count is 0; no pointer is retained. The module traps `exit 136`
  before any pointer arithmetic when `aLen < 0` or `bLen < 0`, or when
  `aLen > 0` with `a == 0`, or `bLen > 0` with `b == 0`. Zero length with a
  null pointer returns through the length comparison without a byte load.
- `cmpString (a String) (b String) -> i64`: unsigned byte lexicographic
  comparison over `stringLen` and `stringByte`, shorter prefix less. There is
  no UTF-8 normalization, validation, or collation; UTF-8 multibyte strings
  order by their encoded bytes. Time is `O(min(byte lengths))`; extra space is
  `O(1)`; allocation count is 0.

### 3.2 `std/sort`

`talma_collections/lib/std/sort.talma` has exactly this public surface and
import:

```
(export sortI64 sortBy)
(use "std/array")
```

The module has no externs, no `data` declaration, no `Result`/`Error` returns,
and no public allocation or copy surface. Private helpers `sortSetSlot`,
`sortI64Sift`, `sortI64Build`, `sortI64Extract`, `sortBySift`, `sortByBuild`,
and `sortByExtract` stay private. The module uses only `arrLen`, `arrGet`, and
`arrSet`; it does not access raw backing pointers and declares no
`malloc`/`free`/`memcpy`/`exit` extern.

- `sortI64 (a Array) -> Array`: sorts all `len` `i64` elements ascending by
  signed numeric value using in-place binary heapsort, with direct signed
  comparisons and no subtraction overflow. It handles `i64` min and max values.
  It returns the same `Array` handle after mutating slots. When `len == 0` or
  `len == 1` it returns the same handle without touching slots or comparing.
  Allocation count is 0; no copy is made.
- `sortBy (a Array) (cmp (FnType (i64 i64) i64)) -> Array`: sorts all `len`
  elements in place using the caller comparator. A negative result means the
  first argument is less, `0` equal, and a positive result greater; the
  comparator is a total-order contract. The caller passes an `FnType` value,
  for example a lambda expression or let-bound lambda; bare top-level function
  names are not first-class under the current surface. The function returns
  the same `Array` handle after mutating slots. When `len == 0` or `len == 1`
  it returns without calling the comparator. Allocation count is 0; no copy is
  made; comparator closure allocation is caller-side and outside the sort
  function.

**Algorithm and invariants.** Both functions run in-place binary heapsort:
heap build over `len/2 - 1` down to `0`, then repeated swap of slot `0` with
slot `end` and sift-down on `[0, end)` while `end` decreases from `len - 1` to
`1`. Only `Array` slots and `O(1)` scalar state are used; no temporary array or
auxiliary allocation exists. Indices stay in `[0, len)`. `arrGet` and `arrSet`
enforce bounds and trap `exit 136` on an implementation error.

**Index bounds and overflow derivation.** For every valid `Array`,
`0 <= len <= 1152921504606846975` (`maxSlot = 2^60 - 1`, from `arrNew` and
`arrPush`). Sift-down computes `child = 2*root + 1` for `root < len`, so
`child <= 2*maxSlot + 1 = 2305843009213693951 < 2^63`; `child + 1` is at most
`2^61 < 2^63`. `len/2 - 1` and `len - 1` for `len >= 2` are nonnegative and
below `maxSlot`. `sortI64` and `sortBy` also return the handle unchanged when a
fabricated invalid `len > maxSlot` is read from a fabricated `Array`, before
any index arithmetic, so no index arithmetic overflows on fabricated invalid
lengths. Falsifier: an emitted child-index computation that overflows for a
valid `len <= maxSlot`, a fabricated `len > maxSlot` that reaches arithmetic
or crashes in the `sortI64`/`sortBy` guard arm, or an `arrGet`/`arrSet` bounds
trap on a valid fixture.

**Equal comparator results and stability.** Heapsort is not stable. Equal
comparator results are unordered; `sortI64` equal values are indistinguishable
as values, and `sortBy` callers needing deterministic order add a tie-break to
the comparator. No stable or copy sort variant is added. The boundary fixture
asserts multiset counts for comparator `0`, not a slot order.

**Ownership and drop.** Elements are bare `i64` values; sorting moves no
ownership, increments or drops no element, leaves the `Array` handle and
backing pointer unchanged, and creates no cells. The caller still owns the
`Array` and calls `arrFree` once. The private `sortSetSlot` helper consumes the
same-handle `Array` result returned by `arrSet` and the helper parameter
reference through a named alias binding, because the existing c1/c2 tracked
same-handle RC/drop behavior leaves an ignored `let _ (arrSet ...)` result
unreleased; this helper uses only `arrSet`, allocates nothing, and makes the
interposer `MALLOC == FREE` and `LIVE == 0` evidence hold. Falsifier: a sort
fixture with non-zero `LIVE` after `arrFree`, or an emitted sort function body
containing a `malloc` call.

`sortI64` and `sortBy` emitted function bodies (and the emitted sort module
helpers) contain no `malloc` call and no new data cell; `std/sort` source
declares no externs and no data forms. Comparator closure allocation, if any,
is caller-side and outside the sort function.

---

## 4. Derived complexity, allocation, and measurement record

All entries are derived from the module code and the `talma_collections` arc
§6.1 row; they are not timing claims.

| function | derived time | derived extra space | derived allocation | falsifier |
|---|---|---|---|---|
| `cmpI64` | `O(1)` two signed comparisons | `O(1)` | 0 | emitted subtraction or allocation, or min/max comparison overflow |
| `cmpBytes` | `O(min(aLen, bLen))` byte loads and comparisons | `O(1)` scalar index | 0 | measured byte iteration beyond the shorter length, retained pointer, or allocation call |
| `cmpString` | `O(min(byte lengths))` `stringByte` reads and comparisons | `O(1)` scalar index | 0 | normalization/collation call, iteration beyond shorter length, or allocation call |
| `sortI64` | worst-case `O(n log n)` comparisons and slot accesses: `O(n)` heap build plus `n log n` sift-down | `O(1)` scalar state; array backing unchanged | 0; 0 or 1 element returns before comparison | measured comparison/operation count superlinear beyond `n log n`, an allocation inside the emitted sort function, or a comparator called for `n = 0`/`n = 1` |
| `sortBy` | same `O(n log n)` worst-case comparisons and slot accesses; comparison cost includes caller comparator calls | `O(1)` scalar state; array backing unchanged | 0 in sort function; comparator closure allocation is caller-side | same as `sortI64`, plus a missing comparator call on `n >= 2` or a comparator call on `n = 0`/`n = 1` |

**Measured functional instruments.** The c4 gate runs `sort_positive`,
`sort_boundary`, and `sort_empty_one` under the c4 malloc/free interposer
(`LD_PRELOAD`, counts libc `malloc` and `free` calls): `sort_positive`
`MFL 90 90 0`, `sort_boundary` `MFL 61 61 0`, `sort_empty_one`
`MFL 6 6 0`; the allocation-count control `sort_empty_one_control` gives the
same `MFL 6 6 0` as `sort_empty_one`, which places the difference at 0 for the
four empty/one `sortI64`/`sortBy` calls. Valgrind 3.28.1 with
`--leak-check=full --error-exitcode=99` reports `ERROR SUMMARY: 0 errors from 0
contexts` and no definite leak on all three sort fixtures; when Valgrind is
absent the gate prints an explicit skip and records the host condition. The
emitted sort module functions are checked by range extraction for zero
`malloc` occurrences. Instrument limits: the interposer counts malloc/free
calls only and cannot attribute a missing free to a field; Valgrind does not
see RC imbalance that nets to zero; poison does not cover raw libc backing
stores; fixed point is blind to library-only modules; comparator closure
allocation is caller-side.

---

## 5. Gate plan and as-built fixtures

`talma_c4/check-step.sh` copies `talma_c3/check-step.sh`, adapts the top-level
`SRC`, `PARENT_FROZEN`, header/echo, and steps (1)-(8) tier labels, extends the
five inherited module-set list strings from
`"array.talma buffer.talma error.talma option.talma result.talma "` to
`"array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma "`
at C1a, C2a, C2d, C3a, and C3d, keeps every other inherited assertion, fixture,
cap, hash, and path unchanged, and appends a C4 block before the final size
line. The five list extensions are required because the two new modules live
in the shared `talma_collections/lib/std` root; they are the only inherited
assertions modified. The script is mode 755 and `bash -n` clean.

Fixtures under `talma_c4/test/`:

- `compare_positive.talma`: `cmpI64` negative/zero/positive, equal, runtime
  `i64` min/max and adjacent boundaries; `cmpBytes` empty/empty,
  empty/nonempty, equal, prefix, differing first byte, unsigned high bytes
  (`0xFF` versus `0x01`), and mixed lengths; `cmpString` empty, ASCII, prefix,
  equal, and UTF-8 multibyte byte order built at runtime with `stringCopy` from
  ASCII source byte stores; exact sign results, exit 0.
- `cmp_null_zero.talma`: zero-length/null-pointer `cmpBytes` cases succeed
  (exit 0).
- `trap_cmpbytes_neg_a.talma`, `trap_cmpbytes_neg_b.talma`,
  `trap_cmpbytes_null_a.talma`, `trap_cmpbytes_null_b.talma`: four invalid
  `cmpBytes` arguments each exit 136.
- `sort_positive.talma`: `sortI64` on empty, one, sorted, reverse, duplicates,
  all-negative, mixed sign, runtime min/max values, capacity-exact cap 4 and
  grown cap 8; `sortBy` with lambda comparators for descending numeric order,
  numeric order, `cmpBytes` key/indices, and primary-key tie-break; exact
  sorted order, same handle and backing pointer, capacity preservation, and
  `arrFree` returns 0.
- `sort_boundary.talma`: comparator `0` duplicates checked by multiset counts
  (not stable order), all-equal array, alternating orders for `sortI64` and
  `sortBy`, 24-element bounded alternating array (cap 32) checked as exact
  `1..24`, and fabricated invalid `len > maxSlot` returning the same handle
  without arithmetic or comparator call (comparator exits 77 if called).
- `sort_empty_one.talma` and `sort_empty_one_control.talma`: empty/one
  `sortI64` and `sortBy` return the same handle without touching slots or
  calling the comparator (comparators exit 77/78 if called); the control
  creates the same arrays and closures without calling sort, and the gate
  requires equal interposer `MALLOC`/`FREE`/`LIVE` counts (both `MFL 6 6 0`).
- `use_compare.talma` and `use_sort.talma`: minimal before-failing and
  standalone use fixtures; `use_sort` imports `std/sort` and `std/array`.

C4 gate arms:

- **C4a:** exact module set; prior c1/c2/c3 and old stdlib hashes unchanged;
  compare/sort exact export, import, extern, and data contract plus private
  helper non-export checks; standalone compile of both modules with exact
  export symbols; positive comparator/sort/boundary/use fixtures compile and
  run exit 0 with current both roots; emitted compare/sort symbols present;
  before-failing `use_compare` fails with `module not found` naming
  `std/compare` and `use_sort` fails with `module not found` naming `std/sort`
  under a c3-only scratch root, the old stdlib root, and an empty root.
- **C4b:** c4-owned malloc/free interposer on `sort_positive`,
  `sort_boundary`, and `sort_empty_one` requiring exit 0, `MALLOC == FREE`,
  `LIVE == 0`, and, where array setup allocates, `MALLOC > 0` (all three
  fixtures allocate arrays during setup, and the measured counts are
  `90`, `61`, and `6`); emitted sort module function bodies contain no
  `malloc` call and `std/sort` declares no externs/data; Valgrind memcheck on
  the three sort fixtures with `ERROR SUMMARY: 0 errors`, no invalid read/write,
  and no definite leak, with explicit skip and version when absent; instrument
  limits line; match-nonempty `sed` fire-on-fault arms on scratch library
  copies for `cmpI64` sign, `cmpBytes` comparison, `cmpBytes` unsigned mask,
  `cmpString` comparison, `cmpBytes` invalid-argument guard, `sortI64` heap
  comparison/swap, `sortBy` heap comparison/swap, `sortBy` comparator call, and
  `sortBy` best-child selection.
- **C4c:** comparator trap fixtures all exit 136; positive/boundary/empty-one
  fixtures exit 0; empty/one sort/control interposer counts equal and `LIVE 0`;
  `sort.talma` array calls are exactly `arrLen`, `arrGet`, `arrSet` with no raw
  backing access; no signed `i64` min literal in c4 source or fixtures; equal
  key case asserts multiset not stable order.
- **C4d:** c4 source and seed equal c3 source and seed; fixed point (5)/(8);
  seed size 1104842 and sha256 `390b27a0...`; source sha256 `f0b7c6ac...`; zero
  prelude in own `.clif`; source has no top-level `use`/`export`;
  self-reproduction matches `talma_c4/frozen.clif`; old stdlib, c1, c2, c3,
  compare, and sort module hashes match; `talma_collections/lib/std` contains
  exactly seven files.

Measured gate result: `bash talma_c4/check-step.sh` exited 0 in 1m39.4s with
final line `all checks passed (.clif size: 1104842 bytes)`. All fault arms
failed their targets; outputs are in `talma_c4/FREEZE_READINESS.md`.

---

## 6. Measurement statement

`talma_c4` makes no performance claim. No runtime timing benchmark is required
or recorded. The compiler source, seed, old stdlib source, existing cell shapes,
and existing five workloads are unchanged, so the existing five workloads and
the strings benchmarks are unaffected; they were not rerun and their numbers in
`BENCHMARKS.md` are unchanged. No `RESULTS.md` is added. Derived complexity,
no-allocation derivation, and functional interposer/Valgrind/structural
evidence are recorded in `talma_c4/FREEZE_READINESS.md`. If an ordering timing
measurement is recorded later, it must follow
`docs/PERFORMANCE_DISCIPLINE.md` with at least three input sizes, exact
commands, machine, caps, N, minimum/median/variance, flags, instrument limits,
and `RESULTS.md`.

---

## 7. Findings disposition

- **T18 reuse non-fire on nonrecursive single-variant `Array`/`Buffer`**
  (carried, open): c4 makes no T18 reuse claim; owner remains the
  compiler/reuse tier with the c3 reproducer
  `talma_c3/test/arr_rebuild.talma`.
- **c1/c2 tracked findings** (carried, not fixed): generic field-accessor
  direct surface calls and same-handle/tail RC drop behavior remain. c4
  fixtures use inline calls, non-tail `let r ... r` value shapes, let-bound
  comparator lambdas, and the private `sortSetSlot` alias pattern so cells,
  backing stores, and closure records drop under the interposer. No new
  compiler defect is claimed.
- **F3 data-without-malloc latent crash and `ptr` field drop rule** (carried):
  `compare.talma` and `sort.talma` declare no `data` forms and no `malloc`
  extern; the latent compiler crash is not fixed. `compare.talma` has no data
  form, and `sort.talma` relies on `std/array`'s unchanged module. The
  compiler-injected string/RC prelude in programs that use `stringByte`/`len`
  remains compiler-owned.
- **`bufPushDec`/F1 lexer and literal defects** (carried, untouched): c4
  fixtures use runtime arithmetic for `i64` min values and ASCII source
  literals; UTF-8 multibyte compare cases build bytes at runtime and copy them
  with `stringCopy`. No lexer or literal-lowering change.
- **F2 runtime bytes and noncharacter/normalization policy** (carried):
  fixtures build high bytes at runtime; `cmpString` compares encoded bytes and
  does not normalize or collate; noncharacter acceptance remains the existing
  `bytesValid` policy.
- **`stringCopy` reconciliation, M9a/M9b poison tail, G10 fault algebra,
  prelude-scan conservatism** (carried): c4 adds no compiler, runtime prelude,
  poison, drop, or scan change. Poison does not cover raw libc backing stores;
  interposer and Valgrind cover malloc/free and invalid access. `compare`
  source adds no new prelude function name beyond existing `stringLen` and
  `stringByte` usage, and `sort` source uses only existing `std/array`
  functions.
- **No compiler or runtime fix** (this tier): compiler source and frozen seed
  are byte-identical to c3; no prelude, drop, reuse, poison, or loader change.
- **No performance claim** (this tier): recorded here,
  `talma_c4/FREEZE_READINESS.md`, and `BENCHMARKS.md`; no benchmark rerun or
  headline number change; no `RESULTS.md`.
- **No STOP condition fired**: both modules compile and run through the c3
  seed with no compiler change; `cmpString` uses only existing string builtins;
  heapsort runs with `arrLen`/`arrGet`/`arrSet` only; the no-allocation
  structural and interposer checks hold; all fault arms fire; inherited gates
  needed only the five recorded module-set list extensions; the gate finished
  in 1m39.4s, inside the 15-minute CI timeout.

---

## 8. Deviations and tracked findings

- The only inherited assertions changed are the five module-set list lines
  C1a, C2a, C2d, C3a, and C3d, each extended by `compare.talma` and
  `sort.talma`; the extension is recorded in `FREEZE_READINESS.md` and matches
  the changed list strings exactly.
- Extra fixtures beyond the minimum positive/comparator/trap/use set were added
  for boundary multiset/fabricated cases, the no-allocation control, and each
  fire-on-fault target; fixture hashes are recorded in
  `talma_c4/FREEZE_READINESS.md`.
- `sortSetSlot` is a private helper that performs `arrSet` and consumes the
  returned same-handle alias plus its parameter reference with named alias
  bindings. This works around the carried c1/c2 same-handle/drop behavior
  without compiler changes, uses no allocation, and keeps `sort.talma` calls
  limited to `arrLen`/`arrGet`/`arrSet`.
- The fabricated invalid `len > maxSlot` guard returns the same handle without
  arithmetic; no fabricated valid-length array with a null backing pointer is
  tested because that shape cannot reach an Array bounds trap and would
  dereference memory.
- No compiler source, seed, old stdlib, c1-c3 module, old tier, build driver,
  arc proposal, plan, `RESULTS.md`, or Fungal file changed.
