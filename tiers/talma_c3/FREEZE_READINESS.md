# talma_c3 freeze-readiness: `i64` `Array` (`std/array`)

Built and self-hosting from the `talma_c2` seed, with all inherited gates and
the model corpus green. This is the as-built record for
`talma_c3/PROPOSAL.md` and the `talma_c3` row of
`talma_collections/ARC-PROPOSAL.md` §5.1. `talma_c3` is the third tier of
phase 1 item 3; `talma_c4` through `talma_c7` remain.

- Source: `talma_c3/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_c2/src/compiler.talma`.
- Parent/frozen seed: `talma_c3/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c2/frozen.clif`.
- Gate command: `bash talma_c3/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 1m40.8s,
  within the unchanged 15-minute CI timeout.
- Gate: `talma_c3/check-step.sh`, 6974 lines, 387527 bytes, mode 755, sha256
  `8c4ea40cc4134c6d04e7fc0663e563f502701dae1797908aa4398d3d71f40009`,
  `bash -n` clean.
- Records: `talma_c3/PROPOSAL.md` (this tier's proposal and as-built record)
  and this file.
- Library modules (`talma_collections/lib/std/`):
  - `array.talma`, 69 lines, 2255 bytes, sha256
    `9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c`.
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
770b1a47973cbf3e926e8a1e150e85ffd6d3587a
$ git status --short
(empty before changes)
$ wc -l talma_c2/src/compiler.talma
12153 talma_c2/src/compiler.talma
$ wc -c talma_c2/src/compiler.talma
626062 talma_c2/src/compiler.talma
$ sha256sum talma_c2/src/compiler.talma talma_c2/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_c2/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_c2/frozen.clif
$ wc -c talma_c2/frozen.clif
1104842 talma_c2/frozen.clif
$ ls talma_collections/lib/std
buffer.talma error.talma option.talma result.talma
$ git ls-tree -r --name-only 770b1a4 talma_c3
(talma_c3 absent at baseline)
```

`talma_c3/src/compiler.talma` and `talma_c3/frozen.clif` were copied with
`cp` and checked with `cmp -s`; both comparisons exited 0. The c1/c2 module
hashes and the eight old stdlib hashes from `ARC-PROPOSAL.md` §2.1 are
rechecked inside C1a, C2a, C2d, C3a, C3c, and C3d; all matched.

## Module contract, compile/run, and emitted layout

`talma_collections/lib/std/array.talma` contains one export form with exactly
`Array` and the seven settled function names, no `use` imports, the four
settled externs (`malloc`, `free`, `memcpy`, `exit`), one data declaration
`(data Array (MkArray (len i64) (cap i64) (data ptr)))`, and three private
helpers (`arrCopyBack`, `arrFreeData`, `arrGrowCap`). The C3a gate checks the
normalized export/import/extern/data text and that no `arrData` text or
exported function exists.

Measured with the seed-built compiler (`talma_c3/frozen.clif` assembled to
`M8`) and both roots `-I talma_collections/lib -I talma_stdlib/lib`:

| check | command condition | observed |
|---|---|---|
| standalone module compile | `M8 -I talma_collections/lib talma_collections/lib/std/array.talma` | exit 0, 12115-byte `.clif`, all seven `%D$$array$$arr*` exports present |
| minimal `use_array` | compile/link/run with both roots | exit 0; under c2-only, old only, and empty roots: exit 1 `module not found` naming `std/array` |
| positive fixture | `positive.talma` | compile exit 0, run exit 0 |
| boundary fixture | `boundary.talma` | compile exit 0, run exit 0 |
| loop fixture | `loop.talma` | compile exit 0, run exit 0 |
| `arr_rebuild` control | `arr_rebuild.talma` | compile exit 0, run exit 0; emitted `store.i64` count 0 |
| traps | 7 `trap_*.talma` fixtures | each compile exit 0, run exit 136 |

Before-failing diagnostics observed in the scratch roots:

```
tier11: talma_c3/test/use_array.talma:1:1: module not found: module search: std/array searched: talma_c3/test/ /tmp/c3work/ev/c2only
tier11: talma_c3/test/use_array.talma:1:1: module not found: module search: std/array searched: talma_c3/test/ talma_stdlib/lib
tier11: talma_c3/test/use_array.talma:1:1: module not found: module search: std/array searched: talma_c3/test/ /tmp/c3work/ev/emptyI
```

Positive `.clif` symbols verified by exact `grep -F`: all seven
`%D$$std_2farray$$arr*` functions, `%v$$std_2farray$$MkArray`,
`%v$$std_2farray$$MkArrayLen`, `%v$$std_2farray$$MkArrayCap`,
`%v$$std_2farray$$MkArrayData`, and `%talmaDropT$$std_2farray$$Array`. The
emitted standalone and positive `.clif` have no function matching
`function %...$$arrData(`.

**Derived layout and measured constants.** From the A4 header rule (16-byte
header, payload at `base + 16`, 8-byte slots), the `Array` cell is 40 bytes,
backing storage is `cap * 8` bytes, and a slot value is 8 bytes. The `ptr`
field is unowned under the existing drop rule (F3), so the synthesized `Array`
drop walker frees only the 40-byte cell; `arrFree` frees the backing store.
Falsifier: any measured cell size differing from 40 bytes or backing size
differing from `cap * 8` bytes.

## T18 non-fire finding and reproducer

**Reproducer.** `talma_c3/test/arr_rebuild.talma` defines
`arrRebuild (a Array) -> Array` matching `MkArray len cap data` and
reconstructing `mkArray len cap data`. Compiled through the c2 seed with
`-I talma_collections/lib -I talma_stdlib/lib`, it emitted:

```
function %D$$arr_5frebuild$$arrRebuild(i64) -> i64 tail {
    fn0 = %talmaIncRc sig0
    fn1 = %v$$std_2farray$$MkArrayLen sig1
    fn2 = %v$$std_2farray$$MkArrayCap sig2
    fn3 = %v$$std_2farray$$MkArrayData sig3
    fn4 = %talmaDropT$$std_2farray$$Array sig4
    fn5 = %v$$std_2farray$$MkArray sig5
block0(v0: i64):
    v1 = call fn0(v0)          ; talmaIncRc on the parameter
    v2 = iconst.i64 4
    v3 = isub v1, v2
    v4 = load.i32 v3           ; A4 tag read (loadI32 (isub (tVar g) 4))
    ...
    v8 = call fn1(v1)
    v9 = call fn2(v1)
    v10 = call fn3(v1)
    v11 = call fn4(v1)
    return_call fn5(v8, v9, v10) ; %v$$std_2farray$$MkArray retained
}
```

Measured outputs:

```
$ sed -n '/function %D.*arrRebuild(/,/^}/p' arr_rebuild.clif | grep -c 'store.i64'
0
$ ./arr_rebuild
exit 0
```

The same `bufRebuild` shape on `MkBuffer`, compiled through the same seed,
emitted `store.i64=0`, retained `%v$$std_2fbuffer$$MkBuffer`, and emitted one
`talmaIncRc` on the parameter; it ran exit 0. The recursive `Lst` control
`talma_tier18/test/reuse/reuse_fires_clean.talma` through the same seed emitted
2 `store.i64` in `%D$$reuse_5ffires_5fclean$$mapId` and ran exit 7.

**Mechanism trace.** A4 match lowering emits the tag read
`(loadI32 (isub (tVar g) 4))` (`emitTagReadTerm` at
`talma_c2/src/compiler.talma:4467`). `paramEscapesFix`'s `TSwitch` arm
(`:4180`) skips the scrutinee walk only when `isImmediateTagExpr` (`:5669`)
returns 1; `isImmediateTagExpr` matches only the R1 immediate-aware `TIf`
shape `(if (iand t 1) (ishr t 1) (getField t 0))`. The `loadI32` and `isub`
builtins are outside the `paramEscapesFix` borrow whitelist (`:4192-4193`), so
the walk falls to `paramEscapesFixArgsAny`, which recurses on the bare tag-read
variable and scores it as escaping. `calleeParamEscapes` is then 1, and
`defnConsumeTransfers` (`:4525`) requires `calleeParamEscapes == 0`, so the
same-variant transfer is rejected. The `MkArray` constructor call remains.
Falsifier: a compiler change or fixture under the same c2 seed that emits
in-place stores for `arrRebuild` while retaining the settled declaration.

**Owner, trigger, and trade-off.** Owner: compiler/reuse tier. Trigger: a
compiler tier that fixes `paramEscapesFix`/`isImmediateTagExpr` handling of
non-immediate tag reads (for example the A4 `(loadI32 (isub (tVar g) 4))`
shape) or otherwise makes T18 fire on the settled `Array`/`Buffer`
declarations. The trade-off is that `talma_c3` does not prove T18 reuse for
`Array` cells; it proves the array API, bounds/overflow traps, growth/copy/free
behavior, allocation counts, and interposer/Valgrind cleanliness without
relying on reuse. The `Array` declaration is not changed to a recursive or
dummy-variant shape to force reuse.

## Gate evidence

`bash talma_c3/check-step.sh` ran from the repository root in 1m40.8s and
exited 0 with the final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, C1, and C2 all passed with the three recorded
module-set list extensions. The C3 block printed:

```
(C3a) arrRebuild control store.i64=0 (T18 non-fire recorded in FREEZE_READINESS; no reuse gate claim)
(C3a) c3 module, exports, externs, standalone, c1/c2/old hashes, positive/boundary, before-failing ok
loop MFL: MFL 32 32 0
pos MFL: MFL 33 33 0
valgrind valgrind-3.28.1 clean on loop (==25052== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
valgrind valgrind-3.28.1 clean on pos (==25059== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
(C3b) instrument limits: interposer counts malloc/free only and cannot attribute a field leak; valgrind does not see RC imbalance; poison is not available on raw libc backing stores; fixed point is blind to library modules
(C3b fault guard_get_idx_hi) trap fixture rc=0 (no longer 136) under mutation
(C3b fault guard_get_idx_neg) trap fixture rc=0 (no longer 136) under mutation
(C3b fault guard_set_idx_hi) trap fixture rc=0 (no longer 136) under mutation
(C3b fault guard_set_idx_neg) trap fixture rc=0 (no longer 136) under mutation
(C3b fault growth_cand) fixture failed rc=1 under mutation
(C3b fault growth_floor) fixture failed rc=1 under mutation
(C3b fault growth_threshold) fixture failed rc=139 under mutation
(C3b fault growth_copy) fixture failed rc=1 under mutation
(C3b fault growth_free) fixture rc=0 LIVE=3 under mutation
(C3b fault overflow_len) trap fixture rc=139 (no longer 136) under mutation
(C3b fault overflow_threshold) fixture failed rc=139 under mutation
(C3b fault overflow_cap) trap fixture rc=0 (no longer 136) under mutation
(C3b fault free_removed) loop rc=0 LIVE=8
(C3c) 7 trap fixtures all exit 136
(C3c) no reuse/transmute pass/fail claim in c3
(C3d) c3/c2 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, module/old hashes ok
```

**Before-failing arms.** `use_array.talma` compiles and runs exit 0 with both
current roots. Under a scratch `-I` root containing only the four c1+c2
modules, under `-I talma_stdlib/lib` only, and under an empty `-I` root,
compilation fails with `module not found` naming `std/array` (exact diagnostics
above). Baseline at `770b1a4` had `talma_c3/` and `array.talma` absent.

**Positive, boundary, and trap fixtures.** `positive.talma` covers `arrNew` cap
0, cap 8, floor growth from cap 2, and growth 8 to 16; `arrLen`/`arrCap`;
`arrGet`/`arrSet` on index 0 and `len - 1`; `arrPush` with capacity and with
growth; old element preservation; `arrSet` same-handle equality and mutation;
`arrFree` return 0. `boundary.talma` covers fabricated `mkArray` values with
`data == 0` (including `len`/`cap` at `maxSlot` and `half`), near-half
non-growing `arrPush` into a static 8-byte slot without a huge allocation,
empty `arrNew 0`, first push floor 8, cap 8 to 16 growth, and `arrFree` on null
data. Both exit 0. All seven trap fixtures compile and run exit 136:

```
trap_cap_big run=136
trap_cap_neg run=136
trap_get_idx_hi run=136
trap_get_idx_neg run=136
trap_push_maxlen run=136
trap_set_idx_hi run=136
trap_set_idx_neg run=136
```

**Interposer and Valgrind.** The c3 interposer counts libc `malloc` and `free`
calls and prints `MFL <malloc> <free> <live>`. `loop.talma` (8 iterations)
reports `MFL 32 32 0`; `positive.talma` reports `MFL 33 33 0`. Valgrind 3.28.1
with `--leak-check=full --error-exitcode=99` exits 0 on both and reports
`ERROR SUMMARY: 0 errors from 0 contexts`, no invalid reads or writes, and no
definite leak. When Valgrind is absent the gate prints an explicit info skip
and records the host condition. Instrument limits: the interposer counts
malloc/free calls only and cannot attribute a missing free to a field;
Valgrind does not see RC imbalance that nets to zero; poison and dec-below-zero
cover Talma cells and do not cover raw libc backing stores freed through
`arrFree`; the fixed point is blind to library-only modules.

**Fire-on-fault arms** (all use match-nonempty `sed` assertions checked with
`cmp -s`; faults run on scratch library copies with the mutated array module
and the unchanged c1/c2 modules):

| fault | mutation | measured result |
|---|---|---|
| `guard_get_idx_hi` | `arrGet` index guard `icmpGe` -> `icmpGt` | `trap_get_idx_hi` exits 0, no longer 136 |
| `guard_get_idx_neg` | `arrGet` index guard `icmpLt i 0` -> `icmpLt i -1` | `trap_get_idx_neg` exits 0, no longer 136 |
| `guard_set_idx_hi` | `arrSet` index guard `icmpGe` -> `icmpGt` | `trap_set_idx_hi` exits 0, no longer 136 |
| `guard_set_idx_neg` | `arrSet` index guard `icmpLt i 0` -> `icmpLt i -1` | `trap_set_idx_neg` exits 0, no longer 136 |
| `growth_cand` | `arrGrowCap` `(imul cap 2)` -> `(imul cap 4)` | positive fixture exits 1 (capacity assertion fails) |
| `growth_floor` | `arrGrowCap` floor `8` -> `4` | positive fixture exits 1 (first push cap assertion fails) |
| `growth_threshold` | `arrGrowCap` `(icmpGt cap 576460752303423487)` -> `(icmpGt cap 5)` | positive fixture exits 139 (huge candidate allocation fault) |
| `growth_copy` | `arrCopyBack` `(memcpy dst src (imul n 8))` -> `(memcpy dst src 0)` | positive fixture exits 1 (old element preservation fails) |
| `growth_free` | `arrPush` old-backing free -> `(let _ data 0)` | positive exits 0 with interposer `LIVE=3` |
| `overflow_len` | `arrPush` `icmpGe len maxSlot` -> `icmpGt` | `trap_push_maxlen` exits 139, no longer 136 |
| `overflow_threshold` | `arrGrowCap` `icmpGt cap half` -> `icmpLt cap half` | positive fixture exits 139 (huge candidate allocation fault) |
| `overflow_cap` | `arrNew` `icmpGt cap maxSlot` -> `icmpGt cap (maxSlot + 1)` | `trap_cap_big` exits 0, no longer 136 |
| `free_removed` | `arrFree` body -> `(let _ (mkArrayData a) 0)` | loop exits 0 with interposer `LIVE=8` |

No arm leaves the target passing. The fault arms that crash use `ulimit -c 0`
so no core file remains.

**Inherited gate preservation.** `diff -u talma_c2/check-step.sh
talma_c3/check-step.sh` contains the top-level `SRC`/`PARENT_FROZEN`,
echo, and steps (1)-(8) label adaptations; the three module-set list
extensions; and the appended C3 block before the final size line. No other
inherited assertion, fixture, cap, timeout, threshold, model-corpus call, or
older-tier path reference is changed. The three list extensions are exactly:

```
- [ "$C1MOD" = "buffer.talma error.talma option.talma result.talma " ] \
+ [ "$C1MOD" = "array.talma buffer.talma error.talma option.talma result.talma " ] \
- [ "$C2MOD" = "buffer.talma error.talma option.talma result.talma " ] \
+ [ "$C2MOD" = "array.talma buffer.talma error.talma option.talma result.talma " ] \
- [ "$C2DMOD" = "buffer.talma error.talma option.talma result.talma " ] \
+ [ "$C2DMOD" = "array.talma buffer.talma error.talma option.talma result.talma " ] \
```

**Identity checks.** `cmp -s` verifies `talma_c3/src/compiler.talma` equals
`talma_c2/src/compiler.talma` and `talma_c3/frozen.clif` equals
`talma_c2/frozen.clif`; fixed-point gates (5) `clif_A == clif_B` and (8)
`clif_B == clif_C` match; `talma_c3/frozen.clif` equals converged `clif_B`,
size 1104842, sha256 `390b27a0...`; c3 source sha256 `f0b7c6ac...`; own
`.clif` has zero prelude functions; source has no top-level `use`/`export`;
seed self-reproduction (`B` emitting `$SRC`) equals `talma_c3/frozen.clif`;
old stdlib, c1, and c2 module hashes match; `talma_collections/lib/std`
contains exactly `array.talma buffer.talma error.talma option.talma
result.talma`.

## Measurement evidence: commands and outputs

Baseline and identity commands are listed above. Representative allocation
probes were compiled with the c2 seed and both roots, then run under
`LD_PRELOAD=/tmp/c3work/mc.so` (the same interposer source embedded in
`talma_c3/check-step.sh`). The probe sources were temporary files outside the
repository and were removed. Observed outputs:

```
p_new0:       MFL 1 1 0     (arrNew 0 + arrFree)
p_new4:       MFL 2 2 0     (arrNew 4 + arrFree)
p_new4_nofree:MFL 2 1 1     (arrNew 4 + arrLen, no arrFree)
p_len_cap:    MFL 1 1 0     (arrNew 0 + arrLen + arrCap + arrFree)
p_new0_push:  MFL 3 3 0     (arrNew 0 + arrPush + arrFree)
p_new8_grow:  MFL 12 12 0   (arrNew 8 + 9 pushes + arrFree)
p_getset:     MFL 3 3 0     (arrNew 4 + arrPush + arrSet + arrGet + arrFree)
positive:     MFL 33 33 0
loop:         MFL 32 32 0   (8 iterations)
```

The fault-arm probes measured `growth_free` positive `MFL 33 30 3` and
`free_removed` loop `MFL 32 24 8`. These counts match the derived layout table
and allocation rules in `PROPOSAL.md` §4. Falsifier: any representative path
reporting different `MALLOC`/`FREE` counts, a non-zero `LIVE` after its
`arrFree`, or a fault arm with `LIVE == 0`.

## Measurement statement

`talma_c3` makes no performance claim. The compiler source, seed, old stdlib
source, and existing cell shapes are unchanged, so the existing five workloads
and the strings benchmarks are not affected and were not rerun. No
`talma_c3/RESULTS.md` is added. `BENCHMARKS.md` changes only the current-gate
sentence and adds the c3 no-performance-claim note; all benchmark numbers and
historical records are unchanged. If an array timing measurement is recorded
later, it must follow `docs/PERFORMANCE_DISCIPLINE.md` with at least three
input sizes, exact commands, machine, caps, N, minimum/median/variance, flags,
instrument limits, and `RESULTS.md`.

## Deviations and limitations

- The only inherited assertions changed are the three module-set list lines
  recorded above. `talma_c1` files, c1/c2 module source, old stdlib,
  `talma_m8`, `talma_build.sh`, `docs/TOOL_LANGUAGE_PLAN.md`, `RESULTS.md`, and
  Fungal files are untouched.
- The T18 reuse/transmute gate is dropped after the measured non-fire; the
  arc amendment records the open item, owner, and trigger. The `arr_rebuild`
  fixture is retained as a control and non-fire reproducer; C3a compiles and
  runs it exit 0 and prints the `store.i64` count without asserting reuse.
- `loop.talma` wraps its body in the non-tail `let r ... r` value shape so the
  `arrSet` same-handle alias and array cells drop; this is the c1/c2 tracked
  drop-shape requirement, not a compiler fix.
- Fire-on-fault arms that remove an overflow guard or growth threshold cause
  out-of-bounds stores or huge candidate allocations in the mutated fixture
  and exit 139; the gate requires the target to no longer exit 136 or to fail,
  and runs use `ulimit -c 0` so no core file remains.
- Extra fixtures beyond positive/boundary/use were added for per-trap exit 136,
  the loop interposer/Valgrind arms, fault targets, and the documented
  `arrRebuild` non-fire control.
- No compiler or runtime fix is included for any carried finding.

## Findings disposition

- **Growable string builder**: remains resolved for byte construction by c2
  `Buffer`; c3 adds no `StringBuilder`.
- **F3 data-without-malloc latent crash and `ptr` field drop**: `array.talma`
  declares the `malloc` extern; the compiler crash is not fixed. `ptr` fields
  remain undropped; `arrFree` is explicit and `Array` drop frees only the cell.
  Reproducer pointer: removing the module's `malloc` extern in a scratch copy
  reproduces the inherited compiler failure recorded in c1/c2.
- **c1/c2 tracked findings**: generic accessor direct surface calls and
  same-handle/tail RC drop behavior are not fixed. Array fixtures use inline
  calls, non-tail `let r ... r` value shapes, and `i64`-only loop state so cells
  and backing free; no new array-specific compiler defect is claimed.
- **`stringCopy` reconciliation, F2 byte transport, noncharacter policy**:
  carried; c3 fixtures use ASCII source and no String conversion.
- **`bufPushDec`/F1, M9a/M9b poison tail, G10 fault algebra, prelude-scan
  conservatism**: carried; no runtime prelude, poison, or scan change. Poison
  does not cover raw libc backing stores; interposer and Valgrind observe
  malloc/free and invalid access only.
- **T18 reuse non-fire on nonrecursive single-variant `Array`/`Buffer`**: open;
  c3 drops the fired reuse gate; arc claim corrected in §3.1/§3.3/§5.1 and
  recorded in §7/§8. Owner compiler/reuse tier; trigger a compiler tier that
  fixes `paramEscapesFix`/`isImmediateTagExpr` handling of non-immediate tag
  reads or otherwise makes T18 fire on the settled declaration.
- **No performance claim**: explicit in this file and `PROPOSAL.md`; no
  benchmark rerun or headline change.

## Fixture records

All fixtures are committed text; no binaries are committed.

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/positive.talma` | 123 | 5953 | `1fb16a9bc1f6ea3525a4e06225040b22fd26103c98b9092de3133dc606ac97d5` |
| `test/boundary.talma` | 74 | 3822 | `ba2c28f424c00038c6cc7cf9daeea2e9d0e7c7c3fd8d9bd528d84d5b1373ce5b` |
| `test/loop.talma` | 33 | 1280 | `ccbd1032e8936c0db18adfa1b71bef3c31d1466a65712ba407573c0b4afd53a0` |
| `test/arr_rebuild.talma` | 18 | 521 | `6073af4b9825c5fd7396270374083e0f2c6714572e632d67ace3359efb1c2c8c` |
| `test/use_array.talma` | 8 | 235 | `d3a9edf28bf035f1826dce41d95dd5eb9b8d936810f22d3ee07f45ccfbd77872` |
| `test/trap_cap_neg.talma` | 4 | 75 | `1908f511c910adf6b35a99f7b705a3373b21eaa70c56f9178bec31dfa708319a` |
| `test/trap_cap_big.talma` | 4 | 101 | `3a146ad4fa5fa6a39f73f0be36d366adf5c4e8759690b3ef7c1209f83cc1aba5` |
| `test/trap_get_idx_neg.talma` | 5 | 107 | `9dccc5b5491a2c7e702e98a38a5858e896cb69c0b9b8cf9dec9359bbc01bba32` |
| `test/trap_get_idx_hi.talma` | 6 | 143 | `eb71130566b979b687a9d0a9e385bac30317de62b0f7f3e41c9af7541da8bce2` |
| `test/trap_set_idx_neg.talma` | 5 | 109 | `916d0e97e48443e669aa750e29ccc5782eeb2da575f1b9693d7795b17820886f` |
| `test/trap_set_idx_hi.talma` | 6 | 145 | `4850155b350caf2a5de9a573098f1c5038d0ecca9bcc801b68fde68618960bee` |
| `test/trap_push_maxlen.talma` | 5 | 151 | `8f748329dfe8e25ef24ba013ef18a9576e4871cd93ee6c58a28a09d487a9a264` |
