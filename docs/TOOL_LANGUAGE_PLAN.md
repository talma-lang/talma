# Talma tool-language plan

The current tier is `talma_k21`, the output and source-buffer release tier. It rotates `talma_k20` into retained `tiers/talma_k20/` (71 files, copy identity 71/71, 71 pinned sha256 rows; 74 previous retained tiers in the repository), keeps 73 files in `current/`, changes exactly `current/src/compiler.talma` (sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), `current/lib/cmp/loader.talma` (sha256 `51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`) among the compiler source (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `src/compiler.talma`), the other 16 modules are byte-identical to `tiers/talma_k20/`), and adds `current/test/k21_release.py` and `current/test/k21_release_policy.py` (emitting `K21 RELEASE POLICY OK`) plus the k21 section of `current/OWNERSHIP_RELEASE.md`. `current/frozen.clif` is 1354548 bytes sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`; the immediate-parent fixed point from `tiers/talma_k20/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1353150 bytes sha256 `af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585` and `clif_B == clif_C == current/frozen.clif`. The output buffer state cell and final backing block are released by `mlFreeOutputBuffer` after the terminal write, the final source buffers and loader source list are released by `mlFreeSourceBuffers`, and `readAllGo` frees each abandoned growth buffer. Child-minus-all-removed self-compile release is 26 blocks and 3735856 bytes, with output 2 blocks and 2097176 bytes and source-side 24 blocks and 1638680 bytes; self-compile interposer totals move from parent k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600` to child k21 `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216 freed_requested_bytes=7688592 live_requested_bytes=81388624`. Fixed-input multi-compile releases 5 blocks and 98416 bytes per cycle, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), Valgrind `63 errors from 5 contexts`, and `OUTCOME T-C3=not met`. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k21 self-compile median 0.185792 s to 0.171022 s (`-7.95%`) and `self-compile free` 55 to 9276 (`+16765.45%`) under the single `self-compile free` exemption. `F049` and `F070` remain `carried` with k21 evidence while preserving historical k1, k18, k19, and k20 text and source keys; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` are retained; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; gate arms `K21a`, `K21b`, `K21c`, and `K21d` cover the increment; no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The previous retained `talma_k20` tier is, the candidate 1 buffer/list growth release tier. It rotates `talma_k19` into retained `tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; 73 previous retained tiers in the current map), keeps 71 files in `current/`, changes only `current/lib/cmp/base.talma` (sha256 `3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`) among `current/src/compiler.talma` and the 18 `current/lib/cmp/*.talma` modules under the base-only source allowlist, and adds `current/OWNERSHIP_RELEASE.md`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, and `current/test/k20_growth_policy.py` (emitting `K20 GROWTH POLICY OK`). `current/frozen.clif` is 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; the immediate-parent fixed point from `tiers/talma_k19/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1350580 bytes sha256 `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92` and `clif_B == clif_C == current/frozen.clif`; both fixed-point protocols are recorded distinctly. Candidate 1 frees old backing blocks in `bufGrow` and `listGrow`; the raw-alias audit finds 24 `bufData`, 19 `listData`, and 19 `bufPushBytes` sites with 0 live-alias and 0 source-alias sites; the growth fixture moves parent k19 from malloc=26 free=0 live=26 to child k20 malloc=26 free=12 live=14, and a fault compiler with the two free calls removed fails. Self-compile interposer evidence moves from parent k19 `malloc=2468649 free=56 live=2468593 requested_bytes=88864584 freed_requested_bytes=2240 live_requested_bytes=88862344` to child k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600`; same-source release is 9180 blocks and 3949664 bytes, current-source release is 9183 blocks and 3950016 bytes inside the candidate 1 bound. Fixed-input multi-compile cycles 0 and 6 move from live_delta=163014/live_bytes_delta=5925984 and free=0 to live_delta=162642/live_bytes_delta=5665440 and free=434 (43424 freed bytes per cycle), Valgrind stays at `63 errors from 5 contexts` on the compiler and 0 errors on the fixture, and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with k20 evidence while preserving historical k1/k18 text and source keys; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced, gate arms `K20a`, `K20b`, `K20c`, and `K20d` cover the increment, and no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The previous retained `talma_k19` tier is the target revision, carried debt, and multi-compile steady-state baseline tier. It rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k18/`, and adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py` (emitting `MULTI_COMPILE POLICY OK`), and `current/MULTI_COMPILE_BASELINE.md`. `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The replacement `T-C3` target requires compile-cycle steady-state with zero per-cycle growth in live blocks and live requested bytes, peak requested-byte and peak RSS stability against the recorded same-binary control spread, byte-identical cycle output, validity, positive allocation on every measured cycle, and enumerated persistent state; `T-C4` is removed from the active target table while its recorded not-met history stays in `docs/PERFORMANCE_PROGRESS.md`. The baseline report records `OUTCOME T-C3=not met` with live growth from 27169 to 163014 and live requested bytes from 987664 to 5925984, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, Valgrind `63 errors from 5 contexts`, and no target is marked met. `F049` and `F070` are `carried` open debt for the long-lived cleanup objective with reproducer pointers to `current/test/multi_compile_driver.talma`, `current/test/multi_compile.py`, and `current/MULTI_COMPILE_BASELINE.md`; `F079` remains resolved with `closure:3`, `rows=79` and `closure:3` are retained, and `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced. Gate arms `K19a`, `K19b`, `K19c`, and `K19d` cover the increment; target revision baseline commit `791eacca6a482a0f22971a2c8311e1f7ab39025a`; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k18` tier is the measurement and proposal tier for the `F049`/`F070` process-lifetime compiler-buffer tradeoff. It rotates `talma_k17` into retained `tiers/talma_k17/` (59 files, copy identity 59/59, 59 pinned sha256 rows; 71 previous retained tiers in the current map), keeps 62 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k17/`, and adds `current/BUFFER_RELEASE_PROPOSAL.md`, `current/test/heap_attribution.py`, and `current/test/buffer_release_policy.py` (emitting `BUFFER RELEASE POLICY OK`). `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The exit-heap baseline is malloc 2468649, free 56, live 2468593, requested bytes 88864584; the size-class and caller-symbol attribution partitions the live count and live requested bytes; `T-C3` requires freeing at least 2467593 live blocks for live at or below 1000 with malloc greater than free (total free at least 2467649), and `T-C4` at or above 3600000 free count cannot hold because free count cannot exceed malloc count and 3600000 exceeds measured malloc 2468649; neither target is marked met, the ownership constraints and at least four release candidate ladder entries are recorded, instrument limits and falsifier are recorded, and an explicit human decision request is recorded. Gate arms `K18a`, `K18b`, `K18c`, and `K18d` cover the increment; `F049` and `F070` carry the proposal pointer, measured baseline, instrument limits, falsifier, and open decision request; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK` and `BUFFER RELEASE POLICY OK` are enforced; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k17` tier is the record-only fixed-input compiler instruction cost instrument using single-event `perf stat -e instructions:u` (`current/test/perf_instructions.py`, record `current/INSTRUCTION_COST.md`, checker `current/test/instruction_cost_policy.py` emitting `INSTRUCTION COST POLICY OK`), preserving the `AGPL-3.0-only` license statement and leaving `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k16/`: it rotates `talma_k16` into retained `tiers/talma_k16/` (56 files, copy identity 56/56, 56 pinned sha256 rows; 70 previous retained tiers in the current map), keeps 59 files in `current/`, keeps `current/frozen.clif` at 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged), and adds gate arms `K17a`, `K17b`, `K17c`, and `K17d`. The first `talma_k16` transition measurement is record-only, not a gate, and asserts no timing threshold and no CI timing assertion: old median `3646226141` instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), same-binary control spread `0.000001%`, emitted CLIF `clif_A != clif_B` so the delta is not emission-neutral; beside the k16 wall delta `0.193249` s to `0.177639` s (`-8.08%`). `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, the `F049`/`F070` process-lifetime tradeoff is unchanged, and `LICENSE POLICY OK` remains enforced.

The previous retained `talma_k16` tier is the bounded compiler RC ownership closure for unbound owned drop-tracked argument temporaries passed to borrow-classified parameters, resolving `F079` (`closure:3`) and preserving the `AGPL-3.0-only` license statement: it rotates `talma_k14` into retained `tiers/talma_k14/` (54 files, copy identity 54/54; 69 previous retained tiers in the current map), keeps 56 files in `current/`, changes only `current/lib/cmp/rc.talma` (sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`) and `current/lib/cmp/borrow.talma` (sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k14/`, adds `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, regenerates `current/frozen.clif` to 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` from parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), records fixed-point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K16a`, `K16b`, `K16c`, and `K16d`. `F079` is resolved in `talma_k16` by the `compiler/RC ownership tier`: before-failing `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1 blocks`, after-passing `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output, and fire-on-fault `K16b`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) remain recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k14` and earlier records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

The previous retained `talma_k13` tier was the bounded compiler masked byte-load peephole: it rotated `talma_k12` into retained `tiers/talma_k12/` (51 files, copy identity 51/51; 67 previous retained tiers in the current map), keeps 52 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and `current/lib/cmp/bytes.talma` (sha256 `6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k13_byte_mask_probe.talma`, regenerates `current/frozen.clif` to 1327650 bytes with sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a` from parent seed `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K13a`, `K13b`, `K13c`, and `K13d`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k12` and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

**Status:** decided 2026-12-18; progress updated 2026-12-23. This document is
authoritative where `DESIGN.md` conflicts with it. `DESIGN.md` stays in tree
as the record of the methodology and the earlier destination framing; a
direction-update block at its top and pointers at §1.5, §1.6, and §13 mark
where this plan narrows or supersedes it.

## Status and authority

The decision below resets Talma's direction. It retires the reference project laboratory
role and the P2 pause lift condition, and narrows the general-purpose ML-family
target to the features the tools need.

- **Authority.** Where this plan and `DESIGN.md` disagree, this plan wins.
  `docs/PERFORMANCE_DISCIPLINE.md` is authoritative for measurement rules and is
  a required companion to this plan.
- **License (2026-12-23).** Talma is released under the GNU Affero General
  Public License v3.0 only (`AGPL-3.0-only`), with the highlighted
  project-values statement in `README.md`; third-party dependencies keep their
  own licenses. The project keeps watch for a mature, reviewable generalized
  anti-monopoly license; no custom or entity-specific non-OSI license such as
  MITNC-1.0 is adopted. Contributions are welcome before a formal contribution
  process exists.
- **Retired: the reference project laboratory role.** The framing in `DESIGN.md` §1.6 ("Talma
  as a laboratory for the reference project's projected substrate") is retired as Talma's
  operating mode. The reference project conformance is no longer a constraint on Talma's
  type-system or runtime decisions. Cross-project notes remain as reference;
  no Talma decision waits on an event from the reference project.
- **Retired: P2 pause lift condition.** The condition in the pre-public
  historical handover record (P2 PAUSE block) lifts nothing, because it is
  retired with the laboratory role. The polymorphism arc stays parked: P2 has
  no pending trigger. Resuming P2, GADTs, typeclasses, or any other parked
  feature needs a new decision that names the tool that needs it and the
  feature requirement that motivates it.
- **Narrowed: general-purpose ML target.** The target in `DESIGN.md` §1.5 is
  narrowed to what the tools need. Its unneeded parts are listed under "Retire"
  below.
- **Current direction (2026-12-23).** Performance comes before downstream
  applications. The carried leak and bottleneck closure work, including the
  `talma_k6` bottleneck measurement and closure record stage, and the
  `talma_k7` pre-application performance proposal and baseline are recorded.
  The previous retained `talma_k14` compiler branchless select lowering tier, under the corrected blocking-wait/watchdog instrument, records `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met and `T-W3`, `T-C3`, and `T-C4` not met with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k13`, `talma_k12`, and pre-correction outcomes are historical); the previous retained `talma_k13` compiler masked byte-load peephole tier recorded `T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met and `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met; the previous retained `talma_k12` bounded single-use pure-argument leaf-call inlining tier recorded `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met and `T-W1`, `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met; the previous `talma_k11` bounded compiler post-RC leaf-call inlining tier recorded `T-W1`, `T-W2`, `T-D1`, and `T-D2` met and `T-W3`, `T-W4`, `T-W5`, and `T-D3` not met. The previous retained `talma_k10` tier was the bounded stdlib direct-load/store path/dir/stat tier and recorded `T-W2`, `T-D1`, and `T-D2` met and `T-D3` not met with gap 0.001828 s to 0.018510 s, owner later workload/instrument tier, trigger floor-separation re-evaluation or larger-size protocol, and falsifier measured N=21 median below 10x floor. The previous `talma_k9` bounded compiler hot-accessor and call-overhead reduction tier records `T-C1`, `T-C2`, and `T-C5` met and `T-C3`/`T-C4` not met with the process-lifetime tradeoff. The previous `talma_k8` bounded compiler buffer/list increment records `T-C1` not met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime tradeoff. The downstream tools (`bdu`, `bfd`, `bjq`, `bgrep`) live in
  separate repositories and start only after the milestone is recorded as met
  or an explicit recorded waiver names the unmet targets; the
  phase-2 order `bdu`, `bfd`, `bjq`, `bgrep` is retained for those external
  repositories. The rewrite of live Python checkers and runners into Talma is
  a separate deferred consumer with its prerequisites recorded below. No
  downstream application or self-hosted tooling implementation is scheduled in
  this repository before those conditions.
- **Current status (2026-12-20).** Phase 1 items 1, 2, and 3 are complete:
  runtime strings and bytes at `talma_s4` (`arcs/strings/ARC-CLOSURE.md`),
  modules and the small standard library at `talma_m8`
  (`stdlib/ARC-CLOSURE.md`), and collections and error paths at
  `talma_c7` (`collections/ARC-CLOSURE.md`). The OS/platform abstraction
  arc is closed at `talma_o6` (`platform/ARC-CLOSURE.md`), with both
  native targets `linux-glibc-x86_64` and `linux-glibc-aarch64` verified by
  their host-target ABI probes and platform gates. Backend and assembler maintenance is delivered on
  Cranelift 0.137.1 with Rust 1.99.1 and `assembler/check-step.sh`
  (`docs/BACKEND_ASSEMBLER_NOTE.md`). Phase 1 item 4 is decided by `talma_d1`
  in `arcs/surface/SURFACE-DECISION.md` (keep s-expressions for the first
  tools; no parser/surface work is scheduled), and item 5 is next under the
  named-tool-need rule; the representation and sequencing prerequisite arc
  closes at `talma_r10`
  (`arcs/prereqs/ARC-CLOSURE.md`); its staging proposal is
  `arcs/prereqs/ARC-PROPOSAL.md`; `talma_r1`
  freezes the structure and mutability policy (`arcs/prereqs/POLICY.md`), the
  structure registry (`arcs/prereqs/STRUCTURE-REGISTRY.md`), and the
  prerequisite module root and namespace decision (`arcs/prereqs/lib/` with
  `std/pre/`). `talma_r2` settles the numeric and float model statement and the
  comparator total-order contract (`arcs/prereqs/NUMERIC-COMPARATOR.md`); it
  adds no float type or operation and makes no performance claim. `talma_r3`
  settles the owned and drop-tracked element storage decision
  (`arcs/prereqs/OWNED-STORAGE.md`), records the pinned `Array`/`Buffer`
  migration constraint, and makes no performance claim. `talma_r5` settles the measured map/set alternatives and T18 reuse re-probe in `arcs/prereqs/MAP-SET-VERDICT.md`. `talma_r6` settles the `StringView`, slice, and boundary-aware view semantics in `arcs/prereqs/VIEW-SEMANTICS.md` (option (a): inherited byte views preserved and boundary-aware helpers over `viewDecodeAt`/`viewValid`) and records no item 5 or phase-2 implementation. `talma_r7` settles the deep-stack-safety strategy in `arcs/prereqs/DEEP-STACK.md` (option (a): explicit heap worklist and flat walker plus bounded recursion guard) and records no item 5 or phase-2 implementation. `talma_r8` settles the single-sourced ownership model, generic/JSON ownership probes, conservative T18 reuse-gate contract, and compiler-as-customer inventory in `arcs/prereqs/OWNERSHIP-MODEL.md` and `tiers/talma_r8/COMPILER-INVENTORY.md`; no compiler source or seed changes and no item 5 or phase-2 implementation is recorded. `talma_r9` is skipped with the recorded no-trigger decision in `arcs/prereqs/OWNERSHIP-MODEL.md` §8 and no `talma_r9/` directory. `talma_r10` closes the prerequisite arc at `arcs/prereqs/ARC-CLOSURE.md`, consolidating the final policy and registry and carrying the measurements, decisions with falsifiers, findings disposition, verification, and closure criteria; item 5 is next under the named-tool-need rule, and no item 5 implementation is recorded. Phase 2
  remains ordered `bdu`, `bfd`, `bjq`, `bgrep`. The compiler
  self-modularization arc is closed through `talma_x7` at
  `arcs/compiler/ARC-CLOSURE.md`; `talma_x6` is the loader-discriminating
  self-host fixed-point byte-identical copy tier with four loader/mangling
  fire-on-fault arms (`tiers/talma_x6/PROPOSAL.md`, `tiers/talma_x6/FREEZE_READINESS.md`),
  and `talma_x7` is the closure record tier (`tiers/talma_x7/PROPOSAL.md`,
  `tiers/talma_x7/FREEZE_READINESS.md`, `tiers/talma_x7/check-step.sh`); `talma_d1` is the
  phase 1 item 4 surface decision tier (`tiers/talma_d1/PROPOSAL.md`,
  `tiers/talma_d1/FREEZE_READINESS.md`, `arcs/surface/SURFACE-DECISION.md`), which
  decides to keep s-expressions for the first tools and schedules no
  parser/surface work; `talma_h1` is the CI efficiency and policy hardening
  tier (`tiers/talma_h1/PROPOSAL.md`, `tiers/talma_h1/FREEZE_READINESS.md`), which adds
  the Cargo cache, pull-request-only concurrency cancel, changed-file
  classifier, static docs checker, and CI policy checker without a compiler
  source or seed change; `talma_h2` is the repository hygiene, findings
  register, and root hygiene tier, retained at `tiers/talma_h2/PROPOSAL.md`
  and `tiers/talma_h2/FREEZE_READINESS.md`, which adds the tracked register
  `docs/FINDINGS.md` with its validator, the root-hygiene checker
  `tools/root_hygiene.py`, and the compressed README front door without a
  compiler source or seed change; `talma_h3` is the retained
  compiler-performance baseline tier (`tiers/talma_h3/PROPOSAL.md`,
  `tiers/talma_h3/FREEZE_READINESS.md`), which adds
  `benchmarks/compiler/run.sh`, `benchmarks/compiler/README.md`, and the
  measured `benchmarks/compiler/RESULTS.md` protocol without a compiler source
  or seed change; retained `tiers/talma_k1/`
  (`tiers/talma_k1/PROPOSAL.md`, `tiers/talma_k1/FREEZE_READINESS.md`) opened
  the closure arc `arcs/closure/ARC-PROPOSAL.md`, added `F077` (`closure:1`),
  retired the non-shipped CHAMP prototype findings, and closed the
  compiler-buffer findings by measured bound without a compiler source or seed
  change; the retained `tiers/talma_k2/` tier (`tiers/talma_k2/PROPOSAL.md`,
  `tiers/talma_k2/FREEZE_READINESS.md`) rotates `talma_k1` to `tiers/talma_k1/`,
  changes `cmp/borrow`, `cmp/rc`, and `cmp/reuse` drop placement and literal
  temporaries (the `cmp/reuse` GATE-A raw-`ptr`-field exclusion preserves the
  recorded Array/Buffer non-fire contract), resolves `F020`, `F027`, `F045`,
  and `F065` with gate arms `K2a`-`K2f`, freezes seed 1266105 bytes sha256
  `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`, and
  records the parent-versus-child delta in
  `tiers/talma_k2/COMPILER_BENCHMARK.md`;
  the retained `talma_k3` tier (`tiers/talma_k3/PROPOSAL.md`,
  `tiers/talma_k3/FREEZE_READINESS.md`) rotates `talma_k2` to `tiers/talma_k2/`,
  changes `cmp/base` decimal formatting for `i64` min and `cmp/prelude`
  implicit `malloc` extern injection, resolves `F069`, `F077`, `F013`, and
  `F061` with gate arms `K3a`-`K3f`, freezes seed 1275431 bytes sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`, and
  records the parent-versus-child delta in
  `tiers/talma_k3/COMPILER_BENCHMARK.md`;
  the retained `tiers/talma_k5/` snapshot (`current/PROPOSAL.md`,
  `current/FREEZE_READINESS.md`, 42 files at its freeze) rotated `talma_k4` to
  retained `tiers/talma_k4/` (40 files, copy identity 40/40; 59 previous
  retained tiers), changes only `current/lib/cmp/borrow.talma` in the compiler source,
  regenerates `current/frozen.clif` to 1277522 bytes with sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`, adds
  `current/test/f078_stat_binding_drop.talma` and
  `current/test/f078_nested_let_control.talma`, resolves `F078`
  (`closure:2`), adds `arcs/closure/ARC-AMENDMENT.md`, adds gate arms `K5a`,
  `K5b`, `K5c`, and records the parent-versus-child delta in
  `current/COMPILER_BENCHMARK.md`; `F008` and `F029` stay `documented` and
  their one-cell `Stat` measurement/re-justification moves to `talma_k6`,
  which resumes the bottleneck measurement and closure record stage
  (`F004`, `F008`, `F011`, `F029`, `F035`, `F072`, `F074`;
  `current/BOTTLENECK_RESULTS.md`; `arcs/closure/ARC-CLOSURE.md`). The
  retained `tiers/talma_k4/` tier (`tiers/talma_k4/PROPOSAL.md`,
  `tiers/talma_k4/FREEZE_READINESS.md`,
  `tiers/talma_k4/COMPILER_BENCHMARK.md`) rotates `talma_k3` to retained
  `tiers/talma_k3/` (39 files, 58 previous retained tiers), keeps every
  compiler source, loader, and seed byte-identical to `tiers/talma_k3/` (copy
  identity 20/20, seed delta 0; 40 files at its freeze), adds the five
  committed pre-tool workloads under `benchmarks/workloads/` with
  `benchmarks/workloads/README.md`, `benchmarks/workloads/run.sh`, and
  `benchmarks/workloads/RESULTS.md`, resolves `F037` and `F051` with recorded
  evidence, and adds gate arms `K4a`, `K4b`, `K4c`, `K4d` and
  `current/test/workload_benchmark_policy.py` without implementing a phase-2
  tool; `benchmarks/compiler/RESULTS.md` stays unchanged, and its derived
  parent-versus-child delta is 0. Phase 1 item 5 is next under the
  named-tool-need rule, the phase-2 order `bdu`, `bfd`, `bjq`, `bgrep` is
  retained, inherited gates remain green, and no performance claim is made.
  `talma_k8` is the bounded compiler buffer/list allocation-reduction tier: it rotates `talma_k7` into retained `tiers/talma_k7/` (45 files, copy identity 45/45; 62 previous retained tiers in the map at its freeze), changes only `current/lib/cmp/base.talma` with minimal call-site adjustments in `current/lib/cmp/loader.talma` and `current/lib/cmp/prelude.talma`, regenerates `current/frozen.clif` to 1278610 bytes with sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`, adds `current/test/k8_compiler_probe.talma`, `current/test/dir_walk_extended.py`, and `docs/PERFORMANCE_PROGRESS.md`, updates `docs/PERFORMANCE_BASELINE.md` and `docs/PERFORMANCE_MILESTONE.md`, adds gate arms `K8a`, `K8b`, `K8c`, and `K8d`, kept the tier tree at 47 files, records `T-C1` not met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime tradeoff, asserts no timing threshold and no CI timing assertion, and leaves `F079` open with the seven `talma_k6` rows resolved. The previous `talma_k7` tier is the pre-application performance milestone proposal and baseline record tier: it rotates `talma_k6` into retained `tiers/talma_k6/` (44 files, copy identity 44/44; 61 previous retained tiers in the map at its freeze), adds `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, and `current/test/milestone_policy.py`, and adds gate arms `K7a`, `K7b`, `K7c`, and `K7d` with no timing threshold and no performance improvement claim; the tier tree held 45 files. The previous `talma_k6` is the bottleneck measurement and closure record tier: it rotates `talma_k5` into retained `tiers/talma_k5/` (42 files, copy identity 42/42; 60 previous retained tiers in the map at its freeze), keeps compiler source and `current/frozen.clif` byte-identical to `tiers/talma_k5/` (copy identity 20/20, seed delta 0; seed 1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), writes `current/BOTTLENECK_RESULTS.md` and `arcs/closure/ARC-CLOSURE.md`, resolves or re-justifies `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074` with recorded evidence, owner, trigger, reopen condition, falsifier, and smallest counterexample check, adds gate arms `K6a`, `K6b`, `K6c`, and `K6d` plus `current/test/bottleneck_policy.py`, kept the tier tree at 44 files, changes no compiler source, seed, or workload timing behavior, and asserts no timing threshold and no phase-2 tool claim.

  The tier map holds 60 previous retained tiers (retained
  `tiers/talma_k5/` records the 59 previous retained tiers count) including
  `tiers/talma_k4/` and `tiers/talma_k3/`; retained `tiers/talma_k3/` keeps
  the 57 previous retained tiers count, and retained `tiers/talma_k4/` records
  the 58 previous retained tiers count at its freeze.

## Identity

Talma is a small, self-hosting functional programming language. It combines
deterministic compiler-managed reference counting, stack-safe tail calls,
inspectable algebraic data types, and direct native code generation through
Cranelift into self-contained binaries with no runtime.

The current practical focus is compiler and library performance: closing the
remaining carried leak and bottleneck findings and meeting a measured
pre-application performance milestone. The downstream command-line data tools
(`bdu`, `bfd`, `bjq`, `bgrep`) remain the planned first external consumers,
but they live in separate repositories and do not begin until that performance
milestone is recorded. The tool family is a practical target, not a definition
of the language.

The properties that define it:

- **Deterministic memory, no garbage collector.** Memory is managed by compiler
  inserted reference counting, with compile-time reference-count elision and
  conservative static in-place reuse under a compile-time gate. No GC pauses,
  no programmer ownership annotations. The reuse contract is in
  `arcs/prereqs/OWNERSHIP-MODEL.md` §5 and measured fire/non-fire results are
  in `tiers/talma_r8/RESULTS.md`; no general reuse or performance claim is made.
- **Stack-safe tail calls.** Tail calls compile to loops or tail calls and run
  in constant stack. Non-tail recursion is not stack-safe on arbitrary depth:
  T23 unrolls one level and still uses the stack per level. Deep structural
  recursion over nested data needs an explicit worklist or continuation, or a
  future feature (see "Open items").
- **Inspectable ADTs.** Sum and product types with pattern matching, visible in
  the type declarations and inspectable in diagnostics.
- **Native output.** Cranelift codegen produces self-contained binaries with no
  host runtime.

Talma is not a second the reference project and is not shaped around lambe or any other tool.
lambe and rumil are sources of ideas, not constraints. When a design question
has two defensible answers and neither a tool requirement nor an invariant
settles it, the decision records the tool workload that decided it.

## Phase 1 feature order

Phase 1 produces the prerequisites for Blood-class tools. The order is the
default sequence of arcs; an arc can move earlier when a named tool needs it,
and the arc's proposal records that reason. Each item is one or more tiers
under the existing tier discipline.

1. **Runtime strings and bytes (complete: `talma_s1`–`talma_s4`;
   `arcs/strings/ARC-CLOSURE.md`).** Length-prefixed and immutable, with slices
   or byte views and checked indexing. Unicode is early: UTF-8-aware strings,
   with the exact scalar/grapheme model decided in the strings arc (see "Open
   items").
2. **Modules and a small standard library (complete: `talma_m1`–`talma_m8`;
   `stdlib/ARC-CLOSURE.md`).** Standard input/output, arguments,
   environment, file read and write, paths, directory traversal, and stat. A
   user-facing build driver that compiles, assembles, and links a program.
3. **Collections and error paths (complete: `talma_c1`–`talma_c7`; `collections/ARC-CLOSURE.md`).**
   Arrays and byte buffers, maps and sets, sorting, and `Result`/`Option` error
   paths for fallible operations such as file access and parsing.
4. **Brace-scoped surface, or an explicit later decision to keep
   s-expressions for the first tools (decided: keep s-expressions for the
   first tools; `talma_d1`, `arcs/surface/SURFACE-DECISION.md`).** The plan
   did not pre-decide the surface; the arc made the call against the first
   tools' source code and decided to keep s-expressions for `bdu`, `bfd`,
   `bjq`, and `bgrep`, with no parser/surface work scheduled and item 5 next
   under the named-tool-need rule.

### Prerequisites before item 5

Representation and sequencing prerequisites are settled before item 5 starts.
Every obligation below is resolved by a named frozen record with a pointer;
`arcs/prereqs/ARC-CLOSURE.md` is the closure record that consolidates the
final policy, registry, measurements, decisions, findings, and closure criteria,
and the arcs close at `tiers/talma_r10/frozen.clif`. `talma_r1` freezes the policy,
registry contract, public-type classification, and module root and namespace
decision, `talma_r2` settles the numeric and float model statement and the
comparator total-order contract in `arcs/prereqs/NUMERIC-COMPARATOR.md`,
`talma_r3` settles the owned and drop-tracked element storage decision in
`arcs/prereqs/OWNED-STORAGE.md`, `talma_r4` settles the collection failure
channel decision in `arcs/prereqs/FAILURE-CHANNEL.md`, `talma_r5` settles the
map/set algorithm verdict in `arcs/prereqs/MAP-SET-VERDICT.md`, `talma_r6`
settles the view and slice semantics in `arcs/prereqs/VIEW-SEMANTICS.md`,
`talma_r7` settles the deep-stack-safety strategy in
`arcs/prereqs/DEEP-STACK.md`, `talma_r8` settles the single-sourced ownership
model and compiler-as-customer contract in `arcs/prereqs/OWNERSHIP-MODEL.md`,
`talma_r9` is skipped with the recorded no-trigger decision in
`arcs/prereqs/OWNERSHIP-MODEL.md` §8, and `talma_r10` closes the arc at
`arcs/prereqs/ARC-CLOSURE.md`. No prerequisite obligation below remains open.

- **Structure and mutability policy.** Settled by `talma_r1` in
  `arcs/prereqs/POLICY.md` and consolidated in `arcs/prereqs/ARC-CLOSURE.md`:
  public collections are immutable by default, internal transients that never
  escape are allowed, and exposed mutable types are named with their mutability
  frozen explicitly.
- **Structure registry.** Settled by `talma_r1` in
  `arcs/prereqs/STRUCTURE-REGISTRY.md` and consolidated in
  `arcs/prereqs/ARC-CLOSURE.md`: each row records the role, the name contract,
  the algorithm verdict, the evidence, and the replacement trigger.
- **Measured map and set alternatives.** Settled by `talma_r5` in
  `arcs/prereqs/MAP-SET-VERDICT.md`: AVL (`std/map`/`std/set`) is retained as
  the pinned baseline; B-tree and CHAMP prototype results are recorded with the
  pre-stated 10% median replacement trigger; T18 reuse re-probe records no
  fired allocation change on the measured shapes and no reuse claim.
- **Owned and drop-tracked element storage.** Settled by `talma_r3` in
  `arcs/prereqs/OWNED-STORAGE.md`: option (a) ADT node/wrapper ownership with
  automatic RC drop, the alias/move/drop contract, the transient builder rule,
  and the pinned `Array`/`Buffer` migration constraint. Item 5 libraries and
  later tiers remain separate.
- **Collection failure channel.** Settled by `talma_r4` in
  `arcs/prereqs/FAILURE-CHANNEL.md`: the collection failure channel uses option (a) and retains trapping accessors
  with `exit 136` for bounds and capacity, keeps recoverable `Option`/`Result`
  values for missing keys and membership, and keeps the 21 `std/fallible`
  wrapper precondition order and sentinel-to-error mapping pinned.
- **StringView and slice semantics.** Settled by `talma_r6` in
  `arcs/prereqs/VIEW-SEMANTICS.md`: option (a) keeps s2 `stringSlice`/`viewSlice`
  byte views unchanged and defines boundary-aware helpers `viewBoundaryAt`,
  `viewBoundaryScan`, and `viewBoundarySlice` over `viewDecodeAt`/`viewValid`
  (fixture-local prototype; consolidated in `arcs/prereqs/ARC-CLOSURE.md`), with
  borrowed lifetime/alias, checked bounds, copy-versus-view, and deep/partial
  representation rules recorded in that record. Item 5 libraries and later
  tiers remain separate.
- **Numeric and float model and comparator total order.** Settled by
  `talma_r2` in `arcs/prereqs/NUMERIC-COMPARATOR.md`: option (a) keeps signed
  `i64` with explicit arithmetic and boundary conventions, defers floats to
  item 5 until a named tool needs them, and fixes the comparator total-order
  contracts over integers, bytes, and strings with falsifiers.
- **Deep-stack-safety strategy.** Settled by `talma_r7` in
  `arcs/prereqs/DEEP-STACK.md`: option (a) explicit heap worklist or flat
  depth-indexed walker with explicit release, plus bounded recursion limit
  4096 and exit 64 guard; compiler continuations remain a conditional
  `talma_r9` trigger. Item 5 libraries and later tiers remain separate.
- **Single-sourced ownership model.** Settled by `talma_r8` in
  `arcs/prereqs/OWNERSHIP-MODEL.md`: one model across libraries and compiler
  for public persistent RC values, private transients, single-owner raw
  backing release, borrowed `StringView` owner references, error-path ADTs,
  and conservative reuse gates, with the `talma_r9` trigger decision and
  `talma_r10` registry amendments consolidated in `arcs/prereqs/ARC-CLOSURE.md`.
  Item 5 libraries and later tiers remain separate.
- **Compiler as a customer.** Settled by `talma_r8` in
  `arcs/prereqs/OWNERSHIP-MODEL.md` and recorded read-only in
  `tiers/talma_r8/COMPILER-INVENTORY.md`: the compiler consumes the same ownership
  and drop rules for its source records, helpers, prelude injections, drop
  synthesis, and reuse paths; compiler self-modularization path updates
  remain a separate later decision.

Every prerequisite obligation above is resolved by a named frozen record with
evidence and a falsifier, and `arcs/prereqs/ARC-CLOSURE.md` consolidates the
final policy, registry, measurements, decisions, findings, and closure
criteria. The prerequisite arc closes at `tiers/talma_r10/frozen.clif`, and item 5
remains deferred until the pre-application performance milestone and a named
consumer need.

5. **Tool libraries as needed.** Floats and numeric parsing and formatting, a
   JSON parser and serializer, and regex or glob libraries, added when a named
   consumer needs each one. Item 5 starts only after the prerequisites
   subsection above is settled, the pre-application performance milestone is
   recorded, and a named consumer need under the named-tool-need rule exists;
   the external downstream repositories and the deferred self-hosted tooling
   consumer are the candidate sources of that need.
6. **Performance primitives only when needed.** Candidates are T24 unroll
   depth, memchr or SIMD primitives, and threads. Each enters only with a
   named workload or tool need and a measurement showing the need; the
   pre-application performance milestone may justify a primitive only through a
   recorded proposal naming the measured gap.

## Cross-cutting arcs and maintenance

These are separate from the phase-1 feature ladder. Each starts with its own
proposal and is not folded into an unrelated tier.

- **OS/platform abstraction.** The stdlib arc pins 64-bit Linux/glibc:
  `std/sys` owns host constants and errno, while `std/stat` and `std/dir`
  record measured struct layouts and fail closed on an ABI mismatch. The
  platform arc defines the boundary: compile target versus host, per-platform
  modules below one OS boundary (`std/sys` or `std/os`) with portable stdlib
  modules above, explicit widths, errno, flags, and layouts, target selection
  in the compiler, assembler, and build driver, and at least two platform
  implementations (for example Linux glibc x86-64, Linux glibc aarch64, Linux
  musl, macOS arm64/x86-64; Windows only on a named tool need). Platform names
  stay below the boundary; higher modules carry no conditionals. The arc
  carries a platform CI matrix and ABI probes that fail closed. The arc is
  delivered through `talma_o6` (`talma_o1`–`talma_o6`) with both native targets
  verified (`platform/ARC-CLOSURE.md`).
- **Compiler self-modularization.** The whole-program module system is
  delivered (`talma_m1`), but the compiler source is still one file (12,153
  lines at `talma_m8`) because the parent compiler cannot yet parse module
  forms. A separate arc, after the module base is stable, splits the compiler
  itself into modules and makes the module loader discriminating in the
  self-host fixed point. Its proposal settles the module boundary DAG, export
  surface, name-mangling and CLIF comparison policy, bootstrap chain,
  diagnostics with module paths, and compile-time measurement; implementation
  is staged in bridge tiers and preserves all inherited gates and behavior.
  `talma_x1` begins the bridge-tier implementation (parent-support and
  gate-adaptation verification; no compiler source change; `tiers/talma_x1/PROPOSAL.md`)
  under the approved `arcs/compiler/ARC-PROPOSAL.md`; `talma_l1` fixed the
  loader same-name type/variant defect (`tiers/talma_l1/PROPOSAL.md`,
  `arcs/compiler/ARC-AMENDMENT.md`), and `talma_x2` delivers the first leaf
  extraction from the `talma_l1` seed (`tiers/talma_x2/PROPOSAL.md`,
  `tiers/talma_x2/FREEZE_READINESS.md`), and `talma_x3` delivers the front-end
  extraction of `cmp/lexer`, `cmp/parser`, `cmp/data`, `cmp/prelude`,
  `cmp/mono`, and `cmp/elab` from the `talma_x2` seed (`tiers/talma_x3/PROPOSAL.md`,
  `tiers/talma_x3/FREEZE_READINESS.md`), and `talma_x4` delivers the middle/back-end
  extraction of `cmp/unroll`, `cmp/borrow`, `cmp/reuse`, `cmp/rc`,
  `cmp/typecheck`, and `cmp/emit` from the `talma_x3` seed
  (`tiers/talma_x4/PROPOSAL.md`, `tiers/talma_x4/FREEZE_READINESS.md`), and `talma_x5`
  delivers the loader extraction of `cmp/loader` with a root that keeps only
  `main` from the `talma_x4` seed (`tiers/talma_x5/PROPOSAL.md`,
  `tiers/talma_x5/FREEZE_READINESS.md`), and `talma_x6` delivers the
  loader-discriminating self-host fixed point as a byte-identical source and
  seed copy tier with four `cmp/loader` fire-on-fault arms and positive
  controls (`tiers/talma_x6/PROPOSAL.md`, `tiers/talma_x6/FREEZE_READINESS.md`), and
  `talma_x7` delivers the closure record tier at
  `arcs/compiler/ARC-CLOSURE.md` with the closure validator and X7a-X7f arms
  (`tiers/talma_x7/PROPOSAL.md`, `tiers/talma_x7/FREEZE_READINESS.md`, `tiers/talma_x7/check-step.sh`);
  the compiler self-modularization arc is closed through `talma_x7`.
- **Backend, Cranelift, and assembler maintenance (Talma side).**
  `assembler/` is Talma's canonical `talma_assembler` on Cranelift 0.137.1
  with Rust 1.99.1 (`rust-toolchain.toml`), `TALMA_ASM_OPT_LEVEL`, the
  `define_function` error format, and `assembler/check-step.sh`
  (`docs/BACKEND_ASSEMBLER_NOTE.md`). the reference project's `talma/assembler` is a read-only
  reference copy and is not changed from Talma. A later Cranelift upgrade
  requires a new MSRV and CLIF drift check, and the current gate and frozen
  seed must stay green. A later, separate assessment may consider the reference project
  consuming the Talma assembler; no the reference project change, dependency, or sync is made
  now. Direct emission, a Talma-written assembler or object writer, and a
  second backend are banked options, not scheduled: they need a named
  toolchain or backend requirement and a bounded spike. the reference project's waist design
  (`Codegen`; the reference project ADRs 005/009) is design reference only: useful principles
  are a narrow boundary, fail-closed errors, explicit widths, traps distinct
  from errors, and a second implementation before claiming abstraction; its
  typeclass `impl` mechanism is not copied. The backend and assembler note
  records the state, plan, and open items (`docs/BACKEND_ASSEMBLER_NOTE.md`).

## Scope decisions

- **Checked bounds are in scope.** Slices and arrays are bounds-checked; safe
  operations cannot read or write out of bounds. Raw pointers and `extern`
  declarations sit at a small FFI/unsafe boundary, marked in the surface, and
  are not the default way to write a tool. Falsifier: a phase-2 tool cannot
  reach the stated performance target with checked bounds on the stated
  workload, and the missing capability is a raw-memory operation no safe
  primitive covers.
- **WASM is a later candidate.** Cranelift already underlies both Talma and
  the reference project, so a Talma WASM path could serve as an example for the reference project's later
  backend. It is not scheduled in phase 1 or phase 2. Open item: the timing of
  the evaluation.
- **Typed effects are deferred.** Effect rows are outside phase 1 and phase 2.
  A tool that needs observable effects uses the standard-library operations
  and error paths.
- **Refinement types are deferred.** They are outside phase 1 and phase 2.
- **No general-purpose features unless a tool needs them.** A feature enters
  the plan only with a named tool requirement or as a prerequisite for a
  phase-1 item. HKT, GADTs, typeclasses, associated types, and the P2
  existential slice remain deferred. The polymorphism arc stays parked.
- **Unicode is decided in the strings arc.** This plan commits to UTF-8-aware
  strings and early Unicode support; it does not choose the scalar/grapheme
  model. The strings arc proposal decides that model and records the
  workloads that test it.

## Working principles and regression tests

Correctness, performance, memory safety, and non-leakage are separate
obligations. Proving a change works in one measurement does not discharge the
others, and a one-off proof is not a deliverable.

- Every behavior change, bug fix, or new feature lands with committed
  regression tests in the tier's `check-step.sh` or the appropriate test suite,
  run by CI. The test must fail on the previous compiler/source state and pass
  after the change. A fix that cannot show the before-failing test is not
  complete.
- Every new gate or test keeps both arms: the positive arm proves the feature
  fires; the fire-on-fault arm removes or corrupts the feature and requires the
  test to fail. A test that still passes under the induced fault is dead and
  must be fixed.
- Cover boundaries and failure modes, not only the happy path: empty, maximum,
  minimum, invalid or malformed input, overflow, out-of-bounds, leak, UAF, and
  poison where applicable. A fixed bug keeps its minimal reproducer as a
  permanent regression test; an unfixed finding records its reproducer and
  owner.
- Correctness tests do not replace memory or performance evidence. Every
  ownership/RC change is fired under the interposer, poison, dec-below-zero,
  or Valgrind instruments as appropriate; every performance claim follows
  `docs/PERFORMANCE_DISCIPLINE.md` with commands, machine, flags, caps, N,
  variance, baseline, and instrument limits. A performance change adds or
  updates the regression check and benchmark record that guard the claimed
  improvement.
- Do not delete, skip, weaken, or loosen existing tests, gates, thresholds, or
  inherited cases. Inherited gates stay green; a red gate is fixed in code.
- Run the current tier gate, model corpus, fixed point, and affected benchmarks
  before claiming readiness; report the commands and observed outputs. The
  acceptance rule is that new tests fail against the old or induced-fault
  state before the change and pass after it, verified by the tier's gate.

### Documentation rules

The root `README.md` is the front door. Each benchmark `RESULTS.md` opens with
a summary while full detail stays below. `BENCHMARKS.md` holds the latest
headline results across tiers. The root README and benchmark summary are
updated whenever a merged tier changes the current gate, build/run commands,
or headline numbers. Every documentation claim matches the code and gates.
Open and carried findings live in the tracked register `docs/FINDINGS.md`,
validated by `current/test/findings_policy.py`, and root layout, the README
layout section, and the archive mapping are checked by `tools/root_hygiene.py`
through `bash current/check-docs.sh`. The compiler-performance baseline
protocol and record are `benchmarks/compiler/README.md`,
`benchmarks/compiler/run.sh`, and `benchmarks/compiler/RESULTS.md`, landed at
`talma_h3` and retained at `tiers/talma_h3/` with the measurement rules in
`docs/PERFORMANCE_DISCIPLINE.md`; the retained `talma_k2` and `talma_k3`
parent-versus-child deltas are in `tiers/talma_k2/COMPILER_BENCHMARK.md` and
`tiers/talma_k3/COMPILER_BENCHMARK.md`, and the current `talma_k5`
parent-versus-child delta is in `current/COMPILER_BENCHMARK.md` (parent seed
`tiers/talma_k4/frozen.clif`, child seed `current/frozen.clif` 1277522 bytes
sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`,
changed source `current/lib/cmp/borrow.talma`). The retained
`tiers/talma_k4/` pre-tool workload corpus record is
`benchmarks/workloads/RESULTS.md` with protocol
`benchmarks/workloads/README.md`, runner
`benchmarks/workloads/run.sh`, and checker
`current/test/workload_benchmark_policy.py`; `F037` and `F051` close with
that evidence and gate arms `K4b` and `K4c`, with no phase-2 tool claim,
and retained `tiers/talma_k5/` closed `F078` (`closure:2`) with the compiler
RC/drop-placement evidence and gate arms `K5a`, `K5b`, `K5c`. The closure
arc proposal `arcs/closure/ARC-PROPOSAL.md`
staged `talma_k1` through `talma_k6` for the carried leak and bottleneck rows;
  `talma_k6` closes the bottleneck stage with `arcs/closure/ARC-CLOSURE.md` and
  `current/BOTTLENECK_RESULTS.md`, resolving or re-justifying `F004`, `F008`,
  `F011`, `F029`, `F035`, `F072`, and `F074` with recorded evidence;
`arcs/closure/ARC-AMENDMENT.md` splits the compiler RC/drop-placement closure
into `talma_k5` and resumes the bottleneck measurement and closure record
stage in `talma_k6` with `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and
`F074`, `current/BOTTLENECK_RESULTS.md`, and `arcs/closure/ARC-CLOSURE.md`.

## Phase 2 competitor

Phase 2 defines the downstream `bdu` tool family. The applications live in
separate repositories, own their source, tests, CI, releases, and benchmark
records, and start only after the pre-application performance milestone and a
recorded Talma toolchain or bootstrap contract. This repository keeps the
benchmark workloads, peers, and protocol that support those comparisons. The
phase-2 order `bdu`, `bfd`, `bjq`, `bgrep` is retained for those external
repositories:

1. **`bdu` first.** Directory traversal, stat, sizes, sorting, and output.
   The workload is syscall-bound; it needs no regex, floats, or JSON.
2. **`bfd` next.**
3. **`bjq` optional later.**
4. **`bgrep` last.**

The Talma repository does not host application source for these tools.
"Compete" means a result recorded with all of the following:

- **Workloads** stated in advance, with command lines and input corpora.
- **Peer**: GNU `du` or a Rust `du`, with version and flags recorded.
- **Machine** named.
- **Best-of-N** runs, with N recorded.
- **Output equality** with the peer on each workload.
- **Reported numbers**: wall time, peak RSS, and binary size.

The benchmark result is the falsifier. A result that does not meet the recorded
comparison on the stated workload falsifies the claim that the phase-1
prerequisite order is sufficient for that tool; the missing feature is named
and brought back into the order. For `bdu`, wall time near parity with GNU `du`
is a hypothesis to test, not an assumption; the syscall-bound property predicts
that the language runtime is a small share of wall time, and the measurement
tests that prediction.

## Performance milestone and deferred consumers

### Pre-application performance milestone

The `talma_k20` progress record is `docs/PERFORMANCE_PROGRESS.md`, the proposal
is `docs/PERFORMANCE_MILESTONE.md`, and the baseline record including
post-change compiler values is `docs/PERFORMANCE_BASELINE.md`; the static
checkers are `current/test/milestone_policy.py` and
`current/test/license_policy.py` (`LICENSE POLICY OK`), and `current/test/buffer_release_policy.py` (`BUFFER RELEASE POLICY OK`), and `current/test/multi_compile_policy.py` (`MULTI_COMPILE POLICY OK`), with gate arms `K20a`, `K20b`, `K20c`, `K20d`, previous retained `K19a`, `K19b`, `K19c`, `K19d`, previous retained `K18a`, `K18b`, `K18c`, `K18d`, previous retained `K17a`, `K17b`, `K17c`, `K17d`, previous retained `K16a`,
`K16b`, `K16c`, and `K16d` and retained `K14a`, `K14b`, `K14c`,
`K14d` and historical `K13a`, `K13b`, `K13c`, `K13d`, `K12a`, `K12b`, `K12c`,
`K12d`, `K10a`, `K10b`, `K10c`, and `K10d`. The tier
holds 73 current files, 74 previous retained tiers, retained
`tiers/talma_k19/` with 67 files and copy identity 67/67, retained
`tiers/talma_k18/` with 62 files and copy identity 62/62, retained
`tiers/talma_k17/` with 59 files and copy identity 59/59, retained
`tiers/talma_k14/` with 54 files and copy identity 54/54, retained
`tiers/talma_k13/` with 52 files and copy identity 52/52, retained
`tiers/talma_k12/` with 51 files and copy identity 51/51, retained
`tiers/talma_k11/` with 50 files and copy identity 50/50, retained
`tiers/talma_k10/` with 49 files and copy identity 49/49, and retained
`tiers/talma_k9/` with 48 files and copy identity 48/48; it changes
`current/lib/cmp/rc.talma` and `current/lib/cmp/borrow.talma` in the compiler
source and adds `current/test/f079_buffer_rebuild_drop.talma` and
`current/test/f079_buffer_rebuild_control.talma`, while
`current/test/license_policy.py` enforces the `AGPL-3.0-only` license
policy. The previous retained `talma_k10` tier was the bounded stdlib direct-load/store path/dir/stat tier: it rotated `talma_k9` into retained `tiers/talma_k9/` (48 files, copy identity 48/48; 64 previous retained tiers at its freeze), kept compiler source and seed byte-identical to `tiers/talma_k9/` (seed 1281727 bytes, sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`; delta 0), changed only `stdlib/lib/std/dir.talma`, `stdlib/lib/std/path.talma`, and `stdlib/lib/std/stat.talma`, added `current/test/k10_dir_walk_probe.talma`, and added gate arms `K10a`, `K10b`, `K10c`, and `K10d`; target outcomes `T-W2`, `T-D1`, and `T-D2` met and `T-D3` not met with gap, owner, trigger, and falsifier in `docs/PERFORMANCE_PROGRESS.md`. The previous `talma_k9` tier held 48 files at its freeze, 63 previous retained tiers, and retained `tiers/talma_k8/` with 47 files and copy identity 47/47, and it is the bounded compiler hot-accessor and call-overhead reduction tier: it rotates `talma_k8` into retained `tiers/talma_k8/` (47 files, copy identity 47/47; 63 previous retained tiers in the map at its freeze), changes the four compiler modules `current/lib/cmp/base.talma`, `current/lib/cmp/borrow.talma`, `current/lib/cmp/reuse.talma`, and `current/lib/cmp/types.talma`, regenerates `current/frozen.clif` to 1281727 bytes with sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, adds `current/test/k9_compiler_probe.talma`, updates `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K9a`, `K9b`, `K9c`, and `K9d`. It kept the tier tree at 48 files, records target outcomes `T-C1` met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime tradeoff, asserts no timing threshold, adds no CI timing assertion, and leaves `F079` open with the seven `talma_k6` rows resolved. The previous `talma_k8` progress record is `docs/PERFORMANCE_PROGRESS.md`, the proposal
is `docs/PERFORMANCE_MILESTONE.md`, and the baseline record including
post-change compiler values is `docs/PERFORMANCE_BASELINE.md`; the static
checker is `current/test/milestone_policy.py` with gate arms `K8a`, `K8b`,
`K8c`, and `K8d`. The tier held 47 files at its freeze, 62 previous retained tiers,
and retained `tiers/talma_k7/` with 45 files and copy identity 45/45. The
previous `talma_k7` tier held 45 files at its freeze, 61 previous retained tiers, and
retained `tiers/talma_k6/` with 44 files and copy identity 44/44, with gate
arms `K7a`, `K7b`, `K7c`, and `K7d`. The proposal sets recorded goals T-W1
through T-W5 for the five workloads, T-C1 through T-C5 for compiler
self-compile metrics, and T-D1 through T-D3 for the extended `dir_walk` N=21
measurement, each with baseline value, comparison, conditions, and falsifier;
the previous `talma_k10` increment recorded `T-W2`, `T-D1`, and `T-D2` met and
`T-D3` not met with gap, owner, trigger, and falsifier; the previous `talma_k9`
increment recorded `T-C1` met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not
met with the process-lifetime tradeoff; the previous `talma_k8` increment
recorded `T-C1` not met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met. No timing threshold is asserted, no CI timing assertion
is added, and no performance improvement claim is made in this increment.

The measured baseline is in `benchmarks/workloads/RESULTS.md`,
`benchmarks/compiler/RESULTS.md`, and `BENCHMARKS.md`. The committed workload
record shows material gaps against optimized C and Rust peers on several
workloads, and the compiler record shows a process-lifetime allocation profile
with a small free count. Before performance work starts, a recorded proposal
must set explicit pre-application targets and the measurement protocol. The
milestone covers all five `benchmarks/workloads/` workloads at the largest
sizes, the compiler self-compile record, and a longer-duration or
more-repeated `dir_walk` measurement because its current median sits near the
timing floor. No timing value is a CI pass/fail threshold; the milestone is a
recorded decision with measurement evidence that gates downstream work. After
the milestone is recorded, later changes keep the compiler and workload records
current under `docs/PERFORMANCE_DISCIPLINE.md`.

### Downstream applications

The downstream command-line tools (`bdu`, `bfd`, `bjq`, `bgrep`) and later
applications live in separate repositories. They own their source, tests, CI,
releases, and benchmark records, and consume a pinned Talma toolchain or
commit. The Talma repository keeps the compiler, standard library, platform
layer, assembler, gates, benchmark workloads, peer sources, docs, and arc
records. The exact bootstrap and toolchain contract for external repositories
remains an open decision; no application source is added to this repository
before the performance milestone and that contract are recorded.

### Self-hosted developer tooling

The live Python checkers and benchmark runners in `current/test/`,
`tools/`, `current/check-step.sh`, and `benchmarks/` are candidates for a later
Talma rewrite. That rewrite is a deferred consumer and is not scheduled now.
Its prerequisites are:

- text scanning and pattern helpers for the policy checkers, through a bounded
  pattern library or checker-specific scanners built on small string
  primitives;
- algorithm-tagged digest support for repository integrity records: preserve
  SHA-256 values in frozen tiers and historical records, record the algorithm
  with new digests, and use larger digests (SHA-384, SHA-512, SHA3-384, or
  SHA3-512) for new records where practical; keep hash algorithms out of the
  language and runtime, add no custom cryptography, and treat any future
  signing or transport feature as a separate crypto-agility decision under
  current post-quantum migration guidance;
- JSON reading or shell glue for the CI changed-file classifier, and process
  execution or shell glue for `bash -n` and `git` checks; the changed-file
  light path runs before the compiler toolchain build and must not require a
  new heavy bootstrap step;
- monotonic clock, process spawn/wait/timeout, resource limits, and peak-RSS
  support only if benchmark runners are included; keeping those runners as host
  tools during the performance work is preferred;
- a parent-seed build path for Talma checkers so a compiler change cannot
  disable the checkers gating it, a differential parity suite with positive and
  fire-on-fault arms, and Python as the authoritative implementation until a
  tier deliberately switches each checker or runner;
- frozen Python files under `tiers/**` stay unchanged.

Migration order, if triggered later: `tools/check.py` and static text checkers
first, then checkers needing digests or process support, then benchmark runners
last or host-side. The self-hosted tooling consumer can supply a named need for
the prerequisite libraries under the named-tool-need rule, and no library is
added speculatively before that need and the performance milestone.

## Keep and retire

**Keep:**

- Self-hosting and the fixed-point gate.
- Tier discipline: one feature per tier, written in the previous tier's source
  language, self-hosting at freeze.
- Runtime instruments: poison traps, dec-below-zero traps, the malloc/free
  interposer, and header guards.
- Static reuse, TCO, and the 32-byte layout where it helps.
- The existing benchmark workloads (list churn, fib, scalar loop, build+fold,
  large live set).

**Retire:**

- the reference project conformance as a constraint on Talma's type-system and runtime
  decisions, and the laboratory mode in `DESIGN.md` §1.6.
- The P2 pause lift condition and any dependency on a the reference project event.
- The unneeded parts of the general-purpose target in `DESIGN.md` §1.5: effect
  rows, HKT, GADTs, typeclasses with associated types, currying by default,
  and the full brace-scoped surface as an unconditional destination.

## Measurement

`docs/PERFORMANCE_DISCIPLINE.md` is required for every tier and every runtime
or library feature. A tier's `PROPOSAL` and `FREEZE_READINESS` carry the
asymptotic analysis and the measurements that document requires, or state why
no measurement applies. No performance claim is recorded without the command
and the conditions.

## Open items

- **Unicode scalar/grapheme model**: decided in the strings arc as UTF-8
  scalar-level validation and iteration, with graphemes deferred
  (`arcs/strings/ARC-PROPOSAL.md` §3).
- **Surface choice**: decided at phase 1 item 4: keep s-expressions for the
  first tools (`talma_d1`, `arcs/surface/SURFACE-DECISION.md`); no
  parser/surface work is scheduled, and item 5 libraries and phase-2 work
  remain deferred behind the pre-application performance milestone and a named
  consumer need under the named-tool-need rule.
- **WASM timing and backend portfolio**: Cranelift is the current backend;
  direct emission, a Talma-written assembler, and a WASM backend are banked
  options in the cross-cutting maintenance section; no evaluation is
  scheduled.
- **OS/platform scope**: 64-bit Linux/glibc x86-64 and aarch64 are supported
  through the platform abstraction layer; the arc is closed at `talma_o6`
  (`platform/ARC-CLOSURE.md`).
- **Compiler self-modularization**: closed through `talma_x7` at
  `arcs/compiler/ARC-CLOSURE.md`; the modular DAG, export surface, seed chain,
  discriminating self-host fixed point, findings disposition, and closure
  criteria are recorded there.
- **Resuming parked features**: P2, GADTs, HKT, typeclasses, typed effects,
  and refinement types need a named tool requirement and a new decision.
- **Deep structural recursion stack safety**: settled by `talma_r7` in
  `arcs/prereqs/DEEP-STACK.md`: explicit heap worklist or flat walker with
  explicit release, plus bounded recursion limit 4096 and exit 64 guard;
  compiler continuations are a conditional `talma_r9` trigger.
- **Pre-application performance milestone and downstream contract**: the
  `talma_k14` progress record `docs/PERFORMANCE_PROGRESS.md`, proposal
  `docs/PERFORMANCE_MILESTONE.md`, and baseline `docs/PERFORMANCE_BASELINE.md`
  record the explicit targets, protocol, post-change compiler baseline, and
  target outcomes for the five workloads, compiler self-compile metrics, and
  extended `dir_walk`, including the current `talma_k14` corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met with gaps, owners, triggers, and falsifiers; the `talma_k13`, `talma_k12`, and pre-correction outcomes are historical) and the previous `talma_k13`, `talma_k12`, `talma_k11`, `talma_k10`, `talma_k9`, and `talma_k8` history. The previous `talma_k8` progress record `docs/PERFORMANCE_PROGRESS.md`, proposal
  `docs/PERFORMANCE_MILESTONE.md`, and baseline `docs/PERFORMANCE_BASELINE.md`
  record the explicit targets, protocol, post-change compiler baseline, and
  target outcomes for the five workloads, compiler self-compile metrics, and
  extended `dir_walk`; the previous `talma_k7` proposal and baseline recorded
  the pre-change baseline and gate arms `K7a`, `K7b`, `K7c`, `K7d`, 45 current
  files, 61 previous retained tiers, and retained `tiers/talma_k6/` copy
  identity 44/44. The bootstrap/toolchain contract for the external `bdu`,
  `bfd`, `bjq`, and `bgrep` repositories remains to be recorded in a proposal
  before the relevant work starts, and each tool's comparison bar is set when
  its external benchmark is defined. The milestone records carry no timing
  threshold and no performance improvement claim, with static checker
`current/test/milestone_policy.py`, `current/test/license_policy.py` (`LICENSE POLICY OK`), and `current/test/instruction_cost_policy.py` (`INSTRUCTION COST POLICY OK`), and `current/test/buffer_release_policy.py` (`BUFFER RELEASE POLICY OK`) with gate arms `K20a`, `K20b`, `K20c`, `K20d`, previous retained `K19a`, `K19b`, `K19c`, `K19d`, previous retained `K18a`, `K18b`, `K18c`, `K18d`, previous retained `K17a`, `K17b`, `K17c`, `K17d`, previous retained `K16a`, `K16b`, `K16c`, `K16d`, `K14a`, `K14b`, `K14c`, `K14d`,
  73 current files, 74 previous retained tiers, retained `tiers/talma_k19/` 67 files copy identity 67/67, retained `tiers/talma_k18/` 62 files copy identity 62/62, retained `tiers/talma_k17/` 59 files copy identity 59/59, retained `tiers/talma_k16/` 56 files copy identity 56/56, retained `tiers/talma_k14/` 54 files copy identity 54/54, retained `tiers/talma_k13/` 52 files copy identity 52/52, retained `tiers/talma_k12/`
  copy identity 51/51, retained `tiers/talma_k11/`
  copy identity 50/50, and retained `tiers/talma_k10/` copy identity 49/49; the previous `talma_k9` tier held 48 files, 63
  previous retained tiers, and retained `tiers/talma_k8/` copy identity 47/47.
- **Self-hosted developer tooling**: the live Python checkers and benchmark
  runners are a deferred consumer; prerequisites and migration order are in
  "Performance milestone and deferred consumers", and no rewrite is scheduled.
- **Digest and crypto agility**: integrity records keep SHA-256 for frozen
  tiers and historical records, record the digest algorithm with new values,
  and allow larger digests for new records; no custom or post-quantum
  cryptography is scheduled for content hashes, and future signing or
  transport work carries a separate crypto-agility decision.
- **License evolution**: `AGPL-3.0-only` is the current license; a generalized
  anti-monopoly license remains a watch item, and no replacement is adopted
  until a mature, reviewable text exists.
- **Host measurement tooling**: hyperfart 0.1.0 (hyperfine 2.0.0-compatible,
  Fortran) is evaluated as a candidate host benchmark driver for timing,
  statistics, and peak RSS on 2026-12-23. It can replace the Python timing and
  statistics loop only if adopted; it does not supply per-process resource caps
  or timeouts, output-equality checks, fixture generation, host metadata, or
  the `LD_PRELOAD` allocation interposer. The Python runners remain
  authoritative and no replacement is scheduled.

`F079` (`closure:3`, kind `leak`, owner compiler/RC ownership tier) was tracked open in `talma_k6` and resolved in `talma_k16`. It records the measured 40-byte leak on `tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma` (`MFL 3 2 1`, Valgrind `definitely lost: 40 bytes in 1 blocks`); its closure requires after-passing `MALLOC == FREE`, `LIVE == 0`, Valgrind clean, `MFL 3 3 0`, and a fire-on-fault arm. Closure evidence is in `current/FREEZE_READINESS.md`, `current/BOTTLENECK_RESULTS.md`, and `docs/FINDINGS.md`. The register carries `rows=79` and `closure=3`.

## talma_k14 tier

Previous retained status: `talma_k14` was the bounded compiler branchless select lowering for pure scalar value-position conditionals on `main` baseline `f25418a9b84b75246e45baef16e42c952beddbc8` (PR #15 `Add AGPL-3.0-only license and project intent statement`), preserving the `AGPL-3.0-only` license statement and keeping the compiler source, seed, probe bytes, and measurements unchanged from `7bd8885e94fa6da219506120473cdc637c6648e9`: it rotated `talma_k13` into retained `tiers/talma_k13/` (52 files, copy identity 52/52; 68 previous retained tiers at its freeze), kept 54 files in its frozen tree, changed only `current/lib/cmp/emit.talma` (sha256 `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and `current/lib/cmp/bytes.talma` (sha256 `468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k14_select_probe.talma` and `current/test/license_policy.py` (sha256 `2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`), regenerates `current/frozen.clif` to 1338739 bytes with sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` from parent seed `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K14a`, `K14b`, `K14c`, and `K14d`, with `K14d` including the enforced `AGPL-3.0-only` license policy checker emitting `LICENSE POLICY OK`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k13`, `talma_k12`, and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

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

The `talma_k32` tier is the loader mangle result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k31` into retained `tiers/talma_k31/` (94 files, copy identity 94/94, 94 pinned sha256 rows; the repository holds 85 retained tiers), keeps 96 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071`) frees the caller-owned raw 2-tuple returned by `mlMangleName` at its four loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, and `mlCollectDataVariants`, and frees the root-main raw 2-tuple at the same `mlCollectDefnEntry` binding, with caller-owns-return contract comments at `mlMangleName` and all four sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k31/`, and the tier adds `current/test/k32_release.py` (emitting `K32 RELEASE OK`) and `current/test/k32_release_policy.py` (emitting `K32 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360608 bytes sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`; immediate-parent fixed point from `tiers/talma_k31/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359210 bytes sha256 `4940d74729b3531e593a3c17209b9a6b3ee9cf110d0560a150bd8e5c1e22e5c5`. Parent k31 self-compile heap totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with rows `mlMangleName` 1402/22432, `mlCollectDefnEntry` 1/16, and `mlLoadProgram` 1/32; child k32 totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with `mlMangleName` row 0/0, `mlCollectDefnEntry` row 0/0, and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2489876 free=13218 live=2476658 requested_bytes=89598240 freed_requested_bytes=7822552 live_requested_bytes=81775688` with rows 0/0, and x2 is `malloc=2491833 free=11816 live=2480017 requested_bytes=89667112 freed_requested_bytes=7800136 live_requested_bytes=81866976` with rows 1402/22432 and 1/16. The isolated good-versus-fault delta on the same current source is 1403 blocks / 22448 bytes (compact 1403/22448) for removed all, with per-site split removed_defn 973/15568 (mlMangleName 972/15552 plus mlCollectDefnEntry 1/16), removed_bytes 364/5824, removed_data_type 11/176, and removed_variant 55/880; no other caller row changes and each fault emits current CLIF equal to the good child. The k31 `loader_records` rows `D$$cmp_2floader$$mlMangleName` 1402/22432 and `D$$cmp_2floader$$mlCollectDefnEntry` 1/16 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32 and `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 22 blocks / 352 bytes per cycle (compact 22/352) with fault delta 22/352 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good mangle rows 0/0, isolated fault deltas removed_all 36/576, removed_defn 31/496, removed_bytes 1/16, removed_data_type 2/32, and removed_variant 2/32, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, `mlMangleName` and `mlCollectDefnEntry` rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the mangle functions. Fault compilers for removed all frees, removed_defn, removed_bytes, removed_data_type, removed_variant, double free, and free before read fail as expected; the double-free Valgrind pin is 364/1, the free-before-read Valgrind pin is 728/2, child k32 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlCollectLocalMappings` during `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 data-bearing arm. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k32 self-compile median 0.188742 s to 0.171405 s (`-9.19%`), peak RSS 119404 KiB to 114916 KiB, malloc 2502654 to 2491833, `self-compile free` 55 to 13219 (`+23934.55%`) under the single `self-compile free` exemption, live 2502599 to 2478614, and requested bytes 89711912 to 89667112, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k32 gate-cost section adds K32c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, and K31c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k32 timing arithmetic without a timing threshold. Gate arms `K32a`, `K32b`, `K32c`, and `K32d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k32 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k33` tier is the loader name-extractor result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k32` into retained `tiers/talma_k32/` (96 files, copy identity 96/96, 96 pinned sha256 rows; the repository holds 86 retained tiers), keeps 98 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171`) frees the caller-owned raw result tuples returned by `mlDefnName` (4-tuple), `mlBytesName` (4-tuple), and `mlDataTypeName` (5-tuple) at their six loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, `mlRewriteDefnForm`, `mlRewriteDataForm`, and `mlRewriteBytesForm`, with caller-owns-return contract comments at all three definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k32/`, and the tier adds `current/test/k33_release.py` (emitting `K33 RELEASE OK`) and `current/test/k33_release_policy.py` (emitting `K33 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360923 bytes sha256 `dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1`; immediate-parent fixed point from `tiers/talma_k32/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359525 bytes sha256 `869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3`. Parent k32 self-compile heap totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880, and `mlLoadProgram` 1/32; child k33 totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2491833 free=15915 live=2475918 requested_bytes=89667112 freed_requested_bytes=7909032 live_requested_bytes=81758080` with rows 0/0, and x2 is `malloc=2495803 free=13217 live=2482586 requested_bytes=89810064 freed_requested_bytes=7822520 live_requested_bytes=81987544` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880. The isolated good-versus-fault delta on the same current source is 2696 blocks / 86448 bytes (compact 2696/86448) for removed all, with per-site splits 973/31136 each for `removed_defn_collect` and `removed_defn_rewrite`, 364/11648 each for `removed_bytes_collect` and `removed_bytes_rewrite`, and 11/440 each for `removed_data_collect` and `removed_data_rewrite`; no other caller row changes and each fault emits current CLIF equal to the good child. The k32 `loader_records` rows `D$$cmp_2floader$$mlDefnName` 1946/62272, `D$$cmp_2floader$$mlBytesName` 728/23296, and `D$$cmp_2floader$$mlDataTypeName` 22/880 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 44 blocks / 1408 bytes per cycle (compact 44/1408) with fault delta 44/1408 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 68/2208, removed_defn_collect 31/992, removed_defn_rewrite 31/992, removed_bytes_collect 1/32, removed_bytes_rewrite 1/32, removed_data_collect 2/80, and removed_data_rewrite 2/80, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the name extractors. Fault compilers for removed all frees, the six per-site removals, double free, and free before read fail as expected; the double-free Valgrind pin is 364/1, the free-before-read Valgrind pin is 1456/4, child k33 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the extractor sites for a single file compile, the release occurs in `mlLoadProgram` during `mlCollectLocalMappings` or `mlRewriteAllModules` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k33 self-compile median 0.194420 s to 0.175729 s (`-9.61%`), peak RSS 119164 KiB to 114952 KiB, malloc 2506630 to 2495803, `self-compile free` 55 to 15913 (`+28832.73%`) under the single `self-compile free` exemption, live 2506575 to 2479890, and requested bytes 89854864 to 89810064, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k33 gate-cost section adds K33c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, K31c, and K32c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k33 timing arithmetic without a timing threshold. Gate arms `K33a`, `K33b`, `K33c`, and `K33d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k33 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k34` tier is the loader rewrite-parameter result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k33` into retained `tiers/talma_k33/` (98 files, copy identity 98/98, 98 pinned sha256 rows; the repository holds 87 retained tiers), keeps 100 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c`) frees the caller-owned raw 2-tuple result cells returned by `mlRewriteParamsGo` and `mlRewriteParams` at their five consumer sites, with caller-owns-return contract comments at both definitions and all five sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k33/`, and the tier adds `current/test/k34_release.py` (emitting `K34 RELEASE OK`) and `current/test/k34_release_policy.py` (emitting `K34 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`; immediate-parent fixed point from `tiers/talma_k33/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259`. Parent k33 self-compile heap totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows `mlRewriteParamsGo` 997/15952, `mlRewriteParams` 997/15952, and `mlLoadProgram` 1/32; child k34 totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with both rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2495803 free=17907 live=2477896 requested_bytes=89810064 freed_requested_bytes=7940872 live_requested_bytes=81869192` with rows 0/0 and 1/32, and x2 is `malloc=2499060 free=15913 live=2483147 requested_bytes=89927824 freed_requested_bytes=7908968 live_requested_bytes=82018856` with rows 997/15952 and 1/32. The isolated good-versus-fault delta on the same current source is 1994 blocks / 31904 bytes (compact 1994/31904) for removed all, with per-site splits removed_go 997/15952, removed_wrapper_fnrec 1/16, removed_wrapper_defn 973/15568, removed_wrapper_extern 23/368, and removed_wrapper_fn 0/0 on self-compile, exercised by the k11 inline probe at 1/16; no other caller row changes and each fault emits current CLIF equal to the good child. The k33 `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 48 blocks / 768 bytes per cycle (compact 48/768) with per-site fault deltas removed_all 48/768, removed_go 24/384, removed_wrapper_fn 0/0, removed_wrapper_fnrec 0/0, removed_wrapper_defn 21/336, and removed_wrapper_extern 3/48, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 78/1248, removed_go 39/624, removed_wrapper_defn 31/496, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 106/1696, removed_go 53/848, removed_wrapper_fn 1/16, removed_wrapper_defn 44/704, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k11 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the rewrite passes. Fault compilers for removed_all, removed_go, removed_wrapper_fn, removed_wrapper_fnrec, removed_wrapper_defn, removed_wrapper_extern, double_free, and before_read fail or are covered as expected; the double-free Valgrind pin is 973/1, the free-before-read Valgrind pin is 1946/2, child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms, no single-file fixture with fn-rec exists, the mlRewriteFnRec wrapper site is covered by self-compile only and its per-site delta is 0/0 on k14, k9, and k11, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms. The k34 gate-cost section adds `bounded parallel policy group` groups for K24b-K34b and K24d-K28d and K29d-K33d plus K34c in the `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k34 timing arithmetic. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.
