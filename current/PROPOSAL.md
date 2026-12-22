# talma_k2 proposal: compiler RC and drop-placement closure

As-built proposal for the closure-arc compiler RC and drop-placement tier:
rotate `talma_k1` to retained `tiers/talma_k1/`, change the compiler sources
`current/lib/cmp/borrow.talma`, `current/lib/cmp/rc.talma`, and
`current/lib/cmp/reuse.talma` (the reuse change is the GATE-A raw-`ptr`-field
exclusion preserving the recorded Array/Buffer non-fire contract), freeze the
new child seed, close `F020`, `F027`,
`F045`, and `F065` with before-failing and after-passing reproducers, interposer
and Valgrind evidence, fire-on-fault arms `K2a`-`K2f`, and record the
parent-versus-child compiler benchmark delta. The parent tier is `talma_k1`;
the baseline is `main` at `bffecfe5d41243390192840bb62065a0bd3d94ba`, clean tree.
This record is `current/PROPOSAL.md`; tier evidence is recorded in
`current/FREEZE_READINESS.md` and `current/COMPILER_BENCHMARK.md`.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline and scope

`(measured)` At baseline `bffecfe5d41243390192840bb62065a0bd3d94ba`, `current/`
is `talma_k1` with 30 files; `current/frozen.clif` is 1232448 bytes with sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`;
`current/src/compiler.talma` sha256 is
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; the
nineteen compiler source files total 632428 bytes; `tiers/` has 55 retained
tiers and no `tiers/talma_k1/`; `arcs/` has `closure`, `compiler`, `prereqs`,
`strings`, and `surface`; `docs/FINDINGS.md` has 77 rows (`prereqs:7:1..51`,
`compiler:7:1..25`, plus `F077` with source `closure:1`). Merge CI run
`51128894108` is green with `check` 10m52s (652 s) and `platform-arm64` 1m10s
(70 s); ledger run `51128909423` is green on the docs-only fast path with
`check` 7 s and `platform-arm64` 5 s. CI timeouts are 20 minutes for `check`
with a 16-minute 80% ceiling and 15 minutes for `platform-arm64` with a
12-minute 80% ceiling.

`(derived)` The new retained tier is `tiers/talma_k1/`, a byte-identical copy
of baseline `current/` (30 files, same modes). The new current tier is
`talma_k2` at `current/` with 35 files: the thirty copied files with updated
records, policies, and fixtures, plus `current/COMPILER_BENCHMARK.md` and four
fixtures `current/test/{owned_diag_helper_param,f020_literal_temp,f027_errcode_min,f045_tail_builder}.talma`.
No `arcs/**` record, `STATE.md`, `.github/workflows/ci.yml`,
`benchmarks/compiler/RESULTS.md`, frozen tier, or archive changes.

## Rotation and copy identity

`(measured)` All thirty `tiers/talma_k1/` files match the baseline `current/`
tree byte-for-byte with modes preserved. The nineteen compiler source files
and `frozen.clif` in `tiers/talma_k1/` are byte-identical to `tiers/talma_h3/`
(copy identity 20/20); the retained seed is 1232448 bytes with sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` and seed
delta 0 against `tiers/talma_h3/frozen.clif`. All 27 `tiers/talma_h1/` files
match pinned h1 (27/27), all 28 `tiers/talma_h2/` files match pinned h2
(28/28), all 29 `tiers/talma_h3/` files match pinned h3 (29/29), and all 30
`tiers/talma_k1/` files match pinned k1 (30/30); `D1_HASHES rows=35` and the
32 `talma_d1` files stay unchanged. Falsifier: any copy byte, pinned hash, or
file count differs.

`(measured)` The new `current/` changes the three compiler sources
`current/lib/cmp/borrow.talma` (sha256
`5213d0ab10b96e4569b1c132713fbde1dca590ad2ea644be3aefe826409b7058`),
`current/lib/cmp/rc.talma` (sha256
`6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7`), and
`current/lib/cmp/reuse.talma` (sha256
`0fc739ba14c91bb087d7a041875b512ef57aab7b071d5d30ca4bc1ffb179a538`, the
GATE-A raw-`ptr`-field exclusion preserving the recorded Array/Buffer non-fire
contract); the source root remains `e357c7f2...`, and the new child
seed `current/frozen.clif` is 1266105 bytes with sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`, delta
+33657 bytes against the parent seed. The build chain `P -> clif_A -> A ->
clif_B -> B -> clif_C` yields `cmp` exit nonzero between `clif_A` and
`clif_B` (the parent k1 compiler lacks the new RC/drop passes) and `cmp` exit
0 between `clif_B` and `clif_C` (fixed point); `clif_B` is the frozen seed.
Falsifier: any other compiler source differs, `clif_B != clif_C`, or the seed
size or hash differs.

## Compiler changes and derived complexity

`(derived)` In `current/lib/cmp/borrow.talma`, `paramEscapesFix` on a `TSwitch`
now recognizes the tag-read borrow with `scrIsTagReadOnly` instead of only
`isImmediateTagExpr`. The recognizer recognizes the A5 `(getField (TVar t) 0)`
shape, the A4 `(loadI32 (isub (TVar t) 4))` shape, and the immediate-aware
tag-expr. A matched helper parameter read only by the scrutinee and primitive
binders therefore stays borrow-classified instead of owned; callers no longer
inc a borrow parameter, and `paramDropOwned` correctly excludes it. This
closes `F027` and `F065` (`MFL 5 1 4` and `MFL 1 0 1`). Falsifier: a matched
helper parameter still leaks, or a callee that stores/returns a matched value
becomes borrow-classified and under-counts.

`(derived)` In `current/lib/cmp/rc.talma`, `litCopySym` recognizes a fresh
String-literal cell expression `(stringCopy (addrOf __strlitN) len)`;
`wrapLitCall` binds such an argument to a synthetic temporary name derived from
the unique literal symbol and drops the temporary after a borrow/read builtin
call or a direct call whose callee parameter is borrow-classified, while
leaving owned-parameter transfer positions and bound-literal behavior
unchanged. Fresh-per-evaluation allocation count stays one cell per literal
evaluation. This closes `F020`. Falsifier: a direct String-literal argument
still leaks, a bound literal changes allocation or drop behavior, or a literal
passed to an owned parameter is dropped while the callee also owns it.

`(derived)` In `current/lib/cmp/rc.talma`, `rcCountUses`/`dropIncVar` and
`tailMoveParam` move an owned parameter reference at a self tail call when the
parameter occurs exactly once across the tail-call arguments: the `talmaIncRc`
wrapper injected at a retaining constructor argument is removed so the
constructed structure owns the frame reference. `paramDropOwned` applies
`tailMoveParam` before `placeDeadDrop`. This closes `F045` at `MFL 17 1 16` (child `MFL 17 17 0`).
Falsifier: the tail-recursive builder still leaks, a multi-occurrence parameter
is under-counted, or a non-self tail call changes ownership.

`(derived)` In `current/lib/cmp/reuse.talma`, `typeHasPtrField` keeps GATE-A
consume-transfer from transmuting DataTypes with raw `ptr` fields, preserving
the recorded Array/Buffer non-fire contract while the borrow-helper fixes
apply. This adds a bounded variant-field scan inside `defnConsumeTransfers`;
falsifier: a GATE-A fire control loses reuse, or Array/Buffer emits in-place
stores.

`(derived)` The new tag-read classification adds O(1) work per match
scrutinee. `wrapLitCall` scans a call's argument list once (O(n) in arity) and
adds one drop per recognized literal temporary. `tailMoveParam` walks the tail
spine once per owned tracked parameter and `rcCountUses`/`dropIncVar` walk the
tail-call argument terms once (O(params x body) per definition), inside the
existing `captureRewriteDefns` pass; no new whole-program pass or asymptotic
class is added. Compile-time work remains linear in source AST size for the
existing passes plus this bounded per-definition tail scan. Falsifier: a
measured self-compile time, peak RSS, interposer count, or matched scaling
median regression above the 10% margin.

## Findings closure and benchmark margin

`(measured)` `docs/FINDINGS.md` keeps all 76 carried rows mapped exactly once
plus `F077` with source `closure:1` (`rows=77
sources=prereqs=51,compiler=25,closure=1`), and sets `F020`, `F027`, `F045`,
and `F065` to `resolved` with evidence pointers to
`current/FREEZE_READINESS.md`, `current/COMPILER_BENCHMARK.md`, and the
committed fixtures. Carried disposition text stays unchanged. Before-failing
parent evidence on `P` built from `tiers/talma_k1/frozen.clif` is `MFL 5 1 4`
(`owned_diag_helper_param`), `MFL 1 0 1` (minimal `errCode` and minimal
literal), `MFL 17 1 16` (tail builder), and interposer live counts 7 and 17 on
`u2_wrappers`/`u4_decode`; child `B` yields `MALLOC == FREE`, `LIVE == 0`,
`MALLOC > 0` on all fixtures and Valgrind `ERROR SUMMARY: 0 errors`.

`(measured)` The exact quiet-host same-session command
`bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k1/frozen.clif --out current/COMPILER_BENCHMARK.md`
runs N=9 with one warm-up under 4 GB vmem and 60 s per-process caps on
`hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
Processor, 32 cores). Self-compile median wall time is 0.665302 s parent
versus 0.665425 s child (+0.02%), peak RSS 155516 versus 156796 KiB (+0.82%),
and interposer malloc/free/live/requested bytes 3781568/55/3781513/118004696
versus 3819552/55/3819497/119138056 (+1.00% malloc, 0.00% free, +1.00% live,
+0.96% requested bytes). All six scaling medians stay within -0.11% to +0.03%
except the parent single M=500 outlier of 0.064470 s versus child 0.032279 s.
No matched metric increases above the 10% regression margin; the single M=500
negative delta is a parent variance outlier already present in the committed
baseline (`benchmarks/compiler/RESULTS.md` single M=500 variance) and is not
claimed as a compiler speedup. The committed baseline
`benchmarks/compiler/RESULTS.md` is unchanged and its provenance is verified
against retained `tiers/talma_k1/`. Falsifier: any relative delta
above 10%, or a missing required benchmark field.

## Non-claims and CI projection

`(derived)` `talma_k2` adds no runtime benchmark row and makes no performance claim beyond the recorded compiler baseline and delta measurements; these
records are not phase-2 tool benchmarks. The checker set is
`current/test/findings_policy.py`, `tools/root_hygiene.py`,
`current/test/compiler_benchmark_policy.py`, `current/test/closure_policy.py`,
and `benchmarks/compiler/README.md` with the inherited `K1a`, `K1b`, `K1c`,
`K1d`, `K1e`, `K1f` and new `K2b`, `K2c`, `K2d`, `K2e` arms, all reporting the
`parent-versus-child delta`. Child results include `MFL 5 5 0`, `MFL 1 1 0`,
and `MFL 17 17 0`. It does
not change emitted-program runtime semantics or literal value semantics. No
`ARC-AMENDMENT.md` is needed; interposer and Valgrind evidence names host
skips if any (none on this host); each row keeps its closure criterion and
The carried row list stays in `arcs/closure/ARC-PROPOSAL.md`; `arcs/closure/ARC-PROPOSAL.md` already assigns
these rows to `talma_k2`. Existing `arcs/**`, `STATE.md`,
`.github/workflows/ci.yml`, `benchmarks/compiler/RESULTS.md`, and frozen
tiers/archive stay unchanged.

`(hypothesis)` Local `current/check-docs.sh` stays under 1 second and local
`current/check-step.sh` adds no more than 30 seconds over the recorded
`talma_k1` local gate duration; projected `check` stays below 13 minutes under
the 16-minute 80% ceiling and projected `platform-arm64` stays near 1m10s
under the 12-minute 80% ceiling. Falsifier: local full-gate addition exceeds
30 seconds, projected `check` reaches 13 minutes, `platform-arm64` gains more
than 5 seconds, or a wall-clock pass/fail assertion is introduced. No CI job
runs N=9 timing or asserts a wall-clock threshold.

## Retained closure evidence

`(derived)` Retained closure evidence from `talma_k1` stays recorded and green:
the shipped `arcs/prereqs/lib/std/pre/champ_map.talma` fail-closed `exit 136`
guard, the non-shipped `champ_map_draft.talma`, trap fixture
`tiers/talma_r5/test/champ_collision_trap.talma` exit 136 under
`-I arcs/prereqs/lib -I collections/lib -I stdlib/lib`, prototype measurement
`MFL 17 14 3`, and the compiler-buffer measured bound (`151192` KiB peak RSS,
`114703032` requested bytes, `3668348` malloc, `3668293` live, `632428`
source bytes, `1232448` CLIF bytes, `bufGrow`/`listGrow` geometric growth,
process-lifetime buffers released at exit) with its reopen trigger. No carried
row is deleted; `CHAMP` retirement and `F049`/`F070` closure evidence remain
referenced from `docs/FINDINGS.md` and `current/FREEZE_READINESS.md`.
