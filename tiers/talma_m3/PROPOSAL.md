# talma_m3 proposal: `std/bytes.stringToBytes` and `std/path`

As-built record for the library-only m3 tier of the phase 1 item 2 arc
(`talma_stdlib/ARC-PROPOSAL.md` §5.3 `:542-543`, §7 `:680`). Baseline:
`main` at `85f59247e5b9c165b8856801d6c05d07365c0301`, working tree clean.
Parent seed: `talma_m2/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

Evidence labels: **measured** claims name command, conditions, and output;
**derived** claims name premises and step; **hypothesis** claims name the
settling observation. Every load-bearing claim names its falsifier.

---

## 1. Claim and scope

`talma_m3` adds two pure standard library modules under
`talma_stdlib/lib/std/`: `bytes.talma` exporting `stringToBytes`, and
`path.talma` exporting `pathJoin`, `pathNormalize`, `pathBase`, `pathDir`,
and `pathToCString`. Both operate on caller buffers and byte slices with
sentinel returns, no allocation, no externs, no `data`, no tuple values, no
lambdas, and no compiler change.

**Compiler unchanged.** `talma_m3/src/compiler.talma` is byte-identical to
`talma_m2/src/compiler.talma` (12153 lines, sha256
`f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`);
`talma_m3/frozen.clif` is byte-identical to `talma_m2/frozen.clif`
(1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`).
No builtin, type, cell, prelude, drop, loader, or emitter change is made.
`std/args.talma` and `talma_stdlib/ARC-PROPOSAL.md` are unchanged.

**In scope.** `talma_m3/src/compiler.talma`, `talma_m3/frozen.clif`,
`talma_m3/check-step.sh`, `talma_m3/PROPOSAL.md`,
`talma_m3/FREEZE_READINESS.md`, `talma_m3/test/bytes_api.talma`,
`talma_m3/test/path_api.talma`, `talma_stdlib/lib/std/bytes.talma`,
`talma_stdlib/lib/std/path.talma`, plus README/BENCHMARKS/
`docs/PERFORMANCE_DISCIPLINE.md` gate/pointer updates and CI line 17.
**Out of scope:** `std/io`/`sys` (m4), `env` (m5), `stat` (m6), `dir` (m7),
`talma_build.sh` (m8), zero-copy String access, `Result`/collections,
filesystem lookup/`realpath`/symlink resolution, `RESULTS.md`, prior-tier or
out-of-scope edits.

---

## 2. Baseline and pre-flight evidence

```
$ git rev-parse HEAD
85f59247e5b9c165b8856801d6c05d07365c0301
$ git status --short
(no output)
$ wc -c talma_m2/frozen.clif
1104842 talma_m2/frozen.clif
$ sha256sum talma_m2/frozen.clif
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_m2/frozen.clif
$ sed -n '17p' .github/workflows/ci.yml
      - run: bash talma_m2/check-step.sh
$ ls talma_stdlib/lib/std
args.talma
$ ls talma_m3
ls: cannot access 'talma_m3': No such file or directory
$ wc -l talma_m2/src/compiler.talma
12153 talma_m2/src/compiler.talma
```

Inherited compiler sites verified in m2: `biStringCopy`/`biStringLen`/
`biStringByte` at `:510-512`; `stringCopy`, `stringLen`, `stringByte`,
`loadI8`, `storeI8`, pointer and integer builtins are typed and emitted.
`stringCopy` is an unchecked raw-byte String constructor (one 24+len cell,
normal drop walker).

**Baseline bound-String probe evidence (measured at 85f5924 by the auditor
probes recorded in the charter).** A temporary `std/bytes` module using
`String` parameters and `stringCopy`/`stringLen`/`stringByte`/`storeI8`
compiled under the m2 seed with `-I` and ran exit 0. A bound `let s "hi"`
used in a let-valued `stringToBytes` call produced interposer `MFL 1 1 0`
and valgrind `0 errors`; a bound `stringCopy` raw String containing `0xFF`,
NUL, `/`, `A` produced `MFL 1 1 0` and valgrind `0 errors`. A direct literal
temporary `(let r (stringToBytes "hi" ...) ...)` leaked: `MFL 1 0 1`. Probes
were removed; no repository file was created by them. Falsifier for the
fixture structure: `bytes_api` MFL not `15 15 0` or valgrind errors under
M3a.

---

## 3. As-built API contract

### 3.1 `std/bytes` (`talma_stdlib/lib/std/bytes.talma`, 23 lines)

`(export stringToBytes)` only. Private helpers `bytesValidate` (`:3`) and
`bytesCopyGo` (`:10`). Exported signature at `:16`:

```
stringToBytes (s String) (out ptr) (cap i64) -> i64
```

Validation/action order:

| step | condition | result / action |
|---:|---|---|
| 1 | `cap < 0` | `-1` |
| 2 | `out == 0` | `-1` (including empty String and cap 0) |
| 3 | `n = stringLen s` | — |
| 4 | `n > cap` | `-2`, no write (no partial write; `out` byte-identical) |
| 5 | copy `n` raw String bytes via `stringByte` masked `& 255` and `storeI8` | return `n`; no trailing NUL |

`cap == n` succeeds; `cap == n - 1` or cap 0 with nonempty `s` returns `-2`.
Empty String with non-null `out` and `cap >= 0` returns 0 and writes nothing
(including no NUL); `cap == 0` succeeds; `out == 0` still returns `-1`.
Arbitrary bytes are preserved, including embedded NUL and non-UTF-8 bytes
(raw `stringCopy` bytes `{0xFF, 0, '/', 'A'}` return four bytes unchanged).
No UTF-8 validation and no embedded-NUL rejection. `stringToBytes` allocates
nothing per call; copy is O(n) time, O(1) extra space. Note the sentinel
split: `stringToBytes` uses `-2` for insufficient capacity
(ARC-PROPOSAL §5.3), while path APIs reserve `-2` for embedded NUL and use
`-3` for insufficient capacity.

### 3.2 `std/path` (`talma_stdlib/lib/std/path.talma`, 242 lines)

`(export pathJoin pathNormalize pathBase pathDir pathToCString)` only.
Exact signatures:

```
pathJoin      ((a ptr) (aLen i64) (b ptr) (bLen i64) (out ptr) (cap i64)) -> i64  ; :146
pathNormalize ((p ptr) (pLen i64) (out ptr) (cap i64)) -> i64                     ; :182
pathBase      ((p ptr) (pLen i64) (out ptr) (cap i64)) -> i64                     ; :193
pathDir       ((p ptr) (pLen i64) (out ptr) (cap i64)) -> i64                     ; :219
pathToCString ((p ptr) (pLen i64) (out ptr) (cap i64)) -> i64                     ; :234
```

Shared validation order for all five:

1. **`-1`**: any input pointer null, `out` null, any input length `< 0`, or
   `cap < 0`. Null input pointers are rejected even when length is 0; null
   `out` is rejected even when cap is 0.
2. **`-2`**: any byte in any input slice is `0` (embedded NUL). Every input
   slice is scanned, including an input the join rule would otherwise ignore:
   `pathJoin` with `a` containing NUL and `b = "/x"` returns `-2`;
   `pathNormalize` with NUL input and cap 0 returns `-2`, not `-3`. NUL
   rejection precedes capacity checks.
3. **`-3`**: capacity insufficient for the result (`pathToCString`: `cap <=
   pLen`). No partial writes; output bytes remain unchanged. Capacity
   arithmetic is overflow-safe: `pathJoin` checks `cap < aLen`, `cap - aLen <
   sep`, `cap - aLen - sep < bLen` subtractively; `pathToCString` compares
   `cap <= pLen` directly.
4. **Success**: write result and return content length `>= 0`. No trailing
   NUL except `pathToCString`. Inputs/outputs are distinct in fixtures.

Path bytes are arbitrary non-UTF-8; only byte `0` is rejected; POSIX `/`
only; no filesystem lookup, existence/permission check, symlink resolution,
fixed scratch cap, or allocation. Textual `..` normalization does not
inspect symlinks or the filesystem (caveat documented).

**Function rules and examples (all covered in `path_api.talma`):**

- `pathJoin` (no cleaning/collapse): `bLen == 0` -> `a`; else `b[0]=='/'` ->
  `b`; else `aLen == 0` -> `b`; else `a + b` if `a[aLen-1]=='/'`, else
  `a + "/" + b`. Examples: `("a","b")->"a/b"`, `("a/","b")->"a/b"`,
  `("a//","b")->"a//b"`, `("","b")->"b"`, `("a","")->"a"`, `("","")->""`,
  `("a","/b")->"/b"`, `("/a","/b")->"/b"`, `("/","b")->"/b"`,
  `("a","/")->"/"`, `("a/../b","c")->"a/../b/c"`. `("","")` with valid
  non-null out and cap 0 returns 0 and writes nothing; with out null returns
  `-1`.
- `pathNormalize` (lexical Clean over POSIX `/`): `len == 0` -> `"."`;
  absolute iff input starts `/`; collapse consecutive slashes; drop `.`;
  `..` pops previous non-`..` segment, ignored at absolute root, preserved
  leading on relative; join with one `/`; relative all-vanished -> `"."`;
  absolute no segments -> `"/"`; trailing slash removed except root. Examples:
  `""->"."`, `"."->"."`, `"./"->"."`, `"a"->"a"`, `"a/"->"a"`,
  `"a//b"->"a/b"`, `"a/./b"->"a/b"`, `"a/../b"->"b"`, `"a/.."->"."`,
  `"a/../../b"->"../b"`, `"../a"->"../a"`, `"../"->".."`,
  `"../.."->"../.."`, `".."->".."`, `"/"->"/"`, `"//"->"/"`,
  `"/a//b/"->"/a/b"`, `"/a/../.."->"/"`, `"/../a"->"/a"`,
  `"///a"->"/a"`, `"a//b/../c/"->"a/c"`. Always length >= 1.
- `pathBase` (last element; trailing slashes ignored; no dot cleaning):
  `len == 0` -> `"."`; strip trailing `/`; if nothing remains -> `"/"`;
  else bytes after last remaining `/` or whole slice if none. Examples:
  `""->"."`, `"/"->"/"`, `"//"->"/"`, `"a"->"a"`, `"a/"->"a"`,
  `"a//"->"a"`, `"a/b"->"b"`, `"a/b/"->"b"`, `"a//b//"->"b"`,
  `"/a/b"->"b"`, `"."->"."`, `".."->".."`, `"/a/.."->".."`. Always length
  >= 1.
- `pathDir` (normalized-prefix rule): on `len == 0` or no `/` -> `"."`;
  else normalize prefix from index 0 through last `/` inclusive
  (`lastSlash + 1`) with `pathNormalize`'s exact rules. Examples:
  `""->"."`, `"a"->"."`, `"."->"."`, `".."->"."`, `"/"->"/"`,
  `"//"->"/"`, `"/a"->"/"`, `"a/b"->"a"`, `"a/b/"->"a/b"`,
  `"a/b/c"->"a/b"`, `"a//b"->"a"`, `"/a/b"->"/a"`, `"/a/b/"->"/a/b"`,
  `"/a/../b"->"/"`, `"a/./b"->"a"`, `"./a"->"."`, `"a/.."->"a"`,
  `"a/../.."->"."`, `"../a"->".."`, `"//a//b//"->"/a/b"`. Always length
  >= 1.
- `pathToCString`: verbatim input bytes plus one NUL; returns `pLen`
  excluding NUL. `-1` null pointer/negative len/negative cap; `-2` embedded
  NUL; `-3` when `cap <= pLen` (including `cap == pLen`), no bytes written;
  `cap >= pLen + 1` copies `pLen` bytes, stores `0` at `out[pLen]`, leaves
  later sentinel bytes unchanged, returns `pLen`. Empty input cap 0 -> `-3`;
  cap 1 writes one NUL returns 0. Embedded NUL rejected even though this
  function appends a terminator.

Private helpers in `path.talma`: `pathByteAt`, `pathHasNul`, `pathCopyRange`,
`pathValidate1`, `pathValidate2`, `pathStripTrailSlash`, `pathSegStartBack`,
`pathSegIsDot`, `pathSegIsDotDot`, `pathNormLenGo`, `pathWriteDotsBack`,
`pathNormWriteGo`, `pathLastSlash`. `pathHasNul` is shared by both validation
helpers so one mutation disables embedded-NUL rejection across all functions.
`pathNormalize` uses two backward passes with O(1) scalar state and single
return values; no tuple/destructuring, stack/array, or hidden scratch.
`pathDir` finds the last slash via `pathLastSlash` and delegates to
`pathNormalize`. All recursive helpers are tail-recursive.

---

## 4. Compiler unchanged and inherited gate adaptations

**Compiler/tier files.** `talma_m3/src/compiler.talma` and
`talma_m3/frozen.clif` are byte-for-byte copies of m2 (`cmp -s` exit 0);
fixed point is identical to m2 (parent == child, all 1104842 bytes), and
remains blind to module/stdlib-only code. No compiler builtin/type/cell/
prelude/drop/loader/emitter change.

**Inherited gate adaptations** in `talma_m3/check-step.sh` vs
`talma_m2/check-step.sh` (only these; no condition, sed, cap, timeout,
fixture path, threshold, model-corpus call, or assertion changed):

1. Header paths/labels: `SRC` -> `talma_m3/src/compiler.talma`;
   `PARENT_FROZEN` -> `talma_m2/frozen.clif`; echo/chain labels P(m2)/A(m3)/
   B(m3); step-1 assembler fail label m2; gate (5) info text for m3.
2. Existing `s4gp` build/use (M1a/M1j/M1k) and W6 `w6_P0` s3 grandparent
   remain.
3. Built `$SCRATCH/m1gp` from `talma_m1/frozen.clif` (same assembler/cc
   commands as s4gp). Used *only* for the inherited M2a before-failing
   wrong-signature root `main` checks (two places: stdin compile and file
   compile of `err_main_sig/arity1.talma`); parent P=m2 rejects those fixtures
   while m1 accepts them. Fail messages continue to name the parent m1
   grandparent. M2a valid-fixture parent/child emit comparisons remain with P
   (m2) and B (m3).
4. `M1i` frozen-seed comparisons and `M2c` seed comparisons/self-reproduction
   point to `talma_m3/frozen.clif`; m2 seed remains parent seed for P.
5. `M2b` before-failing empty-`-I` check remains with P (m2), still fails
   `module not found` naming `std/args`; comment and fail labels updated to
   parent m2 and record that it demonstrates the absent `std/args.talma`
   under an empty `-I`, not a parent compiler limitation.
6. m2-era fail labels/comments that named tiers were updated to P=m2/B=m3
   (M2a valid emit labels/comments, M2c step label); names that are
   specifically m1/s4 grandparents or historical fault identifiers were
   kept.

Diff summary `diff -u talma_m2/check-step.sh talma_m3/check-step.sh`:
+234/-32 lines across header, seed paths, m1gp build and two before-failing
substitutions, label/comment updates, and the appended M3 block.

---

## 5. Gate plan and fixtures

Fixtures (exactly two, no additional fixtures):
- `talma_m3/test/bytes_api.talma` (15 cases, 15 bound String constructions,
  `K=15` recorded in comment; 15 let-valued calls; no direct literal
  temporaries passed; no String in tail-exit scope; no data/tuples/lambdas).
- `talma_m3/test/path_api.talma` (163 cases in grouped drivers:
  join 37, normalize 36, base 26, dir 34, cstring 20, long 10; only static
  `bytes` buffers, integers, pointers, functions; no String/data/tuples/
  lambdas/allocation). Long path `longp = "d/"*1024 + "leaf"` is 2052 bytes;
  exact-capacity successes cover normalize (2052), join with `"z"` (2054),
  base `"leaf"` (4), dir normalized prefix (2047), and pathToCString
  (pLen+1=2053); capacity pLen/too-small `-3` sentinel-untouched cases too.

**M3a:** compile `bytes_api` with P (m2) and B (m3) with
`-I $ROOT/talma_stdlib/lib`; both compile/link/run exit 0 and emitted CLIF
files byte-identical. Positive matrix covers empty cap 0/positive, ASCII
exact cap, multi-byte UTF-8, raw unchecked String `{0xFF,0,'/','A'}`
preserved, cap `n-1`/cap 0 `-2` sentinel-unchanged, exact cap `n` no NUL at
`out[n]`, negative cap `-1`, null out `-1` including empty/cap0, bound-String
drop. Before-failing: P and B with empty `-I` each fail `module not found`
naming `std/bytes`; B with `-I talma_stdlib/lib` passes. Interposer on
`bytes_api`: `MALLOC == FREE == 15`, `LIVE == 0` (K=15); valgrind clean when
installed. Faults: `bytes_copy` changes the copied byte store to 0;
`bytes_cap` disables `cap < n` check (`(if 0`); each match-nonempty and
fixture fails.

**M3b:** compile `path_api` with P and B with `-I $ROOT/talma_stdlib/lib`;
both compile/link/run exit 0 and emitted CLIF byte-identical. Positive matrix
covers all contract examples and rules for every function, long path exact
capacity all five, exact/one-less capacity, sentinel-untouched on `-3`/`-1`/
`-2`, validation order cross-cases (null/negative beats NUL; NUL beats
capacity; ignored join `a` NUL still `-2`), non-UTF-8 bytes, NUL in every
path function, and pathToCString cap `pLen` `-3` / `pLen+1` success / empty
cap 0 and cap 1. Before-failing: P and B with empty `-I` each fail
`module not found` naming `std/path`; B with library root passes. Interposer
on `path_api`: `0 0 0`; valgrind clean when installed. Faults (scratch
`path.talma` copies, match-nonempty): `path_nul` (shared NUL check
disabled), `path_normalize` (`..` pending branch disabled), `path_join`
(right-absolute check disabled), `path_base` (last-element start forced 0),
`path_dir` (prefix length `last + 2`), `path_cstring_cap`
(`cap <= pLen` changed to `cap < pLen`); each fixture fails.

**M3c:** inherited gate (5)/(8), 24c/24d/24e, own-CLIF zero-prelude, source
top-level `use`/`export` scan, seed equality/self-reproduction stay with m3
seed path. Added explicit `cmp -s` m3 source vs m2 source and m3 frozen vs
m2 frozen; frozen equals converged `clif_B`; size 1104842; sha256 equals
expected when `sha256sum` available (info skip otherwise). Checked top-level
no `(use` in m3 source and both libraries; both libraries contain no
top-level `(extern`, `(externData`, `malloc`, `free`, or `data`
declarations. Byte-check fault arm writes scratch copies of frozen seed and
compiler source with one byte changed (`%main` -> `%maiN`; `(defn main ` ->
`(defn main!`) and requires `cmp -s` against real files to fail for both.
Model corpus `(s1-model)` runs unchanged.

---

## 6. Derived complexity and instruments

| feature or pass | derived time | derived space | falsifier |
|---|---|---|---|
| `stringToBytes` | O(n) copy plus O(1) checks | O(1) extra; caller buffer only | work beyond n; any allocation attributable to call; partial write on `-2` |
| `pathJoin` | O(aLen+bLen) validation/NUL scans + copy | O(1) extra; caller buffer | superlinear; allocation; partial write; overflowed capacity check |
| `pathNormalize` | O(n) NUL scan + backward length pass + backward write pass + copy | O(1) scalar state; caller buffer; no fixed scratch | superlinear; allocation; fixed scratch cap; partial write |
| `pathBase`/`pathDir` | O(n) validation/NUL scan + slash scans + copy/normalized prefix | O(1) extra; caller buffer | superlinear; allocation; partial write |
| `pathToCString` | O(n) validation/NUL scan + copy + one NUL store | O(1) extra; caller buffer | extra write; partial write on `-3`; overflow in cap check |

No performance claim is made and no `talma_m3/RESULTS.md` exists. Instruments:
malloc/free interposer (`MFL`) on `bytes_api` requires `MALLOC == FREE ==
15`, `LIVE == 0`; on `path_api` requires `0 0 0`. Valgrind memcheck clean on
both when installed (version and summary recorded in FREEZE_READINESS). No
fd/handle interposer is owed (no I/O/handles). Valgrind cannot see RC
imbalance; interposer counts malloc/free and does not measure time.

---

## 7. Deviations and tracked findings

**Deviations:** none from the authoritative charter. Implementation choices:
`bytesValidate` factors cap/out validation; `pathValidate1`/`pathValidate2` +
shared `pathHasNul` factor path validation; `pathNormalize` uses two backward
single-return passes (no tuple/destructuring); `pathJoin` uses subtractive
capacity checks; `pathToCString` uses `cap <= pLen`; `pathDir` uses
`pathLastSlash` + `pathNormalize` on `lastSlash + 1`; path fixture groups
cases into per-operation drivers to keep main nesting shallow. No additional
fixtures beyond `bytes_api.talma` and `path_api.talma`.

**Tracked findings carried unchanged (not edited by m3):** see
`talma_m3/FREEZE_READINESS.md` for the full list with file and line:
`assembler/README.md:11,33`; `BASELINE.md:35,49`;
`talma_tier23/BENCHMARK_MATRIX.md:36,43`;
`talma_strings/ARC-CLOSURE.md:16,76` (line 16 stale PR #12 open/pending; line
76 "Predictors" typo for "Predicates"); `docs/PERFORMANCE_DISCIPLINE.md:132-133`
P1b wording; `talma_m1/FREEZE_READINESS.md:243` "3.2x-3.2x";
`talma_benchmarks/strings/build_fmt/build_fmt_s4.talma:13-57` (the handover
claims `digGo`/`revRange`/`appNum` are dead; at 85f5924 all seven helpers are
live via `outGo`/`recGo`/`appNum`, so that handover claim is
stale/unverified); `bufPushDec` min-literal defect
`talma_s3/src/compiler.talma:962-967,969-975`; F1 `errNonAscii`
`talma_m2/src/compiler.talma:212,1357`; m1 path-identity, `externData`,
late-diagnostic limits; ARC-PROPOSAL PR #13 low notes (§5.1 vs §11 cross-use
wording; `argc` listed among libc extern widths; `dirNextInto` non-positive
handle rule) and m2 review low notes (M1i step name/seed path; M2b empty-`-I`
demonstrates absent `std/args.talma`; `argCount(-n) = -2` sentinel). New m3
finding: inherited m2 compiler segfault in `emitFnDecls`/`fnEntrySig`
(`talma_m2/src/compiler.talma:7895`) on user tuple/destructuring without an
`extern "malloc"` declaration; minimal reproducer recorded in
FREEZE_READINESS; owner compiler/tuple lowering tier; m3 libraries avoid tuple
and make no compiler edit.
