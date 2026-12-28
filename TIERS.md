# Tier ledger

Git commits and tags are the history record. This ledger starts at the reset and
names the immediate parent for each later row. An open row has commit `HEAD`;
the gate selects the unique open row. After merging, the row replaces `HEAD`
with the full commit id and the gate selects the latest full-commit row in
ledger order when no open row exists. The outcome field records the tier
outcome; it does not select the open row. The reset branch row has tier `reset`,
commit `HEAD`, parent `c5f915c81126188a84303373c5c797fa6c8ef648`, and outcome
`reset`. Prior rows retain their full commit ids and tier outcomes.

After PR #61 squash-merges, the implementer owns a follow-up PR based on the
post-merge `main`. That PR changes only this reset row's `commit` cell from
`HEAD` to the actual squash commit id. The architect holds merge authority;
local, follow-up, and main CI must be green before the follow-up is merged.

| tier | commit | parent | seed bytes | seed sha256 | changed source files | benchmark | outcome |
|---|---|---|---:|---|---|---|---|
| reset | af41b8ecbe5cc029ede1509795c95617266804ef | c5f915c81126188a84303373c5c797fa6c8ef648 | 1535983 | e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641 | none | source and seed identical to parent; no benchmark run | reset |
