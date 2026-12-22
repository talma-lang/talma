# talma_k1 freeze-readiness: closure arc intake and first leak closures

Built from `tiers/talma_h3/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, x2-x7, d1, h1, h2, and h3 gates, the model corpus, old-root
hashes, frozen records, `D1_HASHES rows=35`, and fixed points stay green on the
x86_64 host. This is the as-built record for `current/PROPOSAL.md` and
`current/FREEZE_READINESS.md`, the closure arc proposal
`arcs/closure/ARC-PROPOSAL.md`, the findings-register grammar and row `F077`,
the CHAMP prototype retirement, the compiler-buffer measured-bound closure, and
the K1a-K1f gate arms. The tier copies all nineteen `tiers/talma_h3/` source
files and `tiers/talma_h3/frozen.clif` byte-identically, changes no compiler
source or seed, and makes no performance claim beyond the recorded compiler
baseline measurements. The ledger `STATE.md` is not edited and no gate
assertion reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `cc9257ac45f14d550dbc40e5b763b1d3138b5405` on `main`, clean
  tree; `tiers/talma_h3/` and `arcs/closure/` did not exist.
- Parent tier `talma_h3`, retained copy at `tiers/talma_h3/` (29 files):
  parent seed `tiers/talma_h3/frozen.clif` 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`,
  byte-identical to `tiers/talma_h2/frozen.clif`; parent source root sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`.
- Current tier `talma_k1` at `current/` has 30 files; copy identity against
  `tiers/talma_h3/` is 20/20 and seed delta is 0.
- Baseline CI on `cc9257a`: merge commit `dd2898c` run `51112893212` green with
  `check` 11m58s (718 s, 20-minute timeout, 16-minute 80% ceiling) and
  `platform-arm64` 1m5s (65 s, 15-minute timeout, 12-minute 80% ceiling); ledger
  run `51112912044` green on the docs-only fast path (5 s and 5 s).
- Frozen closures: `arcs/prereqs/ARC-CLOSURE.md` §7 has 51 data rows;
  `arcs/compiler/ARC-CLOSURE.md` §7 has 25 data rows; both stay unchanged.
- Gate artifacts: `current/check-step.sh` and `current/check-docs.sh` mode 755,
  `bash -n` exit 0; `current/test/{change_policy.py,ci_policy.py,closure_policy.py,compiler_benchmark_policy.py,docs_policy.py,findings_policy.py}`
  and `tools/root_hygiene.py` mode 755 and syntax checked.
- Existing `arcs/` records and `STATE.md` are unchanged; `.github/workflows/ci.yml`
  is unchanged and passes `current/test/ci_policy.py`.

## Rotation, copy identity, and pinned files

`(measured)` `cmp -s` exits 0 for all nineteen source files and `frozen.clif`
against `tiers/talma_h3/` (copy identity 20/20), and every sha256 equals its
`tiers/talma_h3/` counterpart. `current/frozen.clif` is 1232448 bytes with
sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; the
seed delta from `tiers/talma_h3/frozen.clif` is 0. The tier file list is 30
files with no stray or temporary files. All 27 `tiers/talma_h1/` files match
their pinned baseline hashes (pinned h1, 27/27 unchanged), all 28
`tiers/talma_h2/` files match their pinned baseline hashes (pinned h2, 28/28
unchanged), and all 29 `tiers/talma_h3/` files match their pinned baseline
hashes (pinned h3, 29/29 unchanged); `tiers/talma_h3` has 29 files and
`tiers/talma_d1` has 32 files with `D1_HASHES rows=35`. Falsifier: any copy
byte or hash differs, the seed size or hash changes, any pinned `talma_h1`,
`talma_h2`, or `talma_h3` hash differs, or an unexpected file appears.

Pinned `tiers/talma_h3/` hashes from baseline `cc9257a`:

```text
be6bedd444b36300e9c7f837909657057da60bb4598a66e266b9faedd4e9724d  tiers/talma_h3/FREEZE_READINESS.md
c315e8d03e122cfbcdc1b0690c40c3399179e88ee76f51dbc043519759da3c6f  tiers/talma_h3/PROPOSAL.md
1cf9f822b794b9d570234d0e7246921bdd343d2f2a468f6167603b662d21d974  tiers/talma_h3/check-docs.sh
ed974ac5b9100e61d7da20930ac0083443e105114bc3da957c1ab4d2f20afc65  tiers/talma_h3/check-step.sh
85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4  tiers/talma_h3/frozen.clif
0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f  tiers/talma_h3/lib/cmp/base.talma
4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90  tiers/talma_h3/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_h3/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_h3/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_h3/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_h3/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_h3/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_h3/lib/cmp/lexer.talma
eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71  tiers/talma_h3/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_h3/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_h3/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_h3/lib/cmp/parser.talma
5ea7604eed1437ce28c45c849a014df4bb4a882433f37b745c0ae149edee25ba  tiers/talma_h3/lib/cmp/prelude.talma
2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a  tiers/talma_h3/lib/cmp/rc.talma
76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96  tiers/talma_h3/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_h3/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_h3/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_h3/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_h3/src/compiler.talma
2dddd272de174c00413b12db909ca498ce107e09e4bf7fcf21463b1e3e143307  tiers/talma_h3/test/change_policy.py
0633cd033611560411478c516645f508bf6bff788f845477968da23fa0ed8dbf  tiers/talma_h3/test/ci_policy.py
4cc184fbefbe35055e669d6a21794928354e25f8fb92466905078b70b0a27f7a  tiers/talma_h3/test/compiler_benchmark_policy.py
bc5e8041866b1fc204c2dd702a47cf63c13d296fbd609e3e7c9b0871b851181c  tiers/talma_h3/test/docs_policy.py
2a1b1de5aa98eb3b54276679508ceb16f71a494853430c3dc3d35d9e3a4b2d5f  tiers/talma_h3/test/findings_policy.py
```

## Closure arc and findings register evidence

`(measured)` `arcs/closure/ARC-PROPOSAL.md` opens the closure arc with the
complete carried leak and performance inventory (`F020`, `F027`, `F043`,
`F045`, `F046`, `F049`, `F065`, `F066`, `F070`, `F004`, `F008`, `F011`,
`F029`, `F035`, `F037`, `F051`, `F072`, `F074`) and correctness dependencies
(`F013`, `F061`, `F069`, `F077`), the staged split `talma_k1` through
`talma_k5`, per-row owner, pointer, trigger, planned tier, and closure
criterion, the closure evidence rules, the pre-stated 10% compiler benchmark
margin, the no-CI-timing rule, non-claims, and falsifiers. No carried row is
deleted.

`(measured)` `python3 -B current/test/findings_policy.py --root .` exits 0 and
prints `FINDINGS POLICY OK: rows=77
sources=prereqs=51,compiler=25,closure=1 kinds=leak=8,performance=9,correctness=28,diagnostic=12,compatibility=20`.
`docs/FINDINGS.md` carries all 76 carried rows with source `prereqs:7:<n>` and
`compiler:7:<n>` mapped exactly once, plus `F077` with source `closure:1`
(`kind` `correctness`, owner `compiler/tuple lowering tier`, status `open`,
reproducer pointer to `tiers/talma_m3/FREEZE_READINESS.md`, closure criterion
recording before-failing reproducer, after-passing fix or diagnostic, and
fire-on-fault arm, and relation to `F013`/`F061` without merging or dropping
those rows). `F043`, `F046`, and `F066` are `resolved` as retired prototype
findings with evidence pointers to this record and `arcs/closure/ARC-PROPOSAL.md`;
`F049` and `F070` are `resolved` by the measured bound and rationale with
evidence pointers to `benchmarks/compiler/RESULTS.md` and this record. The
carried disposition text is unchanged. Falsifier: a carried row is dropped or
mapped twice, `F077` lacks a required field, or a closure row lacks its
evidence pointer.

## CHAMP prototype retirement evidence

`(measured)` Shipped `arcs/prereqs/lib/std/pre/champ_map.talma` contains the
fail-closed distinct full-hash collision guard `(exit 136)` at line 17 of the
shipped module. The draft
`tiers/talma_r5/test/diagnostics/champ_collision_leak/champ_map_draft.talma`
contains direct `ChampBucketCons` entries and is non-shipped; it lives outside
live roots. The live-root scan of `stdlib/`, `collections/`, `platform/`,
`arcs/prereqs/lib/`, `current/`, and `benchmarks/` finds no `champ_map_draft`
import; occurrences of `champ_map_draft` are confined to the non-shipped draft
and frozen r5 diagnostics under `tiers/talma_r5/`. The
trap fixture `tiers/talma_r5/test/champ_collision_trap.talma` compiles with the
current `talma_k1` compiler and seed and exits 136 under the recorded 4 GB vmem
and 60 s caps with fixture roots `-I arcs/prereqs/lib -I collections/lib -I stdlib/lib`. The
earlier prototype measurement `MFL 17 14 3` and the rationale that arbitrary
collision buckets are deferred and not shipped are recorded. The K1c
fire-on-fault arm mutates a scratch copy of `champ_map.talma` from `exit 136` to
`exit 0` and requires the trap check to fail with a diagnostic. Falsifier: the
shipped guard is absent, a live root imports the draft, the trap fixture does
not exit 136, or the mutated guard mutation passes.

## Compiler-buffer measured bound and rationale

`(derived)` `bufGrow` and `listGrow` double capacity on growth, so the old
backing blocks discarded in each growth chain sum below the final capacity
(geometric series), and the source, output, and AST buffers are process-lifetime
allocations released by the OS at process exit. The recorded measured bound from
`benchmarks/compiler/RESULTS.md` (host `hakim-linux`, `Linux 7.3.8-378.current`,
AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, `-I current/lib`, N=9, warm-up
1, 4 GB vmem and 60 s per-process caps) is 151192 KiB peak RSS and interposer
`malloc=3668348 free=55 live=3668293 requested_bytes=114703032` for 632428
source bytes across 19 compiler files and 1232448 emitted CLIF bytes. Falsifier:
the committed `benchmarks/compiler/RESULTS.md` values differ, the geometric
growth rationale does not hold for a growth chain, or a later named tool
compile-memory bound requires reopening. The reopen trigger stays: a later
named tool compile-memory bound or a measured self-compile peak RSS or
live-bytes increase beyond a recorded bound. This is a measured bound and does
not state a timing threshold or performance claim.

## Policies, docs, and gate arms

`(measured)` `bash current/check-docs.sh` exits 0 and prints
`DOCS POLICY OK: ...`, `COMPILER BENCHMARK POLICY OK: ...`,
`FINDINGS POLICY OK: rows=77
sources=prereqs=51,compiler=25,closure=1 ...`,
`CLOSURE POLICY OK: ...`, and `ROOT HYGIENE OK: ... tiers=55 arcs=5 ...`.
`current/test/closure_policy.py` checks the closure proposal sections and
inventory, `F077`, CHAMP and buffer row statuses and evidence pointers, the
freeze record copy identity, retirement evidence, buffer bound and rationale,
and the no-timing-threshold rule. `current/test/docs_policy.py` retargets
current tier tokens to `talma_k1`, `tiers/talma_h3/`, 55 retained tiers,
`arcs/closure/`, closure proposal and evidence pointers, CHAMP retirement, and
compiler-buffer bound; `current/test/compiler_benchmark_policy.py` keeps the
committed benchmark record checks green. `tools/root_hygiene.py` adds `talma_h3` to active tiers,
`closure` to active arcs, requires `arcs/closure/` in README layout and archive
tokens, and updates retained-tier and arc counts to 55 and 5.

`(measured)` `python3 -B current/test/ci_policy.py .github/workflows/ci.yml`
exits 0 and prints
`CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`;
the workflow is unchanged and passes its timing-token prohibition.
`python3 -B current/test/change_policy.py --files benchmarks/compiler/README.md,benchmarks/compiler/RESULTS.md`
prints `heavy=false`, and
`python3 -B current/test/change_policy.py --files benchmarks/compiler/run.sh`
prints `heavy=true`. The classifier selftest covers both docs as `heavy=false`
and the script as `heavy=true` while retaining every inherited case.

`(measured)` K1a-K1f positive and fire-on-fault arms in
`current/check-step.sh` ran in the local gate: K1a rotation and copy identity
(pinned h1 27/27, h2 28/28, h3 29/29, `D1_HASHES rows=35`, file-list 30 current
and 29 h3 files, copy identity 20/20, seed delta 0, 6 fire-on-fault arms: h1
pin mutation, h3 pin mutation, current extra file, current changed seed,
inherited h2 copy-check extra file and changed seed); K1b compiler benchmark
policy and CI policy positive with 11 compiler benchmark policy and 36 CI
workflow fire-on-fault arms, classifier selftest, root hygiene positive with
13 fire-on-fault arms (including missing `arcs/closure/` live directory, README
layout omission, and missing closure token), and closure proposal positive with
missing-proposal fault; K1c compiler benchmark `--check` equality positive and
mutated-source mismatch fault, classifier selftest, and CHAMP trap exit 136
positive with shipped guard, no draft import, and `exit 136` to `exit 0`
mutation fault; K1d static docs checker positive with 22 docs-policy and 1
wrapper fire-on-fault arms, and closure policy positive with 15 fire-on-fault
arms covering bound values, rationale, evidence pointers, missing sections and
inventory rows, timing threshold injection, root-token removal (`collections/lib`),
`F077`, CHAMP, and buffer status changes; K1e findings policy `rows=77
sources=prereqs=51,compiler=25,closure=1` positive with the 8 inherited fault
arms plus malformed `closure:<n>`, duplicate closure key, missing `F077`, and
blank `F077` faults (13 total); K1f docs, README structure, archive, layout,
forbidden-token, header, no-timing, and no-ledger scans with 6 fire-on-fault
arms (duplicated heading, duplicated fragment, missing header token, stale h2
header token, timing scan injection, ledger scan injection). Falsifier: any
listed fault mutation exits 0 or any positive arm fails.

## Local gate timing and CI projection

`(measured)` Local gate timings on this host: `/usr/bin/time -p bash
current/check-step.sh` exited 0 with final line `all checks passed (.clif size:
1232448 bytes)` and reported `real 271.45`, `user 330.99`, `sys 24.48`
seconds; `bash current/check-docs.sh` reported `real 0.15` seconds (three runs:
0.15, 0.15, 0.14); `bash benchmarks/compiler/run.sh --check` reported
`real 0.84` seconds; the isolated K1a-K1f arm suite with prepared compiler
chain setup reported `real 9.21` seconds (`user 8.20`, `sys 1.08`). The
recorded baseline local gate in `tiers/talma_h3/FREEZE_READINESS.md` is
266.61 seconds, so the local full-gate delta is +4.84 seconds, under the
30-second local addition bound.

`(measured)` Local full-gate delta is +4.84 seconds (271.45 s vs recorded
266.61 s), under the 30-second local addition bound; local `check-docs.sh` is
0.15 s and its closure-policy addition is under 0.1 s. `(hypothesis)` With the
11m58s (718 s) `check` baseline and 1m5s (65 s) `platform-arm64` baseline,
projected `check` is about 12m03s (723 s), below 13 minutes (780 s) and the
16-minute 80% ceiling (960 s), and projected `platform-arm64` stays near 1m5s
and under the 12-minute 80% ceiling (720 s). Falsifier: measured `check`
reaches 13 minutes, `platform-arm64` gains more than 5 seconds from the
additions, or a wall-clock pass/fail assertion is introduced.

`(derived)` No full N=9 baseline run or quiet-machine check runs in CI; CI runs
`current/check-docs.sh` (which includes the closure policy and static compiler
benchmark record check) and `current/check-step.sh` (which includes the
`--check` equality arm and the static policy arms) with no timing assertion.
This tier adds no runtime benchmark row, makes no performance claim beyond the
recorded compiler baseline measurements, and is not a phase-2 tool benchmark.
The parent-versus-child delta is 0 (derived) for the compiler benchmark by copy
identity 20/20 and seed delta 0; falsifier: any compiler source or seed byte
difference or any parent-versus-child emitted CLIF sha difference. The pre-stated
regression margin is 10% for self-compile median wall time, peak RSS, interposer
counts, and matched scaling fixture medians.

## Carried notes and tracked findings

- Copy identity is 20/20 and the seed is unchanged; no compiler source or seed
  delta exists.
- All 29 `tiers/talma_h3/` files, all 28 `tiers/talma_h2/` files, all 27
  `tiers/talma_h1/` files, all 32 `tiers/talma_d1` files, `D1_HASHES rows=35`,
  the frozen closure records, old roots, frozen records, and history stay
  unchanged.
- `docs/FINDINGS.md` carries all 76 carried §7 rows plus `F077` with source
  `closure:1`; the two frozen closure records are not edited; no carried row is
  deleted.
- Existing `arcs/` records and `STATE.md` are unchanged; `.github/workflows/ci.yml`
  is unchanged.
- `talma_k1` changes no compiler source or seed and adds no runtime benchmark
  row; it makes no performance claim beyond the recorded compiler baseline
  measurements. These records are not phase-2 tool benchmarks.
