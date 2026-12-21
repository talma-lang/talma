# talma_m2 freeze-readiness: root `main` contract and `std/args`

Built, self-hosting, gates green from the `talma_m1` seed, with all inherited
gates and the model corpus green. This is the as-built record for the cleared
shape in `talma_m2/PROPOSAL.md` and the m2 row of
`talma_stdlib/ARC-PROPOSAL.md` §7.

- Source: `talma_m2/src/compiler.talma` (12153 lines; copy of
  `talma_m1/src/compiler.talma` with root `main` validation added).
- Parent seed: `talma_m1/frozen.clif`, 1097412 bytes, sha256
  `e1139b35c85a4b39b4d56406c3a14077b12ec125afd062a225da23cc8094f8f1`.
- Frozen seed: `talma_m2/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Bootstrap: `talma_m1/frozen.clif` -> P (m1) emits m2 source -> `clif_A`
  (1104842 bytes); A (m2) emits it -> `clif_B` (1104842 bytes); B (m2) emits
  it -> `clif_C` (1104842 bytes). Gate (5) reports `same`; gate (8) requires
  `clif_B == clif_C`. `talma_m2/frozen.clif` is the converged B emit; `M2c`
  requires `cmp -s talma_m2/frozen.clif clif_B` and byte-identical
  self-reproduction.
- Gate command: `bash talma_m2/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`.
- Fixtures: 15 files under `talma_m2/test/`.
- Library: `talma_stdlib/lib/std/args.talma` (module identity `std/args`,
  exports `argCount` and `argInto`, private helpers `argsScanLen` and
  `argsCopyGo`; no externs, no `data`, no `String`, no allocation).

## What landed

- **Entry validator.** `mlErrMainSig` at `:10481`; helpers
  `mlMainNameIsMain :11991`, `mlMainParamIs :12003`, `mlMainParamsOk :12012`,
  `mlMainRetOk :12022`, `mlMainSigOk :12027`, `mlValidateMainForm :12031`,
  `mlValidateRootMain :12044`; calls in `mlLoadProgram :12052` (stdin branch
  after `mlCheckStdinUse`; file branch after `mlRewriteAllModules` and before
  `mlDiagSet 0 0`). Accepted surface forms:
  `(defn main () i32 body)` and
  `(defn main ((argc i32) (argv ptr)) i32 body)` with arbitrary parameter
  names, plain non-generic `defn`, return exactly `i32`. Wrong arity (1/3),
  wrong parameter types (`argc i64`, `argv i64`, swapped), wrong return
  (`i64`, `noreturn`), generic `(defn (main A) ...)`, and any other root
  `main` shape fail exit 1 with
  `invalid root main signature (expected () i32 or (argc i32) (argv ptr) i32)`
  at the main name position. File mode prefixes the root path and line/column
  (`tier11: <root-path>:1:7: ...`); stdin mode is line/column only
  (`tier11: 1:7: ...`). Root without `main` compiles with no `%main`.
  m1 non-root, duplicate, and non-defn `main` errors keep precedence because
  the validator runs after loader mapping/rewrite in file mode.
- **`std/args`.** `argCount` returns `-2` for negative `argc`, otherwise
  `argc`. `argInto` validates in order: `argc < 0` -> `-2`; `argv == 0` ->
  `-2`; `out == 0` -> `-2`; `cap < 0` -> `-2`; `index < 0 || index >= argc`
  -> `-1` (before dereferencing `argv`); null `argv[index]` -> `-2`; scan
  NUL-terminated bytes masked `& 255` to `len`; `len > cap` -> `-3` with no
  write; otherwise copy `len` raw bytes (no trailing NUL) and return `len`.
  Index 0 is the program name. Empty argument returns 0 for cap 0 or larger.
  Arbitrary non-UTF-8 bytes are preserved. No allocation, no externs, no
  `String`/`StringView`, no new type/cell/drop/builtin.
- **Width convention.** Formal entry `argc i32` is passed directly to
  `argCount`/`argInto` `argc i64` parameters through the inherited numeric
  Long bridge and emitter narrow-to-wide prologue; pointer/i64 arithmetic uses
  the same inherited bridge. `args_width/main.talma` compiles and runs through
  this path.
- **Unchanged sites.** No edit to tokenizer/parser, `collectDefnSig`,
  `defnConv`, emission, `monoForms`, `expandDataDeclsGo`, literal lowering,
  prelude/drop logic, `CoreType`/`Type`, assembler, model corpus, or m1 loader
  behavior beyond the validation call. Compiler source remains single-file
  with no top-level `use`/`export`.

## Pre-flight and proposal re-verification

Baseline verified at `8499fc89e1e96e43d1f5c4b63fe000d66e65857d`: clean working
tree; PR #14 merge `1550b675c003794d0dcefc7e8732ad3eaa6cb919`; m1 frozen
1097412 bytes with sha256 `e1139b35c85a4b39b4d56406c3a14077b12ec125afd062a225da23cc8094f8f1`;
CI `.github/workflows/ci.yml:17` ran `bash talma_m1/check-step.sh`; `talma_m2`
and `talma_stdlib/lib` absent.

Inherited fixture scan: 373 `.talma` files across prior tiers, `talma_m1`,
`talma_tier*`, `talma_p*`, `talma_strings`, and `talma_benchmarks` contain 327
`defn main` occurrences, all matching `main () i32` or
`main ((name i32) (name ptr)) i32`; generated gate-shell mains at
`talma_s4/check-step.sh:860,928` are `main () i32`; `root_no_main` has none. No
inherited signature is outside the two accepted forms or absent. A temporary
`std/args` primitive probe compiled and ran under the m1 seed with the 4 GB
compile cap and was removed.

## Inherited gate adaptations and diff summary

`talma_m2/check-step.sh` copies `talma_m1/check-step.sh` with only:

1. Header paths/labels: `SRC` -> `talma_m2/src/compiler.talma`;
   `PARENT_FROZEN` -> `talma_m1/frozen.clif`; echo/chain labels P(m1)/A(m2)/
   B(m2); step-1 assembler fail label corrected to m1 seed.
2. s4-grandparent build `$SCRATCH/s4gp` from `talma_s4/frozen.clif`; `M1a`,
   `M1j`, and `M1k` s4-era parent comparisons and before-failing witnesses use
   `$SCRATCH/s4gp` instead of `$SCRATCH/P` (now m1), preserving every
   inherited assertion. W6's existing s3-grandparent adaptation is unchanged.
3. `M1i` seed comparison changed from `talma_m1/frozen.clif` to
   `talma_m2/frozen.clif`; m1 seed remains the parent seed.
4. Appended `M2a`, `M2b`, `M2c` gates before the final size line.

No inherited assertion, threshold, fixture, model-corpus call, or W/U/V/G/s-M
arm is deleted, skipped, relaxed, or changed. The diff contains only the
above substitutions plus the 225-line appended M2 block.

## Fixed-point and acceptance evidence

- **Declared blind/discriminating boundary.** The compiler source has no
  top-level `use`/`export` and no `std/args` import; module and stdlib
  resolution remain blind in self-compile. Entry validation is
  discriminating for acceptance: the compiler's own
  `(defn main ((argc i32) (argv ptr)) i32 ...)` at `:12074` is validated and
  accepted by A/B during self-compile; if the two-arg form were rejected the
  chain and self-compile would fail.
- Gate (5) `clif_A == clif_B`: `same` (1104842 bytes).
- Gate (8) `clif_B == clif_C`: passed; final line `all checks passed (.clif
  size: 1104842 bytes)`.
- 24c/24d/24e byte-identity preserved (`M2c` and inherited W7).
- Own CLIF zero format/list prelude functions (`M2c` and M1i).
- Source `grep -nE '^\((use|export)([[:space:]]|\()'` returns none (`M2c`).
- Frozen seed equals converged B emit; assembling `talma_m2/frozen.clif`,
  linking `M2`, and running `M2 < talma_m2/src/compiler.talma` emits
  byte-identical `talma_m2/frozen.clif` (1104842 bytes, sha256 above; `M2c`).
- Self-compile acceptance fault `m2_selfreject` mutates the two-arg branch
  and makes self-compile fail (`M2c`).

## Gate results

Command `bash talma_m2/check-step.sh` exits 0 with final line `all checks
passed (.clif size: 1104842 bytes)`. Inherited gates (model corpus, s1 G1-G10,
s2 V1-V14, s3-model, U1-U13, W1-W9, bootstrap/fixed-point, M1a-M1k) all pass.

- **(M2a)** valid `valid_main_zero`, `valid_main_twoarg`, `valid_main_names`
  compile/link/run exit 0; parent m1 and child m2 file-mode and stdin emits
  are byte-identical for zero/two-arg fixtures; root without `main` compiles
  in both modes with no `%main`; all 8 wrong-signature fixtures reject in both
  modes with the diagnostic (file label in file mode, line/column only in
  stdin); m1 non-root define/export main, duplicate main, and non-defn
  reserved-main errors preserved; before-failing parent m1 accepts
  `arity1.talma` in stdin and file mode while child rejects it. Fault
  `m2_acceptall` (validator name condition disabled) compiles `arity1.talma`;
  fault `m2_reject2arg` (two-param branch changed to 3) fails
  `valid_main_twoarg.talma`.
- **(M2b)** `args_width/main.talma` compiles with `-I talma_stdlib/lib` and
  runs exit 0 with arguments `A`, empty string, 1024-byte `x` string, and raw
  `0xFF` byte; covers i32-to-i64 width, index 0 program name, exact/large cap,
  cap 0 on empty, long cap 1023 `-3` sentinel unchanged, cap 1024 copy, byte
  255 preserved, no trailing NUL, bounds `-1`, negative cap `-2`, nonempty cap
  0 `-3`. `args_api.talma` covers fabricated argv/static buffers,
  `argCount` negative/zero/positive, `argc < 0`, `argv == 0`, `out == 0`,
  `cap < 0`, bounds before dereference, null argv entry, empty cap 0/positive,
  `-3` no partial write, and arbitrary byte copy. Before-failing parent m1
  with empty `-I` fails `module not found` naming `std/args`; child passes.
  Faults `bounds`, `capacity`, `length`, `copy`, `argcount` on scratch library
  copies (match-nonempty seds) each cause `args_api` to fail. Interposer:
  `args_api` and `args_width` both `MFL 0 0 0` (zero malloc/free/live);
  valgrind `3.25.0` memcheck clean on both (`ERROR SUMMARY: 0 errors from 0
  contexts`). No fd/handle interposer is owed (no IO/handles in m2).
- **(M2c)** gate (5)/(8), 24c/24d/24e, m2 frozen seed equality, frozen
  self-reproduction, zero own-CLIF prelude, source no top-level `use`/`export`,
  and self-compile acceptance of two-arg main pass; fault `m2_selfreject`
  makes self-compile fail.

## Asymptotic analysis and instruments (as built)

| feature or pass | derived time | derived space | falsifier |
|---|---|---|---|
| `mlValidateRootMain` | O(F) over F top-level forms; per form O(1) checks | O(1) extra | growth faster than forms, or missed invalid form |
| `argCount` | O(1) | O(1), no allocation | nonconstant work or allocation |
| `argInto` validation | O(1) scalar/pointer checks, bounds before dereference | O(1) | dereference before bounds or hidden allocation |
| `argInto` scan + copy | O(len(arg) + 1): NUL scan plus copy, two passes; masked byte reads | O(1) extra; caller buffer only | work beyond argument bytes, allocation, partial write on `-3`, read past entry |

No throughput claim is made; no timing is recorded and no `talma_m2/RESULTS.md`
is owed by the arc row. Instruments used: malloc/free interposer (`0 0 0` on
both `std/args` fixtures) and valgrind memcheck (clean both, version 3.25.0,
host conditions recorded above from the gate run). Valgrind cannot see RC
imbalance and neither instrument measures time; no fd or directory handle
exists in m2. `argInto` assumes NUL-terminated argv entries per the C entry
contract and never reads outside `argv[0..argc-1]`; null pointer/entry cases
return `-2` before scanning.

## Deviations from the proposal or charter

1. The arc row leaves negative `argc` and negative `cap` unspecified. This
   tier fixes `argCount(-n) = -2`, and in `argInto` checks `argc < 0`,
   `argv == 0`, `out == 0`, `cap < 0` (all `-2`) before index bounds (`-1`)
   and null argv entry (`-2`); `-3` is capacity-only with no partial write.
2. Main validation runs after m1's loader/mapping/rewrite checks and before the
   loader clears `mlDiagState`, so file-mode signature errors carry the root
   file label while stdin errors carry line/column only; the diagnostic text
   and position are recorded in `PROPOSAL.md` §3.2.
3. `M2c` is added as the inherited-target/fixed-point/self-compile-acceptance
   gate beyond the two named feature gates; its fault `m2_selfreject` covers
   self-compile rejection of the two-arg form.
4. `args.talma` uses two private helpers (`argsScanLen`, `argsCopyGo`); no
   externs, `String`, `data`, lambda, or allocation is used. `stringToBytes`
   remains m3 because no m2 API needs a `String` conversion.
5. No performance claim or `RESULTS.md`; derived complexity and functional
   instruments are recorded here.

## Tracked findings (file and line)

- `assembler/README.md:11,33`: stale claims naming `talma_tier0` and a Dart
  frontend. Carried unchanged (out of scope).
- `BASELINE.md:49`: large-live-set ratios 2.0×/2.2×/2.1× differ from the
  tier23 record (2.3×/2.2×/2.2×). Carried unchanged.
- `talma_tier23/BENCHMARK_MATRIX.md:36,43`: churn prose says "faster than
  Rust" while the table records Talma 3.12s vs Rust 2.36s (T/Rust 1.3×).
  Carried unchanged.
- `talma_strings/ARC-CLOSURE.md:16`: still says `talma_s4` PR #12 is open/pending
  though merged at `0f1a54a`. Carried unchanged.
- `docs/PERFORMANCE_DISCIPLINE.md:132-133`: P1b gate's wall-clock timing
  wording remains; line 132 current-gate path is updated to `talma_m2`.
  P1b wording carried unchanged.
- `bufPushDec` signed i64-min literal defect:
  `talma_s3/src/compiler.talma:962-967` and `:969-975` (carried in the m2
  source copy; reproducer in `talma_strings/ARC-CLOSURE.md`). Owner: next
  lexer/literal tier; m2 edits no lexer/literal code.
- F1 `errNonAscii` unreachable:
  `talma_m2/src/compiler.talma:212` (message) and `:1356-1357` (check).
  Owner: next lexer/literal tier; carried unchanged.
- m1-scoped limitations carried unchanged: path-string-only identity and root
  basename (`talma_m1/PROPOSAL.md:114`, `talma_m1/FREEZE_READINESS.md:298`);
  `externData` pass-through outside loader rewrite/dedup/privacy
  (`talma_m1/PROPOSAL.md:156-160`, `:550`); post-loader diagnostics
  line/column only (`talma_m1/PROPOSAL.md:324`).
- `talma_stdlib/ARC-PROPOSAL.md` and all prior tier records, benchmarks,
  assembler, tools, and `STATE.md` are unchanged by this tier (including the
  PR #13 low notes and ledger items).
