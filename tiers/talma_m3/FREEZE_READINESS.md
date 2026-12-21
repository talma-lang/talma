# talma_m3 freeze-readiness: `std/bytes.stringToBytes` and `std/path`

Built, self-hosting, gates green from the `talma_m2` seed, with all inherited
gates and the model corpus green. This is the as-built record for
`talma_m3/PROPOSAL.md` and the m3 row of `talma_stdlib/ARC-PROPOSAL.md` §7
(`:680`).

- Source: `talma_m3/src/compiler.talma`, 12153 lines, byte-identical to
  `talma_m2/src/compiler.talma`, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- Parent seed: `talma_m2/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Frozen seed: `talma_m3/frozen.clif`, 1104842 bytes, byte-identical to
  `talma_m2/frozen.clif`, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Gate command: `bash talma_m3/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`.
- Libraries: `talma_stdlib/lib/std/bytes.talma` (23 lines);
  `talma_stdlib/lib/std/path.talma` (242 lines).
- Fixtures: exactly `talma_m3/test/bytes_api.talma` and
  `talma_m3/test/path_api.talma`; no additional fixtures.
- No `talma_m3/RESULTS.md`; no performance claim.

## What landed

- **`std/bytes`** (`talma_stdlib/lib/std/bytes.talma`): `(export
  stringToBytes)`; private `bytesValidate` (`:3`) and `bytesCopyGo` (`:10`);
  `stringToBytes` at `:16`. Validation/action order: `cap < 0 -> -1`; `out ==
  0 -> -1`; `n = stringLen s`; `n > cap -> -2` no write; copy `n` raw bytes
  with `stringByte & 255` and `storeI8`; return `n`; no trailing NUL. Empty
  String returns 0 with non-null out for cap 0/positive and writes nothing;
  null out returns `-1`; arbitrary bytes (raw `stringCopy` `{0xFF,0,'/','A'}`)
  preserved; no UTF-8 validation/embedded-NUL rejection; no allocation per
  call.
- **`std/path`** (`talma_stdlib/lib/std/path.talma`): `(export pathJoin
  pathNormalize pathBase pathDir pathToCString)`; private helpers listed in
  PROPOSAL §3.2 (`pathByteAt`, `pathHasNul`, `pathCopyRange`,
  `pathValidate1`, `pathValidate2`, `pathStripTrailSlash`, `pathSegStartBack`,
  `pathSegIsDot`, `pathSegIsDotDot`, `pathNormLenGo`, `pathWriteDotsBack`,
  `pathNormWriteGo`, `pathLastSlash`). Shared validation order: pointer/out
  null or negative length/cap `-1`; shared `pathHasNul` scan of every input
  slice `-2` (including ignored join `a` when `b` is absolute; before
  capacity); capacity `-3` with no partial writes; write and return content
  length. `pathJoin` right-empty/absolute rule order, overflow-safe
  subtractive capacity checks; `pathNormalize` lexical Clean with leading `/`
  preserved, absolute `..` ignored at root, relative leading `..` kept, slash
  collapse, trailing slash removal except root; `pathBase` trailing-slash
  ignore + last-element; `pathDir` last slash prefix through `lastSlash + 1`
  normalized by `pathNormalize`; `pathToCString` verbatim bytes plus one NUL,
  `cap <= pLen -> -3` (no overflow), returns `pLen`, empty cap 0 `-3`/cap 1
  success. No `String`, `StringView`, `std/bytes` import, externs, `data`,
  tuples, lambdas, static scratch, or allocation; textual `..` caveat: no
  symlink/filesystem inspection.
- **Compiler unchanged:** byte-identical source and seed to m2; no builtin,
  type/cell/prelude/drop/loader/emitter change; fixed point identical to m2
  (parent == child).
- **Unchanged out-of-scope files:** `std/args.talma`,
  `talma_stdlib/ARC-PROPOSAL.md`, all prior tiers, model corpus, benchmarks,
  assembler, tools, `STATE.md`, and other docs unchanged.

## Baseline verification and probe evidence

Baseline `main` at `85f59247e5b9c165b8856801d6c05d07365c0301`, clean working
tree; `talma_m2/frozen.clif` 1104842 bytes / sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`;
`.github/workflows/ci.yml:17` ran `bash talma_m2/check-step.sh`;
`talma_stdlib/lib/std/` contained only `args.talma`; `talma_m3` and
`bytes.talma`/`path.talma` absent; `talma_m2/src/compiler.talma` 12153 lines,
`biStringCopy`/`biStringLen`/`biStringByte` at `:510-512`.

Auditor baseline probes (measured at 85f5924 per charter): temporary
`std/bytes` module using `String` params + `stringCopy`/`stringLen`/
`stringByte`/`storeI8` compiled under m2 seed with `-I`, ran exit 0; bound
`let s "hi"` in a let-valued call gave `MFL 1 1 0` and valgrind 0 errors;
bound `stringCopy` raw String with `0xFF`, NUL, `/`, `A` gave `MFL 1 1 0` and
valgrind 0 errors; direct literal temporary gave `MFL 1 0 1`. Probes removed
by auditor.

## As-built API and example coverage

`bytes_api.talma` has 15 bound String constructions (`; K=15` in fixture) and
15 let-valued calls; no direct literal temporaries, no String in a tail-exit
scope, no data/tuples/lambdas. Cases cover: empty String cap 0/8 no write,
empty null out cap 0 `-1`, ASCII cap 8/3 exact, cap 2/cap 0 `-2` sentinel
unchanged, cap `-1`, multi-byte UTF-8 `"é"`, raw `stringCopy` bytes
`{0xFF,0,'/','A'}` cap 8/cap 4 exact, raw cap 3/cap 0 `-2`, raw cap `-1`,
raw null out `-1`.

`path_api.talma` has 163 cases in grouped drivers: `run_join` 37, `run_norm`
36, `run_base` 26, `run_dir` 34, `run_cstr` 20, `run_long` 10; only static
`bytes` buffers, integers, pointers, functions; no String/data/tuples/
lambdas/allocation. It covers every charter example/rule for all five
functions, non-UTF-8 bytes, embedded NUL in every input including ignored
join `a`, validation order (null/negative before NUL; NUL before capacity),
exact and one-less capacity with sentinel checks, errors leaving buffer
untouched via `outUntouched`, `pathToCString` cap `pLen`/`pLen+1` and empty
cap 0/1, and a 2052-byte `longp` (`"d/"*1024 + "leaf"`) at exact capacity:
normalize 2052, join with `"z"` 2054, base `"leaf"` 4, dir normalized prefix
2047, toCString pLen+1=2053 and pLen `-3` untouched.

## Inherited gate adaptations and diff summary

`talma_m3/check-step.sh` (3565 lines) copies `talma_m2/check-step.sh` with
only these non-header changes:

1. Header `SRC` -> `talma_m3/src/compiler.talma`, `PARENT_FROZEN` ->
   `talma_m2/frozen.clif`; echo/chain labels P(m2)/A(m3)/B(m3); step-1
   assembler fail label m2; gate (5) info text m3.
2. Existing s4gp (M1a/M1j/M1k) and W6 s3 grandparent (`w6_P0`) builds remain.
3. Added `$SCRATCH/m1gp` build from `talma_m1/frozen.clif` (same assembler/cc
   commands as s4gp); only the two inherited M2a before-failing wrong-root-
   main checks (`err_main_sig/arity1.talma` stdin/file) use `$SCRATCH/m1gp`
   because parent P=m2 rejects them while m1 accepts them. M2a valid-fixture
   P/B emit comparisons keep P (m2) and B (m3); wording identifies parent m1
   grandparent.
4. M1i frozen-seed comparisons and M2c seed comparisons/self-reproduction
   point to `talma_m3/frozen.clif`; m2 seed remains P parent seed.
5. M2b before-failing empty-`-I` check remains with P (m2) and fails
   `module not found` naming `std/args`; fail labels updated to parent m2
   with comment recording that this demonstrates the absent `std/args.talma`
   under empty `-I`, not a parent compiler limitation.
6. m2-era fail labels/comments updated to P=m2/B=m3 where not specifically
   m1/s4 grandparents (M2a valid emit labels/comments, M2c step label);
   conditions, sed expressions, caps, timeouts, fixture paths, thresholds,
   model-corpus call, and assertions unchanged.

`diff -u talma_m2/check-step.sh talma_m3/check-step.sh`: +234/-32 lines
(header/seed/m1gp/label changes plus the appended M3 block).

## Gate results

`bash talma_m3/check-step.sh` exits 0:
`all checks passed (.clif size: 1104842 bytes)`.
Inherited gates (model corpus, s1 G1-G10, s2 V1-V14, s3-model, U1-U13, W1-W9,
bootstrap/fixed-point, M1a-M1k, M2a-M2c) all pass.

- **M3a:** `bytes_api.talma` compiled/linked/ran exit 0 with P (m2) and B
  (m3) under `-I talma_stdlib/lib`; P and B CLIF files byte-identical
  (`cmp -s`). Before-failing observed first lines with empty `-I`:
  `tier11: talma_m3/test/bytes_api.talma:1:1: module not found: module search: std/bytes searched: talma_m3/test/ <emptyI>`
  for both P and B; B with library root passed. Interposer on `bytes_api`:
  `MFL 15 15 0` (`K=15`, `MALLOC == FREE == 15`, `LIVE == 0`; 15 repeated
  calls); valgrind 3.25.0 `--leak-check=full --error-exitcode=99`:
  `ERROR SUMMARY: 0 errors from 0 contexts`, no invalid access, no definite
  leak. Faults (scratch `bytes.talma`, match-nonempty, `bytes_api` fails):
  - `bytes_copy`: `s/(storeI8 (iand (stringByte s i) 255) (iadd out i))/(storeI8 0 (iadd out i))/` -> observed fixture exit 1.
  - `bytes_cap`: `s/(if (icmpLt cap n)/(if 0/` -> observed fixture exit 1.
- **M3b:** `path_api.talma` compiled/linked/ran exit 0 with P and B under
  `-I talma_stdlib/lib`; P/B CLIF byte-identical. Before-failing observed
  `tier11: talma_m3/test/path_api.talma:1:1: module not found: module search: std/path searched: talma_m3/test/ <emptyI>`
  for both P and B; B with library root passed. Interposer: `MFL 0 0 0`.
  Valgrind 3.25.0: `ERROR SUMMARY: 0 errors from 0 contexts` (no invalid
  access/definite leak). Faults (scratch `path.talma`, match-nonempty,
  `path_api` fails):
  - `path_nul`: `s/(if (icmpEq (pathByteAt p i) 0)/(if 0/` -> exit 1.
  - `path_normalize`: `/defn pathNormLenGo/,/defn pathWriteDotsBack/ s/(if (icmpGt pending 0)/(if 0/` -> exit 1.
  - `path_join`: `s/(if (icmpEq (pathByteAt b 0) 47)/(if 0/` -> exit 1.
  - `path_base`: `s/(let start (pathSegStartBack p end)/(let start 0/` -> exit 1.
  - `path_dir`: `s/(iadd last 1)/(iadd last 2)/` -> exit 1.
  - `path_cstring_cap`: `s/(if (icmpLe cap pLen)/(if (icmpLt cap pLen)/` -> exit 1.
- **M3c:** `cmp -s` m3 source vs m2 source and m3 frozen vs m2 frozen exit
  0; gate (5) `same`, gate (8) `clif_B == clif_C`, all 1104842 bytes;
  24c/24d/24e preserved; frozen equals converged `clif_B`; size 1104842;
  `sha256sum` equals expected; own CLIF zero prelude functions; source
  top-level `use`/`export` scan none; m3 source and both libraries no
  top-level `(use`; libraries no `(extern`/`externData`/`malloc`/`free`/
  `data` declarations; frozen self-reproduction (`B < talma_m3/src/compiler.talma`)
  byte-identical; byte-check fault arm mutated scratch frozen
  (`%main` -> `%maiN`) and source (`(defn main ` -> `(defn main!`) matched
  nonempty and `cmp -s` against real files failed for both. Inherited model
  corpus `(s1-model)` passed unchanged.

## Fixed-point and freeze evidence

- Gate (5) `clif_A == clif_B`: `same` (1104842 bytes). Gate (8)
  `clif_B == clif_C`: passed. 24c/24d/24e byte-identity preserved.
- `cmp -s talma_m3/src/compiler.talma talma_m2/src/compiler.talma` exit 0;
  `cmp -s talma_m3/frozen.clif talma_m2/frozen.clif` exit 0.
- `talma_m3/frozen.clif` equals converged B emit, size 1104842, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  self-reproduces byte-identically (`B < talma_m3/src/compiler.talma`).
- Own CLIF zero format/list prelude functions; compiler source no top-level
  `use`/`export`. Fixed point is identical to m2 (parent == child) and blind
  to module/stdlib-only code.

## Asymptotic analysis and instruments (as built)

| feature or pass | derived time | derived space | falsifier |
|---|---|---|---|
| `stringToBytes` | O(n) copy + O(1) checks | O(1) extra; caller buffer | work beyond n; allocation per call; partial write on `-2` |
| `pathJoin` | O(aLen+bLen) NUL scans + copy | O(1) extra; caller buffer | superlinear; allocation; partial write; capacity overflow |
| `pathNormalize` | O(n) NUL scan + backward length + backward write + copy | O(1) scalar state; caller buffer; no fixed scratch | superlinear; allocation; fixed scratch cap; partial write |
| `pathBase`/`pathDir` | O(n) validation/NUL scan + slash scans + copy/normalize | O(1) extra; caller buffer | superlinear; allocation; partial write |
| `pathToCString` | O(n) validation/NUL scan + copy + one NUL store | O(1) extra; caller buffer | extra write; partial write on `-3`; overflow |

No performance claim and no `talma_m3/RESULTS.md`. Instruments used:
malloc/free interposer (`s1mc.so`, MFL) and valgrind memcheck; `bytes_api`
MFL `15 15 0`, `path_api` MFL `0 0 0`; valgrind 3.25.0 clean on both
(0 errors from 0 contexts). No fd/handle interposer is claimed or owed (no
I/O/handles). Interposer counts malloc/free only (does not measure time) and
valgrind cannot see RC imbalance.

## Deviations from the charter

None. Implementation choices: `bytesValidate` factors shared cap/out check;
`pathValidate1`/`pathValidate2` share `pathHasNul`; `pathNormalize` uses two
backward single-return passes (no tuple/destructuring); `pathJoin` uses
subtractive capacity checks; `pathToCString` uses `cap <= pLen`; `pathDir`
uses `pathLastSlash` + `pathNormalize` on `lastSlash + 1`; path fixture groups
cases into per-operation drivers to keep main nesting shallow; no additional
fixtures beyond the two named.

## Tracked findings (file and line)

- `assembler/README.md:11,33`: stale `talma_tier0`/Dart claims.
- `BASELINE.md:35,49`: large-live-set ratios / baseline row discrepancies.
- `talma_tier23/BENCHMARK_MATRIX.md:36,43`: churn prose "faster than Rust" vs
  table Talma 3.12s / Rust 2.36s (T/Rust 1.3×).
- `talma_strings/ARC-CLOSURE.md:16,76`: line 16 says `talma_s4` PR #12 is
  open/merge pending though merged at `0f1a54a`; line 76 has the typo
  "Predictors 0/1" for "Predicates".
- `docs/PERFORMANCE_DISCIPLINE.md:132-133`: P1b gate wall-clock wording
  remains (line 132 current-gate path updated to m3; line 133 unchanged).
- `talma_m1/FREEZE_READINESS.md:243`: "3.2x-3.2x" wording.
- `talma_benchmarks/strings/build_fmt/build_fmt_s4.talma:13-57`: the handover
  claims `digGo`, `revRange`, and `appNum` are dead; at head 85f5924 that
  claim is contradicted: `main` calls `outGo` (which calls `appNum`, which
  calls `digGo` and `revRange`) and `recGo`/`ckGo` (`recGo` calls `appCstr`);
  all seven listed helpers are live. The handover dead-helper claim is
  stale/unverified and live helpers are not labeled dead.
- `bufPushDec` signed i64-min literal defect:
  `talma_s3/src/compiler.talma:962-967` and `:969-975` (carried in m1/m2/m3;
  owner next lexer/literal tier).
- F1 `errNonAscii` unreachable: `talma_m2/src/compiler.talma:212,1357`
  (carried in m3 copy; owner next lexer/literal tier).
- m1-scoped limitations carried: path-string identity/root basename
  (`talma_m1/PROPOSAL.md:114`, `talma_m1/FREEZE_READINESS.md:298`);
  `externData` outside loader rules (`talma_m1/PROPOSAL.md:156-160`);
  post-loader diagnostics line/column only (`talma_m1/PROPOSAL.md:324`).
- ARC-PROPOSAL PR #13 low notes: (1) §5.1 says `i64`/`String`/`ptr`
  cross-use is unrelied while §11 says `i64`/`String`/`StringView`; (2) §5.1
  lists `argc` among libc extern widths though `argc` is the formal entry
  parameter; (3) `dirNextInto` invalid-handle rule names `-1`/`0` without
  stating whether all non-positive values return `-4`.
- m2 review low notes: (1) inherited `M1i` step name now checks the m2 frozen
  seed (the M1i seed path is now `talma_m3/frozen.clif` in the copied gate);
  (2) `M2b` before-failing with empty `-I` demonstrates the absent
  `std/args.talma` rather than a parent compiler limitation (also recorded in
  the gate adaptation section); (3) `argCount(-n) = -2` shares the
  invalid-argument sentinel.
- New m3 finding: inherited m2 compiler segfault in `emitFnDecls`/`fnEntrySig`
  (`talma_m2/src/compiler.talma:7895`) on user tuple/destructuring without an
  `extern "malloc"` declaration. Minimal reproducer:
  `(extern "exit" ((code i32)) noreturn) (defn f ((x i64)) i64 (let (a b)
  (tuple x 2) (iadd a b))) (defn main () i32 0)` -> exit 139 without malloc
  extern; compiles with `(extern "malloc" ((size i64)) ptr)`. Owner:
  compiler/tuple lowering tier; m3 libraries avoid tuple and make no compiler
  edit.
