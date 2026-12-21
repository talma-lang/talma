# talma_c4 freeze-readiness: ordering (`std/compare`, in-place `std/sort`)

Built and self-hosting from the `talma_c3` seed, with all inherited gates and
the model corpus green. This is the as-built record for
`talma_c4/PROPOSAL.md` and the `talma_c4` row of
`talma_collections/ARC-PROPOSAL.md` §5.1. `talma_c4` is the fourth tier of
phase 1 item 3; `talma_c5` through `talma_c7` remain.

- Source: `talma_c4/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_c3/src/compiler.talma`.
- Parent/frozen seed: `talma_c4/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c3/frozen.clif`.
- Gate command: `bash talma_c4/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 1m39.4s,
  within the unchanged 15-minute CI timeout.
- Gate: `talma_c4/check-step.sh`, 7350 lines, 409279 bytes, mode 755, sha256
  `441b83117633a9d22a4a1f83e19f354e3bf2d4194db62777ab4ac821403648c7`,
  `bash -n` clean.
- Records: `talma_c4/PROPOSAL.md` and this file.
- Library modules (`talma_collections/lib/std/`):
  - `compare.talma`, 49 lines, 1503 bytes, sha256
    `98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3`.
  - `sort.talma`, 108 lines, 3860 bytes, sha256
    `f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60`.
  - `array.talma`, sha256
    `9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c`
    (unchanged from c3).
  - `buffer.talma`, sha256
    `6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4`
    (unchanged from c2).
  - `option.talma`, sha256
    `69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7`
    (unchanged from c1).
  - `result.talma`, sha256
    `35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb`
    (unchanged from c1).
  - `error.talma`, sha256
    `195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38`
    (unchanged from c1).
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `valgrind-3.28.1`; `python3 3.14.11`; seed-built compiler binary
  351832 bytes.

## Baseline verification

```
$ git rev-parse HEAD
367b0de27856835c51dc55f014455c985d712bb8
$ git status --short
(empty before changes)
$ wc -l talma_c3/src/compiler.talma
12153 talma_c3/src/compiler.talma
$ wc -c talma_c3/src/compiler.talma
626062 talma_c3/src/compiler.talma
$ sha256sum talma_c3/src/compiler.talma talma_c3/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_c3/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_c3/frozen.clif
$ wc -c talma_c3/frozen.clif
1104842 talma_c3/frozen.clif
$ ls talma_collections/lib/std
array.talma buffer.talma error.talma option.talma result.talma
$ git ls-tree -r --name-only 367b0de talma_c4
(talma_c4 absent at baseline)
```

`talma_c4/src/compiler.talma` and `talma_c4/frozen.clif` were copied with
`cp` and checked with `cmp -s`; both comparisons exited 0. The old stdlib
hashes from `ARC-PROPOSAL.md` §2.1 and the c1/c2/c3 module hashes are
rechecked inside C1a, C2a, C2d, C3a, C3c, C3d, C4a, C4c, and C4d; all matched.

## Module contract, compile/run, and emitted layout

`talma_collections/lib/std/compare.talma` contains one export form with exactly
`cmpI64`, `cmpBytes`, and `cmpString`, no `use` imports, one source extern
(`exit`), no data declaration, and three private helpers (`cmpByteAt`,
`cmpBytesGo`, `cmpStringGo`). The source has no `malloc`/`free`/`memcpy`
mention. Because `cmpString` uses the existing `stringLen`/`stringByte`
builtins, the emitted standalone clif includes the compiler-injected
string/RC prelude symbols and extern declarations; the compare module has no
data cell and no compare allocation call.

`talma_collections/lib/std/sort.talma` contains one export form with exactly
`sortI64` and `sortBy`, one import `(use "std/array")`, no externs, no data
declaration, and private helpers `sortSetSlot`, `sortI64Sift`, `sortI64Build`,
`sortI64Extract`, `sortBySift`, `sortByBuild`, and `sortByExtract`. The source
uses only `arrLen`, `arrGet`, and `arrSet`; it has no raw backing access and no
`malloc`/`free`/`memcpy`/`exit` mention. Emitted sort module function bodies
(public and private) contain no `malloc` call.

Measured with the seed-built compiler (`talma_c4/frozen.clif` assembled to
`M8`) and both roots `-I talma_collections/lib -I talma_stdlib/lib`:

| check | command condition | observed |
|---|---|---|
| standalone compare compile | `M8 -I talma_collections/lib talma_collections/lib/std/compare.talma` | exit 0, 11825-byte `.clif`, exported `%D$$compare$$cmpI64`, `cmpBytes`, `cmpString` |
| standalone sort compile | `M8 -I talma_collections/lib talma_collections/lib/std/sort.talma` | exit 0, 25838-byte `.clif` (includes imported `std/array`), exported `%D$$sort$$sortI64`, `sortBy` |
| minimal `use_compare` | compile/link/run with both roots | exit 0; under c3-only, old, and empty roots: exit 1 `module not found` naming `std/compare` |
| minimal `use_sort` | compile/link/run with both roots | exit 0; under c3-only, old, and empty roots: exit 1 `module not found` naming `std/sort` |
| compare positive fixture | `compare_positive.talma` | compile exit 0, run exit 0; interposer `MFL 12 12 0`; Valgrind 0 errors |
| `cmp_null_zero` fixture | `cmp_null_zero.talma` | compile exit 0, run exit 0 |
| sort positive fixture | `sort_positive.talma` | compile exit 0, run exit 0; interposer `MFL 90 90 0`; Valgrind 0 errors |
| sort boundary fixture | `sort_boundary.talma` | compile exit 0, run exit 0; interposer `MFL 61 61 0`; Valgrind 0 errors |
| sort empty/one fixture | `sort_empty_one.talma` | compile exit 0, run exit 0; interposer `MFL 6 6 0`; control `sort_empty_one_control.talma` also `MFL 6 6 0`; Valgrind 0 errors |
| comparator traps | 4 `trap_cmpbytes_*.talma` fixtures | each compile exit 0, run exit 136 |

Before-failing diagnostics observed in the scratch roots:

```
$ M8 -I /tmp/c4work/bf_c3only talma_c4/test/use_compare.talma
tier11: talma_c4/test/use_compare.talma:1:1: module not found: module search: std/compare searched: talma_c4/test/ /tmp/c4work/bf_c3only
$ M8 -I talma_stdlib/lib talma_c4/test/use_compare.talma
tier11: talma_c4/test/use_compare.talma:1:1: module not found: module search: std/compare searched: talma_c4/test/ talma_stdlib/lib
$ M8 -I /tmp/c4work/bf_empty talma_c4/test/use_compare.talma
tier11: talma_c4/test/use_compare.talma:1:1: module not found: module search: std/compare searched: talma_c4/test/ /tmp/c4work/bf_empty
$ M8 -I /tmp/c4work/bf_c3only talma_c4/test/use_sort.talma
tier11: talma_c4/test/use_sort.talma:1:1: module not found: module search: std/sort searched: talma_c4/test/ /tmp/c4work/bf_c3only
$ M8 -I talma_stdlib/lib talma_c4/test/use_sort.talma
tier11: talma_c4/test/use_sort.talma:1:1: module not found: module search: std/sort searched: talma_c4/test/ talma_stdlib/lib
$ M8 -I /tmp/c4work/bf_empty talma_c4/test/use_sort.talma
tier11: talma_c4/test/use_sort.talma:1:1: module not found: module search: std/sort searched: talma_c4/test/ /tmp/c4work/bf_empty
```

The c3-only scratch root contains the five c1-c3 modules (`array.talma`,
`buffer.talma`, `error.talma`, `option.talma`, `result.talma`); the old root
contains the eight inherited stdlib modules; the empty root contains no
modules.

**Derived layout and allocation.** `compare` has no data cell; its three
public functions allocate nothing. `sort` has no data cell; its five public
and helper functions allocate nothing. `Array` backing storage and slot values
are unchanged by sort. Falsifier: any allocation in a compare function, any
`malloc` call in an emitted sort function, or a changed `Array` backing pointer
after sorting.

**Bounds, overflow, and stability derivation.** For valid arrays
`0 <= len <= 1152921504606846975` (`maxSlot = 2^60 - 1`), sift-down child index
`2*i + 1 <= 2*maxSlot + 1 = 2305843009213693951 < 2^63`, so signed `i64`
arithmetic does not overflow. The `sortI64`/`sortBy` guard returns the handle
unchanged for a fabricated `len > maxSlot` before arithmetic. Equal comparator
results are unordered; `sort_boundary.talma` checks multiset counts for
comparator `0` and does not assert stable order. Falsifier: an overflowing
child index for a valid array, a crash in the fabricated guard arm, or a
comparator call on `len == 0`/`len == 1` (the empty/one fixture comparators
exit 77/78 if called).

## Gate evidence

`bash talma_c4/check-step.sh` ran from the repository root in 1m39.4s and
exited 0 with the final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, C1, C2, and C3 all passed with the five
recorded module-set list extensions. The C4 block printed:

```
(C4a) c4 modules, contracts, standalone, prior/old hashes, fixtures, before-failing ok
sort_positive MFL: MFL 90 90 0
sort_boundary MFL: MFL 61 61 0
sort_empty_one MFL: MFL 6 6 0
(C4b) sortI64/sortBy/helpers emitted bodies have no malloc call; std/sort has no externs/data
valgrind valgrind-3.28.1 clean on sort_positive (==17925== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on sort_boundary (==17932== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on sort_empty_one (==17939== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
(C4b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind cannot see RC imbalance; poison does not cover raw libc backing stores; comparator closure allocation is caller-side and outside sortI64/sortBy; fixed point is blind to library modules
(C4b fault cmp_i64) fixture failed rc=1 under mutation
(C4b fault cmp_i64_sort) fixture failed rc=1 under mutation
(C4b fault cmp_bytes) fixture failed rc=1 under mutation
(C4b fault cmp_bytes_sort) fixture failed rc=1 under mutation
(C4b fault cmp_bytes_mask) fixture failed rc=1 under mutation
(C4b fault cmp_string) fixture failed rc=1 under mutation
(C4b fault cmp_guard) trap fixture rc=0 (no longer 136) under mutation
(C4b fault sort_i64_swap) fixture failed rc=1 under mutation
(C4b fault sort_by_swap) fixture failed rc=1 under mutation
(C4b fault sort_by_cmp_call) fixture failed rc=1 under mutation
(C4b fault sort_by_best) fixture failed rc=1 under mutation
(C4c) empty/one sort/control MFL equal: MFL 6 6 0
(C4c) 4 comparator trap fixtures all exit 136
(C4c) no raw backing access in sort.talma; arr calls only arrLen/arrGet/arrSet; no signed min literal; equal-key case checks multiset not stable order
(C4d) c4/c3 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok
```

**Before-failing arms.** `use_compare.talma` and `use_sort.talma` compile and
run exit 0 with both current roots. Under the c3-only scratch root, the old
stdlib root, and an empty root, they fail with `module not found` naming
`std/compare` or `std/sort` (exact diagnostics above). Baseline at `367b0de`
had `talma_c4/`, `compare.talma`, and `sort.talma` absent.

**Comparator matrix and trap fixtures.** `compare_positive.talma` verifies
`cmpI64` negative/zero/positive, equal, runtime min/max and adjacent
boundaries; `cmpBytes` empty/empty, empty/nonempty, equal, prefix, differing
first byte, unsigned 0xFF versus 0x01, and mixed lengths; `cmpString` empty,
ASCII, prefix, equal, and UTF-8 multibyte byte ordering from runtime byte
stores via `stringCopy`. `cmp_null_zero.talma` verifies zero-length/null
`cmpBytes` cases exit 0. The four trap fixtures exit 136:

```
trap_cmpbytes_neg_a run=136
trap_cmpbytes_neg_b run=136
trap_cmpbytes_null_a run=136
trap_cmpbytes_null_b run=136
```

**Interposer and Valgrind.** The c4 interposer (`$SCRATCH/c4mc.so`) counts
libc `malloc` and `free` calls and prints `MFL <malloc> <free> <live>`. The
gate requires expected exit 0, `MALLOC == FREE`, `LIVE == 0`, and, where array
setup allocates, `MALLOC > 0`; all three sort fixtures allocate arrays during
setup. `sort_positive` reports `MFL 90 90 0`, `sort_boundary` `MFL 61 61 0`,
`sort_empty_one` `MFL 6 6 0`, and `sort_empty_one_control` `MFL 6 6 0`.
Valgrind 3.28.1 with `--leak-check=full --error-exitcode=99` exits 0 on the
three sort fixtures and reports `ERROR SUMMARY: 0 errors from 0 contexts`, no
invalid reads or writes, and no definite leak. When Valgrind is absent the
gate prints an explicit info skip and records the host condition. Instrument
limits: the interposer counts malloc/free calls only and cannot attribute a
missing free to a field; Valgrind does not see RC imbalance that nets to zero;
poison and dec-below-zero cover Talma cells and do not cover raw libc backing
stores; fixed point is blind to library-only modules; comparator closure
allocation is caller-side and outside `sortI64`/`sortBy`.

**Fire-on-fault arms** (all use match-nonempty `sed` assertions checked with
`cmp -s`; faults run on scratch library copies with the mutated module and the
other current modules):

| fault | mutation | measured result |
|---|---|---|
| `cmp_i64` | `compare.talma` cmpI64 `(if (icmpLt a b)` -> `(if (icmpGt a b)` | `compare_positive` exits 1 |
| `cmp_i64_sort` | same cmpI64 mutation | `sort_positive` exits 1 |
| `cmp_bytes` | `compare.talma` cmpBytesGo `(if (icmpLt ba bb)` -> `(if (icmpGt ba bb)` | `compare_positive` exits 1 |
| `cmp_bytes_sort` | same cmpBytesGo mutation | `sort_positive` exits 1 |
| `cmp_bytes_mask` | `compare.talma` cmpByteAt mask `255` -> `1` | `compare_positive` exits 1 |
| `cmp_string` | `compare.talma` cmpStringGo `(if (icmpLt ba bb)` -> `(if (icmpGt ba bb)` | `compare_positive` exits 1 |
| `cmp_guard` | `compare.talma` cmpBytes guard `(icmpLt aLen 0)` -> `(icmpLt aLen -1)` | `trap_cmpbytes_neg_a` exits 0, no longer 136 |
| `sort_i64_swap` | `sort.talma` sortI64Sift `(if (icmpGt vb vr)` -> `(if (icmpLt vb vr)` | `sort_positive` exits 1 |
| `sort_by_swap` | `sort.talma` sortBySift `(if (icmpGt c 0)` -> `(if (icmpLt c 0)` | `sort_positive` exits 1 |
| `sort_by_cmp_call` | `sort.talma` `(cmp vb vr)` -> `0` | `sort_positive` exits 1 |
| `sort_by_best` | `sort.talma` `(if (icmpLt c 0) c2 child)` -> `(if (icmpLt c 0) child c2)` | `sort_positive` exits 1 |

No arm leaves the target passing.

**Inherited gate preservation.** `diff -u talma_c3/check-step.sh
talma_c4/check-step.sh` contains the top-level `SRC`/`PARENT_FROZEN`,
header/echo, and steps (1)-(8) label adaptations; the five module-set list
extensions; and the appended C4 block before the final size line. No other
inherited assertion, fixture, cap, timeout, threshold, model-corpus call, or
older-tier path reference is changed. The five list extensions are exactly:

```
- [ "$C1MOD" = "array.talma buffer.talma error.talma option.talma result.talma " ] \
+ [ "$C1MOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
- [ "$C2MOD" = "array.talma buffer.talma error.talma option.talma result.talma " ] \
+ [ "$C2MOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
- [ "$C2DMOD" = "array.talma buffer.talma error.talma option.talma result.talma " ] \
+ [ "$C2DMOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
- [ "$C3MOD" = "array.talma buffer.talma error.talma option.talma result.talma " ] \
+ [ "$C3MOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
- [ "$C3DMOD" = "array.talma buffer.talma error.talma option.talma result.talma " ] \
+ [ "$C3DMOD" = "array.talma buffer.talma compare.talma error.talma option.talma result.talma sort.talma " ] \
```

**Identity checks.** `cmp -s` verifies `talma_c4/src/compiler.talma` equals
`talma_c3/src/compiler.talma` and `talma_c4/frozen.clif` equals
`talma_c3/frozen.clif`; fixed-point gates (5) `clif_A == clif_B` and (8)
`clif_B == clif_C` match; `talma_c4/frozen.clif` equals converged `clif_B`,
size 1104842, sha256 `390b27a0...`; c4 source sha256 `f0b7c6ac...`; own
`.clif` has zero prelude functions; source has no top-level `use`/`export`;
seed self-reproduction (`B` emitting `$SRC`) equals `talma_c4/frozen.clif`;
old stdlib, c1, c2, and c3 module hashes match; compare and sort hashes match
the values in the header; `talma_collections/lib/std` contains exactly
`array.talma buffer.talma compare.talma error.talma option.talma result.talma
sort.talma`.

## Measurement evidence: commands and outputs

Representative allocation and fixture checks were measured with the seed-built
compiler and both roots, then run directly or under `LD_PRELOAD` with the same
interposer source embedded in `talma_c4/check-step.sh`. Observed outputs:

```
compare_positive: MFL 12 12 0; run exit 0; valgrind ERROR SUMMARY: 0 errors
sort_positive:    MFL 90 90 0; run exit 0; valgrind ERROR SUMMARY: 0 errors
sort_boundary:    MFL 61 61 0; run exit 0; valgrind ERROR SUMMARY: 0 errors
sort_empty_one:   MFL 6 6 0;   run exit 0; valgrind ERROR SUMMARY: 0 errors
sort_empty_one_control: MFL 6 6 0; run exit 0
cmp_null_zero:    MFL 0 0 0;   run exit 0
use_compare:      MFL 0 0 0;   run exit 0
use_sort:         MFL 1 1 0;   run exit 0
traps:            4 fixtures run exit 136
```

The empty/one sort fixture and its control allocate the same 6 objects and
free the same 6 objects (`LIVE 0`), so the four empty/one `sortI64`/`sortBy`
calls add 0 allocations. The emitted sort functions extract zero `malloc`
occurrences. These observations match the derived allocation rule in
`PROPOSAL.md` §4. Falsifier: any representative path reporting different
`MALLOC`/`FREE` counts, a non-zero `LIVE` after its `arrFree`, a sort/control
count difference, an emitted sort function containing `malloc`, or a fault arm
whose target still passes.

## Measurement statement

`talma_c4` makes no performance claim. The compiler source, seed, old stdlib
source, and existing cell shapes are unchanged, so the existing five workloads
and the strings benchmarks are not affected and were not rerun. No
`talma_c4/RESULTS.md` is added. `BENCHMARKS.md` changes only the current-gate
sentence and adds the c4 no-performance-claim note; all benchmark numbers and
historical records are unchanged. If an ordering timing measurement is recorded
later, it must follow `docs/PERFORMANCE_DISCIPLINE.md` with at least three
input sizes, exact commands, machine, caps, N, minimum/median/variance, flags,
instrument limits, and `RESULTS.md`.

## Deviations and limitations

- The only inherited assertions changed are the five module-set list lines
  recorded above. `talma_c1` through `talma_c3` files, c1-c3 module source, old
  stdlib, `talma_m8`, `talma_build.sh`, `talma_collections/ARC-PROPOSAL.md`,
  `docs/TOOL_LANGUAGE_PLAN.md`, `RESULTS.md`, and Fungal files are untouched.
- `sortSetSlot` is a private helper that consumes the same-handle `Array` result
  of `arrSet` plus its parameter reference through named alias bindings, using
  no allocation and only `arrSet`. It compensates for the carried c1/c2
  same-handle/drop behavior without changing compiler source; the interposer
  `MALLOC == FREE`, `LIVE == 0` result is the falsifier that it works.
- The fabricated invalid `len > maxSlot` case returns the handle unchanged
  before arithmetic; a fabricated valid-length `Array` with a null backing
  pointer cannot reach an Array bounds trap and is not tested.
- Extra fixtures beyond the minimum positive/comparator/trap/use set were added
  for boundary multiset/fabricated cases, the no-allocation control, and each
  fault target; fixture hashes are recorded below.
- No compiler or runtime fix is included for any carried finding.

## Findings disposition

- **Growable string builder**: remains resolved for byte construction by c2
  `Buffer`; c4 adds no `StringBuilder`.
- **F3 data-without-malloc latent crash and `ptr` field drop**: `compare.talma`
  and `sort.talma` declare no data forms and no malloc extern; the compiler
  crash is not fixed. `compare.talma` has no data cell; `sort.talma` relies on
  unchanged `std/array`. The compiler-injected string/RC prelude in programs
  using `stringLen`/`stringByte` remains compiler-owned.
- **c1/c2 tracked findings**: generic accessor direct surface calls and
  same-handle/tail RC drop behavior are not fixed. c4 fixtures use inline
  calls, non-tail `let r ... r` value shapes, let-bound comparator lambdas, and
  `sortSetSlot`'s alias drop; no new compiler defect is claimed.
- **`stringCopy` reconciliation, F2 byte transport, noncharacter/normalization
  and collation policy**: carried; c4 fixtures use ASCII source and runtime
  byte stores plus runtime `i64` min arithmetic; `cmpString` compares encoded
  bytes without normalization or collation.
- **`bufPushDec`/F1, M9a/M9b poison tail, G10 fault algebra, prelude-scan
  conservatism**: carried; no lexer, runtime prelude, poison, or scan change.
  Poison does not cover raw libc backing stores; interposer and Valgrind
  observe malloc/free and invalid access only.
- **T18 reuse non-fire on nonrecursive single-variant `Array`/`Buffer`**: open;
  c4 makes no reuse claim; owner compiler/reuse tier; reproducer
  `talma_c3/test/arr_rebuild.talma`.
- **No performance claim**: explicit in this file and `PROPOSAL.md`; no
  benchmark rerun or headline change.

## Fixture records

All fixtures are committed text; no binaries are committed.

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/compare_positive.talma` | 150 | 5621 | `d408f3a5765f35d3660dc5d20f41a55e69c5f0fdac14a6ec33c9f4d1605bc1cd` |
| `test/cmp_null_zero.talma` | 16 | 408 | `b38f7135d1faf867e8904e2a759758e2c138cad667ac2eb8497714c1450e3d20` |
| `test/trap_cmpbytes_neg_a.talma` | 5 | 123 | `2708165de0441b0438c734aa9f45a161bd589342f803a0ad306d6e170f4fa6e2` |
| `test/trap_cmpbytes_neg_b.talma` | 5 | 123 | `1865e51de01a0b97a86e94032c2633379f00da6dc9d6eb750581a74cd0664782` |
| `test/trap_cmpbytes_null_a.talma` | 5 | 111 | `3e59bf04445872a8a435253da168a235c6409d995769141d4762893d49534f23` |
| `test/trap_cmpbytes_null_b.talma` | 5 | 111 | `e20ee30a0b5e1e5c6385473da6ad11765cd2d3ee8aa67e0d41d89d8ac2422434` |
| `test/sort_positive.talma` | 315 | 12747 | `28569da4bc1e19c9037766b7571dbfcef7150bf3ec8236b7d0009b39819cf75e` |
| `test/sort_boundary.talma` | 163 | 5509 | `26f39ff6c7160a7b98fe2fa1e5dce9090bc368d997340de294eabb9ad6bd3a9c` |
| `test/sort_empty_one.talma` | 30 | 1160 | `d0fc9b71dc23fbe863e2666727c5d1899c0c965d50ba5d069b8190edaa5c758b` |
| `test/sort_empty_one_control.talma` | 21 | 610 | `0dc0d555a27d4d5605463310b30e08aa43385bd14e81699202171e3a94e075b2` |
| `test/use_compare.talma` | 4 | 89 | `90ae0294edf4034abcc4fc12e538689f76f5a885f1f7b6315ada430fd97917b5` |
| `test/use_sort.talma` | 8 | 210 | `df9243257f8f543b6b36230be3fa67d3920a025e604711df8f90428391b5cd0b` |
