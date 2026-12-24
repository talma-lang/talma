# Start here

The current tier is `talma_k19`, the target revision, carried debt, and multi-compile steady-state baseline tier. It rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k18/`, and adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py` (emitting `MULTI_COMPILE POLICY OK`), and `current/MULTI_COMPILE_BASELINE.md`. `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The replacement `T-C3` target requires compile-cycle steady-state with zero per-cycle growth in live blocks and live requested bytes, peak requested-byte and peak RSS stability against the recorded same-binary control spread, byte-identical cycle output, validity, positive allocation on every measured cycle, and enumerated persistent state; `T-C4` is removed from the active target table while its recorded not-met history stays in `docs/PERFORMANCE_PROGRESS.md`. The baseline report records `OUTCOME T-C3=not met` with live growth from 27169 to 163014 and live requested bytes from 987664 to 5925984, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, Valgrind `63 errors from 5 contexts`, and no target is marked met. `F049` and `F070` are `carried` open debt for the long-lived cleanup objective with reproducer pointers to `current/test/multi_compile_driver.talma`, `current/test/multi_compile.py`, and `current/MULTI_COMPILE_BASELINE.md`; `F079` remains resolved with `closure:3`, `rows=79` and `closure:3` are retained, and `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced. Gate arms `K19a`, `K19b`, `K19c`, and `K19d` cover the increment; target revision baseline commit `791eacca6a482a0f22971a2c8311e1f7ab39025a`; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k18` tier is the measurement and proposal tier for the `F049`/`F070` process-lifetime compiler-buffer tradeoff. It rotates `talma_k17` into retained `tiers/talma_k17/` (59 files, copy identity 59/59, 59 pinned sha256 rows; 71 previous retained tiers in the current map), keeps 62 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k17/`, and adds `current/BUFFER_RELEASE_PROPOSAL.md`, `current/test/heap_attribution.py`, and `current/test/buffer_release_policy.py` (emitting `BUFFER RELEASE POLICY OK`). `current/frozen.clif` stays 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged). The exit-heap baseline is malloc 2468649, free 56, live 2468593, requested bytes 88864584; the size-class and caller-symbol attribution partitions the live count and live requested bytes; `T-C3` requires freeing at least 2467593 live blocks for live at or below 1000 with malloc greater than free (total free at least 2467649), and `T-C4` at or above 3600000 free count cannot hold because free count cannot exceed malloc count and 3600000 exceeds measured malloc 2468649; neither target is marked met, the ownership constraints and at least four release candidate ladder entries are recorded, instrument limits and falsifier are recorded, and an explicit human decision request is recorded. Gate arms `K18a`, `K18b`, `K18c`, and `K18d` cover the increment; `F049` and `F070` carry the proposal pointer, measured baseline, instrument limits, falsifier, and open decision request; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK` and `BUFFER RELEASE POLICY OK` are enforced; no timing threshold and no CI timing assertion are added.

The previous retained `talma_k17` tier is the record-only fixed-input compiler instruction cost instrument using single-event `perf stat -e instructions:u` (`current/test/perf_instructions.py`, record `current/INSTRUCTION_COST.md`, checker `current/test/instruction_cost_policy.py` emitting `INSTRUCTION COST POLICY OK`), preserving the `AGPL-3.0-only` license statement and leaving `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k16/`: it rotates `talma_k16` into retained `tiers/talma_k16/` (56 files, copy identity 56/56, 56 pinned sha256 rows; 70 previous retained tiers in the current map), keeps 59 files in `current/`, keeps `current/frozen.clif` at 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` (parent `tiers/talma_k14/frozen.clif` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` unchanged), and adds gate arms `K17a`, `K17b`, `K17c`, and `K17d`. The first `talma_k16` transition measurement is record-only, not a gate, and asserts no timing threshold and no CI timing assertion: old median `3646226141` instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), same-binary control spread `0.000001%`, emitted CLIF `clif_A != clif_B` so the delta is not emission-neutral; beside the k16 wall delta `0.193249` s to `0.177639` s (`-8.08%`). `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, the `F049`/`F070` process-lifetime tradeoff is unchanged, and `LICENSE POLICY OK` remains enforced.

The previous retained `talma_k16` tier is the bounded compiler RC ownership closure for unbound owned drop-tracked argument temporaries passed to borrow-classified parameters, resolving `F079` (`closure:3`) and preserving the `AGPL-3.0-only` license statement: it rotates `talma_k14` into retained `tiers/talma_k14/` (54 files, copy identity 54/54; 69 previous retained tiers in the current map), keeps 56 files in `current/`, changes only `current/lib/cmp/rc.talma` (sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`) and `current/lib/cmp/borrow.talma` (sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k14/`, adds `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, regenerates `current/frozen.clif` to 1351823 bytes with sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` from parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), records fixed-point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K16a`, `K16b`, `K16c`, and `K16d`. `F079` is resolved in `talma_k16` by the `compiler/RC ownership tier`: before-failing `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1 blocks`, after-passing `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output, and fire-on-fault `K16b`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) remain recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k14` and earlier records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

The previous retained `talma_k14` tier was the bounded compiler branchless select lowering for pure scalar value-position conditionals on `main` baseline `f25418a9b84b75246e45baef16e42c952beddbc8` (PR #15 `Add AGPL-3.0-only license and project intent statement`), preserving the `AGPL-3.0-only` license statement and keeping the compiler source, seed, probe bytes, and measurements unchanged from `7bd8885e94fa6da219506120473cdc637c6648e9`: it rotates `talma_k13` into retained `tiers/talma_k13/` (52 files, copy identity 52/52; 68 previous retained tiers in the current map), keeps 54 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and `current/lib/cmp/bytes.talma` (sha256 `468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k14_select_probe.talma` and `current/test/license_policy.py` (sha256 `2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`), regenerates `current/frozen.clif` to 1338739 bytes with sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` from parent seed `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K14a`, `K14b`, `K14c`, and `K14d`, with `K14d` including the enforced `AGPL-3.0-only` license policy checker emitting `LICENSE POLICY OK`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k13`, `talma_k12`, and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

The previous retained `talma_k13` tier was the bounded compiler masked byte-load peephole: it rotated `talma_k12` into retained `tiers/talma_k12/` (51 files, copy identity 51/51; 67 previous retained tiers in the current map), keeps 52 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and `current/lib/cmp/bytes.talma` (sha256 `6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k13_byte_mask_probe.talma`, regenerates `current/frozen.clif` to 1327650 bytes with sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a` from parent seed `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`), records fixed-point `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` following the `talma_k2` precedent, and adds gate arms `K13a`, `K13b`, `K13c`, and `K13d`. Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met) are recorded with gaps, owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md` (the `talma_k12` and pre-correction records are historical), while the `F049`/`F070` process-lifetime tradeoff is unchanged; no timing threshold is asserted and no CI timing assertion is added.

Talma is a small, self-hosting functional programming language. It combines
deterministic compiler-managed reference counting, stack-safe tail calls,
inspectable algebraic data types, and direct native code generation through
Cranelift into self-contained binaries with no runtime.

Memory management uses compile-time reference-count elision and conservative
static in-place reuse under a compile-time gate; the reuse contract is in
`arcs/prereqs/OWNERSHIP-MODEL.md` §5 and measured fire/non-fire results are in
`tiers/talma_r8/RESULTS.md`. No general reuse or performance claim is made.

The current focus is compiler and library performance: close the remaining
carried leak and bottleneck findings, then meet a measured pre-application
performance milestone before downstream tools begin. The downstream tools
(`bdu`, `bfd`, `bjq`, `bgrep`) live in separate repositories and start only
after that milestone; the tool family is a practical target, not a definition
of the language.

## Read in this order

1. `docs/ARCHITECTURE.md`: current compiler source, compiler module DAG,
   library roots, and tier rotation.
2. `docs/TOOL_LANGUAGE_PLAN.md`: identity, phase order, scope decisions, and
   the direction of the project.
3. `docs/TIERS.md`: how `current/`, `tiers/`, `arcs/`, and `archive/` map to
   the tier ladder and what is current or archived.
4. `docs/PERFORMANCE_DISCIPLINE.md`: measurement rules, instruments, gates,
   and findings practice.
5. `docs/FINDINGS.md`: the tracked findings register.
6. `docs/PROVENANCE.md`: what this public snapshot contains and the scope of
   its sanitization.

The full document map is in `docs/INDEX.md`.

## What works today

- The compiler is self-hosting and fixed-point checked.
- Runtime strings and bytes, modules and the small standard library,
  collections and error paths, and the Linux/glibc platform layer are closed
  arcs.
- The compiler is split into an 18-module DAG with a root-only `main`; the
  loader is checked by the discriminating self-host fixed point. The current
  source is `current/src/compiler.talma`, with modules under
  `current/lib/cmp/`.
- The live library roots are `stdlib/lib/std/`, `collections/lib/std/`, and
  `platform/lib/`; benchmark sources and records live under `benchmarks/`,
  including `benchmarks/strings/`, `benchmarks/compiler/`, and
  `benchmarks/workloads/`.
- The previous retained `talma_k10` tier was the bounded stdlib direct-load/store path/dir/stat tier: it rotated `talma_k9` into retained `tiers/talma_k9/` (48 files, copy identity 48/48; 64 previous retained tiers at its freeze), kept 49 files in its frozen tree with compiler source and seed byte-identical to `tiers/talma_k9/`, changed only `stdlib/lib/std/dir.talma`, `stdlib/lib/std/path.talma`, and `stdlib/lib/std/stat.talma`, added `current/test/k10_dir_walk_probe.talma`, and added gate arms `K10a`, `K10b`, `K10c`, and `K10d`; target outcomes `T-W2`, `T-D1`, and `T-D2` met and `T-D3` not met with gap, owner, trigger, and falsifier in `docs/PERFORMANCE_PROGRESS.md`. The previous `talma_k9` is the bounded compiler hot-accessor and call-overhead reduction tier: it rotates `talma_k8` into retained `tiers/talma_k8/` (47 files, copy identity 47/47; 63 previous retained tiers in the map at its freeze), changes the four compiler modules `current/lib/cmp/base.talma`, `current/lib/cmp/borrow.talma`, `current/lib/cmp/reuse.talma`, and `current/lib/cmp/types.talma`, regenerates `current/frozen.clif` to 1281727 bytes with sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, adds `current/test/k9_compiler_probe.talma`, updates `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K9a`, `K9b`, `K9c`, and `K9d`. It kept the tier tree at 48 files, records target outcomes `T-C1` met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime tradeoff, asserts no timing threshold, adds no CI timing assertion, and leaves `F079` open with the seven `talma_k6` rows resolved.
- `talma_k8` is the bounded compiler buffer/list allocation-reduction tier: it rotates `talma_k7` into retained `tiers/talma_k7/` (45 files, copy identity 45/45; 62 previous retained tiers in the map at its freeze), changes only `current/lib/cmp/base.talma` with minimal call-site adjustments in `current/lib/cmp/loader.talma` and `current/lib/cmp/prelude.talma`, regenerates `current/frozen.clif` to 1278610 bytes with sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`, adds `current/test/k8_compiler_probe.talma`, `current/test/dir_walk_extended.py`, and `docs/PERFORMANCE_PROGRESS.md`, updates `docs/PERFORMANCE_BASELINE.md` and `docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K8a`, `K8b`, `K8c`, and `K8d`. It kept the tier tree at 47 files, makes no new primitive or workload-source change, records target outcomes `T-C1` not met, `T-C2` met, `T-C5` met, and `T-C3`/`T-C4` not met with the process-lifetime tradeoff, asserts no timing threshold, adds no CI timing assertion, and leaves `F079` open with the seven `talma_k6` rows resolved. The previous `talma_k7` tier is the pre-application performance milestone proposal and baseline record tier: it rotates `talma_k6` into retained `tiers/talma_k6/` (44 files, copy identity 44/44; 61 previous retained tiers in the map at its freeze), keeps compiler source and `current/frozen.clif` byte-identical to `tiers/talma_k6/` (copy identity 20/20, seed delta 0; seed 1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), adds `docs/PERFORMANCE_MILESTONE.md` and `docs/PERFORMANCE_BASELINE.md`, adds `current/test/milestone_policy.py` wired into `current/check-docs.sh` (`MILESTONE POLICY OK`), adds gate arms `K7a`, `K7b`, `K7c`, and `K7d`, kept the tier tree at 45 files, changes no compiler source, seed, or workload timing behavior, asserts no timing threshold and no performance improvement claim, and leaves `F079` open with the seven `talma_k6` rows resolved.
- Previous retained note: `talma_k7` is the pre-application performance milestone proposal and baseline record tier: it rotates `talma_k6` into retained `tiers/talma_k6/` (44 files, copy identity 44/44; 61 previous retained tiers in the map at its freeze), keeps compiler source and `current/frozen.clif` byte-identical to `tiers/talma_k6/` (copy identity 20/20, seed delta 0; seed 1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), adds `docs/PERFORMANCE_MILESTONE.md` and `docs/PERFORMANCE_BASELINE.md`, adds `current/test/milestone_policy.py` wired into `current/check-docs.sh` (`MILESTONE POLICY OK`), adds gate arms `K7a`, `K7b`, `K7c`, and `K7d`, kept the tier tree at 45 files, changes no compiler source, seed, or workload timing behavior, asserts no timing threshold and no performance improvement claim, and leaves `F079` open with the seven `talma_k6` rows resolved. The previous `talma_k6` tier is the bottleneck measurement and closure record tier: it rotates `talma_k5` into retained `tiers/talma_k5/` (42 files, copy identity 42/42; 60 previous retained tiers in the map at its freeze), keeps compiler source and `current/frozen.clif` byte-identical to `tiers/talma_k5/` (copy identity 20/20, seed delta 0; seed 1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), writes `current/BOTTLENECK_RESULTS.md` and `arcs/closure/ARC-CLOSURE.md`, resolves or re-justifies `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074` with recorded evidence, owner, trigger, reopen condition, falsifier, and smallest counterexample check, adds gate arms `K6a`, `K6b`, `K6c`, and `K6d` plus `current/test/bottleneck_policy.py`, kept the tier tree at 44 files, changes no compiler source, seed, or workload timing behavior, and asserts no timing threshold and no phase-2 tool claim. Retained `tiers/talma_k5/` rotated `talma_k4` to retained
  `tiers/talma_k4/` (40 files, copy identity 40/40; 59 previous retained
  tiers), changes only `current/lib/cmp/borrow.talma` in the compiler source,
  regenerates `current/frozen.clif` to 1277522 bytes with sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`, adds
  `current/test/f078_stat_binding_drop.talma` and
  `current/test/f078_nested_let_control.talma`, records `F078` (`closure:2`),
  adds `arcs/closure/ARC-AMENDMENT.md`, adds gate arms `K5a`, `K5b`, `K5c`,
  and defers the one-cell `Stat` `F008`/`F029` measurement/re-justification
  and bottleneck closure record stage to `talma_k6`; retained `tiers/talma_k5/` holds 42
  files and the current `talma_k6` tree holds 44 files. Retained `tiers/talma_k4/` rotates `talma_k3` to retained
  `tiers/talma_k3/` (39 files, 58 previous retained tiers), keeps every
  compiler source, loader, and seed byte-identical to `tiers/talma_k3/` (copy
  identity 20/20, seed delta 0; 40 files at its freeze), adds the five
  committed pre-tool workloads under `benchmarks/workloads/` with Talma, C,
  and Rust peers, protocol `benchmarks/workloads/README.md`, runner
  `benchmarks/workloads/run.sh`, and record `benchmarks/workloads/RESULTS.md`,
  resolves `F037` and `F051` with recorded evidence, and adds gate arms `K4a`,
  `K4b`, `K4c`, `K4d` and the checker
  `current/test/workload_benchmark_policy.py`; `tiers/talma_k4/frozen.clif`
  is 1275431 bytes with sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`.
  Retained `tiers/talma_k3/` records are
  `tiers/talma_k3/PROPOSAL.md`, `tiers/talma_k3/FREEZE_READINESS.md`, and
  `tiers/talma_k3/COMPILER_BENCHMARK.md`; it rotates
  `talma_k2` to retained
  `tiers/talma_k2/` and changes `cmp/base` decimal formatting for `i64` min and
  `cmp/prelude` implicit `malloc` extern injection for compiler-synthesized
  tuple/data/closure allocation: it closes `F069`, `F077`, `F013`, and `F061`
  with before-failing and after-passing reproducers, interposer and Valgrind
  evidence with host skips named, and gate arms `K3a`-`K3f`, and records the
  parent-versus-child compiler benchmark delta in
  `tiers/talma_k3/COMPILER_BENCHMARK.md`. Retained `tiers/talma_k2/` rotates
  `talma_k1` to retained `tiers/talma_k1/`, closes `F020`, `F027`, `F045`, and
  `F065` with gate arms `K2a`-`K2f`, and preserves the prior closure evidence.
  Retained `tiers/talma_k1/` opens
  `arcs/closure/ARC-PROPOSAL.md`, adds `F077` (`closure:1`), retires the
  non-shipped CHAMP collision prototype findings with the shipped fail-closed
  `exit 136` guard, and closes compiler-buffer findings by the recorded
  measured bound (151192 KiB peak RSS, 114703032 requested bytes, `bufGrow`
  and `listGrow` geometric growth). Retained `tiers/talma_h3/` holds the
  compiler-performance baseline at `benchmarks/compiler/RESULTS.md` with
  protocol `benchmarks/compiler/README.md`; retained `tiers/talma_k1/frozen.clif`
  preserves the `talma_h3` seed byte-identically (copy identity 20/20, seed
  delta 0, 1,232,448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`).
- The current frozen seed is `current/frozen.clif` (1351823 bytes, sha256
  `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`), a
  +76392-byte delta from retained `tiers/talma_k4/frozen.clif` (1,275,431
  bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; copy
  identity 40/40 for retained `tiers/talma_k4/`), from parent seed
  `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256
  `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), from previous retained
  `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`), from previous retained
  `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256
  `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`); the previous `talma_k10` seed
  was 1281727 bytes with sha256
  `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`,
  the previous `talma_k8` seed
  is 1278610 bytes with sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`,
  a +3179-byte delta from retained `tiers/talma_k4/frozen.clif`; retained
  `tiers/talma_k3/frozen.clif` keeps the prior 1,275,431-byte seed with copy
  identity 39/39, and retained `tiers/talma_k2/frozen.clif` preserves the
  prior 1,266,105-byte seed (1266105 bytes) with sha256
  `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`.
- Current correctness gate: `bash current/check-step.sh`.
- Current static documentation, findings, and root-hygiene check:
  `bash current/check-docs.sh`.
- Current milestone records: `docs/PERFORMANCE_MILESTONE.md` (targets T-W1 through T-W5, T-C1 through T-C5, and T-D1 through T-D3, protocol, decision gate, falsifiers, instrument limits), `docs/PERFORMANCE_BASELINE.md` (current-condition workload, compiler self-compile, and extended `dir_walk` baseline plus post-change compiler baseline), and `docs/PERFORMANCE_PROGRESS.md` (bounded increment progress, target outcomes, and tradeoff); static checkers `current/test/milestone_policy.py`, `current/test/license_policy.py` (`LICENSE POLICY OK`), `current/test/instruction_cost_policy.py` (`INSTRUCTION COST POLICY OK`), and `current/test/buffer_release_policy.py` (`BUFFER RELEASE POLICY OK`), current gate arms `K19a`, `K19b`, `K19c`, `K19d`, previous retained gate arms `K18a`, `K18b`, `K18c`, `K18d`, previous retained gate arms `K17a`, `K17b`, `K17c`, `K17d`, previous retained gate arms `K16a`, `K16b`, `K16c`, `K16d`, `K14a`, `K14b`, `K14c`, `K14d`, no timing threshold, no CI timing assertion, and the historical `K13a`, `K13b`, `K13c`, `K13d`, `K12a`-`K12d`, `K10a`-`K10d`, `K9a`-`K9d`, `K8a`-`K8d`, and `K7a`-`K7d` arms; 72 previous retained tiers, retained `tiers/talma_k18/` 62 files copy identity 62/62, retained `tiers/talma_k17/` 59 files copy identity 59/59, retained `tiers/talma_k16/` 56 files copy identity 56/56, retained `tiers/talma_k14/` 54 files copy identity 54/54, retained `tiers/talma_k13/` 52 files copy identity 52/52, retained `tiers/talma_k12/` 51 files copy identity 51/51, retained `tiers/talma_k11/` 50 files copy identity 50/50, retained `tiers/talma_k10/` 49 files copy identity 49/49, retained `tiers/talma_k9/` 48 files copy identity 48/48, previous retained `tiers/talma_k8/` 47 files copy identity 47/47, and 67 current files.
- Current development focus: the closure arc `arcs/closure/ARC-PROPOSAL.md`
  (`talma_k1` through `talma_k5` closures and the `talma_k6` bottleneck
  measurement and closure record stage) and the `talma_k7` pre-application
  performance proposal and baseline are recorded. The previous retained `talma_k14`
  compiler branchless select lowering tier, under the corrected
  blocking-wait/watchdog instrument, records `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5`
  met, and `T-W3`, `T-C3`, and `T-C4` not met with their gaps, owners, triggers, and falsifiers (the `talma_k13`, `talma_k12`, and pre-correction outcomes are historical); the previous retained `talma_k13` tier recorded `T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met and `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met; the previous retained `talma_k12` tier recorded `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met and `T-W1`, `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met; while
  the process-lifetime `F049`/`F070` tradeoff is unchanged; the previous
  `talma_k10` bounded stdlib direct-load/store tier records `T-W2`, `T-D1`, and
  `T-D2` met, and `T-D3` not met with its gap, owner, trigger, and falsifier;
  the previous `talma_k9` bounded compiler hot-accessor and call-overhead reduction tier
  records `T-C1`, `T-C2`, and `T-C5` met, and `T-C3`/`T-C4` not met with the
  process-lifetime `F049`/`F070` tradeoff; the previous `talma_k8` bounded
  compiler buffer/list increment records `T-C2` and `T-C5` met, `T-C1` not met
  with remaining gap, and `T-C3`/`T-C4` not met with the same tradeoff. Downstream `bdu`, `bfd`, `bjq`, and `bgrep` live in
  separate repositories and start after the milestone is recorded as met or an
  explicit recorded waiver names the unmet targets; phase 1 item 5 libraries
  and item 6 performance primitives enter only with a named consumer need and
  measurement. Self-hosted tooling replacement is a separate deferred
  consumer; its prerequisites are in `docs/TOOL_LANGUAGE_PLAN.md`.
- No performance claim is made; measured results and their conditions live in
  the tier and benchmark records.

## Build and run

Prerequisites: Rust 1.99.1 with `cargo` (`rust-toolchain.toml`) and `cc`.

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
( ulimit -v 4000000; assembler/target/release/talma_assembler current/frozen.clif M8.o )
cc -o M8 M8.o
```

Then compile a root source file:

```sh
( ulimit -v 4000000; ./M8 path/to/root.talma > root.clif )
```

Run the correctness gate:

```sh
bash current/check-step.sh
```

The current gate finishes with `all checks passed (.clif size: 1351823 bytes)` (the parent retained `talma_k14` seed was 1338739 bytes, the previous retained `talma_k13` seed was 1327650 bytes, the previous retained `talma_k12` seed was 1324308 bytes, and the previous retained `talma_k10` seed was 1281727 bytes).
The static check is `bash current/check-docs.sh`.

## Repository map

- `current/` holds the current tier (`talma_k19`, 67 files); retained `tiers/talma_k18/` holds 62 files with copy identity 62/62, 62 pinned sha256 rows, retained `tiers/talma_k17/` holds 59 files with copy identity 59/59, 59 pinned sha256 rows, retained `tiers/talma_k16/` holds 56 files with copy identity 56/56, retained `tiers/talma_k14/` holds 54 files with copy identity 54/54, retained `tiers/talma_k13/` holds 52 files with copy identity 52/52, retained `tiers/talma_k12/` holds 51 files with copy identity 51/51, retained `tiers/talma_k11/` holds 50 files with copy identity 50/50, retained `tiers/talma_k10/` holds 49 files with copy identity 49/49, the previous retained `tiers/talma_k9/` held 48 files with copy identity 48/48, the previous retained `tiers/talma_k8/` held 47 files with copy identity 47/47, and the map holds 72 previous retained tiers. Current tier files:
  `current/src/compiler.talma`, `current/lib/cmp/`, `current/frozen.clif`,
  `current/check-step.sh`, `current/check-docs.sh`, `current/PROPOSAL.md`,
  `current/FREEZE_READINESS.md`, `current/COMPILER_BENCHMARK.md`, `current/BOTTLENECK_RESULTS.md`, the `F078` fixtures, the `F079` fixtures `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, and `current/test/`
  including `current/test/milestone_policy.py`, `current/test/license_policy.py`, `current/test/bottleneck_policy.py`, `current/test/workload_benchmark_policy.py`, `current/test/k14_select_probe.talma`, `current/test/k13_byte_mask_probe.talma`, `current/test/k12_inline_probe.talma`, `current/test/k11_inline_probe.talma`, `current/test/k10_dir_walk_probe.talma`, `current/test/k9_compiler_probe.talma`, `current/test/k8_compiler_probe.talma`, and `current/test/dir_walk_extended.py`.
- `tiers/` holds the 72 previous retained tiers, including `tiers/talma_k18/`, `tiers/talma_k17/`, `tiers/talma_k16/`, `tiers/talma_k14/`, `tiers/talma_k13/`, `tiers/talma_k12/`, `tiers/talma_k11/`, `tiers/talma_k10/`, `tiers/talma_k9/`, `tiers/talma_k8/`, `tiers/talma_k7/`, `tiers/talma_k6/`, `tiers/talma_k5/`, `tiers/talma_k4/`,
  `tiers/talma_k3/`, `tiers/talma_k2/`, `tiers/talma_k1/`,
  `tiers/talma_h2/`, and `tiers/talma_h3/`; the historical 56 previous
  retained tiers count stays recorded in retained tiers, retained
  `tiers/talma_k3/` keeps the 57 previous retained tiers count, and retained
  `tiers/talma_k4/` records the 58 previous retained tiers count at its
  freeze; `docs/TIERS.md` explains the prefixes and the current gate. Retired
  tiers are under `archive/tiers/`.
- Live library and benchmark roots are `stdlib/lib/std/`, `collections/lib/std/`,
  `platform/lib/`, and `benchmarks/`, including `benchmarks/workloads/`.
- Arc records and decision workspaces are under `arcs/`: `arcs/compiler/`,
  `arcs/prereqs/`, `arcs/strings/`, `arcs/surface/`, and `arcs/closure/` with
  `arcs/closure/ARC-PROPOSAL.md`, `arcs/closure/ARC-AMENDMENT.md`, and `arcs/closure/ARC-CLOSURE.md`.
- Supporting paths are `assembler/`, `docs/`, `tools/`, `.github/`, `archive/`,
  and the root files.
- Historical material is under `archive/` and `docs/history/`; see
  `archive/README.md` for the path mapping.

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
