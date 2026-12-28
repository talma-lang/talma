# Compiler benchmark

## Conditions

| item | value |
|---|---|
| seed | `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) |
| source | `current/src/compiler.talma` with modules in `current/lib/cmp/` |
| benchmark | identity: source and seed match the ledger parent; no benchmark run |
| instrument | the gate checks fixed-point emission and output parity without timing |
| variance | no timing series is recorded for this reset |
| falsifier | a source or seed difference from the parent requires a same-session parent/child benchmark |

## Self-compile

The reset has no new self-compile timing row. `bash tests/check.sh` builds the
parent and child compilers, checks `clif_A == clif_B == clif_C ==
current/frozen.clif`, and compares fixed probe and workload output.

## Parent-versus-child delta

| result | value |
|---|---|
| identity | compiler source and seed are byte-identical to parent `c5f915c81126188a84303373c5c797fa6c8ef648` |
| timing | no measurement and no timing threshold are asserted |
