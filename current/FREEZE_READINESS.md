# talma_k2 freeze-readiness: compiler RC and drop-placement closure

Built from `tiers/talma_k1/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, x2-x7, d1, h1, h2, h3, and k1 gates, the model corpus, old-root
hashes, frozen records, `D1_HASHES rows=35`, pins, and fixed points stay green
on the x86_64 host. This is the as-built record for `current/PROPOSAL.md` and
`current/FREEZE_READINESS.md`. The tier rotates `talma_k1` to retained
`tiers/talma_k1/`, changes the three compiler sources
`current/lib/cmp/borrow.talma`, `current/lib/cmp/rc.talma`, and
`current/lib/cmp/reuse.talma` (the reuse change is the GATE-A raw-`ptr`-field
exclusion preserving the recorded Array/Buffer non-fire contract), freezes the
new child seed, closes `F020`, `F027`,
`F045`, and `F065`, and records the parent-versus-child compiler benchmark
delta in `current/COMPILER_BENCHMARK.md`. Baseline `talma_k1` changed no
compiler source or seed; the inherited `K1a`, `K1b`, `K1c`, `K1d`, `K1e`, and
`K1f` arms remain green. `STATE.md` is not edited and no gate
assertion reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit `bffecfe5d41243390192840bb62065a0bd3d94ba` on `main`, clean
  tree; `tiers/talma_k1/` did not exist; local `current/` was `talma_k1` with
  30 files; parent merge CI run `51128894108` was green (`check` 10m52s or
  652 s, `platform-arm64` 1m10s or 70 s) and ledger run `51128909423` was green
  on the docs-only fast path (7 s and 5 s). CI timeouts are 20 minutes for
  `check` with a 16-minute 80% ceiling and 15 minutes for `platform-arm64` with
  a 12-minute 80% ceiling.
- Parent tier `talma_k1`, retained copy at `tiers/talma_k1/` (30 files): parent
  seed `tiers/talma_k1/frozen.clif` 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`,
  byte-identical to `tiers/talma_h3/frozen.clif` (copy identity 20/20, seed
  delta 0); parent source root sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`, 5164
  bytes; the nineteen compiler source files total 632428 bytes.
- Current tier `talma_k2` at `current/` has 35 files. The three changed compiler
  sources are `current/lib/cmp/borrow.talma` (sha256
  `5213d0ab10b96e4569b1c132713fbde1dca590ad2ea644be3aefe826409b7058`),
  `current/lib/cmp/rc.talma` (sha256
  `6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7`), and
  `current/lib/cmp/reuse.talma` (sha256
  `0fc739ba14c91bb087d7a041875b512ef57aab7b071d5d30ca4bc1ffb179a538`).
  The `reuse.talma` edit excludes types with raw `ptr` fields from GATE-A so
  Array/Buffer keep their recorded non-fire contract while borrow-helper fixes
  apply; `arr_rebuild` now runs clean at `MFL 4 4 0 136` with store count 0.
- Child seed `current/frozen.clif`: 1266105 bytes, sha256
  `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`; delta
  +33657 bytes against the parent seed. Build chain:
  `clif_A` 1273026 bytes sha256
  `be682dc626301271a9dd1724b6b2cf3b4260abd3237f9f4bbfd96b81bde76937`;
  `clif_B` 1266105 bytes sha256
  `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`;
  `clif_C` equals `clif_B` (`cmp` exit 0). `clif_A != clif_B` (`cmp` exit 1):
  the parent k1 compiler lacks the new RC/drop passes and the child k2
  compiler uses them; the fixed point `clif_B == clif_C` is the freeze gate and
  `clif_B` is the frozen seed. The retained k1 tier's baseline copy identity
  is still 20/20 against `tiers/talma_h3/` with seed delta 0.
- Committed baseline `benchmarks/compiler/RESULTS.md` is unchanged: self-compile
  median 0.665344 s, peak RSS 151192 KiB, interposer
  `malloc=3668348 free=55 live=3668293 requested_bytes=114703032`, seed
  equality `cmp` exit 0. Its provenance is verified against retained
  `tiers/talma_k1/frozen.clif` (1232448 bytes, sha256 85ee...) and
  `tiers/talma_k1/src/compiler.talma` (sha256 e357...), not mutable `current/`.
- Frozen closures `arcs/prereqs/ARC-CLOSURE.md` §7 (51 rows) and
  `arcs/compiler/ARC-CLOSURE.md` §7 (25 rows) stay unchanged;
  `docs/FINDINGS.md` has `rows=77` and `closure=1`.

## Rotation, copy identity, pins, and file list

`(measured)` `tiers/talma_k1/` is a byte-identical copy of baseline `current/`
(30 files, modes preserved): `cmp -s` exits 0 for all 30 files and every sha256
matches its pinned row below. All nineteen compiler source files and
`frozen.clif` in `tiers/talma_k1/` match `tiers/talma_h3/` byte-for-byte
(copy identity 20/20), and the retained seed delta against `tiers/talma_h3/`
is 0. All 27 `tiers/talma_h1/` files match pinned h1 (27/27), all 28
`tiers/talma_h2/` files match pinned h2 (28/28), all 29 `tiers/talma_h3/` files
match pinned h3 (29/29), all 30 `tiers/talma_k1/` files match pinned k1
(30/30), `D1_HASHES rows=35` and 32 `talma_d1` files stay unchanged, the model
corpus stays green, and old-root hashes stay unchanged. The current file list
is 35 files: the 30 carried files plus `current/COMPILER_BENCHMARK.md` and
`current/test/{owned_diag_helper_param,f020_literal_temp,f027_errcode_min,f045_tail_builder}.talma`.
Falsifier: any extra or missing file, any pinned hash change, or any seed byte
change.

Pinned `tiers/talma_k1/` hashes:

```text
2a1ead80c2e8c53122fa7bbd427e007e15992880bd14a60dc53a5cc81680d871  tiers/talma_k1/FREEZE_READINESS.md
055a29c479d1dac187ba29a04a3018e539b43b7ed6e10a29e7b0d25d680227b5  tiers/talma_k1/PROPOSAL.md
072d19b1f741f77a405d6626eb3e6cdd5fc83683f6bafcebb451af1df04cbc48  tiers/talma_k1/check-docs.sh
fb27b44ae2d4c7959fdd6ccddf876c5f3e9dbd3ede0cb3e283f73d05f5bb5edd  tiers/talma_k1/check-step.sh
85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4  tiers/talma_k1/frozen.clif
0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f  tiers/talma_k1/lib/cmp/base.talma
4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90  tiers/talma_k1/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k1/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k1/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k1/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k1/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k1/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k1/lib/cmp/lexer.talma
eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71  tiers/talma_k1/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k1/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k1/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k1/lib/cmp/parser.talma
5ea7604eed1437ce28c45c849a014df4bb4a882433f37b745c0ae149edee25ba  tiers/talma_k1/lib/cmp/prelude.talma
2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a  tiers/talma_k1/lib/cmp/rc.talma
76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96  tiers/talma_k1/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k1/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_k1/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k1/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k1/src/compiler.talma
e76c29087ebef81151c7326a681aff07fa45a450db004359be1a6d3676c3c6da  tiers/talma_k1/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k1/test/ci_policy.py
a07d21aba0c79e631d242c7c2b6f474351501e13b833e00ad187040e487172fd  tiers/talma_k1/test/closure_policy.py
284239ae88610159751209e63ca66b75fe90c87396e36452dc110bc110423251  tiers/talma_k1/test/compiler_benchmark_policy.py
6fb632adf6619bbfa91e5d383e43e1d40a958a366f8a7c3d1522a6b37f3e6c81  tiers/talma_k1/test/docs_policy.py
66f6a4cd829141f30a1175e9597e1b3c6477157c0627c2208e93a5a4b54fa9f7  tiers/talma_k1/test/findings_policy.py
```

## Before-failing evidence on parent P

`(measured)` Parent compiler `P` was built from
`tiers/talma_k1/frozen.clif` with `talma_assembler` and `cc` under the 4 GB
vmem and 60 s per-process caps. Fixtures were compiled with `P -I
collections/lib -I stdlib/lib <fixture>` and run under an `LD_PRELOAD`
malloc/free interposer (`MFL <malloc> <free> <live>`) and under
`valgrind-3.28.1 --leak-check=full --error-exitcode=99` on this x86_64 host.
Observed parent results:

- `F027`/`F065`: `current/test/owned_diag_helper_param.talma` exits 0 with
  `MFL 5 1 4` (Valgrind `definitely lost: 80 bytes in 3 blocks`);
  minimal `current/test/f027_errcode_min.talma` exits 0 with `MFL 1 0 1`
  (Valgrind `definitely lost: 24 bytes in 1 blocks`).
- `F020`: `tiers/talma_s3/test/u2_wrappers.talma` exits 0 with `MFL 20 13 7`
  (Valgrind `definitely lost: 187 bytes in 7 blocks`, all `talmaStrCopy`) and
  `tiers/talma_s3/test/u4_decode.talma` exits 0 with `MFL 39 22 17`
  (Valgrind `definitely lost: 538 bytes in 17 blocks`, all `talmaStrCopy`);
  the frozen s3 record listed 7 and 14 blocks, and this fixture carries 17
  direct String-literal argument occurrences, so all 17 literal cells are
  observed definitely lost here. Minimal
  `current/test/f020_literal_temp.talma` exits 0 with `MFL 1 0 1` (Valgrind
  `definitely lost: 29 bytes in 1 blocks`).
- `F045`: `current/test/f045_tail_builder.talma` exits 0 with `MFL 17 1 16`
  (Valgrind `definitely lost: 40 bytes in 1 blocks`).

## After-passing evidence on child B

`(measured)` Child compiler `B` was built from the frozen seed
`current/frozen.clif` (the child self-emit `clif_B`) and compiled the same
fixtures with the same roots and caps. Interposer results:

- `F027`/`F065`: `owned_diag_helper_param.talma` exits 0 with `MFL 5 5 0`;
  `f027_errcode_min.talma` exits 0 with `MFL 1 1 0`.
- `F020`: `u2_wrappers.talma` exits 0 with `MFL 20 20 0`; `u4_decode.talma`
  exits 0 with `MFL 39 39 0`; `f020_literal_temp.talma` exits 0 with
  `MFL 1 1 0`.
- `F045`: `f045_tail_builder.talma` exits 0 with `MFL 17 17 0`.

Every child fixture has `MALLOC == FREE`, `LIVE == 0`, and `MALLOC > 0`, with
the same exit code 0 and output behavior as the parent. Valgrind 3.28.1
`--leak-check=full --error-exitcode=99` exits 0 on all six child fixtures and
reports `ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)` with
no `Invalid read`/`Invalid write` and no definitely lost blocks. Instrument
limits: the interposer counts libc `malloc`/`free` calls only and cannot
attribute allocation sites, see overreads, or observe non-libc storage;
Valgrind cannot see reference-count imbalance that nets to zero and provides
no timing claim; no Valgrind host skip was needed on this host, and on hosts
without valgrind the K2 arms record an explicit named `(K2 Valgrind skip)`
host skip rather than failing the gate.

## Fire-on-fault arms

`(measured)` `current/check-step.sh` retains the inherited h1/h2/h3/k1 pins,
model corpus, old-root and frozen-record checks, and K1a-K1f arms, and adds
K2a-K2f with before-failing and after-passing evidence, positive and fire-on-fault arms:

- K2a rotation/copy identity: 30 pinned k1 hashes, current 35-file list,
  seed and source hashes, fixed point; faults mutate retained k1 pins, add an
  extra current file, and change a current seed byte.
- K2b `F027`/`F065`: parent `MFL 5 1 4` and `MFL 1 0 1`; child
  `MALLOC == FREE`, `LIVE == 0`, Valgrind clean; the borrow mutation
  `scrIsTagReadOnly` -> `isImmediateTagExpr` compiles and links a scratch fault
  compiler and reproduces `MFL 5 1 4` / `MFL 1 0 1`.
- K2c `F020`: parent definite-lost/live literal on u2/u4 and minimal fixture;
  child clean; the `litCopySym` fault (returns 0) compiles and links a scratch
  fault compiler and reproduces `MFL 1 0 1`.
- K2d `F045`: parent `MFL 17 1 16`; child `MFL 17 17 0`; the `tailMoveParam`
  fault (`let moved body`) compiles and links a scratch fault compiler and
  reproduces `MFL 17 1 16`.
- K2e compiler benchmark record policy: baseline `RESULTS.md` unchanged and its
  seed/source facts checked against retained `tiers/talma_k1/`;
  `current/COMPILER_BENCHMARK.md` required fields, parent seed, child seed
  and source, six scaling delta rows, and no timing threshold; faults remove a
  required field, change a seed hash, remove a delta row, and inject a timing
  threshold.
- K2f findings/closure/docs/root policy: `rows=77` with `F020`/`F027`/`F045`/
  `F065` resolved only with recorded evidence pointers; positive and fault arms
  mutate each target status and remove each target evidence pointer; docs,
  README, TIERS, archive, and root-hygiene tokens check `talma_k2`,
  `tiers/talma_k1/`, 56 retained tiers, and arcs=5; inherited forbidden-role,
  no-timing, and no-ledger scans remain.

Check counts and local durations are recorded in the gate summary below.
`(derived)` Retained closure evidence still includes the `CHAMP` shipped
`arcs/prereqs/lib/std/pre/champ_map.talma` fail-closed `exit 136` guard, the
non-shipped `champ_map_draft.talma`, trap fixture
`tiers/talma_r5/test/champ_collision_trap.talma` exit 136 with roots
`-I arcs/prereqs/lib -I collections/lib -I stdlib/lib`, prototype measurement
`MFL 17 14 3`, and the compiler-buffer bound (151192 KiB peak RSS,
114703032 requested bytes, 3668348 malloc, 3668293 live, 632428 source bytes,
1232448 emitted CLIF bytes, `bufGrow`/`listGrow` geometric growth and
process-lifetime buffers) with its reopen trigger.

## Compiler benchmark parent-versus-child delta

`(measured)` Command:
`bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k1/frozen.clif --out current/COMPILER_BENCHMARK.md`
on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
Processor, 32 cores, Solus 4.9 Serenity, cc/gcc 15.2.1, Python 3.14.11),
quiet-machine check passed, N=9 with one warm-up, 4 GB vmem and 60 s
per-process caps, empty-process floor 0.001804 s. Parent seed
`tiers/talma_k1/frozen.clif` 1232448 bytes sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; child
seed `current/frozen.clif` 1266105 bytes sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`;
child source sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`. Self-compile
deltas (child minus parent): median wall time 0.665425 vs 0.665302 s (+0.02%),
peak RSS 156796 vs 155516 KiB (+0.82%), malloc 3819552 vs 3781568 (+1.00%),
free 55 vs 55 (0.00%), live 3819497 vs 3781513 (+1.00%), requested bytes
119138056 vs 118004696 (+0.96%). Six scaling medians child/parent: single
M=250 0.016180/0.016197 (-0.11%), single M=500 0.032279/0.064470 (-49.93%,
parent variance outlier), single M=1000 0.114593/0.114560 (+0.03%), modules
K=10 0.016126/0.016182 (-0.35%), modules K=20 0.032278/0.032307 (-0.09%),
modules K=40 0.114548/0.114568 (-0.02%).
No matched metric increases above the 10% regression margin; the single M=500
negative delta is a parent variance outlier already present in the committed
baseline (`benchmarks/compiler/RESULTS.md` single M=500 variance) and is not
claimed as a compiler speedup. The full record is
`current/COMPILER_BENCHMARK.md`, and `benchmarks/compiler/RESULTS.md` stays
unchanged. `(derived)` compile-time complexity is documented in
`current/PROPOSAL.md` with premises, step, and falsifier.

## Policies, docs, local gate timing, and CI projection

`(measured)` `bash current/check-docs.sh` exits 0 and prints
`DOCS POLICY OK`, `COMPILER BENCHMARK POLICY OK`,
`FINDINGS POLICY OK: rows=77 sources=prereqs=51,compiler=25,closure=1`,
`CLOSURE POLICY OK`, and `ROOT HYGIENE OK: ... tiers=56 arcs=5 ...`.
`current/test/ci_policy.py` passes unchanged `.github/workflows/ci.yml`;
`current/test/change_policy.py` retains all classifications and selftests;
`tools/root_hygiene.py`, `benchmarks/compiler/README.md`, and the checker
`current/test/closure_policy.py` stay green; no runtime benchmark row is added;
`bash benchmarks/compiler/run.sh --check` exits 0 for the new child seed
(1266105 bytes, sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`)
in 0.83 s. `(measured)` Local gate timings on this host: `/usr/bin/time -p
bash current/check-step.sh` exits 0 with final line `all checks passed (.clif
size: 1266105 bytes)` and reports `real 276.03`, `user 334.96`, `sys 24.54`
seconds; `bash current/check-docs.sh` reports `real 0.15` seconds; the full
same-host compiler benchmark run reports `real 25.23` seconds. The recorded
`talma_k1` baseline local gate was 271.45 seconds, so the local full-gate
addition is +4.58 seconds, under the 30-second local-addition bound. K2 arm
counts: K2a has 3 fire-on-fault arms (k1 pin, current extra file, current
changed seed), K2b has 1 borrow mutation checked on both fixtures, K2c has 1
literal mutation, K2d has 1 tail-move mutation, K2e has 4 record faults, and
K2f has 8 target status/evidence faults plus 2 timing/ledger scan faults (20
K2 fire-on-fault checks total). `(hypothesis)` With the baseline 10m52s
(652 s) `check` and 1m10s (70 s) `platform-arm64` and the measured +4.58 s
local gate delta, projected `check` is about 10m57s (657 s), below 13 minutes
and the 16-minute 80% ceiling (960 s), and projected `platform-arm64` stays
near 1m10s under the 12-minute ceiling (720 s) with under 5 s static
addition; no CI job runs N=9 timing, asserts a wall-clock value, or asserts a
timing pass/fail threshold.

## Carried notes and tracked findings

- `F020`, `F027`, `F045`, and `F065` are `resolved` in `docs/FINDINGS.md` with
  evidence pointers to this record, `current/COMPILER_BENCHMARK.md`, and the
  committed fixtures; all 76 carried rows remain mapped exactly once and
  `F077` (`closure:1`) stays open for `talma_k3`.
- `arcs/closure/ARC-PROPOSAL.md`, existing `arcs/**`, `archive/**`,
  `STATE.md`, `.github/workflows/ci.yml`, `benchmarks/compiler/RESULTS.md`,
  and frozen tiers other than the new `tiers/talma_k1/` copy are unchanged; no
  `ARC-AMENDMENT.md` is created.
- No runtime benchmark row is added; no performance claim is made beyond the
  recorded compiler baseline and delta measurements; these records are not phase-2 tool benchmarks.
