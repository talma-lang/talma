# talma_h1 freeze-readiness: CI efficiency and policy hardening tier

Built from `talma_d1/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, x2-x7, and d1 gates, the model corpus, old-root hashes, frozen
records, `D1_HASHES rows=35`, and fixed points stay green on the x86_64 host.
This is the as-built record for `talma_h1/FREEZE_READINESS.md` and `talma_h1/PROPOSAL.md`, the CI policy checker
`talma_h1/test/ci_policy.py`, the changed-file classifier
`talma_h1/test/change_policy.py`, the static docs checker
`talma_h1/test/docs_policy.py` and `talma_h1/check-docs.sh`, and the H1a-H1e
gate arms. The tier copies all nineteen `talma_d1` source files and
`talma_d1/frozen.clif` byte-identically, changes no compiler source or seed,
and makes no performance claim. `STATE.md` is not edited and no gate assertion
reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `c705bbf47e145030761eff5e44a1028e17530ac8` on `main`, clean
  tree; `talma_h1/` did not exist.
- Parent tier `talma_d1`, parent seed `talma_d1/frozen.clif`: 1232448 bytes,
  sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`;
  root `src/compiler.talma` 96 lines, 5164 bytes, sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`.
  `talma_d1` has 32 files and `D1_HASHES` has 35 rows.
- Baseline `.github/workflows/ci.yml`: 32 lines, sha256
  `afd5a3ff61a8f638667202f490b7b8f714bef2775733b6916af56c521c33dff8`, two
  jobs `check` (20-minute timeout) and `platform-arm64` (15-minute timeout).
- Baseline CI durations at `c705bbf`: `check` 11m35s (695s) with `cargo build`
  81s, `bash assembler/check-step.sh` 123s, and
  `bash talma_d1/check-step.sh` 474s; `platform-arm64` 2m36s (156s) with
  `cargo build` 58s and `bash assembler/check-step.sh` 84s.
- Baseline gate `talma_d1/check-step.sh`: 23786 lines, 1516132 bytes, sha256
  `89cd86bb5f4dd08688be27db1750943c08f355116b991f555bafb41a09bf72d5`, 269
  top-level `step` calls.
- Inherited policy `talma_d1/test/ci_policy.py`: 46 lines, sha256
  `139814e403e88ed761d2e89a1313db7f6aaba8b59ee8d06462562bf5b089120d`.
- Gate artifacts: `talma_h1/check-step.sh` and `talma_h1/check-docs.sh` mode
  755, `bash -n` exit 0; `talma_h1/test/ci_policy.py`,
  `talma_h1/test/change_policy.py`, and `talma_h1/test/docs_policy.py` mode
  755 and syntax checked.

## Copy identity and gate adaptation

`(measured)` `cmp -s` exits 0 for all nineteen source files and `frozen.clif`
against `talma_d1` (20/20), and every sha256 value equals its `talma_d1`
counterpart. `talma_h1/frozen.clif` is 1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; the seed
delta from `talma_d1/frozen.clif` is 0. The tier file list is the 27 expected
files with no stray or temporary files. Falsifier: any copy byte or hash
differs, the seed size or hash changes, or an unexpected file appears.

`(derived)` `talma_h1/check-step.sh` is adapted from
`talma_d1/check-step.sh`. Working source, library, seed, self-emit, banner,
header, module-form scan, and current-gate documentation and CI assertions
point at `talma_h1`; the D1a-D1e checks, `D1_HASHES rows=35` and 32 d1 files,
frozen records, old-root hashes, old-tier gate facts, parent before-failing
arms, and inherited assertions and fixtures stay green against unchanged
`talma_d1`. The chain fixed point, self-reproduction, and final line
`all checks passed (.clif size: 1232448 bytes)` are preserved. The H1 arms add
the copy identity, policy positive and fire-on-fault, classifier, docs checker,
documentation, README structure, archive, layout, forbidden-token,
no-timing-assertion, and no-ledger-assertion checks. Falsifier: an inherited
assertion is dropped, skipped, or weakened; a fault mutation passes; a pinned
d1 hash differs; or the gate carries a timing assertion or non-comment ledger
literal.

## Policy positive and fire-on-fault evidence

`(measured)` `python3 talma_h1/test/ci_policy.py .github/workflows/ci.yml`
exits 0 and prints
`CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`.
The current workflow has the exact per-push-commit PR-grouped concurrency
group `${{ github.workflow }}-${{ github.event_name == 'pull_request' && github.ref || github.sha }}`,
PR-only `cancel-in-progress`, the exact allowed `on` block, and exactly 10
allowed heavy-step conditions `if: steps.classify.outputs.heavy == 'true'`
(five in each job) with no other `if:` line. The H1b fire-on-fault arms mutate
the workflow and require `CI POLICY FAIL` with nonzero exit for: renamed job,
changed runner, changed timeout, removed gate, changed gate, missing cache
step, cache missing `assembler/target`, cache missing `~/.cargo/registry`,
cache key missing lock file, Rust version, runner OS, or runner arch, missing
concurrency, workflow-plus-ref-only group, group dropping the push-commit
component, shared per-workflow group, both-events commit-only group, group
missing the workflow name, unconditional `cancel-in-progress: true`,
`cancel-in-progress: false`, push `paths-ignore` filter, push `tags` filter,
extra push branch, pull-request `paths` filter, extra `workflow_dispatch` and
`workflow_call` triggers, duplicate `push`, empty `on` block, bare-list `on`
form, empty `push` filter, second unrelated `if:` step, extra unknown step,
`if:` on a non-heavy step, `heavy == 'false'`, `always()`, and a wrong step
id. The positive control is the current workflow with the exact per-push-commit
PR-grouped group and allowed condition. Falsifier: a fault mutation exits 0 or
the positive workflow exits nonzero.

## Changed-file classifier arms

`(measured)` `talma_h1/test/change_policy.py` explicit changed-file list mode
classifies docs-only (`README.md`, `BENCHMARKS.md`, `archive/README.md`, the
three docs files) as `heavy=false` and ledger-only (`STATE.md` only) as
`heavy=false`. It classifies code (`talma_h1/src/compiler.talma`), mixed docs
plus code, gate (`talma_h1/check-step.sh`), fixture
(`talma_d1/test/shapes/bdu_shape.talma`), CI
(`.github/workflows/ci.yml`), library
(`talma_h1/lib/cmp/base.talma`), unrecognized path (`notes.txt`), and an empty
list as `heavy=true`. In CI mode, a scratch git repository records:
push docs-only `heavy=false` and writes `heavy=false` to the requested output
file; push code `heavy=true`; pull-request docs-only `heavy=false`;
pull-request mixed `heavy=true`; a merge commit whose first-parent diff is
docs-only (`BENCHMARKS.md`) `heavy=true`; unknown event `heavy=true`; missing
event path `heavy=true`; unreadable JSON `heavy=true`; missing diff
`heavy=true`; missing after commit `heavy=true`; missing base `heavy=true`;
and pull request missing base `heavy=true`. Both arms of the allowed condition
are recorded by the policy positive control and the mutated-condition faults.
Falsifier: any listed case returns the wrong value or a missing or unreadable
input fails open.

## Static docs checker arms

`(measured)` `python3 talma_h1/test/docs_policy.py --root .` and
`bash talma_h1/check-docs.sh` exit 0 and print `DOCS POLICY OK: ...` with
`README sections=5 tokens=96 BENCHMARKS tokens=54 archive tokens=33
performance tokens=3 backend tokens=37 plan tokens=61`. The checker covers
the static README, `BENCHMARKS.md`, `archive/README.md`, and three-docs token
and structure assertions enforced by the full gate, the full gate's
case-insensitive forbidden-token scan over the six docs
with the `AUDITOR_HANDOVER.md` and `IMPLEMENTER_PROMPT.md` line exclusions, and
the case-insensitive `skip` requirement on `docs/TOOL_LANGUAGE_PLAN.md`. It
reads only the six project-facing documentation files and does not read or
assert the ledger contents. Eight fire-on-fault arms copy the six docs to a
scratch root and remove a README gate token, an archive mapping entry, a
current-tier token in `docs/TOOL_LANGUAGE_PLAN.md`, the `talma_x7/PROPOSAL.md`
README token, and the `linux-glibc-aarch64` README token, append a README role
token, append an archive role token, and remove all `skip`/`skipped`
occurrences from `docs/TOOL_LANGUAGE_PLAN.md`; each exits nonzero and prints
`DOCS POLICY FAIL: ...`. Falsifier: a removed required docs fact, forbidden
role token, or skip statement still passes.

## Local gate timing

`(measured)` The full local gate `bash talma_h1/check-step.sh` was run with
`/usr/bin/time -p` and a scratch trace-instrumented copy timed the existing
`step`/`ok` functions and fault-helper calls without committing timing code.
The local full gate total and top phases are recorded after the measured run;
the gate is correctness-only and carries no timing assertion.

`(measured)` Host: `Linux 7.3.8-378.current x86_64`; `Python 3.14.11`;
`rustc 1.99.1`; `valgrind-3.28.1`. On confirmed evidence head
`d969b5d01868cccd2cdd22ee7e3ab0ff43f04bb5`, `bash talma_h1/check-step.sh`
with `/usr/bin/time -p` exited 0 with final line
`all checks passed (.clif size: 1232448 bytes)` and reported `real 266.27`,
`user 326.46`, `sys 23.36` seconds. The trace-instrumented scratch copy of
that head (with `step`/`ok` timestamps; no timing code committed) exited 0
with the same final line and reported `real 266.77`, `user 327.45`,
`sys 22.95` seconds, with 321 timed phases and phase sum 265.317s. The H1 arms
measured H1a 0.119s, H1b 0.505s, H1c 0.624s, H1d 0.292s, and H1e 0.099s.
These local durations are correctness and CI measurements, not a runtime
performance claim.

Top phases by elapsed time:

| phase | seconds | calls |
|---|---:|---:|
| (O5b) assembler target selection, parent before-failing, default preservation, fault | 33.224 | 1 |
| (R7c) caged deep-stack matrix, instruments, Valgrind, nested ADT observation | 18.427 | 1 |
| (W5) build_fmt_s4/format_ops equality, raw control, interposer; i64-min branch fault fails | 15.614 | 1 |
| (D1c) validator positive and manifest/tree/copy fire-on-fault mutation arms | 5.240 | 1 |
| (X6d) loader-discriminating self-host fixed-point arms with positive controls | 5.029 | 1 |
| (X7c) validator positive and manifest/tree/copy fire-on-fault mutation arms | 4.911 | 1 |
| (X6c) validator positive and manifest/tree/copy fire-on-fault mutation arms | 4.740 | 1 |
| (R5c) prototypes, preflight, proxy equality, interposer/Valgrind, T18 control | 4.682 | 1 |
| (O4b) matrices, forced dir errors, heap, Stat drop, Valgrind, fire-on-fault arms | 4.298 | 1 |
| (X5c) validator positive and manifest/tree fire-on-fault mutation arms | 4.091 | 1 |
| (X5d) fire-on-fault: extracted-module compiler fault and module-boundary loader arms | 3.826 | 1 |
| (X2c) validator positive and manifest/tree fire-on-fault mutation arms | 3.445 | 1 |

`(measured)` The static docs check `bash talma_h1/check-docs.sh` with
`/usr/bin/time -p` exited 0 and reported `real 0.03`, `user 0.02`, `sys 0.00`
seconds with `DOCS POLICY OK: README sections=5 tokens=96 BENCHMARKS tokens=54
archive tokens=33 performance tokens=3 backend tokens=37 plan tokens=61`. The
classifier explicit outcomes are recorded in the classifier section above.

## CI projection and observed durations

`(hypothesis)` On a warm cache keyed on `assembler/Cargo.lock`, Rust 1.99.1,
runner OS, and runner arch, `cargo build` is projected to fall from
81s to about 5s to 20s on `check` and from 58s to about 5s to 20s on
`platform-arm64`, saving about 60s to 75s and about 40s to 55s respectively. A
first run with a cache miss gains 0s from the cache; cache restore and save
overhead is about 5s to 20s. Target full `check` duration is about 9m30s to
10m30s, below the 16-minute 80% ceiling; target platform is about 1m50s to
2m10s. On a docs-only or ledger-only change the heavy steps are skipped and
the required `check` job runs checkout, classification, and static docs checks,
projected under 1 minute for both jobs excluding runner queue time. Falsifier:
measured `check` exceeds 16 minutes or lands within three minutes of the
20-minute timeout.

`(measured)` Full-path PR CI on confirmed evidence head
`d969b5d01868cccd2cdd22ee7e3ab0ff43f04bb5`:

| job | window | duration | outcome |
|---|---|---:|---|
| `check` | `2026-12-21T13:05:09Z`-`2026-12-21T13:16:08Z` | 10m59s (659s) | success |
| `platform-arm64` | `2026-12-21T13:05:07Z`-`2026-12-21T13:06:34Z` | 1m27s (87s) | success |

On that head the `check` job ran `Classify changed files` 0s, `Static docs
policy` 0s, `Run actions/cache@v4` 2s, `Run dtolnay/rust-toolchain@master`
11s, `Build assembler` 39s, `Assembler gate` 119s, and `Tier gate` 480s
(`2026-12-21T13:08:06Z`-`2026-12-21T13:16:06Z`); `platform-arm64` ran
`Classify changed files` 0s, `Static docs policy` 1s, `Run actions/cache@v4`
0s, `Run dtolnay/rust-toolchain@master` 9s, `Build assembler` 16s, `Assembler
gate` 55s, and `Platform gate` 1s (`2026-12-21T13:06:31Z`-`2026-12-21T13:06:32Z`).
The measured `check` duration is 10m59s, 29s above the 9m30s-10m30s projection
and below the 16-minute 80% ceiling; the platform duration is 1m27s, within
the 1m50s-2m10s target. Falsifier for the projection remains a `check`
duration above 16 minutes or within three minutes of the 20-minute timeout.

## Carried notes and tracked findings

- Copy identity is 20/20 and the seed is unchanged; no compiler source or seed
  delta exists.
- The `talma_d1` files, `D1_HASHES rows=35`, `talma_surface/SURFACE-DECISION.md`,
  `talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
  `talma_compiler/ARC-CLOSURE.md`, old roots, frozen records, and history stay
  unchanged.
- `STATE.md` is not edited; the fast path keeps the required `check` job green
  on a ledger commit without asserting ledger contents.
- No `docs/FINDINGS.md` is created in this increment. No `talma_x8/` is
  created.
- The tier adds no runtime benchmark row and makes no performance claim; the gate
  has no timing assertion. The local and CI durations above are correctness and CI
  measurements, not runtime performance claims; these records are not phase-2 tool benchmarks.
