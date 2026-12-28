# Tier ledger

Git commits and tags are the history record. This ledger starts at the reset and
names the immediate parent for each later row. The current row has outcome
`reset`; its commit field uses `HEAD` while open and may be replaced with the
merge commit id after merging. Prior rows retain their full commit ids and a
`merged` outcome.

| tier | commit | parent | seed bytes | seed sha256 | changed source files | benchmark | outcome |
|---|---|---|---:|---|---|---|---|
| reset | HEAD | c5f915c81126188a84303373c5c797fa6c8ef648 | 1535983 | e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 | none | source and seed identical to parent; no benchmark run | reset |
