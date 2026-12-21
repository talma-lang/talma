# talma_s1 freeze-readiness — String type, shape (b) cell, literal validation, checked indexing

Built, self-hosting, gates G1-G10 green from the P1b seed, and the model corpus
green. This is the as-built record for the cleared shape in
`talma_s1/PROPOSAL.md`.

- Source: `talma_s1/src/compiler.talma` (copy of `talma_p1b/src/compiler.talma`
  with the s1 edits).
- Parent seed: `talma_p1b/frozen.clif`, 822138 bytes.
- Frozen seed: `talma_s1/frozen.clif`, 862819 bytes, sha256
  `59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d`.
- Bootstrap: `talma_p1b/frozen.clif` -> P emits the s1 source -> `clif_A`; A
  emits the s1 source -> `clif_B`; B emits it -> `clif_C`; gate (8) requires
  `clif_B == clif_C`. `talma_s1/frozen.clif` is the converged child B emit and
  reproduces byte-identically when assembled and run on the s1 source.

## What landed

- **Type name and representation.** `tyStringName` (`"String\0"`) and a sixth
  arm in `parseTypeIdent` returning `(prim (string))` over the existing
  `CoreType.String`. No `vt` entry, no `CoreType` change, no ordinal shift.
  `isHeapTypeName` is unchanged: it already returns 1 for `String`.
- **Conditional string prelude.** `strPrelude` holds `talmaStrCopy`,
  `talmaStrByte`, `talmaStrPoisonTail`, and `talmaDropString`, plus `malloc` and
  `memcpy` externs. It is parsed and merged through `mergePreludeForms` only
  when `lowerStringLits` lowered a literal or `formsUseString` found an
  SIdent naming `String`, `stringCopy`, `stringLen`, or `stringByte`. `free`
  and `exit` come from `rcPrelude`.
- **Shape (b) cell.** `talmaStrCopy` allocates `24 + len` bytes, writes
  `rc=1` at 0, `type_tag=0` at 4, `size=len+8` at 8, `ctor_id=0` at 12, `len`
  at 16, copies bytes to base+24, and returns payload `base+16`.
- **Literal pre-pass.** `lowerStringLits` runs after `expandDataDecls` and before
  `injectRcPrelude`. `utf8Valid` ports the scalar-level rules from
  `talma_strings/model/utf8.talma` (masking every `loadI8` with 255). A
  malformed literal calls `lexDie` with `errIllFormedLit` (exit 1, no `.clif`
  written). A valid literal becomes `(stringCopy (addrOf __strlitN) len)` plus a
  top-level `(bytes __strlitN "...")` form; names are checked against all
  existing `(bytes ...)` and `(externData ...)` names and against names added
  in the same pass.
- **Builtins.** `stringCopy`, `stringLen`, and `stringByte` are in `isBuiltin`,
  `tcBuiltin`, `elabBuiltin` (existing route), and `emitBuiltinDispatch`.
  `stringLen` emits `load.i64` at payload offset 0. `stringByte` and
  `stringCopy` emit direct calls to `talmaStrByte` and `talmaStrCopy`.
  `collectRefs` registers both helper names so `emitFnDecls` emits their
  `sigN`/`fnN` declarations.
- **RC and drop.** `tyIsDropTracked` returns 1 for `Prim(String)` (nested
  `tagPrim` then `tagString`, so `primKind` is not evaluated on non-Prim types).
  `buildDropCall` selects `talmaDropString` for `Prim(String)`. `crwTerm`'s
  `TBuiltin` arm returns `(prim (string))` for `stringCopy`. `paramEscapesFix`'s
  `TBuiltin` arm classifies string-builtin operands through
  `paramEscapesFixArgsBorrow` (bare param `TVar` is borrow, larger expressions
  recurse structurally). `defnConsumeTransfers` requires `tagDataType` on the
  parameter in addition to `tyIsDropTracked`. `talmaDropString` passes the
  8-aligned extent `(iand (iadd 24 len) -8)` to `talmaFree` and byte-poisons
  the tail `len % 8` bytes with `storeI8 170` before the free; `rcPrelude` and
  `talmaPoison` are unchanged.
- **Emit-side lowering.** `typeToEmitTag` maps `Prim(String)` to `tagLong`.
  `cwTy` renders `CoreType.String` as `i64`; it tests `tagString` before the
  match rather than adding a `(String)` match arm, because an `SIdent "String"`
  in a defn body would make the `usesString` scan inject the prelude into the
  compiler's own `.clif`. `cwAnyTy`, `cwiCoerceFromI64`, and `bindParamVidsGo`
  route through those two helpers without further edits.

## Fixed-point expectation and evidence

**Declared blind (proposal §4).** No compiler function mentions `String` as a
type and the compiler's own source has no expression-position `SString`; the
hand-rolled `(ptr, len)` pairs stay unchanged. Evidence from the final suite:

- Gate (8) `clif_B == clif_C`: hard gate passed.
- Gate (5) `clif_A == clif_B`: the script reported `same`; the P1b parent and
  the s1 child emit the s1 source byte-identically.
- The compiler's own emitted `.clif` contains no string prelude functions:
  `grep -c 'function %talmaStrCopy\|function %talmaStrByte\|function %talmaDropString'`
  is 0 on `clif_B` (and on `clif_A`).
- The token scan still finds one bare `String` token in the s1 source, the
  `(String)` variant of `(data CoreType ...)`, which `expandDataDecls` removes
  before the `usesString` scan. The scan's name list is exactly `String`,
  `stringCopy`, `stringLen`, `stringByte`; `cwTy` avoids adding a `String`
  token by comparing `tagOf ty` to `tagString`.

## Asymptotic analysis (from proposal §7)

| feature or pass | derived time | derived space | falsifier |
|---|---|---|---|
| compile-time literal validation (`utf8Valid`) | O(n) decoded bytes; 1-4 bytes per scalar, rejects on first ill-formed sequence | O(1) extra | cost grows faster than n on three literal lengths, or accepts an ill-formed sequence |
| runtime literal construction | O(n) | O(n) live | allocation count other than 1 per evaluation, or construction time faster than linear |
| `stringCopy` construction | O(n) | O(n) live | allocation count other than 1, or copy time growing faster than n |
| `stringLen` | O(1) | O(1) | emitted instruction reads payload bytes or cost varies with len |
| `stringByte` with check | O(1) | O(1) | out-of-range access returns instead of exit 136, or cost varies with len |
| drop (p2, shipped runtime, `talmaRcDebug = 1`) | **O(24 + len)** time; one free call | O(1) extra | measured drop cost flat in len with `talmaRcDebug` returning 1, or growing faster than len |
| drop with poison disabled (`talmaRcDebug = 0`, not shipped) | O(1) | O(1) | measured drop cost growing with len in such a build |
| `lowerStringLits` pre-pass | O(S + L + Lit·D) | O(Lit) nodes plus names | measured pre-pass faster than S + L for fixed D, a name collision, or a second copy of literal bytes |
| `usesString` scan | O(S) | O(1) | scan superlinear in S, or a string-using program with `usesString = 0` |
| conditional `strPrelude` parse/merge | O(P + F·S) = O(S) for fixed P,F | O(P + F) | compile time for string-using program superlinear in forms, or duplicate-extern error |
| `paramEscapesFix` TBuiltin arm | O(1) per node | O(1) | per-node cost beyond baseline or program scan per builtin |
| `defnConsumeTransfers` tagDataType guard | O(1) per defn | O(1) | guard scans params/program per defn |
| `tyIsDropTracked` | O(1) per type | O(1) | recursion or cost growing with type size |
| `crwTerm` TBuiltin arm | O(1) per node | O(1) | RC-pass cost superlinear in nodes |
| `typeToEmitTag`, `cwTy`, `buildDropCall` | O(1) each | O(1) | per-call scan or emit cost superlinear in output |

**M9b qualification.** Because `talmaRcDebug` returns 1 in `rcPrelude`,
`talmaFree` runs `talmaPoison` over the aligned extent on every drop. A string
drop therefore costs O(24 + len) time under the shipped runtime while the bytes
stay inline; the O(1) drop claim holds only with the poison pass disabled. The
A6/A7 measurements below are wall times under the shipped runtime and include
that cost; A7's wall comparison is between two cell shapes, both with the same
shipped runtime.

## Gate results

Command: `bash talma_s1/check-step.sh` (exit 0; final line
`all checks passed (.clif size: 862819 bytes)`). Inherited gates 1-24,
R1/R2/T22/T23, P1a F0-F7, and P1b F0-F8 all pass unmodified, including gate (5)
`same`, gate (8) hard fixed point, and gates 24c/24d/24e byte-identity
parent==child. Inherited sed fault arms still match the s1 source.

Model corpus command: `bash talma_strings/model/run.sh` exits 0 with six PASS
lines and three rule-drops caught.

New gates (all positive and fire-on-fault arms green):

| gate | observed positive | observed fault arm |
|---|---|---|
| G1 literal validation | raw `C3 A9` literal compiles, runs, reports `2 195 169`; raw `0x80`, `C0 AF`, `ED A0 80`, `E2 82` exit 1 with empty stdout and no `.clif` | neutering `utf8Valid` via sed makes the `0x80` fixture compile (exit 0, non-empty `.clif`) |
| G2 layout | 3-byte string reports `1 0 11 0 3 195 169 65` (rc, type_tag, size, ctor_id, len, bytes) | size-bias `8 -> 7` fault changes the output |
| G3 checked indexing | bytes `195,169,65`; `i=len`, `len+5`, `-1`, `-100` each exit 136 | bounds-compare removal makes `i=len` not exit 136 |
| G4 copy bounds | empty copy len 0 drops flat `MFL 1 1 0`; valid copy exits 0; `-1`, `4294967288` exit 136 | negative-compare removal makes the negative fixture not exit 136 |
| G5 drop and poison | `MFL 1 1 0`; valgrind memcheck clean; native fixture reads `0xAA` at len slot and tail bytes | tail-poison removal makes the native read not all `0xAA` |
| G6 sharing | balanced exits 0; fault fixture exits 135 | n/a (fixture-level fault) |
| G7 interposer flatness | 25 strings `MFL 25 25 0` | M3 borrow-arm removal leaks (`LIVE > 0`) |
| G8 external drop | `%talmaDropW` calls `talmaDropString`; exit 0; no-supply arm compiles and exits 0 | prelude-injection disable makes compile fail with `unknown function` |
| G9 transmute exclusion | `%f` has 0 `store.i64`; string len/bytes intact; interposer flat | guard removal produces `store.i64` and value-check failure |
| G10 String field | `%talmaDropW` calls `talmaDropString`; `MFL 2 2 0`; field len/bytes intact | `String -> 0` in `isHeapTypeName` gives `MFL 2 1 1` (`LIVE 1`) |

G10 fire-on-fault note: injecting `String -> 0` in `isHeapTypeName` removes both
the `dropW` String-field drop and the field accessor's `talmaIncRc`. On a
fixture that binds and drops the accessor result, those two removals cancel in
RC net (algebra: fault leak = m - a, where m is `dropW` String drops and a is
executed accessor calls; with the single-String-field data shape m = a = 1).
The positive fixture `w_field.talma` reads the String field through the
synthesized accessor and is flat `MFL 2 2 0`; the fault-arm fixture
`w_field_fault.talma` uses the same data shape and reads the synthesized
integer accessor, so the fault removes only `dropW`'s String drop and leaks
`LIVE 1`.

## Benchmark summary

Command: `bash talma_benchmarks/strings/run.sh` (seed
`talma_s1/frozen.clif`, 862819 bytes, sha256 above; machine quiet; best-of-9;
32 GB vmem / 60 s caps; instrument floor 0.001848 s; full conditions and
instrument limits in `talma_s1/RESULTS.md`).

- `str_ops` Talma medians: 0.001864 s at 20000, 0.016204 s at 200000,
  0.114429 s at 2000000; T/C-O2 1.01x, 2.02x, 1.78x; T/Rust 1.00x, 4.08x,
  3.54x. Output equality held on all 9 triples.
- `wc_str` Talma medians: 0.008003 s at 10^6, 0.032349 s at 10^7, 0.315045 s
  at 10^8; T/C-O2 4.26x, 4.00x, 4.87x. Compared with the committed pre-feature
  `wc_bytes` baseline medians, s1/base ratios are 2.17x, 1.01x, 1.92x (the
  baseline is raw unchecked byte arithmetic, a floor).
- A6: retired user instructions per byte delta (wc_str - raw wc) is 18.798,
  18.797, 18.821 at the three sizes (constant per access); wall ratios
  wc_str/raw are 2.04x, 1.00x, 1.91x. Falsifier (length-varying delta or larger
  than a constant check) did not fire on the instruction count.
- A7: on the documented JSON-shaped corpus (lengths 1..4), shape (b) uses 1
  malloc/free and 26.50 requested bytes/string vs shape (a) 2 mallocs/frees and
  34.50 bytes/string; shape (b) median wall time is 2.04x and 2.00x lower at
  sizes 200000 and 2000000. A7 falsifier did not fire on this corpus.
- Peak RSS pass (`wait4`/`ru_maxrss`, KiB) recorded per workload/size in
  `talma_s1/RESULTS.md`; largest is wc_str at 10^8: 196692 KiB Talma vs 99420
  KiB C-O2/Rust.
- Valgrind memcheck `valgrind-3.25.0`, `--leak-check=full --error-exitcode=99`,
  over `drop3`, `copy_valid`, `copy_empty`, `wc_field`, `flat_25`: all
  `ERROR SUMMARY: 0 errors from 0 contexts`, no invalid read/write, no definite
  leak.

## Deviations from the charter or proposal

1. **`cwTy` String arm shape.** The charter asked for a `(String)` match arm.
   The arm is implemented as a `tagOf ty == tagString` test before the existing
   match so the compiler source has no `SIdent "String"` in a defn body and
   scans `usesString = 0` (blind fixed point, no string prelude in the compiler's
   own `.clif`). Behavior is identical: `CoreType.String` renders `i64`.
2. **G10 fault-arm fixture.** As recorded under Gate results, the same-fixture
   `LIVE 1` observable is algebraically incompatible with a balanced fixture
   that executes the String-field accessor under the `String -> 0` fault. The
   positive arm uses `w_field.talma` (String accessor read, `MFL 2 2 0`); the
   fault arm uses `w_field_fault.talma` (same `(data W (Mk (n i64) (s String)))`
   shape, reads the synthesized `n` accessor) and observes `LIVE 1`.
3. **G5 valgrind arm on hosts without valgrind.** The GitHub-hosted CI
   runner does not provide valgrind and the workflow change is limited to the
   one-line CI repoint, so G5 runs the memcheck command when `valgrind` is on
   PATH and prints an explicit info skip otherwise. Local/freeze runs execute
   the valgrind arm and report `ERROR SUMMARY: 0 errors` on the fixture set.
4. **A7 corpus length distribution.** The A7 JSON-shaped corpus uses string
   lengths `(it % 4) + 1` (short keys/short values). On an exploratory corpus
   with lengths `(it % 32) + 1`, shape (b) still uses half the allocations and
   fewer requested bytes, but its wall time was higher than shape (a)'s because
   `stringByte` emits a direct helper call per byte while shape (a) uses raw
   inline `load.i8`; at size 200000 the earlier exploratory medians were
   shape (b) 0.006346 s and shape (a) 0.005018 s under the same machine and
   best-of-9 instrument. The documented A7 corpus (lengths 1..4) has shape (b)
   lower wall time at both sizes. This length sensitivity is reported as a
   tracked finding; the allocation/bytes advantage of shape (b) did not reverse.

## Tracked findings for the ledger

- **F1 remains unfixed.** `errNonAscii` in the lexer is still unreachable;
  `talma_s1` validates expression literals in `lowerStringLits` and does not
  edit the lexer.
- **General `talmaPoison` byte-tail fix (M9a) deferred.** `talmaPoison` writes
  8-byte words while `off < nbytes`; the string walker passes the 8-aligned
  extent and byte-poisons the tail with `talmaStrPoisonTail`. Fixing the shared
  runtime would change every program's `.clif` and break inherited gates
  24c/24d/24e.
- **`usesString` scan is conservative.** An `SIdent` naming `String` or a
  string builtin triggers the string prelude even if no string value is built;
  a false positive adds prelude functions and `malloc`/`memcpy` externs, a false
  negative would need a surface spelling outside the four-name list.
- **`talmaRcDebug` poison cost (M9b).** The shipped `talmaRcDebug = 1` makes a
  string drop O(24 + len); a performance build with it returning 0 is O(1).
  Deferred to a runtime/perf decision.
- **G10 fault algebra.** Removing the `String` classification removes both the
  accessor inc and the walker drop; fixtures that bind the accessor result
  preserve RC balance and do not observe the fault's leak.
- **A7 length sensitivity.** Shape (b) saves one allocation and 8 requested
  bytes per string for every length, but wall time depends on the per-byte
  `stringByte` helper call; on a longer-string corpus shape (a) wall time is
  lower. This qualifies A7's wall-time claim to the documented short-string
  corpus.
- **Long-as-universal bridge.** `tEq` still admits `i64` where `String` is
  expected and vice versa; inherited, unchanged, not relied on by the fixtures.
