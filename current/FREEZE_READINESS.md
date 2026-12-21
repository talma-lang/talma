# talma_h2 freeze-readiness: repository hygiene, findings register, and root hygiene tier

Built from `talma_h1/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, x2-x7, d1, and h1 gates, the model corpus, old-root hashes,
frozen records, `D1_HASHES rows=35`, and fixed points stay green on the
x86_64 host. This is the as-built record for `talma_h2/PROPOSAL.md` and
`talma_h2/FREEZE_READINESS.md`, `docs/FINDINGS.md` and
`talma_h2/test/findings_policy.py`, `tools/root_hygiene.py`, the compressed
README front door, `talma_h2/test/ci_policy.py`, `talma_h2/test/change_policy.py`,
`talma_h2/test/docs_policy.py`, `talma_h2/check-docs.sh`, and the H2a-H2g gate
arms. The tier copies all nineteen `talma_h1` source files and
`talma_h1/frozen.clif` byte-identically, changes no compiler source or seed,
and makes no performance claim. The ledger is not edited and no gate assertion
reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `224511b5a228646fab8c8dbb9a02b57b922ffae2` on `main`, clean
  tree; `talma_h2/`, `docs/FINDINGS.md`, and `tools/root_hygiene.py` did not
  exist.
- Parent tier `talma_h1`, parent seed `talma_h1/frozen.clif`: 1232448 bytes,
  sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`,
  byte-identical to `talma_d1/frozen.clif`; `talma_h1` has 27 files;
  `talma_h1/check-step.sh` sha256
  `68926f62c42c745cb870b18e37bba03bb93b1a0c7eb7dc9541f91747a1cf251b`.
- Baseline CI on merge commit `5021c81`: `check` 886s (14m46s),
  `platform-arm64` 169s (2m49s); ledger commit `224511b` `check` 7s and
  `platform-arm64` 6s on `heavy=false`.
- Frozen closures: `talma_prereqs/ARC-CLOSURE.md` §7 has 51 data rows;
  `talma_compiler/ARC-CLOSURE.md` §7 has 25 data rows; both stay unchanged.
- Gate artifacts: `talma_h2/check-step.sh` and `talma_h2/check-docs.sh` mode
  755, `bash -n` exit 0; `talma_h2/test/ci_policy.py`,
  `talma_h2/test/change_policy.py`, `talma_h2/test/docs_policy.py`,
  `talma_h2/test/findings_policy.py`, and `tools/root_hygiene.py` mode 755 and
  syntax checked.

## Copy identity and pinned h1 files

`(measured)` `cmp -s` exits 0 for all nineteen source files and `frozen.clif`
against `talma_h1` (copy identity 20/20), and every sha256 value equals its
`talma_h1` counterpart. `talma_h2/frozen.clif` is 1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; the seed
delta from `talma_h1/frozen.clif` is 0. The tier file list is 28 expected
files with no stray or temporary files. All 27 `talma_h1` files match their
pinned hashes (27/27 unchanged); `talma_h1` has 27 files and `talma_d1` has 32
files with `D1_HASHES rows=35`. Falsifier: any copy byte or hash differs, the
seed size or hash changes, any pinned h1 hash differs, or an unexpected file
appears.

## Findings register evidence

`(measured)` `python3 -B talma_h2/test/findings_policy.py --root .` exits 0
and prints
`FINDINGS POLICY OK: rows=76 sources=prereqs=51,compiler=25 kinds=leak=8,performance=9,correctness=27,diagnostic=12,compatibility=20`.
All 76 carried closure §7 rows map exactly once to `docs/FINDINGS.md` rows
through `prereqs:7:<n>` and `compiler:7:<n>`; `kind` values are in the enum
and every row has non-empty id, owner, reproducer or pointer, trigger, status,
closure criterion, and source. Status distribution is carried=34, open=14,
deferred=7, resolved=7, documented=5, settled=3, preserved=3, recorded=3; open
findings stay open and no closure evidence is invented. The H2f fire-on-fault
arms reject a dropped carried row, blank owner, blank reproducer or pointer,
blank trigger, blank closure criterion, blank status, invalid kind, and
duplicate id. Falsifier: a dropped source row, blank field, invalid kind, or
duplicate id passes.

## Root hygiene and README evidence

`(measured)` `python3 -B tools/root_hygiene.py --root .` exits 0 and prints
`ROOT HYGIENE OK: root_entries=77 layout_dirs=67 archive_mappings=55 readme_sections=5 readme_tokens=30 archive_tokens=10`.
The explicit root allowlist covers the active tier chain, active arc
workspaces, supporting directories and files, `archive`, and `talma_h2`;
`.git` is VCS metadata. All active and gate-referenced directories appear in
`README.md` `Repository layout`; retired tiers are under `archive/` and appear
in the `archive/README.md` mapping; no stray temp or log file exists at the
root. The H2g fire-on-fault arms reject a stray root log file, an undocumented
root directory, an active directory omitted from README layout, a retired tier
at the root, a missing required README section, a missing current gate token,
a missing current seed token, and a missing archive mapping row.

`(measured)` The compressed README front door states the current gate
`bash talma_h2/check-step.sh`, static check `bash talma_h2/check-docs.sh`,
current seed `talma_h2/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`), the six
closed arcs with closure links, the item 4 decision at `talma_d1` and
`talma_surface/SURFACE-DECISION.md`, item 5 next under the named-tool-need
rule, headline numbers, `docs/FINDINGS.md`, the `talma_h2` records, and
closure links; retained tier detail stays in `Where documents live`,
`Repository layout`, and the closure records. The README structure guard
passes and its duplicated-heading and duplicated-fragment fire-on-fault arms
reject.

## Policy, classifier, docs, and gate arms

`(measured)` `python3 talma_h2/test/ci_policy.py .github/workflows/ci.yml`
exits 0 and prints
`CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`;
the workflow keeps both jobs, runners, timeouts 20 and 15, triggers, cache
paths and key, per-push-commit PR-grouped concurrency group, PR-only cancel,
and exactly 10 allowed heavy conditions. H2b rejects the inherited workflow
mutations on the new paths. The classifier selftest exits 0 and prints
`CHANGE POLICY SELFTEST OK: ...`; docs-only, findings-only, and ledger-only
classify `heavy=false`, while code, mixed, tool-change, gate, fixture, CI,
library, unrecognized, empty-list, merge, missing-diff, unknown-event, and
unreadable-event cases classify `heavy=true`; both allowed-condition arms are
asserted. `talma_h2/test/docs_policy.py` and `bash talma_h2/check-docs.sh`
exit 0 with `DOCS POLICY OK: ...`, `FINDINGS POLICY OK: ...`, and
`ROOT HYGIENE OK: ...`; the docs policy covers seven project-facing docs
including `docs/FINDINGS.md`, the forbidden token scan, README sections,
order, x7 fragment, stale build negatives, and new tokens; ten fire-on-fault
arms reject. Falsifier: a fault mutation passes or a required positive fails.

## Local gate timing

`(measured)` Host `Linux 7.3.8-378.current x86_64`; `Python 3.14.11`;
`rustc 1.99.1`. On the working branch head, `/usr/bin/time -p bash
talma_h2/check-step.sh` exited 0 with final line
`all checks passed (.clif size: 1232448 bytes)` and reported `real 284.18`,
`user 346.48`, `sys 24.01` seconds. A trace-instrumented scratch copy of the
same script (recording `step`/`ok` timestamps; no timing code committed)
exited 0 with the same final line and reported `real 274.78`, `user 337.43`,
`sys 22.73` seconds, with 332 timed phases and phase sum 269.913s. The H2 arms
measured H2a 0.150s, H2b 0.526s, H2c 0.750s, H2d 0.421s, H2f 0.261s, H2g
0.257s, and H2e 0.130s (arm sum 2.495s). The gate is correctness-only with no
timing assertion and carries no non-comment ledger literal. These local
durations are correctness and CI measurements, not a runtime performance
claim.

Local gate timing table:

| phase | seconds |
|---|---:|
| full local gate `/usr/bin/time -p bash talma_h2/check-step.sh` | 284.18 |
| trace-instrumented scratch gate | 274.78 |
| `bash talma_h2/check-docs.sh` | 0.08 |
| H2a-H2g arms | 2.495 |
| (O5b) assembler target selection, parent before-failing, default preservation, fault | 35.470 |
| (R7c) caged deep-stack matrix, instruments, Valgrind, nested ADT observation | 18.891 |
| (W5) build_fmt_s4/format_ops equality, raw control, interposer; i64-min branch fault fails | 16.002 |

## CI projection and observed durations

`(hypothesis)` Full-path `check` stays in the recent 10-minute to 15-minute
range and below the 16-minute 80% ceiling; `platform-arm64` stays near 2 to 3
minutes; docs-only and ledger-only fast paths stay seconds. Falsifier:
measured `check` reaches 16 minutes or lands within three minutes of the
20-minute timeout.

`(measured)` PR #63 CI on head
`ebfdc167e7a970ba67a779b3126249cb3ca6f885`:

| job | window | duration | outcome |
|---|---|---:|---|
| `check` | `2026-12-21T14:16:27Z`-`2026-12-21T14:29:40Z` | 13m13s (793s) | success |
| `platform-arm64` | `2026-12-21T14:16:24Z`-`2026-12-21T14:17:56Z` | 1m32s (92s) | success |

Both jobs classified `heavy=true` and ran the full gate path. On `check`,
`Build assembler` took 52s, `Assembler gate` took 160s, and `Tier gate` took
557s (`2026-12-21T14:20:19Z`-`2026-12-21T14:29:36Z`) and printed
`all checks passed (.clif size: 1232448 bytes)`; `Static docs policy` printed
`DOCS POLICY OK`, `FINDINGS POLICY OK`, and `ROOT HYGIENE OK`. On
`platform-arm64`, `Build assembler` took 17s, `Assembler gate` took 56s, and
`Platform gate` took 1s and printed
`check-platform: all checks passed host=linux-glibc-aarch64`. The measured
`check` duration 13m13s is within the 10-minute to 15-minute projection and
below the 16-minute 80% ceiling; `platform-arm64` is within the 2 to 3 minute
projection. Falsifier for the projection remains a `check` duration above 16
minutes or within three minutes of the 20-minute timeout.

## Carried notes and tracked findings

- Copy identity is 20/20 and the seed is unchanged; no compiler source or seed
  delta exists.
- All 27 `talma_h1` files, all 32 `talma_d1` files, `D1_HASHES rows=35`, the
  frozen closure records, old roots, frozen records, and history stay
  unchanged.
- `docs/FINDINGS.md` carries all 76 carried §7 rows with the required columns
  and source mapping; the two frozen closure records are not edited.
- No compiler benchmark work is included; `talma_benchmarks/compiler/` and
  compiler-performance baseline protocol work remain for the following
  increment. The tier adds no runtime benchmark row and makes no performance
  claim; local and CI durations are correctness and CI measurements, and
  these records are not phase-2 tool benchmarks.
