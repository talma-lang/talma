# Consolidated tests

Run `bash tests/check.sh` from the repository root. The entrypoint builds the
current compiler and runs these sections:

- `tests/structural.py`: layout, layout-policy and evidence schemas, ledger
  chain and current-row selection, root benchmark summary, CI, license, and
  documentation checks.
- `tests/parent.py`: immediate-parent materialization, source/seed identity,
  fixed point, assertion-mutation probes, bounded benchmark-path fault arms,
  and executed parent/child output parity for the fixed probe and all five
  workloads at all three sizes.
- `tests/legacy.py`: retained V1–V14, U1–U13, and s3-model positive and
  fire-on-fault arms. View fixtures are under `tests/fixtures/legacy/view/`;
  UTF-8/JSON fixtures and the JSON library are under
  `tests/fixtures/legacy/string/` and `tests/fixtures/legacy/`.
- `tests/behavior.py`: current fixtures, module fixtures, multi-compile,
  driver failures, benchmark check mode, and workload parity.
- `arcs/strings/model/run.sh`: the strings model corpus and its rule-drop arms.

The root ledger retains prior rows and selects the unique `HEAD` row while one
is open, or the latest full-commit row when no `HEAD` row exists. Every row
after the first names the previous row's full commit as its `parent`; the first
row's ancestry is checked against `main`/`origin/main`. The outcome field
records the tier outcome and does not select the row.

After PR #61 squash-merges, the implementer owns a follow-up PR based on the
post-merge `main`. That PR changes only the reset row's `commit` cell from
`HEAD` to the actual squash commit id. The architect holds merge authority;
local, follow-up, and main CI must be green before that follow-up is merged.

The gate executes positive and fire-on-fault arms, prints each section's wall
time, and prints positive and fault counts separately by section and in total.
Only injected fault arms requiring rejection are included in the fault total.
Reset acceptance evidence is retained in the pull request and git history.

`tests/layout_policy.json` is the machine-readable layout policy. This reset
uses `copy-identity`: no live `tests/layout_evidence.json` is required. A future
`numeric` record requires that file with the ten fields defined by the policy
validator. The 64-byte controlled-address-shift value is a falsifier for the
layout mechanism, not a timing target.
