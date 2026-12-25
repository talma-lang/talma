# Talma

Talma is a small, self-hosting functional programming language. It combines deterministic compiler-managed reference counting, stack-safe tail calls, inspectable algebraic data types, and direct native code generation through Cranelift into self-contained binaries with no runtime.

Memory management uses compile-time reference-count elision and conservative static in-place reuse under a compile-time gate; the reuse contract is in `arcs/prereqs/OWNERSHIP-MODEL.md` §5 and measured fire/non-fire results are in `tiers/talma_r8/RESULTS.md`. No general reuse or performance claim is made.

The current focus is compiler and library performance: close the remaining carried leak and bottleneck findings, then meet a measured pre-application performance milestone before downstream tools begin. The downstream command-line data tools (`bdu`, `bfd`, `bjq`, `bgrep`) are planned as separate repositories; the tool family is a practical target, not a definition of the language.

## Start here

> **License and project intent.** Talma is released under the GNU Affero General Public License v3.0 only (`AGPL-3.0-only`). The project is deliberately transparent and aims to advance in a community-friendly way. Contributions are welcome, even though the contribution process is not yet formally documented; if you want to contribute, open an issue or contact the maintainer so we can coordinate. We do not condone monopolistic practices, or the use of this project to restrict access to knowledge, tooling, or research. This statement records project values and does not modify the AGPL-3.0-only license terms.

- [Start here](docs/START_HERE.md): project overview, current status, and reading path.
- [Tier map](docs/TIERS.md): how the `tiers/` and `arcs/` directories relate to the tier ladder and current gate.
- [Documentation index](docs/INDEX.md): the full map of plans, closure records, measurements, and tier records.
- [Language plan](docs/TOOL_LANGUAGE_PLAN.md), [tracked findings](docs/FINDINGS.md), [provenance](docs/PROVENANCE.md).

The repository root keeps the gate entrypoints and supporting directories. Tier directories live under `tiers/`, active arc workspaces under `arcs/`, and historical material under `archive/`; most tier directories are frozen records from completed tiers. The current correctness gate is `bash current/check-step.sh`, and the static check is `bash current/check-docs.sh`. See [docs/TIERS.md](docs/TIERS.md) for the map.

## Source and architecture

- Current compiler source: `current/src/compiler.talma`, with compiler modules in `current/lib/cmp/`.
- Live library and measurement roots: `stdlib/lib/std/`, `collections/lib/std/`, `platform/lib/`, and `benchmarks/`.
- Contributor guide: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) lists the compiler modules, module ranks, and library roots.
- Compiler closure record: `arcs/compiler/ARC-CLOSURE.md`.
- Module manifest: `tiers/talma_x1/test/module_manifest.tsv`.
- Compiler inventory: `tiers/talma_r8/COMPILER-INVENTORY.md`.
- Tier rotation: when a new tier becomes current, the old `current/` is renamed to `tiers/<tier-name>/` and the new tier becomes `current/`.

## Current state

The current tier is `talma_k21`, the output and source-buffer release tier. It rotates `talma_k20` into retained `tiers/talma_k20/` (71 files, copy identity 71/71, 71 pinned sha256 rows; 74 previous retained tiers in the repository), keeps 73 files in `current/`, changes exactly `current/src/compiler.talma` (sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), `current/lib/cmp/loader.talma` (sha256 `51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`) among the compiler source (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `src/compiler.talma`), the other 16 modules are byte-identical to `tiers/talma_k20/`), and adds `current/test/k21_release.py` and `current/test/k21_release_policy.py` (emitting `K21 RELEASE POLICY OK`) plus the k21 section of `current/OWNERSHIP_RELEASE.md`. `current/frozen.clif` is 1354548 bytes sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`; the immediate-parent fixed point from `tiers/talma_k20/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1353150 bytes sha256 `af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585` and `clif_B == clif_C == current/frozen.clif`. The output buffer state cell and final backing block are released by `mlFreeOutputBuffer` after the terminal write, the final source buffers and loader source list are released by `mlFreeSourceBuffers`, and `readAllGo` frees each abandoned growth buffer. Child-minus-all-removed self-compile release is 26 blocks and 3735856 bytes, with output 2 blocks and 2097176 bytes and source-side 24 blocks and 1638680 bytes; self-compile interposer totals move from parent k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600` to child k21 `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216 freed_requested_bytes=7688592 live_requested_bytes=81388624`. Fixed-input multi-compile releases 5 blocks and 98416 bytes per cycle, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), Valgrind `63 errors from 5 contexts`, and `OUTCOME T-C3=not met`. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k21 self-compile median 0.185792 s to 0.171022 s (`-7.95%`) and `self-compile free` 55 to 9276 (`+16765.45%`) under the single `self-compile free` exemption. `F049` and `F070` remain `carried` with k21 evidence while preserving historical k1, k18, k19, and k20 text and source keys; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` are retained; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; gate arms `K21a`, `K21b`, `K21c`, and `K21d` cover the increment; no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The previous retained `talma_k20` tier is, the candidate 1 buffer/list growth release tier. It rotates `talma_k19` into retained `tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; 73 previous retained tiers in the current map), keeps 71 files in `current/`, changes only `current/lib/cmp/base.talma` (sha256 `3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`) among `current/src/compiler.talma` and the 18 `current/lib/cmp/*.talma` modules under the base-only source allowlist, and adds `current/OWNERSHIP_RELEASE.md`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, and `current/test/k20_growth_policy.py` (emitting `K20 GROWTH POLICY OK`). `current/frozen.clif` is 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; the immediate-parent fixed point from `tiers/talma_k19/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1350580 bytes sha256 `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92` and `clif_B == clif_C == current/frozen.clif`; both fixed-point protocols are recorded distinctly. Candidate 1 frees old backing blocks in `bufGrow` and `listGrow`; the raw-alias audit finds 24 `bufData`, 19 `listData`, and 19 `bufPushBytes` sites with 0 live-alias and 0 source-alias sites; the growth fixture moves parent k19 from malloc=26 free=0 live=26 to child k20 malloc=26 free=12 live=14, and a fault compiler with the two free calls removed fails. Self-compile interposer evidence moves from parent k19 `malloc=2468649 free=56 live=2468593 requested_bytes=88864584 freed_requested_bytes=2240 live_requested_bytes=88862344` to child k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600`; same-source release is 9180 blocks and 3949664 bytes, current-source release is 9183 blocks and 3950016 bytes inside the candidate 1 bound. Fixed-input multi-compile cycles 0 and 6 move from live_delta=163014/live_bytes_delta=5925984 and free=0 to live_delta=162642/live_bytes_delta=5665440 and free=434 (43424 freed bytes per cycle), Valgrind stays at `63 errors from 5 contexts` on the compiler and 0 errors on the fixture, and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with k20 evidence while preserving historical k1/k18 text and source keys; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced, gate arms `K20a`, `K20b`, `K20c`, and `K20d` cover the increment, and no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The previous retained `talma_k19` tier is the target revision, carried debt, and multi-compile steady-state baseline tier. It rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k18/`, and adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py` (emitting `MULTI_COMPILE POLICY OK`), and `current/MULTI_COMPILE_BASELINE.md`. `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The replacement `T-C3` target requires compile-cycle steady-state with zero per-cycle growth in live blocks and live requested bytes, peak requested-byte and peak RSS stability against the recorded same-binary control spread, byte-identical cycle output, validity, positive allocation on every measured cycle, and enumerated persistent state; `T-C4` is removed from the active target table while its recorded not-met history stays in `docs/PERFORMANCE_PROGRESS.md`. The baseline report records `OUTCOME T-C3=not met` with live growth from 27169 to 163014 and live requested bytes from 987664 to 5925984, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, Valgrind `63 errors from 5 contexts`, and no target is marked met. `F049` and `F070` are `carried` open debt for the long-lived cleanup objective with reproducer pointers to `current/test/multi_compile_driver.talma`, `current/test/multi_compile.py`, and `current/MULTI_COMPILE_BASELINE.md`; `F079` remains resolved with `closure:3`, `rows=79` and `closure:3` are retained, and `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced. Gate arms `K19a`, `K19b`, `K19c`, and `K19d` cover the increment; target revision baseline commit `791eacca6a482a0f22971a2c8311e1f7ab39025a`; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k18` tier is the measurement and proposal tier for the `F049`/`F070` process-lifetime compiler-buffer tradeoff. It rotates `talma_k17` into retained `tiers/talma_k17/` (59 files, copy identity 59/59, 59 pinned sha256 rows; 71 previous retained tiers in the current map), keeps 62 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k17/`, and adds `current/BUFFER_RELEASE_PROPOSAL.md`, `current/test/heap_attribution.py`, and `current/test/buffer_release_policy.py` (emitting `BUFFER RELEASE POLICY OK`). `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The exit-heap baseline is malloc 2468649, free 56, live 2468593, requested bytes 88864584; the size-class and caller-symbol attribution partitions the live count and live requested bytes; `T-C3` requires freeing at least 2467593 live blocks for live at or below 1000 with malloc greater than free (total free at least 2467649), and `T-C4` at or above 3600000 free count cannot hold because free count cannot exceed malloc count and 3600000 exceeds measured malloc 2468649; neither target is marked met, the ownership constraints and at least four release candidate ladder entries are recorded, instrument limits and falsifier are recorded, and an explicit human decision request is recorded. Gate arms `K18a`, `K18b`, `K18c`, and `K18d` cover the increment; `F049` and `F070` carry the proposal pointer, measured baseline, instrument limits, falsifier, and open decision request; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK` and `BUFFER RELEASE POLICY OK` are enforced; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k17` tier is the record-only fixed-input compiler instruction cost instrument using single-event `perf stat -e instructions:u` (`current/test/perf_instructions.py`, record `current/INSTRUCTION_COST.md`, checker `current/test/instruction_cost_policy.py` emitting `INSTRUCTION COST POLICY OK`), preserving the `AGPL-3.0-only` license statement and leaving `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k16/`: it rotates `talma_k16` into retained `tiers/talma_k16/` (56 files, copy identity 56/56, 56 pinned sha256 rows; 70 previous retained tiers in the current map), keeps 59 files in `current/`, keeps `current/frozen.clif` at 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged), and adds gate arms `K17a`, `K17b`, `K17c`, and `K17d`. The first `talma_k16` transition measurement is record-only, not a gate, and asserts no timing threshold and no CI timing assertion: old median `3646226141` instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), same-binary control spread `0.000001%`, emitted CLIF `clif_A != clif_B` so the delta is not emission-neutral; beside the k16 wall delta `0.193249` s to `0.177639` s (`-8.08%`). `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, the `F049`/`F070` process-lifetime tradeoff is unchanged, and `LICENSE POLICY OK` remains enforced.

The previous retained `talma_k16` tier is the bounded compiler RC ownership closure for unbound owned drop-tracked argument temporaries passed to borrow-classified parameters, resolving `F079` (`closure:3`) and preserving the `AGPL-3.0-only` license statement: it rotates `talma_k14` into retained `tiers/talma_k14/` (54 files, copy identity 54/54; 69 previous retained tiers in the current map), keeps 56 files in `current/`, changes only `current/lib/cmp/rc.talma` (sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`) and `current/lib/cmp/borrow.talma` (sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k14/`, adds `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, regenerates `current/frozen.clif` to 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` from parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), records fixed-point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K16a`, `K16b`, `K16c`, and `K16d`. `F079` is resolved in `talma_k16` by the `compiler/RC ownership tier`: before-failing `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1 blocks`, after-passing `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output, and fire-on-fault `K16b`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) remain recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k14` and earlier records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

The previous retained `talma_k14` tier was the bounded compiler branchless select lowering for pure scalar value-position conditionals on `main` baseline `f25418a9b84b75246e45baef16e42c952beddbc8` (PR #15 `Add AGPL-3.0-only license and project intent statement`), preserving the `AGPL-3.0-only` license statement and keeping the compiler source, seed, probe bytes, and measurements unchanged from `7bd8885e94fa6da219506120473cdc637c6648e9`: it rotates `talma_k13` into retained `tiers/talma_k13/` (52 files, copy identity 52/52; 68 previous retained tiers in the current map), keeps 54 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and `current/lib/cmp/bytes.talma` (sha256 `468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k14_select_probe.talma` and `current/test/license_policy.py` (sha256 `2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`), regenerates `current/frozen.clif` to 1338739 bytes with sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` from parent seed `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K14a`, `K14b`, `K14c`, and `K14d`, with `K14d` including the enforced `AGPL-3.0-only` license policy checker emitting `LICENSE POLICY OK`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k13`, `talma_k12`, and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

The previous retained `talma_k13` tier was the bounded compiler masked byte-load peephole: it rotated `talma_k12` into retained `tiers/talma_k12/` (51 files, copy identity 51/51; 67 previous retained tiers in the current map), keeps 52 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and `current/lib/cmp/bytes.talma` (sha256 `6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k13_byte_mask_probe.talma`, regenerates `current/frozen.clif` to 1327650 bytes with sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a` from parent seed `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K13a`, `K13b`, `K13c`, and `K13d`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k12` and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

Talma is self-hosting and fixed-point checked. The previous retained `talma_k10` tier was the bounded stdlib direct-load/store path/dir/stat tier: it rotated `talma_k9` into retained `tiers/talma_k9/` (48 files, copy identity 48/48; 64 previous retained tiers at its freeze), kept 49 files in its frozen tree with compiler source and seed byte-identical to `tiers/talma_k9/` (copy identity 20/20, seed delta 0; seed 1281727 bytes, sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`), changed only `stdlib/lib/std/dir.talma`, `stdlib/lib/std/path.talma`, and `stdlib/lib/std/stat.talma`, added `current/test/k10_dir_walk_probe.talma`, updated `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_MILESTONE.md`, and added gate arms `K10a`, `K10b`, `K10c`, and `K10d`; target outcomes `T-W2`, `T-D1`, and `T-D2` met and `T-D3` not met with gap, owner, trigger, and falsifier recorded in `docs/PERFORMANCE_PROGRESS.md`, no timing threshold, and no CI timing assertion. The previous `talma_k9` is the bounded compiler hot-accessor and call-overhead reduction tier: it rotates `talma_k8` into retained `tiers/talma_k8/` (47 files, copy identity 47/47; 63 previous retained tiers in the map at its freeze), changes the four compiler modules `current/lib/cmp/base.talma`, `current/lib/cmp/borrow.talma`, `current/lib/cmp/reuse.talma`, and `current/lib/cmp/types.talma`, regenerates `current/frozen.clif` to 1281727 bytes with sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, adds `current/test/k9_compiler_probe.talma`, updates `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K9a`, `K9b`, `K9c`, and `K9d`. It kept the tier tree at 48 files, records target outcomes `T-C1` met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime tradeoff, asserts no timing threshold, adds no CI timing assertion, and leaves `F079` open with the seven `talma_k6` rows resolved. The previous `talma_k8` is the bounded compiler buffer/list allocation-reduction tier: it rotates `talma_k7` into retained `tiers/talma_k7/` (45 files, copy identity 45/45; 62 previous retained tiers in the map at its freeze), changes only `current/lib/cmp/base.talma` with minimal call-site adjustments in `current/lib/cmp/loader.talma` and `current/lib/cmp/prelude.talma`, regenerates `current/frozen.clif` to 1278610 bytes with sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`, adds `current/test/k8_compiler_probe.talma`, `current/test/dir_walk_extended.py`, and `docs/PERFORMANCE_PROGRESS.md`, updates `docs/PERFORMANCE_BASELINE.md` and `docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K8a`, `K8b`, `K8c`, and `K8d`. It kept the tier tree at 47 files, makes no new primitive or workload-source change, records target outcomes `T-C1` not met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime tradeoff, asserts no timing threshold, adds no CI timing assertion, and leaves `F079` open with the seven `talma_k6` rows resolved. The previous `talma_k7` tier is the pre-application performance milestone proposal and baseline record tier: it rotates `talma_k6` into retained `tiers/talma_k6/` (44 files, copy identity 44/44; 61 previous retained tiers in the map at its freeze), keeps compiler source and `current/frozen.clif` byte-identical to `tiers/talma_k6/` (copy identity 20/20, seed delta 0; seed 1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), adds `docs/PERFORMANCE_MILESTONE.md` and `docs/PERFORMANCE_BASELINE.md`, adds `current/test/milestone_policy.py` wired into `current/check-docs.sh` (`MILESTONE POLICY OK`), adds gate arms `K7a`, `K7b`, `K7c`, and `K7d`, kept the tier tree at 45 files, changes no compiler source, seed, or workload timing behavior, asserts no timing threshold and no performance improvement claim, and leaves `F079` open with the seven `talma_k6` rows resolved. The previous `talma_k6` tier is the bottleneck measurement and closure record tier: it rotates `talma_k5` into retained `tiers/talma_k5/` (42 files, copy identity 42/42; 60 previous retained tiers in the map at its freeze), keeps compiler source and `current/frozen.clif` byte-identical to `tiers/talma_k5/` (copy identity 20/20, seed delta 0; seed 1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), writes `current/BOTTLENECK_RESULTS.md` and `arcs/closure/ARC-CLOSURE.md`, resolves or re-justifies `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074` with recorded evidence, owner, trigger, reopen condition, falsifier, and smallest counterexample check, adds gate arms `K6a`, `K6b`, `K6c`, and `K6d` plus `current/test/bottleneck_policy.py`, kept the tier tree at 44 files, changes no compiler source, seed, or workload timing behavior, and asserts no timing threshold and no phase-2 tool claim. The previous tier `talma_k5`, the compiler RC/drop-placement closure tier that rotates `talma_k4` to retained `tiers/talma_k4/` (40 files, copy identity 40/40; 59 previous retained tiers in the current map), changes only `current/lib/cmp/borrow.talma` in the compiler source so dead-drop placement drops the original `statPath` binding as well as the incremented alias, regenerates `current/frozen.clif` to 1277522 bytes with sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`, adds `current/test/f078_stat_binding_drop.talma` and `current/test/f078_nested_let_control.talma`, records `F078` with source `closure:2` and status `resolved`, adds gate arms `K5a`, `K5b`, and `K5c`, and records `arcs/closure/ARC-AMENDMENT.md` splitting the bottleneck measurement and closure record stage to `talma_k6`. `F008` and `F029` stay `documented`; their one-cell `Stat` measurement/re-justification moves to `talma_k6`. Retained `tiers/talma_k4/` is the tool-shaped pre-tool benchmark corpus tier that rotates `talma_k3` to retained `tiers/talma_k3/` (39 files, 58 previous retained tiers), keeps every compiler source, loader, and seed byte-identical to `tiers/talma_k3/` (copy identity 20/20, seed delta 0; 40 files at its freeze; seed 1275431 bytes, sha256 `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`), adds the five committed pre-tool workloads under `benchmarks/workloads/` with Talma, C, and Rust peers, protocol, runner, and `benchmarks/workloads/RESULTS.md`, resolves `F037` and `F051` with recorded evidence, and adds gate arms `K4a`, `K4b`, `K4c`, `K4d` and the checker `current/test/workload_benchmark_policy.py`; retained records are `tiers/talma_k4/PROPOSAL.md`, `tiers/talma_k4/FREEZE_READINESS.md`, `tiers/talma_k4/COMPILER_BENCHMARK.md`, and `tiers/talma_k4/frozen.clif`. Retained `tiers/talma_k3/` is the literal, tuple, and F3 defect closure tier that rotates `talma_k2` to retained `tiers/talma_k2/`, fixes `bufPushDec` decimal formatting of `i64` min in `cmp/base` and the implicit `malloc` extern for compiler-synthesized tuple/data/closure allocation in `cmp/prelude`, resolves `F069`, `F077`, `F013`, and `F061` with before-failing and after-passing fixtures, interposer and Valgrind evidence, and gate arms `K3a`-`K3f`, and records the parent-versus-child compiler benchmark delta in `tiers/talma_k3/COMPILER_BENCHMARK.md`. Retained `tiers/talma_k2/` rotates `talma_k1` to retained `tiers/talma_k1/` and closed `F020`, `F027`, `F045`, and `F065` with gate arms `K2a`-`K2f` and seed 1266105 bytes sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`; `MFL 5 1 4`, `MFL 1 0 1`, `MFL 17 1 16`, and `MFL 17 17 0` stay recorded. The current correctness gate is `bash current/check-step.sh`; the current frozen seed is `current/frozen.clif` (1351978 bytes with sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`), the parent retained `talma_k14` seed is 1338739 bytes with sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`, the previous retained `talma_k13` seed is 1327650 bytes with sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`, the previous retained `talma_k12` seed is 1324308 bytes with sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`, the previous retained `talma_k10` seed was 1281727 bytes with sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, and the previous `talma_k8` seed is 1278610 bytes with sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`.

Phase 1 items 1–4 are complete. The `talma_k6` bottleneck measurement and closure record stage and the `talma_k7` pre-application performance proposal and baseline are recorded. The previous retained `talma_k14` compiler branchless select lowering increment, under the corrected blocking-wait/watchdog instrument, records `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met, and `T-W3`, `T-C3`, and `T-C4` not met with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k13`, `talma_k12`, and pre-correction polling-quantized outcomes are retained there as historical); the previous retained `talma_k13` compiler masked byte-load peephole increment recorded `T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met and `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met, while keeping the process-lifetime `F049`/`F070` tradeoff unchanged; the previous `talma_k10` bounded stdlib direct-load/store increment recorded `T-W2`, `T-D1`, and `T-D2` met, and `T-D3` not met with its gap, owner, trigger, and falsifier. The previous `talma_k9` bounded compiler hot-accessor and call-overhead reduction increment records `T-C1`, `T-C2`, and `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime `F049`/`F070` tradeoff. The previous `talma_k8` bounded compiler buffer/list increment records `T-C2` and `T-C5` met, `T-C1` not met with remaining gap, and `T-C3`/`T-C4` not met with the same tradeoff. Downstream `bdu`, `bfd`, `bjq`, and `bgrep` live in separate repositories and start after the milestone is recorded as met or an explicit recorded waiver names the unmet targets; phase 1 item 5 libraries and item 6 performance primitives enter only with a named consumer need and measurement. The phase-2 order `bdu`, `bfd`, `bjq`, `bgrep` is retained for the external repositories. No performance claim is made. The detailed state and links to closure records are in [docs/START_HERE.md](docs/START_HERE.md) and [docs/INDEX.md](docs/INDEX.md); the direction and deferred self-hosted tooling prerequisites are in [docs/TOOL_LANGUAGE_PLAN.md](docs/TOOL_LANGUAGE_PLAN.md).

## Build and run

Prerequisites: Rust 1.99.1 with `cargo` (pinned by `rust-toolchain.toml`) and `cc`.

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
( ulimit -v 4000000; assembler/target/release/talma_assembler current/frozen.clif M8.o )
cc -o M8 M8.o
```

Compile a root source file with `./M8` or the driver `talma_build.sh`; run the correctness gate with `bash current/check-step.sh` and the static check with `bash current/check-docs.sh`. The full build/run details are in [docs/START_HERE.md](docs/START_HERE.md) and the reference block below.

## Where documents live

The reading path starts at [docs/START_HERE.md](docs/START_HERE.md), [docs/TIERS.md](docs/TIERS.md), and [docs/INDEX.md](docs/INDEX.md). The full document inventory is kept in the reference block below and in [docs/INDEX.md](docs/INDEX.md).

## Repository layout

- `current/` holds the current tier (`talma_k26`, 84 files): `current/src/compiler.talma`, `current/lib/cmp/`, `current/frozen.clif`, `current/check-step.sh`, `current/check-docs.sh`, records `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/COMPILER_BENCHMARK.md`, `current/BOTTLENECK_RESULTS.md`, `current/INSTRUCTION_COST.md`, `current/BUFFER_RELEASE_PROPOSAL.md`, and `current/MULTI_COMPILE_BASELINE.md`, `current/OWNERSHIP_RELEASE.md`, fixtures including `current/test/f079_buffer_rebuild_drop.talma`, `current/test/f079_buffer_rebuild_control.talma`, `current/test/k14_select_probe.talma`, `current/test/k13_byte_mask_probe.talma`, `current/test/k12_inline_probe.talma`, `current/test/k11_inline_probe.talma`, `current/test/k10_dir_walk_probe.talma`, `current/test/k9_compiler_probe.talma`, `current/test/k8_compiler_probe.talma`, `current/test/f078_stat_binding_drop.talma`, and `current/test/f078_nested_let_control.talma`, tests including `current/test/dir_walk_extended.py`, `current/test/heap_attribution.py`, `current/test/buffer_release_policy.py`, `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, `current/test/k20_growth_policy.py`, `current/test/k21_release.py`, `current/test/k21_release_policy.py`, `current/test/k22_valgrind_triage.py`, `current/test/k22_valgrind_policy.py`, `current/INVALID_READ_TRIAGE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/test/k23_heap_classification.py`, `current/test/k24_release.py`, `current/test/k24_release_policy.py`, `current/test/k25_release.py`, `current/test/k25_release_policy.py`, `current/test/k26_release.py`, `current/test/k26_release_policy.py`, `current/test/milestone_policy.py`, `current/test/license_policy.py`, `current/test/instruction_cost_policy.py`, `current/test/perf_instructions.py`, `current/test/bottleneck_policy.py`, and `current/test/workload_benchmark_policy.py`; retained `tiers/talma_k25/` holds 82 files with copy identity 82/82, 82 pinned sha256 rows, retained `tiers/talma_k24/` holds 80 files with copy identity 80/80, 80 pinned sha256 rows, retained `tiers/talma_k23/` holds 78 files with copy identity 78/78, 78 pinned sha256 rows, retained `tiers/talma_k22/` holds 76 files with copy identity 76/76, 76 pinned sha256 rows, retained `tiers/talma_k21/` holds 73 files with copy identity 73/73, 73 pinned sha256 rows, retained `tiers/talma_k20/` holds 71 files with copy identity 71/71, retained `tiers/talma_k19/` holds 67 files with copy identity 67/67, 67 pinned sha256 rows, retained `tiers/talma_k18/` holds 62 files with copy identity 62/62, 62 pinned sha256 rows, retained `tiers/talma_k17/` holds 59 files with copy identity 59/59, 59 pinned sha256 rows, retained `tiers/talma_k16/` holds 56 files with copy identity 56/56, retained `tiers/talma_k14/` holds 54 files with copy identity 54/54, retained `tiers/talma_k13/` holds 52 files with copy identity 52/52, retained `tiers/talma_k12/` holds 51 files with copy identity 51/51, retained `tiers/talma_k11/` holds 50 files with copy identity 50/50, retained `tiers/talma_k10/` holds 49 files with copy identity 49/49, the previous retained `tiers/talma_k9/` held 48 files with copy identity 48/48, and the previous retained `tiers/talma_k8/` held 47 files with copy identity 47/47; the milestone proposal, baseline, and progress record are `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_PROGRESS.md`.
- `tiers/` holds the 79 previous retained tiers, including `tiers/talma_k25/`, `tiers/talma_k24/`, `tiers/talma_k25/`, `tiers/talma_k24/`, `tiers/talma_k23/`, `tiers/talma_k22/`, `tiers/talma_k21/`, `tiers/talma_k20/`, `tiers/talma_k19/`, `tiers/talma_k18/`, `tiers/talma_k17/`, `tiers/talma_k16/`, `tiers/talma_k14/`, `tiers/talma_k13/`, `tiers/talma_k12/`, `tiers/talma_k11/`, `tiers/talma_k10/`, `tiers/talma_k9/`, `tiers/talma_k8/`, `tiers/talma_k7/`, `tiers/talma_k6/`, `tiers/talma_k5/`, `tiers/talma_k4/`, `tiers/talma_k3/`, `tiers/talma_k2/`, `tiers/talma_k1/`, `tiers/talma_h2/`, and `tiers/talma_h3/` (retained `tiers/talma_k5/` records the 59 previous retained tiers count at its freeze); [docs/TIERS.md](docs/TIERS.md) explains the prefixes, the current tier, and the rotation rule.
- Live library and benchmark roots: `stdlib/lib/std/`, `collections/lib/std/`, `platform/lib/`, and `benchmarks/`, including `benchmarks/compiler/`, `benchmarks/strings/`, and `benchmarks/workloads/`.
- Arc records and decision workspaces under `arcs/`: `arcs/compiler/`, `arcs/prereqs/`, `arcs/strings/`, `arcs/surface/`, and `arcs/closure/` with `arcs/closure/ARC-PROPOSAL.md` and `arcs/closure/ARC-AMENDMENT.md`.
- Supporting paths: `assembler/`, `docs/`, `tools/`, `.github/`, `archive/`, and the root files `README.md`, `BENCHMARKS.md`, `STATE.md`, `DESIGN.md`, `BASELINE.md`, `LICENSE`, `talma_build.sh`, `rust-toolchain.toml`, `.gitignore`.
- Historical paths: archived tiers and parked arcs under `archive/tiers/` and `archive/arcs/`, and historical documents under `docs/history/`; `archive/README.md` maps the old paths to the new paths.
- The collapsed directory inventory below lists the live roots, every retained tier, and every arc record directory; the rendered front page keeps the summary short.

<details>
<summary>Gate-checked directory inventory</summary>

### Repository layout reference

Live roots and retained tier directories:

- Current tier: `current/` with `current/src/compiler.talma`, `current/lib/cmp/`,
  `current/frozen.clif`, `current/check-step.sh`, `current/check-docs.sh`,
  `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, and `current/test/`.
- Live library and benchmark roots: `stdlib/` (`stdlib/lib/std/`), `collections/`
  (`collections/lib/std/`), `platform/` (`platform/lib/`), and `benchmarks/`
  (`benchmarks/strings/`, `benchmarks/compiler/`, and `benchmarks/workloads/`).
- Arc record directories: `arcs/compiler/`, `arcs/prereqs/`, `arcs/strings/`,
  `arcs/surface/`, and `arcs/closure/` (`arcs/closure/ARC-PROPOSAL.md` and
  `arcs/closure/ARC-AMENDMENT.md`).
- Retained previous tiers under `tiers/`: `tiers/talma_s1/`, `tiers/talma_s2/`,
  `tiers/talma_s3/`, `tiers/talma_s4/`, `tiers/talma_m1/`, `tiers/talma_m2/`,
  `tiers/talma_m3/`, `tiers/talma_m4/`, `tiers/talma_m5/`, `tiers/talma_m6/`,
  `tiers/talma_m7/`, `tiers/talma_m8/`, `tiers/talma_c1/`, `tiers/talma_c2/`,
  `tiers/talma_c3/`, `tiers/talma_c4/`, `tiers/talma_c5/`, `tiers/talma_c6/`,
  `tiers/talma_c7/`, `tiers/talma_o1/`, `tiers/talma_o2/`, `tiers/talma_o3/`,
  `tiers/talma_o4/`, `tiers/talma_o5/`, `tiers/talma_o6/`, `tiers/talma_r1/`,
  `tiers/talma_r2/`, `tiers/talma_r3/`, `tiers/talma_r4/`, `tiers/talma_r5/`,
  `tiers/talma_r6/`, `tiers/talma_r7/`, `tiers/talma_r8/`, `tiers/talma_r10/`,
  `tiers/talma_x1/`, `tiers/talma_l1/`, `tiers/talma_x2/`, `tiers/talma_x3/`,
  `tiers/talma_x4/`, `tiers/talma_x5/`, `tiers/talma_x6/`, `tiers/talma_x7/`,
  `tiers/talma_d1/`, `tiers/talma_h1/`, `tiers/talma_h2/`, `tiers/talma_h3/`, `tiers/talma_k23/`, `tiers/talma_k22/`, `tiers/talma_k21/`, `tiers/talma_k20/`, `tiers/talma_k19/`, `tiers/talma_k1/`, `tiers/talma_k2/`, `tiers/talma_k3/`, `tiers/talma_k4/`, `tiers/talma_k5/`, `tiers/talma_k6/`, `tiers/talma_k7/`, `tiers/talma_k8/`, `tiers/talma_k10/`, `tiers/talma_k11/`, `tiers/talma_k12/`, `tiers/talma_k18/`, `tiers/talma_k17/`, `tiers/talma_k16/`, `tiers/talma_k14/`, `tiers/talma_k13/`, `tiers/talma_k9/`, the historical tiers
  `tiers/talma_tier16i/`, `tiers/talma_tier16k/`, `tiers/talma_tier17/`,
  `tiers/talma_tier18/`, `tiers/talma_tier21/`, `tiers/talma_tier22/`,
  `tiers/talma_tier23/`, and the parked tiers `tiers/talma_p1a/`, `tiers/talma_p1b/`; the map holds 79 previous retained tiers, retained `tiers/talma_k14/` records the 68 previous retained tiers count at its freeze, retained `tiers/talma_k13/` records the 67 previous retained tiers count at its freeze, retained `tiers/talma_k12/` records the 66 previous retained tiers count at its freeze, retained `tiers/talma_k11/` records the 65 previous retained tiers count at its freeze, retained `tiers/talma_k10/` records the 64 previous retained tiers count at its freeze, retained `tiers/talma_k9/` records the 63 previous retained tiers count at its freeze, retained `tiers/talma_k8/` records the 62 previous retained tiers count at its freeze, retained `tiers/talma_k7/` records the 61 previous retained tiers count at its freeze, retained `tiers/talma_k6/` records the 60 previous retained tiers count at its freeze, retained `tiers/talma_k5/` records the 59 previous retained tiers count at its freeze, and retained `tiers/talma_k4/` records the 58 previous retained tiers count at its freeze. The previous retained `talma_k14` milestone records are `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_PROGRESS.md`; the checker is `current/test/milestone_policy.py` with `MILESTONE POLICY OK`, current gate arms `K24a`, `K24b`, `K24c`, `K24d`, previous retained gate arms `K23a`, `K23b`, `K23c`, `K23d`, previous retained gate arms `K20a`, `K20b`, `K20c`, `K20d`, previous retained gate arms `K19a`, `K19b`, `K19c`, `K19d`, previous retained gate arms `K18a`, `K18b`, `K18c`, `K18d`, previous retained gate arms `K17a`, `K17b`, `K17c`, `K17d`, previous retained gate arms `K16a`, `K16b`, `K16c`, `K16d`, `K14a`, `K14b`, `K14c`, `K14d`, no timing threshold, no CI timing assertion, and the historical `K13a`, `K13b`, `K13c`, `K13d`, `K12a`, `K12b`, `K12c`, `K12d`, `K10a`, `K10b`, `K10c`, `K10d`, `K9a`, `K9b`, `K9c`, `K9d`, `K8a`, `K8b`, `K8c`, `K8d`, `K7a`, `K7b`, `K7c`, `K7d` arms remain green. The previous `talma_k10`, `talma_k9`, and `talma_k8` milestone records remain in retained `tiers/talma_k10/` with 49 files, `tiers/talma_k9/` with 48 files, and `tiers/talma_k8/` with 47 files.
- Supporting paths: `assembler/`, `docs/`, `tools/`, `.github/`, `archive/`,
  and the root files named above.
- Historical paths: archived tiers and parked arcs under `archive/tiers/` and
  `archive/arcs/`, and historical documents under `docs/history/`;
  `archive/README.md` maps the old paths to the new paths.

</details>

## Update rule

`README.md` and `BENCHMARKS.md` are updated whenever a merged tier changes the current gate, build/run commands, or headline numbers. `README.md`, `archive/README.md`, the root allowlist, and the findings register are checked by `bash current/check-docs.sh` and `tools/root_hygiene.py`.


## Reference index

<details>
<summary>Detailed gate-checked reference inventory</summary>

### Current state reference

The current correctness gate is `bash current/check-step.sh`; the static
documentation, findings-register, and root-hygiene check is
`bash current/check-docs.sh`. The current frozen seed is
`current/frozen.clif` (1351978 bytes, sha256
`70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`), with parent retained `talma_k14` seed 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`, previous retained `talma_k13` seed 1327650 bytes sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`, previous retained `talma_k12` seed 1324308 bytes sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`, previous retained `talma_k11` seed 1312916 bytes sha256 `17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`, previous retained `talma_k10` seed 1281727 bytes sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e` and previous `talma_k8` seed 1278610 bytes sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`;
retained `tiers/talma_k4/frozen.clif` keeps 1275431 bytes with sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`. The
retained `talma_h2` tier copies all nineteen `talma_h1` compiler source files and
`tiers/talma_h1/frozen.clif` byte-identically, changes no compiler source or seed,
and adds the tracked findings register `docs/FINDINGS.md`, the findings
validator, the root-hygiene checker `tools/root_hygiene.py`, and the H2 gate
arms; its retained records are `tiers/talma_h2/PROPOSAL.md` and
`tiers/talma_h2/FREEZE_READINESS.md`. The retained `talma_h3` tier copies all
nineteen `talma_h2` compiler source files and `tiers/talma_h2/frozen.clif`
byte-identically (copy identity 20/20, seed delta 0), changes no compiler source
or seed, and adds the compiler-performance baseline protocol
`benchmarks/compiler/run.sh`, `benchmarks/compiler/README.md`,
`benchmarks/compiler/RESULTS.md`, and the static checker
`current/test/compiler_benchmark_policy.py`; its retained records are
`tiers/talma_h3/PROPOSAL.md` and `tiers/talma_h3/FREEZE_READINESS.md`. The
retained `talma_k1` tier copied all nineteen `tiers/talma_h3/` compiler source
files and `tiers/talma_h3/frozen.clif` byte-identically (copy identity 20/20,
seed delta 0), opened `arcs/closure/ARC-PROPOSAL.md`, added the closure policy
`current/test/closure_policy.py` and register row `F077`, retired the
non-shipped CHAMP collision prototype findings with the shipped fail-closed
`exit 136` guard, and closed the compiler-buffer findings by the recorded
measured bound (`151192` KiB peak RSS, `114703032` requested bytes, `bufGrow`
and `listGrow` geometric growth). The retained `tiers/talma_k2/` tier rotates
`talma_k1` to retained `tiers/talma_k1/`, closes `F020`, `F027`, `F045`, and
`F065` with before-failing and after-passing fixtures, interposer and Valgrind
evidence, fire-on-fault arms `K2a`-`K2f`, and the parent-versus-child compiler
benchmark record `tiers/talma_k2/COMPILER_BENCHMARK.md`; its retained records
are `tiers/talma_k2/PROPOSAL.md` and `tiers/talma_k2/FREEZE_READINESS.md`. The current `talma_k5` tier rotates
`talma_k4` to retained `tiers/talma_k4/` (40 files, copy identity 40/40; 59
previous retained tiers), changes only `current/lib/cmp/borrow.talma` in the
compiler source, regenerates `current/frozen.clif` to 1277522 bytes with
sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`,
adds `current/test/f078_stat_binding_drop.talma` and
`current/test/f078_nested_let_control.talma`, records `F078` (`closure:2`),
adds `arcs/closure/ARC-AMENDMENT.md`, and adds gate arms `K5a`, `K5b`, `K5c`;
`F008` and `F029` stay `documented` and their one-cell `Stat`
measurement/re-justification moves to `talma_k6`, which resumes the
bottleneck measurement and closure record stage. Retained `tiers/talma_k4/`
rotates `talma_k3` to retained `tiers/talma_k3/` (58 previous retained
tiers), keeps every compiler source, loader, and seed byte-identical to
`tiers/talma_k3/` (copy identity 20/20, seed delta 0; 40 files at its freeze),
adds `benchmarks/workloads/` with `benchmarks/workloads/README.md`,
`benchmarks/workloads/run.sh`, and `benchmarks/workloads/RESULTS.md`,
resolves `F037` and `F051`, and adds gate arms `K4a`, `K4b`, `K4c`, `K4d` and
`current/test/workload_benchmark_policy.py`; its compiler benchmark record is
`tiers/talma_k4/COMPILER_BENCHMARK.md`. Retained
`tiers/talma_k3/` rotates `talma_k2` to retained `tiers/talma_k2/`, resolves
`F069`, `F077`, `F013`, and `F061` with gate arms `K3a`-`K3f`, freezes seed
1275431 bytes sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`, and
records the parent-versus-child compiler benchmark delta; retained
`tiers/talma_k1/` and `tiers/talma_k2/` keep the historical 56 previous retained tiers count at their freezes, retained `tiers/talma_k3/` keeps the 57 previous retained tiers count, retained `tiers/talma_k14/` records the 68 previous retained tiers count at its freeze, and the map holds 74 previous retained tiers.

Closed arcs:

- Runtime strings and bytes: `talma_s4`
  (`arcs/strings/ARC-CLOSURE.md`).
- Modules and standard library: `talma_m8`
  (`stdlib/ARC-CLOSURE.md`).
- Collections and error paths: `talma_c7`
  (`collections/ARC-CLOSURE.md`).
- OS/platform abstraction: `talma_o6`
  (`platform/ARC-CLOSURE.md`), with the `linux-glibc-aarch64` target
  verified by its host-target ABI probe.
- Representation and sequencing prerequisites: `talma_r10`
  (`arcs/prereqs/ARC-CLOSURE.md`).
- Compiler self-modularization: `talma_x7`. Its records are
`tiers/talma_x7/PROPOSAL.md`, `tiers/talma_x7/FREEZE_READINESS.md`, and
`arcs/compiler/ARC-CLOSURE.md`.

Phase 1 item 4 is decided by `talma_d1` in
`arcs/surface/SURFACE-DECISION.md`: keep s-expressions for the first tools
`bdu`, `bfd`, `bjq`, and `bgrep`, with no parser or surface work scheduled.
Item 5 libraries and phase 2 work remain deferred behind the pre-application
performance milestone and a named consumer need under the named-tool-need rule;
each library enters only when a named consumer needs it.

Headline numbers: the seed is 1232448 bytes with sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; the CI
`check` job has a 20-minute timeout and `platform-arm64` has a 15-minute
timeout; recent full-path measured CI durations on 2026-12-21 are 13m07s to
14m46s (787s to 886s) for `check` and 2m12s to 2m49s (132s to 169s) for
`platform-arm64`. Compiler baseline headline (single host, single session,
N=9, one warm-up, quiet host, 4 GB vmem and 60 s per-process caps): self-compile
median wall time 0.665344 s, peak RSS 151192 KiB, interposer malloc/free/live/
requested bytes 3668348/55/3668293/114703032; the full conditions, scaling
tables, output equality, and instrument limits are in
`benchmarks/compiler/RESULTS.md` with protocol in
`benchmarks/compiler/README.md`. These local and CI durations are measurement
conditions, not a runtime performance claim; no performance claim is made
beyond the recorded measurements.

The tracked findings register is `docs/FINDINGS.md`; it carries every row of
`arcs/prereqs/ARC-CLOSURE.md` §7 and `arcs/compiler/ARC-CLOSURE.md` §7 with
owner, reproducer or pointer, trigger, status, closure criterion, and source
mapping, plus `F077` with source `closure:1`; `F069`, `F077`, `F013`, and `F061` are resolved in retained `talma_k3` with recorded evidence in `tiers/talma_k3/FREEZE_READINESS.md`, `tiers/talma_k3/COMPILER_BENCHMARK.md`, and the four retained fixtures under `tiers/talma_k3/test/`, and its gate arms are `K3a`-`K3f`. The retained `tiers/talma_k2/` tier records `F020`, `F027`, `F045`, and `F065` resolved with evidence in `tiers/talma_k2/FREEZE_READINESS.md` and `tiers/talma_k2/COMPILER_BENCHMARK.md`, with arms `K2a`-`K2f`. The findings validator is
`current/test/findings_policy.py`, the closure policy checker is
`current/test/closure_policy.py`, the CI policy checker is
`current/test/ci_policy.py`, the changed-file classifier is
`current/test/change_policy.py`, the static docs checker is
`current/test/docs_policy.py` with `current/check-docs.sh`, root hygiene is
`tools/root_hygiene.py`, the compiler benchmark record checker is
`current/test/compiler_benchmark_policy.py`, and the new workload benchmark
policy checker is `current/test/workload_benchmark_policy.py`. The new workload
corpus records are `benchmarks/workloads/README.md`, `benchmarks/workloads/run.sh`,
and `benchmarks/workloads/RESULTS.md`; `F037` and `F051` are `resolved` in
retained `tiers/talma_k4/` with evidence in those records, `current/FREEZE_READINESS.md`,
and gate arms `K4b` and `K4c`; `F078` (`closure:2`) is `resolved` in current
`talma_k5` with evidence in `current/FREEZE_READINESS.md`,
`current/COMPILER_BENCHMARK.md`, `current/test/f078_stat_binding_drop.talma`,
`current/test/f078_nested_let_control.talma`, and
`arcs/closure/ARC-AMENDMENT.md`. The closure arc roadmap is
`arcs/closure/ARC-PROPOSAL.md`.

### Build and run reference

Prerequisites: Rust 1.99.1 with `cargo` (pinned by `rust-toolchain.toml`) and
`cc`.

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
( ulimit -v 4000000; assembler/target/release/talma_assembler current/frozen.clif M8.o )
cc -o M8 M8.o
```

The first command builds `assembler/target/release/talma_assembler`. The next
two assemble the current seed `current/frozen.clif` and link the `M8`
compiler binary. The 4 GB vmem cap is the project compile cap.

Direct compiler mode reads one root source file (or stdin when no positional
root argument is given):

```sh
( ulimit -v 4000000; ./M8 path/to/root.talma > root.clif )
( ulimit -v 4000000; ./M8 -I stdlib/lib path/to/root.talma > root.clif )
```

A root file's directory is the first module search root; `-I` directories
follow in command-line order.

`talma_build.sh` is the POSIX shell build driver:

```sh
./talma_build.sh <root.talma> [-I <module-root>]... [-o <output>]
# example (from the repository root):
./talma_build.sh tiers/talma_m8/test/app/main.talma -I tiers/talma_m8/test/lib -o /tmp/m8app
```

The driver compiles, assembles, and links one root. It passes user `-I` roots
in order and appends the default `stdlib/lib`; programs that import the
collections modules pass `-I collections/lib`. `TALMA_COMPILER` selects
the compiler when set and non-empty, otherwise `$REPO/M8`. Platform modules
use the roots and `--target <id>` contract recorded in
`platform/ARC-PROPOSAL.md`; the `linux-glibc-aarch64` descriptor values
are measured by the native `talma_o6` arm64 ABI probe (`ABI MATCH
target=linux-glibc-aarch64 host=linux-glibc-aarch64`), which fails closed on
any mismatch.

Current correctness gate (heavy run; exits 0 with
`all checks passed (.clif size: 1277522 bytes)`):

```sh
bash current/check-step.sh
```

The static documentation, findings-register, and root-hygiene check is
`bash current/check-docs.sh`.

CI (`.github/workflows/ci.yml`) has two active jobs: `check` on
`ubuntu-latest` has a 20-minute timeout and `platform-arm64` on
`ubuntu-24.04-arm` has a 15-minute timeout. A top-level concurrency block
uses a per-push-commit group, so an earlier pending `main` push is not
replaced; pull requests share their ref group with `cancel-in-progress` true,
so superseded pull-request runs cancel. Each job runs the changed-file
classifier and the static docs check, then on the heavy path restores the
Cargo cache for `~/.cargo/registry` and `assembler/target`, installs Rust
1.99.1, builds the assembler, runs `bash assembler/check-step.sh`, and runs
the tier gate `bash current/check-step.sh` for `check` or
`bash tiers/talma_o6/check-platform.sh` for `platform-arm64`. The heavy steps run on
code, library, gate, fixture, CI, and merge changes; a docs-only or ledger-only
change runs the classifier and static docs check and keeps the required
`check` job green.

### Where documents live reference

- `docs/TOOL_LANGUAGE_PLAN.md`: direction, identity, phase order, prerequisites,
  and scope decisions.
- `docs/PROVENANCE.md`: public-snapshot provenance and sanitization scope.
- `docs/ARCHITECTURE.md`: contributor guide to the current compiler source, module DAG, library roots, and tier rotation.
- `docs/PERFORMANCE_DISCIPLINE.md`: measurement rules, instruments, gates,
  findings register, leak-closure evidence, regression-test acceptance, and
  root hygiene rules.
- `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, and
  `docs/PERFORMANCE_PROGRESS.md`: current `talma_k14` branchless select lowering
  progress record with corrected-instrument outcomes `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met and `T-W3`, `T-C3`, and `T-C4` not met (`talma_k13`, `talma_k12`, and pre-correction outcomes retained as historical), static checkers
  `current/test/milestone_policy.py`, `current/test/license_policy.py` (`LICENSE POLICY OK`), and `current/test/instruction_cost_policy.py` (`INSTRUCTION COST POLICY OK`), gate arms `K14a`, `K14b`, `K14c`,
  `K14d`, no timing threshold, and no CI timing assertion; current tree 54
  files, retained `tiers/talma_k13/` 52 files with copy identity 52/52, retained `tiers/talma_k12/` 51 files with copy identity 51/51, retained `tiers/talma_k11/` 50 files with copy identity 50/50, retained `tiers/talma_k10/` 49 files with copy identity 49/49, and 68
  previous retained tiers. The previous `talma_k10` bounded stdlib
  direct-load/store progress record used gate arms `K10a`, `K10b`, `K10c`,
  `K10d`, 49 files at its freeze, retained `tiers/talma_k9/` 48 files with
  copy identity 48/48, and 64 previous retained tiers. The previous `talma_k9`
  bounded compiler hot-accessor and call-overhead reduction progress record
  used gate arms `K9a`, `K9b`, `K9c`, `K9d`, 48 files at its freeze, retained
  `tiers/talma_k8/` 47 files with copy identity 47/47, and 63 previous
  retained tiers. The previous `talma_k8` bounded compiler buffer/list
  progress record used gate arms `K8a`, `K8b`, `K8c`, `K8d`, 47 files at its
  freeze, retained `tiers/talma_k7/` 45 files with copy identity 45/45, and 62
  previous retained tiers. The previous `talma_k7` milestone proposal and
  baseline record used gate arms `K7a`, `K7b`, `K7c`, `K7d`, 45 files at its
  freeze, retained `tiers/talma_k6/` 44 files copy identity 44/44, and 61
  previous retained tiers.
- `docs/BACKEND_ASSEMBLER_NOTE.md`: backend and assembler state, plan, and open
  items.
- `docs/FINDINGS.md`: tracked findings register carrying every carried §7 row
  of `arcs/prereqs/ARC-CLOSURE.md` and `arcs/compiler/ARC-CLOSURE.md`.
- `tools/root_hygiene.py`: root allowlist, README layout, archive mapping, and
  stray-file checker.
- `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/COMPILER_BENCHMARK.md`, `current/BOTTLENECK_RESULTS.md`: current `talma_k14` records; retained `tiers/talma_k5/` records its `talma_k5` snapshot
  compiler RC/drop-placement closure tier records, `F078` (`closure:2`)
  evidence, gate arms `K5a`, `K5b`, `K5c`, the `current/lib/cmp/borrow.talma`
  change, and the `talma_k6` bottleneck-stage deferral.
- `current/COMPILER_BENCHMARK.md`: current compiler benchmark
  parent-versus-child delta record from parent seed
  `tiers/talma_k13/frozen.clif` to child seed `current/frozen.clif`.
- `benchmarks/workloads/README.md`, `benchmarks/workloads/run.sh`,
  `benchmarks/workloads/RESULTS.md`: k4 pre-tool workload protocol, runner,
  and measured record; the current checker is
  `current/test/workload_benchmark_policy.py`.
- `tiers/talma_k3/PROPOSAL.md`, `tiers/talma_k3/FREEZE_READINESS.md`,
  `tiers/talma_k3/COMPILER_BENCHMARK.md`: retained `talma_k3` literal, tuple,
  and F3 defect closure tier records and compiler delta.
- `tiers/talma_k2/PROPOSAL.md`, `tiers/talma_k2/FREEZE_READINESS.md`: retained
  `talma_k2` compiler RC and drop-placement closure tier records.
- `tiers/talma_k2/COMPILER_BENCHMARK.md`: retained `talma_k2`
  parent-versus-child compiler benchmark delta record.
- `tiers/talma_k1/PROPOSAL.md`, `tiers/talma_k1/FREEZE_READINESS.md`: retained
  closure arc intake tier records.
- `tiers/talma_h3/PROPOSAL.md`, `tiers/talma_h3/FREEZE_READINESS.md`: retained
  compiler-performance baseline tier records.
- `tiers/talma_h2/PROPOSAL.md`, `tiers/talma_h2/FREEZE_READINESS.md`: retained
  repository hygiene, findings register, and root hygiene tier records.
- `tiers/talma_h1/PROPOSAL.md`, `tiers/talma_h1/FREEZE_READINESS.md`: retained CI
  efficiency and policy hardening tier records.
- `arcs/strings/ARC-CLOSURE.md`, `stdlib/ARC-CLOSURE.md`,
  `collections/ARC-CLOSURE.md`: phase 1 closure records.
- `platform/ARC-PROPOSAL.md`: OS/platform arc proposal.
- `platform/ARC-CLOSURE.md`: OS/platform arc closure record.
- `arcs/prereqs/ARC-PROPOSAL.md`: representation and sequencing prerequisites
  arc proposal (staged; `talma_r1` freezes the policy, registry, and module-root
  decision).
- `arcs/prereqs/POLICY.md`: frozen structure and mutability policy and
  prerequisite module-root and namespace decision.
- `arcs/prereqs/STRUCTURE-REGISTRY.md`: frozen structure registry contract and
  initial rows.
- `arcs/prereqs/NUMERIC-COMPARATOR.md`: frozen numeric/float model statement
  and comparator total-order contract.
- `arcs/prereqs/OWNED-STORAGE.md`: frozen owned and drop-tracked element
  storage decision, migration constraint, probe evidence, and falsifiers.
- `arcs/prereqs/FAILURE-CHANNEL.md`: frozen collection failure channel
  decision, precondition order, sentinel-to-error mapping, probe evidence, and
  falsifiers.
- `arcs/prereqs/MAP-SET-VERDICT.md`: frozen map/set prototype verdict and registry amendments.
- `arcs/prereqs/VIEW-SEMANTICS.md`: frozen view/slice and boundary-aware view semantics decision, probe evidence, and falsifiers.
- `arcs/prereqs/DEEP-STACK.md`: frozen deep-stack-safety strategy decision, depth ladder, probe matrix, and falsifiers.
- `arcs/prereqs/OWNERSHIP-MODEL.md`: frozen single-sourced ownership model, generic/JSON ownership probes, conservative T18 reuse-gate contract, compiler-as-customer contract, and `talma_r9`/`talma_r10` decisions.
- `arcs/prereqs/ARC-CLOSURE.md`: frozen representation and sequencing prerequisite arc closure record, final consolidated policy and registry, measurements, decisions, findings, verification, and plan pointer.
- `arcs/compiler/ARC-PROPOSAL.md`: compiler self-modularization arc proposal (staged and approved; `talma_x1` is the first bridge tier).
- `arcs/compiler/ARC-AMENDMENT.md`: ladder amendment inserting `talma_l1` between `talma_x1` and `talma_x2`.
- `arcs/compiler/ARC-CLOSURE.md`: frozen compiler self-modularization arc closure record, delivered tiers, module DAG/partition/externs, discriminating fixed point, findings disposition, closure criteria, plan pointer, and non-claims.
- `arcs/surface/SURFACE-DECISION.md`: phase 1 item 4 surface decision record (keep s-expressions for the first tools).
- `arcs/closure/ARC-PROPOSAL.md`: closure arc proposal and staged leak and bottleneck closure roadmap.
- `tiers/talma_d1/PROPOSAL.md`, `tiers/talma_d1/FREEZE_READINESS.md`: retained surface decision tier records.
- `tiers/talma_x7/PROPOSAL.md`, `tiers/talma_x7/FREEZE_READINESS.md`, `tiers/talma_x7/check-step.sh`, `tiers/talma_x7/frozen.clif`: retained closure record tier records.
- `tiers/talma_x6/PROPOSAL.md`, `tiers/talma_x6/FREEZE_READINESS.md`, `tiers/talma_x6/check-step.sh`, `tiers/talma_x6/frozen.clif`: retained loader-discriminating fixed-point tier records and seed.
- `tiers/talma_x5/PROPOSAL.md`, `tiers/talma_x5/FREEZE_READINESS.md`, `tiers/talma_x5/check-step.sh`: retained loader extraction tier records.
- `tiers/talma_x4/PROPOSAL.md`, `tiers/talma_x4/FREEZE_READINESS.md`: retained middle/back-end extraction tier records.
- `tiers/talma_x3/PROPOSAL.md`, `tiers/talma_x3/FREEZE_READINESS.md`: retained front-end extraction tier records.
- `tiers/talma_x2/PROPOSAL.md`, `tiers/talma_x2/FREEZE_READINESS.md`: retained leaf-extraction tier records.
- `tiers/talma_l1/PROPOSAL.md`, `tiers/talma_l1/FREEZE_READINESS.md`: retained loader-fix tier records.
- `tiers/talma_x1/PROPOSAL.md`, `tiers/talma_x1/FREEZE_READINESS.md`: retained bridge-tier records.
- `tiers/talma_r10/PROPOSAL.md`, `tiers/talma_r10/FREEZE_READINESS.md`: retained closure tier records.
- `arcs/prereqs/lib/std/pre/`: five prototype modules (`hash`, `btree_map`, `btree_set`, `champ_map`, `champ_set`).
- `tiers/talma_r8/PROPOSAL.md`, `tiers/talma_r8/RESULTS.md`, `tiers/talma_r8/FREEZE_READINESS.md`: retained ownership probe records.
- `tiers/talma_r8/COMPILER-INVENTORY.md`: read-only compiler structure and ownership inventory.
- `tiers/talma_r7/PROPOSAL.md`, `tiers/talma_r7/RESULTS.md`, `tiers/talma_r7/FREEZE_READINESS.md`: retained deep-stack-safety records.
- `tiers/talma_r6/PROPOSAL.md`, `tiers/talma_r6/RESULTS.md`, `tiers/talma_r6/FREEZE_READINESS.md`: retained view/slice probe records.
- `tiers/talma_r5/PROPOSAL.md`, `tiers/talma_r5/RESULTS.md`, `tiers/talma_r5/FREEZE_READINESS.md`: retained map/set measurement records.
- `tiers/talma_r3/PROPOSAL.md`, `tiers/talma_r3/RESULTS.md`, `tiers/talma_r3/FREEZE_READINESS.md`: owned-storage records.
- `tiers/talma_r2/PROPOSAL.md`, `tiers/talma_r2/FREEZE_READINESS.md`: numeric/float model and comparator records.
- `tiers/talma_r1/PROPOSAL.md`, `tiers/talma_r1/FREEZE_READINESS.md`: policy and registry decision records.
- `tiers/talma_o6/PROPOSAL.md`, `tiers/talma_o6/FREEZE_READINESS.md`: OS/platform closure records.
- Earlier kept tiers carry their own `PROPOSAL.md` and `FREEZE_READINESS.md`.
- `STATE.md`: development ledger.
- `BENCHMARKS.md`, `benchmarks/strings/README.md`, and
  `benchmarks/compiler/README.md`: benchmark summary and benchmark scripts; the
  compiler-performance baseline is `benchmarks/compiler/run.sh` with committed
  `benchmarks/compiler/RESULTS.md`.
- `DESIGN.md`: methodology and earlier design record.
- `archive/README.md`: archive path mapping; `docs/history/` holds historical
  prose.

The retained seed chain: `tiers/talma_k1/frozen.clif` is a byte-identical copy of
`tiers/talma_h3/frozen.clif`, is byte-identical to `tiers/talma_h2/frozen.clif`,
is byte-identical to `tiers/talma_h1/frozen.clif`,
is byte-identical to `tiers/talma_d1/frozen.clif` (1232448
bytes, same sha256), is byte-identical to `tiers/talma_x7/frozen.clif`, is
byte-identical to `tiers/talma_x6/frozen.clif`, and is byte-identical to `tiers/talma_x5/frozen.clif`.
The retained `tiers/talma_k2/frozen.clif` seed is 1266105 bytes with sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27` and is
not byte-identical to `tiers/talma_k1/frozen.clif`; the retained
`tiers/talma_k3/frozen.clif` seed is 1275431 bytes with sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`, and
the retained `tiers/talma_k4/frozen.clif` seed is 1275431 bytes with sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; the current
`talma_k5` seed `current/frozen.clif` is 1277522 bytes with sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`, is not
byte-identical to `tiers/talma_k4/frozen.clif`, and changes
`current/lib/cmp/borrow.talma`. Retained `tiers/talma_k3/frozen.clif` stays
1275431 bytes (copy identity 39/39 for the retained tier, compiler source and
seed copy identity 20/20, seed delta 0) and is not byte-identical to
`tiers/talma_k2/frozen.clif`. The retained k1 seed is
not byte-identical to `tiers/talma_x4/frozen.clif`
(1230571 bytes, sha256
`60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d`, the
retained x4 middle/back-end seed and `tiers/talma_x4/check-step.sh` gate), is not
byte-identical to `tiers/talma_x3/frozen.clif` (the retained x3 front-end seed and
`tiers/talma_x3/check-step.sh` gate), and is not byte-identical to
`tiers/talma_x2/frozen.clif`, `tiers/talma_l1/frozen.clif`, `tiers/talma_x1/frozen.clif`,
`tiers/talma_r10/frozen.clif`, `tiers/talma_r8/frozen.clif`, `tiers/talma_r7/frozen.clif`,
`tiers/talma_r6/frozen.clif`, `tiers/talma_r5/frozen.clif`, `tiers/talma_r4/frozen.clif`,
`tiers/talma_r3/frozen.clif`, `tiers/talma_r2/frozen.clif`, `tiers/talma_r1/frozen.clif`, or
`tiers/talma_o6/frozen.clif`. Retained gate and seed paths also include
`tiers/talma_d1/check-step.sh`, `tiers/talma_d1/frozen.clif`, `tiers/talma_h3/check-step.sh`,
`tiers/talma_h3/frozen.clif`, `tiers/talma_h2/check-step.sh`,
`tiers/talma_h2/frozen.clif`, `tiers/talma_h1/check-step.sh`,
`tiers/talma_h1/frozen.clif`, `tiers/talma_x3/check-step.sh`, `tiers/talma_x3/frozen.clif`,
`tiers/talma_x4/check-step.sh`, and `tiers/talma_x4/frozen.clif`; the tier records and
decisions include `tiers/talma_h1/PROPOSAL.md`, `tiers/talma_h1/FREEZE_READINESS.md`,
`tiers/talma_d1/PROPOSAL.md`, `tiers/talma_d1/FREEZE_READINESS.md`,
`arcs/surface/SURFACE-DECISION.md`, `arcs/compiler/ARC-PROPOSAL.md`,
`arcs/compiler/ARC-AMENDMENT.md`, `arcs/compiler/ARC-CLOSURE.md`, and
`docs/FINDINGS.md`.

### Update rule reference

`README.md` and `BENCHMARKS.md` are updated whenever a merged tier changes the
current gate, build/run commands, or headline numbers. `README.md`,
`archive/README.md`, the root allowlist, and the findings register are checked
by `bash current/check-docs.sh` and `tools/root_hygiene.py`.
</details>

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
