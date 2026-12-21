# CHAMP collision-bucket leak diagnostic

Non-gate diagnostic reproducer for the `STATE.md` open finding (owner `compiler/RC ownership tier`).

`champ_map_draft.talma` is the pre-fail-closed draft with direct owned `ChampBucketCons` entries; it is not under `talma_prereqs/lib/` and is not a positive gate arm. `bs3.talma` inserts `alpha`, `beta` with a constant-hash closure over a three-key sequence. Observed under the interposer: `MFL 17 14 3`; Valgrind reports lost `ChampBucketCons`/String blocks and error summary errors. The shipped r5 CHAMP modules instead adopt fail-closed `exit 136` on distinct full-hash collisions; arbitrary collision buckets remain deferred.
