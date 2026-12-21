# talma_c2 freeze-readiness: growable byte `Buffer` (`std/buffer`)

Built and self-hosting from the `talma_c1` seed, with all inherited gates and
the model corpus green. This is the as-built record for
`talma_c2/PROPOSAL.md` and the `talma_c2` row of
`talma_collections/ARC-PROPOSAL.md` §5.1. `talma_c2` is the second tier of
phase 1 item 3; `talma_c3` through `talma_c7` remain.

- Source: `talma_c2/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_c1/src/compiler.talma`.
- Parent/frozen seed: `talma_c2/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c1/frozen.clif`.
- Gate command: `bash talma_c2/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 1m36.9s,
  within the unchanged 15-minute CI timeout.
- Gate: `talma_c2/check-step.sh`, 6585 lines, 365877 bytes, mode 755, sha256
  `ea82d49d2571988ae0563eaf985c9d6bfcf7c1ac1d2a78fa699e22744eceadbd`,
  `bash -n` clean.
- Records: `talma_c2/PROPOSAL.md` (this tier's proposal and as-built record)
  and this file.
- Library modules (`talma_collections/lib/std/`):
  - `buffer.talma`, 174 lines, 6436 bytes, sha256
    `6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4`.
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
890554e2ca0888f97dafa3e4a5954ab5b41aa5ed
$ git status --short
(empty before changes)
$ wc -l talma_c1/src/compiler.talma
12153 talma_c1/src/compiler.talma
$ wc -c talma_c1/src/compiler.talma
626062 talma_c1/src/compiler.talma
$ sha256sum talma_c1/src/compiler.talma talma_c1/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_c1/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_c1/frozen.clif
$ wc -c talma_c1/frozen.clif
1104842 talma_c1/frozen.clif
$ ls talma_collections/lib/std
error.talma option.talma result.talma
$ git ls-tree -r --name-only 890554e talma_c2
(talma_c2 absent at baseline)
```

`talma_c2/src/compiler.talma` and `talma_c2/frozen.clif` were copied with
`cp` and checked with `cmp -s`; both comparisons exited 0. The c1 module
hashes and the eight old stdlib hashes from `ARC-PROPOSAL.md` §2.1 are
rechecked inside C2a and C2d; all matched.

## Module contract, compile/run, and emitted layout

`talma_collections/lib/std/buffer.talma` contains one export form with exactly
`Buffer` and the fifteen settled function names, the two imports
`(use "std/result")` and `(use "std/error")`, the four settled externs
(`malloc`, `free`, `memcpy`, `exit`), one data declaration
`(data Buffer (MkBuffer (len i64) (cap i64) (data ptr)))`, and four private
helpers (`bufCopyBack`, `bufFreeData`, `bufCopyStringGo`, `bufGrowCap`). The
C2a gate checks the normalized export/import/extern/data text and that no
`bufData` text or exported function exists.

Measured with the seed-built compiler (`talma_c2/frozen.clif` assembled to
`/tmp/c2work/M8`) and both roots
`-I talma_collections/lib -I talma_stdlib/lib`:

| check | command condition | observed |
|---|---|---|
| standalone module compile | `M8 -I talma_collections/lib talma_collections/lib/std/buffer.talma` | exit 0, 85143-byte `.clif`, all fifteen `%D$$buffer$$*` exports present |
| minimal `use_buffer` | compile/link/run with both roots | exit 0; with c1-only scratch root, old root only, and empty root: exit 1 `module not found` naming `std/buffer` |
| positive fixture | `positive.talma` | compile exit 0, run exit 0 |
| boundary fixture | `boundary.talma` | compile exit 0, run exit 0 |
| loop fixture | `loop.talma` | compile exit 0, run exit 0 |
| invalid UTF-8 fixtures | `utf8_invalid.talma`, `utf8_noalloc.talma` | compile exit 0, run exit 0 |
| valid big UTF-8 control | `utf8_valid_big.talma` | compile exit 0, run exit 0 |
| traps | 15 `trap_*.talma` fixtures | each compile exit 0, run exit 136 |

Before-failing diagnostics observed in the scratch roots:

```
tier11: use_buffer.talma:1:1: module not found: module search: std/buffer searched: . <c1only-root>
tier11: use_buffer.talma:1:1: module not found: module search: std/buffer searched: . <talma_stdlib/lib>
tier11: use_buffer.talma:1:1: module not found: module search: std/buffer searched: . <empty-root>
```

Positive `.clif` symbols verified by exact `grep -F`: all fifteen
`%D$$std_2fbuffer$$buf*` functions, `%v$$std_2fbuffer$$MkBuffer`,
`%v$$std_2fbuffer$$MkBufferLen`, `%v$$std_2fbuffer$$MkBufferCap`,
`%v$$std_2fbuffer$$MkBufferData`, and
`%talmaDropT$$std_2fbuffer$$Buffer`. The emitted positive `.clif` has no
`bufData` function.

**Derived layout and measured constants.** From the A4 header rule (16-byte
header, payload at `base + 16`, 8-byte slots), `Buffer` is 40 bytes,
`Result$i64$Error` `Ok`/`Err` cells are 24 bytes, nullary `Error` cells are 16
bytes, and a String cell is `24 + len` bytes. Measured from the emitted
positive `.clif`: `MkBuffer` calls `malloc` with 40; `Ok$i64$Error` and
`Err$i64$Error` each allocate 24; `InvalidUtf8` and `InsufficientCapacity`
allocate 16. The valid big control watched size 1061 = `24 + 1037` and saw
one allocation, matching one String cell. Falsifier: a measured cell size
differing from these values, or an `Err InvalidUtf8` path allocating a String
cell.

## Gate evidence

`bash talma_c2/check-step.sh` ran from the repository root in 1m36.9s and
exited 0 with the final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, and C1 all passed. The C2 block printed:

```
(C2a) c2 module, exports, externs, standalone, c1/old hashes, positive/boundary, before-failing ok
loop MFL: MFL 32 32 0
pos MFL: MFL 79 79 0
valgrind valgrind-3.28.1 clean on loop (==8659== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on pos (==8666== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
(C2b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind does not see RC imbalance; poison is not available on raw libc backing stores; fixed point is blind to library modules
(C2b fault growth_cand) fixture failed rc=1 under mutation
(C2b fault growth_floor) fixture failed rc=1 under mutation
(C2b fault guard_byte_hi) trap fixture rc=0 (no longer 136) under mutation
(C2b fault guard_set_idx_hi) trap fixture rc=0 (no longer 136) under mutation
(C2b fault guard_set_val_hi) trap fixture rc=0 (no longer 136) under mutation
(C2b fault guard_set_val_neg) trap fixture rc=0 (no longer 136) under mutation
(C2b fault guard_push_val_hi) trap fixture rc=0 (no longer 136) under mutation
(C2b fault guard_push_val_neg) trap fixture rc=0 (no longer 136) under mutation
(C2b fault guard_push_len) trap fixture rc=139 (no longer 136) under mutation
(C2b fault guard_append_neg) trap fixture rc=139 (no longer 136) under mutation
(C2b fault guard_append_nullsrc) trap fixture rc=139 (no longer 136) under mutation
(C2b fault guard_append_overflow) trap fixture rc=139 (no longer 136) under mutation
(C2b fault utf8_valid_check) fixture failed rc=1 under mutation
(C2b fault utf8_error_variant) fixture failed rc=1 under mutation
(C2b fault copyrange_off) fixture failed rc=1 under mutation
(C2b fault copyrange_len) fixture failed rc=1 under mutation
(C2b fault free_removed) loop rc=0 LIVE=8
(C2c) 15 trap fixtures all exit 136
(C2c) invalid UTF-8 watch 1061: WATCH 1061 0; valid control: WATCH 1061 1
(C2c) Result error variants, sentinel no-partial-write, SizeLimit, n==0/new-cell, data==0 free, UTF-8 matrix ok
(C2d) c2/c1 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok
```

**Before-failing arms.** `use_buffer.talma` compiles and runs exit 0 with both
current roots. Under a scratch `-I` root containing only the three c1 modules,
under `-I talma_stdlib/lib` only, and under an empty `-I` root, compilation
fails with `module not found` naming `std/buffer`. Baseline at `890554e` had
`talma_c2/` and `buffer.talma` absent.

**Positive, boundary, and draft-visible error arms.** `positive.talma` covers
all fifteen functions with exact expected lengths, capacities, and bytes,
including cap 0, cap 1, exact cap 4, capacity-crossing growth from 16 to 32,
runtime non-UTF-8 bytes, bound String literals, `bufClear`, `bufSetByte`, and
`bufToBytes`/`bufCopyRange` success and error paths. `boundary.talma` covers
fabricated `mkBuffer` values including `len == 4294967287` and `len ==
4294967288`, near-`i64`-max offsets and lengths in `bufCopyRange`, precheck
ordering, `Err SizeLimit`, `n == 0` append returning fields with the same data
pointer, `bufFree` on `data == 0`, runtime overlong/truncated/surrogate/raw
`0xFF` inputs, and valid multibyte UTF-8 with exact bytes. Both fixtures
assert sentinel bytes stay unchanged on error and exit 0 only when all checks
pass. Both are also clean under the interposer (`positive` `MFL 79 79 0`,
`boundary` `MFL 64 64 0` in the local probe) and Valgrind.

**Interposer and Valgrind.** The c2 interposer counts libc `malloc` and `free`
and optionally watches one allocation size. `loop.talma` reports `MFL 32 32
0`; `positive.talma` reports `MFL 79 79 0`. Valgrind 3.28.1 with
`--leak-check=full --error-exitcode=99` exits 0 on both and reports
`ERROR SUMMARY: 0 errors from 0 contexts`, no invalid reads or writes, and no
definite leak. When Valgrind is absent the gate prints an explicit info skip
and records the host condition. Instrument limits: the interposer counts
malloc/free calls only and cannot attribute a missing free to a field;
Valgrind does not see RC imbalance that nets to zero; poison and dec-below-zero
cover Talma cells and do not cover raw libc backing stores freed through
`bufFree`; the fixed point is blind to library-only modules.

**No String allocation on invalid UTF-8.** `utf8_noalloc.talma` builds a
1037-byte invalid buffer at runtime and calls `bufToString`; under the
interposer with watch size 1061 (`24 + 1037`) it reports
`MFL 6 6 0` and `WATCH 1061 0`. The valid control `utf8_valid_big.talma`
reports `MFL 6 6 0` and `WATCH 1061 1`, showing the watch fires on the String
allocation. Falsifier: a non-zero invalid watch count or a zero valid-control
watch count.

**Fire-on-fault arms** (all use match-nonempty `sed` assertions checked with
`cmp -s`; faults run on scratch library copies with the mutated buffer module
and the unchanged c1 modules):

| fault | mutation | measured result |
|---|---|---|
| `growth_cand` | `(imul cap 2)` -> `(imul cap 4)` in `bufGrowCap` | positive fixture exits 1 (capacity assertion fails) |
| `growth_floor` | `(if (icmpLt cand 16) 16 cand)` -> `(if (icmpLt cand 8) 8 cand)` | positive fixture exits 1 |
| `guard_byte_hi` | `bufByte` `icmpGe` -> `icmpGt` on index guard | `trap_byte_hi` exits 0, no longer 136 |
| `guard_set_idx_hi` | `bufSetByte` `icmpGe` -> `icmpGt` on index guard | `trap_set_idx_hi` exits 0, no longer 136 |
| `guard_set_val_hi` | `bufSetByte` `icmpGt v 255` -> `icmpGt v 256` | `trap_set_val_hi` exits 0, no longer 136 |
| `guard_set_val_neg` | `bufSetByte` `icmpLt v 0` -> `icmpLt v -1` | `trap_set_val_neg` exits 0, no longer 136 |
| `guard_push_val_hi` | `bufPushByte` `icmpGt v 255` -> `icmpGt v 256` | `trap_push_val_hi` exits 0, no longer 136 |
| `guard_push_val_neg` | `bufPushByte` `icmpLt v 0` -> `icmpLt v -1` | `trap_push_val_neg` exits 0, no longer 136 |
| `guard_push_len` | `bufPushByte` `icmpGe len 4294967287` -> `icmpGt ...` | `trap_push_maxlen` exits 139, no longer 136 |
| `guard_append_neg` | `bufAppendBytes` `icmpLt n 0` -> `icmpLt n -1` | `trap_append_neg` exits 139, no longer 136 |
| `guard_append_nullsrc` | `bufAppendBytes` `icmpEq src 0` -> `icmpEq src 1` | `trap_append_nullsrc` exits 139, no longer 136 |
| `guard_append_overflow` | `bufAppendBytes` `max - len` -> `max + 1 - len` | `trap_append_overflow` exits 139, no longer 136 |
| `utf8_valid_check` | `bufToString` `(icmpNe (bytesValid data len) 1)` -> `(icmpEq ... 2)` | `utf8_invalid` exits 1 (returns `Ok`) |
| `utf8_error_variant` | `bufToString` `(invalidUtf8)` -> `(sizeLimit)` | `utf8_invalid` exits 1 (wrong `Err` variant) |
| `copyrange_off` | `bufCopyRange` `icmpGt off len` -> `icmpGe off len` | `boundary` exits 1 (`off == len`, `n == 0` rejected) |
| `copyrange_len` | `bufCopyRange` `icmpGt n (isub len off)` -> `icmpGe ...` | `boundary` exits 1 (exact-to-end range rejected) |
| `free_removed` | `bufFree` body `(bufFreeData (mkBufferData b))` -> `(let _ (mkBufferData b) 0)` | `loop.talma` exits 0 with `LIVE=8` |

**Trap fixtures.** All fifteen trap fixtures compile and run exit 136 for
`bufNew` negative and above-max capacity, `bufByte` negative and `len` index,
`bufSetByte` negative and `len` index and negative/256 values, `bufPushByte`
negative/256 values and fabricated `len == 4294967287`, `bufAppendBytes`
negative length, null source with positive length, fabricated `len ==
4294967287` overflow, and fabricated `len == 4294967286` near-max overflow.
No 4 GB allocation is used by the fabricated probes.

**Inherited gate preservation.** `diff -u talma_c1/check-step.sh
talma_c2/check-step.sh` contains three hunks only: top-level
`SRC`/`PARENT_FROZEN` and steps (1)-(8) header/label adaptations; the single
C1a module-set string adaptation at the old line 5957; and the appended C2
block before the final size line (diff hunk `@@ -6196,5 +6196,390 @@`, +385 lines in
file length). No inherited assertion, fixture,
cap, timeout, threshold, model-corpus call, or older-tier path reference is
changed. The C1a adaptation is exactly:

```
- [ "$C1MOD" = "error.talma option.talma result.talma " ] \
+ [ "$C1MOD" = "buffer.talma error.talma option.talma result.talma " ] \
```

**Identity checks.** `cmp -s` verifies `talma_c2/src/compiler.talma` equals
`talma_c1/src/compiler.talma` and `talma_c2/frozen.clif` equals
`talma_c1/frozen.clif`; fixed-point gates (5) `clif_A == clif_B` and (8)
`clif_B == clif_C` match; `talma_c2/frozen.clif` equals converged `clif_B`,
size 1104842, sha256 `390b27a0...`; c2 source sha256 `f0b7c6ac...`; own
`.clif` has zero prelude functions; source has no top-level `use`/`export`;
seed self-reproduction (`B` emitting `$SRC`) equals `talma_c2/frozen.clif`;
old stdlib and c1 module hashes match; `talma_collections/lib/std` contains
exactly `buffer.talma error.talma option.talma result.talma`.

## Measurement evidence: commands and outputs

Baseline and identity commands are listed above. Representative allocation
probes were compiled with the c1 seed and both roots, then run under
`LD_PRELOAD=/tmp/c2work/mc.so` (the same interposer source embedded in the c2
gate). The probe sources were temporary files outside the repository and were
removed. Observed outputs:

```
p_bnew0:  MFL 1 1 0    (bufNew 0 + bufFree)
p_bnew4:  MFL 2 2 0    (bufNew 4 + bufFree)
p_bempty: MFL 2 2 0    (bufEmpty + bufFree)
p_bfrom:  MFL 3 3 0    (bound "hello" + bufFromString + bufFree)
p_bfrom0: MFL 3 3 0    (bound "" + bufFromString + bufFree)
p_bapp0:  MFL 4 4 0    (bufFromString + bufAppendBytes n==0 + bufFree)
p_bclear: MFL 4 4 0    (bufFromString + bufClear + bufFree)
p_bappstr:MFL 4 4 0    (bufFromString + bufAppendString + bufFree)
p_bgrow:  MFL 4 4 0    (bufEmpty + bufAppendBytes 20 + bufFree)
p_bto:    MFL 4 4 0    (bufFromString + bufToBytes Ok + bufFree)
p_bcrerr: MFL 5 5 0    (bufFromString + bufCopyRange Err OutOfRange + bufFree)
p_btostr: MFL 5 5 0    (bufFromString + bufToString Ok + bufFree)
p_btostr_bad: MFL 5 5 0 (invalid len 2; WATCH 26 0)
loop:     MFL 32 32 0  (8 loop iterations with growth and free)
utf8_noalloc:   MFL 6 6 0 WATCH 1061 0
utf8_valid_big: MFL 6 6 0 WATCH 1061 1
```

The watch control at size 29 on `p_btostr` reported `WATCH 29 2`, matching
the bound `"hello"` literal String cell plus the returned String cell; the
watch at size 26 on `p_btostr_bad` reported `WATCH 26 0`. These counts match
the derived layout table and the allocation rules in `PROPOSAL.md` §4.
Falsifier: any representative path reporting different `MALLOC`/`FREE` counts,
a non-zero `LIVE` after its `bufFree`, or an invalid/valid watch result
inconsistent with the `24 + len` String cell.

## Measurement statement

`talma_c2` makes no performance claim. The compiler source, seed, old stdlib
source, and existing cell shapes are unchanged, so the existing five workloads
and the strings benchmarks are not affected and were not rerun. No
`talma_c2/RESULTS.md` is added. `BENCHMARKS.md` changes only the current-gate
sentence and adds the c2 no-performance-claim note; all benchmark numbers and
historical records are unchanged. If a buffer timing measurement is recorded
later, it must follow `docs/PERFORMANCE_DISCIPLINE.md` with at least three
input sizes, exact commands, machine, caps, N, minimum/median/variance, flags,
instrument limits, and `RESULTS.md`.

## Deviations and limitations

- The only inherited assertion changed is the single C1a module-set list line
  recorded above. `talma_c1` files, c1 module source, old stdlib,
  `talma_m8`, `talma_build.sh`, `talma_collections/ARC-PROPOSAL.md`,
  `docs/TOOL_LANGUAGE_PLAN.md`, and Fungal files are untouched.
- The fire-on-fault guard-removal arms `guard_push_len`, `guard_append_neg`,
  `guard_append_nullsrc`, and `guard_append_overflow` cause out-of-bounds
  writes in the mutated fixture and exit 139 instead of 136; the gate requires
  the target trap fixture to no longer exit 136, and the runs use `ulimit -c
  0` so no core file remains. The shell may print its job-status line for
  those runs.
- Extra fixtures beyond positive/boundary/use were added for per-trap exit
  136 checks, the UTF-8 watch and valid control, and the interposer loop.
- No compiler or runtime fix is included for any carried finding.

## Findings disposition

- **Growable string builder**: `Buffer` supplies byte construction and
  `bufToString` validates/copies at the String boundary; no `StringBuilder`
  type was added.
- **F3 data-without-malloc latent crash and `ptr` field drop**: `buffer.talma`
  declares the `malloc` extern; the compiler crash is not fixed. `ptr` fields
  remain undropped; `bufFree` is explicit. Reproducer pointer: removing the
  `malloc` extern from a module copy still reproduces the inherited compiler
  failure as recorded in c1.
- **Direct String-literal temporaries**: fixtures bind literals to `let`
  bindings and keep non-tail `let` value shapes so drops fire; no compiler
  fix. The positive fixture is clean under the interposer and Valgrind.
- **`stringCopy` reconciliation**: `bufToString` calls `bytesValid` before
  `stringCopy` and checks the `4294967287` length cap before both; the
  unchecked primitive is unchanged.
- **F2 arbitrary bytes**: fixtures build non-UTF-8 bytes at runtime with
  `storeI8`; source literals are ASCII.
- **Noncharacter/normalization policy**: `bytesValid` behavior is used
  unchanged; no normalization or collation is added.
- **`bufPushDec`/F1**: not touched; fixtures use runtime arithmetic and ASCII
  literals.
- **M9a/M9b poison tail, G10 fault algebra, prelude-scan conservatism**:
  carried; no runtime prelude, poison, or scan change. Poison does not cover
  raw libc backing stores; interposer and Valgrind observe malloc/free and
  invalid access only.
- **c1 tracked findings**: generic accessor direct surface calls and heap data
  parameter leaks are not fixed. Buffer fixtures use inline `match`, non-tail
  `let` value shapes, and `i64`-only loop state so cells drop; calls to
  same-handle `bufSetByte` and tail positions follow the existing RC/drop
  behavior. No new buffer-specific compiler defect is claimed.
- **No performance claim**: explicit in this file and `PROPOSAL.md`; no
  benchmark rerun or headline change.

## Fixture records

All fixtures are committed text; no binaries are committed.

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/positive.talma` | 286 | 11972 | `b662b7775f531fc0716adcd25f0369314a79df42df22d1e40b4a943855348ee5` |
| `test/boundary.talma` | 204 | 8718 | `9d83366abaa53e289127f48d7d986e95efcf6007ef9098baac238a3df5cb00ab` |
| `test/loop.talma` | 26 | 855 | `7a04a185b95053232838982ad5393466df02e34db7eb5d02c16c8c6d2b31c8ff` |
| `test/utf8_invalid.talma` | 34 | 1146 | `acf6740bfb85dc7588b855253f1d3216d8372e2584c9bc056c049f4d6b6fd43b` |
| `test/utf8_noalloc.talma` | 22 | 1694 | `ff4f868194da200d99206386b78be0d9035c37a676e291c065012495703819d0` |
| `test/utf8_valid_big.talma` | 25 | 1835 | `e3016969f543439d3def83642d3b3989aabc0960f047f630d968c1dd402ba0c0` |
| `test/use_buffer.talma` | 8 | 240 | `88bc3fd6096b22ec4f83d96ca3fb271d1ab4aed08b52a819f8355e7c28cfdf43` |
| `test/trap_cap_neg.talma` | 4 | 76 | `d90187a8233dd72a688d7003c58342f8fe9e344b2fcf9254ceb85faa9995c8a3` |
| `test/trap_cap_big.talma` | 4 | 84 | `9da29ba74f0caa3bb3cd3ef6265809f01f5f109c7db1c25971ad8f63f7370cbb` |
| `test/trap_byte_neg.talma` | 5 | 109 | `8e520d6d974c9bfaf35bcb345608387cc950591874c66e552958cfb2316e26bd` |
| `test/trap_byte_hi.talma` | 5 | 125 | `8c8782ba7848ccf8a74f02bce52262189b849d7366391a342fdbb7427ff91b84` |
| `test/trap_set_idx_neg.talma` | 5 | 115 | `16d7389c356f0ba9b473c23d5db3501f0499b45a510bdda3423f5a0ccdeecab3` |
| `test/trap_set_idx_hi.talma` | 5 | 131 | `15c09bf2125a65ee23466ac68a73b39c68a2d5f00a8ba533d18dca9d9de072d8` |
| `test/trap_set_val_neg.talma` | 5 | 131 | `bb4b5a7a337a2f5edf53af28357eb7f38a0a34c2f773956a0a2d5c5d1e1e1a47` |
| `test/trap_set_val_hi.talma` | 5 | 132 | `43cc93160cc05f394db517aa0c495314d0d20e31ec8757115b24cd8fa4b7f134` |
| `test/trap_push_val_neg.talma` | 5 | 113 | `fd570ad9ed785d9dbfd6b4ba31d9d991d10034d1d108c47aaf9a7642b11d14a8` |
| `test/trap_push_val_hi.talma` | 5 | 114 | `61443c98f16f0b71350da85faaf71d82474c7e48246dd2d063cd1b2ca46d3b5d` |
| `test/trap_push_maxlen.talma` | 5 | 139 | `a9b73f6812103a23857954bb0f364796835776097203b5bf8ace2ab2227b7568` |
| `test/trap_append_neg.talma` | 6 | 145 | `4bf71b54891a332860c72ea3b71c3854914ba7892241771f277e972987760a53` |
| `test/trap_append_nullsrc.talma` | 5 | 117 | `0de3cd8246cee2dac70824dfba2e44f1f25774d234f772655419263b4766fbb2` |
| `test/trap_append_overflow.talma` | 6 | 181 | `8de429d6617fa296a52b758796e2021fa2c7bf852d18f8a28c28aa1e0490664c` |
| `test/trap_append_overflow2.talma` | 6 | 161 | `23caac000e0e2cc38c5a3eeb3b90f566013bbee9ef3f46ac01ab683859934ecc` |
