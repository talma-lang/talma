# talma_s2 freeze-readiness — non-copying byte views over String

Built, self-hosting, gates V1-V14 green from the s1 seed, with all inherited
gates green. This is the as-built record for the cleared shape in
`talma_s2/PROPOSAL.md`.

- Source: `talma_s2/src/compiler.talma` (copy of `talma_s1/src/compiler.talma`
  with the s2 edits).
- Parent seed: `talma_s1/frozen.clif`, 862819 bytes, sha256
  `59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d`.
- Frozen seed: `talma_s2/frozen.clif`, 878773 bytes, sha256
  `947ba71dc86c95963b63444ea18bdb86c8df07c371443aaff5894fad401ad39d`.
- Bootstrap: `talma_s1/frozen.clif` -> P emits the s2 source -> `clif_A`; A
  emits it -> `clif_B`; B emits it -> `clif_C`; gate (8) requires
  `clif_B == clif_C`. `talma_s2/frozen.clif` is the converged child B emit
  and reproduces byte-identically when assembled and run on the s2 source.

## What landed

- **Type name and `CoreType` variant.** `(StringView)` appended after
  `(Noreturn)` in `(data CoreType ...)` (tag 16; existing 0-15 unchanged),
  `tyStringViewName` (`"StringView\0"`), and a seventh `parseTypeIdent` arm
  returning `(prim (stringView))`. No `Type` change; no `vt` entry; no ordinal
  shift.
- **View prelude.** `viewPrelude` holds `talmaStrView`, `talmaViewSlice`,
  `talmaViewByte`, and `talmaDropStringView`, injected only when
  `formsUseView` finds an `SIdent` equal to `StringView`, `stringSlice`,
  `viewSlice`, `viewLen`, or `viewByte`. `strPrelude` is co-injected whenever
  `usesView` is 1 so `malloc` and `talmaDropString` are defined; non-view
  programs keep the s1 emit path byte-identically.
- **40-byte view cell.** `talmaStrView` bounds-checks before side effects, then
  `talmaIncRc s`, `malloc(40)`, header stores `rc=1@0`, `type_tag=0@4`,
  `size=24@8`, `ctor_id=0@12`, payload `owner@16`, `bytes = s+8+off @24`,
  `view_len@32`, returns `base+16`. `talmaViewSlice` checks against parent
  `view_len`, increments the owner String (not the parent view), and stores
  owner, `parent_bytes + off`, and `len`.
- **Four builtins.** `isBuiltin`, `tcBuiltin` (plus new `tcBuiltinTernary`),
  `emitBuiltinDispatch`, and `collectRefs` register `stringSlice`,
  `viewSlice`, `viewLen`, `viewByte`. `viewLen` emits a `load.i64` at payload
  offset 16; `viewByte`/`stringSlice`/`viewSlice` emit direct calls to
  `talmaViewByte`/`talmaStrView`/`talmaViewSlice`.
- **Bounds and traps.** `stringSlice`/`viewSlice` check `off<0`, `len<0`,
  `off>owner_or_parent_len`, `len>remaining` in that order without computing
  `off+len`; trap is `exit 136`. `viewByte` traps on `i<0` or `i>=view_len`,
  else loads `load.i8` at `bytes+i`, sign-extends, and masks with 255.
- **RC and drop.** `tyIsDropTracked` returns 1 for `Prim(StringView)` (nested
  `tagPrim` then `tagStringView` alongside `tagString`); `buildDropCall` selects
  `talmaDropStringView` (length 19); `crwTerm` returns `(prim (stringView))`
  for `stringSlice`/`viewSlice`; `paramEscapesFix` adds the four view builtins
  to `paramEscapesFixArgsBorrow`. `talmaDropStringView` decrements the view rc,
  on last view ref calls `talmaDropString` on the owner, then
  `talmaFree (isub p 16) 40`. View extent 40 is a multiple of 8, so the shared
  `talmaPoison` runs five 8-byte stores in bounds and needs no tail loop.
- **Emit lowering.** `cwTy` tests `tagString` and `tagStringView` before the
  match and renders both as `i64` (no `(StringView)` match token);
  `typeToEmitTag` maps `Prim(StringView)` to `tagLong`; `cwAnyTy`,
  `cwiCoerceFromI64`, and `bindParamVidsGo` route through those helpers without
  edits. `rcPrelude` and `strPrelude` are byte-identical to s1.

## Fixed-point evidence

**Declared blind.** Token scan of `talma_s2/src/compiler.talma` after stripping
comments and strings gives `String 1` and `StringView 1` (the `(data CoreType
...)` form at `:716`, with `(String)` at `:720` and `(StringView)` at `:721`,
removed by `expandDataDecls`), and zero for `stringCopy`, `stringLen`,
`stringByte`, `stringSlice`, `viewSlice`, `viewLen`, `viewByte`, `talmaStrView`,
`talmaViewSlice`, `talmaViewByte`, `talmaDropStringView`. `stringView` (the
synthesized CoreType constructor) appears at `parseTypeIdent` (`:2675`),
`crwTerm` (`:5963`), and `tcBuiltin` (`:6858-6867`) positions and is not in
the view scan list.

- Gate (5) `clif_A == clif_B`: `same`.
- Gate (8) `clif_B == clif_C`: hard gate passed; final line
  `all checks passed (.clif size: 878773 bytes)`.
- Compiler own `.clif` prelude function counts: view helpers 0, string helpers 0.
- Inherited gates 24c/24d/24e byte-identity parent==child all pass.

## Asymptotic analysis (as built)

| feature or pass | derived time | derived space | falsifier |
|---|---|---|---|
| `stringSlice` | O(1): four signed compares, `talmaIncRc`, `malloc(40)`, header/payload stores | 40 bytes | construction time or requested bytes grows with len |
| `viewSlice` | O(1): four checks, owner inc, `malloc(40)`, pointer add | 40 bytes | cost grows with parent length/depth |
| `viewLen` | O(1): one `load.i64` at offset 16 | 0 extra | instruction reads bytes or varies with len |
| `viewByte` | O(1): two compares, branch to exit 136, load.i8, sextend, mask; direct helper call | 0 extra | access cost varies with len or OOB returns |
| view drop, view rc>1 | O(1): one `talmaDecRc` | 0 extra | cost varies with owner length while rc>1 |
| view drop, view rc==1, owner live | O(1): view free extent 40 (5 poison words) + owner dec | 0 extra | cost grows with owner length while owner live |
| view drop, last owner ref (shipped `talmaRcDebug=1`) | O(24 + owner_len): owner poison walk + tail + free | 0 extra | flat in owner length with debug=1 or superlinear |
| last owner drop with `talmaRcDebug=0` | O(1) | 0 extra | grows with owner length in that build |
| `formsUseView` scan | O(S), O(1) | O(1) | superlinear scan or missed view program |
| conditional `viewPrelude` parse/merge | O(P+F*S)=O(S) fixed P,F | O(P+F) | superlinear compile or duplicate extern |
| `parseTypeIdent`, `cwTy`/`typeToEmitTag`, `tyIsDropTracked`, `buildDropCall` | O(1) each | O(1) | scans type table/program |
| `crwTerm` TBuiltin / `paramEscapesFix` / `collectRefs` / `tcBuiltinTernary` / `emitBuiltinDispatch` / `isBuiltin` | O(1) per node or call | O(1) | per-node cost superlinear |
| `main` view branch | O(1) extra over O(S) scan | O(1) | non-view path perturbed |

M9b qualification: the view cell's own free is O(1) fixed 40; the last owner
reference drop is O(24 + owner_len) under the shipped `talmaRcDebug=1`.
M9a general `talmaPoison` byte-tail fix remains deferred; view extent 40 is
8-aligned so no tail handler is needed, while owner strings still use the s1
aligned extent plus tail byte poison.

## Gate results

Command `bash talma_s2/check-step.sh` exits 0 with final line
`all checks passed (.clif size: 878773 bytes)`. Inherited gates 1-24,
R1/R2/T22/T23, P1a F0-F7, P1b F0-F8, s1 model step (6 PASS, 3 rule-drops), and
s1 G1-G10 all pass; inherited s1 sed targets G7/G8 and the unchanged targets
still match. New V1-V14 all pass both arms:

- V1 fixed point/blind scan and prelude absence; usesView=1 fault injects view
  prelude into compiler `.clif`.
- V2 layout `1 0 24 0 2 0 0`; size 24->16 fault changes output.
- V3 full/empty/multibyte valid; negative/over/overflow traps exit 136; trapped
  slice interposer MALLOC=1 BYTES=27 (no view alloc/inc); bounds fault no
  longer exits 136.
- V4 C3 A9 41 slice gives len 2 bytes 169,65; OOB 4 cases exit 136; byte-bound
  fault no longer 136; viewLen offset 16->8 fault fails fixture.
- V5 nested/view-of-view/empty/overlap/parent-drop pass; bounds traps 136;
  child-bytes-offset fault fails fixture.
- V6 view construction adds 40 bytes per view independent of n=16/256/4096
  (delta 80 for two views); malloc-size fault changes delta.
- V7 owner-live read valid/flat `MFL 2 2 0`; native view/owner poison reads
  0xAA; sharing balanced 0/fault 135; owner-inc, owner-drop, and view-free
  faults all fire.
- V8 parent/owner dropped while child live flat `3 3 0`; overlap flat `3 3 0`;
  viewSlice owner-inc fault fails child read.
- V9 StringView field `%talmaDropW` calls `talmaDropStringView`, field flat
  `3 3 0`, parameter borrow flat `2 2 0`; StringView->0 isHeapTypeName fault
  leaks LIVE > 0.
- V10 let-bound/returned view flat `3 3 0`; crwTerm result-type fault leaks.
- V11 view-only/no-supply compile; non-view child emit == s1 parent emit and
  has no prelude; injection fault fails compile with unknown function.
- V12 view transmute has 0 store.i64/flat; view-param recursion self-calls 1
  (not unrolled); tagDataType guard removal produces stores or value failure.
- V13 native view/owner poison reads; valgrind memcheck 0 errors on
  view_owner_live, view_nested_owner, view_field, view_ops; view extent
  40->24 fault fails native read beyond 24.
- V14 view_ops Talma/C-O0/C-O2/Rust stdout equal; interposer M=5 view delta 80;
  malloc-size fault changes delta.

## Benchmark summary

Command `bash talma_benchmarks/strings/run.sh` (seed
`talma_s2/frozen.clif`, 878773 bytes, sha256 above; quiet check; best-of-9;
32 GB vmem/60 s run caps, 4 GB compile cap; instrument floor 0.001592 s; full
conditions and limits in `talma_s2/RESULTS.md`).

- `view_ops` Talma medians: 0.001628 s at 200000, 0.007732 s at 2000000,
  0.064193 s at 20000000; T/C-O2 1.03x, 2.10x, 2.01x; T/Rust 1.01x, 2.09x,
  2.00x. Output equality held at all sizes.
- No-copy interposer: view requested bytes delta 80 (2 views x 40) at
  n=16/256/4096; `view_ops` at n=200000 records `5 5 0 400168`.
- View byte access vs raw-load control: delta 21.753 / 21.750 / 21.750
  instructions/byte at the three sizes (constant); wall raw/view 1.02x, 1.00x,
  0.50x. `viewByte` uses the `talmaViewByte` helper call and inherits the A7
  length-sensitivity qualification. perf stat at largest size:
  cycles 175574082, instructions 776074663, cache-misses 175975,
  branch-misses 3317. perf record failed under host perf_event restrictions
  (`Failure to open event 'cpu/cycles/Pu'`), recorded as an instrument limit.
- M9b observations: `view_drop_live` medians flat 0.003685 / 0.003678 /
  0.003678 s at n=16/256/4096; `view_drop_last` medians 0.001580 / 0.001591
  (floor-influenced) / 0.007778 s, with the note that last-owner fixture also
  includes O(n) stringCopy and does not isolate poison from copy.
- Peak RSS (KiB) at 20M: Talma 40420, C-O0 40676, C-O2 40904, Rust 41232.
- Valgrind `valgrind-3.25.0 --leak-check=full --error-exitcode=99` on
  `view_owner_live`, `view_nested_owner`, `view_field`, `view_ops`: all
  `ERROR SUMMARY: 0 errors from 0 contexts`.

## Deviations from the charter or proposal

1. `viewPrelude` helper parentheses were corrected during implementation
   before freeze (string/talma bodies balanced; design unchanged).
2. `talma_benchmarks/strings/run.sh` for s2 measures the view workload,
   raw-load control, no-copy interposer, M9b drop loops, and valgrind; it no
   longer re-measures the s1 `str_ops`/`wc_str`/A7 shape rows. Prior s1 results
   and the pre-feature baseline remain unchanged.
3. `view_drop_last` cannot isolate the M9b poison free from the O(n)
   `stringCopy` in the same loop under the shipped runtime; the measured table
   is labelled as an observation with that instrument limit, while the O(24+n)
   claim remains derived in the proposal/asymptotics.

## Tracked findings for the ledger

- F1 lexer `errNonAscii` unreachable: unchanged, unfixed.
- M9a general `talmaPoison` byte-tail fix: deferred; view extent 40 aligned,
  owner uses aligned extent + tail.
- M9b poison cost: owner last-reference drop O(24+owner_len); view own drop
  O(1); debug=0 build not shipped.
- `usesString`/`usesView` scan conservatism: view scan names exactly
  `StringView`, `stringSlice`, `viewSlice`, `viewLen`, `viewByte`.
- Long-as-universal bridge: inherited; admits i64/StringView cross-use; not
  relied on by fixtures.
- G10 fault algebra: StringView->0 in isHeapTypeName removes accessor inc and
  drop field; V9 uses a shape-safe fixture for LIVE > 0.
- G5 valgrind host condition: local runs execute memcheck; CI skips when
  valgrind absent.
- A7 length sensitivity: `viewByte` helper-call emission inherits; raw-load
  control measured at constant 21.75 instructions/byte.
- View `type_tag = 0` unread; boundary-aware views deferred to s3; view
  reuse/transmute excluded; inline `viewByte` deferred with raw-control test.
- F3 data-without-malloc latent crash remains; s2 fixtures declare extern
  malloc on data forms.
- perf record unavailable on this host due perf_event_paranoid; perf stat
  instructions:u and full event set measured.
