# talma_k1 proposal: closure arc intake and first leak closures

As-built proposal for the closure arc intake increment: rotate the baseline
`talma_h3` tier into `tiers/talma_h3/`, keep the nineteen compiler source files
and `frozen.clif` byte-identical in `current/` as `talma_k1`, create
`arcs/closure/ARC-PROPOSAL.md`, extend the findings register with the
`closure:<n>` source grammar and row `F077`, retire the non-shipped CHAMP
collision prototype findings `F043`/`F046`/`F066`, close the compiler
process-lifetime buffer findings `F049`/`F070` with a measured memory bound and
derived rationale, and add closure policy checks without changing compiler
source or seed. The parent tier is `talma_h3`; the baseline is `main` at
`cc9257ac45f14d550dbc40e5b763b1d3138b5405`, clean tree. This record is
`current/PROPOSAL.md`; tier evidence is recorded in
`current/FREEZE_READINESS.md`.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline and scope

`(measured)` At baseline `cc9257ac45f14d550dbc40e5b763b1d3138b5405`, `current/`
is `talma_h3` with 29 files; `current/frozen.clif` is 1232448 bytes with sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`;
`current/src/compiler.talma` sha256 is
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; the
nineteen compiler source files total 632428 bytes; `tiers/` has 54 retained
tiers and no `tiers/talma_h3/`; `arcs/` has four directories and no
`arcs/closure/`; `docs/FINDINGS.md` has 76 carried rows. Merge CI run
`51112893212` is green (`check` 11m58s or 718 s, `platform-arm64` 1m5s or
65 s); ledger CI run `51112912044` is green on the docs-only fast path (5 s and
5 s). CI timeouts are 20 minutes for `check` with a 16-minute 80% ceiling and
15 minutes for `platform-arm64` with a 12-minute 80% ceiling.

`(derived)` The new retained tier is `tiers/talma_h3/`, a byte-identical copy
of baseline `current/` (29 files, same modes). The new current tier is
`talma_k1` at `current/` with 30 files: the twenty copied compiler source and
seed files, `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`,
`current/check-step.sh`, `current/check-docs.sh`, and six test scripts
`current/test/{change_policy.py,ci_policy.py,closure_policy.py,compiler_benchmark_policy.py,docs_policy.py,findings_policy.py}`.
No compiler source, seed, loader, assembler, workflow, existing `arcs/`
record, frozen tier, or `STATE.md` file changes.

## Rotation and copy identity

`(measured)` All nineteen compiler source files and `frozen.clif` are copied
byte-identically from `tiers/talma_h3/`; `cmp -s` exits 0 for all 20 pairs and
every sha256 equals its `tiers/talma_h3/` counterpart (copy identity 20/20).
The seed is 1232448 bytes with sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; the delta
from `tiers/talma_h3/frozen.clif` is 0. All 27 `tiers/talma_h1/` files match
their pinned baseline hashes (pinned h1, 27/27 unchanged), all 28
`tiers/talma_h2/` files match their pinned baseline hashes (pinned h2, 28/28
unchanged), and all 29 `tiers/talma_h3/` files match their pinned baseline
hashes (pinned h3, 29/29 unchanged); `tiers/talma_h3` has 29 files and
`current/` has 30 files; `D1_HASHES rows=35` and the 32 `talma_d1` files remain
unchanged. Falsifier: any copy byte or hash differs, the seed size or hash
changes, any pinned `talma_h1`, `talma_h2`, or `talma_h3` hash differs, or
`D1_HASHES` changes.

## Closure arc proposal and staged split

`(derived)` `arcs/closure/ARC-PROPOSAL.md` opens the leak and bottleneck closure
arc with the inventory of carried leak rows `F020`, `F027`, `F043`, `F045`,
`F046`, `F049`, `F065`, `F066`, `F070`, carried performance rows `F004`,
`F008`, `F011`, `F029`, `F035`, `F037`, `F051`, `F072`, `F074`, and
correctness dependencies `F013`, `F061`, `F069`, and `F077`. The staged split
is `talma_k1` for arc intake, register grammar, tuple row, CHAMP retirement,
and compiler-buffer bound; `talma_k2` for compiler RC and drop placement
(`F027`/`F065`, `F020`, `F045`) with compiler source change, new seed,
interposer and Valgrind evidence with host skips named, and compiler benchmark
delta; `talma_k3` for `F069`, `F077`, and the F3 `malloc` requirement
(`F013`/`F061`) with compiler source change and benchmark delta; `talma_k4`
for tool-shaped benchmark workloads closing or re-justifying `F037`/`F051`
with no timing threshold; and `talma_k5` for `F008`/`F029`, `F035`, `F004`,
`F011`, `F072`, `F074`, and `arcs/closure/ARC-CLOSURE.md`. The proposal keeps
every carried row and states the closure evidence rules, the pre-stated 10%
compiler benchmark margin, the no-CI-timing rule, non-claims, and falsifiers.
Falsifier: a carried row is missing from the proposal or a stage drops one.

## Findings register and first closures

`(measured)` `python3 -B current/test/findings_policy.py --root .` exits 0 and
prints `FINDINGS POLICY OK: rows=77
sources=prereqs=51,compiler=25,closure=1 ...`. The register adds `F077`
(`kind` `correctness`, owner `compiler/tuple lowering tier`, source
`closure:1`, status `open`) for the tuple/destructuring no-malloc segfault
recorded in `tiers/talma_m3/FREEZE_READINESS.md`, with its relation to
`F013`/`F061` recorded without merging or dropping those rows. All 76 carried
rows stay mapped exactly once; no carried row is deleted and the carried
disposition text is unchanged. `F043`, `F046`, and `F066` become `resolved` as
retired prototype findings with evidence pointers to
`current/FREEZE_READINESS.md` and `arcs/closure/ARC-PROPOSAL.md`; `F049` and
`F070` become `resolved` by the measured memory bound and derived rationale
with evidence pointers to `benchmarks/compiler/RESULTS.md` and the tier record,
and their triggers are retained for reopening.

`(measured)` CHAMP evidence lands in `current/FREEZE_READINESS.md` and the arc
proposal: shipped `arcs/prereqs/lib/std/pre/champ_map.talma` contains the
fail-closed distinct full-hash collision `exit 136`, the draft
`tiers/talma_r5/test/diagnostics/champ_collision_leak/champ_map_draft.talma`
is non-shipped and is not imported by live roots, and the trap fixture
`tiers/talma_r5/test/champ_collision_trap.talma` exits 136 under the current
compiler with fixture roots `-I arcs/prereqs/lib -I collections/lib -I stdlib/lib`.
The prototype measurement `MFL 17 14 3` and
the rationale that arbitrary collision buckets are deferred and not shipped are
recorded. Falsifier: the shipped guard is absent, the trap fixture does not
exit 136, or a live root imports the draft.

`(derived)` `F049`/`F070` close by measured bound and rationale from
`benchmarks/compiler/RESULTS.md`: self-compile peak RSS 151192 KiB and
interposer `malloc=3668348 free=55 live=3668293 requested_bytes=114703032` for
632428 source bytes across 19 files and 1232448 emitted CLIF bytes. `bufGrow`
and `listGrow` double capacity, so discarded old backing blocks in each growth
chain sum below the final capacity (geometric series), and source, output, and
AST allocations are process-lifetime and released by the OS at process exit.
The recorded trigger stays: reopen on a later named tool compile-memory bound
or a measured self-compile peak RSS or live-bytes increase beyond a recorded
bound. Falsifier: the committed `benchmarks/compiler/RESULTS.md` values do not
back the bound or the growth rationale does not hold.

## Policies, docs, and compiler benchmark non-claim

`(derived)` `current/test/closure_policy.py` checks the closure proposal,
`F077`, CHAMP and buffer row statuses and evidence pointers, the freeze record
copy identity, retirement evidence, buffer bound and rationale, and the
no-timing-threshold rule; `current/check-docs.sh` calls it with failure
propagation. `current/test/docs_policy.py` retargets current tier tokens to
`talma_k1`, `tiers/talma_h3/`, 55 retained tiers, `arcs/closure/`, closure
evidence pointers, CHAMP retirement, and compiler-buffer bound. `tools/root_hygiene.py`
adds `talma_h3` to active tiers, `closure` to active arcs, requires
`arcs/closure/` in README layout and archive tokens, and updates retained-tier
and arc counts to 55 and 5. `current/test/change_policy.py` keeps
`benchmarks/compiler/README.md` and `benchmarks/compiler/RESULTS.md` light and
`benchmarks/compiler/run.sh` heavy; `.github/workflows/ci.yml` is unchanged and
`current/test/ci_policy.py` passes. Root and project docs record `talma_k1`,
`tiers/talma_h3/`, 55 retained tiers, `arcs/closure/ARC-PROPOSAL.md`, CHAMP
retirement, and the compiler-buffer bound while keeping `no performance claim`
true. The gate arms are K1a, K1b, K1c, K1d, K1e, and K1f; the static checkers
include `current/test/compiler_benchmark_policy.py` and
`current/test/closure_policy.py`, and the tier changes no compiler source or
seed.

`(derived)` The parent-versus-child delta is 0: the twenty compiler source and
seed files in `current/` are byte-identical to `tiers/talma_h3/` (copy identity
20/20, seed delta 0), so no compiler pass, loader, parser, lexer, runtime,
assembler, or build-driver behavior changed. `bash benchmarks/compiler/run.sh
--parent-seed` is not rerun in this tier; the committed
`benchmarks/compiler/RESULTS.md` values remain the baseline record, and the
inherited `bash benchmarks/compiler/run.sh --check` output-equality arm stays
green. Falsifier: any compiler source or seed byte difference or any
parent-versus-child emitted CLIF sha difference. The pre-stated margin is 10%
for parent-to-child relative increase in self-compile median wall time,
self-compile peak RSS, any interposer count (`malloc`, `free`, `live`, requested
bytes), or any matched scaling fixture median; no CI job asserts a timing
pass/fail threshold or a wall-clock pass/fail value.

## Non-claims and CI projection

`(hypothesis)` The new checks add no more than 30 seconds to local
`check-step.sh` and under 5 seconds to `platform-arm64`; with the 11m58s
(718 s) `check` baseline and 1m5s (65 s) `platform-arm64` baseline, projected
`check` stays below 13 minutes and the 16-minute 80% ceiling, and projected
`platform-arm64` stays near 1m5s and under the 12-minute 80% ceiling.
Falsifier: measured `check` reaches 13 minutes, `platform-arm64` gains more
than 5 seconds from the additions, or a wall-clock pass/fail assertion is
introduced.

`(derived)` `talma_k1` adds no runtime benchmark row and makes no performance
claim beyond the recorded compiler baseline measurements; these records are
not phase-2 tool benchmarks. Existing `arcs/` records, frozen tiers, and
`STATE.md` are unchanged, and no gate assertion reads `STATE.md`. The tier
records `current/PROPOSAL.md` and `current/FREEZE_READINESS.md` carry the
closure evidence and the missing tuple row.
