# talma_h2 proposal: repository hygiene, findings register, and root hygiene tier

As-built proposal for objective 2 increment 1: a bounded tier that copies the
nineteen `talma_h1` compiler source files and `talma_h1/frozen.clif`
byte-identically into `talma_h2/`, creates the tracked findings register
`docs/FINDINGS.md` with `talma_h2/test/findings_policy.py`, compresses the
README `Current state` to a front door, adds `tools/root_hygiene.py`, and wires
the new checks into `talma_h2/check-docs.sh` and CI. The parent tier is
`talma_h1`; the baseline is `main` at
`224511b5a228646fab8c8dbb9a02b57b922ffae2`, clean tree. This record is
`talma_h2/PROPOSAL.md`; tier evidence is recorded in
`talma_h2/FREEZE_READINESS.md`.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Scope and baseline

`(measured)` At baseline `224511b5a228646fab8c8dbb9a02b57b922ffae2`, the
current correctness gate is `bash talma_h1/check-step.sh` with sha256
`68926f62c42c745cb870b18e37bba03bb93b1a0c7eb7dc9541f91747a1cf251b`; the
current static docs check is `bash talma_h1/check-docs.sh`; the current seed
is `talma_h1/frozen.clif`, 1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`,
byte-identical to `talma_d1/frozen.clif`. `talma_h1` has 27 files. Post-merge
CI on merge commit `5021c81` is green with `check` 886s (14m46s) and
`platform-arm64` 169s (2m49s); ledger commit `224511b` is green with `check`
7s and `platform-arm64` 6s on the `heavy=false` fast path. `docs/FINDINGS.md`
and `tools/root_hygiene.py` do not exist. The frozen closures
`talma_prereqs/ARC-CLOSURE.md` §7 (51 data rows) and
`talma_compiler/ARC-CLOSURE.md` §7 (25 data rows) stay unchanged.

`(derived)` The new tier is `talma_h2/`, with 28 files: the nineteen copied
source files, the copied seed `frozen.clif` (the tier seed is `talma_h2/frozen.clif`), `PROPOSAL.md`,
`FREEZE_READINESS.md`, `check-step.sh`, `check-docs.sh`, and the four test
scripts `test/ci_policy.py`, `test/change_policy.py`, `test/docs_policy.py`,
and `test/findings_policy.py`. The tier also adds `docs/FINDINGS.md` and
`tools/root_hygiene.py` and updates the six project-facing docs, the README
front door, and `.github/workflows/ci.yml`. No compiler source, seed, extern,
module form, or pinned `talma_d1` or `talma_h1` file changes.

## Copy identity and pinned h1 files

`(measured)` All nineteen compiler source files and `frozen.clif` are copied
byte-identically from `talma_h1`; `cmp -s` exits 0 for all 20 pairs and every
sha256 equals its `talma_h1` counterpart (copy identity 20/20). The seed is
1232448 bytes with sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; the
delta from `talma_h1/frozen.clif` is 0. All 27 `talma_h1` files are pinned by
sha256 in the H2a arm (27/27 unchanged), and `D1_HASHES rows=35` and the 32
`talma_d1` files remain unchanged. Falsifier: any copy byte or hash differs,
the seed size or hash changes, any `talma_h1` pin differs, or `D1_HASHES`
changes.

## Findings register

`(measured)` `docs/FINDINGS.md` has 76 data rows, one per carried §7 row of
`talma_prereqs/ARC-CLOSURE.md` (51 rows) and `talma_compiler/ARC-CLOSURE.md`
(25 rows). Each row records `id`, `kind` (`leak`, `performance`,
`correctness`, `diagnostic`, `compatibility`), `owner`, `reproducer or
pointer`, `trigger`, `status`, `closure criterion`, `source`, and the copied
`carried disposition`. The `source` column uses `prereqs:7:<n>` and
`compiler:7:<n>`; every source row is covered exactly once and no source row
is dropped. Open findings stay open; no closure evidence is invented. The
register validator is `talma_h2/test/findings_policy.py`. It prints
`FINDINGS POLICY OK: ...` and rejects a dropped carried row, blank owner,
blank reproducer or pointer, blank trigger, blank closure criterion, blank
status, invalid kind, and duplicate id. Falsifier: the positive register
fails validation, or any fault mutation passes.

## Root hygiene and README front door

`(measured)` `tools/root_hygiene.py` checks `--root` (default `.`) against an
explicit root allowlist of active tiers, active arc workspaces, supporting
directories, supporting root files, and `talma_h2`; it handles `.git` as VCS
metadata, rejects stray temporary or log files and undocumented root entries,
requires every active and gate-referenced directory to appear in
`README.md` `Repository layout`, requires retired tiers under `archive/` with
an `archive/README.md` mapping and no retired tier at the root, checks the
required README sections and tokens, current gate, current seed, and the
`docs/FINDINGS.md` link, and checks the archive mapping rows. It reads README,
archive README, root entries, and the allowlist; it does not read or assert
the ledger contents. It prints `ROOT HYGIENE OK: ...` and uses
`ROOT HYGIENE FAIL: ...`. Gate arms reject a stray root temp or log file, an
undocumented root directory, an active or gate-referenced directory omitted
from README layout, a retired tier placed at the root, a missing required
README section, a missing current gate or seed token, and a missing archive
mapping row. Falsifier: a fault mutation passes or the positive check fails.

`(derived)` `README.md` `Current state` is compressed to a front door with
the current gate, current static check, current seed size and hash, the closed
arcs with links, the item 4 decision, the item 5 next step under the
named-tool-need rule, headline numbers (seed size and hash, CI timeouts 20 and
15, recent measured CI duration range, no performance claim), the findings
register link, the `talma_h2` records, and closure links. Retained tier-by-tier
detail stays in `Where documents live`, `Repository layout`, and the closure
records. Inherited README token, structure, and layout assertions in
`talma_h2/check-step.sh` and `talma_h2/test/docs_policy.py` are retargeted to
`talma_h2` while keeping every required token covered. Falsifier: a required
fact or assertion is dropped, or a stale build example passes.

## Policy, classifier, docs, and gate arms

`(derived)` `talma_h2/test/ci_policy.py` retargets the inherited CI policy to
the new classifier, static docs, and gate paths while keeping the two jobs,
runners, timeouts 20 and 15, triggers, cache paths and key, per-push-commit
PR-grouped concurrency expression, PR-only cancel, and the single allowed
heavy condition. `talma_h2/test/change_policy.py` adds `docs/FINDINGS.md` to
the static allowlist alongside the six docs and `STATE.md`, keeps
`tools/root_hygiene.py`, code, gates, fixtures, CI, and merge commits heavy,
and is tested for docs-only, findings-only, ledger-only, code, mixed,
tool-change, gate, fixture, CI, merge, unrecognized-path, empty-list, and
missing-diff cases plus both allowed-condition arms. `talma_h2/test/docs_policy.py`
covers the seven project-facing docs including `docs/FINDINGS.md` in the
forbidden token scan and required token and
structure checks, the case-insensitive `skip` requirement, README sections,
order, x7 fragment, stale build negatives, and the new `talma_h2`, findings,
and root-hygiene tokens. `talma_h2/check-docs.sh` runs the docs policy,
findings policy, and root hygiene with explicit failure propagation and no
silent skip. Falsifier: a listed fault mutation exits 0 or a positive check
fails.

## CI time change projection and non-claims

`(measured)` On the working branch head, `/usr/bin/time -p bash
talma_h2/check-step.sh` exited 0 with final line
`all checks passed (.clif size: 1232448 bytes)` and reported `real 284.18`,
`user 346.48`, `sys 24.01` seconds; a trace-instrumented scratch copy exited
0 in `real 274.78` seconds. `bash talma_h2/check-docs.sh` exited 0 in
`real 0.08` seconds. The H2a-H2g arms measured 2.495s in total. These
durations are correctness and CI measurements, not a runtime performance
claim.

`(hypothesis)` No compiler or cache-key change is expected. The new static
checks add under a second locally and the H2 gate arms add about 1s to 3s to
the local gate. The full `check` path is projected to stay in the recent
10-minute to 15-minute range, below the 16-minute 80% ceiling; the merge
commit run was 886s (14m46s) and PR head `12993fb` was 787s (13m07s).
`platform-arm64` stays near 2 to 3 minutes. Docs-only and ledger-only fast
paths remain seconds. Falsifier: measured `check` reaches 16 minutes or lands
within three minutes of the 20-minute timeout. `(measured)` PR #63 CI on head
`ebfdc167e7a970ba67a779b3126249cb3ca6f885` completed `check` in 13m13s (793s)
and `platform-arm64` in 1m32s (92s), both with `heavy=true`; the projection
holds on that head.

`talma_h2` changes no compiler source, seed byte, parser, lexer, loader,
runtime, assembler, or build-driver behavior. It adds no runtime benchmark row
and makes no performance claim; local gate durations and CI step durations
are correctness and CI measurements. It adds no item 5 library, no item 6
performance primitive, no phase-2 tool, no parser or surface work, and no
`talma_x8/`. Compiler benchmark baseline work and `talma_benchmarks/compiler/`
are deferred to the following increment; no compiler benchmark claim is made
here. These records are not phase-2 tool benchmarks.
