# Strings arc closure

**Status:** closed at `talma_s4`. The arc covers `docs/TOOL_LANGUAGE_PLAN.md`
phase 1, item 1 (runtime strings and bytes). The shape decision remains in
`ARC-PROPOSAL.md`; this record states the delivered tiers, seeds, evidence, and
the disposition of every finding carried in the tier records and the `talma_s4`
proposal.

## Delivered tiers

| tier | PR / commit | frozen seed | bytes | sha256 |
|---|---|---|---:|---|
| `talma_s1` | PR #5, merge `79af118ee7b0786c05bf8af01a65fa4a9d1a399a` | `talma_s1/frozen.clif` | 862819 | `59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d` |
| `talma_s2` | PR #7, merge `ba9e23681d3cb4038fa3b72b923fe5f965653c73` | `talma_s2/frozen.clif` | 878773 | `947ba71dc86c95963b63444ea18bdb86c8df07c371443aaff5894fad401ad39d` |
| `talma_s3` | PR #9, merge `1541d6d9aa3bdb11018c3d46829dbfe82557fba2` | `talma_s3/frozen.clif` | 904689 | `00211c3af652f23d378b2db038266f6bc5f05babeb428888b5478be184394f60` |
| `talma_s4` | PR #12, merge `0f1a54a8808d5ae9129d0177d11b4e6aba6f45c7` | `talma_s4/frozen.clif` | 916453 | `bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b` |

What each tier delivered:

- **`talma_s1`:** `String` type as `Prim(String)` shape (b) cell, literal
  construction with compile-time UTF-8 validation, checked `(ptr, len)` copy,
  `stringLen`, checked `stringByte`, drop walker, and gates G1-G10.
- **`talma_s2`:** `StringView` slice type, 40-byte view cell, checked
  `stringSlice`/`viewSlice`/`viewByte`, owner tracking and drop, and gates
  V1-V14.
- **`talma_s3`:** eight runtime boundary/UTF-8 builtins (`bytesValid`,
  `stringValid`, `viewValid`, `stringCopyValid`, `utf8DecodeAt`,
  `viewDecodeAt`, `utf8ScalarLen`, `utf8Encode`), packed scalar iteration,
  JSON `\u` parse/join library, and gates U1-U13.
- **`talma_s4`:** `formatInt` and `formatScalar` builtins, conditional
  `fmtPrelude` with `talmaFormatInt` and `talmaFormatScalar`, four-argument
  type checking, conditional co-injection with `utf8Prelude`/`strPrelude`,
  gates W1-W9, `build_fmt_s4`/`format_ops`/`format_ops_raw` benchmarks, and the
  `bjq` handoff fixture.

Gate, model corpus, and fixed-point coverage:

- Each tier's `check-step.sh` passes its inherited gates unmodified plus its
  own tier gates, both positive and fire-on-fault arms.
- `talma_strings/model/run.sh` stays unchanged (P1b compiler); the six model
  cases pass and all three rule-drop faults are caught; it runs inside the
  s3 and s4 gates as `(s1-model)`.
- Each tier declares and verifies a fixed point: s1, s2, and s3 blind
  fixed points; s4 gate (5) `same`, gate (8) `clif_B == clif_C`, gates
  24c/24d/24e parent==child byte-identical, token scan zero for the s4
  surface/helper names, and zero s1/s2/s3/s4 prelude functions in the
  compiler's own `.clif`.
- Benchmark records: `talma_benchmarks/strings/RESULTS.md` (pre-feature
  baseline), `talma_s1/RESULTS.md`, `talma_s2/RESULTS.md`,
  `talma_s3/RESULTS.md`, `talma_s4/RESULTS.md`; as-built records are each
  tier's `FREEZE_READINESS.md`.

## Findings disposition

For each row: resolved in s4, carried with an owner, or deferred/out of arc.
Unfixed defects carry their reproducer.

| finding | source record | disposition | evidence, reproducer, or owner |
|---|---|---|---|
| F1 lexer `errNonAscii` unreachable | s1, s2, s3, s4 ARC | Out of arc; carried | `talma_s1` validates literals; s3 validates runtime bytes. Reproducer in `ARC-PROPOSAL.md` §2.1. Owner: next lexer/literal tier. |
| M9a general `talmaPoison` byte-tail fix | s1, s2, s3, s4 ARC | Carried | String uses aligned extent + tail; view extent 40 aligned; changing shared runtime would break 24c/24d/24e. Owner: runtime/perf tier. |
| M9b poison cost (`talmaRcDebug=1` owner drop O(24+len)) | s1, s2, s3, s4 ARC | Carried | debug=0 build not shipped; s4 format helpers allocate no cell. Owner: runtime/perf decision. |
| Scan conservatism (`usesString`/`usesView`/`usesS3`; s4 `usesFmt`) | s1, s2, s3, s4 ARC | Carried | s4 `formsUseFmt` scans only `formatInt` and `formatScalar`; false positive adds prelude, false negative needs a new surface spelling/list update. Owner: compiler/surface tier. |
| G10 fault algebra | s1, s2, s3 | Carried | Unchanged; s4 adds no type/cell/drop. Owner: RC/fault-test owner. |
| A7 length sensitivity / format-control delta | s1, s2, s3, s4 ARC | Qualified; carried | s2 `viewByte` raw-load control measured a constant 21.75 instructions/byte; s4 adds `format_ops_raw` A6/A7 control: 1725.000 instructions/record delta constant and 0.66x raw/helper wall at 20000000 records (W5/W9, `talma_s4/RESULTS.md`); raw control is pattern-specific. Owner: future runtime/perf tier. |
| F2 UTF-8-only byte transport (arbitrary bytes built at runtime) | s2, s3, s4 | Carried as constraint | Fixtures build non-UTF-8 bytes with runtime `storeI8` into a `malloc` buffer; valid UTF-8 literals only (s1 lowering rejects invalid literals); assembler input stays UTF-8. Owner: assembler/lexer tier. |
| Long-as-universal bridge | s1, s2, s3, s4 ARC | Carried | Inherited `tEq` admits i64/String/StringView cross-use; s4 fixtures do not rely on it; format helpers take i64/ptr only. Owner: type-checker tier. |
| G5 valgrind host condition | s2, s3, s4 | Carried as host condition | s4 gate W8 runs memcheck when valgrind is present and prints an explicit skip when absent; s4 RESULTS records valgrind-3.25.0 clean on 7 fixtures. Owner: CI/host. |
| View `type_tag=0` unread | s2, s3, s4 ARC | Out of arc/deferred | Defined and unread; no dispatcher consumer exists. Owner: future dispatcher tier. |
| Boundary-aware views | s2, s3, s4 ARC | Deferred | No boundary-aware slice operation added; split views return -1 at continuation starts. Owner: `bjq` or later library decision. |
| View reuse/transmute excluded | s2, s3 | Out of arc/deferred | No view reuse/transmute introduced. Owner: future reuse tier. |
| Inline `viewByte` deferred | s2, s3 | Deferred | Raw-load control remains the measured qualification. Owner: future perf/library tier. |
| F3 data-without-malloc latent crash | s2, s3, s4 | Carried | Any fixture with a `(data ...)` form declares `extern malloc`; s4 adds no `(data ...)` form except existing test fixtures. Owner: compiler/F3 fix tier. |
| perf record host limit | s2, s3, s4 | Carried as host condition | s4 `talma_s4/RESULTS.md` records `Failure to open event 'cpu/cycles/Pu'`; perf stat succeeded. Owner: host/CI. |
| Direct String-literal temporary definite-lost under valgrind | s3, s4 | Carried | Observed in s3 on `u2_wrappers` (7 blocks) and `u4_decode` (14 blocks); s4 clean fixtures bind literals. Reproducer: valgrind on those s3 fixtures. Owner: compiler/literal temporary tier. |
| Validator/JSON error channel and `Result` interaction | s3, s4 ARC | Carried | Predicates 0/1, decode packed/-1, encode/scalarLen 0, `stringCopyValid` traps 136/137, s4 capacity traps 136 and invalid scalar returns 0. Owner: phase 1 item 3. |
| JSON escape error reporting without `Result` | s3, s4 ARC | Carried | `jsonEscapeScalar` returns -1; W4 fixture rejects lone surrogates and checks output. Richer error kinds deferred; owner: `bjq`/phase 1 item 3. |
| Noncharacters/normalization/collation | s3, s4 ARC | Carried | s4 accepts U+FFFE/U+FFFF and emits them unchanged (W1, `format_ops`). Policy/normalization/collation deferred; owner: `bjq`/locale tier. |
| Grapheme cluster segmentation | s3, s4 ARC | Out of arc/deferred | s4 formats scalars only. Owner: future Unicode tier. |
| `stringCopy` API reconciliation | s3, s4 ARC | Carried | `stringCopy` remains unchecked; boundary code uses `stringCopyValid`/predicates; W8 converts a formatted buffer with one 24+2 cell. Owner: boundary/API later tier. |
| Scalar representation/iteration cost | s3, s4 ARC | Carried | Packed i64 scalar and direct helper emission remain; s4 adds no iterator/cell; raw control records helper-call overhead. Owner: future perf tier. |
| Boundary-aware slicing | s3, s4 ARC | Deferred | Formatting operates on caller bytes and does not change `stringSlice`/`viewSlice`. Owner: `bjq`/later library. |
| s3 split-fallback note (s3a/s3b named; delivered one PR) | s3 | Resolved as recorded | Delivered as one PR; no open action. |
| Fixed-buffer capacity is caller-sized | s4 proposal §14 | Resolved in s4 | `cap<0`, `at<0`, `at>cap` and `cap-at < need` trap 136 before writes; W3 positive traps and boundary/sentinel arms, plus fire-on-fault capacity-guard arm. Growable builder remains deferred (owner: later library tier). |
| `i64` min special case | s4 proposal §14 | Resolved in s4 | `talmaFormatInt` detects min with runtime arithmetic and writes positive digit constants; W2 exact bytes/return cursor at runtime-constructed min; no signed min literal. Owner for wider integer types: future formatter tier. |
| Inherited `bufPushDec` `i64`-min literal emission defect | s4 proposal §14 | Carried; unfixed by design | Reproducer below; W7 asserts no signed min literal in s4 source/fixtures. Owner: next lexer/literal tier. |
| Helper-call emission (A7-like per-item constant overhead) | s4 proposal §14 | Measured; qualified | `formatInt`/`formatScalar` lower to direct helper calls; W9 and `talma_s4/RESULTS.md` record a constant 1725.000 instructions/record delta and 0.66x raw/helper wall at 20000000 records; raw control is pattern-specific. Owner: future perf tier. |
| No s4 library file | s4 proposal §14 | Resolved in s4 | Formatting is two builtins; literal appends stay caller loops. Owner for module/stdlib surface: phase 1 item 2. |
| No `Result` capacity channel | s4 proposal §14 | Carried/deferred | Capacity errors trap 136; W3 verifies trap exit codes and non-trapping sentinels. Owner: phase 1 item 3. |
| Growable string builder | s4 proposal §14, ARC §6/§10 | Deferred | Fixed caller buffers serve the named workloads; no builder added. Owner: later library tier. |
| In-place String reuse/transmute | s4 proposal §14, ARC §6/§10 | Deferred/excluded | Not introduced; unchanged from s1/s2. Owner: future reuse tier. |
| String interpolation | s4 proposal §14, ARC §6/§10 | Deferred | Not named by a tool. Owner: surface decision phase 1 item 4. |
| `CoreType` change | s4 proposal §14, ARC §6/§10 | Out of arc | No new `CoreType`/`Type` variant; `String`/`Char` remain as declared. Owner: future type tier. |
| F1 lexer fix | s4 proposal §14, ARC §6/§10 | Deferred (duplicate of F1 row) | See F1 row; owner: next lexer/literal tier. |
| Assembler/argv/phase 1 item 2 | s4 proposal §14, ARC §6/§10 | Deferred | Fixtures take sizes from source constants; no argv access added. Owner: phase 1 item 2. |
| Floats/numeric parsing/formatting/JSON tool | s4 proposal §14, ARC §6/§10 | Deferred | Phase 1 item 5; s4 adds decimal/signed integer and UTF-8 scalar formatting only. Owner: tool-driven phase 1 item 5. |
| Regex/glob libraries | s4 proposal §14, ARC §6/§10 | Deferred | No named tool need in the arc. Owner: tool-driven later phase. |
| P2/GADTs/typeclasses/effect rows/refinement types | s4 proposal §14, ARC §6/§10 | Parked/deferred | Plan keeps them deferred until a named tool requirement. Owner: new decision under `docs/TOOL_LANGUAGE_PLAN.md`. |

## `bufPushDec` reproducer

Measured with the assembled `talma_s4/frozen.clif` compiler. The signed
minimum literal compiles with exit 0 but emits malformed CLIF; the runtime
arithmetic construction compiles, assembles, and runs exit 0.

```
$ cat > /tmp/s4_minlit.talma <<'EOF'
(extern "exit" ((code i32)) noreturn)
(defn main () i32
  (let x -9223372036854775808
    (if (icmpEq x 0) (exit 1) (exit 0))))
EOF
$ cat > /tmp/s4_minrt.talma <<'EOF'
(extern "exit" ((code i32)) noreturn)
(defn main () i32
  (let x (isub (isub 0 9223372036854775807) 1)
    (if (icmpEq (idiv x 1000000000000000000) -9) (exit 0) (exit 1))))
EOF
$ ( ulimit -v 4000000; ./S4 < /tmp/s4_minlit.talma > /tmp/s4_minlit.clif )
$ echo $?
0
$ sed -n '8p' /tmp/s4_minlit.clif
    v0 = iconst.i64 -'..--).0-*(+,))+(0(
$ assembler/target/release/talma_assembler /tmp/s4_minlit.clif /tmp/s4_minlit.o
talma_assembler: parse: 8: expected immediate 64-bit integer operand
$ echo $?
1
$ ( ulimit -v 4000000; ./S4 < /tmp/s4_minrt.talma > /tmp/s4_minrt.clif )
$ echo $?
0
$ assembler/target/release/talma_assembler /tmp/s4_minrt.clif /tmp/s4_minrt.o && cc -o /tmp/s4_minrt /tmp/s4_minrt.o && /tmp/s4_minrt
$ echo $?
0
```

The defect is in inherited `bufPushDec` (`talma_s3/src/compiler.talma:962-967`)
and `bufPushDecGo` (`:969-975`); s4 does not edit it because that would change
the s4 source compared with the s3 parent and break the blind fixed point.
Owner: next lexer/literal tier.
