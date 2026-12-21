# talma_m2 proposal: root `main` entry contract and `std/args`

As-built tier record for the second tier of the phase 1 item 2 arc
(`talma_stdlib/ARC-PROPOSAL.md` §2, §4, §5.1-§5.4, §7 m2 row, §8, §9, §11).
Baseline: `main` at `8499fc89e1e96e43d1f5c4b63fe000d66e65857d` (ledger after
PR #14 merge `1550b675c003794d0dcefc7e8732ad3eaa6cb919`), working tree clean.
Parent seed: `talma_m1/frozen.clif`, 1097412 bytes, sha256
`e1139b35c85a4b39b4d56406c3a14077b12ec125afd062a225da23cc8094f8f1`.

Evidence labels: **measured** claims name the command, conditions, and
observed output; **derived** claims name premises and the step; **hypothesis**
claims name the observation that would settle them. Every load-bearing claim
names its falsifier. Line numbers cite `talma_m1/src/compiler.talma` at the
baseline and `talma_m2/src/compiler.talma` at this tier unless another file is
named.

---

## 1. Claim, scope, and decisions

**One feature.** `talma_m2` makes the root `main` entry contract explicit and
adds the `std/args` library module. The compiler accepts exactly two root
`main` surface signatures, rejects every other root `main` signature, and
leaves `main () i32` and `main (argc i32) (argv ptr) i32` emission unchanged.
`std/args` supplies `argCount` and `argInto` over the passed `argc`/`argv`
using caller buffers, raw bytes, and status sentinels.

**In scope.**

- Compiler root `main` validation in both stdin and file modes: accepted
  `(defn main () i32 ...)` and
  `(defn main ((argc i32) (argv ptr)) i32 ...)`; arbitrary parameter names;
  plain non-generic `defn`; return exactly `i32`; reject wrong arity, wrong
  parameter types, swapped types, extra/missing parameters, wrong returns,
  and generic main.
- `talma_stdlib/lib/std/args.talma` exporting `argCount` and `argInto` with
  private helpers, no externs, no `String`, no `std/bytes`, no allocation, no
  new builtin/type/cell/drop.
- New gates `M2a`-`M2c`, fixtures, frozen seed, CI repoint, and README /
  BENCHMARKS / `docs/PERFORMANCE_DISCIPLINE.md` gate-pointer updates.

**Out of scope.** `std/bytes.stringToBytes` and `std/path` (m3); `std/io`,
`std/sys` (m4); `std/env` (m5); `std/stat` (m6); `std/dir` (m7);
`talma_build.sh` (m8); `Result`/`Option`; compiler source migration to
modules; new lexer/parser forms; compiler `CoreType`/`Type`/prelude/drop
changes; assembler/linker changes; `talma_stdlib/ARC-PROPOSAL.md` edits; any
`talma_m1`, `talma_s1`-`s4`, prior tier, benchmark, tools, or `STATE.md` edit.

**Why `stringToBytes` stayed in m3.** `std/args` receives argv as a raw
`ptr` to NUL-terminated byte strings from the formal entry `argv ptr` and
returns lengths/buffers to byte-slice callers. It needs only `loadI8`,
`storeI8`, `loadPtr`, `iadd`, `imul`, `iand`, and comparisons, all present in
the inherited language (probe below). Converting a `String` to bytes belongs
to `std/bytes` in `talma_m3` (`talma_stdlib/ARC-PROPOSAL.md` §5.3, §7); no
m2 API takes or returns a `String`, so moving `stringToBytes` earlier is not
needed. Falsifier: an m2 API or fixture whose signature requires a `String`
input/output or a new builtin; none exists.

---

## 2. Baseline and pre-flight re-derivation

### 2.1 Measured baseline

```
$ git rev-parse HEAD
8499fc89e1e96e43d1f5c4b63fe000d66e65857d
$ git status --short
(no output)
$ git log --oneline -3
8499fc8 docs: update development ledger
1550b67 talma_m1: whole-program modules and compiler file input (#14)
a8a80af docs: update development ledger
$ wc -c talma_m1/frozen.clif
1097412 talma_m1/frozen.clif
$ sha256sum talma_m1/frozen.clif
e1139b35c85a4b39b4d56406c3a14077b12ec125afd062a225da23cc8094f8f1  talma_m1/frozen.clif
$ sed -n '17p' .github/workflows/ci.yml
      - run: bash talma_m1/check-step.sh
$ ls talma_m2
ls: cannot access 'talma_m2': No such file or directory
$ ls talma_stdlib
ARC-PROPOSAL.md
$ ls talma_stdlib/lib
ls: cannot access 'talma_stdlib/lib': No such file or directory
$ grep -n 'talma_m1/check-step.sh' docs/PERFORMANCE_DISCIPLINE.md
132:  tier's `check-step.sh` (currently `talma_m1/check-step.sh`); the P1b gate's
```

### 2.2 Compiler and fixture sites

Baseline `talma_m1/src/compiler.talma` loader/entry sites verified:
`mlLoadProgram :11990`, `mlScanModuleForms :10918`, `mlCollectDefnEntry
:11068`, `mlAddLocal :10997`, `mlDefnName :11024`, `mlRewriteDefnForm
:11740`, `defnConv :2952` (main uses `ccSysv`; no other arity/type check),
`collectDefnSig :3007` (accepts any parameter/return surface parse), and
`main :12010` with `(argc i32) (argv ptr) i32`. Existing `main` diagnostics in
the m1 loader are `mlErrNonRootMain :10480`, `mlErrDupMain :10479`, and
`mlErrReservedMain :10481`; they stay m1's checks, ordered before the new
signature check.

**Inherited fixture scan.** A Python scan of all 373 `.talma` files under
`talma_s1`-`s4`, `talma_m1`, `talma_tier*`, `talma_p*`, `talma_strings`, and
`talma_benchmarks` found 327 `defn main` occurrences; every occurrence matches
`main () i32` or `main ((name i32) (name ptr)) i32` (the latter is the
compiler source and probe/fixture forms). The inherited gate shell bodies also
contain generated main fixtures at `talma_s4/check-step.sh:860` and `:928`,
both `main () i32`. `talma_m1/test/root_no_main.talma` has no `main`. No
inherited fixture or compiler source has a signature outside the two accepted
forms or absent, so validation cannot break an inherited input.

**`std/args` primitive probe.** A temporary fixture using `std/args` exported
calls compiled with the m1 seed compiler under `ulimit -v 4000000`, linked,
and exited 0 with arguments `a b`; `loadI8`, `storeI8`, `loadPtr`, `iadd`,
`imul`, `iand`, `icmp*` all typechecked for `ptr`/`i64` parameters. The temp
directory was removed.

---

## 3. Entry contract as built

### 3.1 Accepted surface forms

The root `main` validation accepts exactly these two shapes:

| form | accepted condition |
|---|---|
| `(defn main () i32 body)` | plain non-generic `defn`; parameter list is the empty list; return type identifier exactly `i32` |
| `(defn main ((argc i32) (argv ptr)) i32 body)` | plain non-generic `defn`; parameter list has exactly two 2-item lists; first parameter type exactly `i32`, second type exactly `ptr`; parameter names arbitrary identifiers; return type identifier exactly `i32` |

`body` is not inspected by the validator. A root without `main` still
compiles and emits no `%main`; `valid_main_no_main.talma` and inherited
`talma_m1/test/root_no_main.talma` cover this in file and stdin modes. The
root `main` must be a plain non-generic `defn`; `(defn (main A) ...)` is
rejected. The validator checks the surface types before later elaboration;
`i32`, `ptr`, and `i32` return are matched as exact identifiers.

Rejected root forms: one parameter (`(argc i32)`), three parameters
(`(argc i32) (argv ptr) (extra i32)`), `argc i64`, `argv i64`, swapped
parameter types (`(argc ptr) (argv i32)`), return `i64`, return `noreturn`,
generic `(defn (main A) ...)`, and any other parameter shape/arity/type or
return type. A non-`defn` top-level `main` (for example `(bytes main "x")`)
keeps m1's `root main name is reserved` error in file mode; a non-root
module defining or exporting `main` keeps `non-root module may not define or
export main`, and a duplicate root `main` keeps `duplicate main`.

### 3.2 Validation stage, order, and diagnostic

Implemented in `talma_m2/src/compiler.talma` as `mlMainNameIsMain :11991`,
`mlMainParamIs :12003`, `mlMainParamsOk :12012`, `mlMainRetOk :12022`,
`mlMainSigOk :12027`, `mlValidateMainForm :12031`, and `mlValidateRootMain
:12044`, called from `mlLoadProgram :12052`.

- **File mode order.** Module load/parse/scan, `mlBuildMappings` (duplicate
  local, duplicate main, non-root main, export errors, malformed defn),
  `mlCollectExternsAll` (extern conflicts), and `mlRewriteAllModules` (private
  names/collisions/rewrite) run before `mlValidateRootMain`; the loader's
  `mlDiagSet 0 0` clear runs after validation. Thus m1 loader/main errors keep
  their precedence, and a root signature error in file mode carries the root
  file label because the root label is still set.
- **Stdin mode order.** `mlCheckStdinUse` runs before `mlValidateRootMain`;
  stdin has no file label, so the diagnostic is line/column only.
- **Exact diagnostic.** Exit 1, stderr text:
  `invalid root main signature (expected () i32 or (argc i32) (argv ptr) i32)`
  at the main name node's line/column. File mode prints
  `tier11: <root-path>:<line>:<col>: invalid root main signature ...`; stdin
  prints `tier11: <line>:<col>: invalid root main signature ...` (observed
  wrong fixtures: line 1, column 7).
- **Both modes validate.** Wrong signatures are rejected in file roots and
  stdin; valid `main () i32` and two-arg forms compile in both, and parent m1
  vs child m2 emits are byte-identical for the valid fixtures. The compiler's
  own `main (argc i32) (argv ptr) i32` (`talma_m2/src/compiler.talma:12074`)
  is accepted during self-compile, making the fixed point discriminating for
  entry acceptance while module/stdlib resolution remains blind.
- **No emission change.** `defnConv`, entry emission, and body/type emission
  are unchanged. Only the validator pass is added. Falsifier: a valid fixture
  or inherited gate whose emitted CLIF differs from parent m1; `M2a` compares
  parent/child emits and inherited gates stay green.

---

## 4. `std/args` library

### 4.1 Module and surface

File: `talma_stdlib/lib/std/args.talma`, module identity `std/args`, loaded
with `-I talma_stdlib/lib` (the future build driver will supply that root).
Exports: `argCount (argc i64) -> i64` and
`argInto (argc i64) (argv ptr) (index i64) (out ptr) (cap i64) -> i64`.
Private helpers: `argsScanLen ((p ptr) (i i64)) i64` and
`argsCopyGo ((src ptr) (dst ptr) (i i64) (len i64)) i64`. The file has no
`use`, no `extern`, no `data`, no lambdas, no allocation, no `String`, no
`StringView`, no new type/cell/drop, and no compiler builtin.

### 4.2 Semantics and validation table

`argCount`:

| input | result |
|---|---|
| `argc < 0` | `-2` (invalid argument) |
| `argc >= 0` | `argc` (zero/positive count unchanged) |

`argInto` validation and action order:

| step | condition | result |
|---:|---|---|
| 1 | `argc < 0` | `-2` |
| 2 | `argv == 0` | `-2` |
| 3 | `out == 0` | `-2` |
| 4 | `cap < 0` | `-2` |
| 5 | `index < 0` or `index >= argc` | `-1` (checked before touching `argv[index]`) |
| 6 | loaded `argv[index] == 0` (null argv entry) | `-2` |
| 7 | scan bytes from `argv[index]` until NUL, masked `& 255` | length `len >= 0` |
| 8 | `len > cap` | `-3`, no write to `out` |
| 9 | copy `len` raw bytes to `out`, return `len` | `len >= 0`, no trailing NUL |

- **Ordering stated.** Invalid `argc`/`argv`/`out`/`cap` are checked before
  index bounds, so `argInto` with negative `argc` or `cap` returns `-2` even
  when the index is also out of range. Bounds are checked before loading
  `argv[index]`, and the null entry is checked before reading the argument
  string. `argc == 0` with any index returns `-1`.
- **No partial write.** The length scan and `len > cap` check precede the
  first `storeI8`; `-3` leaves the caller buffer byte-identical (fixture
  `args_api` checks sentinel bytes before/after).
- **Empty argument.** `len == 0`; with `cap == 0` or positive `cap` returns
  `0` and writes nothing (no NUL); `out` must still be non-null.
- **Arbitrary bytes.** Copy masks source bytes `& 255` and stores the same
  byte (`0x00` can only terminate; non-UTF-8 bytes such as `0xFF` are preserved
  exactly); no UTF-8 validation/conversion and no NUL normalization.
- **Program name.** Index 0 is `argv[0]` (the program path bytes supplied by
  the OS); the library does not special-case it.
- **Precondition and bounds.** Each `argv[index]` is assumed to be a
  NUL-terminated C string as supplied by the process entry; the library reads
  no argv slot beyond `0..argc-1`, rejects null `argv` and null entries, and
  scans only until the entry's NUL. A caller that fabricates non-NUL-terminated
  argv entries violates the entry contract; no length parameter exists in
  the fixed API to bound such memory.

### 4.3 Width convention

The formal entry `argc` is `i32`; `std/args` takes `argc i64`. A two-arg
fixture passes the formal `i32` `argc` directly to `argCount` and `argInto`
`i64` parameters, relying on the inherited numeric Long bridge and the
emitter's narrow-to-wide prologue (the deliberate convention recorded in
`talma_stdlib/ARC-PROPOSAL.md` §5.1 and §11). Pointer/`i64` arithmetic in
`args.talma` uses the same inherited bridge (`loadPtr`, `iadd`, `imul`,
`loadI8`/`storeI8`). No `i64`/`String`/`StringView` cross-use is relied on.
`M2b` fixture `args_width/main.talma` compiles through this path and runs
with controlled arguments; falsifier: rejection of the fixture or wrong
`argCount`/`argInto` results under the width bridge.

---

## 5. Compiler changes and unchanged sites

Added to `talma_m2/src/compiler.talma` (copy of `talma_m1/src/compiler.talma`):

- `mlErrMainSig` bytes constant at `:10481`.
- `mlMainNameIsMain` (`:11991`), `mlMainParamIs` (`:12003`),
  `mlMainParamsOk` (`:12012`), `mlMainRetOk` (`:12022`), `mlMainSigOk`
  (`:12027`), `mlValidateMainForm` (`:12031`), and `mlValidateRootMain`
  (`:12044`).
- Calls in `mlLoadProgram` (`:12052`): stdin branch after `mlCheckStdinUse`;
  file branch after `mlRewriteAllModules` and before `mlDiagSet 0 0`.

Unchanged: tokenizer/token tags, `parseUnit`, `collectHeaderGo`,
`collectDefnSig`, `defnConv`, `monoForms`, `expandDataDeclsGo`,
`lowerStringLitsGo`, prelude scans/helpers, drop walkers, `CoreType`/`Type`,
`collectRefs`, emitter, assembler, and all module loader behavior except the
validation hook. The compiler source remains single-file with no top-level
`use`/`export`; the `std/args` file is library source, not embedded in the
compiler.

---

## 6. Inherited gate adaptations and inherited-body diff

`talma_m2/check-step.sh` is `talma_m1/check-step.sh` with header paths/labels,
the following inherited-parent/seed adaptations, and appended `M2a`-`M2c`
gates. Every inherited assertion, fixture, threshold, and the model corpus is
preserved; no assertion is deleted, skipped, relaxed, or weakened.

1. **Header paths and labels.** `SRC` -> `talma_m2/src/compiler.talma`;
   `PARENT_FROZEN` -> `talma_m1/frozen.clif`; echo and chain step labels
   renamed from m1/P(s4)/A(m1)/B(m1) to m2/P(m1)/A(m2)/B(m2); step 1
   assembler fail label corrected to `talma_m1/frozen.clif`.
2. **s4 grandparent for s4-era assertions.** `M1a`, `M1j`, and `M1k` were
   written in m1 against parent P = s4; in m2 parent P is m1. The gate builds
   `$SCRATCH/s4gp` from `talma_s4/frozen.clif` (same assembly/link commands as
   the W6 s3-grandparent pattern) and uses it for the original s4-era
   comparisons/before-failing witnesses:
   - `M1a`: stdin representative emit comparison against parent s4; s4 stdin
     `use` rejection (`unknown top-level form`); s4 obsolete-file-argument
     check;
   - `M1j`: single-file emit/run parent comparison for `prec_single_*`; s4
     stdin rejection of module root `unknown top-level form`;
   - `M1k`: parent s4 later-pass diagnostic comparison.
   The child under test remains `$SCRATCH/B` (m2). W6's existing s3
   grandparent adaptation is retained unchanged.
3. **M1i seed comparison.** `M1i` compares `talma_m2/frozen.clif` with
   `$SCRATCH/clif_B` instead of `talma_m1/frozen.clif`; m1's seed remains the
   parent seed of the chain.
4. **Appended M2 gates.** `M2a` (entry contract), `M2b` (`std/args`), and
   `M2c` (fixed point/seed/self-compile acceptance) are added before the final
   size line; all inherited lines outside the above are unchanged.

**Inherited-body diff summary.** `diff -u talma_m1/check-step.sh
talma_m2/check-step.sh` shows only: header/SRC/PARENT_FROZEN/echo/step label
lines; the s4gp build and the M1a/M1j/M1k `$SCRATCH/P` -> `$SCRATCH/s4gp`
substitutions; the two M1i seed path changes; and the appended M2 block. No
inherited gate body logic, fixture path, threshold, W/U/V/G/s-M gate arm, or
model-corpus invocation is changed.

---

## 7. Gate plan and fixtures

Fixtures under `talma_m2/test/` (15 files):

- Valid entry fixtures: `valid_main_zero.talma`, `valid_main_twoarg.talma`,
  `valid_main_names.talma`, `valid_main_no_main.talma`.
- Wrong-signature fixtures: `err_main_sig/arity1.talma`,
  `err_main_sig/arity3.talma`, `err_main_sig/argc_i64.talma`,
  `err_main_sig/argv_i64.talma`, `err_main_sig/swapped.talma`,
  `err_main_sig/ret_i64.talma`, `err_main_sig/ret_noreturn.talma`,
  `err_main_sig/generic.talma`.
- Non-defn main fixture: `err_main_nondefn.talma`.
- Library fixtures: `args_width/main.talma` (two-arg `main` width/argv test
  with controlled arguments), `args_api.talma` (fabricated argv/static
  buffers, edge/sentinel tests with no shell arguments).

`M2a` arms: positive file compile/link/run for zero, two-arg, and arbitrary
parameter names; parent m1 vs child m2 file and stdin emit equality for the
two valid main fixtures; root without main compiles with no `%main` in both
modes; all eight wrong signatures reject in both modes with the diagnostic
(line/column only in stdin, root file label in file mode); m1 non-root,
duplicate, and non-defn main errors preserved; before-failing parent m1
accepts `arity1` in stdin and file mode while child rejects it; fire-on-fault
`m2_acceptall` (validator condition disabled) compiles `arity1`, and
`m2_reject2arg` (parameter-count branch changed to reject two-arg) fails on
`valid_main_twoarg` (match-nonempty seds, rebuilt from parent P).

`M2b` arms: positive `args_width` compiled with `-I talma_stdlib/lib` and run
with arguments `A`, empty string, 1024-byte long string, and raw `0xFF`
byte; checks `argCount`/`argInto` over the formal `i32` `argc` width path,
program name index 0, exact/large capacity, cap 0 on empty, long cap 1023
`-3` with sentinel unchanged, cap 1024 copy, non-UTF-8 byte 255 preserved,
no trailing NUL sentinel, out-of-range indices `-1`, negative cap `-2`,
cap 0 on nonempty `-3`. Positive `args_api` covers fabricated argv/static
buffers, `argCount` negative/zero/positive, `argc < 0`, `argv == 0`,
`out == 0`, `cap < 0`, index bounds before dereference, null argv entry,
empty argument cap 0/positive, sentinel no-partial-write for `-3`, and no NUL
appended. Before-failing parent m1 with an empty `-I` root (no
`std/args.talma`) fails `module not found` naming `std/args`; child m2 with
`-I talma_stdlib/lib` passes. Fire-on-fault scratch library copies
(match-nonempty seds) mutate bounds check, capacity check, length scan, copy
store, and `argCount`; each recompiled `args_api` must fail. Instruments:
heap interposer on `args_api` and `args_width` requires `0 0 0`; valgrind
memcheck clean when present (host condition recorded).

`M2c` arms: gate (5) `clif_A == clif_B`, gate (8) `clif_B == clif_C`, 24c/24d/
24e byte-identity, own CLIF zero format/list prelude functions, source no
top-level `use`/`export`, `talma_m2/frozen.clif` equals converged B emit,
frozen self-reproduction byte-identical, and self-compile acceptance of the
two-arg compiler `main`; fire-on-fault `m2_selfreject` rejects two-arg and
makes self-compile fail.

---

## 8. Asymptotic analysis and instruments

| feature or pass | derived time | derived space | falsifier |
|---|---|---|---|
| `mlValidateRootMain` | O(F) over merged top-level forms F; per form `mlValidateMainForm` O(1) checks except list count/param slots; `mlMainSigOk` O(1) | O(1) extra | validation work grows faster than O(F), or a valid/invalid form is missed |
| `argCount` | O(1): one sign comparison | O(1), no allocation | nonconstant work or allocation per call |
| `argInto` validation | O(1): five scalar checks, bounds check, pointer load, null check | O(1) | extra scan/allocation before validation or dereference before bounds |
| `argInto` scan + copy | O(len(arg) + 1) time: one NUL scan of `len` bytes plus one copy of `len` bytes (two passes over the argument); O(1) extra space; no allocation | caller buffer only; O(1) stack | work beyond argument bytes; per-call allocation; partial write on `-3`; scan past NUL/entry |

**No performance claim.** m2 records derived complexity and functional
instruments; no throughput measurement is owed by the arc row and no timing
is recorded. Instruments applied: the inherited malloc/free interposer on pure
`std/args` fixtures (zero allocations: `0 0 0`) and valgrind memcheck (clean,
0 errors) when installed. No fd/handle leak interposer is owed: m2 has no
file or directory handles and no I/O path. Valgrind cannot see RC imbalance
and the interposer does not measure time; neither is a throughput instrument.

---

## 9. Open items

- `std/bytes.stringToBytes` and `std/path` remain `talma_m3`; `std/args`
  callers needing `String` conversion will use `std/bytes` in m3.
- `argCount`/`argInto` negative-`argc` and negative-`cap` behavior is fixed
  here (`-2` invalid argument); the arc row did not specify those inputs.
- `argv` entries are assumed NUL-terminated per the C entry contract; a
  future API with explicit lengths is outside item 2's fixed surface.
- No module aliasing/qualified names, export-star, or compiler migration to
  modules is added here.
- Inherited carried findings (`bufPushDec` i64-min literal defect, F1
  `errNonAscii`, prior ledger findings, m1 `externData` pass-through and
  same-file identity limitations) remain owned as recorded in
  `talma_m2/FREEZE_READINESS.md`.
