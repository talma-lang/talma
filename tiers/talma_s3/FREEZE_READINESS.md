# talma_s3 freeze-readiness — scalar iteration and runtime boundary validation

Built, self-hosting, gates s3-model and U1-U13 green from the s2 seed, with all
inherited gates green. This is the as-built record for the cleared shape in
`talma_s3/PROPOSAL.md`.

- Source: `talma_s3/src/compiler.talma` (copy of `talma_s2/src/compiler.talma`
  with the s3 edits).
- Parent seed: `talma_s2/frozen.clif`, 878773 bytes, sha256
  `947ba71dc86c95963b63444ea18bdb86c8df07c371443aaff5894fad401ad39d`.
- Frozen seed: `talma_s3/frozen.clif`, 904689 bytes, sha256
  `00211c3af652f23d378b2db038266f6bc5f05babeb428888b5478be184394f60`.
- Bootstrap: `talma_s2/frozen.clif` -> P emits the s3 source -> `clif_A`; A
  emits it -> `clif_B`; B emits it -> `clif_C`; gate (5) `same`; gate (8)
  requires `clif_B == clif_C`. `talma_s3/frozen.clif` is the converged child B
  emit and reproduces byte-identically when assembled and run on the s3
  source: `all checks passed (.clif size: 904689 bytes)`.

## What landed

- **Eight builtins.** `bytesValid (ptr, i64) -> i64`, `stringValid (String) ->
  i64`, `viewValid (StringView) -> i64`, `stringCopyValid (ptr, i64) ->
  String`, `utf8DecodeAt (String, i64) -> i64`, `viewDecodeAt (StringView,
  i64) -> i64`, `utf8ScalarLen (i64) -> i64`, `utf8Encode (i64, ptr) -> i64`.
  `isBuiltin`, `tcBuiltin` (unary/binary only), `emitBuiltinDispatch`, and
  `collectRefs` list all eight; `elabBuiltin` needed no edit.
- **One conditional `utf8Prelude` bytes constant with eight helpers, one per
  builtin:** `talmaBytesValid`, `talmaStrValid`, `talmaViewValid`,
  `talmaStrCopyValid`, `talmaUtf8DecodeAt`, `talmaViewDecodeAt`,
  `talmaUtf8ScalarLen`, `talmaUtf8Encode`. `formsUseS3` scans exactly the eight
  builtin SIdents; `injectUtf8Prelude` parses/merges `utf8Prelude` when
  `usesS3=1`; `strPrelude` is co-injected for `usesS3`; `viewPrelude` remains
  conditional on `usesView`. Non-s3 programs stay byte-identical to the s2
  parent emit.
- **Exact §7.1 helper/emit/`collectRefs` mapping.** Every s3 builtin emits one
  direct helper call with no inline loads/pointer arithmetic in
  `emitBuiltinDispatch`; `collectRefs` registers the entry helper per builtin
  (`bytesValid` -> `talmaBytesValid` len 15, `stringValid` -> `talmaStrValid`
  13, `viewValid` -> `talmaViewValid` 14, `stringCopyValid` ->
  `talmaStrCopyValid` 17, `utf8DecodeAt` -> `talmaUtf8DecodeAt` 17,
  `viewDecodeAt` -> `talmaViewDecodeAt` 17, `utf8ScalarLen` ->
  `talmaUtf8ScalarLen` 18, `utf8Encode` -> `talmaUtf8Encode` 15). Internal
  prelude calls (`talmaStrValid`/`talmaViewValid` -> `talmaBytesValid`;
  `talmaStrCopyValid` -> `talmaBytesValid`, `talmaStrCopy`) resolve among
  injected prelude forms.
- **Validator rules and bounds.** `talmaBytesValid` rejects `n<0` returning 0,
  returns 1 for `n=0` without reading `p`, masks every `loadI8` with 255, and
  tail-recurses on pointer/length. Each lead checks the remaining length before
  continuation loads: ASCII; `C2..DF` + 1 continuation; `E0` second `A0..BF`
  + continuation; `E1..EC`/`EE..EF` + 2; `ED` second `80..9F` + continuation;
  `F0` second `90..BF` + 2; `F1..F3` + 3; `F4` second `80..8F` + 2; rejects
  `80..BF` leads, `C0`/`C1`, `F5..FF`; accepts embedded NUL and RFC 3629
  noncharacters. `talmaStrValid` loads len at `s` and calls
  `talmaBytesValid (iadd s 8) len`; `talmaViewValid` calls
  `talmaBytesValid (loadI64 v+8) (loadI64 v+16)`. No `i+k` bounds additions.
- **`stringCopyValid`.** Length bounds `n<0` or `n>4294967287` trap exit 136
  before validation; `talmaBytesValid` false traps exit 137 before any
  allocation/copy; valid input calls `talmaStrCopy p n` returning the normal
  shape (b) String cell `24+n`, dropped by `talmaDropString`. `crwTerm` returns
  `Prim(String)` for `stringCopyValid`; the s2 V10 `(prim (stringView))` line
  and its 27-space indentation are preserved. `stringCopy` remains unchecked.
- **Decode and iteration.** `talmaUtf8DecodeAt` / `talmaViewDecodeAt` reject
  `i<0` or `i>=len`, compute `rem = len - i`, reject `rem < needed` before any
  continuation load, decode one scalar per the validator rules, and return
  `(scalar << 3) | nbytes` (1..4; NUL returns 1) or `-1`. No allocation, no
  trap, no overread. Split views return `-1` at continuation/truncated starts;
  no boundary-aware slice operation was added (`stringSlice`/`viewSlice`
  unchanged).
- **Scalar length and encode.** `talmaUtf8ScalarLen` returns 0 for negative,
  surrogate, or `>0x10FFFF`, else 1/2/3/4. `talmaUtf8Encode` validates the
  scalar before the first store, writes 1..4 bytes for valid scalars including
  noncharacters, and returns 0 writing nothing for invalid scalars.
- **JSON library.** `talma_s3/lib/json_escape.talma` holds `jsonHexVal`,
  `jsonU4`, `jsonEscapeScalar`: parse/join only, no encoding, no output buffer,
  no s3 builtin calls, no allocation; `p i64` uses the normal inherited
  pointer/int bridge. Bounds reject `n<0`, `at<0`, `at>n`, then
  `(isub n at) < 4/6/12`; no `at+k` guard arithmetic; pair join checks room
  for 12 before reading the second escape; lone high/low and non-low pairs
  return `-1`; NUL returns packed 6. The s3 model step compiles/runs
  `json_escape_s3.talma` spliced behind the library and asserts exit 0; the
  inherited `(s1-model)` step and `talma_strings/model/run.sh` plus six cases
  are unchanged.
- **Reader/bridge sites kept unchanged.** `Type`, `CoreType`, `rcPrelude`,
  `strPrelude`, `viewPrelude`, `isHeapTypeName`, drop-walker synthesis,
  `tyIsDropTracked`, `buildDropCall`, `defnConsumeTransfers`, `paramsNoDropTracked`,
  `unrollDefns`, `cwTy`, `typeToEmitTag`, `cwAnyTy`, `cwiCoerceFromI64`,
  `bindParamVidsGo`, tuple/header/payload emit, `accessorSlotInVariant` have no
  s3 change. No new cell/type/walker; no new `CoreType`/`Type` variant;
  `CoreType.Char` stays inert tag 11.

## Fixed-point evidence

**Declared blind.** Token scan of `talma_s3/src/compiler.talma` (comments and
strings stripped) gives zero executable occurrences of all eight builtin names
(`bytesValid`, `stringValid`, `viewValid`, `stringCopyValid`, `utf8DecodeAt`,
`viewDecodeAt`, `utf8ScalarLen`, `utf8Encode`) and all eight helper names
(`talmaBytesValid`, `talmaStrValid`, `talmaViewValid`, `talmaStrCopyValid`,
`talmaUtf8DecodeAt`, `talmaViewDecodeAt`, `talmaUtf8ScalarLen`,
`talmaUtf8Encode`); `String` and `StringView` each count 1 (the `(data
CoreType ...)` variants removed by `expandDataDecls`); internal `utf8Valid`
counts 2. `formsUseString`, `formsUseView`, and `formsUseS3` are 0 on
self-compile. No builtin named `utf8Valid` was registered.

- Gate (5) `clif_A == clif_B`: `same`.
- Gate (8) `clif_B == clif_C`: hard gate passed; final line `all checks passed
  (.clif size: 904689 bytes)`.
- Gates 24c/24d/24e: parent==child byte-identical (rechecked in U10).
- Compiler own `.clif`: 0 s3 helper functions and 0 s1/s2 prelude functions
  (`%talmaBytesValid`, `%talmaStrValid`, `%talmaViewValid`,
  `%talmaStrCopyValid`, `%talmaUtf8DecodeAt`, `%talmaViewDecodeAt`,
  `%talmaUtf8ScalarLen`, `%talmaUtf8Encode`, and s1/s2 prelude names all 0).
- Inherited s1/s2 `sed` targets present: U10 checks 21 literal targets plus
  the exact 27-space `(prim (stringView))` line.

## Asymptotic analysis (as built)

| feature or pass | derived time | derived space | falsifier |
|---|---|---|---|
| validator (`talmaBytesValid`, wrappers) | O(n) bytes, one pass, reject on first invalid | O(1) extra, no allocation | measured cost superlinear; ill-formed accepted; valgrind invalid read on truncated slice |
| `stringCopyValid` | O(n) validate + O(n) copy | O(24+n) String on valid; 0 allocation/copy on invalid | superlinear; allocation/copy on invalid; wrong exit order |
| `utf8DecodeAt`/`viewDecodeAt` | O(1) per scalar (lead + <=3 continuations) | O(1) extra, no allocation | cost varies with length; per-call allocation; overread; advance wrong |
| caller scalar iteration | O(n) full scan | O(1) extra, no allocation | superlinear; step 0/>len; per-scalar allocation |
| `utf8ScalarLen`/`utf8Encode` | O(1) comparisons / 1-4 stores | O(1) extra; no allocation | length-dependent; write on invalid; wrong bytes |
| JSON `jsonHexVal`/`jsonU4`/`jsonEscapeScalar` | O(1) per call (4/12 bytes) | O(1) extra, no allocation | cost grows with document; overread; allocation |
| String/StringView drop | unchanged: view own O(1), owner last ref O(24+len) under `talmaRcDebug=1` | unchanged | view drop grows with owner len while live; debug=1 flat |
| `formsUseS3` scan | O(S), O(1) | O(1) | superlinear or missed s3 program |
| conditional `utf8Prelude` parse/merge | O(P + F*S)=O(S) fixed P,F | O(P+F) | superlinear compile or duplicate extern |
| `isBuiltin`/`tcBuiltin`/`emitBuiltinDispatch`/`collectRefs`/`paramEscapesFix`/`crwTerm` | O(1) per node/call | O(1) | per-node cost superlinear |
| `main` s3 branch | O(1) extra over O(S) scan | O(1) | non-s3 path perturbed |

M9b: view own drop O(1) (extent 40, 8-aligned); owner String last-ref drop
O(24+owner_len) under shipped `talmaRcDebug=1`. M9a general `talmaPoison`
byte-tail fix deferred; String copyValid uses aligned extent + s1 tail poison.
No new cell/type/drop walker was introduced.

## Gate results

Command `bash talma_s3/check-step.sh` exits 0 with final line `all checks passed
(.clif size: 904689 bytes)`. Inherited gates 1-24, R1/R2/T22/T23, P1a F0-F7,
P1b F0-F8, `(s1-model)` (6 PASS, 3 rule-drops), s1 G1-G10, s2 V1-V14 all pass
unmodified; inherited sed targets still match. New gates:

- **(s3-model)** spliced `json_escape_s3.talma` compiles/runs exit 0.
- **U1** validator matrix passes (model cases, F1 80 80 80/U+40000 valid,
  F4 8F BF BF and F0 90 80 80 and noncharacters and NUL/empty accepted; every
  F5..FF lead, F1..F3 wrong continuation/truncation, F4 wrong b3 continuation
  and n=3 truncation, F4 90 80 80, overlong/surrogate/truncation rejected);
  F4-bound fault `(icmpLe b1 143)->(icmpLe b1 191)` makes the F4 90 80 80
  rejection fixture fail.
- **U2** wrappers/boundaries pass (negative n/no-read, split view independent,
  `i=i64max`/`-1`/near-end -1, c5-shaped truncation 0); negative-index fault
  makes fixture fail.
- **U3** copyValid valid `MFLB 1 1 0 26`, empty `1 1 0 24`, invalid exits 137
  with only raw `1 2` allocation (no String alloc/copy), neg/big exit 136;
  skip-validation fault no longer exits 137 with raw-only allocation.
- **U4** decode packed values (including F1 80 80 80/U+40000 = 2097156)/NUL/
  advance/boundaries/split views/truncated branches pass; F4 decode fault makes
  u4_decode fail.
- **U5** String/View iteration count/sum/invalid pass; ASCII-advance fault
  `(1 -> 2)` makes u5_iter fail.
- **U6** scalar length/encode matrix/bytes/noncharacters/invalid-no-write pass;
  scalar-range fault `sc<0` removal makes u6_encode fail.
- **U7** JSON c6-equivalent/bounds matrix passes (including `at=i64max`,
  negative at/n, short remaining 4/6/12 -> -1); json_parse_only interposer
  `0 0 0 0`; jsonU4 remaining-bound fault makes json_escape_s3 fail.
- **U8** inherited model corpus counts preserved (6 PASS/3 drops); lone-low
  library rule-drop fault makes c6-equivalent fail.
- **U9** s3-only program compiles/runs and has all eight helpers; s2 view-only
  and non-view child emits byte-identical to s2 parent; injectUtf8Prelude-off
  fault causes failure (compile/assemble or run nonzero).
- **U10** gate5 same, gate8 green, 24c/24d/24e byte-identical, token scan zero,
  own `.clif` 0 s1/s2/s3 prelude functions, 21 inherited sed target literals
  present + exact V10 indented line; forced usesS3=1 fault injects s3 prelude
  into compiler `.clif`.
- **U11** u11_pure `0 0 0 0`, u11_decode_pure literal-only `1 1 0 27`,
  json_parse_only `0 0 0 0`, copyValid `1 1 0 26`; crwTerm stringCopyValid
  result-type fault leaks LIVE>0.
- **U12** valgrind-3.25.0 `--leak-check=full --error-exitcode=99` on u1_valid,
  u12_trunc, u11_decode_pure, u12_iter, u3_copy_ok, json_escape_s3: all `ERROR
  SUMMARY: 0 errors from 0 contexts`; rem-bound fault `(icmpLt rem 2) -> false`
  makes u12_trunc fail.
- **U13** utf8_ops/json_escape_ops outputs equal across Talma/C-O0/C-O2/Rust,
  raw control matches utf8_ops, utf8_ops interposer `3 3 0 400088`; decode
  advance fault no longer matches peer output.

## Benchmark summary

Command `bash talma_benchmarks/strings/run.sh` (seed `talma_s3/frozen.clif`,
904689 bytes, sha256 above; quiet check; best-of-9; 32 GB vmem / 60 s run caps;
4 GB compile cap; instrument floor 0.001585 s; full conditions/limits in
`talma_s3/RESULTS.md`).

- `utf8_ops` Talma medians: 0.001570 s at 200000 bytes, 0.007756 s at 2000000,
  0.064218 s at 20000000; T/C-O2 1.00x, 2.10x, 2.00x; T/Rust 0.97x, 2.10x,
  2.00x; output equality at all sizes.
- `json_escape_ops` Talma medians: 0.003668 s at 200000 escapes, 0.031966 s at
  2000000, 0.264468 s at 20000000; T/C-O2 0.97x, 2.02x, 2.31x; T/Rust 1.00x,
  2.02x, 1.61x; output equality at all sizes.
- Raw decode control (both fixtures run `bytesValid` + `stringCopyValid` and
  free base; validation/construction held fixed): delta 4,300,018 / 43,000,021 /
  430,000,040 instructions at 200k/2M/20M = 21.500/21.500/21.500 per byte =
  53.750/53.750/53.750 per scalar (pattern 10 bytes/4 scalars), constant;
  raw/helper wall 1.00x, 0.99x, 1.00x. This isolates `utf8DecodeAt` helper-call
  emission against raw decode; the wall ratio is near 1.0 at all sizes.
- perf stat at largest utf8_ops size: cycles 265288719, instructions 1450073692,
  cache-misses 82737, branch-misses 3918. perf record failed under host
  perf_event restriction (`Failure to open event 'cpu/cycles/Pu'`).
- Interposer (`M F LIVE BYTES`): u11_pure `0 0 0 0`; json_parse_only
  `0 0 0 0`; u11_decode_pure `1 1 0 27`; u3_copy_ok `1 1 0 26`; utf8_ops and
  utf8_ops_raw `3 3 0 400088`; json_escape_ops `3 3 0 1200068`.
- Peak RSS at 20M: utf8_ops Talma 40356 KiB (C-O0 40416, C-O2 40420, Rust
  41164); json_escape_ops Talma 118620 KiB (C-O0 119192, C-O2 118940, Rust
  119508).
- Valgrind: 6 fixtures `ERROR SUMMARY: 0 errors from 0 contexts`.
- M9b observations: view_drop_live medians 0.003695/0.003673/0.003675 s at
  n=16/256/4096 (flat, near 0.0036 process loop); view_drop_last medians
  0.001597/0.001588/0.007779 s (16/256 near floor; 4096 above; fixture includes
  O(n) stringCopy so it does not isolate poison).

## Deviations from the charter or proposal

1. `PROPOSAL.md` was not edited; the eight builtins, eight helpers, prelude,
   library, bounds, and JSON layering match the cleared design.
2. U1/U4 fault arms use the F4 upper-bound mutation
   `(icmpLe b1 143)->(icmpLe b1 191)` (U1's named correction; also fails U4's
   F4 90 80 80 decode case). U2 uses negative-index bounds removal; U6 uses
   scalar-negative check removal; U3 skips validation; U5 changes ASCII advance
   length 1->2; U7 mutates the library's `(isub n at) < 4` guard to false; U8
   removes the lone-low rejection; U9 disables `injectUtf8Prelude`; U10 forces
   `usesS3=1`; U11 changes the `crwTerm` stringCopyValid name to `biViewLen`;
   U12 forces `(icmpLt rem 2)` false; U13 reuses U5's advance-fault compiler.
3. U12 valgrind uses clean fixtures (u1_valid, u12_trunc, u11_decode_pure,
   u12_iter, u3_copy_ok, json_escape_s3). Direct String literals in argument
   positions in u2_wrappers/u4_decode produce definite-lost literal cells
   under valgrind (7/14 blocks); those fixtures remain functional gates, while
   the clean fixtures bind literals so s3 reject/truncation/iteration/JSON/
   copyValid paths are checked with zero errors. Observed inherited literal
   temporary behavior, not introduced by s3, recorded below.
4. `u11_pure` tests validation/scalarLen/encode with a writable static `bytes`
   output buffer and no String literal, so interposer reads `0 0 0 0`.
   `u11_decode_pure` shows the only allocation is the fixture's literal String
   cell `1 1 0 27`; decode adds none. `json_parse_only` shows JSON parse/join
   adds none.
5. `talma_benchmarks/strings/run.sh` is repointed to s3 workloads (utf8_ops,
   utf8_ops_raw, json_escape_ops) and writes `talma_s3/RESULTS.md`; as with s2,
   prior RESULTS.md files are left unchanged. `talma_benchmarks/strings/README.md`
   describes the new workloads and seed selection.
6. `utf8_ops_raw.talma` main returns the fold result from an inner `let s` so the
   String cell is dropped before output; interposer then records `3 3 0 400088`.

## Tracked findings for the ledger

- F1 lexer `errNonAscii` unreachable: unchanged, unfixed (s3 validation is
  runtime in `utf8Prelude`).
- M9a general `talmaPoison` byte-tail fix: deferred; String copyValid uses s1
  aligned extent + tail; view extent 40 aligned.
- M9b poison cost: owner last-ref drop O(24+owner_len); view own drop O(1);
  debug=0 build not shipped; s3 adds no cell/drop.
- Scan conservatism: `formsUseS3` scans exactly the eight builtin names; false
  positives add utf8Prelude harmlessly; false negatives need a new surface
  spelling/list update. `formsUseString`/`formsUseView` unchanged.
- Long-as-universal bridge: inherited; normal pointer/i64 bridge used by JSON
  library `p i64` with `iadd`/`loadI8`; s3 fixtures do not rely on
  i64/String/StringView confusion.
- G10 fault algebra: unchanged; StringView->0 removes accessor inc and drop
  field; inherited s2 V9 shape-safe fixture remains.
- G5 valgrind host condition: local/U12/RESULTS run valgrind 3.25.0; CI skips
  valgrind fixtures when valgrind absent (U12 prints an explicit info skip).
- A7 length sensitivity: with validation and construction held fixed
  (`bytesValid` + `stringCopyValid` in both fixtures), `utf8DecodeAt` helper
  call emission measures constant 53.75 instructions/scalar (21.50 instructions/
  byte) delta vs raw decode; raw/helper wall 1.00x/0.99x/1.00x. Instrument
  limits: perf stat counts full process startup, wall includes process start,
  and neither isolates microarchitecture effects.
- View `type_tag=0` unread; boundary-aware views deferred; view reuse/transmute
  excluded; inline `viewByte` deferred.
- F3 data-without-malloc latent crash: s3 fixtures declare extern malloc when
  they use malloc/data (no new `(data ...)` form added); F2 arbitrary invalid
  bytes built at runtime with storeI8 into malloc; valid UTF-8 literals only
  (invalid literals rejected by s1 lowering).
- perf record unavailable on host due perf_event restrictions; perf stat
  instructions:u and full event set measured.
- Direct String-literal arguments in argument positions: observed definite-lost
  literal String cells under valgrind on u2_wrappers (7 blocks) and u4_decode
  (14 blocks); clean s3 fixtures bind/drop literals. This is inherited literal
  lowering/temporary behavior, not changed by s3; falsifier: a clean fixture
  binding the same literals drops them flat (u11_decode_pure/u12_iter).
- Validator error channel/`Result`: predicates 0/1, decode returns packed/-1,
  encode/scalarLen 0, `stringCopyValid` trap 136/137; phase 1 item 3 may add a
  non-trapping Result constructor; predicates/traps remain.
- JSON escape error reporting without `Result`: `jsonEscapeScalar` returns -1
  for malformed/truncated/lone-surrogate escapes; richer kind deferred.
- Noncharacters/normalization/collation: RFC 3629 noncharacters accepted by
  s3; `bjq` policy/normalization/collation deferred.
- Grapheme cluster segmentation: out of arc; scalar iteration extensible later.
- `stringCopy` API reconciliation: raw unchecked constructor retained for
  inherited fixtures/benchmarks and internal use; boundary code uses
  `stringCopyValid`/predicates; future rename/annotation outside s3.
- Scalar representation/iteration: packed i64 return avoids per-scalar
  allocation; `Utf8Iter`/surface `Char` type not needed in s3.
- Boundary-aware slicing: deferred as library over scalar iteration; no
  representation change; `bjq` needs decide if indexed boundary lookup earned.
- Split fallback: s3a/s3b named in PROPOSAL §1; implementation delivered as
  one PR matching the recommended bound. `talma_strings/ARC-PROPOSAL.md` and
  `talma_strings/model/**` are unedited.
