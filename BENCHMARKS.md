# Talma benchmarks

The current tier is `talma_k21`, the output and source-buffer release tier. It rotates `talma_k20` into retained `tiers/talma_k20/` (71 files, copy identity 71/71, 71 pinned sha256 rows; 74 previous retained tiers in the repository), keeps 73 files in `current/`, changes exactly `current/src/compiler.talma` (sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), `current/lib/cmp/loader.talma` (sha256 `51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`) among the compiler source (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `src/compiler.talma`), the other 16 modules are byte-identical to `tiers/talma_k20/`), and adds `current/test/k21_release.py` and `current/test/k21_release_policy.py` (emitting `K21 RELEASE POLICY OK`) plus the k21 section of `current/OWNERSHIP_RELEASE.md`. `current/frozen.clif` is 1354548 bytes sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`; the immediate-parent fixed point from `tiers/talma_k20/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1353150 bytes sha256 `af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585` and `clif_B == clif_C == current/frozen.clif`. The output buffer state cell and final backing block are released by `mlFreeOutputBuffer` after the terminal write, the final source buffers and loader source list are released by `mlFreeSourceBuffers`, and `readAllGo` frees each abandoned growth buffer. Child-minus-all-removed self-compile release is 26 blocks and 3735856 bytes, with output 2 blocks and 2097176 bytes and source-side 24 blocks and 1638680 bytes; self-compile interposer totals move from parent k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600` to child k21 `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216 freed_requested_bytes=7688592 live_requested_bytes=81388624`. Fixed-input multi-compile releases 5 blocks and 98416 bytes per cycle, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), Valgrind `63 errors from 5 contexts`, and `OUTCOME T-C3=not met`. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k21 self-compile median 0.185792 s to 0.171022 s (`-7.95%`) and `self-compile free` 55 to 9276 (`+16765.45%`) under the single `self-compile free` exemption. `F049` and `F070` remain `carried` with k21 evidence while preserving historical k1, k18, k19, and k20 text and source keys; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` are retained; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; gate arms `K21a`, `K21b`, `K21c`, and `K21d` cover the increment; no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The previous retained `talma_k20` tier is, the candidate 1 buffer/list growth release tier. It rotates `talma_k19` into retained `tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; 73 previous retained tiers in the current map), keeps 71 files in `current/`, changes only `current/lib/cmp/base.talma` (sha256 `3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`) among `current/src/compiler.talma` and the 18 `current/lib/cmp/*.talma` modules under the base-only source allowlist, and adds `current/OWNERSHIP_RELEASE.md`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, and `current/test/k20_growth_policy.py` (emitting `K20 GROWTH POLICY OK`). `current/frozen.clif` is 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; the immediate-parent fixed point from `tiers/talma_k19/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1350580 bytes sha256 `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92` and `clif_B == clif_C == current/frozen.clif`; both fixed-point protocols are recorded distinctly. Candidate 1 frees old backing blocks in `bufGrow` and `listGrow`; the raw-alias audit finds 24 `bufData`, 19 `listData`, and 19 `bufPushBytes` sites with 0 live-alias and 0 source-alias sites; the growth fixture moves parent k19 from malloc=26 free=0 live=26 to child k20 malloc=26 free=12 live=14, and a fault compiler with the two free calls removed fails. Self-compile interposer evidence moves from parent k19 `malloc=2468649 free=56 live=2468593 requested_bytes=88864584 freed_requested_bytes=2240 live_requested_bytes=88862344` to child k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600`; same-source release is 9180 blocks and 3949664 bytes, current-source release is 9183 blocks and 3950016 bytes inside the candidate 1 bound. Fixed-input multi-compile cycles 0 and 6 move from live_delta=163014/live_bytes_delta=5925984 and free=0 to live_delta=162642/live_bytes_delta=5665440 and free=434 (43424 freed bytes per cycle), Valgrind stays at `63 errors from 5 contexts` on the compiler and 0 errors on the fixture, and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with k20 evidence while preserving historical k1/k18 text and source keys; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced, gate arms `K20a`, `K20b`, `K20c`, and `K20d` cover the increment, and no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The previous retained `talma_k19` tier is the target revision, carried debt, and multi-compile steady-state baseline tier. It rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k18/`, and adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py` (emitting `MULTI_COMPILE POLICY OK`), and `current/MULTI_COMPILE_BASELINE.md`. `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The replacement `T-C3` target requires compile-cycle steady-state with zero per-cycle growth in live blocks and live requested bytes, peak requested-byte and peak RSS stability against the recorded same-binary control spread, byte-identical cycle output, validity, positive allocation on every measured cycle, and enumerated persistent state; `T-C4` is removed from the active target table while its recorded not-met history stays in `docs/PERFORMANCE_PROGRESS.md`. The baseline report records `OUTCOME T-C3=not met` with live growth from 27169 to 163014 and live requested bytes from 987664 to 5925984, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, Valgrind `63 errors from 5 contexts`, and no target is marked met. `F049` and `F070` are `carried` open debt for the long-lived cleanup objective with reproducer pointers to `current/test/multi_compile_driver.talma`, `current/test/multi_compile.py`, and `current/MULTI_COMPILE_BASELINE.md`; `F079` remains resolved with `closure:3`, `rows=79` and `closure:3` are retained, and `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced. Gate arms `K19a`, `K19b`, `K19c`, and `K19d` cover the increment; target revision baseline commit `791eacca6a482a0f22971a2c8311e1f7ab39025a`; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k18` tier is the measurement and proposal tier for the `F049`/`F070` process-lifetime compiler-buffer tradeoff. It rotates `talma_k17` into retained `tiers/talma_k17/` (59 files, copy identity 59/59, 59 pinned sha256 rows; 71 previous retained tiers in the current map), keeps 62 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k17/`, and adds `current/BUFFER_RELEASE_PROPOSAL.md`, `current/test/heap_attribution.py`, and `current/test/buffer_release_policy.py` (emitting `BUFFER RELEASE POLICY OK`). `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The exit-heap baseline is malloc 2468649, free 56, live 2468593, requested bytes 88864584; the size-class and caller-symbol attribution partitions the live count and live requested bytes; `T-C3` requires freeing at least 2467593 live blocks for live at or below 1000 with malloc greater than free (total free at least 2467649), and `T-C4` at or above 3600000 free count cannot hold because free count cannot exceed malloc count and 3600000 exceeds measured malloc 2468649; neither target is marked met, the ownership constraints and at least four release candidate ladder entries are recorded, instrument limits and falsifier are recorded, and an explicit human decision request is recorded. Gate arms `K18a`, `K18b`, `K18c`, and `K18d` cover the increment; `F049` and `F070` carry the proposal pointer, measured baseline, instrument limits, falsifier, and open decision request; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK` and `BUFFER RELEASE POLICY OK` are enforced; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k17` tier is the record-only fixed-input compiler instruction cost instrument using single-event `perf stat -e instructions:u` (`current/test/perf_instructions.py`, record `current/INSTRUCTION_COST.md`, checker `current/test/instruction_cost_policy.py` emitting `INSTRUCTION COST POLICY OK`), preserving the `AGPL-3.0-only` license statement and leaving `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k16/`: it rotates `talma_k16` into retained `tiers/talma_k16/` (56 files, copy identity 56/56, 56 pinned sha256 rows; 70 previous retained tiers in the current map), keeps 59 files in `current/`, keeps `current/frozen.clif` at 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged), and adds gate arms `K17a`, `K17b`, `K17c`, and `K17d`. The first `talma_k16` transition measurement is record-only, not a gate, and asserts no timing threshold and no CI timing assertion: old median `3646226141` instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), same-binary control spread `0.000001%`, emitted CLIF `clif_A != clif_B` so the delta is not emission-neutral; beside the k16 wall delta `0.193249` s to `0.177639` s (`-8.08%`). `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, the `F049`/`F070` process-lifetime tradeoff is unchanged, and `LICENSE POLICY OK` remains enforced.

The previous retained `talma_k14` tier was the bounded compiler branchless select lowering for pure scalar value-position conditionals on `main` baseline `f25418a9b84b75246e45baef16e42c952beddbc8` (PR #15 `Add AGPL-3.0-only license and project intent statement`), preserving the `AGPL-3.0-only` license statement and keeping the compiler source, seed, probe bytes, and measurements unchanged from `7bd8885e94fa6da219506120473cdc637c6648e9`: it rotates `talma_k13` into retained `tiers/talma_k13/` (52 files, copy identity 52/52; 68 previous retained tiers in the current map), keeps 54 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and `current/lib/cmp/bytes.talma` (sha256 `468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k14_select_probe.talma` and `current/test/license_policy.py` (sha256 `2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`), regenerates `current/frozen.clif` to 1338739 bytes with sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` from parent seed `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K14a`, `K14b`, `K14c`, and `K14d`, with `K14d` including the enforced `AGPL-3.0-only` license policy checker emitting `LICENSE POLICY OK`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k13`, `talma_k12`, and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

The previous retained `talma_k13` tier was the bounded compiler masked byte-load peephole: it rotated `talma_k12` into retained `tiers/talma_k12/` (51 files, copy identity 51/51; 67 previous retained tiers in the current map), keeps 52 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and `current/lib/cmp/bytes.talma` (sha256 `6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k13_byte_mask_probe.talma`, regenerates `current/frozen.clif` to 1327650 bytes with sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a` from parent seed `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K13a`, `K13b`, `K13c`, and `K13d`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k12` and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

Measurement rules are in `docs/PERFORMANCE_DISCIPLINE.md`. Each table below
copies headline numbers from the committed record named in the row.
`bash benchmarks/strings/run.sh` overwrites `tiers/talma_s4/RESULTS.md` and
needs a quiet machine; the s4 rows below come from that run. The current
correctness gate is `bash current/check-step.sh`; the m1 module/CLI tier adds
no runtime benchmark row and its compile-time scaling record is in
`tiers/talma_m1/FREEZE_READINESS.md`, the m2 entry-contract/args tier records derived
complexity and instruments in `tiers/talma_m2/FREEZE_READINESS.md`, the m3
bytes/path library tier records derived complexity and functional instruments
in `tiers/talma_m3/FREEZE_READINESS.md`, and the m4 sys/io library tier adds no
runtime benchmark row and records derived complexity and functional instruments
in `tiers/talma_m4/FREEZE_READINESS.md`, the m5 env library tier adds no runtime
benchmark row and records derived complexity and functional instruments in
`tiers/talma_m5/FREEZE_READINESS.md`, the m6 stat library tier adds no runtime
benchmark row and records derived complexity and functional instruments in
`tiers/talma_m6/FREEZE_READINESS.md`, the m7 dir library tier adds no runtime
benchmark row and records derived complexity and functional instruments in
`tiers/talma_m7/FREEZE_READINESS.md`, and the m8 driver tier adds no runtime
benchmark row, records shell-level driver acceptance only in
`tiers/talma_m8/FREEZE_READINESS.md`, and makes no performance claim; the c1
error-path types library tier adds no runtime benchmark row, records derived
layout/allocation, complexity, and functional instruments in
`tiers/talma_c1/FREEZE_READINESS.md`, and makes no performance claim; the c2
growable byte Buffer library tier adds no runtime benchmark row, records
derived complexity, layout/allocation, and functional instruments in
`tiers/talma_c2/FREEZE_READINESS.md`, and makes no performance claim; the c3 i64
Array library tier adds no runtime benchmark row, records derived complexity,
layout/allocation, and functional instruments in
`tiers/talma_c3/FREEZE_READINESS.md`, and makes no performance claim; the c4 i64
ordering library tier adds no runtime benchmark row, records derived
complexity, no-allocation, and functional instruments in
`tiers/talma_c4/FREEZE_READINESS.md`, and makes no performance claim; the c5
generic ordered Map library tier adds no runtime benchmark row, records
derived complexity, allocation, and functional instruments in
`tiers/talma_c5/FREEZE_READINESS.md`, and makes no performance claim; the c6
generic ordered Set library tier adds no runtime benchmark row, records
derived complexity, allocation, and functional instruments in
`tiers/talma_c6/FREEZE_READINESS.md`, and makes no performance claim; the c7
error-channel wrappers library tier adds no runtime benchmark row, records
derived complexity, wrapper allocation, precheck order, and functional
instruments in `tiers/talma_c7/FREEZE_READINESS.md`, and makes no performance
claim; the o1 platform boundary library tier adds no runtime benchmark row,
records derived boundary complexity, ABI/contract evidence, and functional
instruments in `tiers/talma_o1/FREEZE_READINESS.md`, and makes no performance claim; the o2
portable stream and environment library tier adds no runtime benchmark row,
records derived stream/environment complexity and functional instruments in
`tiers/talma_o2/FREEZE_READINESS.md`, and makes no performance claim; the o3
portable filesystem library tier adds no runtime benchmark row, records derived
filesystem complexity and functional instruments in
`tiers/talma_o3/FREEZE_READINESS.md`, and makes no performance claim; the o4
portable fallible-wrapper library tier adds no runtime benchmark row, records
derived wrapper allocation/precheck complexity and functional instruments in
`tiers/talma_o4/FREEZE_READINESS.md`, and makes no performance claim; the o5
target-selection tier adds no runtime benchmark row, records compile-time
scaling in `tiers/talma_o5/FREEZE_READINESS.md`, and makes no performance claim; the
o6 platform CI matrix and closure tier adds no runtime benchmark row, records
the closure and two-job CI matrix in `tiers/talma_o6/FREEZE_READINESS.md`, and makes
no performance claim; the r1 policy, registry, and module-root decision tier
adds no runtime benchmark row, records the policy, registry, and root decision
in `tiers/talma_r1/FREEZE_READINESS.md`, and makes no performance claim; the r2
numeric/float model and comparator total-order decision tier adds no runtime
benchmark row, records the decision in `tiers/talma_r2/FREEZE_READINESS.md`, and
makes no performance claim; the r3 owned and drop-tracked element storage
decision tier adds no runtime benchmark row, records the decision and probe
evidence in `tiers/talma_r3/FREEZE_READINESS.md` and `tiers/talma_r3/RESULTS.md`, and makes
no performance claim; the r4 collection failure channel decision tier adds no
runtime benchmark row, records the decision and probe evidence in
`tiers/talma_r4/FREEZE_READINESS.md` and `tiers/talma_r4/RESULTS.md`, and makes no
performance claim.

## k10 bounded stdlib dir_walk direct-load/store optimization

The previous retained `talma_k10` tier was the bounded stdlib direct-load/store path/dir/stat tier: it rotates `talma_k9` into retained `tiers/talma_k9/` (48 files, copy identity 48/48, 48 pinned sha256 rows; 64 previous retained tiers in the map at its freeze) and kept 49 files in its frozen tree with compiler source and seed byte-identical to `tiers/talma_k9/` (copy identity 20/20, seed delta 0; seed 1281727 bytes, sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`). It changed only `stdlib/lib/std/dir.talma`, `stdlib/lib/std/path.talma`, and `stdlib/lib/std/stat.talma` to remove per-byte helper calls from copy and NUL-scan loops, added `current/test/k10_dir_walk_probe.talma`, updated `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_MILESTONE.md`, and added gate arms `K10a`, `K10b`, `K10c`, and `K10d`. Measured `dir_walk` at 16384 files N=9: Talma median 0.032215 s before and 0.016018 s after, C-O2 0.016098 s to 0.016028 s, Rust 0.016100 s to 0.016090 s, T/C-O2 2.00x to 1.00x, T/Rust 2.00x to 1.00x, peak RSS 16304 to 16456 KiB, output `16384 40 802777`; extended N=21 Talma median 0.032218 s to 0.016682 s, T/C-O2 2.01x to 1.05x, T/Rust 2.00x to 1.05x, floor separation 17.85x to 9.01x. Target outcomes: `T-W2`, `T-D1`, and `T-D2` met; `T-D3` not met with gap 0.001828 s to 0.018510 s, owner later workload/instrument tier, trigger floor-separation re-evaluation or larger-size protocol, falsifier measured N=21 median below 10x floor. No timing threshold is asserted, no CI timing assertion is added, no new primitive or workload-source change is made, and no performance improvement claim is made beyond measured conditions.

## k9 bounded compiler hot-accessor and call-overhead reduction

`talma_k9` is the bounded compiler hot-accessor and call-overhead reduction tier: it rotates `talma_k8` into retained `tiers/talma_k8/` (47 files, copy identity 47/47; 63 previous retained tiers in the map at its freeze), changes the four compiler modules `current/lib/cmp/base.talma`, `current/lib/cmp/borrow.talma`, `current/lib/cmp/reuse.talma`, and `current/lib/cmp/types.talma`, regenerates `current/frozen.clif` to 1281727 bytes with sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, adds `current/test/k9_compiler_probe.talma`, updates `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K9a`, `K9b`, `K9c`, and `K9d`. It kept the tier tree at 48 files, records target outcomes `T-C1` met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime tradeoff, asserts no timing threshold, adds no CI timing assertion, and leaves `F079` open with the seven `talma_k6` rows resolved. Parent-versus-child compiler delta: self-compile median wall time 0.615349 s parent vs 0.214759 s child (-65.10%), peak RSS 110696 KiB, interposer malloc/free/live/requested bytes 2320927/55/2320872/83488752 (parent and child equal), and scaling medians single M=250/500/1000 0.008018/0.016108/0.064460 s and modules K=10/20/40 per=25 0.008065/0.016128/0.032342 s. Target outcomes: `T-C1` met, `T-C2` met, `T-C5` met, `T-C3`/`T-C4` not met with the process-lifetime `F049`/`F070` tradeoff. No timing threshold is asserted, no CI timing assertion is added, no new primitive or workload-source change is made, and no performance improvement claim is made beyond measured conditions.

## k8 bounded compiler buffer/list allocation reduction

`talma_k8` is the previous bounded compiler buffer/list allocation-reduction tier: it rotates `talma_k7` into retained `tiers/talma_k7/` (45 files, copy identity 45/45; 62 previous retained tiers in the map at its freeze), changes only the bounded compiler buffer/list helper path in `current/lib/cmp/base.talma` with minimal call-site adjustments in `current/lib/cmp/loader.talma` and `current/lib/cmp/prelude.talma`, regenerates `current/frozen.clif` to 1278610 bytes with sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`, adds `current/test/k8_compiler_probe.talma`, `current/test/dir_walk_extended.py`, and `docs/PERFORMANCE_PROGRESS.md`, updates `docs/PERFORMANCE_BASELINE.md` and `docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K8a`, `K8b`, `K8c`, and `K8d` with 47 files in the current tree. Parent-versus-child compiler delta: self-compile median wall time 0.765946 vs 0.716012 s (-6.52%), peak RSS 156992 vs 109680 KiB (-30.14%), malloc 3856972 vs 2308582 (-40.15%), free 55 vs 55 (0.00%), live 3856917 vs 2308527 (-40.15%), requested bytes 120198960 vs 83115760 (-30.85%), six scaling medians within -49.50% to +0.39%, all within the pre-stated 10% margin. Target outcomes: `T-C1` not met (remaining gap 0.166012 s against at or below 0.550 s), `T-C2` met, `T-C5` met, `T-C3`/`T-C4` not met with the process-lifetime `F049`/`F070` tradeoff. No timing threshold is asserted, no CI timing assertion is added, no new primitive or workload-source change is made, and no performance improvement claim is made beyond measured conditions. Frozen `benchmarks/compiler/RESULTS.md` and `benchmarks/workloads/RESULTS.md` stay unchanged. `F079` was tracked open at that freeze and resolved in `talma_k16`, the seven `talma_k6` rows have unchanged carried dispositions, and `docs/FINDINGS.md` stays at rows=79 and closure=3.

## k7 pre-application performance milestone proposal and baseline record

`talma_k7` rotates `talma_k6` into retained `tiers/talma_k6/` (44 files, copy identity 44/44; 61 previous retained tiers in the map at its freeze), keeps compiler source and `current/frozen.clif` byte-identical to `tiers/talma_k6/` (copy identity 20/20, seed delta 0; seed 1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), kept the tier tree at 45 files, and adds `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, and `current/test/milestone_policy.py` with gate arms `K7a`, `K7b`, `K7c`, and `K7d`. The proposal states 13 recorded goals (T-W1 through T-W5, T-C1 through T-C5, T-D1 through T-D3) with baseline value, comparison, conditions, and falsifier, plus the measurement protocol and pre-application decision gate. The baseline record measures the five workload largest sizes, the compiler self-compile metrics, and the extended `dir_walk` N=21 measurement: `literal_search` 0.465266 s, `dir_walk` 0.031886 s, `json_filter` 0.264774 s, `expr_interp` 0.214826 s, `sort_map` 0.415175 s; self-compile median 0.765880 s, peak RSS 158624 KiB, interposer 3849383/55/3849328/119980344; extended `dir_walk` N=21 Talma median 0.020448 s with T/C-O2 1.89x and T/Rust 1.65x. No timing threshold is asserted, no CI job adds a timing assertion, no performance improvement claim is made in this increment, and frozen `benchmarks/workloads/RESULTS.md` and `benchmarks/compiler/RESULTS.md` stay unchanged. `F079` was tracked open at that freeze and resolved in `talma_k16`, the seven `talma_k6` rows have unchanged carried dispositions, and `docs/FINDINGS.md` stays at rows=79 and closure=3.

## k6 bottleneck measurement and closure record

`talma_k6` is the bottleneck measurement and closure record tier: it rotates `talma_k5` into retained `tiers/talma_k5/` (42 files, copy identity 42/42; 60 previous retained tiers in the map at its freeze), keeps compiler source and `current/frozen.clif` byte-identical to `tiers/talma_k5/` (copy identity 20/20, seed delta 0; seed 1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), writes `current/BOTTLENECK_RESULTS.md` and `arcs/closure/ARC-CLOSURE.md`, resolves or re-justifies `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074` with recorded evidence, owner, trigger, reopen condition, falsifier, and smallest counterexample check, adds gate arms `K6a`, `K6b`, `K6c`, and `K6d` plus `current/test/bottleneck_policy.py`, kept the tier tree at 44 files, changes no compiler source, seed, or workload timing behavior, and asserts no timing threshold and no phase-2 tool claim. The bottleneck stage record is `current/BOTTLENECK_RESULTS.md`; it records the seven finding sections, conditions, instrumentation limits, and non-claims. F008/F029 measure one 48-byte `Stat` cell per `statPath` call (`MFL 1 1 0`, `MFL 1108 1108 0`, `MFL 4180 4180 0`); F011 records non-fire with zero `store.i64` in both reproducers and the firing control (`2` stores, exit 7); F035 records a constant 1701.0 instructions/record helper delta and `w8_format_pure` `0 0 0 0`; F004 cites the r5 largest-size deltas with `R5-CANON` equality; F072 records CI durations; F074 records fixed-N loader medians 0.096290, 0.094073, and 0.096337. No timing threshold is asserted and no performance claim is made beyond the recorded conditions; no phase-2 tool benchmark is claimed.

## k5 compiler RC/drop-placement closure

Retained `tiers/talma_k5/` (42 files, copy identity 42/42) recorded the `talma_k5` tier that rotated `talma_k4` into retained
`tiers/talma_k4/` (40 files, copy identity 40/40; 59 previous retained tiers
in the current map), changes only `current/lib/cmp/borrow.talma` in the
compiler source so dead-drop placement drops the original `statPath` binding
as well as the incremented alias, regenerates `current/frozen.clif` to 1277522
bytes with sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`, adds
`current/test/f078_stat_binding_drop.talma` and
`current/test/f078_nested_let_control.talma`, resolves `F078` (`closure:2`),
and adds `arcs/closure/ARC-AMENDMENT.md`, gate arms `K5a`, `K5b`, and `K5c`.
`F008` and `F029` stay `documented`; their one-cell `Stat`
measurement/re-justification and the bottleneck closure stage move to
`talma_k6`, with `current/BOTTLENECK_RESULTS.md` and
`arcs/closure/ARC-CLOSURE.md` deferred to that tier.

Compiler benchmark parent-versus-child delta from
`current/COMPILER_BENCHMARK.md`, parent seed `tiers/talma_k4/frozen.clif`
(1275431 bytes, sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`), child
seed `current/frozen.clif` (1277522 bytes): self-compile median wall time
0.665385 s child versus 0.665533 s parent (-0.02%), peak RSS 158076 versus
158076 KiB (0.00%), interposer malloc/free/live/requested bytes
3849383/55/3849328/119980344 versus 3849383/55/3849328/119980344 (0.00%,
0.00%, 0.00%, 0.00%); six scaling medians within -2.26% to +1.99%; no
metric increase above the 10% margin. Functional evidence: parent minimal
reproducer `MFL 1 0 1` with Valgrind `definitely lost: 48 bytes in 1 blocks`;
child `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0` (`MFL 1 1 0`); nested-let
control balanced `MFL 1 1 0` on both; `dir_walk` parent 1024 `MFL 1108 45
1063` and `dir_walk` child `MFL 1108 1108 0` at 1024, `MFL 4180 4180 0` at
4096, `MFL 16468 16468 0` at 16384 with byte-equal outputs. The frozen
workload record `benchmarks/workloads/RESULTS.md` stays unchanged; command
`bash benchmarks/workloads/run.sh --check` exits 0 with five workloads and
three sizes byte-equal and no timing or record write. No timing threshold is
asserted and no performance claim is made beyond these measured conditions.

## k4 tool-shaped pre-tool benchmark workloads

The retained `tiers/talma_k4/` tier rotates `talma_k3` into retained
`tiers/talma_k3/` (39 files, 58 previous retained tiers), keeps every
compiler source, loader, and seed byte-identical to `tiers/talma_k3/` (copy
identity 20/20, seed delta 0; current file count 40 files; current seed
1275431 bytes sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`), and
adds the committed pre-tool workload corpus under `benchmarks/workloads/`
with five new workloads (`literal_search`, `dir_walk`, `json_filter`,
`expr_interp`, `sort_map`) and Talma, C, and Rust peers. It adds no compiler
runtime benchmark row, changes no compiler source or seed, and needs no
compiler benchmark rerun: the parent-versus-child compiler delta is 0
(derived) by copy identity 20/20 and seed delta 0, with falsifier any source
or seed byte difference. Existing byte/word count (`benchmarks/strings/wc_bytes/`)
and string building/formatting (`benchmarks/strings/build_fmt/`,
`benchmarks/strings/format_ops/`) are covered without duplicate sources; the
historical five workloads stay in retained tier records. `F037` and `F051` are
resolved with evidence in `benchmarks/workloads/README.md`,
`benchmarks/workloads/RESULTS.md`, `benchmarks/workloads/run.sh`, the five
workload paths, `current/FREEZE_READINESS.md`, and gate arms `K4b` and `K4c`.
No phase-2 tool (`bdu`, `bfd`, `bjq`, `bgrep`) is implemented; these are
pre-tool candidates under the named-tool-need rule and make no phase-2 tool
claim. `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074` stay
deferred to the `talma_k6` bottleneck closure stage per
`arcs/closure/ARC-AMENDMENT.md` (not closed in `talma_k5`; `F008` and `F029`
remain `documented`). No timing threshold is a pass/fail rule and no CI job
runs the N=9 timing pass.

At a glance from `benchmarks/workloads/RESULTS.md` (single host, single
session, one warm-up, N=9, largest size per workload; ratios use medians;
output equality checked with `cmp` before timing):

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 | 0.415021 | 0.264815 | 0.114751 | 0.214980 | 1.57x | 3.62x | 1.93x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 | 0.032148 | 0.016122 | 0.016053 | 0.016100 | 1.99x | 2.00x | 2.00x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 | 0.264744 | 0.264793 | 0.114508 | 0.064543 | 1.00x | 2.31x | 4.10x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 | 0.164724 | 0.214912 | 0.114807 | 0.114839 | 0.77x | 1.43x | 1.43x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 | 0.314836 | 0.414935 | 0.264699 | 0.264718 | 0.76x | 1.19x | 1.19x | byte-equal (`cmp` exit 0) |

The full conditions, per-size min/median/population-variance tables, scaling
expectations and falsifiers, peak RSS, output equality, coverage decisions,
instrument limits, and non-claims are in `benchmarks/workloads/RESULTS.md`
with protocol in `benchmarks/workloads/README.md`; the checker is
`current/test/workload_benchmark_policy.py` and the gate arms are `K4a`, `K4b`, `K4c`, `K4d`.
No performance claim is made beyond the recorded measurements and their
conditions; no timing threshold is asserted.

## r5 proxy measurements

r5 proxy headline: `R5-CANON` output equality held across AVL/B-tree/CHAMP/control for all four workloads/distributions/sizes; B-tree set was faster than AVL by more than 10% at the largest size in four of six set configurations (see table/deltas in `tiers/talma_r5/RESULTS.md`). These proxy workloads are prerequisite structure measurements, not phase-2 tool benchmarks and make no performance claim for `bdu` or `bjq`.

Source: `tiers/talma_r5/RESULTS.md` (quiet-machine N=9, host and caps recorded there).

## r6 view/slice probe record

r6 is a correctness and probe tier: it adds no runtime benchmark row and makes no performance claim. The view/slice and boundary-aware semantics decision is `arcs/prereqs/VIEW-SEMANTICS.md`; the committed fixture, interposer, Valgrind, and trap evidence is in `tiers/talma_r6/RESULTS.md` (correctness-only; the gate has no wall-clock timing assertion). These probes are not phase-2 tool benchmarks.

## r7 deep-stack-safety probe record

r7 is a correctness and probe tier: it adds no runtime benchmark row and makes no performance claim. The deep-stack-safety strategy decision is `arcs/prereqs/DEEP-STACK.md`; the caged depth-ladder, output equality, interposer, and Valgrind evidence is in `tiers/talma_r7/RESULTS.md` (correctness-only; the gate has no wall-clock timing assertion). These probes are not phase-2 tool benchmarks.

## r8 ownership model and compiler-as-customer probe record

r8 is a decision and probe tier: it adds no runtime benchmark row and makes no performance claim. The ownership model decision is `arcs/prereqs/OWNERSHIP-MODEL.md`; the read-only compiler inventory is `tiers/talma_r8/COMPILER-INVENTORY.md`; the fixture outputs, interposer lines, Valgrind summaries, and T18 reuse CLIF/allocation evidence are in `tiers/talma_r8/RESULTS.md` (correctness-only; the gate has no wall-clock timing assertion). These probes are not phase-2 tool benchmarks.

## r10 consolidation, policy/registry freeze, and closure record

r10 is a decision and closure tier: it adds no runtime benchmark row, makes no performance claim, and records no phase-2 tool benchmark. The closure record is `arcs/prereqs/ARC-CLOSURE.md` with the consolidated final policy and registry, delivered tiers, measurements, decisions, and findings disposition; the tier records are `tiers/talma_r10/PROPOSAL.md` and `tiers/talma_r10/FREEZE_READINESS.md`. The gate is correctness-only with no wall-clock timing assertion. These records and probes are not phase-2 tool benchmarks.

## x1 parent-support and gate-adaptation verification

x1 is a bridge tier: it copies the r10 compiler source and seed byte-identically and changes no compiler source or behavior. It adds no runtime benchmark row and makes no performance claim. The tier records are `tiers/talma_x1/PROPOSAL.md` and `tiers/talma_x1/FREEZE_READINESS.md`; the approved arc proposal is `arcs/compiler/ARC-PROPOSAL.md`. The gate is correctness-only with no wall-clock timing assertion. These records are not phase-2 tool benchmarks.

## l1 module-loader same-name type/variant fix

l1 is a single-file compiler loader-fix tier: it fixes the module loader so a data type's own variant may share the type name in file-root mode, produces the new seed `tiers/talma_l1/frozen.clif` (1120553 bytes), and adds no runtime benchmark row and no performance claim. The tier records are `tiers/talma_l1/PROPOSAL.md` and `tiers/talma_l1/FREEZE_READINESS.md`; the ladder amendment is `arcs/compiler/ARC-AMENDMENT.md`; the approved arc proposal is `arcs/compiler/ARC-PROPOSAL.md`. The gate is correctness-only with no wall-clock timing assertion. These records are not phase-2 tool benchmarks and make no performance claim.

## x2 leaf extraction and first modular seed

x2 is the first modular compiler tier: it extracts `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, and `cmp/names` into `tiers/talma_x2/lib/cmp/` verbatim, keeps the remaining forms in `tiers/talma_x2/src/compiler.talma`, and freezes the first modular seed `tiers/talma_x2/frozen.clif` (1225483 bytes). It adds no runtime benchmark row and makes no performance claim. The tier records are `tiers/talma_x2/PROPOSAL.md` and `tiers/talma_x2/FREEZE_READINESS.md`; the approved arc proposal is `arcs/compiler/ARC-PROPOSAL.md`; the ladder amendment is `arcs/compiler/ARC-AMENDMENT.md`; retained tier records include `tiers/talma_l1/PROPOSAL.md`, `tiers/talma_l1/FREEZE_READINESS.md`, `tiers/talma_x1/PROPOSAL.md`, and `tiers/talma_x1/FREEZE_READINESS.md`. The gate is correctness-only with no wall-clock timing assertion. These records are not phase-2 tool benchmarks and make no performance claim.

## x3 front-end extraction

x3 is the front-end extraction tier: it extracts `cmp/lexer`, `cmp/parser`, `cmp/data`, `cmp/prelude`, `cmp/mono`, and `cmp/elab` into `tiers/talma_x3/lib/cmp/` verbatim, keeps the remaining forms in `tiers/talma_x3/src/compiler.talma`, and freezes the front-end seed `tiers/talma_x3/frozen.clif` (1227801 bytes). It adds no runtime benchmark row and makes no performance claim. The tier records are `tiers/talma_x3/PROPOSAL.md` and `tiers/talma_x3/FREEZE_READINESS.md`; the approved arc proposal is `arcs/compiler/ARC-PROPOSAL.md`; the ladder amendment is `arcs/compiler/ARC-AMENDMENT.md`; retained tier records include `tiers/talma_x2/PROPOSAL.md`, `tiers/talma_x2/FREEZE_READINESS.md`, `tiers/talma_l1/PROPOSAL.md`, `tiers/talma_l1/FREEZE_READINESS.md`, `tiers/talma_x1/PROPOSAL.md`, and `tiers/talma_x1/FREEZE_READINESS.md`. The gate is correctness-only with no wall-clock timing assertion. These records are not phase-2 tool benchmarks and make no performance claim.

## x4 middle/back-end extraction

x4 is the middle/back-end extraction tier: it extracts `cmp/unroll`, `cmp/borrow`, `cmp/reuse`, `cmp/rc`, `cmp/typecheck`, and `cmp/emit` into `tiers/talma_x4/lib/cmp/` verbatim, keeps the remaining forms in `tiers/talma_x4/src/compiler.talma`, and freezes the middle/back-end seed `tiers/talma_x4/frozen.clif` (1230571 bytes, sha256 `60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d`). It adds no runtime benchmark row and makes no performance claim. The tier records are `tiers/talma_x4/PROPOSAL.md` and `tiers/talma_x4/FREEZE_READINESS.md`; the approved arc proposal is `arcs/compiler/ARC-PROPOSAL.md`; the ladder amendment is `arcs/compiler/ARC-AMENDMENT.md`; retained tier records include `tiers/talma_x3/PROPOSAL.md`, `tiers/talma_x3/FREEZE_READINESS.md`, `tiers/talma_x3/check-step.sh`, `tiers/talma_x3/frozen.clif`, `tiers/talma_x2/PROPOSAL.md`, `tiers/talma_x2/FREEZE_READINESS.md`, `tiers/talma_l1/PROPOSAL.md`, `tiers/talma_l1/FREEZE_READINESS.md`, `tiers/talma_x1/PROPOSAL.md`, and `tiers/talma_x1/FREEZE_READINESS.md`. The gate is correctness-only with no wall-clock timing assertion. These records are not phase-2 tool benchmarks and make no performance claim.

## x5 loader extraction and complete module DAG

x5 is the loader extraction tier: it extracts `cmp/loader` into `tiers/talma_x5/lib/cmp/` verbatim, leaves the root with `main` only, completes the 18-module DAG, and freezes the complete-DAG seed `tiers/talma_x5/frozen.clif` (1232448 bytes, sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`). It adds no runtime benchmark row and makes no performance claim. The tier records are `tiers/talma_x5/PROPOSAL.md` and `tiers/talma_x5/FREEZE_READINESS.md`; the approved arc proposal is `arcs/compiler/ARC-PROPOSAL.md`; the ladder amendment is `arcs/compiler/ARC-AMENDMENT.md`; retained tier records include `tiers/talma_x4/PROPOSAL.md`, `tiers/talma_x4/FREEZE_READINESS.md`, `tiers/talma_x4/check-step.sh`, `tiers/talma_x4/frozen.clif`, `tiers/talma_x3/PROPOSAL.md`, `tiers/talma_x3/FREEZE_READINESS.md`, `tiers/talma_x3/check-step.sh`, `tiers/talma_x3/frozen.clif`, `tiers/talma_x2/PROPOSAL.md`, `tiers/talma_x2/FREEZE_READINESS.md`, `tiers/talma_l1/PROPOSAL.md`, `tiers/talma_l1/FREEZE_READINESS.md`, `tiers/talma_x1/PROPOSAL.md`, and `tiers/talma_x1/FREEZE_READINESS.md`. The gate is correctness-only with no wall-clock timing assertion. These records are not phase-2 tool benchmarks and make no performance claim.

## x6 loader-discriminating self-host fixed point

x6 is a byte-identical copy tier: it copies all nineteen `talma_x5` source files and `tiers/talma_x5/frozen.clif` byte-identically into `tiers/talma_x6/`, freezes `tiers/talma_x6/frozen.clif` (1232448 bytes, sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`, byte-identical to `tiers/talma_x5/frozen.clif`), changes no compiler source or seed, and adds four `cmp/loader` fire-on-fault arms (`loader_mapping`, `loader_mangle`, `loader_search`, `loader_cycle`) with positive controls and before-failing x5 evidence. It adds no runtime benchmark row and makes no performance claim. The tier records are `tiers/talma_x6/PROPOSAL.md` and `tiers/talma_x6/FREEZE_READINESS.md`; the approved arc proposal is `arcs/compiler/ARC-PROPOSAL.md`; the ladder amendment is `arcs/compiler/ARC-AMENDMENT.md`; retained tier records include `tiers/talma_x5/PROPOSAL.md`, `tiers/talma_x5/FREEZE_READINESS.md`, `tiers/talma_x5/check-step.sh`, `tiers/talma_x5/frozen.clif`, `tiers/talma_x4/PROPOSAL.md`, `tiers/talma_x4/FREEZE_READINESS.md`, `tiers/talma_x4/check-step.sh`, `tiers/talma_x4/frozen.clif`, `tiers/talma_x3/PROPOSAL.md`, `tiers/talma_x3/FREEZE_READINESS.md`, `tiers/talma_x3/check-step.sh`, `tiers/talma_x3/frozen.clif`, `tiers/talma_x2/PROPOSAL.md`, `tiers/talma_x2/FREEZE_READINESS.md`, `tiers/talma_l1/PROPOSAL.md`, `tiers/talma_l1/FREEZE_READINESS.md`, `tiers/talma_x1/PROPOSAL.md`, and `tiers/talma_x1/FREEZE_READINESS.md`. The gate is correctness-only with no wall-clock timing assertion. These records are not phase-2 tool benchmarks and make no performance claim.

## x7 compiler self-modularization closure record tier

x7 is the closure record tier of the compiler self-modularization arc: it copies all nineteen `talma_x6` source files and `tiers/talma_x6/frozen.clif` byte-identically into `tiers/talma_x7/`, freezes `tiers/talma_x7/frozen.clif` (1232448 bytes, sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`, byte-identical to `tiers/talma_x6/frozen.clif` and `tiers/talma_x5/frozen.clif`), changes no compiler source or seed, adds `arcs/compiler/ARC-CLOSURE.md`, and closes the arc through `talma_x7`. It adds no runtime benchmark row and makes no performance claim. The tier records are `tiers/talma_x7/PROPOSAL.md` and `tiers/talma_x7/FREEZE_READINESS.md`; the closure record is `arcs/compiler/ARC-CLOSURE.md`; the approved arc proposal is `arcs/compiler/ARC-PROPOSAL.md`; the ladder amendment is `arcs/compiler/ARC-AMENDMENT.md`; retained tier records include `tiers/talma_x6/PROPOSAL.md`, `tiers/talma_x6/FREEZE_READINESS.md`, `tiers/talma_x6/check-step.sh`, `tiers/talma_x6/frozen.clif`, `tiers/talma_x5/PROPOSAL.md`, `tiers/talma_x5/FREEZE_READINESS.md`, `tiers/talma_x5/check-step.sh`, `tiers/talma_x5/frozen.clif`, `tiers/talma_x4/PROPOSAL.md`, `tiers/talma_x4/FREEZE_READINESS.md`, `tiers/talma_x4/check-step.sh`, `tiers/talma_x4/frozen.clif`, `tiers/talma_x3/PROPOSAL.md`, `tiers/talma_x3/FREEZE_READINESS.md`, `tiers/talma_x3/check-step.sh`, `tiers/talma_x3/frozen.clif`, `tiers/talma_x2/PROPOSAL.md`, `tiers/talma_x2/FREEZE_READINESS.md`, `tiers/talma_l1/PROPOSAL.md`, `tiers/talma_l1/FREEZE_READINESS.md`, `tiers/talma_x1/PROPOSAL.md`, and `tiers/talma_x1/FREEZE_READINESS.md`. The gate is correctness-only with no wall-clock timing assertion. These records are not phase-2 tool benchmarks and make no performance claim.

## d1 surface decision tier

d1 is the phase-1 item-4 surface decision tier: it copies all nineteen
`talma_x7` source files and `tiers/talma_x7/frozen.clif` byte-identically into
`tiers/talma_d1/`, freezes `tiers/talma_d1/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`,
byte-identical to `tiers/talma_x7/frozen.clif`, `tiers/talma_x6/frozen.clif`, and
`tiers/talma_x5/frozen.clif`), changes no compiler source or seed, and records the
surface decision in `arcs/surface/SURFACE-DECISION.md` (keep s-expressions
for the first tools; no parser/surface work scheduled; phase 1 item 5 next
under the named-tool-need rule; phase 2 order `bdu`, `bfd`, `bjq`, `bgrep`
retained). It adds no runtime benchmark row and makes no performance claim.
The tier records are `tiers/talma_d1/PROPOSAL.md` and
`tiers/talma_d1/FREEZE_READINESS.md`; the decision record is
`arcs/surface/SURFACE-DECISION.md`; retained records include
`tiers/talma_x7/PROPOSAL.md`, `tiers/talma_x7/FREEZE_READINESS.md`,
`tiers/talma_x7/check-step.sh`, `tiers/talma_x7/frozen.clif` (byte-identical to
`tiers/talma_x5/frozen.clif`), `tiers/talma_x6/PROPOSAL.md`,
`tiers/talma_x6/FREEZE_READINESS.md`, `tiers/talma_x6/check-step.sh`,
`tiers/talma_x6/frozen.clif`, `tiers/talma_x5/PROPOSAL.md`,
`tiers/talma_x5/FREEZE_READINESS.md`, `tiers/talma_x5/check-step.sh`,
`tiers/talma_x5/frozen.clif`, `tiers/talma_x4/PROPOSAL.md`,
`tiers/talma_x4/FREEZE_READINESS.md`, `tiers/talma_x4/check-step.sh`,
`tiers/talma_x4/frozen.clif`, `tiers/talma_x3/PROPOSAL.md`,
`tiers/talma_x3/FREEZE_READINESS.md`, `tiers/talma_x3/frozen.clif`,
`tiers/talma_x2/PROPOSAL.md`, `tiers/talma_x2/FREEZE_READINESS.md`,
`tiers/talma_l1/PROPOSAL.md`, `tiers/talma_l1/FREEZE_READINESS.md`,
`tiers/talma_x1/PROPOSAL.md`, `tiers/talma_x1/FREEZE_READINESS.md`,
`arcs/compiler/ARC-AMENDMENT.md`, and `arcs/compiler/ARC-PROPOSAL.md`. The
gate is correctness-only with no wall-clock timing assertion. These records
are not phase-2 tool benchmarks and make no performance claim.

## h1 CI efficiency and policy hardening

h1 is a CI policy and workflow tier: it copies all nineteen `talma_d1`
source files and `tiers/talma_d1/frozen.clif` byte-identically into `tiers/talma_h1/`,
freezes `tiers/talma_h1/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`,
byte-identical to `tiers/talma_d1/frozen.clif`, `tiers/talma_x7/frozen.clif`,
`tiers/talma_x6/frozen.clif`, and `tiers/talma_x5/frozen.clif`), changes no compiler
source or seed, and adds the Cargo cache, pull-request-only concurrency
cancel, changed-file classifier, static docs policy checker, and H1a-H1e gate
arms. The tier gate is `bash tiers/talma_h1/check-step.sh`; the static docs check is
`bash tiers/talma_h1/check-docs.sh`. It adds no runtime benchmark row and makes no
performance claim. The tier records are `tiers/talma_h1/PROPOSAL.md` and
`tiers/talma_h1/FREEZE_READINESS.md`; retained records include
`tiers/talma_d1/PROPOSAL.md`, `tiers/talma_d1/FREEZE_READINESS.md`, and
`tiers/talma_d1/check-step.sh`. The gate is correctness-only with no wall-clock
timing assertion. These records are not phase-2 tool benchmarks and make no
performance claim.

## h2 repository hygiene, findings register, and root hygiene

The retained `talma_h2` tier is a repository hygiene, findings register, and
root hygiene tier: it copied all nineteen `talma_h1` compiler source files and
`tiers/talma_h1/frozen.clif` byte-identically into `tiers/talma_h2/`, froze
`tiers/talma_h2/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`,
byte-identical to `tiers/talma_h1/frozen.clif`, `tiers/talma_d1/frozen.clif`, and the
retained seeds), and changed no compiler source or seed. It added the tracked
findings register `docs/FINDINGS.md`, the findings validator
`tiers/talma_h2/test/findings_policy.py`, the root-hygiene checker
`tools/root_hygiene.py`, the compressed README front door, and the H2 gate
arms. It added no runtime benchmark row and made no performance claim; the
compiler benchmark baseline could not be recorded at `talma_h2` because that
tier changed no compiler pass, and the work landed in `talma_h3` at
`benchmarks/compiler/RESULTS.md`. The retained records are
`tiers/talma_h2/PROPOSAL.md` and `tiers/talma_h2/FREEZE_READINESS.md`;
retained records include `tiers/talma_h1/PROPOSAL.md`, `tiers/talma_h1/FREEZE_READINESS.md`,
`tiers/talma_h1/check-step.sh`, `tiers/talma_h1/frozen.clif`, `tiers/talma_d1/PROPOSAL.md`,
`tiers/talma_d1/FREEZE_READINESS.md`, and `tiers/talma_d1/check-step.sh`. The gate is
correctness-only with no wall-clock timing assertion. These records are not
phase-2 tool benchmarks and make no performance claim.

## h3 compiler-performance baseline

The retained `talma_h3` tier copies all nineteen `talma_h2` compiler source
files and `tiers/talma_h2/frozen.clif` byte-identically into `tiers/talma_h3/`,
freezes `tiers/talma_h3/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`,
byte-identical to `tiers/talma_h2/frozen.clif`), and changes no compiler source
or seed. It adds the compiler-performance baseline protocol
`benchmarks/compiler/run.sh`, `benchmarks/compiler/README.md`, the measured
`benchmarks/compiler/RESULTS.md`, the static policy checker
`current/test/compiler_benchmark_policy.py`, and the H3 gate arms. The current
correctness gate is `bash current/check-step.sh`; the static documentation,
findings, closure-policy, root-hygiene, and compiler-benchmark check is
`bash current/check-docs.sh`. The retained tier records are
`tiers/talma_h3/PROPOSAL.md` and `tiers/talma_h3/FREEZE_READINESS.md`;
retained records include `tiers/talma_h2/PROPOSAL.md`,
`tiers/talma_h2/FREEZE_READINESS.md`, `tiers/talma_h2/check-step.sh`, and
`tiers/talma_h2/frozen.clif`. It adds no runtime benchmark row and makes no
performance claim beyond the recorded compiler baseline; the gate is
correctness-only with no wall-clock timing assertion, and these records are not
phase-2 tool benchmarks.

## k1 closure arc intake and first leak closures

The current `talma_k1` tier rotates the baseline `talma_h3` tier into
`tiers/talma_h3/` (55 previous retained tiers at that freeze; the current tree retains 56 previous tiers including `tiers/talma_k1/`) and copies all
nineteen `tiers/talma_h3/` compiler source files and `tiers/talma_h3/frozen.clif`
byte-identically into `current/` (copy identity 20/20, seed delta 0, seed
1232448 bytes sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`). It opens
`arcs/closure/ARC-PROPOSAL.md`, extends `docs/FINDINGS.md` with source grammar
`closure:<n>` and row `F077` (`closure:1`, `rows=77`, `closure=1`, all 76 carried rows kept),
retires the non-shipped CHAMP collision prototype findings `F043`/`F046`/`F066`
with shipped fail-closed `exit 136` guard evidence and the recorded prototype
measurement `MFL 17 14 3`, and closes compiler-buffer findings `F049`/`F070` by
the recorded measured bound from `benchmarks/compiler/RESULTS.md` (peak RSS
151192 KiB, interposer malloc=3668348 free=55 live=3668293
requested_bytes=114703032 for 632428 source bytes across 19 files and 1232448
emitted CLIF bytes; `bufGrow` and `listGrow` geometric growth and
process-lifetime buffers released at exit). It adds
`current/test/closure_policy.py`, changes no compiler source or seed, and adds
no runtime benchmark row. The tier records are `current/PROPOSAL.md` and
`current/FREEZE_READINESS.md`; retained records include
`tiers/talma_h3/PROPOSAL.md`, `tiers/talma_h3/FREEZE_READINESS.md`,
`tiers/talma_h3/check-step.sh`, and `tiers/talma_h3/frozen.clif`. The gate is
correctness-only with no wall-clock timing assertion, no performance claim is
made beyond the recorded compiler baseline measurements, and these records are
not phase-2 tool benchmarks.

## k3 literal, tuple, and F3 defect closure

The retained `talma_k3` tier rotates `talma_k2` into retained
`tiers/talma_k2/` (57 previous retained tiers) and changed
`tiers/talma_k3/lib/cmp/base.talma` for exact `i64` min decimal formatting and
`tiers/talma_k3/lib/cmp/prelude.talma` for the implicit `malloc` extern on
compiler-synthesized tuple/data/closure allocation through the existing
name-only prelude dedup path. It resolved `F069`, `F077`, `F013`, and `F061`
with before-failing and after-passing reproducers
`tiers/talma_k3/test/{f069_i64min,f077_tuple_no_malloc,f013_data_no_malloc,f061_raw_ptr_field}.talma`,
interposer and Valgrind evidence with host skips named, and gate arms
`K3a`-`K3f`. It froze the child seed `tiers/talma_k3/frozen.clif` (1275431
bytes, sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`), kept
parent seed `tiers/talma_k2/frozen.clif` (1266105 bytes, sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`), and
recorded the parent-versus-child compiler benchmark delta in
`tiers/talma_k3/COMPILER_BENCHMARK.md`; every matched metric stayed within the
10% regression margin and no speedup is claimed. It added no runtime benchmark
row and makes no performance claim beyond the recorded compiler baseline
measurements; these records are not phase-2 tool benchmarks and assert no
timing pass/fail threshold. Retained `tiers/talma_k4/` keeps
`tiers/talma_k4/COMPILER_BENCHMARK.md` byte-identical to retained
`tiers/talma_k3/COMPILER_BENCHMARK.md`; current `talma_k5` records its
parent-versus-child delta in `current/COMPILER_BENCHMARK.md`. The retained `talma_k2` section below records
`F020`, `F027`, `F045`, and `F065` resolved with `MFL 5 1 4`, `MFL 1 0 1`, and
`MFL 17 1 16` parent evidence and child `MALLOC == FREE`, `LIVE == 0`,
`MALLOC > 0`; retained `tiers/talma_k1/` records the closure intake tier and the
`56 previous retained tiers` count at that freeze.

## k2 compiler RC and drop-placement closure

The retained `talma_k2` tier rotates `talma_k1` into retained `tiers/talma_k1/`
(56 previous retained tiers) and changes `tiers/talma_k2/lib/cmp/borrow.talma`,
`tiers/talma_k2/lib/cmp/rc.talma`, and `tiers/talma_k2/lib/cmp/reuse.talma` for
the compiler RC and drop-placement closure; the `reuse.talma` change is the
GATE-A raw-`ptr`-field exclusion that preserves the recorded Array/Buffer
non-fire contract.
tag-read borrow classification closes `F027`/`F065` (`MFL 5 1 4` and minimal
`MFL 1 0 1`), direct String-literal argument temporary release closes `F020`
(`tiers/talma_s3/test/u2_wrappers.talma`, `u4_decode.talma`, and
`tiers/talma_k2/test/f020_literal_temp.talma`), and self tail-call
owned-parameter move closes `F045` (`MFL 17 1 16`). It freezes the retained
child seed `tiers/talma_k2/frozen.clif` (1266105 bytes, sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`), keeps
parent seed `tiers/talma_k1/frozen.clif` (1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`), records
before-failing and after-passing interposer and Valgrind evidence with
fire-on-fault arms `K2a`-`K2f`, and records the parent-versus-child compiler
benchmark delta in `tiers/talma_k2/COMPILER_BENCHMARK.md`. It adds no runtime
benchmark row and makes no performance claim beyond the recorded compiler
baseline measurements.

## Compiler-performance baseline

The committed baseline record `benchmarks/compiler/RESULTS.md` stays unchanged
and is verified against retained `tiers/talma_k1/` baseline seed and source
files (the `talma_k1` tier had parent-versus-child delta 0 (derived) by
byte-identical copy identity 20/20 and seed delta 0 against `tiers/talma_h3/`).
The retained `talma_k2` tier records the nonzero parent-versus-child delta in
`tiers/talma_k2/COMPILER_BENCHMARK.md` using `--parent-seed
tiers/talma_k1/frozen.clif`; no matched metric increases above the 10%
regression margin, the single M=500 negative delta is a parent variance
outlier already present in the committed baseline (`benchmarks/compiler/RESULTS.md`
single M=500 variance) and is not claimed as a compiler speedup, and the
record asserts no timing pass/fail threshold. The retained `talma_k3` tier
records its parent-versus-child delta in
`tiers/talma_k3/COMPILER_BENCHMARK.md` using `--parent-seed
tiers/talma_k2/frozen.clif`; every matched metric stays within the 10%
regression margin, no speedup is claimed for small negative rows within run
variance, and the record asserts no timing pass/fail threshold. The current
`talma_k4` tier makes no compiler source or seed change and places its
byte-identical copy at `current/COMPILER_BENCHMARK.md`.

Source: `benchmarks/compiler/RESULTS.md` (N=9 best-of-9 with one warm-up,
empty-process floor 0.001799 s, host `hakim-linux`, kernel
`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores,
seed `current/frozen.clif` 1232448 bytes sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`, source
sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`,
4 GB vmem and 60 s per-process caps). Parent and child runs must use the same
host and session; the pre-stated regression margin is 10%. These rows make no
performance claim beyond the recorded measurements and assert no timing
pass/fail threshold.

| metric | value |
|---|---:|
| self-compile median wall time (s) | 0.665344 |
| self-compile peak RSS (KiB) | 151192 |
| self-compile malloc count | 3668348 |
| self-compile free count | 55 |
| self-compile live count | 3668293 |
| self-compile requested bytes | 114703032 |
| single M=250 median (s) | 0.016103 |
| single M=500 median (s) | 0.064434 |
| single M=1000 median (s) | 0.114498 |
| modules K=10 per=25 median (s) | 0.016136 |
| modules K=20 per=25 median (s) | 0.032238 |
| modules K=40 per=25 median (s) | 0.114507 |

Protocol and limits: `benchmarks/compiler/README.md`; measurement rules:
`docs/PERFORMANCE_DISCIPLINE.md`.

## Common conditions

The strings arc records (`benchmarks/strings/RESULTS.md`,
`tiers/talma_s1/RESULTS.md`, `tiers/talma_s2/RESULTS.md`, `tiers/talma_s3/RESULTS.md`,
`tiers/talma_s4/RESULTS.md`) report
the same machine and toolchain: AMD Ryzen 9 9950X3D 16-Core Processor, 32
cores, Linux 7.3.8-378.current, Solus 4.9 Serenity, gcc 15.2.1 20260604,
rustc 1.93.0, valgrind-3.25.0 where used, and perf 7.3.8 where used. Each
script checks for no process above 5% CPU at start, times best-of-9 with
`python3 time.perf_counter` around one exec, checks output equality with
`cmp` before timing, applies a 32 GB vmem (`RLIMIT_AS`) and 60 s per-process
cap to runs, and applies a 4 GB vmem cap to compiles. Ratios use medians.
Each file records its empty-process instrument floor and its instrument
limits. The legacy record `tiers/talma_tier23/BENCHMARK_MATRIX.md` (tier23,
2026-06-10) reports best-of-9 on one quiet machine, Talma release
(`rcDebug=0`, `unrollDepth=1`), C at `-O0` and `-O2`, Rust at `-O`, and
benchmark runs under a 32 GB vmem cap. Full conditions are in each source
file.

## Legacy five-workload matrix

Source: `tiers/talma_tier23/BENCHMARK_MATRIX.md` (tier23, 2026-06-10, committed
2026-06-10). This is the latest committed record for these five workloads;
the strings tiers did not re-run them. `BASELINE.md` is an earlier
pre-polymorphism snapshot and differs on some rows, for example the large
live set ratio (2.0x vs 2.3x C-O0); the numbers here come from the tier23
record.

| workload | Talma | C-O0 | C-O2 | Rust-O | T/C-O0 | T/C-O2 | T/Rust |
|---|--:|--:|--:|--:|--:|--:|--:|
| W1 churn (reuse) | 3.12s | 2.17s | 1.89s | 2.36s | 1.4× | 1.7× | 1.3× |
| W2 fib (recursion) | 0.063s | 0.109s | 0.027s | 0.062s | 0.6× | 2.3× | 1.0× |
| W3 loop (tail-recursive) | 0.356s | 0.529s | 0.358s | 0.356s | 0.7× | 1.0× | 1.0× |
| W4 build+fold (no reuse) | 2.28s | 1.03s | 0.91s | 1.03s | 2.2× | 2.5× | 2.2× |
| W5 deep (live-set 1M) | 0.023s | 0.010s | 0.011s | 0.011s | 2.3× | 2.2× | 2.2× |

The source notes W3 C-O2 and Rust use run-the-loop forms (`volatile`/
`black_box`) so the loop is not eliminated. Its memory statement is W5 peak
32 MB = 32 B × 1M cells in the byte-exact the reference project layout at scale, and its
summary records memory as won across the arc: flat, no-GC, C-class, and
about 1000× under Java/Scala (qualitative). The matrix summary prose calls
churn faster than Rust, while its table records Talma 3.12s and Rust 2.36s
(T/Rust 1.3×); `BENCHMARKS.md` uses the table values. The matrix file is
outside this PR's scope and the prose-and-table conflict is recorded as a
tracked finding.

## Strings arc headline results

Rows use the largest measured size per workload. Smaller sizes, controls,
scaling tables, and instrument limits stay in the tier files. Size units are
recorded in each tier file (`utf8_ops` input bytes, `json_escape_ops` escape
counts).

| record (date) | workload | size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| `benchmarks/strings/RESULTS.md` (2026-12-18, P1b seed) | wc_bytes | 100000000 | 0.164344 | 0.214272 | 0.064260 | 0.064242 | 0.77x | 2.56x | 2.56x |
| `benchmarks/strings/RESULTS.md` (2026-12-18, P1b seed) | build_fmt | 20000000 | 0.865435 | 0.965655 | 0.665102 | 0.615104 | 0.90x | 1.30x | 1.41x |
| `tiers/talma_s1/RESULTS.md` (2026-12-19) | str_ops | 2000000 | 0.114429 | 0.064451 | 0.064412 | 0.032342 | 1.78x | 1.78x | 3.54x |
| `tiers/talma_s1/RESULTS.md` (2026-12-19) | wc_str | 100000000 | 0.315045 | 0.214788 | 0.064654 | 0.064638 | 1.47x | 4.87x | 4.87x |
| `tiers/talma_s2/RESULTS.md` (2026-12-19) | view_ops | 20000000 | 0.064193 | 0.063951 | 0.031990 | 0.032033 | 1.00x | 2.01x | 2.00x |
| `tiers/talma_s3/RESULTS.md` (2026-12-19) | utf8_ops | 20000000 | 0.064218 | 0.064124 | 0.032077 | 0.032092 | 1.00x | 2.00x | 2.00x |
| `tiers/talma_s3/RESULTS.md` (2026-12-19) | json_escape_ops | 20000000 | 0.264468 | 0.364616 | 0.114318 | 0.164337 | 0.73x | 2.31x | 1.61x |
| `tiers/talma_s4/RESULTS.md` (2026-12-19) | format_ops | 20000000 | 2.667599 | 2.367450 | 1.716490 | 1.015554 | 1.13x | 1.55x | 2.63x |
| `tiers/talma_s4/RESULTS.md` (2026-12-19) | build_fmt_s4 | 20000000 | 1.165459 | 0.965514 | 0.664894 | 0.614839 | 1.21x | 1.75x | 1.90x |

Memory, peak-RSS, and allocation headlines stated by the sources:

- `tiers/talma_s2/RESULTS.md`: view construction adds 80 requested bytes (two
  40-byte view cells) independent of n; the 20000000 peak RSS is 40420 KiB
  for Talma against 40676, 40904, and 41232 KiB for C-O0, C-O2, and Rust.
- `tiers/talma_s3/RESULTS.md`: the 20000000 peak RSS is 40356 KiB for `utf8_ops`
  (C-O0 40416, C-O2 40420, Rust 41164) and 118620 KiB for `json_escape_ops`
  (C-O0 119192, C-O2 118940, Rust 119508); the interposer at 200000 records
  `3 3 0 400088` for `utf8_ops` and `3 3 0 1200068` for `json_escape_ops`.
- `tiers/talma_s1/RESULTS.md`: A7 records 1.00 malloc and 26.50 requested bytes per
  string for shape (b) against 2.00 mallocs and 34.50 bytes for shape (a);
  the 100000000 `wc_str` peak RSS is 196692 KiB for Talma against 99420 KiB
  for C-O0 and C-O2 and 99888 KiB for Rust.
- `benchmarks/strings/RESULTS.md`: records no peak RSS or interposer
  measurement.
- `tiers/talma_s4/RESULTS.md`: `format_ops_raw` is a pattern-specific raw control,
  not a peer-ratio row. At 200000, 2000000, and 20000000 records it matches
  `format_ops` output and records instruction deltas of 345000771,
  3450000921, and 34500002556 (1725.004, 1725.000, and 1725.000 per record);
  at 20000000 records the wall medians are 1.766530 s raw against 2.667591 s
  format_ops (raw/helper 0.66x). The 20000000 peak RSS is 1155848 KiB for
  `format_ops` (C-O0 1156104, C-O2 1156340, Rust 1156596) and 496572 KiB for
  `build_fmt_s4` (C-O0 496288, C-O2 496292, Rust 496780). Interposer at
  200000 records: `format_ops` and `format_ops_raw` 2 2 0 14400128,
  `build_fmt_s4` 2 2 0 9600128, `w8_format_pure` 0 0 0 0, `w8_conv` 1 1 0 26,
  `w4_bjq` 1 1 0 48. Valgrind reports 0 errors on 7 fixtures.

## Reading by track

- Legacy five-workload (`tiers/talma_tier23/BENCHMARK_MATRIX.md`, 2026-06-10):
  Talma beats unoptimized C on fib (0.6×) and the scalar loop (0.7×), ties
  Rust on fib and the scalar loop (1.0×), is 1.3× Rust on churn (3.12s vs
  2.36s; Talma is 1.3× the Rust time), and is 2.2×-2.3× C-O0 on the two
  allocation-without-reuse workloads.
- Pre-feature baseline (`benchmarks/strings/RESULTS.md`, 2026-12-18):
  the raw-buffer P1b fixtures are below C-O0 at the largest sizes (0.77×
  `wc_bytes`, 0.90× `build_fmt`) and slower than C-O2 and Rust on both.
- Strings s1 (`tiers/talma_s1/RESULTS.md`, 2026-12-19): at the largest sizes
  `str_ops` is 1.78× C-O0 and 3.54× Rust, and `wc_str` is 1.47× C-O0 and
  4.87× Rust; A6 measures a constant 18.797-18.821 retired instructions per
  byte checked-accessor delta.
- Views s2 (`tiers/talma_s2/RESULTS.md`, 2026-12-19): `view_ops` at 20000000 is
  1.00× C-O0, 2.01× C-O2, and 2.00× Rust, with a fixed 80-byte view addition
  independent of length.
- UTF-8/JSON s3 (`tiers/talma_s3/RESULTS.md`, 2026-12-19): at 20000000 `utf8_ops`
  is 1.00× C-O0 and 2.00× C-O2/Rust; `json_escape_ops` is 0.73× C-O0, 2.31×
  C-O2, and 1.61× Rust.
- Formatting s4 (`tiers/talma_s4/RESULTS.md`, 2026-12-19): at 20000000 records
  `format_ops` is 1.13× C-O0, 1.55× C-O2, and 2.63× Rust; `build_fmt_s4` is
  1.21× C-O0, 1.75× C-O2, and 1.90× Rust. The raw control adds a constant
  1725.000 instructions/record delta with a 0.66× raw/helper wall ratio at
  20000000 records.

## Caveats

- Each record is single-machine, single-session, best-of-9.
- Timing includes process start; the smallest rows can be floor-influenced.
  The recorded empty-process instrument floors are 0.001589 s baseline,
  0.001848 s s1, 0.001592 s s2, 0.001585 s s3, and 0.001591 s s4.
- Ratios use medians and are copied from the committed tables (two-decimal
  rounding for the strings records; one-decimal rounding in the legacy
  matrix). Recomputing the legacy matrix from its three-decimal displayed
  times reproduces every ratio cell except W5 T/C-O2 and T/Rust (committed
  2.2×, displayed-times quotient 2.1×).
- C and Rust peers are idiomatic; flags are C `-O0` and `-O2`, Rust `-O`, as
  recorded in each file.
- Peak RSS, interposer, perf, and Valgrind runs are separate passes from
  timing; Valgrind cannot see RC imbalance.
- The s4 increment measured only the s4 workloads; the legacy matrix and
  prior strings records were not re-run.

## Full records

- `benchmarks/strings/RESULTS.md`
- `tiers/talma_s1/RESULTS.md`
- `tiers/talma_s2/RESULTS.md`
- `tiers/talma_s3/RESULTS.md`
- `tiers/talma_s4/RESULTS.md`
- `tiers/talma_tier23/BENCHMARK_MATRIX.md`
- `docs/PERFORMANCE_DISCIPLINE.md`

This file and `README.md` are updated whenever a merged tier changes the
current gate, build/run commands, or headline numbers.

`F079` (`closure:3`, kind `leak`, owner compiler/RC ownership tier) was tracked open in `talma_k6` and resolved in `talma_k16`. It records the measured 40-byte leak on `tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma` (`MFL 3 2 1`, Valgrind `definitely lost: 40 bytes in 1 blocks`); its closure requires after-passing `MALLOC == FREE`, `LIVE == 0`, Valgrind clean, `MFL 3 3 0`, and a fire-on-fault arm. Closure evidence is in `current/FREEZE_READINESS.md`, `current/BOTTLENECK_RESULTS.md`, and `docs/FINDINGS.md`. The register carries `rows=79` and `closure=3`.

## talma_k16 tier

The previous retained `talma_k16` tier is the bounded compiler RC ownership closure for unbound owned drop-tracked argument temporaries passed to borrow-classified parameters, resolving `F079` (`closure:3`) and preserving the `AGPL-3.0-only` license statement: it rotates `talma_k14` into retained `tiers/talma_k14/` (54 files, copy identity 54/54; 69 previous retained tiers in the current map), keeps 56 files in `current/`, changes only `current/lib/cmp/rc.talma` (sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`) and `current/lib/cmp/borrow.talma` (sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k14/`, adds `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, regenerates `current/frozen.clif` to 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` from parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), records fixed-point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K16a`, `K16b`, `K16c`, and `K16d`. `F079` is resolved in `talma_k16` by the `compiler/RC ownership tier`: before-failing `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1 blocks`, after-passing `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output, and fire-on-fault `K16b`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) remain recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k14` and earlier records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

## talma_k14 tier

The previous retained `talma_k14` tier was the bounded compiler branchless select lowering for pure scalar value-position conditionals on `main` baseline `f25418a9b84b75246e45baef16e42c952beddbc8` (PR #15 `Add AGPL-3.0-only license and project intent statement`), preserving the `AGPL-3.0-only` license statement and keeping the compiler source, seed, probe bytes, and measurements unchanged from `7bd8885e94fa6da219506120473cdc637c6648e9`: it rotates `talma_k13` into retained `tiers/talma_k13/` (52 files, copy identity 52/52; 68 previous retained tiers in the current map), keeps 54 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and `current/lib/cmp/bytes.talma` (sha256 `468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k14_select_probe.talma` and `current/test/license_policy.py` (sha256 `2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`), regenerates `current/frozen.clif` to 1338739 bytes with sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` from parent seed `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K14a`, `K14b`, `K14c`, and `K14d`, with `K14d` including the enforced `AGPL-3.0-only` license policy checker emitting `LICENSE POLICY OK`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k13`, `talma_k12`, and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

The previous retained `talma_k13` tier was the bounded compiler masked byte-load peephole: it rotated `talma_k12` into retained `tiers/talma_k12/` (51 files, copy identity 51/51; 67 previous retained tiers in the current map), keeps 52 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and `current/lib/cmp/bytes.talma` (sha256 `6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k13_byte_mask_probe.talma`, regenerates `current/frozen.clif` to 1327650 bytes with sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a` from parent seed `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K13a`, `K13b`, `K13c`, and `K13d`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k12` and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

## talma_k12 tier (previous retained)

The previous retained `talma_k12` tier was the bounded single-use pure-argument extension of post-RC leaf-call inlining: it rotated `talma_k11` into retained `tiers/talma_k11/` (50 files, copy identity 50/50; 66 previous retained tiers at its freeze), kept 51 files in `current/`, changed only `current/lib/cmp/unroll.talma` (sha256 `ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5`), kept `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`, added `current/test/k12_inline_probe.talma`, regenerated `current/frozen.clif` to 1324308 bytes with sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3` from parent seed `tiers/talma_k11/frozen.clif` (1312916 bytes, sha256 `17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`), recorded fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and added gate arms `K12a`, `K12b`, `K12c`, and `K12d`. Corrected-instrument outcomes (`T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W1`, `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md`; pre-correction measurements are historical; no timing threshold is asserted and no CI timing assertion is added.

## talma_k11 tier (previous retained)

The previous retained `talma_k11` tier was the bounded compiler post-RC leaf-call inlining tier: it rotates `talma_k10` into retained `tiers/talma_k10/` (49 files, copy identity 49/49, 49 pinned sha256 rows; 65 previous retained tiers in the current map), keeps 50 files in `current/`, changes only `current/src/compiler.talma` (sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`) and `current/lib/cmp/unroll.talma` (sha256 `6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9`) to add post-RC leaf-call inlining, adds `current/test/k11_inline_probe.talma`, regenerates `current/frozen.clif` to 1312916 bytes with sha256 `17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`, and adds gate arms `K11a`, `K11b`, `K11c`, and `K11d`. Target outcomes: `T-W1`, `T-W2`, `T-D1`, `T-D2`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-W4`, `T-W5`, `T-D3`, `T-C3`, and `T-C4` not met with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md`; no timing threshold is asserted and no CI timing assertion is added.

## talma_k10 tier (previous retained)

The previous retained tier `talma_k10` was the bounded stdlib direct-load/store path/dir/stat tier: it rotates `talma_k9` into retained `tiers/talma_k9/` (48 files, copy identity 48/48, 48 pinned sha256 rows; 64 previous retained tiers in the map at its freeze) and kept 49 files in its frozen tree with compiler source and seed byte-identical to `tiers/talma_k9/` (copy identity 20/20, seed delta 0; seed 1281727 bytes, sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`). It changed only `stdlib/lib/std/dir.talma` sha256 `c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0`, `stdlib/lib/std/path.talma` sha256 `2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e`, and `stdlib/lib/std/stat.talma` sha256 `aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd` by replacing per-byte helper calls in copy and NUL-scan loops with direct `(loadI8 (iadd ...))`/`storeI8` expressions, added `current/test/k10_dir_walk_probe.talma`, updated `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_MILESTONE.md` and added gate arms `K10a`, `K10b`, `K10c`, and `K10d`. Target outcomes: `T-W2`, `T-D1`, and `T-D2` met; `T-D3` not met with gap, owner, trigger, and falsifier recorded in `docs/PERFORMANCE_PROGRESS.md`. No timing threshold is asserted and no CI timing assertion is added.

The `talma_k22` tier is the compiler invalid-read triage and guard-fix tier. It rotates `talma_k21` into retained `tiers/talma_k21/` (73 files, copy identity 73/73, 73 pinned sha256 rows; the repository holds 75 retained tiers), keeps 76 files in `current/`, changes 3 changed modules `current/lib/cmp/borrow.talma` (sha256 `79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c`), `current/lib/cmp/rc.talma` (sha256 `7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d`), and `current/lib/cmp/reuse.talma` (sha256 `4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56`) among 19 compiler source files (18 `current/lib/cmp/*.talma` modules including `base.talma`), leaves 15 unchanged cmp modules and `current/src/compiler.talma` unchanged from `tiers/talma_k21/`, and adds `current/INVALID_READ_TRIAGE.md`, `current/test/k22_valgrind_triage.py`, and `current/test/k22_valgrind_policy.py` (emitting `K22 INVALID READ POLICY OK`; the triage runner emits `K22 VALGRIND TRIAGE OK`). `current/frozen.clif` is 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`; the immediate-parent fixed point from `tiers/talma_k21/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and the inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. Before-failing parent k21 reports 30772 errors from 52 contexts on k21 source and 30811 errors from 52 contexts on k22 source, and 63 errors from 5 contexts on the fixed-input driver; child k22 reports `0 errors from 0 contexts` on both sources and the fixed-input driver, and the seven compiled probes are clean under `--leak-check=full`. Output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21 text and k22 reproducer pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure=3` remain, and no target is marked met.

The `talma_k23` tier is the live-heap classification and root-drop readiness tier. It rotates `talma_k22` into retained `tiers/talma_k22/` (76 files, copy identity 76/76, 76 pinned sha256 rows; the repository holds 76 retained tiers), keeps 78 files in `current/`, leaves 0 changed compiler-source files versus `tiers/talma_k22/` (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`), unchanged seed `current/frozen.clif` 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`, source sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), and adds `current/LIVE_HEAP_CLASSIFICATION.md` and `current/test/k23_heap_classification.py` emitting `K23 HEAP CLASSIFICATION OK` or `K23 HEAP CLASSIFICATION FAIL`. The immediate-parent fixed point from `tiers/talma_k22/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and the inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. Fresh heap attribution records `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384` with 69 size classes and 168 caller symbols, `unknown_blocks=0 unknown_bytes=0`, `t_c3_required_frees=2468148`, and `t_c4_infeasible=ok`; `current/LIVE_HEAP_CLASSIFICATION.md` classifies 377239 ADT blocks / 14857960 ADT bytes and 2091909 non-constructor blocks / 66658424 non-constructor bytes across 12 families and makes no source, seed, or release change. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21/k22 text plus k23 classification pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `OUTCOME T-C3=not met` remains, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K23a`, `K23b`, `K23c`, and `K23d` cover the increment.

The `talma_k24` tier is the `vt_tables` raw-record release and candidate 2 slice 2 deferral tier. It rotates `talma_k23` into retained `tiers/talma_k23/` (78 files, copy identity 78/78, 78 pinned sha256 rows; the repository holds 77 retained tiers), keeps 80 files in `current/`, changes 2 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)): `current/lib/cmp/types.talma` (sha256 `1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16`) and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`), leaves 17 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k23/`, and adds `current/test/k24_release.py` (emitting `K24 RELEASE OK`) and `current/test/k24_release_policy.py` (emitting `K24 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1358090 bytes sha256 `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`; immediate-parent fixed point from `tiers/talma_k23/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1356692 bytes sha256 `a817571dc7029dbf1020e0d3d21680c7f650cb6a0243a8cba1b56162ff91b7ee`. The `vt_tables` release reduces `D$$cmp_2ftypes$$vEntry` from 55 blocks / 3080 bytes to 0 blocks / 0 bytes; parent self-compile heap attribution is `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384`, child is `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864 freed_requested_bytes=7692632 live_requested_bytes=81596232`, and isolated release is 55 blocks / 3080 bytes with cross-pairs x1 2478444/9351/2469093 and x2 2480936/9299/2471637. Fault compilers for removed free, double free, and free before emit fail as expected; child Valgrind `--leak-check=no` reports `0 errors from 0 contexts`, the k14 probe parent pin retains `21 errors from 5 contexts`, and the k22 reverted-fix comparison retains `30811 errors from 52 contexts`. Candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) is explicitly deferred with rationale, owner long-lived compiler ownership, cleanup, and memory safety objective, trigger a bounded charter that introduces compiler-side transient-builder escape analysis or an explicit raw owner-handle contract, and remaining-debt note that non-escaping transient builders remain unreleased and candidate 2 is not closed; candidate 3 root-drop implementation has not started. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k24 self-compile median 0.189606 s to 0.172033 s (`-9.27%`), `self-compile free` 55 to 9354 (`+16907.27%`) under the single `self-compile free` exemption, and no non-free metric above 10%. Fixed-input output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) with `OUTCOME T-C3=not met`. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21/k22/k23/k24 text and deferral pointer, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure=3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K24a`, `K24b`, `K24c`, and `K24d` cover the increment.

The `talma_k25` tier is the borrow-signature table pass-lifetime release tier. It rotates `talma_k24` into retained `tiers/talma_k24/` (80 files, copy identity 80/80, 80 pinned sha256 rows; the repository holds 78 retained tiers), keeps 82 files in `current/`, changes 2 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)): `current/lib/cmp/borrow.talma` (sha256 `819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a`) adds the raw `free` extern, exports `freeBorrowSigs`, adds `freeBorrowSigs`/`freeBorrowSigsGo` that free each entry's nonzero mask pointer and then the entry tuple cell, and frees the `arr` sort pointer array inside `sortBorrowSigs` after `sigArrToList` returns, and `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) calls `freeBorrowSigs borrows` once in `captureRewriteDefns` after `crwDefns` returns `newDefns` and before returning the program; leaves 16 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma` byte-identical to `tiers/talma_k24/`, and adds `current/test/k25_release.py` (emitting `K25 RELEASE OK`) and `current/test/k25_release_policy.py` (emitting `K25 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359508 bytes sha256 `a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90`; immediate-parent fixed point from `tiers/talma_k24/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358110 bytes sha256 `23dcf2ed27a6fbc4694690b6b6fe2f4a605cdd8284df1366add0dfc6c5befd85`. The release reduces `borrow_reuse_tables` to 0 blocks / 0 bytes: parent k24 self-compile heap totals are `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864 freed_requested_bytes=7692632 live_requested_bytes=81596232` with rows `borrowSigEntry` 1221/39072, `buildBorrowSigsZero` 1131/30184, and `sortBorrowSigs` 1/9768; child k25 self-compile heap totals are `malloc=2484236 free=11714 live=2472522 requested_bytes=89395592 freed_requested_bytes=7771896 live_requested_bytes=81623696` with all three caller rows 0 blocks / 0 bytes; isolated parent-source release is 2353/79024 and current-source release is 2357/79136. Cross-pairs are x1 `malloc=2480936 free=11707 live=2469229 requested_bytes=89288864 freed_requested_bytes=7771656 live_requested_bytes=81517208` with zero borrow rows and x2 `malloc=2484236 free=9357 live=2474879 requested_bytes=89395592 freed_requested_bytes=7692760 live_requested_bytes=81702832` with rows `borrowSigEntry` 1223/39136, `buildBorrowSigsZero` 1133/30216, and `sortBorrowSigs` 1/9784. The isolated good-versus-fault moved-release delta is 2356/69352 (entry tuples and masks) and the removed sort-array free delta is 1/9784, summing to 2357/79136. Fixed-input multi-compile releases 48 blocks / 1432 bytes per cycle (29 entries / 928 bytes, 18 masks / 272 bytes, 1 sort array / 232 bytes; 21 source probe definitions plus 8 injected prelude definitions); the removed-release fault delta is 47 / 1200 and the removed-sort-array fault delta is 1 / 232. Fault compilers for removed release, removed sort-array free, double free, and free before last read fail as expected; the free-before-read Valgrind pin is 281822 errors from 100 contexts. Child k25 self-compile and child fixed-input Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs inside `captureRewriteDefns` before the existing `talma_mc_cycle` mark so the pre-cleanup snapshot observes it, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k25 self-compile median 0.196529 s to 0.179630 s (`-8.60%`), `self-compile free` 55 to 11714 (`+21198.18%`) under the single `self-compile free` exemption, and no non-free metric above 10%. The open `raw_buf_list` debt remains: the two `listNew` list backings contain stale element pointers after the entry tuples are freed, no code reads them, owner is the `raw_buf_list` process-lifetime owner contract, and trigger is a later raw-buffer/list owner tier. Candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note recorded in `current/OWNERSHIP_RELEASE.md`; candidate 2 is not closed and candidate 3 root-drop implementation has not started. Fixed-input output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) with `OUTCOME T-C3=not met`; `F049` and `F070` remain `carried` with historical k1 and k18 through k25 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K25a`, `K25b`, `K25c`, and `K25d` cover the increment.


The `talma_k26` tier is the borrow-signature list backing and state release tier. It rotates `talma_k25` into retained `tiers/talma_k25/` (82 files, copy identity 82/82, 82 pinned sha256 rows; the repository holds 79 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `borrow.talma`, and `current/src/compiler.talma`): `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`) frees the original borrow-signature list backing block and state cell in `sortBorrowSigs` after `sigArrToList` returns and the returned list backing block and state cell in `freeBorrowSigs` after the entry and mask walk; `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k25/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k26_release.py` (emitting `K26 RELEASE OK`) and `current/test/k26_release_policy.py` (emitting `K26 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359822 bytes sha256 `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`; immediate-parent fixed point from `tiers/talma_k25/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358424 bytes sha256 `fbfbd1d699c7b954f92f3dce0718dafdfc300201eb0f5a878568e689238db861`. Parent k25 self-compile heap totals are `malloc=2484236 free=11714 live=2472522 requested_bytes=89395592 freed_requested_bytes=7771896 live_requested_bytes=81623696` with rows `listNew` 193455/5749512 and `listGrow` 7365/2074176; child k26 self-compile heap totals are `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544 freed_requested_bytes=7798112 live_requested_bytes=81628432` with rows `listNew` 193544/5742432 and `listGrow` 7364/2057792. Cross-pairs are x1 `malloc=2484236 free=11718 live=2472518 requested_bytes=89395592 freed_requested_bytes=7798112 live_requested_bytes=81597480` with rows 193452/5739680 and 7364/2057792 and x2 `malloc=2485215 free=11714 live=2473501 requested_bytes=89426544 freed_requested_bytes=7771896 live_requested_bytes=81654648` with rows 193547/5752264 and 7365/2074176. The isolated parent-source release and current-source release are both 4/26216; the three isolated good-versus-fault deltas are 4/26216 removed all, 2/16408 removed original, and 2/9808 removed returned; the two borrow-signature list backings and state cells no longer carry stale element pointers, and all three borrow caller rows remain at 0 blocks / 0 bytes. Fixed-input multi-compile releases 4 blocks / 536 bytes per cycle (listGrow 1/256, listNew 3/280 for 29 entries) with fault deltas 4/536 removed all, 2/280 removed original, and 2/256 removed returned, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`, and `OUTCOME T-C3=not met`. Fault compilers for removed all list frees, removed original free, removed returned free, double free, and free before last read fail as expected; the free-before-read Valgrind pin is 2446 errors from 3 contexts, the double-free fault reports 1/1, child k26 self-compile and child fixed-input Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs inside `captureRewriteDefns` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The remaining `raw_buf_list` debt stays open with owner the `raw_buf_list` process-lifetime owner contract and trigger a later raw-buffer/list owner tier. Candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k26 self-compile median 0.193663 s to 0.177332 s (`-8.43%`), peak RSS 118652 KiB to 113676 KiB, malloc 2496024 to 2485215, `self-compile free` 55 to 11718 (`+21205.45%`) under the single `self-compile free` exemption, live 2495969 to 2473497, and requested bytes 89471344 to 89426544, with no non-free metric above 10%; no compiler pass or translation rule changed. `F049` and `F070` remain `carried` with historical k1 and k18 through k26 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K26a`, `K26b`, `K26c`, and `K26d` cover the increment.

The `talma_k27` tier is the `readAll` result-tuple release tier. It rotates `talma_k26` into retained `tiers/talma_k26/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 80 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7`) frees the caller-owned raw 2-tuple result cell returned by `readAll` at `mlTryReadZ` and the stdin branch of `mlLoadProgram` after copying its scalar fields, and documents the caller-owns-return contract at both sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k26/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k27_release.py` (emitting `K27 RELEASE OK`) and `current/test/k27_release_policy.py` (emitting `K27 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359982 bytes sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`; immediate-parent fixed point from `tiers/talma_k26/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358584 bytes sha256 `f64b5b742e90f93144fa2711b21f0d31ab41414d42b0ff7fecbbfa30704bab5e`. Parent k26 self-compile heap totals are `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544 freed_requested_bytes=7798112 live_requested_bytes=81628432` with row `readAllGo` 19/304; child k27 self-compile heap totals are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584 freed_requested_bytes=7798448 live_requested_bytes=81672136` with `readAllGo` row 0/0. Cross-pairs are x1 `malloc=2485215 free=11737 live=2473478 requested_bytes=89426544 freed_requested_bytes=7798416 live_requested_bytes=81628128` with row 0/0 and x2 `malloc=2486446 free=11719 live=2474727 requested_bytes=89470584 freed_requested_bytes=7798144 live_requested_bytes=81672440` with row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304), and the isolated good-versus-fault deltas are 19/304 removed all, 19/304 removed file, and 0/0 removed stdin; the k26 `source_output_released` row `D$$cmp_2fbase$$readAllGo` 19/304 moves to 0 blocks / 0 bytes and family `source_output_released` moves to 0 blocks / 0 bytes. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault deltas 1/16 removed all, 1/16 removed file, and 0/0 removed stdin, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`. The stdin arm uses the good child compiler with `current/test/k14_select_probe.talma` on stdin and records stdin output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) with good-versus-fault output equality; the stdin `readAllGo` row is 0/0 for good, 1/16 for removed stdin, 1/16 for removed all, and 0/0 for removed file, with good-minus-fault delta 1/16 for removed stdin. Fault compilers for removed all frees, removed file-site free, removed stdin-site free, double free, and free before last read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/4, child k27 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the file-site release is exercised by the fixed input and the stdin site is covered by a separate stdin arm; no post-cleanup snapshot is added and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The benchmark host-row follow-up is fixed in k27: `benchmarks/compiler/run.sh` measures `/proc/loadavg` and `/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq` with `/proc/cpuinfo` `cpu MHz` fallback and emits both rows in the run that writes the record, with no manual post-edit; `current/COMPILER_BENCHMARK.md` was regenerated by the runner and the four host-row fault arms are covered by K27d; no finding row change is made. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k27 self-compile median 0.189790 s to 0.171655 s (`-9.56%`), peak RSS 119764 KiB to 114972 KiB, malloc 2497257 to 2486446, `self-compile free` 55 to 11738 (`+21241.82%`) under the single `self-compile free` exemption, live 2497202 to 2474708, and requested bytes 89515384 to 89470584, with no non-free metric above 10%; no compiler pass or translation rule changed. Remaining open debt: `transmutes` list and `ctNameCell` tuples, `loader_records` including `mlTryReadZ` 3-tuples and loader module/context records, the rest of `raw_buf_list`, the `vt` list, `raw_tuple_scratch`, `other_raw`, residual source buffer and other tuples, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. `F049` and `F070` remain `carried` with historical k1 and k18 through k27 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K27a`, `K27b`, `K27c`, and `K27d` cover the increment.

The `talma_k28` tier is the `mlTryReadZ` result-tuple release tier. It rotates `talma_k27` into retained `tiers/talma_k27/` (86 files, copy identity 86/86, 86 pinned sha256 rows; the repository holds 81 retained tiers), keeps 88 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`) frees the caller-owned raw 3-tuple `(found, len, src)` returned by `mlTryReadZ` at both consumer paths, freeing failed candidate tuples in `mlSearchRoots` before recursing and the successful or final tuple in `mlLoadModule` after copying `len` and `src` and before later use, with comments documenting the caller-owns-return contract at the definition and both consumer sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k27/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k28_release.py` (emitting `K28 RELEASE OK`) and `current/test/k28_release_policy.py` (emitting `K28 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1360245 bytes sha256 `fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`; immediate-parent fixed point from `tiers/talma_k27/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358847 bytes sha256 `b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5`. Parent k27 self-compile heap totals are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584 freed_requested_bytes=7798448 live_requested_bytes=81672136` with row `mlTryReadZ` 37/888 and `mlLoadProgram` 1/32; child k28 self-compile heap totals are `malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216` with `mlTryReadZ` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2486446 free=11775 live=2474671 requested_bytes=89470584 freed_requested_bytes=7799336 live_requested_bytes=81671248` with row 0/0 and x2 `malloc=2488148 free=11740 live=2476408 requested_bytes=89532712 freed_requested_bytes=7798608 live_requested_bytes=81734104` with row 37/888. The isolated parent-source release and current-source release are both 37 blocks / 888 bytes (compact 37/888); isolated good-versus-fault deltas are 37/888 removed all, 19/456 removed success-path, and 18/432 removed failed-path; the k27 `loader_records` row `D$$cmp_2floader$$mlTryReadZ` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuple remains 1/32 open debt. Fixed-input multi-compile releases 1 block / 24 bytes per cycle (compact 1/24) with fault deltas 1/24 removed all, 1/24 removed success-path, and 0/0 removed failed-path, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`. The stdin control uses the good child compiler with `current/test/k14_select_probe.talma` on stdin and records stdin output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) with good-versus-fault output equality; stdin `mlTryReadZ` rows are 0/0 good and 0/0 for all faults with delta 0/0, `readAllGo` is 0/0, and stdin is a control only because the stdin path does not call `mlTryReadZ`. Fault compilers for removed all frees, removed success-path free, removed failed-path free, double free, and free before last read fail as expected; double-free Valgrind pin is 19/2, free-before-read Valgrind pin is 38/6, child k28 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, k14 probe parent pin retains 21 errors from 5 contexts, and k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in the loader before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k28 self-compile median 0.188849 s to 0.172731 s (`-8.53%`), peak RSS 118652 KiB to 114784 KiB, malloc 2498963 to 2488148, `self-compile free` 55 to 11777 (`+21312.73%`) under the single `self-compile free` exemption, live 2498908 to 2476371, and requested bytes 89577512 to 89532712, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. Remaining open debt: `transmutes` list and `ctNameCell` tuples, `mlLoadProgram` 4-tuples, `mlAlloc` records, `mlPair` tuples, `mlLoadModule` return records, other loader records, the rest of `raw_buf_list`, the `vt` list, `raw_tuple_scratch`, `other_raw`, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. `F049` and `F070` remain `carried` with historical k1 and k18 through k28 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K28a`, `K28b`, `K28c`, and `K28d` cover the increment. `OUTCOME T-C3=not met`.

The `talma_k29` tier is the gate-cost reduction tier. It rotates `talma_k28` into retained `tiers/talma_k28/` (88 files, copy identity 88/88, 88 pinned sha256 rows; the repository holds 82 retained tiers), keeps 90 files in `current/`, and leaves 0 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`), `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k28/`, `current/frozen.clif` is unchanged seed 1360245 bytes sha256 `fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`, immediate-parent fixed point from `tiers/talma_k28/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358847 bytes sha256 `b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5`. The tier adds `current/GATE_COST.md` (timing record only, with instrument and conditions) and `current/test/k29_gate_cost_policy.py` (emitting `GATE COST POLICY OK`), and adds gate arms `K29a`, `K29b`, `K29c`, and `K29d`. The gate-cost mechanisms are `warm assembler target reuse` for O5b with scratch manifest provenance, a `bounded parallel release-runner group` for K24c, K25c, and K26c with deterministic output replay and child failure propagation, a `validated heap and multi-compile cache` with input-hash keys and sidecar report digest validation, and `immutable-report Valgrind pin reuse` verified by immutable tier and input hashes. In this tier no compiler pass or translation rule changed, `current/COMPILER_BENCHMARK.md` is unchanged, no new benchmark record or fixed input is added, no timing threshold is asserted, and no CI timing assertion is added. `F049` and `F070` remain `carried` with a k29 no-release statement, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, candidate 2 slice 2 stays deferred, and candidate 3 root-drop implementation has not started. `OUTCOME T-C3=not met`.

The `talma_k30` tier is the `mlLoadModule` label-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k29` into retained `tiers/talma_k29/` (90 files, copy identity 90/90, 90 pinned sha256 rows; the repository holds 83 retained tiers), keeps 92 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d`) frees the caller-frame raw 2-tuple `lab` in `mlLoadModule` once after copying `labelP` and `labelL` and before `mlDiagSet` and later uses, with the caller-owned module record and frame-owned label tuple contract documented at the definition and release point; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k29/`, and the tier adds `current/test/k30_release.py` (emitting `K30 RELEASE OK`) and `current/test/k30_release_policy.py` (emitting `K30 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360269 bytes sha256 `0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75`; immediate-parent fixed point from `tiers/talma_k29/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358871 bytes sha256 `f414c481c329734b1212c1f164736141a07094ccb5de94064d1a0a03ac8b0628`. Parent k29 self-compile heap totals are `malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216` with row `mlLoadModule` 19/304 and `mlLoadProgram` 1/32; child k30 self-compile heap totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with `mlLoadModule` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2488148 free=11796 live=2476352 requested_bytes=89532712 freed_requested_bytes=7799800 live_requested_bytes=81732912` with `mlLoadModule` row 0/0 and x2 `malloc=2489044 free=11777 live=2477267 requested_bytes=89567160 freed_requested_bytes=7799496 live_requested_bytes=81767664` with `mlLoadModule` row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304); isolated good-versus-fault deltas are 19/304 removed all, 1/16 removed direct-root only (1 block / 16 bytes), and 18/288 removed searched/import only (18 blocks / 288 bytes); the k29 `loader_records` row `D$$cmp_2floader$$mlLoadModule` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuples remain 1/32 and `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, other loader records, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault deltas 1/16 removed all, 1/16 removed direct-root, and 0/0 removed searched/import, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, `mlLoadModule` rows 0/0 for good and all faults, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call `mlLoadModule`. Fault compilers for removed all frees, removed direct-root free only, removed searched/import free only, double free, and free before read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/6, child k30 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k30 self-compile median 0.188042 s to 0.170889 s (`-9.12%`), peak RSS 118652 KiB to 114720 KiB, malloc 2499860 to 2489044, `self-compile free` 55 to 11796 (`+21347.27%`) under the single `self-compile free` exemption, live 2499805 to 2477248, and requested bytes 89611960 to 89567160, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k30 gate-cost reduction adds a `bounded parallel doc-policy group` for K8d through K10d and K11d through K14d with deterministic output replay, child failure propagation, and fault counts carried through files, plus a `concurrency-safe policy cache`; the inherited k29 mechanisms remain intact (`warm assembler target reuse`, bounded K21c-K23c and K24c-K26c groups, validated heap and multi-compile cache, and immutable-report Valgrind pin reuse), and `current/GATE_COST.md` records the k30 timing arithmetic without a timing threshold. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k30 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K30a`, `K30b`, `K30c`, and `K30d` cover the increment. `OUTCOME T-C3=not met`.

The `talma_k31` tier is the `mlEncodeId` result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k30` into retained `tiers/talma_k30/` (92 files, copy identity 92/92, 92 pinned sha256 rows; the repository holds 84 retained tiers), keeps 94 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `a036436732513d8837cf94bd3b76a8d60c825c505925991ebf66f12efa0b8835`) frees the caller-owned raw 2-tuple `enc` returned by `mlEncodeId` at its single call site in `mlLoadModule`, after copying `encP` and `encL` and before `mlModNew` and later uses, with the caller-owns-return contract documented at the definition and call site; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k30/`, and the tier adds `current/test/k31_release.py` (emitting `K31 RELEASE OK`) and `current/test/k31_release_policy.py` (emitting `K31 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360293 bytes sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`; immediate-parent fixed point from `tiers/talma_k30/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358895 bytes sha256 `e22caa171cd708c1643c7117445a5e94f73ded8fabc42738b29d523c00781bfd`. Parent k30 self-compile heap totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with row `mlEncodeId` 19/304 and `mlLoadProgram` 1/32; child k31 self-compile heap totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with `mlEncodeId` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2489044 free=11815 live=2477229 requested_bytes=89567160 freed_requested_bytes=7800104 live_requested_bytes=81767056` with `mlEncodeId` row 0/0 and x2 `malloc=2489876 free=11796 live=2478080 requested_bytes=89598240 freed_requested_bytes=7799800 live_requested_bytes=81798440` with `mlEncodeId` row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304); isolated good-versus-fault delta is 19/304 removed all (19 blocks / 304 bytes); the k30 `loader_records` row `D$$cmp_2floader$$mlEncodeId` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuples remain 1/32 and `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, `mlFinishRoot`, `mlCollectDefnEntry`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault delta 1/16 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, `mlEncodeId` rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call `mlLoadModule` or `mlEncodeId`. Fault compilers for removed all frees, double free, and free before read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/6, child k31 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k31 self-compile median 0.189392 s to 0.174710 s (`-7.75%`), peak RSS 118652 KiB to 114872 KiB, malloc 2500693 to 2489876, `self-compile free` 55 to 11815 (`+21381.82%`) under the single `self-compile free` exemption, live 2500638 to 2478061, and requested bytes 89643040 to 89598240, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k31 gate-cost reduction adds a bounded parallel release-runner group for K27c, K28c, K30c, and K31c after the K24c-K26c group using immutable K26 report pins and file-propagated fault counts, while the inherited k29 and k30 mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k31 timing arithmetic without a timing threshold. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k31 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K31a`, `K31b`, `K31c`, and `K31d` cover the increment. `OUTCOME T-C3=not met`.
