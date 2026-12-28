# Consolidated tests

Run `bash tests/check.sh` from the repository root. The entrypoint builds the current compiler and runs these sections:

- `tests/structural.py`: layout, ledger schema and current-row selection, root benchmark summary, CI, license, and documentation checks.
- `tests/parent.py`: immediate-parent materialization, source/seed identity, fixed point, bounded benchmark-path fault arms, and executed parent/child output parity for the fixed probe and all five workloads at all three sizes.
- `tests/behavior.py`: current fixtures, module fixtures, multi-compile, driver failures, benchmark check mode, and workload parity.
- `arcs/strings/model/run.sh`: the strings model corpus and its rule-drop arms.

The root ledger retains prior rows and selects the unique `HEAD` row while one
is open, or the latest full-commit row when no `HEAD` row exists. The outcome
field records the tier outcome and does not select the row.
The gate executes positive and fire-on-fault arms, prints each section's wall time,
and prints the total gate wall time and fault-arm count. Reset acceptance evidence
is retained in the pull request and git history.
