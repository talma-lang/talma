# Pre-application performance milestone proposal

## Status and authority

Previous retained status: `talma_k14` was the bounded compiler branchless
select lowering tier on clean `main` commit
`f25418a9b84b75246e45baef16e42c952beddbc8` (PR #15 `Add AGPL-3.0-only license
and project intent statement`). It preserves the #15 `AGPL-3.0-only` license
statement verbatim, keeps the compiler source, seed, probe bytes, and recorded
measurements unchanged from the earlier `talma_k14` branch head
`7bd8885e94fa6da219506120473cdc637c6648e9`, and enforces the license policy with
`current/test/license_policy.py` (sha256
`2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`, `LICENSE
POLICY OK`). It rotated `talma_k13` into retained `tiers/talma_k13/` (52 files,
copy identity 52/52; 68 previous retained tiers at its freeze), kept 54
files in its frozen tree, changed only `current/lib/cmp/emit.talma` (sha256
`3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and
`current/lib/cmp/bytes.talma` (sha256
`468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`), keeps
`current/src/compiler.talma` at sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the
other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds
`current/test/k14_select_probe.talma` and `current/test/license_policy.py`, and
regenerates `current/frozen.clif`
to 1338739 bytes sha256
`032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` from
parent seed `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256
`ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`). The
fixed-point record is `clif_A != clif_B` with `clif_B == clif_C ==
current/frozen.clif` following the `talma_k2` precedent; `clif_A` is 1339587
bytes sha256 `398a1d83be77710ac8d7bf36a88a33456a711cd7af12e8af70d0344d525da031`.
Gate arms `K14a`, `K14b`, `K14c`, and `K14d` cover the change; corrected-instrument
outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and
`T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met with gaps) are in
`docs/PERFORMANCE_PROGRESS.md`; corrected and historical pre-correction
measurements are in `docs/PERFORMANCE_BASELINE.md`. `T-W5` is met with
`sort_map` median 0.183057 s, T/C-O2 0.71x, and T/Rust 0.70x; `T-W3`
remains not met at 0.141501 s with ratios 1.99x and 2.81x. The preceding
`talma_k13` record had `literal_search` median 0.160059 s and `sort_map`
median 0.277455 s; extended `dir_walk` N=21 after median is 0.011575 s with
floor separation 14.30x; compiler self-compile median moved from 0.186240 s
parent to 0.185602 s child; the k14 probe parent CLIF is 16861 bytes sha256
`54afc0ebcef271c06f5479afc5398c806a12be06160807ead00104464a164c7e` and child
CLIF is 16491 bytes sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`. Target
values in this proposal are unchanged. No timing threshold is asserted and no CI timing assertion is
added.

The current tier is `talma_k21`, the output and source-buffer release tier. It rotates `talma_k20` into retained `tiers/talma_k20/` (71 files, copy identity 71/71, 71 pinned sha256 rows; 74 previous retained tiers in the repository), keeps 73 files in `current/`, changes exactly `current/src/compiler.talma` (sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), `current/lib/cmp/loader.talma` (sha256 `51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`) among the compiler source (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `src/compiler.talma`), the other 16 modules are byte-identical to `tiers/talma_k20/`), and adds `current/test/k21_release.py` and `current/test/k21_release_policy.py` (emitting `K21 RELEASE POLICY OK`) plus the k21 section of `current/OWNERSHIP_RELEASE.md`. `current/frozen.clif` is 1354548 bytes sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`; the immediate-parent fixed point from `tiers/talma_k20/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1353150 bytes sha256 `af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585` and `clif_B == clif_C == current/frozen.clif`. The output buffer state cell and final backing block are released by `mlFreeOutputBuffer` after the terminal write, the final source buffers and loader source list are released by `mlFreeSourceBuffers`, and `readAllGo` frees each abandoned growth buffer. Child-minus-all-removed self-compile release is 26 blocks and 3735856 bytes, with output 2 blocks and 2097176 bytes and source-side 24 blocks and 1638680 bytes; self-compile interposer totals move from parent k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600` to child k21 `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216 freed_requested_bytes=7688592 live_requested_bytes=81388624`. Fixed-input multi-compile releases 5 blocks and 98416 bytes per cycle, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), Valgrind `63 errors from 5 contexts`, and `OUTCOME T-C3=not met`. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k21 self-compile median 0.185792 s to 0.171022 s (`-7.95%`) and `self-compile free` 55 to 9276 (`+16765.45%`) under the single `self-compile free` exemption. `F049` and `F070` remain `carried` with k21 evidence while preserving historical k1, k18, k19, and k20 text and source keys; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` are retained; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; gate arms `K21a`, `K21b`, `K21c`, and `K21d` cover the increment; no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The previous retained `talma_k20` tier is, the candidate 1 buffer/list growth release tier. It rotates `talma_k19` into retained `tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; 73 previous retained tiers in the current map), keeps 71 files in `current/`, changes only `current/lib/cmp/base.talma` (sha256 `3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`) among `current/src/compiler.talma` and the 18 `current/lib/cmp/*.talma` modules under the base-only source allowlist, and adds `current/OWNERSHIP_RELEASE.md`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, and `current/test/k20_growth_policy.py` (emitting `K20 GROWTH POLICY OK`). `current/frozen.clif` is 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; the immediate-parent fixed point from `tiers/talma_k19/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1350580 bytes sha256 `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92` and `clif_B == clif_C == current/frozen.clif`; both fixed-point protocols are recorded distinctly. Candidate 1 frees old backing blocks in `bufGrow` and `listGrow`; the raw-alias audit finds 24 `bufData`, 19 `listData`, and 19 `bufPushBytes` sites with 0 live-alias and 0 source-alias sites; the growth fixture moves parent k19 from malloc=26 free=0 live=26 to child k20 malloc=26 free=12 live=14, and a fault compiler with the two free calls removed fails. Self-compile interposer evidence moves from parent k19 `malloc=2468649 free=56 live=2468593 requested_bytes=88864584 freed_requested_bytes=2240 live_requested_bytes=88862344` to child k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600`; same-source release is 9180 blocks and 3949664 bytes, current-source release is 9183 blocks and 3950016 bytes inside the candidate 1 bound. Fixed-input multi-compile cycles 0 and 6 move from live_delta=163014/live_bytes_delta=5925984 and free=0 to live_delta=162642/live_bytes_delta=5665440 and free=434 (43424 freed bytes per cycle), Valgrind stays at `63 errors from 5 contexts` on the compiler and 0 errors on the fixture, and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with k20 evidence while preserving historical k1/k18 text and source keys; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced, gate arms `K20a`, `K20b`, `K20c`, and `K20d` cover the increment, and no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

Previous retained status: `talma_k19` is the target revision, carried debt, and multi-compile steady-state baseline tier. It rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, leaves `current/src/compiler.talma`, all 19 `current/lib/cmp/*.talma` modules, and `current/frozen.clif` byte-identical to `tiers/talma_k18/` (copy identity 20/20, seed delta 0; `clif_A != clif_B` unchanged), and adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py`, and `current/MULTI_COMPILE_BASELINE.md`. The active `T-C3` target is revised to: After one warm-up compile, every subsequent in-process compile of the fixed input returns live blocks and live requested bytes to the post-warm-up baseline with zero per-cycle growth; peak requested bytes return to the post-warm-up value and peak RSS does not grow above the recorded same-binary control spread; every cycle emits byte-identical CLIF; no invalid free, double-free, or invalid access occurs in the multi-compile path; every measured cycle performs positive allocation (malloc count delta > 0 and requested-byte delta > 0); and persistent compiler state is enumerated in `current/MULTI_COMPILE_BASELINE.md` and bounded separately. `T-C4` is removed from the active target table and its recorded not-met history stays in `docs/PERFORMANCE_PROGRESS.md`. `F049` and `F070` are `carried` open debt for the long-lived cleanup objective with reproducer pointers to `current/test/multi_compile_driver.talma`, `current/test/multi_compile.py`, and `current/MULTI_COMPILE_BASELINE.md`. The baseline report records cycle 0 `live=27169 requested_bytes=987664 peak_requested_bytes=987664 peak_rss_kib=35636` and cycle 6 `live=190183 live_delta=163014 requested_bytes=6913648 live_requested_bytes=6913648 live_bytes_delta=5925984 peak_requested_bytes=6913648 peak_rss_kib=42804`, with same-binary control peak RSS spread `248` KiB, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), positive allocation every measured cycle, zero invalid/double free, `OUTCOME T-C3=not met`, and Valgrind `63 errors from 5 contexts`; no target is marked met. Gate arms `K19a`, `K19b`, `K19c`, and `K19d` cover the increment; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; no timing threshold and no CI timing assertion are added.

Previous retained status: `talma_k18` is the measurement and proposal tier for the `F049`/`F070` process-lifetime compiler-buffer tradeoff. It rotates `talma_k17` into retained `tiers/talma_k17/` (59 files, copy identity 59/59, 59 pinned sha256 rows; 71 previous retained tiers in the current map), keeps 62 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k17/`, and adds `current/BUFFER_RELEASE_PROPOSAL.md`, `current/test/heap_attribution.py`, and `current/test/buffer_release_policy.py` (emitting `BUFFER RELEASE POLICY OK`). `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The exit-heap baseline is malloc 2468649, free 56, live 2468593, requested bytes 88864584; the size-class and caller-symbol attribution partitions the live count and live requested bytes; `T-C3` requires freeing at least 2467593 live blocks for live at or below 1000 with malloc greater than free (total free at least 2467649), and `T-C4` at or above 3600000 free count cannot hold because free count cannot exceed malloc count and 3600000 exceeds measured malloc 2468649; neither target is marked met, the ownership constraints and at least four release candidate ladder entries are recorded, instrument limits and falsifier are recorded, and an explicit human decision request is recorded. Gate arms `K18a`, `K18b`, `K18c`, and `K18d` cover the increment; `F049` and `F070` carry the proposal pointer, measured baseline, instrument limits, falsifier, and open decision request; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK` and `BUFFER RELEASE POLICY OK` are enforced; no timing threshold and no CI timing assertion are added.

Previous retained status: `talma_k17` is the record-only fixed-input compiler instruction cost instrument using single-event `perf stat -e instructions:u` (`current/test/perf_instructions.py`, record `current/INSTRUCTION_COST.md`, checker `current/test/instruction_cost_policy.py` emitting `INSTRUCTION COST POLICY OK`). The `talma_k17` tier with gate arms `K17a`, `K17b`, `K17c`, and `K17d` rotates `talma_k16` into retained `tiers/talma_k16/` (56 files, copy identity 56/56, 56 pinned sha256 rows; 70 previous retained tiers in the current map), keeps 59 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k16/`, and adds `current/INSTRUCTION_COST.md`, `current/test/perf_instructions.py`, and `current/test/instruction_cost_policy.py`. It keeps `current/frozen.clif` at 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point unchanged at `clif_B == clif_C == current/frozen.clif` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e`; `clif_A != clif_B`). The first `talma_k16` transition measurement on `current/src/compiler.talma` with `-I current/lib` is record-only, not a gate, and asserts no timing threshold and no CI timing assertion: old median `3646226141` instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), per-side spread old `0.000000%` and new `0.000001%`, same-binary control spread `0.000001%`, emitted CLIF `clif_A != clif_B` so the delta is not emission-neutral, beside the k16 wall delta `0.193249` s to `0.177639` s (`-8.08%`). `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, the `F049`/`F070` process-lifetime tradeoff is unchanged, and `LICENSE POLICY OK` remains enforced.

Previous retained status: `talma_k16` was the bounded compiler RC ownership closure tier resolving `F079` (`closure:3`). The `talma_k16` tier with gate arms `K16a`, `K16b`, `K16c`, and `K16d` is the compiler RC ownership closure for unbound owned drop-tracked argument temporaries passed to borrow-classified parameters. It resolves `F079` (`closure:3`) by changing only `current/lib/cmp/rc.talma` (sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`) and `current/lib/cmp/borrow.talma` (sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`) and keeping `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; the other 16 `current/lib/cmp/*.talma` modules are byte-identical to retained `tiers/talma_k14/` (54 files, copy identity 54/54), `current/` has 56 files, and `tiers/` holds 69 previous retained tiers. It adds `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, regenerates `current/frozen.clif` to 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` from parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), and records fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif`. The `compiler/RC ownership tier` closure evidence: before-failing parent k14 `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1 blocks`; after-passing child k16 `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output, and fire-on-fault `K16b`; bound-let control `current/test/f079_buffer_rebuild_control.talma` stays balanced on both; `tiers/talma_c3/test/arr_rebuild.talma` records `MFL 4 4 0 136` on both; `LICENSE POLICY OK` remains enforced. Compiler benchmark medians: self-compile 0.177639 s, peak RSS 117884 KiB, interposer malloc/free/live/requested 2468649/56/2468593/88864584, scaling medians single M=250 0.005291 s, M=500 0.012302 s, M=1000 0.034138 s, modules K=10 0.005216 s, K=20 0.010158 s, K=40 0.025041 s. The `docs/PERFORMANCE_PROGRESS.md` record carries the corrected target outcomes; no timing threshold is asserted and no CI timing assertion is added.

Previous retained status: `talma_k13` was the bounded compiler masked byte-load
peephole tier on clean `main` commit
`e351501538f23155b84202b3fb65e4f940d20a43`. It rotates `talma_k12` into
retained `tiers/talma_k12/` (51 files, copy identity 51/51; 67 previous
retained tiers in the current map), keeps 52 files in `current/`, changes only
`current/lib/cmp/emit.talma` (sha256
`59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and
`current/lib/cmp/bytes.talma` (sha256
`6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`), keeps
`current/src/compiler.talma` at sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the
other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds
`current/test/k13_byte_mask_probe.talma`, and regenerates `current/frozen.clif`
to 1327650 bytes sha256
`ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a` from
parent seed `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256
`4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`). The
fixed-point record is `clif_A != clif_B` with `clif_B == clif_C ==
current/frozen.clif` following the `talma_k2` precedent; `clif_A` is 1328552
bytes sha256 `1d890abe0107e87c009614a247730d5d1a133cfafc8ef433bc8d7078480594fd`.
Gate arms `K13a`, `K13b`, `K13c`, and `K13d` cover the change; corrected-instrument
outcomes (`T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and
`T-C5` met; `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met with gaps) are in
`docs/PERFORMANCE_PROGRESS.md`; corrected and historical pre-correction
measurements are in `docs/PERFORMANCE_BASELINE.md`. `T-W1` is met with
`literal_search` median 0.160059 s, T/C-O2 1.76x, and T/Rust 0.81x; `T-W3`
remains not met at 0.140290 s with ratios 2.00x and 2.79x; `T-W5` remains not
met at 0.277455 s with ratios 1.08x and 1.06x. The preceding `talma_k12` record
had `literal_search` median 0.186682 s and T/C-O2 2.04x; extended `dir_walk`
N=21 after median is 0.011706 s with floor separation 13.73x; compiler
self-compile median moved from 0.184092 s parent to 0.182140 s child; the k13
probe parent CLIF is 11360 bytes sha256
`69b2477a19a236ab71c318439ca75dfead46b29e937d9f43f0bef356ebebff99` and child
CLIF is 10358 bytes sha256
`21aead14aaafe14ad6bc2cc404463e00777e8673be4ddcde40e665707b2c1076`. Target
values in this proposal are unchanged. No timing threshold is asserted and no CI timing assertion is
added.

Previous retained status: `talma_k12` was the bounded single-use pure-argument
extension of post-RC leaf-call inlining on clean `main` commit
`d388143b599c0ef8922b3378672e9abf3438f56e`. It rotated `talma_k11` into
retained `tiers/talma_k11/` (50 files, copy identity 50/50; 66 previous
retained tiers in the current map), kept 51 files in `current/`, changed only
`current/lib/cmp/unroll.talma` (sha256
`ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5`), kept
`current/src/compiler.talma` at sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`, added
`current/test/k12_inline_probe.talma`, and regenerated `current/frozen.clif`
to 1324308 bytes sha256
`4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3` from
parent seed `tiers/talma_k11/frozen.clif` (1312916 bytes, sha256
`17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`). Gate arms `K12a`, `K12b`, `K12c`, and `K12d` covered it; the
fixed-point record is `clif_A != clif_B` with `clif_B == clif_C ==
current/frozen.clif` following the `talma_k2` precedent. Its
corrected-instrument outcomes (`T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`,
`T-C2`, and `T-C5` met; `T-W1`, `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met with
gaps) are preserved in `docs/PERFORMANCE_PROGRESS.md`.

Previous retained status: `talma_k11` was the bounded compiler post-RC
leaf-call inlining increment on clean `main` commit
`7b427439cc472341db1d8dc7f2539a58822cee54`. It rotates `talma_k10` into
retained `tiers/talma_k10/` (49 files, copy identity 49/49; 65 previous
retained tiers in the current map), keeps 50 files in `current/`, changes only
`current/src/compiler.talma` (sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`) and
`current/lib/cmp/unroll.talma` (sha256
`6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9`), adds
`current/test/k11_inline_probe.talma`, and regenerates `current/frozen.clif`
to 1312916 bytes sha256
`17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`. The
fixed-point record is `clif_A != clif_B` with `clif_B == clif_C ==
current/frozen.clif` following the `talma_k2` precedent. Gate arms `K11a`,
`K11b`, `K11c`, and `K11d` cover the change; `T-W1` is the named target and
target outcomes are recorded in `docs/PERFORMANCE_PROGRESS.md`; the baseline
measurements are in `docs/PERFORMANCE_BASELINE.md`. The stopped pre-RC design
is recorded as a rejected-design limit in the tier records. No timing
threshold is asserted and no CI timing assertion is added.

Status: proposed in the `talma_k7` tier on 2026-12-23. Authority:
`docs/TOOL_LANGUAGE_PLAN.md` §"Pre-application performance milestone" and
§"Open items" require a recorded proposal with explicit targets and a
measurement protocol before performance work starts and before downstream
application work starts. `docs/PERFORMANCE_DISCIPLINE.md` is authoritative for
measurement rules and is a required companion to this proposal.

Progress in `talma_k10` is recorded in `docs/PERFORMANCE_PROGRESS.md`, and the
before/after `dir_walk` values are recorded in `docs/PERFORMANCE_BASELINE.md`.
The `talma_k10` baseline is clean `main` commit
`459a619c32fdbaac05dbba304fa39a6b7ac9065e`.
The `talma_k10` increment is the bounded stdlib direct-load/store
path/dir/stat optimization that rotates `talma_k9` into `tiers/talma_k9/` (48
files, copy identity 48/48, 64 previous retained tiers), keeps 49 files in `current/`
with compiler source and seed byte-identical to `tiers/talma_k9/`
(1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`; delta 0),
and changes only `stdlib/lib/std/dir.talma` (sha256
`c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0`),
`stdlib/lib/std/path.talma` (sha256
`2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e`), and
`stdlib/lib/std/stat.talma` (sha256
`aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd`); `T-W2`,
`T-D1`, and `T-D2` are met and `T-D3` is
not met with its gap, owner, trigger, and falsifier recorded in the progress
record. The previous `talma_k9` increment was the bounded compiler
hot-accessor and call-overhead reduction change from a child seed of 1281727
bytes with sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`; the
previous `talma_k8` history remains recorded in the progress record and
baseline record. The previous `talma_k8` increment was the bounded compiler
buffer and list state-cell change; the post-change compiler baseline and
protocol, targets, and CI non-assertion in this document stay unchanged, and
target outcomes are recorded in the progress record. The `talma_k10` record adds
`current/test/k10_dir_walk_probe.talma`, arms `K10a`, `K10b`, `K10c`, and
`K10d`, and no CI timing assertion.

Baseline facts at the `talma_k7` proposal baseline commit `0facd40edd2bea296cf62bb54cfbc51fac0d3d3b`:
`current/` holds `talma_k6` with 44 files; `current/frozen.clif` is 1277522
bytes with sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`; the
retained records are `benchmarks/workloads/RESULTS.md` and
`benchmarks/compiler/RESULTS.md`; `docs/FINDINGS.md` carries `rows=79` with
open `F079` (`closure:3`).

## Scope

In scope for the milestone:

- all five `benchmarks/workloads/` workloads at their largest sizes:
  `literal_search` 256000000 buffer bytes, `dir_walk` 16384 generated files,
  `json_filter` 1600000 JSON records, `expr_interp` 8000000 8-instruction
  groups, and `sort_map` 3200000 i64 elements;
- the compiler self-compile metrics in `benchmarks/compiler/RESULTS.md`:
  median wall time, peak RSS, interposer malloc/free/live/requested bytes, and
  the allocation-drop gap (`live` count and `free` count);
- an extended `dir_walk` measurement that raises N and repetition so the
  reported median is separated from the empty-process timing floor and is less
  sensitive to a single outlier.

Out of scope for this increment: compiler source, loader, seed, workload
source, or benchmark runner changes; new language primitives, libraries, or
tools; downstream application implementation; any performance improvement
claim. This increment records the proposal and the current-condition baseline
only.

## Pre-application decision gate

The milestone gates downstream application work and phase 1 item 5 library
work. The gate has three parts, each recorded in tree:

1. This proposal records the targets, protocol, instrument limits, and
   falsifiers before any target measurement.
2. `docs/PERFORMANCE_BASELINE.md` records the current-condition baseline
   measured under this protocol, including the five workloads, the compiler
   self-compile metrics, and the extended `dir_walk` measurement, with output
   equality and instrument limits.
3. A later performance increment measures each target under this protocol and
   records for each target whether the recorded goal is met, with the command,
   conditions, variance, and falsifier. A target that is not met keeps its
   owner and trigger in the record; downstream work does not start on a
   partially met milestone without an explicit recorded waiver naming the
   unmet targets.

This increment closes part 1 and part 2 only. It records no target as met and
makes no improvement claim.

## Non-claims

- No performance improvement is claimed in `talma_k7`. The baseline record
  measures current conditions only.
- No new primitive, tool, library, compiler feature, or downstream application
  is added.
- No phase-2 tool claim is made; there is no phase-2 tool claim and the
  downstream tools `bdu`, `bfd`, `bjq`, and `bgrep` remain in separate
  repositories and start only after this milestone and a recorded toolchain
  contract.
- No timing value is a shared-CI pass/fail rule, and no CI job gains a timing
  assertion. Target numbers in this document are recorded goals for the
  milestone decision, not gate assertions.
- Open `F079` (`closure:3`) stays open; the extended `dir_walk` measurement
  does not claim to close it or any other carried finding.

## Measurement protocol

Every measurement in this milestone uses the following protocol.

### Quiet host and caps

- A quiet-host check runs before timing or writing: any process above 5% CPU
  at start fails the run before timing (`ps -eo pid=,ppid=,pcpu=,comm=`).
- Per-compile caps: 4 GB virtual memory (`RLIMIT_AS` 4000000000 bytes) and a
  60 s per-process cap (`RLIMIT_CPU` and wall timeout).
- Per-benchmark-run caps: 32 GB virtual memory (`RLIMIT_AS` 32000000000
  bytes) and a 60 s per-process cap (`RLIMIT_CPU` and wall timeout).
- One warm-up run precedes N timed runs. Each timed run wraps one process
  lifecycle with `python3 time.perf_counter` and a blocking `Popen` wait plus a
  one-shot 60 s `SIGALRM` watchdog kill, with no timeout polling.
- Instrument-correction note (`talma_k12`): the recorded `talma_k7`-`talma_k11`
  and pre-correction `talma_k12` measurements used `subprocess.run(...,
  timeout=...)` on the timed path, whose CPython 3.14.11 implementation polls
  with up to 50 ms sleeps and quantizes wall times; those records are preserved
  as historical. Corrected measurements use the blocking wait/watchdog
  instrument and are recorded in `docs/PERFORMANCE_BASELINE.md` and
  `docs/PERFORMANCE_PROGRESS.md`; no target value in this proposal changed.
- Reported statistics are minimum, median, maximum, and population variance
  (`statistics.pvariance`). Ratios use medians.
- The empty-process floor is an empty C process built with `gcc -O2`, timed
  under the same instrument with the same warm-up and N.

### Workload protocol

- Command: `bash benchmarks/workloads/run.sh --seed current/frozen.clif --out
  /tmp/talma_k7_workloads.md` (scratch output outside the repository).
- The runner builds the compiler from `current/frozen.clif` with
  `talma_assembler` and `cc`, compiles each workload for Talma with
  `-I stdlib/lib`, C with `gcc -O0` and `gcc -O2`, and Rust with `rustc -O`.
- Raw stdout of Talma, C-O0, C-O2, and Rust is captured and compared
  byte-for-byte with `cmp` for every workload and size before any timing. A
  mismatch aborts the run before timing.
- Deterministic inputs are those in `benchmarks/workloads/README.md`; no large
  corpus is committed, and `dir_walk` tree generation is outside timing.
- One warm-up and N=9 timed runs are measured per workload, size, and
  implementation; a separate `os.fork`/`os.wait4` peak-RSS pass records
  `ru_maxrss` in KiB at the largest size.
- The committed `benchmarks/workloads/RESULTS.md` is frozen and is not
  rewritten by this increment.

### Compiler self-compile protocol

- Command: `bash benchmarks/compiler/run.sh --seed current/frozen.clif --src
  current/src/compiler.talma --lib current/lib --out
  /tmp/talma_k7_compiler.md` (scratch output outside the repository; no
  `--parent-seed` is required because the compiler source and seed are
  byte-identical to `tiers/talma_k6/`).
- The compiler is built from `current/frozen.clif`; self-compile compiles
  `current/src/compiler.talma` with `-I current/lib`.
- Before timing, emitted CLIF is compared byte-for-byte with
  `current/frozen.clif` using `cmp`; each of the six scaling fixtures is
  compiled twice and the two CLIF outputs are compared with `cmp`.
- One warm-up and N=9 timed runs record min, median, max, and population
  variance; a separate `os.fork`/`os.wait4` pass records `ru_maxrss` KiB; a
  separate `LD_PRELOAD` malloc/free interposer records malloc count, free
  count, live count, and requested bytes.
- Scaling fixtures are single-file M=250, 500, 1000 and modules K=10, 20, 40
  with per=25 definitions.
- The committed `benchmarks/compiler/RESULTS.md` is frozen and is not rewritten
  by this increment.

### Extended dir_walk protocol

Pre-stated before running: extend `dir_walk` at 16384 generated files to N=21
timed runs with one warm-up, measured for Talma, C-O0, C-O2, and Rust, using a
scratch script in `/tmp` that mirrors `benchmarks/workloads/run.sh` compiler
build, peer flags (`gcc -O0`, `gcc -O2`, `rustc -O`), caps, quiet check, and
empty-process floor.

- Tree generation: under a temporary root outside the repository, create
  `a{i % 3}/b{(i // 3) % 4}/c{(i // 12) % 2}/f{i:05d}.bin` for
  `i` in `0..16383`, with size `1 + ((i * 37 + 11) % 97)` bytes and byte `j`
  equal to `((j * 37) + 11) & 255`. The tree is generated once outside timing.
- Output equality: raw stdout of each implementation is compared
  byte-for-byte with `cmp` against Talma before any timing; a mismatch aborts
  before timing. The expected output is `16384 40 802777`.
- Timing: one warm-up and N=21 timed runs per implementation with
  `python3 time.perf_counter` around one process lifecycle with a blocking
  `Popen` wait and a one-shot 60 s `SIGALRM` watchdog kill (no timeout polling);
  min, median, maximum, and population variance are recorded; ratios use
  medians.
- Floor separation: the median is reported together with the empty-process
  floor measured under the same instrument, warm-up, and N=21.
- Caps and output cleanup: 32 GB vmem and 60 s per process; scratch tree and
  binaries are removed after the measurement.
- N=21 and 16384 files are chosen to move the reported median well clear of
  the empty-process floor and reduce sensitivity to a single outlier.

### Conditions and instruments

Each record names host, kernel, CPU, cores, distro, gcc, rustc, Python
version, seed path/size/sha256, compiler source path/sha256, flags, caps, N,
warm-up, quiet-check result, empty-process floor, exact commands, and the
sha256 values of frozen records. Instruments are `python3 time.perf_counter`,
`os.fork`/`os.wait4` with `ru_maxrss`, and the `LD_PRELOAD` malloc/free
interposer. `perf` and Valgrind are not used for timing in this milestone.

## Improvement targets

Each target is a recorded goal for the milestone decision. The baseline value
names the committed reference measurement (`benchmarks/workloads/RESULTS.md`
or `benchmarks/compiler/RESULTS.md`) and the current-condition value recorded
in `docs/PERFORMANCE_BASELINE.md` under this protocol. Every target is
measured on the same host and session with the protocol above; a target is met
only when a later record shows the measured comparison at or below the goal
with output equality preserved. None of these numbers is a CI pass/fail rule.

### Workload targets

Common conditions for T-W1 through T-W5: single host and session under the
workload protocol; largest size per workload; N=9 with one warm-up; quiet host
check; 32 GB vmem and 60 s per process; output equality with `cmp` exit 0
before timing; ratios from medians. Common falsifier: a measured median ratio
or absolute median above the named goal under the same conditions, or a
`cmp` mismatch, or a missing recorded condition. Baseline reference values are
the committed `benchmarks/workloads/RESULTS.md` k4 numbers; the baseline
record `docs/PERFORMANCE_BASELINE.md` records the same fields for the current
seed.

| id | workload and size | baseline value (committed reference) | comparison and goal | falsifier |
|---|---|---|---|---|
| T-W1 | `literal_search` 256000000 buffer bytes | Talma median 0.415021 s, C-O0 0.264815 s, C-O2 0.114751 s, Rust 0.214980 s; T/C-O0 1.57x, T/C-O2 3.62x, T/Rust 1.93x | Talma median at or below 0.250 s; T/C-O2 at or below 2.00x; T/Rust at or below 1.25x | measured Talma median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x under the protocol |
| T-W2 | `dir_walk` 16384 generated files | Talma median 0.032148 s, C-O0 0.016122 s, C-O2 0.016053 s, Rust 0.016100 s; T/C-O0 1.99x, T/C-O2 2.00x, T/Rust 2.00x; instrument floor 0.001700 s | Talma median at or below 0.020 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.25x | measured Talma median above 0.020 s, T/C-O2 above 1.25x, or T/Rust above 1.25x under the protocol |
| T-W3 | `json_filter` 1600000 JSON records | Talma median 0.264744 s, C-O0 0.264793 s, C-O2 0.114508 s, Rust 0.064543 s; T/C-O0 1.00x, T/C-O2 2.31x, T/Rust 4.10x | Talma median at or below 0.080 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.50x | measured Talma median above 0.080 s, T/C-O2 above 1.25x, or T/Rust above 1.50x under the protocol |
| T-W4 | `expr_interp` 8000000 8-instruction groups | Talma median 0.164724 s, C-O0 0.214912 s, C-O2 0.114807 s, Rust 0.114839 s; T/C-O0 0.77x, T/C-O2 1.43x, T/Rust 1.43x | Talma median at or below 0.130 s; T/C-O2 at or below 1.10x; T/Rust at or below 1.10x | measured Talma median above 0.130 s, T/C-O2 above 1.10x, or T/Rust above 1.10x under the protocol |
| T-W5 | `sort_map` 3200000 i64 elements | Talma median 0.314836 s, C-O0 0.414935 s, C-O2 0.264699 s, Rust 0.264718 s; T/C-O0 0.76x, T/C-O2 1.19x, T/Rust 1.19x | Talma median at or below 0.280 s; T/C-O2 at or below 1.05x; T/Rust at or below 1.05x | measured Talma median above 0.280 s, T/C-O2 above 1.05x, or T/Rust above 1.05x under the protocol |

### Compiler self-compile targets

Common conditions for T-C1 through T-C5: single host and session under the
compiler self-compile protocol; compiler built from `current/frozen.clif`;
compile of `current/src/compiler.talma` with `-I current/lib`; N=9 with one
warm-up; 4 GB vmem and 60 s per process; quiet host check; emitted CLIF equal
to `current/frozen.clif` by `cmp` exit 0 before timing; scaling fixtures
byte-identical across two compiles. Baseline reference values are the
committed `benchmarks/compiler/RESULTS.md` numbers: median wall time
0.665344 s, peak RSS 151192 KiB, interposer malloc/free/live/requested bytes
3668348/55/3668293/114703032. The baseline record records current-condition
values for the same fields.

| id | metric | baseline value (committed reference) | comparison and goal | falsifier |
|---|---|---|---|---|
| T-C1 | self-compile median wall time | 0.665344 s (min 0.665189 s, max 0.665487 s, variance 1.071e-08 s^2) | median at or below 0.550 s | measured median above 0.550 s under the protocol |
| T-C2 | self-compile peak RSS | 151192 KiB | at or below 140000 KiB | measured peak RSS above 140000 KiB under the protocol |
| T-C3 | compile-cycle steady-state (live blocks, live requested bytes, peak requested bytes, peak RSS, output equality, validity) | recorded baseline series in `current/MULTI_COMPILE_BASELINE.md` | After one warm-up compile, every subsequent in-process compile of the fixed input returns live blocks and live requested bytes to the post-warm-up baseline with zero per-cycle growth; peak requested bytes return to the post-warm-up value and peak RSS does not grow above the recorded same-binary control spread; every cycle emits byte-identical CLIF; no invalid free, double-free, or invalid access occurs in the multi-compile path; every measured cycle performs positive allocation (malloc count delta > 0 and requested-byte delta > 0); and persistent compiler state is enumerated in `current/MULTI_COMPILE_BASELINE.md` and bounded separately. | measured live-block or live-requested-byte growth on any post-warm-up cycle, cycle output differing from cycle 1 or from the production compiler output, peak requested-byte growth or peak RSS growth above the recorded same-binary control spread, zero allocation on a measured cycle, free count exceeding malloc count, invalid free/double-free/invalid access reported, missing persistent-state enumeration, or a target marked met without the recorded command and conditions under the protocol |
| T-C5 | self-compile requested bytes | 114703032 | at or below 100000000 | measured requested bytes above 100000000 under the protocol |

### Compile-cycle steady-state target revision

Revision baseline commit `791eacca6a482a0f22971a2c8311e1f7ab39025a`; recording occurs before any release implementation. `T-C4` dropped as a stale absolute proxy. No historical record rewritten; no target marked met.

Target: After one warm-up compile, every subsequent in-process compile of the fixed input returns live blocks and live requested bytes to the post-warm-up baseline with zero per-cycle growth; peak requested bytes return to the post-warm-up value and peak RSS does not grow above the recorded same-binary control spread; every cycle emits byte-identical CLIF; no invalid free, double-free, or invalid access occurs in the multi-compile path; every measured cycle performs positive allocation (malloc count delta > 0 and requested-byte delta > 0); and persistent compiler state is enumerated in `current/MULTI_COMPILE_BASELINE.md` and bounded separately.

Derivation: after the warm-up, any live block or requested byte not in the enumerated persistent set that remains after a cycle is state carried into the next cycle, so repeated compiles of the same input must return live blocks and live requested bytes to the same baseline. Zero per-cycle growth follows from the definition of steady state and does not depend on input size or allocation count.

Instrument: `current/test/multi_compile_driver.talma` compiled from the current compiler modules, linked with `current/test/multi_compile_mark.c`, run by `current/test/multi_compile.py` under an `LD_PRELOAD` libc `malloc`/`free` interposer that snapshots `malloc`, `free`, `live`, `requested_bytes`, and `live_requested_bytes` after each cycle, records peak requested bytes and `ru_maxrss`, compares each cycle's emitted CLIF with the production compiler's output and with cycle 1, detects invalid and double free in the interposer, and runs a bounded Valgrind invalid-access check when Valgrind is available with a named skip when it is unavailable. The interposer sees libc `malloc`/`free` only and cannot see non-libc storage or overreads, and Valgrind `--leak-check=no` cannot assert leak cleanliness.

Conditions: fixed input path and sha256, one warm-up cycle excluded from the measured series, N=6 measured cycles recorded as a run count (not a pass/fail rule), 4 GB compile vmem and 60 s compile cap, 32 GB run vmem and 60 s run cap, `LC_ALL=C`, fixed-length scratch root, single host and session, host metadata recorded, and two independent driver runs for series determinism and peak RSS spread.

Falsifier: measured live-block or live-requested-byte growth on any post-warm-up cycle, cycle output differing from cycle 1 or from the production compiler output, peak requested-byte growth or peak RSS growth above the recorded same-binary control spread, zero allocation on a measured cycle, free count exceeding malloc count, invalid free/double-free/invalid access reported, missing persistent-state enumeration, or a target marked met without the recorded command and conditions.

### Extended dir_walk targets

Conditions for T-D1 through T-D3: single host and session under the extended
`dir_walk` protocol at 16384 generated files; deterministic tree generated
outside timing; N=21 with one warm-up; 32 GB vmem and 60 s per process; quiet
host check; output equality with `cmp` exit 0 before timing and expected
output `16384 40 802777`; ratios from medians. Baseline reference values from
the committed `benchmarks/workloads/RESULTS.md` 16384 row: Talma median
0.032148 s, C-O0 0.016122 s, C-O2 0.016053 s, Rust 0.016100 s, T/C-O2 2.00x,
T/Rust 2.00x, population variance 4.421e-05 s^2 against an empty-process floor
of 0.001700 s. The baseline record records the N=21 values under this
protocol.

| id | metric | baseline value (committed reference) | comparison and goal | falsifier |
|---|---|---|---|---|
| T-D1 | extended Talma median at 16384 files | 0.032148 s at N=9 | median at or below 0.020 s at N=21 | measured N=21 median above 0.020 s under the protocol |
| T-D2 | extended T/C-O2 and T/Rust ratios | T/C-O2 2.00x, T/Rust 2.00x at N=9 | T/C-O2 at or below 1.25x and T/Rust at or below 1.25x at N=21 | measured ratio above 1.25x for either peer under the protocol |
| T-D3 | floor separation at 16384 files | empty-process floor 0.001700 s; Talma median 0.032148 s at N=9 | Talma N=21 median at least 10x the N=21 empty-process floor | measured N=21 median below 10x the N=21 empty-process floor under the protocol |

## Instrument limits

- Timing includes process start and cannot separate generation, parsing,
  scanning, transformation, or emission phases, nor user from system time.
- The empty-process floor is one empty C process under the same instrument;
  small medians can be influenced by process start and scheduling.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot
  attribute allocation sites, see non-libc storage, see overreads, or detect
  reference-count imbalance. Process-lifetime compiler buffers remain live at
  exit and appear in the live count.
- Workload generators run in the measured process and their time is included.
- `dir_walk` is filesystem and page-cache sensitive; timed runs are warm after
  the warm-up, and each `statPath` call returns a one-cell `Stat` value.
- `perf stat` is whole-process and is not used for the baseline timing claim;
  measurements are single-host, single-session, best-of-N.
- CLIF equality checks determinism and self-reproduction only, not runtime
  correctness.

## Falsifiers

- Proposal-level falsifier: a target that names no baseline value, comparison,
  conditions, or falsifier, or a baseline record that omits output-equality
  evidence, caps, N, variance, floor, or instrument limits.
- Measurement-level falsifier: any `cmp` mismatch before timing, nonzero peer
  or Talma exit, self-compile CLIF differing from `current/frozen.clif`, or an
  interposer run with unexpected `MALLOC != FREE` or `LIVE > 0` beyond the
  recorded compiler process-lifetime behavior or open `F079`.
- Milestone-level falsifier: a later record claiming a target met without the
  command, host conditions, variance, and output equality, or claiming a
  downstream start before parts 1 and 2 of the pre-application decision gate
  are recorded.

## CI non-assertion

No CI job runs a timing measurement for this milestone, and no timing value in
this proposal or in `docs/PERFORMANCE_BASELINE.md` is a pass/fail rule. CI
checks the static presence and required fields of the proposal, baseline
record, and policy checker through `bash current/check-docs.sh`, with no
timing measurement and no wall-clock comparison.

The `talma_k22` tier is the compiler invalid-read triage and guard-fix tier. It rotates `talma_k21` into retained `tiers/talma_k21/` (73 files, copy identity 73/73, 73 pinned sha256 rows; the map holds 75 retained tiers), keeps 76 files in `current/`, changes 3 changed modules `current/lib/cmp/borrow.talma` (`79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c`), `current/lib/cmp/rc.talma` (`7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d`), and `current/lib/cmp/reuse.talma` (`4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56`) among 19 compiler source files (18 `current/lib/cmp/*.talma` modules including `base.talma`), leaves 15 unchanged `lib/cmp/*.talma` modules and `current/src/compiler.talma`, `current/lib/cmp/base.talma`, and `current/lib/cmp/loader.talma` unchanged from `tiers/talma_k21/`, and adds `current/INVALID_READ_TRIAGE.md`, `current/test/k22_valgrind_triage.py`, and `current/test/k22_valgrind_policy.py` emitting `K22 INVALID READ POLICY OK`; the triage runner emits `K22 VALGRIND TRIAGE OK`. `current/frozen.clif` is 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`; the immediate-parent fixed point from `tiers/talma_k21/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. Before-failing parent k21 reports 30772 errors from 52 contexts on k21 source and 30811 errors from 52 contexts on k22 source, and 63 errors from 5 contexts on the fixed-input driver; child k22 reports `0 errors from 0 contexts` on both self-compile sources and the fixed-input driver, and the seven compiled probes are clean under `--leak-check=full`. The reverted-fix fault compiler reports 30811 errors from 52 contexts with `TVarNl` and `DataTypeNl` invalid reads and is rejected by the clean `0/0` pin. Output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21 text and source keys plus k22 reproducer pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, and no target is marked met.

The `talma_k23` tier is the live-heap classification and root-drop readiness tier. It rotates `talma_k22` into retained `tiers/talma_k22/` (76 files, copy identity 76/76, 76 pinned sha256 rows; the repository holds 76 retained tiers), keeps 78 files in `current/`, leaves 0 changed compiler-source files versus `tiers/talma_k22/` (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`), unchanged seed `current/frozen.clif` 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`, source sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), and adds `current/LIVE_HEAP_CLASSIFICATION.md` and `current/test/k23_heap_classification.py` emitting `K23 HEAP CLASSIFICATION OK` or `K23 HEAP CLASSIFICATION FAIL`. The immediate-parent fixed point from `tiers/talma_k22/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and the inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. Fresh heap attribution records `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384` with 69 size classes and 168 caller symbols, `unknown_blocks=0 unknown_bytes=0`, `t_c3_required_frees=2468148`, and `t_c4_infeasible=ok`; `current/LIVE_HEAP_CLASSIFICATION.md` classifies 377239 ADT blocks / 14857960 ADT bytes and 2091909 non-constructor blocks / 66658424 non-constructor bytes across 12 families and makes no source, seed, or release change. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21/k22 text plus k23 classification pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `OUTCOME T-C3=not met` remains, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K23a`, `K23b`, `K23c`, and `K23d` cover the increment.

The `talma_k24` tier is the `vt_tables` raw-record release and candidate 2 slice 2 deferral tier. It rotates `talma_k23` into retained `tiers/talma_k23/` (78 files, copy identity 78/78, 78 pinned sha256 rows; the repository holds 77 retained tiers), keeps 80 files in `current/`, changes 2 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)): `current/lib/cmp/types.talma` (sha256 `1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16`) and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`), leaves 17 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k23/`, and adds `current/test/k24_release.py` (emitting `K24 RELEASE OK`) and `current/test/k24_release_policy.py` (emitting `K24 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1358090 bytes sha256 `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`; immediate-parent fixed point from `tiers/talma_k23/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1356692 bytes sha256 `a817571dc7029dbf1020e0d3d21680c7f650cb6a0243a8cba1b56162ff91b7ee`. The `vt_tables` release reduces `D$$cmp_2ftypes$$vEntry` from 55 blocks / 3080 bytes to 0 blocks / 0 bytes; parent self-compile heap attribution is `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384`, child is `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864 freed_requested_bytes=7692632 live_requested_bytes=81596232`, and isolated release is 55 blocks / 3080 bytes with cross-pairs x1 2478444/9351/2469093 and x2 2480936/9299/2471637. Fault compilers for removed free, double free, and free before emit fail as expected; child Valgrind `--leak-check=no` reports `0 errors from 0 contexts`, the k14 probe parent pin retains `21 errors from 5 contexts`, and the k22 reverted-fix comparison retains `30811 errors from 52 contexts`. Candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) is explicitly deferred with rationale, owner long-lived compiler ownership, cleanup, and memory safety objective, trigger a bounded charter that introduces compiler-side transient-builder escape analysis or an explicit raw owner-handle contract, and remaining-debt note that non-escaping transient builders remain unreleased and candidate 2 is not closed; candidate 3 root-drop implementation has not started. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k24 self-compile median 0.189606 s to 0.172033 s (`-9.27%`), `self-compile free` 55 to 9354 (`+16907.27%`) under the single `self-compile free` exemption, and no non-free metric above 10%. Fixed-input output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) with `OUTCOME T-C3=not met`. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21/k22/k23/k24 text and deferral pointer, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure=3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K24a`, `K24b`, `K24c`, and `K24d` cover the increment.

The `talma_k25` tier is the borrow-signature table pass-lifetime release tier. It rotates `talma_k24` into retained `tiers/talma_k24/` (80 files, copy identity 80/80, 80 pinned sha256 rows; the repository holds 78 retained tiers), keeps 82 files in `current/`, changes 2 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)): `current/lib/cmp/borrow.talma` (sha256 `819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a`) adds the raw `free` extern, exports `freeBorrowSigs`, adds `freeBorrowSigs`/`freeBorrowSigsGo` that free each entry's nonzero mask pointer and then the entry tuple cell, and frees the `arr` sort pointer array inside `sortBorrowSigs` after `sigArrToList` returns, and `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) calls `freeBorrowSigs borrows` once in `captureRewriteDefns` after `crwDefns` returns `newDefns` and before returning the program; leaves 16 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma` byte-identical to `tiers/talma_k24/`, and adds `current/test/k25_release.py` (emitting `K25 RELEASE OK`) and `current/test/k25_release_policy.py` (emitting `K25 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359508 bytes sha256 `a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90`; immediate-parent fixed point from `tiers/talma_k24/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358110 bytes sha256 `23dcf2ed27a6fbc4694690b6b6fe2f4a605cdd8284df1366add0dfc6c5befd85`. The release reduces `borrow_reuse_tables` to 0 blocks / 0 bytes: parent k24 self-compile heap totals are `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864 freed_requested_bytes=7692632 live_requested_bytes=81596232` with rows `borrowSigEntry` 1221/39072, `buildBorrowSigsZero` 1131/30184, and `sortBorrowSigs` 1/9768; child k25 self-compile heap totals are `malloc=2484236 free=11714 live=2472522 requested_bytes=89395592 freed_requested_bytes=7771896 live_requested_bytes=81623696` with all three caller rows 0 blocks / 0 bytes; isolated parent-source release is 2353/79024 and current-source release is 2357/79136. Cross-pairs are x1 `malloc=2480936 free=11707 live=2469229 requested_bytes=89288864 freed_requested_bytes=7771656 live_requested_bytes=81517208` with zero borrow rows and x2 `malloc=2484236 free=9357 live=2474879 requested_bytes=89395592 freed_requested_bytes=7692760 live_requested_bytes=81702832` with rows `borrowSigEntry` 1223/39136, `buildBorrowSigsZero` 1133/30216, and `sortBorrowSigs` 1/9784. The isolated good-versus-fault moved-release delta is 2356/69352 (entry tuples and masks) and the removed sort-array free delta is 1/9784, summing to 2357/79136. Fixed-input multi-compile releases 48 blocks / 1432 bytes per cycle (29 entries / 928 bytes, 18 masks / 272 bytes, 1 sort array / 232 bytes; 21 source probe definitions plus 8 injected prelude definitions); the removed-release fault delta is 47 / 1200 and the removed-sort-array fault delta is 1 / 232. Fault compilers for removed release, removed sort-array free, double free, and free before last read fail as expected; the free-before-read Valgrind pin is 281822 errors from 100 contexts. Child k25 self-compile and child fixed-input Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs inside `captureRewriteDefns` before the existing `talma_mc_cycle` mark so the pre-cleanup snapshot observes it, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k25 self-compile median 0.196529 s to 0.179630 s (`-8.60%`), `self-compile free` 55 to 11714 (`+21198.18%`) under the single `self-compile free` exemption, and no non-free metric above 10%. The open `raw_buf_list` debt remains: the two `listNew` list backings contain stale element pointers after the entry tuples are freed, no code reads them, owner is the `raw_buf_list` process-lifetime owner contract, and trigger is a later raw-buffer/list owner tier. Candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note recorded in `current/OWNERSHIP_RELEASE.md`; candidate 2 is not closed and candidate 3 root-drop implementation has not started. Fixed-input output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) with `OUTCOME T-C3=not met`; `F049` and `F070` remain `carried` with historical k1 and k18 through k25 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K25a`, `K25b`, `K25c`, and `K25d` cover the increment.


The `talma_k26` tier is the borrow-signature list backing and state release tier. It rotates `talma_k25` into retained `tiers/talma_k25/` (82 files, copy identity 82/82, 82 pinned sha256 rows; the repository holds 79 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `borrow.talma`, and `current/src/compiler.talma`): `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`) frees the original borrow-signature list backing block and state cell in `sortBorrowSigs` after `sigArrToList` returns and the returned list backing block and state cell in `freeBorrowSigs` after the entry and mask walk; `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k25/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k26_release.py` (emitting `K26 RELEASE OK`) and `current/test/k26_release_policy.py` (emitting `K26 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359822 bytes sha256 `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`; immediate-parent fixed point from `tiers/talma_k25/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358424 bytes sha256 `fbfbd1d699c7b954f92f3dce0718dafdfc300201eb0f5a878568e689238db861`. Parent k25 self-compile heap totals are `malloc=2484236 free=11714 live=2472522 requested_bytes=89395592 freed_requested_bytes=7771896 live_requested_bytes=81623696` with rows `listNew` 193455/5749512 and `listGrow` 7365/2074176; child k26 self-compile heap totals are `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544 freed_requested_bytes=7798112 live_requested_bytes=81628432` with rows `listNew` 193544/5742432 and `listGrow` 7364/2057792. Cross-pairs are x1 `malloc=2484236 free=11718 live=2472518 requested_bytes=89395592 freed_requested_bytes=7798112 live_requested_bytes=81597480` with rows 193452/5739680 and 7364/2057792 and x2 `malloc=2485215 free=11714 live=2473501 requested_bytes=89426544 freed_requested_bytes=7771896 live_requested_bytes=81654648` with rows 193547/5752264 and 7365/2074176. The isolated parent-source release and current-source release are both 4/26216; the three isolated good-versus-fault deltas are 4/26216 removed all, 2/16408 removed original, and 2/9808 removed returned; the two borrow-signature list backings and state cells no longer carry stale element pointers, and all three borrow caller rows remain at 0 blocks / 0 bytes. Fixed-input multi-compile releases 4 blocks / 536 bytes per cycle (listGrow 1/256, listNew 3/280 for 29 entries) with fault deltas 4/536 removed all, 2/280 removed original, and 2/256 removed returned, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`, and `OUTCOME T-C3=not met`. Fault compilers for removed all list frees, removed original free, removed returned free, double free, and free before last read fail as expected; the free-before-read Valgrind pin is 2446 errors from 3 contexts, the double-free fault reports 1/1, child k26 self-compile and child fixed-input Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs inside `captureRewriteDefns` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The remaining `raw_buf_list` debt stays open with owner the `raw_buf_list` process-lifetime owner contract and trigger a later raw-buffer/list owner tier. Candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k26 self-compile median 0.193663 s to 0.177332 s (`-8.43%`), peak RSS 118652 KiB to 113676 KiB, malloc 2496024 to 2485215, `self-compile free` 55 to 11718 (`+21205.45%`) under the single `self-compile free` exemption, live 2495969 to 2473497, and requested bytes 89471344 to 89426544, with no non-free metric above 10%; no compiler pass or translation rule changed. `F049` and `F070` remain `carried` with historical k1 and k18 through k26 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K26a`, `K26b`, `K26c`, and `K26d` cover the increment.

The `talma_k27` tier is the `readAll` result-tuple release tier. It rotates `talma_k26` into retained `tiers/talma_k26/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 80 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7`) frees the caller-owned raw 2-tuple result cell returned by `readAll` at `mlTryReadZ` and the stdin branch of `mlLoadProgram` after copying its scalar fields, and documents the caller-owns-return contract at both sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k26/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k27_release.py` (emitting `K27 RELEASE OK`) and `current/test/k27_release_policy.py` (emitting `K27 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359982 bytes sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`; immediate-parent fixed point from `tiers/talma_k26/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358584 bytes sha256 `f64b5b742e90f93144fa2711b21f0d31ab41414d42b0ff7fecbbfa30704bab5e`. Parent k26 self-compile heap totals are `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544 freed_requested_bytes=7798112 live_requested_bytes=81628432` with row `readAllGo` 19/304; child k27 self-compile heap totals are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584 freed_requested_bytes=7798448 live_requested_bytes=81672136` with `readAllGo` row 0/0. Cross-pairs are x1 `malloc=2485215 free=11737 live=2473478 requested_bytes=89426544 freed_requested_bytes=7798416 live_requested_bytes=81628128` with row 0/0 and x2 `malloc=2486446 free=11719 live=2474727 requested_bytes=89470584 freed_requested_bytes=7798144 live_requested_bytes=81672440` with row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304), and the isolated good-versus-fault deltas are 19/304 removed all, 19/304 removed file, and 0/0 removed stdin; the k26 `source_output_released` row `D$$cmp_2fbase$$readAllGo` 19/304 moves to 0 blocks / 0 bytes and family `source_output_released` moves to 0 blocks / 0 bytes. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault deltas 1/16 removed all, 1/16 removed file, and 0/0 removed stdin, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`. The stdin arm uses the good child compiler with `current/test/k14_select_probe.talma` on stdin and records stdin output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) with good-versus-fault output equality; the stdin `readAllGo` row is 0/0 for good, 1/16 for removed stdin, 1/16 for removed all, and 0/0 for removed file, with good-minus-fault delta 1/16 for removed stdin. Fault compilers for removed all frees, removed file-site free, removed stdin-site free, double free, and free before last read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/4, child k27 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the file-site release is exercised by the fixed input and the stdin site is covered by a separate stdin arm; no post-cleanup snapshot is added and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The benchmark host-row follow-up is fixed in k27: `benchmarks/compiler/run.sh` measures `/proc/loadavg` and `/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq` with `/proc/cpuinfo` `cpu MHz` fallback and emits both rows in the run that writes the record, with no manual post-edit; `current/COMPILER_BENCHMARK.md` was regenerated by the runner and the four host-row fault arms are covered by K27d; no finding row change is made. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k27 self-compile median 0.189790 s to 0.171655 s (`-9.56%`), peak RSS 119764 KiB to 114972 KiB, malloc 2497257 to 2486446, `self-compile free` 55 to 11738 (`+21241.82%`) under the single `self-compile free` exemption, live 2497202 to 2474708, and requested bytes 89515384 to 89470584, with no non-free metric above 10%; no compiler pass or translation rule changed. Remaining open debt: `transmutes` list and `ctNameCell` tuples, `loader_records` including `mlTryReadZ` 3-tuples and loader module/context records, the rest of `raw_buf_list`, the `vt` list, `raw_tuple_scratch`, `other_raw`, residual source buffer and other tuples, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Candidate 2 slice 2 (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. `F049` and `F070` remain `carried` with historical k1 and k18 through k27 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K27a`, `K27b`, `K27c`, and `K27d` cover the increment.

The `talma_k28` tier is the `mlTryReadZ` result-tuple release tier. It rotates `talma_k27` into retained `tiers/talma_k27/` (86 files, copy identity 86/86, 86 pinned sha256 rows; the repository holds 81 retained tiers), keeps 88 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`) frees the caller-owned raw 3-tuple `(found, len, src)` returned by `mlTryReadZ` at both consumer paths, freeing failed candidate tuples in `mlSearchRoots` before recursing and the successful or final tuple in `mlLoadModule` after copying `len` and `src` and before later use, with comments documenting the caller-owns-return contract at the definition and both consumer sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k27/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k28_release.py` (emitting `K28 RELEASE OK`) and `current/test/k28_release_policy.py` (emitting `K28 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1360245 bytes sha256 `fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`; immediate-parent fixed point from `tiers/talma_k27/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358847 bytes sha256 `b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5`. Parent k27 self-compile heap totals are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584 freed_requested_bytes=7798448 live_requested_bytes=81672136` with row `mlTryReadZ` 37/888 and `mlLoadProgram` 1/32; child k28 self-compile heap totals are `malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216` with `mlTryReadZ` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2486446 free=11775 live=2474671 requested_bytes=89470584 freed_requested_bytes=7799336 live_requested_bytes=81671248` with row 0/0 and x2 `malloc=2488148 free=11740 live=2476408 requested_bytes=89532712 freed_requested_bytes=7798608 live_requested_bytes=81734104` with row 37/888. The isolated parent-source release and current-source release are both 37 blocks / 888 bytes (compact 37/888); isolated good-versus-fault deltas are 37/888 removed all, 19/456 removed success-path, and 18/432 removed failed-path; the k27 `loader_records` row `D$$cmp_2floader$$mlTryReadZ` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuple remains 1/32 open debt. Fixed-input multi-compile releases 1 block / 24 bytes per cycle (compact 1/24) with fault deltas 1/24 removed all, 1/24 removed success-path, and 0/0 removed failed-path, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`. The stdin control uses the good child compiler with `current/test/k14_select_probe.talma` on stdin and records stdin output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) with good-versus-fault output equality; stdin `mlTryReadZ` rows are 0/0 good and 0/0 for all faults with delta 0/0, `readAllGo` is 0/0, and stdin is a control only because the stdin path does not call `mlTryReadZ`. Fault compilers for removed all frees, removed success-path free, removed failed-path free, double free, and free before last read fail as expected; double-free Valgrind pin is 19/2, free-before-read Valgrind pin is 38/6, child k28 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, k14 probe parent pin retains 21 errors from 5 contexts, and k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in the loader before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k28 self-compile median 0.188849 s to 0.172731 s (`-8.53%`), peak RSS 118652 KiB to 114784 KiB, malloc 2498963 to 2488148, `self-compile free` 55 to 11777 (`+21312.73%`) under the single `self-compile free` exemption, live 2498908 to 2476371, and requested bytes 89577512 to 89532712, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. Remaining open debt: `transmutes` list and `ctNameCell` tuples, `mlLoadProgram` 4-tuples, `mlAlloc` records, `mlPair` tuples, `mlLoadModule` return records, other loader records, the rest of `raw_buf_list`, the `vt` list, `raw_tuple_scratch`, `other_raw`, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. `F049` and `F070` remain `carried` with historical k1 and k18 through k28 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K28a`, `K28b`, `K28c`, and `K28d` cover the increment. `OUTCOME T-C3=not met`.

The `talma_k29` tier is the gate-cost reduction tier. It rotates `talma_k28` into retained `tiers/talma_k28/` (88 files, copy identity 88/88, 88 pinned sha256 rows; the repository holds 82 retained tiers), keeps 90 files in `current/`, and leaves 0 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`), `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k28/`, `current/frozen.clif` is unchanged seed 1360245 bytes sha256 `fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`, immediate-parent fixed point from `tiers/talma_k28/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358847 bytes sha256 `b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5`. The tier adds `current/GATE_COST.md` (timing record only, with instrument and conditions) and `current/test/k29_gate_cost_policy.py` (emitting `GATE COST POLICY OK`), and adds gate arms `K29a`, `K29b`, `K29c`, and `K29d`. The gate-cost mechanisms are `warm assembler target reuse` for O5b with scratch manifest provenance, a `bounded parallel release-runner group` for K24c, K25c, and K26c with deterministic output replay and child failure propagation, a `validated heap and multi-compile cache` with input-hash keys and sidecar report digest validation, and `immutable-report Valgrind pin reuse` verified by immutable tier and input hashes. In this tier no compiler pass or translation rule changed, `current/COMPILER_BENCHMARK.md` is unchanged, no new benchmark record or fixed input is added, no timing threshold is asserted, and no CI timing assertion is added. `F049` and `F070` remain `carried` with a k29 no-release statement, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, candidate 2 slice 2 stays deferred, and candidate 3 root-drop implementation has not started. `OUTCOME T-C3=not met`.

The `talma_k30` tier is the `mlLoadModule` label-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k29` into retained `tiers/talma_k29/` (90 files, copy identity 90/90, 90 pinned sha256 rows; the repository holds 83 retained tiers), keeps 92 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d`) frees the caller-frame raw 2-tuple `lab` in `mlLoadModule` once after copying `labelP` and `labelL` and before `mlDiagSet` and later uses, with the caller-owned module record and frame-owned label tuple contract documented at the definition and release point; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k29/`, and the tier adds `current/test/k30_release.py` (emitting `K30 RELEASE OK`) and `current/test/k30_release_policy.py` (emitting `K30 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360269 bytes sha256 `0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75`; immediate-parent fixed point from `tiers/talma_k29/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358871 bytes sha256 `f414c481c329734b1212c1f164736141a07094ccb5de94064d1a0a03ac8b0628`. Parent k29 self-compile heap totals are `malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216` with row `mlLoadModule` 19/304 and `mlLoadProgram` 1/32; child k30 self-compile heap totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with `mlLoadModule` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2488148 free=11796 live=2476352 requested_bytes=89532712 freed_requested_bytes=7799800 live_requested_bytes=81732912` with `mlLoadModule` row 0/0 and x2 `malloc=2489044 free=11777 live=2477267 requested_bytes=89567160 freed_requested_bytes=7799496 live_requested_bytes=81767664` with `mlLoadModule` row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304); isolated good-versus-fault deltas are 19/304 removed all, 1/16 removed direct-root only (1 block / 16 bytes), and 18/288 removed searched/import only (18 blocks / 288 bytes); the k29 `loader_records` row `D$$cmp_2floader$$mlLoadModule` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuples remain 1/32 and `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, other loader records, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault deltas 1/16 removed all, 1/16 removed direct-root, and 0/0 removed searched/import, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, `mlLoadModule` rows 0/0 for good and all faults, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call `mlLoadModule`. Fault compilers for removed all frees, removed direct-root free only, removed searched/import free only, double free, and free before read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/6, child k30 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k30 self-compile median 0.188042 s to 0.170889 s (`-9.12%`), peak RSS 118652 KiB to 114720 KiB, malloc 2499860 to 2489044, `self-compile free` 55 to 11796 (`+21347.27%`) under the single `self-compile free` exemption, live 2499805 to 2477248, and requested bytes 89611960 to 89567160, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k30 gate-cost reduction adds a `bounded parallel doc-policy group` for K8d through K10d and K11d through K14d with deterministic output replay, child failure propagation, and fault counts carried through files, plus a `concurrency-safe policy cache`; the inherited k29 mechanisms remain intact (`warm assembler target reuse`, bounded K21c-K23c and K24c-K26c groups, validated heap and multi-compile cache, and immutable-report Valgrind pin reuse), and `current/GATE_COST.md` records the k30 timing arithmetic without a timing threshold. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k30 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K30a`, `K30b`, `K30c`, and `K30d` cover the increment. `OUTCOME T-C3=not met`.
