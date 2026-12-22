# talma_h3 proposal: compiler-performance baseline tier

As-built proposal for objective 1 increment: a bounded tier that moves the
frozen `talma_h2` tier to `tiers/talma_h2/`, copies the nineteen compiler
source files and `frozen.clif` byte-identically into `current/` as `talma_h3`,
adds the compiler-performance baseline at `benchmarks/compiler/` with a
committed runner, protocol notes, and measured record, updates the
measurement discipline and headline documents, and adds the static record
policy plus H3 gate arms. The parent tier is `talma_h2`; the baseline is
`main` at `ccb793e16f2528ea49ad328b2164d68681ffc8c5`, clean tree. This record
is `current/PROPOSAL.md`; tier evidence is recorded in
`current/FREEZE_READINESS.md`.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Scope and baseline

`(measured)` At baseline `ccb793e16f2528ea49ad328b2164d68681ffc8c5`, `current/`
is `talma_h2` with 28 files; `current/frozen.clif` is 1232448 bytes with
sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`;
`current/src/compiler.talma` sha256 is
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`;
`tiers/` has 53 retained tiers and no `talma_h2/`; `benchmarks/` has only
`strings/`; `tools/root_hygiene.py` ends `ACTIVE_TIERS` at `talma_h1`;
`docs/FINDINGS.md` has 76 carried rows. CI durations on `ccb793e` are `check`
9m42s (20-minute timeout, 16-minute 80% ceiling) and `platform-arm64` 1m10s
(15-minute timeout, 12-minute 80% ceiling).

`(derived)` The new retained tier is `tiers/talma_h2/`, a byte-identical copy
of baseline `current/` (28 files, same modes). The new current tier is
`talma_h3` at `current/` with 29 files: the twenty copied compiler source and
seed files, `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`,
`current/check-step.sh`, `current/check-docs.sh`, and five test scripts
`current/test/{change_policy.py,ci_policy.py,compiler_benchmark_policy.py,docs_policy.py,findings_policy.py}`.
No compiler source, seed, loader, assembler, workflow, `arcs/`, or `STATE.md`
file changes. `ACTIVE_ARCS` stays `("compiler", "prereqs", "strings", "surface")`.

## Copy identity and pinned talma_h2 files

`(measured)` All nineteen compiler source files and `frozen.clif` are copied
byte-identically from `tiers/talma_h2/`; `cmp -s` exits 0 for all 20 pairs and
every sha256 equals its `tiers/talma_h2/` counterpart (copy identity 20/20).
The seed is 1232448 bytes with sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; the delta
from `tiers/talma_h2/frozen.clif` is 0. All 27 `tiers/talma_h1/` files match
their pinned baseline hashes (pinned h1, 27/27 unchanged), and all 28
`tiers/talma_h2/` files match their pinned baseline hashes (pinned h2, 28/28
unchanged); `D1_HASHES rows=35` and the 32 `talma_d1` files remain unchanged.
Falsifier: any copy byte or hash differs, the seed size or hash changes, any
pinned `talma_h1` or `talma_h2` hash differs, or `D1_HASHES` changes.

## Compiler benchmark protocol and baseline evidence

`(measured)` `bash benchmarks/compiler/run.sh` ran on host `hakim-linux`
(`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores,
Solus 4.9 Serenity, Python 3.14.11, cc/gcc (Solus) 15.2.1 20260604) with seed
`current/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`), source
`current/src/compiler.talma` sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`, `-I current/lib`,
N=9 with one warm-up, 4 GB vmem and 60 s per-process caps, and quiet-check
output `machine quiet at start (no process above 5% CPU)`. It wrote
`benchmarks/compiler/RESULTS.md` in 12.919 s wall time. The empty-process
instrument floor is 0.001799 s. The self-compile result is min 0.665189 s,
median 0.665344 s, max 0.665487 s, population variance 1.071e-08, CLIF 1232448
bytes sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`, seed
equality `cmp` exit 0; peak RSS is 151192 KiB; the interposer records
malloc=3668348, free=55, live=3668293, requested_bytes=114703032. Both scaling
shapes and all six fixture rows are in `benchmarks/compiler/RESULTS.md` with
CLIF equality across two compiles and step median ratios. Falsifier: any
recorded number differs from a fresh quiet-host run under the same protocol, or
self-compile or fixture output equality fails.

`(measured)` `bash benchmarks/compiler/run.sh --check` exited 0 in 0.82 s,
printed the self-compile seed equality and fixture two-run CLIF equality, and
printed that no timing was performed and no output was written. The static
record checker is `current/test/compiler_benchmark_policy.py`; it checks script
presence, executable bit, `bash -n`, protocol tokens, all eight record sections,
the six fixture rows, actual seed/source facts, and no numeric timing threshold
or wall-clock pass/fail rule. Falsifier: a fault mutation passes or the positive
check fails.

## Pre-stated regression margin and parent delta

`(derived)` For `talma_h3` the parent-versus-child delta is 0: the twenty
compiler source and seed files in `current/` are byte-identical to
`tiers/talma_h2/` (copy identity 20/20, seed delta 0), so the parent and child
compiler inputs are the same bytes under the same assembler and `cc`. Falsifier:
any compiler source or seed byte difference or any parent-versus-child emitted
CLIF sha difference.

`(derived)` The pre-stated margin is 10% for parent-to-child relative increase
in self-compile median wall time, self-compile peak RSS, any interposer count
(malloc, free, live, requested bytes), or any matched scaling fixture median,
measured on the same host and session with N=9. A regression above 10% is fixed
or recorded as an accepted measured tradeoff with both measured values, reason,
owner, and closure criterion. CI checks script presence and syntax, output
equality, and static record fields; no CI job asserts a wall-clock value or a
timing pass/fail threshold.

## Docs, policies, and gate arms

`(derived)` `docs/PERFORMANCE_DISCIPLINE.md` `## Compiler-performance baseline`
holds the landed protocol and rules; `docs/TOOL_LANGUAGE_PLAN.md`,
`BENCHMARKS.md`, `README.md`, `archive/README.md`, `docs/START_HERE.md`,
`docs/TIERS.md`, `docs/INDEX.md`, and `docs/ARCHITECTURE.md` record `talma_h3`,
retained `tiers/talma_h2/`, 54 retained tiers, and `benchmarks/compiler/`.
`current/test/docs_policy.py` retargets current-tier tokens, requires the new
benchmark facts in the live docs, scans `benchmarks/compiler/README.md` and
`benchmarks/compiler/RESULTS.md` for forbidden role tokens and required tokens,
and rejects the stale deferred compiler-benchmark phrases.
`current/test/change_policy.py` keeps `benchmarks/compiler/README.md` and
`benchmarks/compiler/RESULTS.md` light and `benchmarks/compiler/run.sh` heavy.
`tools/root_hygiene.py` adds `talma_h2` to `ACTIVE_TIERS`, requires
`benchmarks/compiler/` as a live root and README layout token, and adds the new
README and archive tokens. `docs/FINDINGS.md` keeps all 76 carried rows with
`current/test/findings_policy.py`; no new finding is recorded.
`current/check-step.sh` retargets the current tier to `talma_h3`, builds the
parent from `tiers/talma_h2/frozen.clif`, keeps every inherited pin and gate,
and adds H3a-H3g positive and fire-on-fault arms (94 fire-on-fault arms in the
gate log, plus the classifier selftest assertions). Falsifier: a required fact or
assertion is dropped, a fault mutation passes, or a positive arm fails.

## Non-claims and CI projection

`(hypothesis)` The new local checks add under 60 s to `check` and under 5 s to
`platform-arm64`; `check` stays below 11 minutes projected with the 16-minute
80% ceiling, and `platform-arm64` stays well under the 12-minute 80% ceiling
from the 1m10s baseline. Falsifier: measured `check` reaches 11 minutes or
`platform-arm64` gains more than 5 s from the static additions.

`(derived)` `talma_h3` changes no compiler source, seed byte, parser, lexer,
loader, runtime, assembler, or build-driver behavior. This tier adds no runtime benchmark row
and makes no performance claim beyond the recorded compiler
baseline measurements; these records are not phase-2 tool benchmarks. The
`arcs/` tree and `STATE.md` are unchanged.
