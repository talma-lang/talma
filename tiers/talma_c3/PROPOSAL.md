# talma_c3 proposal: `i64` `Array` (`std/array`)

As-built record for the third tier of the phase 1 item 3 arc
(`talma_collections/ARC-PROPOSAL.md` §3.1, §3.2, §3.7, and §5.1). Baseline:
`main` at `770b1a47973cbf3e926e8a1e150e85ffd6d3587a`, working tree clean.
Parent seed: `talma_c2/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, compiler decision, and revised reuse scope

`talma_c3` adds one library module, `std/array`, at
`talma_collections/lib/std/array.talma`. It exports `Array` and seven functions
(`arrNew`, `arrLen`, `arrCap`, `arrGet`, `arrSet`, `arrPush`, `arrFree`) as
ordinary `data` and `defn` forms. The compiler source and frozen seed are
byte-identical copies of `talma_c2`. No compiler type, builtin, parser form,
prelude helper, cell shape, drop rule, loader rule, old stdlib module,
`talma_build.sh`, or `talma_m8` file is changed.

**Compiler decision.** The existing c2 seed provides ordinary `data` cells with
`ptr` fields, `if`/`let`/`match`, integer arithmetic and comparisons,
`loadI64`/`storeI64`, and the `malloc`/`free`/`memcpy`/`exit` extern boundary.
The module compiles standalone and runs through the c2 seed without a compiler
change. Falsifier: any required diff to `talma_c2/src/compiler.talma`, or an
emitted `.clif` difference between the parent c2 seed and the child c3 seed on
the same source.

**Scope as built.** Create `talma_collections/lib/std/array.talma`;
`talma_c3/src/compiler.talma` and `talma_c3/frozen.clif` as byte-identical
copies of c2; `talma_c3/PROPOSAL.md`, `talma_c3/FREEZE_READINESS.md`,
`talma_c3/check-step.sh`, and `talma_c3/test/` fixtures; update
`.github/workflows/ci.yml`, `README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`BENCHMARKS.md`, and the bounded reuse-claim amendment in
`talma_collections/ARC-PROPOSAL.md`. `std/compare`, `std/sort`, `std/map`,
`std/set`, `std/fallible`, tiers `talma_c4` through `talma_c7`, compiler
changes, old stdlib changes, `talma_m8`, `talma_build.sh`,
`docs/TOOL_LANGUAGE_PLAN.md`, `RESULTS.md`, Fungal files, and benchmark reruns
are out of scope.

**Revised reuse scope after STOP.** The implementation hit the STOP condition
on the T18 reuse/transmute arm: the settled single-variant nonrecursive
`Array` declaration does not trigger T18 reuse through the unchanged c2
compiler. The auditor independently reproduced the non-fire on an `arrRebuild`
fixture (0 `store.i64` in `arrRebuild`, `MkArray` constructor calls retained).
The charter was revised to keep the arc library-only and compiler-unchanged:
`talma_c3` drops the fired reuse/transmute gate, records the finding as an open
item with a reproducer and a compiler/reuse owner, and corrects the arc claim
in a bounded amendment. `c3` now proves the array API, bounds/overflow traps,
growth/copy/free behavior, allocation counts, and interposer/Valgrind
cleanliness without relying on reuse. The same nonrecursive single-variant
shape applies to `Buffer`; no c2 gate claimed a fired reuse arm. The `Array`
declaration is not changed to a recursive or dummy-variant shape to force
reuse; that would change the settled contract and layout. A later compiler
tier that fixes borrow classification for non-immediate tag reads reopens a
fired reuse fixture for `Array`/`Buffer` and updates the arc claim.

---

## 2. Baseline

Auditor-observed baseline at `770b1a47973cbf3e926e8a1e150e85ffd6d3587a` on
clean main, rechecked before implementation:

- `talma_c2/src/compiler.talma`: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_c2/frozen.clif`: 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c1/frozen.clif` and `talma_m8/frozen.clif`.
- `talma_stdlib/lib/std/` contains exactly `args.talma`, `bytes.talma`,
  `dir.talma`, `env.talma`, `io.talma`, `path.talma`, `stat.talma`,
  `sys.talma` with the hashes in `talma_collections/ARC-PROPOSAL.md` §2.1.
- `talma_collections/lib/std/` contains exactly `buffer.talma`, `error.talma`,
  `option.talma`, `result.talma`; `talma_c3/` and `array.talma` do not exist.
- Current correctness gate: `bash talma_c2/check-step.sh`; CI builds the
  0.137.1 assembler under Rust 1.99.1, runs `bash assembler/check-step.sh`,
  then runs the current tier gate.
- Branch `talma-c3-array` at baseline had no commits and no draft files.

The c3 gate rechecks old stdlib, c1, and c2 module hashes, the absent `std/array`
module before this tier (three before-failing roots), and the c2 identity;
commands and outputs are in `talma_c3/FREEZE_READINESS.md`.

---

## 3. Module contract and library root decision

The module `talma_collections/lib/std/array.talma` has exactly this public
surface, imports, externs, and data declaration:

```
(export Array arrNew arrLen arrCap arrGet arrSet arrPush arrFree)
(extern "malloc" ((size i64)) ptr)
(extern "free" ((p ptr)) ptr)
(extern "memcpy" ((dst ptr) (src ptr) (n i64)) ptr)
(extern "exit" ((code i32)) noreturn)
(data Array (MkArray (len i64) (cap i64) (data ptr)))
```

The module has no `use` imports and exactly these four externs. Internal
helpers (`arrCopyBack`, `arrFreeData`, `arrGrowCap`) stay private. The data
export unit exposes `MkArray` and its concrete accessors (`mkArray`,
`mkArrayLen`, `mkArrayCap`, `mkArrayData`) through the existing compiler rule;
no `arrData` API function is exported. Boundary fixtures use `mkArray` and
concrete accessors for fabricated near-limit probes; C3a and C3c verify that no
`arrData` function appears in the source or emitted surface.

**Behavior as built.** The function contracts match
`talma_collections/ARC-PROPOSAL.md` §3.2:

- `arrNew (cap i64) -> Array`: traps `exit 136` when `cap < 0` or
  `cap > 1152921504606846975` before `cap * 8`; `cap == 0` returns a 40-byte
  cell with `len = 0`, `cap = 0`, `data = 0` and no backing allocation (one
  cell allocation); `cap > 0` allocates the 40-byte cell and `cap * 8`
  backing bytes (two allocations).
- `arrLen (a Array) -> i64`, `arrCap (a Array) -> i64`: return fields; no
  allocation.
- `arrGet (a Array) (i i64) -> i64`: checks `0 <= i < len`, traps `exit 136`
  before any load; returns the 8-byte slot value; no allocation.
- `arrSet (a Array) (i i64) (v i64) -> Array`: checks `0 <= i < len`, traps
  `exit 136` before any store; writes the slot and returns the same handle; no
  allocation.
- `arrPush (a Array) (v i64) -> Array`: checks `len < 1152921504606846975`
  before `len + 1`, else traps `exit 136`; if `len < cap`, writes slot `len`
  and returns a new 40-byte cell with `len + 1` (one cell allocation; old cell
  drops by RC); if full, uses
  `candidate = if cap > 576460752303423487 then 1152921504606846975 else cap * 2`,
  then `newCap = max(8, candidate, len + 1)`, allocates `newCap * 8` bytes,
  copies `len * 8` bytes with `memcpy`, frees the old backing when non-null,
  writes the new element, and returns a new 40-byte cell with `len + 1`,
  `newCap`, and the new pointer (one cell allocation, one backing allocation,
  one `free`).
- `arrFree (a Array) -> i64`: if `data != 0`, calls libc `free(data)`; returns
  `0`; does not free the 40-byte cell (RC drop does) and does not touch
  elements; consume-once contract.

**Capacity growth and overflow-safe checks.** `maxSlot = 1152921504606846975`
and `half = 576460752303423487`. All 64-bit checks run before addition or
multiplication: `arrNew` checks `cap > maxSlot` before `cap * 8`; `arrPush`
checks `len >= maxSlot` before `len + 1` and `cap > half` before doubling so
`cap * 2` never overflows `i64`; `arrGrowCap` also traps `exit 136` if
`newCap > maxSlot`. Every overflow check traps `exit 136` before allocation or
address arithmetic. Full arrays grow by doubling with floor 8 slots and exact
fit when `len + 1` exceeds the doubled value; the first push from `cap == 0`
allocates 8 slots.

**Element RC/drop and ownership.** Elements are `i64` only; the array performs
no element inspection, refcount increment, or element drop. `arrFree` frees the
backing store and nothing else. An `Array` handle is a single-owner mutable
handle; aliased mutation or use after free is outside the contract, and no raw
backing pointer API is exported. The synthesized `Array` drop walker frees the
40-byte cell and leaves the `ptr` field unowned (F3), so explicit `arrFree` is
required for backing storage.

**T18 non-fire finding.** The settled single-variant nonrecursive `MkArray`
declaration does not trigger T18 same-variant reuse through the unchanged c2
seed. Measured on `talma_c3/test/arr_rebuild.talma` with the c2 seed: function
`arrRebuild` matching `MkArray` and reconstructing `mkArray len cap data`
emitted 0 `store.i64`, retained `%v$$std_2farray$$MkArray` calls, and emitted
`%talmaIncRc` on the parameter. The same `bufRebuild` shape on `MkBuffer`
emitted 0 `store.i64` and retained `MkBuffer`; the recursive `Lst` control
`talma_tier18/test/reuse/reuse_fires_clean.talma` through the same seed emitted
2 `store.i64` in `mapId` and exited 7. Mechanism trace (derived from
`talma_c2/src/compiler.talma`, unchanged in c3): A4 match lowering emits the
tag read `(loadI32 (isub (tVar g) 4))` (`emitTagReadTerm:4467`).
`paramEscapesFix`'s `TSwitch` arm (`:4180`) skips the scrutinee walk only when
`isImmediateTagExpr` (`:5669`) accepts it, and `isImmediateTagExpr` matches
only the R1 immediate-aware `TIf` shape
`(if (iand t 1) (ishr t 1) (getField t 0))`. The unknown `loadI32`/`isub`
builtins fall to `paramEscapesFixArgsAny`, which scores the bare tag-read
variable as escaping; `calleeParamEscapes` is then 1 and
`defnConsumeTransfers` (`:4525`) rejects the transfer. Falsifier for the
non-fire finding: any compiler change or fixture under the same c2 seed that
makes `arrRebuild` emit in-place stores while retaining the same declaration.
No T18 reuse is claimed in c3; the arc amendment records the finding and owner.

**Library root decision.** The module lives only under
`talma_collections/lib/std/`. The old root `talma_stdlib/lib/std/` keeps its
eight baseline files and hashes. Inherited m8 gate assertions require the old
root's exact eight-file set and per-module declarations; adding a file there
would fail those assertions. Direct fixtures pass both roots:
`-I talma_collections/lib -I talma_stdlib/lib`. The unchanged driver contract
is `talma_build.sh <root> -I talma_collections/lib`, because the driver
appends `talma_stdlib/lib` after user roots. `talma_build.sh` is unchanged.

---

## 4. Derived layout, allocation, complexity, and measured counts

**Derived cell rule.** The A4 header is 16 bytes with the payload pointer at
`base + 16`; each field is an 8-byte slot. Derived sizes: `Array` cell 40
bytes (16 header plus three 8-byte fields); backing storage `cap * 8` bytes;
slot value 8 bytes. The `ptr` field is unowned under the existing drop rule
(F3), so the synthesized `Array` drop walker frees only the 40-byte cell;
explicit `arrFree` frees the backing store. Falsifier: any measured cell size
differing from 40 bytes or backing size differing from `cap * 8` bytes.

**Derived complexity (from `talma_collections/ARC-PROPOSAL.md` §6.1 Array
row).** `arrNew`, `arrLen`, `arrCap`, `arrGet`, `arrSet`, and `arrFree` are
`O(1)`. `arrPush` is amortized `O(1)` per push over `n` pushes with `O(n)` copy
on growth; a single push is `O(len)` only when it grows. Falsifier: measured
push cost grows superlinearly beyond the growth-copy model, allocation count
differs from the derived rule, or an out-of-bounds access does not trap 136.

**Derived allocation counts.** `arrNew` with `cap == 0` allocates one 40-byte
cell; with `cap > 0` it allocates the cell and `cap * 8` backing bytes (two
allocations). `arrLen`, `arrCap`, `arrGet`, `arrSet` allocate nothing.
`arrPush` allocates one new 40-byte cell on every call; on growth it also
allocates one new backing block and frees the old non-null backing. `arrFree`
allocates nothing and frees once when `data != 0`. No `Result`/`Error` wrapper
cells occur in the Array API. Because no T18 reuse is claimed, per-call cell
allocation counts follow these explicit constructor/free rules.

**Measured allocation counts.** Tiny probes were compiled with the c2 seed and
both roots, then run under the c3 malloc/free interposer
(`LD_PRELOAD=/tmp/c3work/mc.so`, which counts libc `malloc` and `free` calls
and prints `MFL <malloc> <free> <live>`). The probe sources were temporary files
outside the repository and were removed; the same interposer source is
embedded in `talma_c3/check-step.sh`.

| probe | path | interposer output | interpretation |
|---|---|---|---|
| `p_new0` | `arrNew 0` + `arrFree` | `MFL 1 1 0` | one 40-byte cell; null `data` not freed |
| `p_new4` | `arrNew 4` + `arrFree` | `MFL 2 2 0` | cell plus 32-byte backing |
| `p_new4_nofree` | `arrNew 4` + `arrLen`, no `arrFree` | `MFL 2 1 1` | cell dropped; backing live without explicit free |
| `p_len_cap` | `arrNew 0` + `arrLen` + `arrCap` + `arrFree` | `MFL 1 1 0` | length/capacity reads allocate nothing |
| `p_new0_push` | `arrNew 0` + `arrPush` + `arrFree` | `MFL 3 3 0` | new cell, new backing 64 bytes, old cell dropped |
| `p_new8_grow` | `arrNew 8` + 9 pushes + `arrFree` | `MFL 12 12 0` | initial cell+backing, 8 cell allocations, growth cell+backing and old-backing free |
| `p_getset` | `arrNew 4` + `arrPush` + `arrSet` + `arrGet` + `arrFree` | `MFL 3 3 0` | `arrSet` adds no allocation; aliased result drops balance |
| positive fixture | `talma_c3/test/positive.talma` | `MFL 33 33 0` | all positive API paths balanced |
| loop fixture | `talma_c3/test/loop.talma` (8 iterations) | `MFL 32 32 0` | 4 allocations and 4 frees per iteration |
| growth-free fault | positive with growth free removed | `MFL 33 30 3` | three old backing blocks left live |
| free-removed fault | loop with `arrFree` body removed | `MFL 32 24 8` | one backing block left live per iteration |

Commands and exact outputs for the gate probes are in
`talma_c3/FREEZE_READINESS.md`. Falsifiers for this record: a matched path
reporting different `MALLOC`/`FREE` counts, a non-zero `LIVE` after its
`arrFree`, or a growth-free or free-removal fault reporting `LIVE == 0`.

---

## 5. Gate plan and as-built fixtures

`talma_c3/check-step.sh` copies `talma_c2/check-step.sh`, adapts the top-level
`SRC`, `PARENT_FROZEN`, header/echo, and steps (1)-(8) tier labels, changes the
inherited C1a, C2a, and C2d module-set list strings from
`"buffer.talma error.talma option.talma result.talma "` to
`"array.talma buffer.talma error.talma option.talma result.talma "`, keeps
every other inherited assertion, fixture, cap, and path unchanged, and appends
a C3 block before the final size line. The three module-set list extensions
are required because the new module lives in the shared
`talma_collections/lib/std` root; they are the only inherited assertions
modified. The script is mode 755 and `bash -n` clean.

Fixtures under `talma_c3/test/`:

- `positive.talma`: `arrNew` cap 0, cap 8, floor growth from cap 2, and
  capacity-crossing growth 8 to 16; `arrLen`/`arrCap`; `arrGet`/`arrSet` on
  index 0 and `len - 1`; `arrPush` with capacity available and with growth;
  old element preservation; `arrSet` returns the same handle and mutates;
  `arrFree` returns 0.
- `boundary.talma`: fabricated `mkArray` values for `arrLen`/`arrCap`/
  `arrFree` with `data == 0`, including `len`/`cap` at `maxSlot` and `half`;
  near-half non-growing `arrPush` into an 8-byte static slot without a huge
  allocation; empty `arrNew 0`, first push floor 8, exact cap growth, and
  `arrFree` on null data.
- `loop.talma`: tail loop over `i64` state that creates, pushes/grows, reads,
  sets, verifies, and frees an array each iteration; wrapped in the
  drop-friendly non-tail `let r ... r` value shape so cells and backing free.
- `arr_rebuild.talma`: `arrRebuild` control fixture retained as the documented
  T18 non-fire reproducer; C3a compiles and runs it exit 0 and prints the
  emitted `store.i64` count without an acceptance assertion on reuse.
- `trap_cap_neg.talma`, `trap_cap_big.talma`, `trap_get_idx_neg.talma`,
  `trap_get_idx_hi.talma`, `trap_set_idx_neg.talma`, `trap_set_idx_hi.talma`,
  `trap_push_maxlen.talma`: seven trap cases, each required to exit 136.
- `use_array.talma`: minimal before-failing and standalone run fixture.

C3 gate arms:

- **C3a:** module set exactly `array.talma buffer.talma error.talma
  option.talma result.talma`; c1/c2/old stdlib module hashes unchanged; exact
  export list, zero imports, four externs, data declaration, no `arrData`
  mention; standalone compile with all seven exports; `use_array`, positive,
  boundary, and `arr_rebuild` compile and run exit 0; positive `.clif` has the
  seven `%D$$std_2farray$$arr*` functions, `MkArray` constructor/accessors,
  and drop walker, and no `arrData` function; before-failing `use_array` fails
  with `module not found` naming `std/array` under a scratch root containing
  only c1+c2 modules, under the old stdlib root, and under an empty root.
- **C3b:** loop and positive run exit 0 under the c3 malloc/free interposer
  requiring `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`; Valgrind memcheck
  requiring `ERROR SUMMARY: 0 errors`, no invalid read/write, no definite
  leak, with explicit skip and version record when absent; match-nonempty `sed`
  fire-on-fault arms on scratch library copies for bounds guards in `arrGet`
  and `arrSet`, growth candidate/floor/threshold, growth copy and old-backing
  free, overflow guards (`len >= maxSlot`, `cap > maxSlot/2`, `cap > maxSlot`),
  and explicit-free removal in `arrFree` (`LIVE > 0`). No fired reuse/transmute
  arm or pass/fail claim is present.
- **C3c:** boundary fixture exits 0; all seven trap fixtures exit 136; no
  `arrData` function in the positive clif; old stdlib, c1, and c2 module hashes
  unchanged; explicit note that c3 makes no reuse/transmute pass/fail claim.
- **C3d:** c3 source and seed equal c2 source and seed; fixed point (5)/(8);
  seed size 1104842 and sha256 `390b27a0...`; source sha256 `f0b7c6ac...`;
  zero prelude in own `.clif`; source has no top-level `use`/`export`;
  self-reproduction matches `talma_c3/frozen.clif`; old stdlib, c1, and c2
  module hashes unchanged; `talma_collections/lib/std` contains exactly five
  files.

Measured gate result: `bash talma_c3/check-step.sh` exited 0 in 1m40.8s with
final line `all checks passed (.clif size: 1104842 bytes)`. All fault arms
failed their targets; outputs are in `talma_c3/FREEZE_READINESS.md`.

**Arc amendment.** `talma_collections/ARC-PROPOSAL.md` receives only the
bounded amendment: §3.1 replaces the T18 reuse claim with the measured
single-variant nonrecursive limitation and mechanism; §3.3 qualifies the
`Buffer` reuse sentence with the same finding; §5.1 removes the fired
reuse/transmute arm from the `talma_c3` row; §7 adds the T18 non-fire finding
row; §8 adds the compiler/reuse open item with owner, trigger, and reason. No
other arc text is rewritten.

---

## 6. Measurement statement

`talma_c3` makes no performance claim. No runtime timing benchmark is required
or recorded. The compiler source, seed, old stdlib source, and existing cell
shapes are unchanged, so the existing five workloads and the strings
benchmarks are unaffected; they were not rerun and their numbers in
`BENCHMARKS.md` are unchanged. No `RESULTS.md` is added. If an array timing
measurement is recorded later, it must follow `docs/PERFORMANCE_DISCIPLINE.md`
with at least three input sizes, exact commands, machine, caps, N,
minimum/median/variance, flags, instrument limits, and `RESULTS.md`; this tier
records derived complexity/allocation and functional interposer/Valgrind
instruments only.

---

## 7. Findings disposition

- **Growable string builder** (carried): resolved for byte construction by c2
  `Buffer`; c3 adds no `StringBuilder`. Owner remains c2/arc.
- **F3 data-without-malloc latent crash and `ptr` field drop rule** (carried):
  `array.talma` declares `(extern "malloc" ((size i64)) ptr)`; the compiler
  crash is not fixed. `ptr` fields remain undropped, so `arrFree` is explicit
  and `Array` drop frees only the cell. Reproducer pointer: removing the
  module's `malloc` extern in a scratch copy reproduces the inherited compiler
  failure recorded in c1/c2.
- **Explicit `arrFree` due undropped `ptr` field** (this tier): backing storage
  is library-owned and released only by `arrFree`; the cell is released by RC
  drop. The interposer observes `LIVE > 0` when `arrFree` is removed in the
  loop fixture or when the growth old-backing free is removed.
- **c1/c2 tracked findings and fixture drop shape** (carried, not fixed):
  generic field-accessor direct surface calls and same-handle/tail RC drop
  behavior remain. `Array` fixtures use inline calls, non-tail `let r ... r`
  value shapes, and `i64`-only loop state so cells and backing free. The loop
  fixture wraps its body in `let r ... r`; without that shape the `arrSet`
  same-handle alias leaves one 40-byte cell live per iteration, which is
  recorded as the c1/c2 tracked alias behavior rather than changed in compiler
  source. No new array-specific compiler defect is claimed.
- **F2 UTF-8-only byte transport, noncharacter policy, `stringCopy`
  reconciliation** (carried): c3 fixtures use ASCII source and no String
  conversion; no lexer or String API change.
- **`bufPushDec`/F1, M9a/M9b poison tail, G10 fault algebra, prelude-scan
  conservatism** (carried): no lexer, runtime prelude, poison, or scan change.
  Poison does not cover raw libc backing stores freed by `arrFree`; interposer
  and Valgrind cover malloc/free and invalid access only.
- **T18 reuse non-fire on nonrecursive single-variant `Array`/`Buffer`** (open):
  c3 drops the fired reuse gate; the arc claim is corrected in §3.1/§3.3/§5.1
  and recorded in §7/§8. Owner: compiler/reuse tier. Trigger: a compiler tier
  that fixes `paramEscapesFix`/`isImmediateTagExpr` handling for non-immediate
  tag reads (for example the A4 `(loadI32 (isub (tVar g) 4))` shape) or
  otherwise makes T18 fire on the settled declaration. Reproducer:
  `talma_c3/test/arr_rebuild.talma` and the `bufRebuild` probe; commands and
  emitted evidence are in `talma_c3/FREEZE_READINESS.md`.
- **No performance claim** (this tier): recorded in this proposal,
  `talma_c3/FREEZE_READINESS.md`, and `BENCHMARKS.md`; no benchmark numbers
  changed.
- **No compiler or runtime fix** (this tier): compiler source and frozen seed
  are byte-identical to c2; no prelude, drop, reuse, poison, or loader change.

---

## 8. Deviations and tracked findings

- The only inherited assertions changed are the three module-set list lines
  C1a, C2a, and C2d, each extended by one file to include `array.talma`.
- Extra fixtures beyond the minimum positive/boundary/use fixture were added
  for per-trap exit 136, the loop interposer/Valgrind arms, fault targets, and
  the documented `arrRebuild` non-fire control.
- The T18 reuse/transmute gate was dropped after the STOP measurement; the
  finding is tracked with owner and trigger above and in the arc proposal.
- No compiler source, seed, old stdlib, c1/c2 module, old tier, build driver,
  `docs/TOOL_LANGUAGE_PLAN.md`, `RESULTS.md`, or Fungal file changed.
