# talma_s4 freeze-readiness — formatting and the bjq handoff

Built, self-hosting, gates green from the s3 seed, with all inherited gates
green. This is the as-built record for the cleared shape in
`talma_s4/PROPOSAL.md`. The strings arc closes at this tier; the closure and
findings disposition are in `talma_strings/ARC-CLOSURE.md`.

- Source: `talma_s4/src/compiler.talma` (copy of `talma_s3/src/compiler.talma`
  with the s4 edits).
- Parent seed: `talma_s3/frozen.clif`, 904689 bytes, sha256
  `00211c3af652f23d378b2db038266f6bc5f05babeb428888b5478be184394f60`.
- Frozen seed: `talma_s4/frozen.clif`, 916453 bytes, sha256
  `bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b`.
- Bootstrap: `talma_s3/frozen.clif` -> P emits the s4 source -> `clif_A`; A
  emits it -> `clif_B`; B emits it -> `clif_C`; gate (5) `same`; gate (8)
  requires `clif_B == clif_C`. `talma_s4/frozen.clif` is the converged B
  emit and reproduces byte-identically when assembled and run on the s4
  source: `all checks passed (.clif size: 916453 bytes)`.

## What landed

- **Two builtins.** `formatInt (i64, ptr, i64, i64) -> i64` and `formatScalar
  (i64, ptr, i64, i64) -> i64`, named by `biFormatInt` (length 9) and
  `biFormatScalar` (length 12). Both use the four-argument type checker
  `tcBuiltinQuad` beside `tcBuiltinTernary`, the borrow list in
  `paramEscapesFix`, `collectRefs` helper registration (`talmaFormatInt`
  length 14, `talmaFormatScalar` length 17), and two direct arms in
  `emitBuiltinDispatch` calling `emitBuiltinStrCall` with `n=4`.
- **One conditional `fmtPrelude` with exactly two helpers.**
  `talmaFormatInt` checks structural bounds (`cap<0`, `at<0`, `at>cap` ->
  exit 136), detects the runtime `i64` minimum with
  `(isub (isub 0 9223372036854775807) 1)` and writes the 20 fixed bytes, then
  for non-min values computes the digit count with a threshold chain, checks
  `(isub cap at) < need` before the first write, writes the optional sign,
  and recursively writes the decimal digits from the most significant to the
  least significant with `idiv`/`irem` on nonnegative magnitudes.
  `talmaFormatScalar` checks the structural bounds, calls
  `talmaUtf8ScalarLen`; `len == 0` returns 0 without writing; otherwise it
  checks remaining capacity and calls `talmaUtf8Encode`. Both helpers allocate
  nothing, define no cell/type/drop, and contain no signed
  `-9223372036854775808` literal. `strPrelude`, `viewPrelude`, and
  `utf8Prelude` are byte-identical to s3.
- **Scan and conditional injection.** `nodeUsesFmt`, `formsUseFmt`, and
  `injectFmtPrelude` scan only `formatInt` and `formatScalar`. In `main`,
  `usesFmt` joins `uses` for `strPrelude`; `formsUF` injects `utf8Prelude`
  only when `usesFmt=1` and `usesS3=0`; `formsF` injects `fmtPrelude` when
  `usesFmt=1`; the final forms pass to `appendDropWalkers`. Preserved exact
  lines include `(let usesView (formsUseView formsL)`, `(let usesS3
  (formsUseS3 formsL)`, `(injectStrPrelude formsP0)`, `(injectViewPrelude
  formsP)`, `(if (icmpEq usesS3 1) (injectUtf8Prelude formsV) formsV)`, and
  the V10 27-space `(prim (stringView))` line.
- **Unchanged sites.** No edit to `crwTerm` result arms, `parseTypeIdent`,
  `elabBuiltin`, drop/type sites, `CoreType`/`Type`, `emitBuiltinStrCall`,
  `emitBuiltinCallArgs`, or `talma_s3/lib/json_escape.talma`.

## Proposal re-verification

Every §8.1 reader site and §8.3 mirror finding was re-verified against
`talma_s3/src/compiler.talma` before editing: all cited sites and line
references matched the baseline tree (`u8Utf8EncodeName :454`,
`biUtf8Encode :518`, `utf8Prelude :892`, `nodeUsesS3 :2577`,
`isBuiltin :2669`, `paramEscapesFix :4085`, `tcBuiltin :6812`,
`tcBuiltinTernary :6952`, `collectRefs :7465`, `emitBuiltinDispatch :8291`,
`main :10348`, `bufPushDec :962`). All §9.3 inherited sed-target literals
matched `talma_s3/check-step.sh` and remain present in the s4 source; the
inherited gate body runs unmodified.

## Asymptotic analysis (as built)

| feature or pass | derived time | derived space | falsifier |
|---|---|---|---|
| `talmaFormatInt` | O(d) steps for d decimal digits (d <= 19): a fixed threshold digit-count chain, one capacity check, one sign write, and one recursive digit step per digit | O(d) stack bounded by d <= 19; O(1) heap; no allocation | per-item cost grows with buffer/capacity or record count superlinearly; allocation count rises |
| `talmaFormatScalar` | O(1): structural checks, `talmaUtf8ScalarLen`, capacity check, one `talmaUtf8Encode` | O(1) heap; no allocation | cost depends on buffer length; writes on invalid; allocation count rises |
| caller formatting loops | O(items) time, O(1) extra per item | caller-owned fixed buffer; no per-item allocation | per-item allocation or superlinear per-item cost |
| `formsUseFmt` scan | O(S) time, O(1) | O(1) | superlinear compile or missed format program |
| conditional `fmtPrelude` parse/merge | O(S) for fixed prelude | O(P+F) | superlinear compile or duplicate definitions |
| unchanged non-format path | byte-identical emit to s3 parent | unchanged | inherited identity gates fail |

M9a general `talmaPoison` byte-tail fix and M9b owner last-drop cost remain as
inherited; formatting allocates no cell, so M9b is not exercised by s4.

## Fixed-point evidence

**Declared blind.** Token scan of `talma_s4/src/compiler.talma` (comments and
strings stripped) gives zero executable occurrences of `formatInt`,
`formatScalar`, `talmaFormatInt`, and `talmaFormatScalar`, and zero for the
s3 surface/helper names; `String` and `StringView` each count 1; internal
`utf8Valid` counts 2. `formsUseFmt` is 0 on self-compile.

- Gate (5) `clif_A == clif_B`: `same`.
- Gate (8) `clif_B == clif_C`: hard gate passed; final line `all checks passed
  (.clif size: 916453 bytes)`.
- Gates 24c/24d/24e: parent==child byte-identical.
- Compiler own `.clif`: 0 s1/s2/s3/s4 prelude functions (including
  `talmaFormatInt` and `talmaFormatScalar`).
- No signed `-9223372036854775808` literal in `talma_s4/src/compiler.talma`,
  `talma_s4/test/*.talma`, `build_fmt_s4.talma`, `format_ops.talma`, or
  `format_ops_raw.talma`.
- Frozen seed reproducer: assemble `talma_s4/frozen.clif`, link `S4`, run
  `S4 < talma_s4/src/compiler.talma`; output is byte-identical to
  `talma_s4/frozen.clif` (916453 bytes).

## Gate results

Command `bash talma_s4/check-step.sh` exits 0 with final line `all checks
passed (.clif size: 916453 bytes)`. Inherited gates 1-24, R1/R2/T22/T23, P1a
F0-F7, P1b F0-F8, `(s1-model)` (6 PASS, 3 rule-drops), s1 G1-G10, s2 V1-V14,
s3-model, U1-U13 all pass unmodified, and every §9.3 target literal still
matches. New gates:

- **(W1)** scalar matrix `w1_scalar.talma`: ASCII, 2/3/4-byte, NUL returning
  `at+1` with byte `00`, U+FFFE/U+FFFF, U+10FFFF, minimum; bytes equal
  `utf8Encode`; invalid negative/surrogate/>max return 0 and leave sentinels
  unchanged. Fault: scalar-validity sed changes `(icmpEq len 0) 0` to
  `(icmpEq len 1) 0`; `w1_scalar` exits nonzero.
- **(W2)** integer matrix `w2_int.talma`: 0, 1, 42, multi-digit, -1, -42,
  i64 max, `-9223372036854775807`, runtime-constructed i64 min, exact fit,
  no leading zeros, sentinel after writes. Fault: sign-branch sed changes
  `(icmpLt n 0)` to `(icmpLt 1 0)`; `w2_int` exits nonzero.
- **(W3)** `w3_nontrap.talma` and eight trap fixtures (`w3_trap_capneg`,
  `w3_trap_atneg`, `w3_trap_atgtcap`, `w3_trap_intcap`, `w3_trap_s_capneg`,
  `w3_trap_s_atneg`, `w3_trap_s_atgtcap`, `w3_trap_scalarcap`). Positive:
  nontrapping fixture exits 0; each trap fixture exits 136. Fault:
  capacity-guard sed changes `(isub cap at) < need` to `icmpLt 100 need`;
  `w3_trap_intcap` no longer exits 136.
- **(W4)** spliced `w4_bjq.talma`: parses `\u00e9` and `\ud83d\ude00` with
  the s3 library, rejects lone surrogates, formats `é😀`, `-42`, and the
  literal punctuation into the exact 24-byte JSON output, checks
  `bytesValid` and `stringCopyValid`/`stringLen`. Fault: library lone-high
  sed changes the high-surrogate rejection to `(if 0`; fixture exits nonzero.
- **(W5)** `build_fmt_s4` and `format_ops` equality against C -O0/-O2 and
  Rust at 200000/2000000/20000000 records; `format_ops_raw` matches
  `format_ops`; interposer counts `2 2 0 14400128` (format_ops and raw) and
  `2 2 0 9600128` (build_fmt_s4) at 200000 records. Fault: i64-min branch sed
  changes the min predicate to `(icmpEq n 0)`; `format_ops` output no longer
  matches the peer output.
- **(W6)** prelude/scan/conditional injection: `w6_format_only`,
  `w6_int_only`, `w6_both` compile/run; format-only `.clif` has
  `talmaFormatInt`, `talmaFormatScalar`, `talmaUtf8ScalarLen`,
  `talmaUtf8Encode`, `talmaStrCopy`; both-names `.clif` has one copy of each
  helper; non-format program has no prelude; s3-only emit matches s3 parent.
  Before-failing arm: parent P built from `talma_s3/frozen.clif` rejects
  `w6_format_only.talma` with exit 1, `tier11: 5:24: unknown function`.
  Fault: injection-disabled sed replaces `(injectFmtPrelude formsUF)` with
  `formsUF`; fault compiler fails on the format fixture (segfault/unknown
  helper, nonzero).
- **(W7)** fixed point/token scan/inherited targets/no signed-min-literal
  check; fault sets `usesFmt` to 1, and the compiler's own `.clif` gains
  `talmaFormatInt`/`talmaFormatScalar`.
- **(W8)** interposer format-only `0 0 0 0`, String-conversion `1 1 0 26`,
  `w4_bjq` `1 1 0 48`; valgrind clean on `w1_scalar`, `w2_int`,
  `w3_nontrap`, `w8_conv`, `w4_bjq`, `format_ops` 200000, `build_fmt_s4`
  200000 (7 fixtures, valgrind-3.25.0, 0 errors) when valgrind is present.
  Fault: malloc-injection sed wraps scalar encode in `(malloc 8)`; interposer
  shows allocation/live rise.
- **(W9)** benchmark instrumentation: RESULTS sections present; equality at
  all three sizes; peak RSS pass; perf stat raw-control delta per record
  ratio constant (D1=345000772, D2=3450000930 in the final gate run; ratio within 0.99..1.01);
  perf record outcome recorded as unavailable on this host (`Failure to open
  event 'cpu/cycles/Pu'`); fault changes the raw control cursor offset so
  output no longer matches `format_ops`.

Valgrind host condition: local runs execute memcheck (3.25.0); W8 prints an
explicit info skip when valgrind is absent from the host/CI. perf stat ran on
the host; perf record was refused by the host PMU restriction and the message
is recorded in `talma_s4/RESULTS.md`.

## Benchmark summary

Command `bash talma_benchmarks/strings/run.sh` (seed `talma_s4/frozen.clif`,
916453 bytes, sha256 above; quiet machine; best-of-9; 32 GB vmem / 60 s run
caps; 4 GB compile cap; instrument floor 0.001591 s; full conditions, limits,
and perf/valgrind notes in `talma_s4/RESULTS.md`).

- `format_ops` Talma medians: 0.031943 s at 200000 records, 0.264470 s at
  2000000, 2.667599 s at 20000000; T/C-O0 1.00x, 1.00x, 1.13x; T/C-O2 1.00x,
  1.23x, 1.55x; T/Rust 2.01x, 2.31x, 2.63x; output equality at all sizes.
- `build_fmt_s4` Talma medians: 0.015884 s at 200000 records, 0.114235 s at
  2000000, 1.165459 s at 20000000; T/C-O0 1.00x, 1.00x, 1.21x; T/C-O2 2.04x,
  1.78x, 1.75x; T/Rust 2.05x, 1.78x, 1.90x; output equality at all sizes.
- Raw control: instruction deltas 345000771 / 3450000921 / 34500002556 at
  200000/2000000/20000000 records = 1725.004 / 1725.000 / 1725.000 per record;
  wall ratio raw/helper 1.00x / 0.81x / 0.66x at the same sizes; output equal
  to `format_ops` at all sizes. Pattern-specific control; startup and
  microarchitecture limits stated in `talma_s4/RESULTS.md`.
- perf stat at largest `format_ops`: cycles 14516606709, instructions
  60360141082, cache-misses 23056, branch-misses 36956. perf record unavailable
  on host (`Failure to open event 'cpu/cycles/Pu'`).
- Peak RSS at 20000000: `format_ops` Talma 1155848 KiB (C-O0 1156104, C-O2
  1156340, Rust 1156596); `build_fmt_s4` Talma 496572 KiB (C-O0 496288, C-O2
  496292, Rust 496780).
- Interposer at 200000: `format_ops` 2 2 0 14400128, `build_fmt_s4` 2 2 0
  9600128, `format_ops_raw` 2 2 0 14400128, `w8_format_pure` 0 0 0 0,
  `w8_conv` 1 1 0 26, `w4_bjq` 1 1 0 48.
- Valgrind: 7 fixtures clean, `ERROR SUMMARY: 0 errors from 0 contexts`.
- Prior `talma_s1/RESULTS.md`, `talma_s2/RESULTS.md`,
  `talma_s3/RESULTS.md`, and `talma_benchmarks/strings/RESULTS.md` remain
  unchanged.

## Deviations from the proposal or charter

1. `talmaFormatInt` writes digits by recursive self-call on `(idiv m 10)` with
   a fixed threshold digit-count chain inside the two helpers, rather than a
   third top-level helper; `fmtPrelude` keeps exactly the two specified
   helper defns and allocates nothing.
2. W5's fire-on-fault arm mutates the i64-min branch (the digit-branch sed
   changed only last digits and the 59-byte repeated-pattern hash cancelled
   modulo 65536 at the 200000-record fixture size); W9's raw-control fault
   changes the cursor offset so the output length differs. Both fault arms
   are match-nonempty and fail their gates.
3. The W8 valgrind fixture set has 7 fixtures (the matrix, bounds, bjq,
   conversion, `format_ops` 200000, `build_fmt_s4` 200000) and records the
   host condition when valgrind is absent; perf record is unavailable on this
   host and the exact message is recorded.
4. No `talma_s4/lib/` file is added; the s3 JSON library is used unchanged by
   the W4 handoff fixture and the benchmark bjq interposer pass.

## Tracked findings

See `talma_strings/ARC-CLOSURE.md` for the disposition of every finding
carried from s1-s3 and the s4 proposal §14, including the inherited
`bufPushDec` i64-min literal defect with its reproducer and owner. The
objective 1 out-of-scope findings in `assembler/README.md:11,33`,
`talma_strings/README.md` (now corrected), `BASELINE.md:49`, and
`talma_tier23/BENCHMARK_MATRIX.md` (churn prose vs table) remain for the
ledger; `BASELINE.md` and `talma_tier23/BENCHMARK_MATRIX.md` were not edited.
