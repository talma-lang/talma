# Consolidated tests

Run `bash tests/check.sh` from the repository root. The entrypoint builds the current compiler and runs these sections:

- `tests/structural.py`: layout, ledger, benchmark schema, CI, license, label inventory, and documentation checks.
- `tests/parent.py`: immediate-parent materialization, source identity, fixed point, and output parity.
- `tests/behavior.py`: current fixtures, module fixtures, multi-compile, driver failures, benchmark check mode, and workload parity.
- `arcs/strings/model/run.sh`: the strings model corpus and its rule-drop arms.

`tests/baseline-labels.txt` records the 313 labels from the reset input. `tests/label-map.tsv` maps each label to a named section or a drop reason. The gate executes positive and fire-on-fault arms and prints the total fault-arm count.
