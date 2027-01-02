# Consolidated tests

Run `bash tests/check.sh` from the repository root. The entrypoint builds the
current compiler and runs these sections:

- `tests/structural.py`: layout, layout-policy and evidence schemas, the
  seven-column tier ledger, root benchmark summary, CI, license, documentation
  checks, and generated benchmark-table validation. The workload schema arms
  cover source identity, timed trials, parent-versus-child tables, the clang
  Conditions rows and At-a-glance/Results/Timed-trials/Peak-RSS clang columns
  and rows, the `## Recognizer fires` table header, workload rows, and
  nonnegative integer counts, the parent-mode `## Binary sizes` table with
  integer executable-byte values and child-minus-parent delta arithmetic
  (malformed values, malformed deltas, and missing rows fail), and the bounded
  safe-peer area: `Safe peer
  conditions` (collections root and tree sha256, safe Talma include roots, safe
  Rust flags, seven/eight-way safe output equality, profile contract), `Safe
  source identity` (10 safe Talma/Rust rows and 5 shared raw C rows with paths
  and hashes), `Safe at a glance`, `Safe results per workload`, `Safe timed
  trials` (nine-trial recomputation for `talma-safe` and `rust-safe`), `Safe
  peak RSS`, and `Safe recognizer fires`. Schema fire-on-fault arms reject a
  missing safe condition, missing or duplicate safe source rows, malformed safe
  ratio/trial/recognizer rows, malformed or missing binary-size rows/deltas, and `met` outcomes in either profile. `Goal outcomes` product outcomes, C-reference outcomes, medians, ratios, and safety-tax strings are recomputed mechanically from the recorded At-a-glance medians: the primary product status uses strict safe Talma vs safe Rust median ordering (`<` ahead, `>` behind), with `parity` allowed only when a `parity band` condition is declared in workload Conditions before measurement; the secondary C-reference rule compares gcc/clang/profile-Rust ratios at two-decimal precision, and raw T-W5 rejects `beat both` when its raw Talma/raw Rust ratio rounds to 1.00x; positive and fire-on-fault arms reject wrong safe comparator status, T-W5 `beat both`, `met`, and wrong ratios, with no prose-token checks. `## Parent-versus-child` delta and relative arithmetic is checked mechanically. The maintenance schema arms cover marked sections,
  Conditions rows, Callgrind and sift tables, arithmetic, hashes, and
  regression-state consistency; maintenance output-parity accepts the historical
  five-way string and the clang-inclusive five/six-way strings.
- `tests/parent.py`: immediate-parent materialization through the ledger
  parent commit or `tier/<parent>` tag, compiler and runtime change classes,
  global changed-source ledger checks, fixed point, assertion-mutation probes,
  and bounded benchmark-path fault arms. Compiler records require the
  deterministic Callgrind `Ir` engine gate on the seven rows of `## Engine
  instruction counts` (controlled-input self-compile and the six fixed scaling
  fixtures), the `engine gate instrument` and `engine allowance (percent)`
  Conditions rows, exact integer `delta * 1000 <= parent` (+0.10%) allowance,
  relative arithmetic, and parent/child output hash equality, with
  controlled-input self-compile output equal to the child seed sha256. Wall
  medians and own-source cost fields (peak RSS, source bytes, CLIF bytes, and
  compiler `.text` bytes) are recorded as cost without child-versus-parent
  ordering assertions. Runtime records validate parent/child seeds, stdlib
  trees, workload sources, nine-trial statistics, output hashes, and
  changed-workload ordering. Output parity covers the fixed probe and all five
  workloads at all three sizes with Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust
  peers. Workload records require Conditions `clang`, `host loadavg`, `cpu
  frequency`, `collections root`, and `collections tree sha256`, the
  `## Recognizer fires` table header with one row per workload and nonnegative
  integer counts, timed-trial rows for `talma`, `talma-parent`, `c0`, `c2`,
  `clang`, and `rust` at every workload and size, and the safe-peer conditions,
  source identity hashes, at-a-glance/results/trials/RSS/recognizer tables.
  The workload record also contains the ten-row `## Workload Callgrind preflight`
  table (five workloads x raw/safe at the smallest sizes) with two-run Ir
  identity, byte-equal output hashes, normalized pathname, commands, caps, and
  instrument limits; it is recorded evidence, not a timing gate.
  `runtime_source_map` includes stdlib and collections `.talma` sources plus
  workload `.talma`/`.c`/`.rs` sources, so a collections-only change has
  `runtime_changed=True` and `compiler_changed=False`. `changed_source_set`
  detects `collections/lib/**/*.talma` changes, and `ledger_changed_files`
  accepts `collections/lib/[A-Za-z0-9_./-]+\.talma`; positive and
  fire-on-fault scratch arms accept a listed collections change and reject an
  omitted, unchanged, missing, or non-`.talma` collections path. The safe-peers
  tier has `runtime_changed=True`, `compiler_changed=False`;
  `validate_ledger_changes` requires the exact 10 new safe paths in `TIERS.md`.
  Workload validation also requires the parent-mode `## Binary sizes` table with
  one row per workload, nonnegative integer executable-byte values, and delta
  consistency; the synthetic workload template includes it.
  A runner-only scratch change (identical compiler source/seed and source maps
  but a changed `benchmarks/workloads/run.sh`) validates the fresh workload
  record and skips the compiler-engine benchmark; its fault arm rejects a
  malformed clang workload record. Workload fault arms reject a missing clang
  condition, a missing clang trial row, a malformed recognizer row, and
  malformed or missing safe-peer conditions/source rows/trial rows/ratios plus
  the parent-gate malformed safe record arm. Synthetic workload templates and
  scratch fixtures include the safe sources and collections roots so schema
  arms remain valid. The
  static-bytes arms check `json_filter` specialization marker counts (parent
  0/0, child 7/7 when the parent predates static-bytes; parent/child CLIF is
  byte-identical with 7/7 markers when the parent already has static-bytes),
  shape markers for the other four workloads, and
  `check_static_bytes_fixtures` for specialized, fallback, external-link,
  lambda, and trap fixtures under `tests/fixtures/tw3/`.
  The parent/child workload CLIF transition helper splits CLIF into the
  preamble and ordered function blocks, requires identical preamble and
  function names, requires exactly one `appNum` per side, requires every
  non-`appNum` block to be byte-identical, and rejects any difference outside
  `appNum` or an unfused child. It accepts a generic helper-call parent against
  a fused child, an equal fused pair, or (for the `h2-digit-onepass` parent
  transition) a fused old parent against a new fused child with a structural
  positive check for the bounded one-pass form: `iconst.i64 99999999`,
  `icmp ule`, digit division lanes, fallback swap lanes, at least nine
  return-leaf store blocks, and a backwards immediate-offset store. For
  `json_filter` a bounded parser-confined transition allows differences only in
  `jExpect`, `jRec`, `jArrayGo`, `main`, and (when the `appNum` transition
  holds) `appNum`, with the same markers and structural checks. It applies to
  all five workloads in addition to the vector, raw directory, and
  static-bytes marker checks, with positive and fire-on-fault arms for
  disallowed-function differences, a preamble change, non-`appNum`
  differences, an unfused child, a missing one-pass bound guard, a child
  `appNum` that calls helpers, and for the `h2-num-inline` transition a
  missing inline range-check accumulator loop or a remaining `jNumGo` helper
  call in `jRec`.
  A ledger outcome beginning with `maintenance;` selects the maintenance
  record validator while retaining ledger, fixed-point, and parity checks.
  Performance outcomes without that prefix retain the deterministic Callgrind
  `Ir` engine gate, recorded wall and own-source cost validation, and workload
  strict ordering even when a maintenance section exists. For `literal_search`
  the parent/child CLIF check requires both sides to carry the canonical vector
  fill ops (`store.i8x16` 2, `vconst.i8x16` 3, `splat.i8x16` 1, `iadd.i8x16` 4)
  and the canonical `C=37` lane constants, and accepts a parent/child
  difference only when the `appNum` transition rules hold; equal parent/child
  CLIF is accepted only for the compatibility arm when both carry those ops
  and lanes. Fire-on-fault arms reject missing or wrong vector CLIF
  expectations, unexpected parent vector ops, non-`appNum` differences, and an
  unfused child.
- `tests/legacy.py`: retained V1–V14, U1–U13, and s3-model positive and
  fire-on-fault arms. View fixtures are under `tests/fixtures/legacy/view/`;
  UTF-8/JSON fixtures and the JSON library are under
  `tests/fixtures/legacy/string/` and `tests/fixtures/legacy/`.
- `tests/behavior.py`: current fixtures, module fixtures, multi-compile,
  driver failures, benchmark check mode with selected child/parent assembler
  path checks, bounded Callgrind fixture-total and two-run-equality positive
  assertions (including the split-assembler `--parent-seed` path), instrument
  fire-on-fault arms for malformed `callgrind_annotate` and failing `valgrind`,
  workload parity with a selected assembler path, and parent/child workload
  compilation with separate stdlib roots. The workload arms cover both
  profiles: default `--check` asserts the raw `talma/c0/c2/clang/rust` label and
  the safe `talma-safe/rust-safe/talma/c0/c2/clang/rust` label; `--profile raw`
  preserves raw-only output. Missing `clang` on `PATH` fails closed with
  `missing clang`, a broken `clang` stub fails with `clang -O2 failed`, and a
  scratch C source that differs only under `#ifdef __clang__` fails before
  timing with an output mismatch naming `clang`. Safe fire-on-fault arms reject
  a missing safe Talma source, a missing safe Rust source, a scratch safe Rust
  source whose output diverges (fails before timing), an `unsafe` block injected
  into scratch safe Rust (rejected by `#![forbid(unsafe_code)]`), and a
  malformed safe record rejected by the parent gate. The parent/child check
  asserts the six-way raw `talma/talma-parent/c0/c2/clang/rust` label for its
  raw-profile old-API arm. The old-API arms use parent-only and child-only
  symbols and reject cross-root compilation, output mismatches, and missing
  parent inputs.
- `tests/restored.py`: restored behavioural suites from the pre-cleanup tier
  fixtures: `s1` and `s4` (strings base and formatting), `m2`-`m8` (stdlib
  args, bytes/path, io/sys, env, stat, dir, build driver), `c1`-`c7`
  (collections, map/set, CHAMP/AVL, fallible), `borrow-rc` (borrow-style
  `bufPutByte`/`arrPut` API behavior and exit-136 traps, weakened-guard and
  success-return mutation arms, CLIF direct-call target counts proving zero
  `talmaIncRc`/`talmaRcGuard` calls in non-escaping calling functions with an
  alias-returning `bufSetByte`/`arrSet` negative control, escaping and
  returned-handle `malloc == free`/`live == 0` interposer and Valgrind
  `--leak-check=full` zero-error/no-definite-leak arms, constant allocation
  counts across 1 and 64 mutator-loop iterations, and `bufFree`/`arrFree`
  free-removal and double-free fire-on-fault arms; fixtures under
  `tests/fixtures/borrow-rc/`; 14 positive and 8 fire-on-fault arms; `escape_alias.talma`
  records the pre-existing alias-returning ownership limitation as open debt
  `F088`, where the identity-drop idiom is required for the original handle
  under current compiler ownership), `checked-bulk` (overflow-safe checked
  `bufSetRangeFrom`/`bufRangeEq` behavior with start/middle/end copy canaries,
  zero-length empty-buffer and full-length cases, same-buffer non-overlap,
  repeat-compile CLIF identity for the positive fixture and safe `json_filter`,
  25 exit-136 trap fixtures covering negative, upper, length/overflow/out-of-bounds,
  zero-length-offset, and overlap cases, emitted-CLIF guard-before-bulk block-graph
  checks and object relocation checks, guard-category and return mutation arms,
  CLIF RC direct-call counts with an alias-returning negative control, and
  interposer/Valgrind arms; fixtures under `tests/fixtures/checked-bulk/`; 36
  positive and 14 fire-on-fault arms), `views-bulk` (`viewBoundaryAt`/
  `viewBoundaryScan`/`viewBoundarySlice` valid scalar boundaries, empty ranges,
  multi-byte scalars, noncharacters, continuation interior, truncated tail,
  invalid UTF-8, 13 exit-136/exit-137 trap fixtures, nested views, owner
  lifetime, no-per-scalar-allocation interposer counts, heap-interposer balance,
  and Valgrind cleanliness; checked `bufFindByte` scan plus `bufSetRangeFrom`/
  `bufRangeEq` positive copy/compare/end-boundary cases, 10 exit-136 scan trap
  fixtures, emitted-CLIF guard-before-bulk block-graph check, object relocation
  checks, reorder and guard-removal mutants; numeric `numParseI64`/
  `numParseI64Trap`/`numFormatI64` positive/negative/min/max/zero/invalid/
  overflow/trailing/width/round-trip cases, 6 Result-parse range traps and 7
  trap-contract traps and 8 format capacity/range traps, and behavioral
  fire-on-fault mutants that compile, assemble, link, run, and fail on observed
  behavior; fixtures under `tests/fixtures/views-bulk/`; 61 positive and 15
  fire-on-fault arms), `o1`-`o6`
  (OS/platform boundary), `r2`-`r4` (numeric comparator, owned storage, failure
  channel), `tw3` (byte-list high-byte data rejection, non-ASCII string
  literal acceptance, ASCII byte-list handling, wildcard conservative
  fallback, weakened-mutant fault, and specialization marker checks), and
  `tvec` (generalized canonical vector fill for literal `C`/`K`: canonical
  `C=37,K=11` and non-canonical `C=5,K=7`, `C=13,K=300` CLIF and output
  checks at edge sizes, tail/guard/nonzero-entry/unaligned/canary cases,
  scalar K44 and T22 fallback CLIF checks, fire-on-fault compiler mutants for
  guard, lane, step, tail, offset, ineligible-shape, and non-low-byte consumer
  enforcement, heap interposer balance, and Valgrind cleanliness; 7 positive
  and 7 fault arms), `range-check` (target-gated range-check lowering on
  matching and fallback fixtures), and `h2-digit-fuse` (appNum decimal-format
  fusion: edge values including `256000000` and INT64 bounds with a 64-byte
  `0x5A` canary, fallback fixture with non-matching `digGo`, ten `tw3`
  provenance fixtures, null and page-end trap probes, fixed-probe CLIF and
  output parity, five-workload CLIF `appNum`-only differences and output parity
  at all three sizes, Valgrind arms for `json_filter` 100000, edge, and
  fallback, identical parent/child `layout` `talmaStrCopy` definite-lost leak
  status, and compiler fire-on-fault mutations for the `i == at` guard,
  fallback validation bypass, and digit lane; fixtures under
  `tests/fixtures/h2-digit-fuse/`), and `h2-wordlit-length`
  (shape-based length-guarded static-literal compare: guard-page probes at
  offsets 0, 1, 4, and every 2/4/8-byte chunk boundary with page-edge mismatch,
  sufficient-bound complete matches, and insufficient-bound byte fallback;
  short/canary buffers with embedded NUL, escape, and malformed prefixes and
  canary checks; positive word-width CLIF checks for arbitrary helper names
  with 8/4/2-byte and tail/byte fallback literal lengths and exact
  little-endian word constants; byte-loop unguarded-`jExpect`, different-shape,
  and non-unique-literal generic fallbacks; ten `tw3` provenance byte-loop CLIF
  equality arms; fixed-probe CLIF and output parity; five-workload parent/child
  CLIF and five-way output parity at all three sizes; strict Valgrind memcheck
  on the word-width, fallback, guard-page, canary, and `json_filter` 100000
  arms; and compiler/source fire-on-fault mutations for guard removal,
  off-by-one bound, wrong word width, wrong literal constant, wrong match
  result, and source-side off-by-one; fixtures under
  `tests/fixtures/h2-wordlit-length/`), and `h2-digit-onepass` (bounded one-pass
  backwards `appNum` decimal form for `0 <= n <= 99999999`, with the existing
  fused two-pass path as fallback for negatives and 9..19-digit values:
  edge/canary fixture covering 0, single digits, 8/9-digit boundaries
  `99999999`/`100000000`/`199999999`/`256000000`, 10/16/17/18/19-digit values,
  negatives, `INT64_MIN`, `INT64_MAX`, and multiple `at` offsets with 0x5A
  canary checks; guard-page fixture with a `PROT_NONE` second page where
  in-bounds writes end exactly at the page boundary without fault; null and
  page-end trap probes matching parent exit status; non-matching-callee
  fallback CLIF byte-identical to parent; shape-based positive fixture with
  arbitrary function names proving the new form fires; ten `tw3` provenance
  fixtures and fixed probe with byte-identical CLIF; five-workload parent/child
  CLIF differences confined to `appNum` with five-way output parity at all
  three sizes; strict Valgrind memcheck on edge, fallback, and `json_filter`
  100000 arms; identical parent/child `layout` `talmaStrCopy` definite-lost
  status; and compiler fire-on-fault mutations for wrong digit width,
  missing negative guard, wrong store offset, wrong single-digit exit length,
  and wrong zero digit; fixtures under `tests/fixtures/h2-digit-onepass/`), and
  `h2-num-inline` (K49n call-site specialization of a shape-recognized
  four-parameter tail-recursive decimal digit accumulator helper at literal
  zero accumulator/count call sites: arbitrary helper and data names with one
  inline loop in the caller and the helper definition unchanged, nonzero
  argument call fallback, different-shape fallback, missing caller data-ref
  fallback, byte-equal parent/child output, memcheck, and compiler
  fire-on-fault mutations for digit offset, multiplier, range shape, and
  data-ref eligibility; fixtures under `tests/fixtures/h2-num-inline/`), and
  `lookup-index` (sorted function-table name index: positive fixture with
  shared prefixes, equal lengths with last-byte differences, one-character and
  long names, forward references, an extern call, data-symbol uses, and a
  lifted lambda added after pass 1; parent/child CLIF and stdout parity with
  exact expected output; compiled-binary Valgrind and bounded compiler
  memcheck; empty-name extern parent/child CLIF parity and runtime output
  parity after dropping only the unassemblable empty `;@externfunc` directive
  in scratch copies; duplicate defn/extern/empty-extern stdin rejection parity;
  and three fire-on-fault compiler mutants for inverted comparator order,
  binary-search bound/equality, and empty-name/duplicate handling; fixtures
  under `tests/fixtures/lookup-index/`), and `ns-lookup-index` (loader module
  namespace sorted-name index: positive multi-module fixture with more than 16
  local namespace entries in the root, shared prefixes, equal-length names with
  last-byte differences, one-character and long names, locals collected before
  imports and exports, and imported defns, bytes, data types, variants,
  constructors, tag and accessor helpers; exact expected stdout, parent/child
  CLIF and stdout parity, compiled-binary Valgrind and bounded compiler
  memcheck; kind-precedence fixture with the same-name type/variant
  `(data Foo (Foo (x i64)))` exercising kind-2 type selection, non-type variant
  selection, and export fallback with parent/child CLIF and output parity;
  file-mode duplicate local name, duplicate export name, and import name
  collision rejection with identical parent/child rc and stderr and no stdout;
  and five fire-on-fault compiler mutants for comparator order, lower-bound
  off-by-one, inverted kind predicate, wrong fallback, and skipped namespace
  insertion index synchronization; fixtures under
  `tests/fixtures/ns-lookup-index/`), and `f080` (F080 lambda-call segfault:
  exact 78-byte capture reproducer compile-only fixture with deterministic CLIF;
  runnable capture-plus-FnType indirect-call fixture expected stdout `ok` and
  exit 0; runnable let-bound direct-call lambda fixture expected exit 11;
  non-capturing control with parent/child CLIF and stdout parity; compiled
  binaries Valgrind clean and child compiler memcheck `--leak-check=no`;
  parent `tier/safe-peers` peel `8fe70f6a7da46f08010afba1148bdcfb3197f061`,
  parent seed 1,752,724 bytes sha256
  `ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f`, and
  parent exit 139/SIGSEGV arms on the capture and let-bound direct-call
  reproducers; scratch compiler mutants reverting let-site and capture `feenv`
  bindings rejected by compile failure with `unresolved indirect-call
  signature`; fixtures under `tests/fixtures/f080/`).
  Fixtures
  live under `tests/fixtures/<suite>/`; the platform
  fixtures shared with the platform gate remain under
  `tests/fixtures/platform/`. Each suite keeps positive fixture expectations,
  trap and negative-diagnostic arms, a fire-on-fault arm, and the cheap
  heap-interposer or Valgrind arms checked by the old suite (including the m7
  readdir-error interposer and the o6 host-probe fault). Omitted pre-cleanup
  interposer arms: the M4c write-mode interposer modes, the M4d fd open/close
  interposer, and the O1/O2/O3 fd/dir interposer arms; their sources remain at
  tag `pre-cleanup`.
- `tests/fixtures/f080/` F080 fixtures and commands: `capture78.talma` is 78
  bytes sha256 `52e159c15ede1432bde48df3c7b8bec6f00612827a7812b2d017543b493a3514`
  (compile-only, child compile deterministically, parent exit 139);
  `capture_indirect.talma` is 427 bytes sha256
  `e9ee656fa5a505913008992c96b785f1c53dab1a83dba831cebfb3443aeec359`
  (stdout `ok\n`, exit 0); `letcall_direct.talma` is 108 bytes sha256
  `1772a28e1a8574e1107850414ddc26e3f0890dd3adac486f026c11caab872e55`
  (empty stdout, exit 11); `control_indirect.talma` is 396 bytes sha256
  `5111ecbb2ae01517293ddb88400bc502fbc7b8c2309adcfe5ea5e59438135c72`
  (stdout `f080 control ok\n`, exit 0, parent/child CLIF parity). Compile with
  `<compiler> -I current/lib tests/fixtures/f080/<fixture>.talma`; run the suite
  through `bash tests/check.sh` or `python3 tests/restored.py`. The `f080` suite
  requires Valgrind and records 8 positive and 5 fire-on-fault arms.
- `tests/fixtures/compiler-lifetime/` compiler-lifetime suite: lexer/parser positive fixture output and parent/child CLIF byte equality (comments, spaces, tabs, CR, LF, negative/decimal/hex integers, dashed identifiers, string escapes, nested lists, and byte lists); parent/child error diagnostic exit status and text parity including line and column; fixed-probe parent/child heap-interposer counts with output hash equality (parent 26,888 live blocks / 838,864 live requested bytes to current child 8,722 / 312,704; the current child includes the later `compiler-lifetime-emit` code-writer subset, `compiler-lifetime-emit-pairs` returned-pair subset, `compiler-lifetime-raw-scratch` raw-scratch subset, `compiler-lifetime-loader-pairs` loader environment pair subset, `compiler-lifetime-emit-structures` emit phase-local structure subset, and `compiler-lifetime-elab-structures` elaboration scope chain subset, and `compiler-lifetime-rc-scratch` RC phase-local scratch tuple subset); multi-compile driver one-versus-two-cycle direct-compile output parity with per-cycle live growth 8,721 blocks / 312,672 bytes (parent 26,887 / 838,832); Valgrind `--leak-check=no --error-exitcode=99` zero-error arms for child fixed probe and child driver two cycles; and six fire-on-fault arms for removed lexer state free, removed parser cursor free, `lsAdvance` reallocation regression, duplicated state free, state cell freed before `tokenizeGo`, and wrong decimal lexer value. Instrument limits: the interposer sees libc `malloc`/`free` requested bytes and live blocks only, cannot attribute sites or see non-libc storage, and counts include process startup; Valgrind `--leak-check=no` sees executed-path invalid access only, not leaks or timing, and `--leak-check=full` summaries in `docs/PROFILE_COMPILER_LIFETIME.md` count remaining candidates 2 through 7 and do not assert whole-compiler leak cleanliness. The suite records 6 positive and 6 fire-on-fault arms.
- `tests/fixtures/emit-lifetime/` emit-lifetime suite: positive emitter fixture `emit_positive.talma` (parameters, locals, blocks, branches/select, self-tail loop, calls, tuple fields, data directives, and externs) parent/child CLIF byte equality and expected stdout `emit lifetime ok\n` exit 0; error fixture `emit_error.talma` parent/child exit status and diagnostic text parity; fixed-probe heap-interposer parent/child counts with output hash `3093e6d8...` (parent 19,440 live blocks / 598,616 live requested bytes to child 8,722 / 312,704; total reduction 10,718 / 285,912 = cw thread tuple subset 6,560 / 209,920 plus collapsed returned-pair subset 1,693 / 27,088 plus raw-scratch subset 2,091 / 39,216 plus loader-pair subset 52 / 832 plus emit-structure subset 247 / 7,056 plus elab-scope subset 75 / 1,800); multi-compile parent driver built from parent-tier driver source (4,043 bytes sha256 `187a1698f1c5a6dbafbba40a808dcd573f9be4e4d3f97f1d4b097b3f8fe7862d`, CLIF 2,534,705 bytes sha256 `73e10142d5b2a1ff365a395176268d5234d5c3c1074b5374e1b3294e83d89c32`) with parent compiler/lib and child driver from updated driver source (4,129 bytes sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046`, CLIF 2,518,112 bytes sha256 `b9efa23f14f71a938180e792c53028d9ea05ce933dfef5c6cfbb766517cec4c7`) with child compiler/lib, one-versus-two-cycle direct-compile output parity and per-cycle live growth parent 19,439 blocks / 598,584 bytes to child 8,721 / 312,672 (strictly below parent); Valgrind `--leak-check=no --error-exitcode=99` zero-error arms for child fixed probe and child driver two cycles; and five fire-on-fault arms for removed root `cwRelease` leak (child fixed-probe live +1 block / +32 bytes to 8,723 / 312,736), `cwWithBuf` fresh-cell reallocation regression (+6,025 blocks / +192,800 bytes to 14,747 / 505,504), duplicated `cwRelease` free rejected by Valgrind `Invalid free`, `cwWithBuf` freed-before-write rejected by Valgrind `Invalid read/write`, and wrong `cwFreshV` counter stride that compiles, assembles, links, runs the fixture, and emits differing CLIF. Instrument limits: the interposer sees libc `malloc`/`free` requested bytes and live blocks only, cannot attribute sites or see non-libc storage, and counts include process startup; Valgrind `--leak-check=no` sees executed-path invalid access only, not leaks or timing, and `--leak-check=full --show-leak-kinds=all` summaries in `docs/PROFILE_COMPILER_LIFETIME.md` count remaining candidates 2b through 7 and trap-path exits and do not assert whole-compiler leak cleanliness. The suite records 6 positive and 5 fire-on-fault arms; full gate counts with the seven compiler-lifetime suites are 966 positive / 627 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 776/240, strings-model 6/3).
- `tests/fixtures/emit-lifetime/` emit-pair-lifetime suite: positive emitter fixture `emit_pair_positive.talma` (closures/captures, indirect calls, switch, self-tail loop, tuples, branches/select, data directives, and externs) parent/child CLIF byte equality and expected stdout `emit pair ok\n` exit 0; `emit_error.talma` parent/child error diagnostic parity; fixed-probe heap-interposer parent/child counts with output hash `3093e6d8...` (parent 12,880 live blocks / 388,696 live requested bytes to child 8,722 / 312,704, exact parent-child reduction 4,158 / 75,992 = pair subset 1,693 / 27,088 plus raw-scratch 2,091 / 39,216 plus loader-pair 52 / 832 plus emit-structure 247 / 7,056 plus elab-scope 75 / 1,800, malloc-free == live, zero invalid/double free, child strictly below parent); multi-compile parent driver built from parent-tier driver source (4,129 bytes sha256 `6501b294...`, CLIF 2,534,185 bytes sha256 `8f99cca4...`) with parent compiler/lib and child driver from current driver source (4,129 bytes sha256 `6501b294...`, CLIF 2,518,112 bytes sha256 `b9efa23f...`) with child compiler/lib, one-versus-two-cycle direct-compile output parity and per-cycle live growth parent 12,879 blocks / 388,664 bytes to child 8,721 / 312,672; Valgrind `--leak-check=no --error-exitcode=99` zero-error arms for child fixed probe and child driver two cycles; and five fire-on-fault arms for `cwFreshV` dead-pair leak (child fixed-probe live +422 blocks / +6,752 bytes to 9,144 / 319,456), `collectRefs` dead-pair leaf-return leak (+248 blocks / +3,968 bytes to 8,970 / 316,672), preserved `cwRelease` duplicated free rejected by Valgrind `Invalid free`, preserved `cwWithBuf` freed-before-write rejected by Valgrind `Invalid read/write`, and wrong `cwFreshV` counter stride that compiles, assembles, links, runs the fixture, and emits differing CLIF. Instrument limits: the interposer sees libc `malloc`/`free` requested bytes and live blocks only, cannot attribute sites or see non-libc storage, and counts include process startup; Valgrind `--leak-check=no` sees executed-path invalid access only, not leaks or timing, and `--leak-check=full --show-leak-kinds=all` summaries in `docs/PROFILE_COMPILER_LIFETIME.md` count remaining follow-up classes and trap-path exits and do not assert whole-compiler leak cleanliness. The suite records 6 positive and 5 fire-on-fault arms; the bounded suite measured 4.8 s isolated local.
- `tests/fixtures/raw-scratch/` raw-scratch-lifetime suite: positive fixture `positive.talma` (two distinct string literals, nested list forms, match arms plus default, switch cases plus default, mixed string/heap/scalar calls, tuples, address-of, lambda, nested lambda capture, eligible leaf helper call, self tail call) parent/child CLIF byte equality and expected stdout `raw-scratch ok\n` exit 0; `no_leaf.talma` parent/child CLIF byte equality and stdout `no leaf ok\n` exit 0; no-leaf interposer counts parent 3,010 malloc / 98 free / 2,912 live / 184,304 requested / 84,984 freed / 99,320 live requested / 176,856 peak to child 2,574 / 232 / 2,342 / 178,696 / 92,216 / 86,480 / 164,728 (free count includes the 2,064-byte leaf-table block, 6 pair cells, 2 registry cells, and the stage 2 emit structure cells, malloc - free == live, zero invalid/double free); error diagnostic parity with parent and child for `ill_formed_utf8.talma` (`ill-formed UTF-8`), `missing_default.talma` (`missing default`), `bad_extern.talma` (`malformed extern form`), and `dup_defn.talma` (`duplicate local name`); interposer copy `interposer.c` sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`; fixed-probe parent 11,187 live blocks / 361,608 live requested bytes to child 8,722 / 312,704 (reduction 2,465 / 48,904 = four admitted mechanisms prelude 849/14,000, rc 1,205/20,504, elab 35/560, unroll 1/4,112 plus measured 1/40 Program container drop plus loader-pair 52/832 plus emit-structure 247/7,056 plus elab-scope 75/1,800; output hash `3093e6d8...`, zero invalid/double free); multi-compile N=6 parent driver source/CLIF bytes 2,506,221 sha256 `950c2416...` and child 2,518,112 sha256 `b9efa23f...` with per-cycle growth parent 11,186 / 361,576 to child 8,721 / 312,672, every cycle output equal to direct compile; Valgrind `--leak-check=no --error-exitcode=99` zero-error arms for child fixed probe and child driver two cycles; Valgrind `--leak-check=full --show-leak-kinds=all` summaries for child fixed probe and child driver two cycles (remaining follow-up retention and trap exits; no whole-compiler leak claim; parent fixed probe definitely+indirect 97,288/4,767 + 264,320/6,420 to child 63,536/2,937 + 249,168/5,785, child driver two cycles 190,512/8,808 + 747,504/17,355); and thirteen fire-on-fault arms: prelude state-cell removed free (child probe live 8,723 / 312,736), duplicated free (`Invalid free`), freed-before-output/flag read (`Invalid read/write`), wrong literal counter stride that compiles/assembles/links/runs the positive fixture with differing CLIF, rc scratch-cell removed free (8,723 / 312,720), duplicated free (`Invalid free`), stale output-slot read compiles/assembles/links/runs positive fixture with differing CLIF, unroll leaf-table removed free (8,723 / 316,816), duplicated free (`Invalid free`), free-before-`inlineDefns` (`Invalid read/write`), isolated empty-path leaf-table removed free on `no_leaf.talma` under forced-empty predicate (unmodified `no_leaf.talma` takes the non-empty path because injected rc prelude supplies eligible leaf defn `talmaRcDebug`; delta +1 block / +2,064 bytes to 2,313 / 87,008 against forced-empty control 2,312 / 84,944), duplicated empty-path free on no_leaf.talma (`Invalid free`), and elab dropped-case mutant that compiles/assembles/links/runs and fails fixture expectation/CLIF parity. Instrument limits: the interposer sees libc `malloc`/`free` requested bytes and live blocks only, cannot attribute call stacks or see non-libc storage, and counts include process startup; Valgrind `--leak-check=no` sees executed-path invalid access only, not leaks or timing; full-leak summaries include remaining retained follow-up classes and trap exits and do not assert whole-compiler leak cleanliness. The suite records 9 positive and 13 fire-on-fault arms and measured 10.26 s isolated local; restored totals with the seven compiler-lifetime suites are 776 positive / 240 fault arms (full gate counts: structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 776/240, strings-model 6/3 = 966 positive / 627 fault arms).
- `tests/fixtures/loader-pair/` loader-pair-lifetime suite: positive fixture `positive.talma` (let bindings with single and tuple binders, function parameters, `fn-rec`, match/switch binders, and generic data type parameter) parent/child CLIF byte equality and expected stdout `loader pair ok\n` exit 0; interposer positive counts parent 7,313 live blocks / 245,384 live requested bytes to child 6,981 / 236,800 (reduction 332 blocks / 8,584 bytes = 27 pair cells / 432 bytes plus 240 stage 2 emit cells / 6,592 bytes plus 54 elab-scope cells / 1,296 bytes plus 11 rc-scratch cells / 264 bytes; child malloc 7,620 free 639 live 6,981 requested 365,560 freed 128,760 live requested 236,800 peak 326,456; zero invalid/double free); error fixture `error.talma` parent/child exit 1 and `duplicate local name` diagnostic parity with no CLIF output; ledger/seed/source provenance (current seed 2,517,853 bytes sha256 `0c27e679...`, loader-pair ledger row seed 2,504,144 bytes sha256 `92be3920...`, parent `compiler-lifetime-raw-scratch` seed 2,501,041 bytes sha256 `fa89062b...`, loader source sha256 `6a0817f6...`, compiler root and driver source hashes); parent and child self-compile on the same current child source both emit the current seed byte-for-byte; fixed-probe interposer parent 9,096 / 322,392 to child 8,722 / 312,704 (reduction 374 / 9,688 exact = 52 loader pair cells / 832 bytes plus 247 stage 2 cells / 7,056 bytes plus 75 elab-scope cells / 1,800 bytes; stage 2 registry requested delta +4,904 plus stage 3a scope registry +1,944 = 5 mallocs (24 + 128 + 256 + 512 + 1,024); child malloc 9,498, free 776, live 8,722, requested 485,864, freed 173,160, live requested 312,704, peak 427,912; output hash `3093e6d8...`); multi-compile N=6 parent driver CLIF 2,501,300 bytes sha256 `0625d021...` and child driver CLIF 2,518,112 bytes sha256 `b9efa23f...` with per-cycle growth parent 9,095 / 322,360 to child 8,721 / 312,672 and every cycle output equal to direct compile; Valgrind `--leak-check=no --error-exitcode=99` zero-error arms for child fixed probe and child driver two cycles; Valgrind `--leak-check=full --show-leak-kinds=all` summaries for parent raw-scratch probe and child fixed probe and child driver two cycles (parent definite+indirect 322,392/9,096 to child 312,704/8,722, reduction 9,688 bytes / 374 blocks matching measured live delta; child driver two cycles 938,016/26,163; remaining follow-up retention and trap exits retained; no whole-compiler leak claim); and four fire-on-fault arms: removed pair free leaks 52 cells / 832 bytes to 8,774 / 313,536, duplicated registry pair free yields interposer double_free 52, live 8,722 / 312,704, and Valgrind `Invalid free`, pair freed immediately after registration yields Valgrind `Invalid read`/`Invalid write`, and registry freed before module rewrite yields Valgrind `Invalid read`/`Invalid write`, with every behavioral mutant compiling, assembling, linking, and running. Instrument limits: the interposer sees libc `malloc`/`free` requested bytes and live blocks only, cannot attribute call stacks or see non-libc storage, and counts include process startup; Valgrind `--leak-check=no` sees executed-path invalid access only, not leaks or timing; full-leak summaries include remaining retained follow-up classes and trap exits and do not assert whole-compiler leak cleanliness. The suite records 10 positive and 4 fire-on-fault arms and measured 6.17 s isolated local.
- `tests/fixtures/emit-structure/` emit-structure-lifetime suite: positive fixture `positive.talma` (nameref tuples, env/ctx extension and shadowing, self-tail loop conversion, transient arg/loop/tuple arrays, closure capture, FnType indirect call and let-bound callable alias tiny lookup pairs, `jNumGo` range-check structural analysis tuples, data directive, address-of, and externs) parent/child CLIF byte equality and expected stdout `emit structure ok\n` exit 0; error fixture `error.talma` parent/child exit 1 and `duplicate local name` diagnostic parity; ledger/seed/source/public-export provenance (current seed 2,517,853 bytes sha256 `0c27e679...`, parent `compiler-lifetime-loader-pairs` seed 2,504,144 bytes sha256 `92be3920...`, parent tag peel `85ff5aa...`, child emit source sha256 `f31d8422...` 279,264 bytes, unchanged compiler root, loader, and driver hashes); parent/child self-compile on the same child source both emit the seed byte-for-byte; positive interposer parent 6,122 live blocks / 222,776 live requested bytes to child 5,839 / 215,016 (283 blocks / 7,760 bytes removed = 219 stage 2 blocks / 6,224 bytes plus 62 elab-scope cells / 1,488 bytes plus 2 rc-scratch cells / 48 bytes; stage 2 requested delta +5,176, stage 3a scope registry +920, and stage 3b rc registry +152; child malloc 6,449, free 610, requested 346,832, freed 131,816, peak 304,696; zero invalid/double free); positive `nm -n` parent attribution records 18 exercised emit classes totaling 219 blocks / 6,224 bytes (`eenvExtend` 72/2,304, `emitCtx` 24/2,304, `nameref` 30/480, `emitFunction` 42/416, `emitCallArgs` 30/312, `feenvExtend` 2/80, `rangeCmpInfo` 2/64, `emitValueList` 3/56, `allocLoopVids` 2/40, `emitSelfJumpArgs` 2/40, `rangeCheckInfo` 1/32, `emitTuple` 3/24, `prependVidToList` 1/16, `feenvLookup` 1/16, `recoverIndirectCallSig` 1/16, `feenvNameSig` 1/16, `emitClosurePtr` 1/8, `emitCaptureValueList` 1/0) and child emit live zero; fixed-probe interposer parent 9,044 / 321,560 to child 8,722 / 312,704 (322 cells / 8,856 bytes = 247 stage 2 cells / 7,056 bytes plus 75 elab-scope cells / 1,800 bytes; stage 2 registry requested delta +4,904 plus stage 3a scope registry +1,944; child malloc 9,498, free 776, live 8,722, requested 485,864, freed 173,160, live requested 312,704, peak 427,912; output hash `3093e6d8...`; parent `nm -n` probe classes `emitCtx` 30/2,880, `eenvExtend` 78/2,496, `nameref` 37/592, `emitFunction` 58/544, `emitCallArgs` 42/496, `allocLoopVids` 1/24, `emitSelfJumpArgs` 1/24, child emit live zero); multi-compile N=6 parent driver CLIF 2,504,403 bytes sha256 `971b205d...` and child driver CLIF 2,518,112 bytes sha256 `b9efa23f...` with per-cycle growth parent 9,043 / 321,528 to child 8,721 / 312,672, every cycle output equal to direct compile, and rising live/peaks so T-C3 remains not met; Valgrind `--leak-check=no --error-exitcode=99` zero-error arms for child fixed probe and child driver two cycles; Valgrind `--leak-check=full --show-leak-kinds=all` summaries for parent and child fixed probe and child driver two cycles (parent definite+indirect 321,560/9,044 to child 312,704/8,722, reduction 8,856 bytes / 322 blocks matching measured live delta; child driver two cycles 938,016/26,163; remaining follow-up retention and trap exits retained; no whole-compiler leak claim); and four fire-on-fault arms: removed registry free leaks all 247 recorded stage 2 cells and 7,296 bytes (7,056 plus 30 * 8 bytes for the 13-field 104-byte `emitCtx` cell) to 8,969 / 320,000, duplicated registry free yields interposer `double_free` 247, live 8,722 / 312,704, and Valgrind `Invalid free`, freeing `emitTuple` `argBuf` before `cwWriteCallTail` yields Valgrind `Invalid read`, and releasing the owner registry before block0/body emit yields Valgrind `Invalid read`, with every behavioral mutant compiling, assembling, linking, and running. Instrument limits: the interposer sees libc `malloc`/`free` requested bytes and live blocks only, cannot attribute call stacks or see non-libc storage, and counts include process startup; Valgrind `--leak-check=no` sees executed-path invalid access only, not leaks or timing; full-leak summaries include remaining retained follow-up classes and trap exits and do not assert whole-compiler leak cleanliness. The suite records 11 positive and 4 fire-on-fault arms (including the structural-tuple-consumer regression arm compiling `h2-num-inline/num_accum_positive.talma` with zero live emit symbols and `vector_fill/vec_c13_k300.talma` with only recorded stage 6 graph-owned `k44AccStepTerm` 1/16 and `k44AppendArg` 1/32 live) and measured 6.36 s isolated local.
- `tests/fixtures/elab-scope/` elab-scope-lifetime suite: positive fixture `positive.talma` (function parameters, single and destructured let binders, lambda parameters, `fn-rec` self binding, match/pattern binders, and nested scopes with shadowing) parent/child CLIF byte equality and expected stdout `elab scope ok\n` exit 0; error fixture `error.talma` parent/child exit 1 and `unbound variable` diagnostic parity; ledger/seed/source/public-export provenance (current seed 2,517,853 bytes sha256 `0c27e679...`, parent `compiler-lifetime-emit-structures` seed 2,512,989 bytes sha256 `beccedf5...`, parent tag peel `68af2f86...`, child elab source sha256 `7de04217...` 52,635 bytes, unchanged compiler root, emit, loader, and driver hashes); parent/child self-compile on the same child source both emit the seed byte-for-byte; positive interposer parent 5,553 live blocks / 200,368 live requested bytes to child 5,485 / 198,736 (exact 68 cells / 1,632 bytes = 60 scope cells / 1,440 bytes plus 8 rc-scratch cells / 192 bytes; parent `nm -n` `scopeExtend` 60/1,440 and child 0; child malloc 6,093 free 608 requested 325,800 freed 127,064 live requested 198,736 peak 288,208; two runs per side identical; fixed-probe output hash `3093e6d8...`); fixed-probe parent 8,797 / 314,504 to child 8,722 / 312,704 (exact 75 scope cells / 1,800 bytes; parent `nm -n` `scopeExtend` 75/1,800 and child 0; child malloc 9,498 free 776 requested 485,864 freed 173,160 peak 427,912; two runs per side identical); same-child-source self-compile parent 1,331,858 / 50,189,496 with `scopeExtend` 13,810/331,440 to child 1,317,681 / 49,849,248 with child scope and rc-scratch 0 (exact live delta 14,177 / 340,248 = scope 13,810/331,440 plus rc-scratch 367/8,808; registry net zero; two runs per side identical); multi-compile N=6 parent driver CLIF 2,513,248 bytes sha256 `156585d5...` and child driver CLIF 2,518,112 bytes sha256 `b9efa23f...` with per-cycle growth parent 8,796 / 314,472 to child 8,721 / 312,672, every cycle output equals direct compile, rising live/peaks so T-C3 remains not met; Valgrind `--leak-check=no --error-exitcode=99` zero-error arms for child fixed probe and child driver two cycles; Valgrind `--leak-check=full --show-leak-kinds=all` summaries for parent and child fixed probe and child driver two cycles (parent definite+indirect 314,504/8,797 to child 312,704/8,722, reduction 1,800 bytes / 75 blocks matching measured live delta; child driver two cycles 938,016/26,163; remaining follow-up retention and trap exits retained; no whole-compiler leak claim); and four fire-on-fault arms: removed scope-cell free leaks all 75 probe scope cells / 1,800 bytes to 8,797 / 314,504 with registry net zero and parent `scopeExtend` 75/1,800, duplicated scope free yields interposer `double_free` 75 and Valgrind `Invalid free`, freeing each scope cell immediately after registration yields Valgrind `Invalid read/write`, and releasing the scope registry before body elaboration yields Valgrind `Invalid read/write`, with every behavioral mutant compiling, assembling, linking, and running. Instrument limits: the interposer sees libc `malloc`/`free` requested bytes and live blocks only, cannot attribute call stacks or see non-libc storage, and counts include process startup; Valgrind `--leak-check=no` sees executed-path invalid access only, not leaks or timing; full-leak summaries include remaining retained follow-up classes and trap exits and do not assert whole-compiler leak cleanliness. The suite records 11 positive and 4 fire-on-fault arms and measured 7 s isolated local.
- `tests/fixtures/rc-scratch/` rc-scratch-lifetime suite: positive fixture `positive.talma` (tracked `Box` borrow-classified parameters, a `TLet` alias, and one fresh tracked owned producer passed to a borrow-classified parameter) parent/child CLIF byte equality (7,704 bytes sha256 `7402fda6...`) and expected stdout `rc scratch ok\n` exit 0; error fixture `error.talma` parent/child exit 1 and `unbound variable` diagnostic parity; ledger/seed/source/public-export provenance (current seed 2,517,853 bytes sha256 `0c27e679...`, parent `compiler-lifetime-elab-structures` seed 2,515,482 bytes sha256 `70de460c...`, parent tag peel `5fe462e3...`, child rc source sha256 `2dd6f7cc...` 123,703 bytes, unchanged compiler root, elab, emit, loader, and driver hashes); parent/child self-compile on the same child source both emit the seed byte-for-byte; positive interposer parent 3,630 live blocks / 133,000 live requested bytes to child 3,623 / 132,832 (exact 7 cells / 168 bytes = `borrowEnvAdd` 5/120 plus `ownedTempEntry` 1/32 plus `ownedTempName` 1/16; parent malloc 4,029 free 399 requested 232,688 freed 99,688 peak 210,544; child malloc 4,031 free 408 requested 232,840 freed 100,008 peak 210,376; two runs per side identical); fixed-probe parent 8,722 / 312,704 to child 8,722 / 312,704 (live delta 0 / 0; registry adds 2 mallocs / 2 frees / 152 requested / 152 freed bytes; parent malloc 9,496 free 774 requested 485,712 freed 173,008 peak 427,912; child malloc 9,498 free 776 requested 485,864 freed 173,160 peak 427,912; target symbols 0 on both sides; output hash `3093e6d8...`); same-child-source self-compile pre-edit parent baseline 1,316,320 / 49,791,312 with `borrowEnvAdd` 259/6,216, `ownedTempEntry` 54/1,728, `ownedTempName` 54/864, edited-source parent 1,318,048 / 49,858,056 to child 1,317,681 / 49,849,248 (exact live delta 367 / 8,808; registry 7 mallocs / 8,088 bytes net zero; source delta +1,728 / +66,744; two runs per side identical); multi-compile N=6 parent driver CLIF 2,515,741 bytes sha256 `e590386e...` and child driver CLIF 2,518,112 bytes sha256 `b9efa23f...` with per-cycle growth 8,721 / 312,672 on both sides, every cycle output equals direct compile, rising live/peaks so T-C3 remains not met; Valgrind `--leak-check=no --error-exitcode=99` zero-error arms for child fixed probe and child driver two cycles; Valgrind `--leak-check=full --show-leak-kinds=all` summaries for parent and child fixed probe and child driver two cycles (parent and child probe definite+indirect 312,704/8,722 with reduction 0/0; child driver two cycles 938,016/26,163; no whole-compiler leak claim); and four fire-on-fault arms: removed registry free leaks all 7 positive-fixture cells / 168 bytes to 3,630 / 133,000 with exact three-class attribution, duplicated registry free yields interposer `double_free` 7 and Valgrind `Invalid free`, immediate `borrowEnvAdd` free yields Valgrind `Invalid read/write`, and releasing the registry before `crwDefns` yields Valgrind `Invalid read/write`, with every behavioral mutant compiling, assembling, linking, and running. Instrument limits: the interposer sees libc `malloc`/`free` requested bytes and live blocks only, cannot attribute call stacks or see non-libc storage, and counts include process startup; Valgrind `--leak-check=no` sees executed-path invalid access only, not leaks or timing; full-leak summaries include remaining retained follow-up classes and trap exits and do not assert whole-compiler leak cleanliness. The suite records 11 positive and 4 fire-on-fault arms.
- `tests/fixtures/borrow-rc/` borrow-rc suite instrument limits: the interposer
  sees libc `malloc`/`free` calls and requested bytes only; it cannot attribute
  allocation sites or see non-libc storage. Valgrind `--leak-check=full` sees
  executed-fixture invalid access and definite leaks, not every RC imbalance or
  timing.
- `tests/fixtures/checked-bulk/` checked-bulk suite instrument limits: the
  interposer sees libc `malloc`/`free` calls and requested bytes only; it cannot
  attribute allocation sites or see non-libc storage. Valgrind
  `--leak-check=full` sees executed-fixture invalid access and definite leaks,
  not every RC imbalance or timing. The guard-before-bulk CLIF arm is a
  block-graph check on the emitted functions, and the mutation arms use scratch
  `collections/lib/std/buffer.talma` copies.
- `tests/fixtures/views-bulk/` views-bulk suite instrument limits: the interposer
  sees libc `malloc`/`free` calls and requested bytes only and cannot attribute
  allocation sites or see non-libc storage; Valgrind `--leak-check=full` sees
  executed-fixture invalid access and definite leaks, not every RC imbalance or
  timing. The scan guard-before-bulk CLIF arm is a block-graph check on the
  emitted `bufFindByte` function, and the mutation arms use scratch
  `collections/lib/std/scan.talma` or `std/num.talma` copies or scratch
  `stdlib/lib/std/view.talma` copies; every behavioral mutant compiles,
  assembles, links, and runs.
- `tests/fixtures/trusted-boundary-b1/` trusted-boundary-b1 suite (stage b1): unmarked pointer-free checked API positives (`argIntoBuffer`, `bufNewFilled`, `bufAppendView`, `bufAppendBuffer`, `bufToBuffer`, `bufToStringView`, `arrFill`, `bufWriteAll`, pointer-free collections and platform `std/fallible` wrappers), 13 exit-136 trap arms, trusted guard-page positives and guard-before-trap arms, aliased-view `bufAppendBuffer` overlap positive fixture, entry-exception positives and compile-fail arms including nested, lambda-parameter, and match-binder local shadows, five safe-workload unmarked compile positives, safe raw-form re-add fire-on-fault arm, compiler mutants disabling the entry restriction, restoring the shadow bypass, and disabling the unmarked raw check, mutated buffer growth-order and source-guard fire-on-fault arms, and interposer/Valgrind ownership checks for API fixtures and all five migrated safe workloads. The suite records 76 positive and 6 fire-on-fault arms; instrument limits: the interposer sees libc `malloc`/`free` requested bytes and live blocks only, guard pages detect executed out-of-range reads/writes only, and Valgrind `--leak-check=full` sees executed invalid access and definite leaks. Parent suite raw-workload transition arms cover the bounded 91 added definitions with updated added-body hashes, five-extern preamble transition, and `v$$std_2fstat$$MkStat` type-tag constant transition with fire-on-fault mutations.
- `arcs/strings/model/run.sh`: the strings model corpus and its rule-drop arms.

The root ledger `TIERS.md` is a seven-column table. The last row is the
current tier. The first row's `parent` is the base commit
`c5f915c81126188a84303373c5c797fa6c8ef648`; every later row's `parent` is the
previous row's tier name, resolved through tag `tier/<parent>`. The gate validates the
exact header, non-empty required fields, unique tier names, integer seed size,
64-hex seed sha256, parent format, the current row seed against
`current/frozen.clif`, and tag or commit resolution for the current row's
parent, and checks that the resolved parent is an ancestor of
`main`/`origin/main`. After a squash merge the architect creates and pushes the
annotated tag `tier/<name>` at the merge commit; there is no follow-up
promotion PR and no post-merge ledger edit.

The gate executes positive and fire-on-fault arms, prints each section's wall
time, and prints positive and fault counts separately by section and in total.
Only injected fault arms requiring rejection are included in the fault total.
Acceptance evidence is retained in the pull request and git history.

`tests/layout_policy.json` is the machine-readable layout policy. This reset
uses `copy-identity`: no live `tests/layout_evidence.json` is required. A future
`numeric` record requires that file with the ten fields defined by the policy
validator. The 64-byte controlled-address-shift value is a falsifier for the
layout mechanism, not a timing target.
