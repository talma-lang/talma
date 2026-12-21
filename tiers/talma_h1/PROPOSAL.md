# talma_h1 proposal: CI efficiency and policy hardening tier

As-built proposal for objective 1 increment 1: a bounded tier that measures
current CI durations, adds a Cargo cache, a pull-request-only concurrency
cancel, and a docs-only and ledger-only fast path to
`.github/workflows/ci.yml`, and adds a new CI policy checker, changed-file
classifier, and static documentation checker under `talma_h1/test/`. The
parent tier is `talma_d1`, with parent seed `talma_d1/frozen.clif`; the
baseline is `main` at `c705bbf47e145030761eff5e44a1028e17530ac8`, clean tree.
This record is `talma_h1/PROPOSAL.md`; tier evidence is recorded in `talma_h1/FREEZE_READINESS.md`.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Scope and baseline

`(measured)` At the baseline commit `c705bbf47e145030761eff5e44a1028e17530ac8`,
`.github/workflows/ci.yml` is 32 lines, sha256
`afd5a3ff61a8f638667202f490b7b8f714bef2775733b6916af56c521c33dff8`. It has two
jobs: `check` on `ubuntu-latest` with `timeout-minutes: 20`, and
`platform-arm64` on `ubuntu-24.04-arm` with `timeout-minutes: 15`. Each job
runs `actions/checkout@v4`, `dtolnay/rust-toolchain@master` with toolchain
`1.99.1`, `cargo build --release --locked --manifest-path assembler/Cargo.toml`,
and `bash assembler/check-step.sh`; `check` then runs
`bash talma_d1/check-step.sh`, and `platform-arm64` then runs
`bash talma_o6/check-platform.sh`.

`(measured)` The baseline CI job durations at `c705bbf` are `check` 11m35s
(695s) of its 20-minute timeout and `platform-arm64` 2m36s (156s) of its
15-minute timeout. On `check`, `cargo build` took 81s,
`bash assembler/check-step.sh` took 123s, and
`bash talma_d1/check-step.sh` took 474s. On `platform-arm64`, `cargo build`
took 58s and `bash assembler/check-step.sh` took 84s. The baseline gate is
`talma_d1/check-step.sh`, 23786 lines, 1516132 bytes, sha256
`89cd86bb5f4dd08688be27db1750943c08f355116b991f555bafb41a09bf72d5`, with 269
top-level `step` calls.

`(measured)` The inherited policy `talma_d1/test/ci_policy.py` is 46 lines,
sha256 `139814e403e88ed761d2e89a1313db7f6aaba8b59ee8d06462562bf5b089120d`. It
forbids all `if:` lines and `continue-on-error`, and requires exact normalized
step lists for both jobs. A synthetic workflow with an `actions/cache` step
fails that policy. The new tier therefore carries its own
`talma_h1/test/ci_policy.py` and leaves every `talma_d1` file unchanged.

`(measured)` Baseline `talma_d1` has 32 files; the nineteen compiler source
files are `src/compiler.talma` (96 lines, 5164 bytes, sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`) and the
eighteen `lib/cmp/*.talma` modules. `talma_d1/frozen.clif` is 1232448 bytes,
sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`.
`talma_d1/D1_HASHES` has 35 rows and pins the d1 records, source files, seed,
validator, manifests, CI policy, and shape fixtures.

`(derived)` The new tier is `talma_h1/`, with 27 files: the nineteen copied
source files, the copied seed `frozen.clif`, `PROPOSAL.md`,
`FREEZE_READINESS.md`, `check-step.sh`, `check-docs.sh`, and the three test
scripts `test/ci_policy.py`, `test/change_policy.py`, and
`test/docs_policy.py`. No compiler source, seed, extern, module form, or
pinned `talma_d1` file changes. `STATE.md` is not edited and no gate assertion
reads its contents. No `docs/FINDINGS.md` is created; that file belongs to a
later objective.

## Copy identity and gate adaptation

`(measured)` All nineteen compiler source files and `frozen.clif` are copied
byte-identically from `talma_d1`; `cmp -s` exits 0 for all 20 pairs and every
sha256 equals its `talma_d1` counterpart. The seed size stays 1232448 bytes and
sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`;
the delta from `talma_d1/frozen.clif` is 0. Copy identity is 20/20 and the
source bytes are unchanged. Falsifier: any copy byte or hash differs, the seed
size or hash changes, or any source or seed delta is nonzero.

`(derived)` The gate `talma_h1/check-step.sh` is adapted from
`talma_d1/check-step.sh` by pointing the working `SRC`, `LIB`, seed, current
self-emit, banner, header, module-form scan, and current-gate documentation and
CI assertions at `talma_h1`, while keeping the D1a-D1e tree/manifest/decision
checks, `D1_HASHES rows=35`, frozen records, old-root hashes, old-tier gate
facts, parent before-failing arms, and every inherited assertion and fixture
against the unchanged `talma_d1` tree. The hard fixed point, self-reproduction,
and final line `all checks passed (.clif size: 1232448 bytes)` are preserved.
The gate adds H1a-H1e arms. Falsifier: an inherited assertion is dropped,
skipped, or weakened; a pinned d1 hash differs; the fixed point fails; or the
gate carries a wall-clock timing assertion or a non-comment `STATE.md` literal.

## Policy, workflow, and fast path

`(derived)` The new `.github/workflows/ci.yml` keeps both jobs, runners,
timeouts 20 and 15, `push` on `main` and `pull_request` triggers, Rust 1.99.1,
the build command, and the two gate commands. It adds a top-level `concurrency`
block with group
`${{ github.workflow }}-${{ github.event_name == 'pull_request' && github.ref || github.sha }}`
and `cancel-in-progress: ${{ github.event_name == 'pull_request' }}`. Push
runs use the per-commit `github.sha` group, so an earlier pending `main` push
is not replaced; pull requests share their ref group and superseded
pull-request runs cancel. It checks out with
`fetch-depth: 0`, classifies changed files with
`talma_h1/test/change_policy.py --github-output "$GITHUB_OUTPUT"`, runs
`talma_h1/check-docs.sh`, and adds the Cargo cache and the heavy steps with the
one allowed condition `if: steps.classify.outputs.heavy == 'true'`. The cache
paths are `~/.cargo/registry` and `assembler/target`, and the key contains
`assembler/Cargo.lock`, `1.99.1`, `runner.os`, and `runner.arch`. Falsifier: a
required job, runner, timeout, command, or trigger disappears; an extra `if:`
appears; or a step can silently skip the gate.

`(derived)` `talma_h1/test/ci_policy.py` is the policy checker. It requires the
two jobs, runners, timeouts, build and assembler checks, both gate commands,
the exact top-level `on` block (`push` with `branches: [main]` only and
`pull_request` with no filters, no extra trigger keys or duplicate keys), the
exact per-push-commit PR-grouped concurrency group
`${{ github.workflow }}-${{ github.event_name == 'pull_request' && github.ref || github.sha }}`
with PR-only `cancel-in-progress`, both cache steps with both paths and all
key components, the classification and static docs steps, and the exact
allowed condition only on the cache, Rust toolchain, cargo build, assembler
check, and heavy gate steps. It rejects `continue-on-error`, timing tokens,
`qemu`, `emulat`, `cross-compil`, missing concurrency, a group that drops the
push-commit component or regroups both events onto one shared key,
unconditional `cancel-in-progress: true` or `false`, trigger filters, extra
or duplicate triggers, empty or bare-list `on` blocks, cache path or key
omissions, mutated conditions, extra `if:` lines, and unknown or extra steps.
It prints `CI POLICY OK: ...` and uses `CI POLICY FAIL: ...` on failure.
Falsifier: any listed fault mutation exits 0, or the positive current
workflow exits nonzero.

`(derived)` `talma_h1/test/change_policy.py` supports explicit changed-file
list mode and CI mode. In CI mode it reads the GitHub event and git history,
uses the pull-request base-to-head changed files for pull requests, rejects a
push commit with more than one parent as a merge commit, and fails closed to
`heavy=true` on an unknown event, missing event or diff, missing base or
parent, unreadable diff, empty change set, or any path outside the static
documentation and ledger allowlist. The allowlist covers `README.md`,
`BENCHMARKS.md`, `archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, and the
merge-maintained ledger file; compiler source, libraries, gates, fixtures,
tests, `.github/`, `assembler/`, CI files, and every other path classify as
`heavy=true`. It writes `heavy=true` or `heavy=false` to `$GITHUB_OUTPUT` when
requested. Falsifier: docs-only or ledger-only classifies heavy, or code,
mixed, gate, fixture, CI, merge, unrecognized-path, or missing-diff cases
classify light.

`(derived)` `talma_h1/test/docs_policy.py` and the thin wrapper
`talma_h1/check-docs.sh` cover at least every static README, `BENCHMARKS.md`,
`archive/README.md`, and three-docs token and structure assertion that the
full gate enforces: README section headings, order, x7 records fragment,
required tokens, and absent stale build examples; `BENCHMARKS.md` current and
retained tier sections and non-claims; archive root, retained, and mapping
entries; and current plus retained tier tokens in
`docs/PERFORMANCE_DISCIPLINE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, and
`docs/TOOL_LANGUAGE_PLAN.md`. It also mirrors the full gate's case-insensitive
forbidden-token scan over the six docs with the
`AUDITOR_HANDOVER.md` and `IMPLEMENTER_PROMPT.md` line exclusions, and the
case-insensitive `skip` requirement on `docs/TOOL_LANGUAGE_PLAN.md`. The
checker prints `DOCS POLICY OK: ...` and uses `DOCS POLICY FAIL: ...` on
failure. It does not read or assert the contents of the ledger file.
Falsifier: any token, structure, forbidden-token scan, or skip requirement
enforced by the full gate is removed and the checker still exits 0.

## CI time change projection

`(measured)` Baseline at `c705bbf`: `check` 11m35s (695s) of a 20-minute
timeout, `platform-arm64` 2m36s (156s) of a 15-minute timeout, and the
`talma_d1/check-step.sh` step 474s.

`(hypothesis)` On a warm cache keyed on `assembler/Cargo.lock`, Rust 1.99.1,
runner OS, and runner arch, `cargo build` falls from 81s to about 5s
to 20s on `check` and from 58s to about 5s to 20s on `platform-arm64`, saving
about 60s to 75s and about 40s to 55s respectively. A first run with a cache
miss gains 0s from the cache; cache restore and save overhead is about 5s to
20s. Target full `check` duration is about 9m30s to 10m30s, below the
16-minute 80% ceiling; target platform is about 1m50s to 2m10s. Concurrency
changes no single run's duration. On a docs-only or ledger-only change, the
heavy steps are skipped and the required `check` job runs checkout,
classification, and static docs checks: projected under 1 minute for `check`
and under 1 minute for `platform-arm64`, excluding runner queue time. The test
is the observed PR CI duration at the PR head on the cache path; if measured
`check` exceeds 16 minutes or lands within three minutes of the 20-minute
timeout, the tier stops and reports the timing table before proceeding.

## Gate arms and evidence

`(measured)` The H1a copy arm verifies 20/20 `cmp -s` pairs, equal sha256
values, seed size 1232448 and unchanged sha256, seed delta 0, the 27-file tier
list with no stray files, the fixed point and self-reproduction, and the
unchanged 32 `talma_d1` files and `D1_HASHES rows=35`. H1b checks the positive
workflow with the exact per-push-commit PR-grouped group and exactly 10
allowed heavy-condition lines, and rejects 36 workflow mutations covering
renamed job, changed runner, changed timeout, removed and changed gate
commands, missing cache, missing cache paths, missing key components for
lock, Rust, OS, and arch, missing concurrency, a workflow-plus-ref-only group,
a group dropping the push-commit component, a shared per-workflow group, a
both-events commit-only group, a group missing the workflow name,
unconditional true and false concurrency, push `paths-ignore` and `tags`
filters, extra branch entries, a pull-request `paths` filter, extra
`workflow_dispatch` and `workflow_call` triggers, duplicate `push`, an empty
`on` block, a bare-list `on` form, an empty `push` filter, a second unrelated
`if:` step, an extra unknown step, `if:` on a non-heavy step, `heavy ==
'false'`, `always()`, and a wrong step id. H1c covers docs-only,
ledger-only, code, mixed docs plus code, gate, fixture, CI, library,
unrecognized path, empty list, merge commit with a docs-only diff, missing and
unreadable diff, missing base, missing event, and unknown event cases, and
asserts `heavy=false` for docs-only and ledger-only and `heavy=true` for the
rest. H1d checks the docs policy positive and eight fire-on-fault arms
(removed README gate token, removed archive mapping entry, removed
current-tier doc token, removed `talma_x7/PROPOSAL.md` README token, removed
`linux-glibc-aarch64` README token, appended README role token, appended
archive role token, and removed all `skip`/`skipped` occurrences from
`docs/TOOL_LANGUAGE_PLAN.md`). H1e checks the documentation, README
structure with positive and
duplicated-heading and duplicated-fragment arms, archive mapping, layout,
header, forbidden-token scan, no timing assertion, and no ledger assertion.
Falsifier: a fault mutation passes, a required case classifies the wrong way,
the copy identity differs, or an inherited d1 check fails.

## Non-claims

`talma_h1` changes no compiler source, seed byte, parser, lexer, loader,
runtime, assembler, or build-driver behavior. It adds no runtime benchmark row
and makes no performance claim; local gate durations and CI step durations are
correctness and CI measurements, not runtime performance claims. It adds no
item 5 library, no item 6 performance primitive, no phase-2 tool, no parser or
surface work, and no `talma_x8/`. `STATE.md` is not edited, and no gate
assertion reads its contents. It creates no `docs/FINDINGS.md`. The gate is
correctness-only with no wall-clock timing assertion. These records are not phase-2 tool benchmarks.
