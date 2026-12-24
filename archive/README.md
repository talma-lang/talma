# Archive

The current tier is `talma_k20`, the candidate 1 buffer/list growth release tier. It rotates `talma_k19` into retained `tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; 73 previous retained tiers in the current map), keeps 71 files in `current/`, changes only `current/lib/cmp/base.talma` (sha256 `3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`) among `current/src/compiler.talma` and the 19 `current/lib/cmp/*.talma` modules under the base-only source allowlist, and adds `current/OWNERSHIP_RELEASE.md`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, and `current/test/k20_growth_policy.py` (emitting `K20 GROWTH POLICY OK`). `current/frozen.clif` is 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; the immediate-parent fixed point from `tiers/talma_k19/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1350580 bytes sha256 `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92` and `clif_B == clif_C == current/frozen.clif`; both fixed-point protocols are recorded distinctly. Candidate 1 frees old backing blocks in `bufGrow` and `listGrow`; the raw-alias audit finds 24 `bufData`, 19 `listData`, and 19 `bufPushBytes` sites with 0 live-alias and 0 source-alias sites; the growth fixture moves parent k19 from malloc=26 free=0 live=26 to child k20 malloc=26 free=12 live=14, and a fault compiler with the two free calls removed fails. Self-compile interposer evidence moves from parent k19 `malloc=2468649 free=56 live=2468593 requested_bytes=88864584 freed_requested_bytes=2240 live_requested_bytes=88862344` to child k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600`; same-source release is 9180 blocks and 3949664 bytes, current-source release is 9183 blocks and 3950016 bytes inside the candidate 1 bound. Fixed-input multi-compile cycles 0 and 6 move from live_delta=163014/live_bytes_delta=5925984 and free=0 to live_delta=162642/live_bytes_delta=5665440 and free=434 (43424 freed bytes per cycle), Valgrind stays at `63 errors from 5 contexts` on the compiler and 0 errors on the fixture, and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with k20 evidence while preserving historical k1/k18 text and source keys; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced, gate arms `K20a`, `K20b`, `K20c`, and `K20d` cover the increment, and no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The previous retained `talma_k19` tier is the target revision, carried debt, and multi-compile steady-state baseline tier. It rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k18/`, and adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py` (emitting `MULTI_COMPILE POLICY OK`), and `current/MULTI_COMPILE_BASELINE.md`. `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The replacement `T-C3` target requires compile-cycle steady-state with zero per-cycle growth in live blocks and live requested bytes, peak requested-byte and peak RSS stability against the recorded same-binary control spread, byte-identical cycle output, validity, positive allocation on every measured cycle, and enumerated persistent state; `T-C4` is removed from the active target table while its recorded not-met history stays in `docs/PERFORMANCE_PROGRESS.md`. The baseline report records `OUTCOME T-C3=not met` with live growth from 27169 to 163014 and live requested bytes from 987664 to 5925984, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, Valgrind `63 errors from 5 contexts`, and no target is marked met. `F049` and `F070` are `carried` open debt for the long-lived cleanup objective with reproducer pointers to `current/test/multi_compile_driver.talma`, `current/test/multi_compile.py`, and `current/MULTI_COMPILE_BASELINE.md`; `F079` remains resolved with `closure:3`, `rows=79` and `closure:3` are retained, and `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced. Gate arms `K19a`, `K19b`, `K19c`, and `K19d` cover the increment; target revision baseline commit `791eacca6a482a0f22971a2c8311e1f7ab39025a`; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k18` tier is the measurement and proposal tier for the `F049`/`F070` process-lifetime compiler-buffer tradeoff. It rotates `talma_k17` into retained `tiers/talma_k17/` (59 files, copy identity 59/59, 59 pinned sha256 rows; 71 previous retained tiers in the current map), keeps 62 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k17/`, and adds `current/BUFFER_RELEASE_PROPOSAL.md`, `current/test/heap_attribution.py`, and `current/test/buffer_release_policy.py` (emitting `BUFFER RELEASE POLICY OK`). `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The exit-heap baseline is malloc 2468649, free 56, live 2468593, requested bytes 88864584; the size-class and caller-symbol attribution partitions the live count and live requested bytes; `T-C3` requires freeing at least 2467593 live blocks for live at or below 1000 with malloc greater than free (total free at least 2467649), and `T-C4` at or above 3600000 free count cannot hold because free count cannot exceed malloc count and 3600000 exceeds measured malloc 2468649; neither target is marked met, the ownership constraints and at least four release candidate ladder entries are recorded, instrument limits and falsifier are recorded, and an explicit human decision request is recorded. Gate arms `K18a`, `K18b`, `K18c`, and `K18d` cover the increment; `F049` and `F070` carry the proposal pointer, measured baseline, instrument limits, falsifier, and open decision request; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK` and `BUFFER RELEASE POLICY OK` are enforced; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k17` tier is the record-only fixed-input compiler instruction cost instrument using single-event `perf stat -e instructions:u` (`current/test/perf_instructions.py`, record `current/INSTRUCTION_COST.md`, checker `current/test/instruction_cost_policy.py` emitting `INSTRUCTION COST POLICY OK`), preserving the `AGPL-3.0-only` license statement and leaving `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k16/`: it rotates `talma_k16` into retained `tiers/talma_k16/` (56 files, copy identity 56/56, 56 pinned sha256 rows; 70 previous retained tiers in the current map), keeps 59 files in `current/`, keeps `current/frozen.clif` at 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged), and adds gate arms `K17a`, `K17b`, `K17c`, and `K17d`. The first `talma_k16` transition measurement is record-only, not a gate, and asserts no timing threshold and no CI timing assertion: old median `3646226141` instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), same-binary control spread `0.000001%`, emitted CLIF `clif_A != clif_B` so the delta is not emission-neutral; beside the k16 wall delta `0.193249` s to `0.177639` s (`-8.08%`). `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, the `F049`/`F070` process-lifetime tradeoff is unchanged, and `LICENSE POLICY OK` remains enforced.

The previous retained `talma_k16` tier is the bounded compiler RC ownership closure for unbound owned drop-tracked argument temporaries passed to borrow-classified parameters, resolving `F079` (`closure:3`) and preserving the `AGPL-3.0-only` license statement: it rotates `talma_k14` into retained `tiers/talma_k14/` (54 files, copy identity 54/54; 69 previous retained tiers in the current map), keeps 56 files in `current/`, changes only `current/lib/cmp/rc.talma` (sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`) and `current/lib/cmp/borrow.talma` (sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k14/`, adds `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, regenerates `current/frozen.clif` to 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` from parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), records fixed-point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K16a`, `K16b`, `K16c`, and `K16d`. `F079` is resolved in `talma_k16` by the `compiler/RC ownership tier`: before-failing `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1 blocks`, after-passing `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output, and fire-on-fault `K16b`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) remain recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k14` and earlier records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

The previous retained `talma_k14` tier was the bounded compiler branchless select lowering for pure scalar value-position conditionals on `main` baseline `f25418a9b84b75246e45baef16e42c952beddbc8` (PR #15 `Add AGPL-3.0-only license and project intent statement`), preserving the `AGPL-3.0-only` license statement and keeping the compiler source, seed, probe bytes, and measurements unchanged from `7bd8885e94fa6da219506120473cdc637c6648e9`: it rotates `talma_k13` into retained `tiers/talma_k13/` (52 files, copy identity 52/52; 68 previous retained tiers in the current map), keeps 54 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and `current/lib/cmp/bytes.talma` (sha256 `468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k14_select_probe.talma` and `current/test/license_policy.py` (sha256 `2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`), regenerates `current/frozen.clif` to 1338739 bytes with sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` from parent seed `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K14a`, `K14b`, `K14c`, and `K14d`, with `K14d` including the enforced `AGPL-3.0-only` license policy checker emitting `LICENSE POLICY OK`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k13`, `talma_k12`, and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

The previous retained `talma_k13` tier was the bounded compiler masked byte-load peephole: it rotated `talma_k12` into retained `tiers/talma_k12/` (51 files, copy identity 51/51; 67 previous retained tiers in the current map), keeps 52 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and `current/lib/cmp/bytes.talma` (sha256 `6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k13_byte_mask_probe.talma`, regenerates `current/frozen.clif` to 1327650 bytes with sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a` from parent seed `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K13a`, `K13b`, `K13c`, and `K13d`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k12` and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

## Root layout

The repository root keeps the live roots and supporting directories
`.github/`, `archive/`, `arcs/`, `assembler/`, `benchmarks/`, `collections/`,
`current/`, `docs/`, `platform/`, `stdlib/`, `tiers/`, and `tools/`, plus the
root files `README.md`, `BENCHMARKS.md`, `STATE.md`, `DESIGN.md`, `BASELINE.md`,
`LICENSE`, `talma_build.sh`, `rust-toolchain.toml`, and `.gitignore`.

- `current/` holds the current tier (`talma_k20`, 71 files): `current/src/compiler.talma`, `current/lib/cmp/`, `current/frozen.clif`, `current/check-step.sh`, `current/check-docs.sh`, `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/COMPILER_BENCHMARK.md`, `current/BOTTLENECK_RESULTS.md`, `current/BUFFER_RELEASE_PROPOSAL.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/OWNERSHIP_RELEASE.md`, `current/test/heap_attribution.py`, `current/test/buffer_release_policy.py`, `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py`, `current/test/f079_buffer_rebuild_drop.talma`, `current/test/f079_buffer_rebuild_control.talma`, `current/test/k14_select_probe.talma`, `current/test/k13_byte_mask_probe.talma`, `current/test/k12_inline_probe.talma`, `current/test/k11_inline_probe.talma`, `current/test/k10_dir_walk_probe.talma`, `current/test/k9_compiler_probe.talma`, `current/test/k8_compiler_probe.talma`, `current/test/dir_walk_extended.py`, the `F078` fixtures, and `current/test/` including `current/test/milestone_policy.py`, `current/test/license_policy.py`, `current/test/instruction_cost_policy.py`, `current/test/perf_instructions.py`, `current/test/bottleneck_policy.py`, and `current/test/workload_benchmark_policy.py`; retained `tiers/talma_k19/` holds 67 files with copy identity 67/67, 67 pinned sha256 rows, retained `tiers/talma_k18/` holds 62 files with copy identity 62/62, 62 pinned sha256 rows, retained `tiers/talma_k17/` holds 59 files with copy identity 59/59, 59 pinned sha256 rows, retained `tiers/talma_k16/` holds 56 files with copy identity 56/56, retained `tiers/talma_k14/` holds 54 files with copy identity 54/54, retained `tiers/talma_k13/` holds 52 files with copy identity 52/52, retained `tiers/talma_k12/` holds 51 files with copy identity 51/51, retained `tiers/talma_k11/` holds 50 files with copy identity 50/50, retained `tiers/talma_k10/` holds 49 files with copy identity 49/49, the previous retained `tiers/talma_k9/` held 48 files with copy identity 48/48, the previous retained `tiers/talma_k8/` held 47 files with copy identity 47/47, and the map holds 73 previous retained tiers.
- The previous `talma_k8` tier snapshot held 47 files: `talma_k8/PROPOSAL.md`,
  `talma_k8/FREEZE_READINESS.md`, `talma_k8/BOTTLENECK_RESULTS.md`,
  `talma_k8/test/k8_compiler_probe.talma`, `talma_k8/test/dir_walk_extended.py`,
  the `F078` fixtures, and `talma_k8/test/` including
  `talma_k8/test/milestone_policy.py`, `talma_k8/test/bottleneck_policy.py`,
  and `talma_k8/test/workload_benchmark_policy.py`; at that freeze `tiers/` had
  62 previous retained tiers and retained `tiers/talma_k7/` held 45 files with
  copy identity 45/45.
- `tiers/` holds the 73 previous retained tiers, including `tiers/talma_k19/`, `tiers/talma_k18/`, `tiers/talma_k17/`, `tiers/talma_k16/`, `tiers/talma_k14/`, `tiers/talma_k13/`, `tiers/talma_k12/`, `tiers/talma_k11/`, `tiers/talma_k10/`, `tiers/talma_k9/`, `tiers/talma_k8/`, `tiers/talma_k7/`, `tiers/talma_k6/`, `tiers/talma_k5/`, `tiers/talma_k4/`, `tiers/talma_k3/`, `tiers/talma_k2/`, and `tiers/talma_k1/`: `tiers/talma_s1` through
  `tiers/talma_s4`, `tiers/talma_m1` through `tiers/talma_m8`, `tiers/talma_c1`
  through `tiers/talma_c7`, `tiers/talma_o1` through `tiers/talma_o6`,
  `tiers/talma_r1`, `tiers/talma_r2`, `tiers/talma_r3`, `tiers/talma_r4`,
  `tiers/talma_r5`, `tiers/talma_r6`, `tiers/talma_r7`, `tiers/talma_r8`,
  `tiers/talma_r10`, `tiers/talma_x1`, `tiers/talma_l1`, `tiers/talma_x2`,
  `tiers/talma_x3`, `tiers/talma_x4`, `tiers/talma_x5`, `tiers/talma_x6`,
  `tiers/talma_x7`, `tiers/talma_d1`, `tiers/talma_h1`, `tiers/talma_h2`,
  `tiers/talma_h3`, `tiers/talma_k1`, `tiers/talma_k2`, `tiers/talma_k3`, `tiers/talma_k4`, the gate-referenced
  historical tiers `tiers/talma_tier16i`, `tiers/talma_tier16k`,
  `tiers/talma_tier17`, `tiers/talma_tier18`, `tiers/talma_tier21`,
  `tiers/talma_tier22`, and `tiers/talma_tier23`, and the polymorphism tiers
  `tiers/talma_p1a` and `tiers/talma_p1b`, with their records, gates, seeds,
  and sources.
- Live library and benchmark roots are `stdlib/`, `collections/`, `platform/`,
  and `benchmarks/`, including `benchmarks/workloads/`.
- Arc records and decision workspaces live under `arcs/`: `arcs/compiler/`,
  `arcs/prereqs/`, `arcs/strings/`, `arcs/surface/`, and `arcs/closure/`
  (`arcs/closure/ARC-PROPOSAL.md` and `arcs/closure/ARC-AMENDMENT.md`).
- `talma_k10` milestone records: The previous retained `talma_k10` tier was the bounded stdlib direct-load/store path/dir/stat tier: it rotated `talma_k9` into retained `tiers/talma_k9/` (48 files, copy identity 48/48; 64 previous retained tiers at its freeze), kept 49 files in its frozen tree with compiler source and seed byte-identical to `tiers/talma_k9/`, changed only `stdlib/lib/std/dir.talma`, `stdlib/lib/std/path.talma`, and `stdlib/lib/std/stat.talma`, added `current/test/k10_dir_walk_probe.talma`, and added gate arms `K10a`, `K10b`, `K10c`, and `K10d`; target outcomes `T-W2`, `T-D1`, and `T-D2` met and `T-D3` not met with gap, owner, trigger, and falsifier in `docs/PERFORMANCE_PROGRESS.md`. The previous `talma_k9` milestone records: `talma_k9` is the bounded compiler hot-accessor and call-overhead reduction tier: it rotates `talma_k8` into retained `tiers/talma_k8/` (47 files, copy identity 47/47; 63 previous retained tiers in the map at its freeze), changes the four compiler modules `current/lib/cmp/base.talma`, `current/lib/cmp/borrow.talma`, `current/lib/cmp/reuse.talma`, and `current/lib/cmp/types.talma`, regenerates `current/frozen.clif` to 1281727 bytes with sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, adds `current/test/k9_compiler_probe.talma`, updates `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K9a`, `K9b`, `K9c`, and `K9d`. It kept the tier tree at 48 files, records target outcomes `T-C1` met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime tradeoff, asserts no timing threshold, adds no CI timing assertion, and leaves `F079` open with the seven `talma_k6` rows resolved.
- `talma_k8` milestone records: `docs/PERFORMANCE_MILESTONE.md`,
  `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_PROGRESS.md`, static
  checker `current/test/milestone_policy.py` with `MILESTONE POLICY OK`, gate
  arms `K8a`, `K8b`, `K8c`, `K8d`, no timing threshold, no CI timing assertion,
  no performance improvement claim, 47 files at its freeze, 62 previous retained
  tiers, retained `tiers/talma_k7/` 45 files copy identity 45/45, target
  outcomes `T-C1` not met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met
  with the process-lifetime tradeoff, and seed 1278610 bytes sha256
  `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`.
- Previous `talma_k7` milestone records: `docs/PERFORMANCE_MILESTONE.md` and
  `docs/PERFORMANCE_BASELINE.md`, static checker
  `current/test/milestone_policy.py` with `MILESTONE POLICY OK`, gate arms
  `K7a`, `K7b`, `K7c`, `K7d`, no timing threshold, no performance improvement
  claim, 45 files at its freeze, 61 previous retained tiers, and retained
  `tiers/talma_k6/` 44 files copy identity 44/44.
- Supporting paths are `assembler/`, `docs/`, `tools/`, `.github/`, and the
  archive.

The current gate is `bash current/check-step.sh`; the current measurement and proposal tier is `current/` (`talma_k20`, 71 files, retained `tiers/talma_k19/` 67 files copy identity 67/67, retained `tiers/talma_k18/` 62 files copy identity 62/62, retained `tiers/talma_k17/` 59 files copy identity 59/59, retained `tiers/talma_k16/` 56 files copy identity 56/56, retained `tiers/talma_k14/` 54 files copy identity 54/54, retained `tiers/talma_k13/` 52 files copy identity 52/52, retained `tiers/talma_k12/` 51 files copy identity 51/51, retained `tiers/talma_k11/` 50 files copy identity 50/50, retained `tiers/talma_k10/` 49 files copy identity 49/49, 73 previous retained tiers, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/PERFORMANCE_PROGRESS.md`, `current/test/milestone_policy.py` with `MILESTONE POLICY OK`, `current/test/license_policy.py` with `LICENSE POLICY OK`, current gate arms `K20a`, `K20b`, `K20c`, `K20d`, previous retained gate arms `K19a`, `K19b`, `K19c`, `K19d`, previous retained gate arms `K18a`, `K18b`, `K18c`, `K18d`, previous retained gate arms `K17a`, `K17b`, `K17c`, `K17d`, previous retained gate arms `K16a`, `K16b`, `K16c`, `K16d`, `K14a`, `K14b`, `K14c`, `K14d`, no timing threshold, no CI timing assertion, no performance improvement claim, and seed 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; the previous retained `talma_k14` bounded compiler branchless select lowering tier had 54 files, 68 previous retained tiers at its freeze, and seed 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`). The previous bounded stdlib tier was `tiers/talma_k10/` (`talma_k10`, 49 files, bound `tiers/talma_k9/` 48 files copy identity 48/48, 64 previous retained tiers at its freeze, gate arms `K10a`, `K10b`, `K10c`, `K10d`). The previous bounded compiler hot-accessor and call-overhead reduction tier was `current/` (`talma_k9`, 48 files, bound `tiers/talma_k8/` 47 files copy identity 47/47, 63 previous retained tiers, gate arms `K9a`, `K9b`, `K9c`, `K9d`). The previous bounded compiler buffer/list tier was `current/` (`talma_k8`, 47 files, bound `tiers/talma_k7/` 45 files copy identity 45/45, 62 previous retained tiers, gate arms `K8a`, `K8b`, `K8c`, `K8d`, and seed 1278610 bytes sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`). The previous pre-application performance milestone proposal and baseline record tier was `talma_k7` (45 files, 61 previous retained tiers, retained `tiers/talma_k6/` 44 files copy identity 44/44, gate arms `K7a`, `K7b`, `K7c`, `K7d`, and seed 1277522 bytes sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`). The previous bottleneck measurement and closure record tier is `current/` (`talma_k6`, 44 files, records `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/COMPILER_BENCHMARK.md`, `current/BOTTLENECK_RESULTS.md`, and `current/INSTRUCTION_COST.md`, `arcs/closure/ARC-CLOSURE.md`, retained `tiers/talma_k5/` 42 files copy identity 42/42, 60 previous retained tiers at its freeze, gate arms `K6a`, `K6b`, `K6c`, `K6d`, `current/test/bottleneck_policy.py`, resolved re-justified `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, `F074`, and seed 1277522 bytes sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`). The retained compiler RC/drop-placement closure tier is `tiers/talma_k5/` (`talma_k5`, 42 files,
`current/check-step.sh`, records `current/PROPOSAL.md`,
`current/FREEZE_READINESS.md`, and `current/COMPILER_BENCHMARK.md`) with
`arcs/closure/ARC-AMENDMENT.md`, resolved finding `F078` (`closure:2`), gate
arms `K5a`, `K5b`, `K5c`, a change limited to `current/lib/cmp/borrow.talma`,
and a current seed of 1277522 bytes (sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`) with
`F008`/`F029` one-cell `Stat` measurement/re-justification deferred to
`talma_k6`. Retained `tiers/talma_k4/` is the tool-shaped pre-tool benchmark
corpus tier (`talma_k4`, records `tiers/talma_k4/PROPOSAL.md`,
`tiers/talma_k4/FREEZE_READINESS.md`, and
`tiers/talma_k4/COMPILER_BENCHMARK.md`, 40 files at its freeze, copy identity 40/40; the 58 previous retained tiers count is recorded in retained
`tiers/talma_k4/` records) with the
closure arc proposal `arcs/closure/ARC-PROPOSAL.md`, resolved findings `F037`
and `F051`, gate arms `K4a`, `K4b`, `K4c`, `K4d`, no compiler source, loader,
or seed change (copy identity 20/20, seed delta 0), and retained seed
`tiers/talma_k4/frozen.clif` of 1275431 bytes (sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`), identical
to retained `tiers/talma_k3/frozen.clif`. Retained `tiers/talma_k3/` is the
literal, tuple, and F3 defect closure tier (`talma_k3`, records
`tiers/talma_k3/PROPOSAL.md`, `tiers/talma_k3/FREEZE_READINESS.md`, and
`tiers/talma_k3/COMPILER_BENCHMARK.md`) with resolved findings `F069`, `F077`,
`F013`, and `F061` and gate arms `K3a`-`K3f`; retained `tiers/talma_k3/` (39
files), `tiers/talma_k2/`, and `tiers/talma_k1/` stay recorded; the retained
`talma_k2` tier records
resolved findings `F020`, `F027`, `F045`, and `F065`, gate arms `K2a`-`K2f`,
and seed 1266105 bytes sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`; the
historical 56 previous retained tiers count stays in retained tier records; retained `tiers/talma_k3/` keeps the 57 previous retained tiers count; the
retained compiler-performance
baseline tier is `tiers/talma_h3/` with protocol and record under
`benchmarks/compiler/`, the retained repository hygiene, findings register, and
root hygiene tier is `tiers/talma_h2/`, the tracked register is
`docs/FINDINGS.md`, and the phase-1 item-4 surface decision record is
`arcs/surface/SURFACE-DECISION.md`. Retained tier records include
`tiers/talma_h3` (`tiers/talma_h3/check-step.sh`),
`tiers/talma_h2` (`tiers/talma_h2/check-step.sh`),
`tiers/talma_h1` (`tiers/talma_h1/check-step.sh`), `tiers/talma_d1`
(`tiers/talma_d1/check-step.sh`), `tiers/talma_x7`
(`tiers/talma_x7/check-step.sh`), `tiers/talma_x6`
(`tiers/talma_x6/check-step.sh`), `tiers/talma_x5`
(`tiers/talma_x5/check-step.sh`), `tiers/talma_x4`
(`tiers/talma_x4/check-step.sh`), `tiers/talma_x3`
(`tiers/talma_x3/check-step.sh`), `tiers/talma_x2`, `tiers/talma_l1`,
`tiers/talma_x1`, and `tiers/talma_r10`. Frozen historical records may retain
old root-relative path strings.

## Relocation note

The live layout uses `current/` for the current tier, `tiers/` for the
59 previous retained tiers, `arcs/` for the remaining arc records and decision
workspaces, and the root library roots `stdlib/`, `collections/`, `platform/`,
and `benchmarks/`. When a new tier becomes current, the old `current/` is
renamed to `tiers/<tier-name>/` and the new tier becomes `current/`. Earlier
relocations are recorded in the mapping tables below; those tables map paths
that moved to `archive/` and `docs/history/` and are not the current tier
relocation table.

## Archived tiers

Each directory moved with `git mv` from the repository root to
`archive/tiers/<same-name>`:

| old path | new path |
|---|---|
| `talma_tier1/` | `archive/tiers/talma_tier1/` |
| `talma_tier2/` | `archive/tiers/talma_tier2/` |
| `talma_tier3/` | `archive/tiers/talma_tier3/` |
| `talma_tier4/` | `archive/tiers/talma_tier4/` |
| `talma_tier5a/` | `archive/tiers/talma_tier5a/` |
| `talma_tier5b/` | `archive/tiers/talma_tier5b/` |
| `talma_tier5c/` | `archive/tiers/talma_tier5c/` |
| `talma_tier6/` | `archive/tiers/talma_tier6/` |
| `talma_tier7/` | `archive/tiers/talma_tier7/` |
| `talma_tier8/` | `archive/tiers/talma_tier8/` |
| `talma_tier9/` | `archive/tiers/talma_tier9/` |
| `talma_tier10a/` | `archive/tiers/talma_tier10a/` |
| `talma_tier10b1/` | `archive/tiers/talma_tier10b1/` |
| `talma_tier10b2a/` | `archive/tiers/talma_tier10b2a/` |
| `talma_tier10b2b/` | `archive/tiers/talma_tier10b2b/` |
| `talma_tier11/` | `archive/tiers/talma_tier11/` |
| `talma_tier12/` | `archive/tiers/talma_tier12/` |
| `talma_tier13/` | `archive/tiers/talma_tier13/` |
| `talma_tier14/` | `archive/tiers/talma_tier14/` |
| `talma_tier14a/` | `archive/tiers/talma_tier14a/` |
| `talma_tier14b/` | `archive/tiers/talma_tier14b/` |
| `talma_tier15/` | `archive/tiers/talma_tier15/` |
| `talma_tier16a/` | `archive/tiers/talma_tier16a/` |
| `talma_tier16c/` | `archive/tiers/talma_tier16c/` |
| `talma_tier16d/` | `archive/tiers/talma_tier16d/` |
| `talma_tier16e/` | `archive/tiers/talma_tier16e/` |
| `talma_tier16f/` | `archive/tiers/talma_tier16f/` |
| `talma_tier16g/` | `archive/tiers/talma_tier16g/` |
| `talma_tier16h/` | `archive/tiers/talma_tier16h/` |
| `talma_tier16j/` | `archive/tiers/talma_tier16j/` |
| `talma_tier16l/` | `archive/tiers/talma_tier16l/` |
| `talma_tier19/` | `archive/tiers/talma_tier19/` |
| `talma_tier20/` | `archive/tiers/talma_tier20/` |

## Archived parked arcs

Each directory moved with `git mv` from the repository root to
`archive/arcs/<same-name>`:

| old path | new path |
|---|---|
| `talma_p1/` | `archive/arcs/talma_p1/` |
| `talma_p2/` | `archive/arcs/talma_p2/` |
| `talma_probe_churn/` | `archive/arcs/talma_probe_churn/` |

## Historical documentation

Each file moved with `git mv` from `docs/` to `docs/history/`:

| old path | new path |
|---|---|
| `docs/CAPABILITY_MATRIX.md` | `docs/history/CAPABILITY_MATRIX.md` |
| `docs/PERCEUS_RC_ARC_ROADMAP.md` | `docs/history/PERCEUS_RC_ARC_ROADMAP.md` |
| `docs/POLYMORPHISM_ARC_PLAN.md` | `docs/history/POLYMORPHISM_ARC_PLAN.md` |
| `docs/RUMIL_READINESS_ROADMAP.md` | `docs/history/RUMIL_READINESS_ROADMAP.md` |
| `docs/VALUE_REPRESENTATION_ARC_PLAN.md` | `docs/history/VALUE_REPRESENTATION_ARC_PLAN.md` |
| `docs/T24_UNROLL_DEPTH_SCOPE.md` | `docs/history/T24_UNROLL_DEPTH_SCOPE.md` |
| `docs/journey/` | `docs/history/journey/` |

## Path references and future moves

`git mv` preserves file history. Archived documents and historical prose may
refer to old root-relative paths; the tables above map every moved path.

Moving a gate-referenced tier or changing its path requires a separate
path-update plan and gate re-verification. Do not change those paths as part of
a documentation move.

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
