# talma_c2 proposal: growable byte `Buffer` (`std/buffer`)

As-built record for the second tier of the phase 1 item 3 arc
(`talma_collections/ARC-PROPOSAL.md` §3.3 and §5.1). Baseline: `main` at
`890554e2ca0888f97dafa3e4a5954ab5b41aa5ed`, working tree clean. Parent seed:
`talma_c1/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, and compiler decision

`talma_c2` adds one library module, `std/buffer`, at
`talma_collections/lib/std/buffer.talma`. The module exports `Buffer` and
fifteen functions (`bufNew`, `bufEmpty`, `bufLen`, `bufCap`, `bufByte`,
`bufSetByte`, `bufPushByte`, `bufAppendBytes`, `bufAppendString`,
`bufFromString`, `bufClear`, `bufToBytes`, `bufCopyRange`, `bufToString`,
`bufFree`) as ordinary `data` and `defn` forms. The compiler source and frozen
seed are byte-identical copies of `talma_c1`. No compiler type, builtin, parser
form, prelude helper, cell shape, drop rule, loader rule, old stdlib module,
`talma_build.sh`, or `talma_m8` file is changed.

**Compiler decision.** The existing c1 seed already provides ordinary `data`
cells with `ptr` fields, `if`/`let`/`match`, `iadd`/`isub`/`imul`/`icmp*`,
`loadI8`/`storeI8`, `bytesValid`, `stringCopy`, `stringLen`, and
`stringByte`, plus the `malloc`/`free`/`memcpy`/`exit` extern boundary. The
module compiles standalone and runs through the c1 seed without a compiler
change. Falsifier: any required diff to `talma_c1/src/compiler.talma`, or an
emitted `.clif` difference between the parent c1 seed and the child c2 seed on
the same source.

**Scope.** Create `talma_collections/lib/std/buffer.talma`;
`talma_c2/src/compiler.talma` and `talma_c2/frozen.clif` as byte-identical
copies of c1; `talma_c2/PROPOSAL.md`, `talma_c2/FREEZE_READINESS.md`,
`talma_c2/check-step.sh`, and `talma_c2/test/` fixtures; update
`.github/workflows/ci.yml`, `README.md`, `docs/PERFORMANCE_DISCIPLINE.md`, and
`BENCHMARKS.md` for the current gate and tier state. **Out of scope:**
`std/array`, `std/compare`, `std/sort`, `std/map`, `std/set`, `std/fallible`,
tiers `talma_c3` through `talma_c7`, compiler changes, old stdlib changes,
`talma_m8`, `talma_build.sh`, `talma_collections/ARC-PROPOSAL.md`,
`docs/TOOL_LANGUAGE_PLAN.md`, `RESULTS.md`, Fungal files, benchmark reruns,
and any performance claim.

---

## 2. Baseline

Auditor-observed baseline at `890554e2ca0888f97dafa3e4a5954ab5b41aa5ed`:

- `talma_c1/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_c1/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- `talma_stdlib/lib/std/` contains exactly `args.talma`, `bytes.talma`,
  `dir.talma`, `env.talma`, `io.talma`, `path.talma`, `stat.talma`,
  `sys.talma` with the hashes in `talma_collections/ARC-PROPOSAL.md` §2.1.
- `talma_collections/lib/std/` contains exactly `error.talma`,
  `option.talma`, `result.talma`; `talma_c2/` and `buffer.talma` do not
  exist.
- Current correctness gate: `bash talma_c1/check-step.sh`. CI builds the
  0.137.1 assembler under Rust 1.99.1, runs `bash assembler/check-step.sh`,
  then runs the current tier gate.

The c2 gate rechecks the c1 modules and old stdlib hashes, the absent buffer
module before this tier (three before-failing roots), and the c1 identity;
commands and outputs are in `talma_c2/FREEZE_READINESS.md`.

---

## 3. Module contract and library root decision

The module `talma_collections/lib/std/buffer.talma` has exactly this public
surface, imports, externs, and data declaration:

```
(export Buffer bufNew bufEmpty bufLen bufCap bufByte bufSetByte
        bufPushByte bufAppendBytes bufAppendString bufFromString
        bufClear bufToBytes bufCopyRange bufToString bufFree)
(use "std/result")
(use "std/error")
(extern "malloc" ((size i64)) ptr)
(extern "free" ((p ptr)) ptr)
(extern "memcpy" ((dst ptr) (src ptr) (n i64)) ptr)
(extern "exit" ((code i32)) noreturn)
(data Buffer (MkBuffer (len i64) (cap i64) (data ptr)))
```

`Result` and `Error` are imported for return types; the module does not
re-export them or `std/option`. Internal helpers (`bufCopyBack`,
`bufFreeData`, `bufCopyStringGo`, `bufGrowCap`) stay private. The data export
unit exposes `MkBuffer` and its concrete accessors as the existing compiler
does; no raw backing-pointer accessor is exported.

**Behavior as built.** The function contracts match
`talma_collections/ARC-PROPOSAL.md` §3.3: trap `exit 136` for invalid capacity,
index, byte value, negative append length, null append source with positive
length, buffer length at or above `4294967287`, and `bufAppendBytes` overflow;
precheck ordering in `bufCopyRange` is `off < 0` or `n < 0`, `off > len`,
`n > len - off`, `out == 0` or `cap < 0`, `cap < n`; `bufToBytes` and
`bufCopyRange` copy only after all prechecks and return `Ok n` or the settled
`Err` variant; `bufToString` checks `len > 4294967287` first, validates with
`bytesValid`, and calls `stringCopy` only on valid bytes; `bufFree` frees a
non-null backing pointer and returns `0`. Growth uses

```
candidate = if cap > 2147483643 then 4294967287 else cap * 2
newCap    = max(16, candidate, len + need)
```

with the `newCap > 4294967287` trap before allocation. All 64-bit checks run
before addition or multiplication: `bufPushByte` checks `len >= 4294967287`
before `len + 1`; `bufAppendBytes` checks `n > 4294967287 - len` and
`bufAppendString` checks `n > 4294967287 - len` before `len + n`;
`bufCopyRange` uses `len - off` without `off + n`.

**Library root decision.** The module lives only under
`talma_collections/lib/std/`. The old root `talma_stdlib/lib/std/` keeps its
eight baseline files and hashes. Inherited m8 gate assertions require the old
root's exact eight-file set and per-module declarations; adding a file there
would fail those assertions. Direct fixtures pass both roots:
`-I talma_collections/lib -I talma_stdlib/lib`. The unchanged driver contract
is `talma_build.sh <root> -I talma_collections/lib`, because the driver
appends `talma_stdlib/lib` after user roots. `talma_build.sh` is unchanged.

---

## 4. Derived layout, allocation, and complexity

**Derived cell rule.** The A4 header is 16 bytes with the payload pointer at
`base + 16`; each field is an 8-byte slot. Derived sizes: `Buffer` cell 40
bytes (16 header plus three 8-byte fields); `Result$i64$Error` `Ok`/`Err` 24
bytes; nullary `Error` variants 16 bytes; `String` cell `24 + len` bytes;
`Buffer` backing `cap` bytes. The `ptr` field is unowned under the existing
drop rule (F3), so the synthesized `Buffer` drop walker frees only the 40-byte
cell; explicit `bufFree` frees the backing store. Measured allocation constants
from the emitted positive `.clif`: `MkBuffer` calls `malloc` with 40,
`Ok$i64$Error` and `Err$i64$Error` with 24, and `InvalidUtf8` /
`InsufficientCapacity` with 16; `utf8_valid_big` allocates one `24 + 1037 =
1061`-byte String cell. Falsifier: any measured cell size differing from these
constants.

**Derived complexity (from `talma_collections/ARC-PROPOSAL.md` §6.1).**
`bufByte`, `bufSetByte`, `bufLen`, `bufCap`, and `bufFree` are `O(1)`;
`bufPushByte` and `bufAppendBytes` are amortized `O(1)` per byte copied;
`bufAppendString` and `bufFromString` copy `O(n)` bytes; `bufToString` is
`O(n)` validation plus `O(n)` copy on success; `bufToBytes` and `bufCopyRange`
are `O(n)` copy; allocation and cell construction are `O(1)` per call plus
growth backing allocation. Falsifier: measured append or copy work grows
superlinearly beyond the copy/growth model, a `bufFree` loop leaves live
backing blocks, or `bufToString` accepts invalid UTF-8.

**Allocation counts as derived.** `bufNew` with `cap == 0` allocates one
40-byte cell; with `cap > 0` it allocates the cell and `cap` backing bytes (two
allocations). `bufEmpty` allocates a cell plus 16 backing bytes (two).
`bufFromString` allocates a cell plus `max(16, stringLen s)` backing bytes
(two, including empty strings). `bufPushByte` allocates one new 40-byte cell
and, on growth, one new backing block and one `free` of the old non-null
backing. `bufAppendBytes`, `bufAppendString`, and `bufFromString` use the same
per-call cell plus growth backing allocation rule; `bufAppendBytes` with
`n == 0` still allocates a new cell with the same fields. `bufClear` allocates
one new cell and no backing. `bufToBytes` and `bufCopyRange` allocate no
buffer, backing, or String cell; success allocates one 24-byte `Ok` cell, and
an error allocates one 24-byte `Err` cell plus one 16-byte nullary `Error`
cell (40 bytes total). `bufToString` allocates one `24 + n` String cell plus a
24-byte `Ok` cell on success; on `Err InvalidUtf8` or `Err SizeLimit` it
allocates only the 24-byte `Err` cell and 16-byte `Error` cell, with no String
allocation. `bufFree` allocates nothing and calls `free` once when `data != 0`.

**Reconciliation of the arc's "0 allocation" shorthand.** Arc §6.1 says
`bufToBytes`/`bufCopyRange` have 0 allocation. That shorthand covers
buffer/backing/String allocation. These calls still return `Result i64 Error`,
whose `Ok` cell is 24 bytes and whose error path is a 24-byte `Err` cell plus
a 16-byte `Error` cell under the c1 layout. The measured probes confirm these
wrapper allocations separately from copy behavior.

**Measured allocation counts.** Tiny fixtures compiled with the c1 seed and
run under the c2 malloc/free interposer reported `MALLOC FREE LIVE`:

| probe path | interposer output | interpretation |
|---|---|---|
| `bufNew 0` + `bufFree` | `MFL 1 1 0` | one 40-byte cell; null `data` not freed |
| `bufNew 4` + `bufFree` | `MFL 2 2 0` | cell plus 4-byte backing; `bufFree` frees backing, drop frees cell |
| `bufEmpty` + `bufFree` | `MFL 2 2 0` | cell plus 16-byte backing |
| `bufFromString "hello"` + `bufFree` | `MFL 3 3 0` | one bound literal String cell plus buffer cell and backing |
| `bufFromString ""` + `bufFree` | `MFL 3 3 0` | one empty literal String cell plus buffer cell and 16-byte backing |
| `bufAppendBytes b 0 0` after `bufFromString` | `MFL 4 4 0` | adds one 40-byte cell for the `n == 0` result, no backing |
| `bufClear` after `bufFromString` | `MFL 4 4 0` | adds one 40-byte cell, keeps backing, no backing allocation |
| `bufAppendString` after `bufFromString` | `MFL 4 4 0` | adds one cell; len 10 stays within cap 16 |
| `bufEmpty` + `bufAppendBytes` 20 bytes + `bufFree` | `MFL 4 4 0` | cell+16 backing, growth cell+32 backing, old 16 backing freed |
| `bufToBytes` success on `"hello"` | `MFL 4 4 0` | literal, buffer cell+backing, one 24-byte `Ok` cell |
| `bufCopyRange` `Err OutOfRange` | `MFL 5 5 0` | literal, buffer cell+backing, 24-byte `Err` plus 16-byte `Error` |
| `bufToString` valid `"hello"` | `MFL 5 5 0` | literal, buffer cell+backing, 29-byte String, 24-byte `Ok` |
| `bufToString` invalid bytes, len 2 | `MFL 5 5 0` | buffer cell+backing, growth cell, 24-byte `Err`, 16-byte `Error`; watch size 26 count 0 |
| `loop.talma` 8 iterations | `MFL 32 32 0` | each iteration: `bufEmpty` (2), growth backing (1), new cell (1), balanced by growth free, `bufFree`, and two cell drops |
| `utf8_noalloc.talma` len 1037 invalid | `MFL 6 6 0`, `WATCH 1061 0` | no String cell of `24 + 1037` bytes |
| `utf8_valid_big.talma` len 1037 valid | `MFL 6 6 0`, `WATCH 1061 1` | valid control allocates one String cell, proving the watch fires |

Commands and exact outputs are in `talma_c2/FREEZE_READINESS.md`. Falsifiers
for the allocation record: a matched path reporting different `MALLOC`/`FREE`
counts, a non-zero `LIVE`, or a `WATCH` count inconsistent with the String cell
size.

---

## 5. Gate plan and as-built fixtures

`talma_c2/check-step.sh` copies `talma_c1/check-step.sh`, adapts the top-level
`SRC`, `PARENT_FROZEN`, header/echo, and steps (1)-(8) tier labels, changes the
single inherited C1a `talma_collections/lib/std` module-set string from
`"error.talma option.talma result.talma "` to
`"buffer.talma error.talma option.talma result.talma "`, keeps every other
inherited assertion, fixture, cap, and path unchanged, and appends a C2 block
before the final size line. The single C1a adaptation is required because the
new module lives in the shared `talma_collections/lib/std` root; it is the
only inherited assertion modified.

Fixtures under `talma_c2/test/`:

- `positive.talma`: all fifteen functions; `bufNew` cap 0, 1, exact 4, and
  16-crossing growth; `bufEmpty`; `bufLen`/`bufCap`; `bufByte`/`bufSetByte`;
  `bufPushByte`; `bufAppendBytes` with runtime non-UTF8 bytes; `bufAppendString`
  and `bufFromString` with bound String literals; `bufClear`; `bufToBytes` and
  `bufCopyRange` success and error paths with sentinel output buffers;
  `bufToString` valid success and invalid `Err InvalidUtf8`; `bufFree`.
- `boundary.talma`: fabricated `Buffer` values via exported `mkBuffer`, near
  max `bufCopyRange` offsets/lengths and precheck ordering, `SizeLimit`,
  `bufAppendBytes` `n == 0` new-cell fields, `bufFree` on null `data`, runtime
  invalid UTF-8 cases (overlong, truncated, surrogate, raw `0xFF`), valid
  multibyte UTF-8 exact bytes, and empty-buffer `bufToString`.
- `loop.talma`: tail loop over `i64` state that creates, grows, verifies, and
  frees a buffer each iteration; used for interposer, Valgrind, and free-removal
  arms.
- `utf8_invalid.talma`, `utf8_noalloc.talma`, `utf8_valid_big.talma`: invalid
  UTF-8 error variants, no-String-allocation watch at length 1037, and valid
  control watch.
- `trap_cap_neg`, `trap_cap_big`, `trap_byte_neg`, `trap_byte_hi`,
  `trap_set_idx_neg`, `trap_set_idx_hi`, `trap_set_val_neg`, `trap_set_val_hi`,
  `trap_push_val_neg`, `trap_push_val_hi`, `trap_push_maxlen`,
  `trap_append_neg`, `trap_append_nullsrc`, `trap_append_overflow`,
  `trap_append_overflow2`: one trap case per file, each required to exit 136.
- `use_buffer.talma`: minimal before-failing and standalone run fixture.

C2 gate arms:

- **C2a:** module set exactly `buffer.talma error.talma option.talma
  result.talma`; c1 module hashes and old stdlib hashes unchanged; exact
  export list, two imports, four externs, and data declaration; standalone
  compile with all fifteen exports; positive, boundary, and `use_buffer`
  compile and run exit 0; before-failing `use_buffer` fails with `module not
  found` naming `std/buffer` under a scratch root containing only the three c1
  modules, under the old stdlib root, and under an empty root.
- **C2b:** loop and positive fixtures under the child-compiled binary and a
  c2 malloc/free interposer requiring expected exit, `MALLOC == FREE`,
  `LIVE == 0`, `MALLOC > 0`; Valgrind memcheck requiring `ERROR SUMMARY: 0
  errors`, no invalid read/write, no definite leak, with explicit skip and
  version record when absent; match-nonempty `sed` fire-on-fault arms for
  growth candidate and floor, bounds/value guards in `bufByte`, `bufSetByte`,
  `bufPushByte`, and `bufAppendBytes`, UTF-8 validation and error variant,
  `bufCopyRange` `off > len` and `n > len - off`, and explicit-free removal in
  `bufFree` (`LIVE > 0`).
- **C2c:** boundary and UTF-8 fixtures exit 0; all fifteen trap fixtures exit
  136; invalid UTF-8 has no String allocation at watch size 1061 while the
  valid control fires the same watch; no raw `bufData` mention or exported
  function.
- **C2d:** c2 source and seed equal c1 source and seed; fixed point (5)/(8);
  seed size 1104842 and sha256 `390b27a0...`; zero prelude in own `.clif`;
  source has no top-level `use`/`export`; self-reproduction matches
  `talma_c2/frozen.clif`; old stdlib and c1 module hashes unchanged;
  `talma_collections/lib/std` contains exactly four files.

Measured gate result: `bash talma_c2/check-step.sh` exited 0 in 1m36.9s with
final line `all checks passed (.clif size: 1104842 bytes)`. All fault arms
failed their targets; outputs are in `talma_c2/FREEZE_READINESS.md`.

---

## 6. Measurement statement

`talma_c2` makes no performance claim. No runtime timing benchmark is
required or recorded. The compiler source, seed, old stdlib source, and
existing cell shapes are unchanged, so the existing five workloads and the
strings benchmarks are unaffected; they were not rerun and their numbers in
`BENCHMARKS.md` are unchanged. No `RESULTS.md` is added. If a buffer timing
measurement is recorded later, it must follow `docs/PERFORMANCE_DISCIPLINE.md`
with at least three input sizes, exact commands, machine, caps, N,
minimum/median/variance, flags, instrument limits, and `RESULTS.md`; this tier
records no such claim.

---

## 7. Findings disposition

- **Growable string builder** (carried): resolved for byte construction by
  `Buffer` with validation and copy at the `String` boundary (`bufToString`);
  no distinct `StringBuilder` type is added.
- **F3 data-without-malloc latent crash and `ptr` field drop rule**
  (carried): `buffer.talma` declares `(extern "malloc" ((size i64)) ptr)`;
  the compiler crash is not fixed. `ptr` fields remain undropped, so `bufFree`
  is explicit and `Buffer` drop frees only the cell. Reproducer pointer:
  removing the module's `malloc` extern in a scratch copy (carried from c1).
- **Direct `String`-literal valgrind temporaries** (carried as fixture
  discipline): fixtures bind literals to `let` bindings and use non-tail `let`
  value shapes so String and Buffer cells drop; no compiler fix.
- **`stringCopy` API reconciliation** (carried): `bufToString` validates with
  `bytesValid` and calls `stringCopy` only after validation; the length cap
  `4294967287` is checked before both. The unchecked `stringCopy` remains
  unchanged.
- **F2 UTF-8-only byte transport** (carried as fixture constraint): arbitrary
  and invalid bytes in fixtures are built at runtime with `storeI8`; source
  literals are ASCII. No lexer change.
- **Noncharacter/normalization/collation policy** (carried): `bufToString`
  uses `bytesValid`; noncharacters are accepted and no normalization or
  collation is performed, as accepted by the arc.
- **`bufPushDec` `i64`-min literal defect and F1 lexer unreachable branch**
  (carried): not touched; fixtures use runtime arithmetic and ASCII literals.
- **M9a/M9b poison byte-tail, G10 fault algebra, and prelude-scan
  conservatism** (carried): no runtime prelude, poison, or scan change.
  Poison does not cover raw libc backing stores freed by `bufFree`; the
  interposer and Valgrind cover malloc/free and invalid access only.
- **c1 tracked findings** (generic field-accessor direct surface and heap data
  parameter drop leak): not fixed. `Buffer` fixtures use inline `match`, bind
  results in non-tail `let` value shapes, and keep loop state `i64`-only so
  cells drop; the same existing RC/drop-placement behavior applies to calls
  returning the same handle (`bufSetByte`) and tail positions. No new
  buffer-specific compiler defect is claimed.
- **No performance claim** (this tier): recorded explicitly in this proposal
  and `talma_c2/FREEZE_READINESS.md`; no benchmark numbers changed.

---

## 8. Deviations and tracked findings

- The single inherited C1a module-set list adaptation is recorded above.
- Extra fixtures beyond the minimum positive/boundary/use fixture were added
  for deterministic trap exits, UTF-8 no-allocation watch, and valid watch
  control.
- No compiler source, seed, old stdlib, c1 module, old tier, build driver,
  arc proposal, plan, `RESULTS.md`, or Fungal file changed.
- Tracked findings carried by the arc and c1 remain owned by their existing
  owners; c2 adds no compiler or runtime fix and records the fixture drop-shape
  requirement for same-handle `bufSetByte` calls and tail loops.
