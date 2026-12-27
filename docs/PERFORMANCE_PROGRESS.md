## talma_k17 summary

This record covers the `talma_k17` record-only fixed-input compiler instruction cost instrument using single-event `perf stat -e instructions:u`, preserving the `talma_k16`, `talma_k14`, `talma_k13`, `talma_k12`, `talma_k11`, `talma_k10`, `talma_k9`, `talma_k8`, and earlier history below. The `talma_k17` tier with gate arms `K17a`, `K17b`, `K17c`, and `K17d` rotates `talma_k16` into retained `tiers/talma_k16/` (56 files, copy identity 56/56, 56 pinned sha256 rows; 70 previous retained tiers in the current map), keeps 59 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k16/`, and adds `current/INSTRUCTION_COST.md`, `current/test/perf_instructions.py`, and `current/test/instruction_cost_policy.py` emitting `INSTRUCTION COST POLICY OK`. `current/frozen.clif` stays 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`; parent `tiers/talma_k14/frozen.clif` stays 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point stays `clif_B == clif_C == current/frozen.clif` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_A != clif_B`. The first `talma_k16` transition measurement is record-only, not a gate, and asserts no timing threshold and no CI timing assertion: old median `3646226141` instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), per-side spread old `0.000000%` and new `0.000001%`, same-binary control spread `0.000001%`, emitted CLIF `clif_A != clif_B` so the delta is not emission-neutral, beside the k16 wall delta `0.193249` s to `0.177639` s (`-8.08%`). `F079` stays resolved with `closure:3`; `rows=79` and `closure=3` are retained; the `F049`/`F070` process-lifetime tradeoff is unchanged.

## talma_k17 conditions and commands

`(measured)` Host `hakim-linux`, kernel `7.3.8-378.current`, perf version `7.3.9`, `perf_event_paranoid=2`, probe `perf stat -e instructions:u -- true` returned `161482 instructions:u`. CPU pin `cpu 0 (taskset -c 0)`, `LC_ALL=C`, one warm-up per compiler, 3 measured runs per side, interleaved old,new,control_a,control_b, compile caps 4 GB vmem and 60 s, run caps 32 GB vmem and 60 s, `ulimit -c 0`. Exact first-record command: `python3 -B current/test/perf_instructions.py --old-seed tiers/talma_k14/frozen.clif --new-seed current/frozen.clif --input current/src/compiler.talma --include current/lib --runs 3 --cpu 0`. Self-test command: `python3 -B current/test/perf_instructions.py --self-test`. Policy command: `python3 -B current/test/instruction_cost_policy.py --root .`. Input `current/src/compiler.talma` sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`.

## talma_k17 compiler fixed point and source allowlist

`(measured)` `current/src/compiler.talma` and all `current/lib/cmp/*.talma` modules are byte-identical to `tiers/talma_k16/` (copy identity 20/20); `current/frozen.clif` is byte-identical to `tiers/talma_k16/frozen.clif` (1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`). The fixed point stays `clif_B == clif_C == current/frozen.clif` and `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` against parent `tiers/talma_k14/frozen.clif`. Falsifier: any compiler source or seed byte difference from `tiers/talma_k16/`.

## talma_k17 before and after compiler self-compile measurements

`(measured)` First record on parent `tiers/talma_k14/frozen.clif` and child `current/frozen.clif` compiling `current/src/compiler.talma` with `-I current/lib`: old warm-up `3646226151`, new warm-up `2913376606`; old per-run `3646226148`, `3646226133`, `3646226141`; new per-run `2913376594`, `2913376615`, `2913376611`; control_a per-run `2913376596`, `2913376611`, `2913376610`; control_b per-run `2913376626`, `2913376618`, `2913376626`. Old median `3646226141` instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), old spread `0.000000%`, new spread `0.000001%`, same-binary control spread `0.000001%`. Emitted CLIF old `1350425` bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and new `1351823` bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`, so `clif_A != clif_B` and the delta is not emission-neutral. Environment context medians: wall `0.190000` s old and `0.170000` s new, user `0.170000` s old and `0.150000` s new, sys `0.020000` s old and `0.010000` s new, peak RSS `118928` KiB old and `118744` KiB new; the k16 wall delta from `current/COMPILER_BENCHMARK.md` is `0.193249` s to `0.177639` s (`-8.08%`). Wall is not the cost metric.

## talma_k17 target outcomes

Corrected-instrument outcomes are carried unchanged: `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met with gaps, owners, triggers, and falsifiers. `F049`/`F070` process-lifetime buffers keep `T-C3`/`T-C4` not met with unchanged owner, trigger, closure criterion, and falsifier. No new full workload timing measurement is recorded; workload output equality holds at three sizes with `bash benchmarks/workloads/run.sh --check` and no record write.

## talma_k17 probe, helper, and instrument evidence

`(measured)` `python3 -B current/test/perf_instructions.py --self-test` exits 0 with `SELF-TEST OK: parse=ok single_event=ok lc_all=C warmup=2 interleave=old,new,control_a,control_b spread=ok control=ok fixed_input=ok include=ok clif_equality=ok determinism_fault=rejected context_fields=ok` (2.75 s local). The instrument rejects a missing count, a non-single-event line, a scaling percentage, and an unsupported event marker; it records emitted CLIF bytes, peak RSS, and wall/user/sys time as environment context only. The skip path prints `[skip] perf instructions:u unavailable: ... (perf_event_paranoid=...)` and exits 0 unless `--require-perf` is passed; it never substitutes wall time.

## talma_k17 fire-on-fault and gate evidence

K17a checks rotation, retained `tiers/talma_k16/` copy identity 56/56 and 56 pinned hashes, previous pin counts h1 through k16, exact 59-file current list, seed and compiler copy identity 20/20 with `tiers/talma_k16/`, eight stdlib hashes unchanged, compiler and workload `--check`, fixed point, and fault arms for extra/missing current files, changed seed byte, changed compiler module, mutated retained k16 pin, and changed current file list. K17b checks the instruction-cost policy positive, script syntax and help, stub-perf self-test, and fire-on-fault arms for missing warm-up, non-interleaved ordering, accepted multi-event or scaled output, wall used as instruction count, missing CLIF equality/determinism check, missing same-binary control, a numeric timing threshold in the record, and a claim that a timing rule is enforced by CI. K17c checks the unavailable-perf skip path, the local parent/child seed measurement when the probe succeeds, byte-identical repeat CLIF, and recorded old/new CLIF equality or difference without asserting an instruction range or timing threshold; Valgrind host-skip pins and compiled-probe clean checks remain. K17d checks findings, docs, root, milestone, progress, workload, license, and instruction-cost policies positive with `rows=79`, `closure=3`, `F079` resolved, `F049`/`F070` and carried rows unchanged, and fire-on-fault arms for missing record tokens, mutated protocol field, mutated first-record seed or input hash, stale `talma_k16` current-tier phrase in `README.md` and `BENCHMARKS.md`, dropped row, changed frozen pin, changed license/frozen-tree hash, and root layout token. No timing threshold is asserted and no CI timing assertion is added.

## talma_k17 remaining gaps and next step

`T-W3` remains not met with its recorded gap, owner, trigger, and falsifier; `T-C3`/`T-C4` remain not met under the unchanged `F049`/`F070` process-lifetime tradeoff. `F079` is resolved; `F011` and the seven resolved `talma_k6` rows keep unchanged carried dispositions. The instruction-cost instrument is record-only; wall remains an environment signal. No new primitive, module, pass, compiler source, seed, stdlib, or workload-source change is added.

## talma_k17 non-claims

- No timing threshold is asserted and no CI job gains a timing assertion.
- No performance improvement claim is made beyond the measured conditions; the first record delta is not emission-neutral because `clif_A != clif_B`.
- Wall time is an environment signal and is not the cost metric.
- No new primitive, stdlib change, or workload-source change is included.
- No phase-2 tool claim is made; `F049`/`F070` process-lifetime tradeoffs are unchanged.

## talma_k16 summary

This record covers the `talma_k16` compiler RC ownership closure increment, preserving the `talma_k14`, `talma_k13`, `talma_k12`, `talma_k11`, `talma_k10`, `talma_k9`, `talma_k8`, and earlier history below. The `talma_k16` tier with gate arms `K16a`, `K16b`, `K16c`, and `K16d` is the compiler RC ownership closure for unbound owned drop-tracked argument temporaries passed to borrow-classified parameters. It resolves `F079` (`closure:3`) by changing only `current/lib/cmp/rc.talma` (sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`) and `current/lib/cmp/borrow.talma` (sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`) and keeping `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; the other 16 `current/lib/cmp/*.talma` modules are byte-identical to retained `tiers/talma_k14/` (54 files, copy identity 54/54), `current/` has 56 files, and `tiers/` holds 69 previous retained tiers. It adds `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, regenerates `current/frozen.clif` to 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` from parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), and records fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif`. The `compiler/RC ownership tier` closure evidence: before-failing parent k14 `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1 blocks`; after-passing child k16 `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output, and fire-on-fault `K16b`; bound-let control `current/test/f079_buffer_rebuild_control.talma` stays balanced on both; `tiers/talma_c3/test/arr_rebuild.talma` records `MFL 4 4 0 136` on both; `LICENSE POLICY OK` remains enforced. Compiler benchmark medians: self-compile 0.177639 s, peak RSS 117884 KiB, interposer malloc/free/live/requested 2468649/56/2468593/88864584, scaling medians single M=250 0.005291 s, M=500 0.012302 s, M=1000 0.034138 s, modules K=10 0.005216 s, K=20 0.010158 s, K=40 0.025041 s. The `docs/PERFORMANCE_PROGRESS.md` record carries the corrected target outcomes; no timing threshold is asserted and no CI timing assertion is added.

## talma_k16 conditions and commands

Measurements use the protocol in `docs/PERFORMANCE_MILESTONE.md`; compile caps are 4 GB vmem and 60 s, run caps are 32 GB vmem and 60 s, and Valgrind 3.28.1 is the leak and invalid-access instrument. Commands include `bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k14/frozen.clif --out current/COMPILER_BENCHMARK.md`, `bash benchmarks/compiler/run.sh --check`, `bash benchmarks/workloads/run.sh --check`, `bash current/check-docs.sh`, and `/usr/bin/time -p bash current/check-step.sh`.

## talma_k16 compiler fixed point and source allowlist

`(measured)` Build chain from parent seed `tiers/talma_k14/frozen.clif`: `clif_A` is 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e`; `clif_B` and `clif_C` are 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` with `clif_B == clif_C == current/frozen.clif`; `clif_A != clif_B` records the active pass. Changed compiler source is `current/lib/cmp/rc.talma` sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca` and `current/lib/cmp/borrow.talma` sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`; `current/src/compiler.talma` and the other 16 `current/lib/cmp/*.talma` modules (17 unchanged compiler source files) stay unchanged relative to `tiers/talma_k14/`.

## talma_k16 before and after compiler self-compile measurements

`(measured)` Parent `tiers/talma_k14/frozen.clif` to child `current/frozen.clif`: self-compile median 0.193249 s to 0.177639 s (-8.08%), peak RSS 118140 to 117884 KiB (-0.22%), malloc 2479408 to 2468649 (-0.43%), free 55 to 56 (+1.82%), live 2479353 to 2468593 (-0.43%), requested bytes 88909720 to 88864584 (-0.05%), single M=250 0.005464 to 0.005291 s (-3.16%), M=500 0.013012 to 0.012302 s (-5.46%), M=1000 0.036918 to 0.034138 s (-7.53%), modules K=10 0.005326 to 0.005216 s (-2.07%), K=20 0.010593 to 0.010158 s (-4.10%), K=40 0.027835 to 0.025041 s (-10.04%); all deltas are within the 10% margin. `F049`/`F070` process-lifetime buffers keep `T-C3`/`T-C4` not met with unchanged owner, trigger, closure criterion, and falsifier.

## talma_k16 target outcomes

Corrected-instrument outcomes carried unchanged from the `talma_k14` record: `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met with gaps, owners, triggers, and falsifiers. No new full workload timing measurement is recorded in this increment; workload output equality holds at three sizes with `bash benchmarks/workloads/run.sh --check` and no record write.

## talma_k16 probe, helper, and instrument evidence

`(measured)` `current/test/f079_buffer_rebuild_drop.talma` reproduces the retained `reuse_buffer_nofire` leak: parent k14 exits 0 with empty stdout, interposer `MFL 3 2 1 82`, and Valgrind `definitely lost: 40 bytes in 1 blocks`; child k16 exits 0 with byte-identical output, `MFL 3 3 0 82`, `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, and Valgrind clean. `current/test/f079_buffer_rebuild_control.talma` gives `MFL 3 3 0 82` and Valgrind clean on parent and child. `tiers/talma_c3/test/arr_rebuild.talma` records `MFL 4 4 0 136` on both; no `F011` or `arr_rebuild` closure is claimed. Fault compilers for disabled fix, corrupted drop target, and overbroad bare-TVar drop compile, assemble, link, run, and are rejected by `K16b`.

## talma_k16 fire-on-fault and gate evidence

K16a checks rotation, retained `tiers/talma_k14/` 54/54 copy identity, 54 pinned hashes, previous pin counts, the 56-file current list, the two-module allowlist for `current/lib/cmp/rc.talma` and `current/lib/cmp/borrow.talma`, stdlib hashes, fixed point, and revert-to-k14 faults. K16b checks the emitted-CLIF structural guard positive and the three fault compilers; when Valgrind is absent it emits `K16b Valgrind skip` and keeps the structural guard, interposer MFL assertions, parent/child parity, and fault-compiler rejections active without touching missing `.vg` logs, while hosts with Valgrind keep the parent leak, child clean, and control clean assertions. K16c checks parent/child parity on inherited probes and workloads, Valgrind, interposer counts, parity guards, `arr_rebuild` `MFL 4 4 0 136`, and the compiler benchmark delta. K16d checks findings, docs, root hygiene, milestone, progress, workload, and license policies positive and with 21 fire-on-fault arms, including live-doc stale F079 open and k14 current-tier/count phrase rejection across the maintained docs, `docs/TOOL_LANGUAGE_PLAN.md` K16 token and stale-phrase checks, and the progress stale single-module allowlist guard. `F079` is resolved with `closure:3`, `rows=79` and `closure=3` are retained, and `LICENSE POLICY OK` is enforced.

## talma_k16 remaining gaps and next step

`T-W3` remains not met with its recorded gap, owner, trigger, and falsifier; `T-C3`/`T-C4` remain not met under the unchanged `F049`/`F070` process-lifetime tradeoff. `F079` is resolved; `F011` and the seven resolved `talma_k6` rows keep unchanged carried dispositions. No new primitive, module, pass, or stdlib change is added.

## talma_k16 non-claims

- No timing threshold is asserted and no CI job gains a timing assertion.
- No performance improvement claim is made beyond the measured conditions.
- No new primitive, stdlib change, or workload-source change is included.
- No phase-2 tool claim is made; `F049`/`F070` process-lifetime tradeoffs are unchanged.

## talma_k14 summary

This record covers the `talma_k14` compiler branchless select lowering increment, preserving the `talma_k13`, `talma_k12`, `talma_k11`, `talma_k10`, `talma_k9`, `talma_k8`, and earlier history below. The baseline on `main` is commit `f25418a9b84b75246e45baef16e42c952beddbc8` (PR #15 `Add AGPL-3.0-only license and project intent statement`). The tier preserves the #15 `AGPL-3.0-only` license statement verbatim and keeps the compiler source, seed, probe bytes, and recorded measurements unchanged from the earlier `talma_k14` branch head `7bd8885e94fa6da219506120473cdc637c6648e9`. The parent compiler is built from retained `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`); the child compiler is built from `current/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`).

The retained baseline tree has 52 files with copy identity 52/52 against `tiers/talma_k13/`; the new current tree has 54 files and `tiers/` has 68 previous retained tiers; the additional file is `current/test/license_policy.py` (sha256 `2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`), which enforces the `AGPL-3.0-only` license policy across root `LICENSE` (34562 bytes, sha256 `26c19cfed9a4bf777a4cc61e2b6f2eeed68ca58a4ab65fed300fe40f3e5a3321`), the README license blockquote, the `docs/TOOL_LANGUAGE_PLAN.md` `License (2026-12-23)` decision, `License evolution` watch item, and hyperfart host-measurement paragraph, the `tools/root_hygiene.py` `LICENSE` allowlist, package manifests (`assembler/Cargo.toml` sha256 `20730ec11f107813a7aec64f7639df09ab77a3c31d1dbed38983db68f87e1ec9` with no license field; any manifest license must be `AGPL-3.0-only`), and frozen `tiers/**`/`archive/**` content. The bounded compiler change edits only `current/lib/cmp/emit.talma` (sha256 `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and `current/lib/cmp/bytes.talma` (sha256 `468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k14_select_probe.talma`, and leaves all eight stdlib modules unchanged. The branchless select lowering emits one CLIF `select` instruction for a pure scalar value-position `TIf` whose condition is emitted normally once and whose arms are select-safe scalar expressions (literals, variables, total pure integer builtins with matching arity, and nested select-safe conditionals) bounded to at most 16 Term nodes per arm; non-selectable conditionals and tail-position conditionals keep the existing branch/block lowering.

Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met): `T-W5` closes the `sort_map` ratio gap with same-session before median 0.274415 s and T/C-O2 1.06x to after median 0.183057 s, C-O2 0.257602 s, Rust 0.259745 s, T/C-O2 0.71x, T/Rust 0.70x, and output equality; `T-W1` remains met at 0.162792 s with T/C-O2 1.78x and T/Rust 0.82x; `T-W2` remains met at 0.011482 s with T/C-O2 1.20x and T/Rust 1.01x; `T-W3` remains not met at 0.141501 s, T/C-O2 1.99x, T/Rust 2.81x; `T-W4` remains met at 0.087818 s with T/C-O2 0.96x and T/Rust 0.89x; extended `dir_walk` N=21 after median 0.011575 s with floor separation 14.30x; the `talma_k13`, `talma_k12`, and pre-correction outcomes are historical. No timing value is a CI pass/fail rule and no CI job gains a timing assertion.

## talma_k14 conditions and commands

Measurements use the protocol in `docs/PERFORMANCE_MILESTONE.md`: host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, gcc `(Solus) 15.2.1 20260604`, rustc `1.99.1 (58cf8f9c3 2026-10-13)`, Python `3.14.11`, assembler `assembler/target/release/talma_assembler`, caps 4 GB compile vmem and 32 GB run vmem with 60 s per process, one warm-up, N=9 for workloads and compiler, N=21 for extended `dir_walk`, output equality with `cmp` before timing, and a quiet host check that passed before every run.

Exact commands:

```sh
cmp clif_B current/frozen.clif && cmp clif_C current/frozen.clif
! cmp -s clif_A clif_B
bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k13/frozen.clif --out current/COMPILER_BENCHMARK.md
bash benchmarks/compiler/run.sh --check
bash benchmarks/workloads/run.sh --seed tiers/talma_k13/frozen.clif --out /tmp/k14_before_workloads.md
bash benchmarks/workloads/run.sh --seed current/frozen.clif --out /tmp/k14_after_workloads.md
bash benchmarks/workloads/run.sh --check
python3 -B current/test/dir_walk_extended.py --seed tiers/talma_k13/frozen.clif --out /tmp/k14_before_extdirwalk.md
python3 -B current/test/dir_walk_extended.py --seed current/frozen.clif --out /tmp/k14_after_extdirwalk.md
bash current/check-docs.sh
/usr/bin/time -p bash current/check-step.sh
```

## talma_k14 compiler fixed point and source allowlist

`(measured)` Build chain from parent seed `tiers/talma_k13/frozen.clif`: `P` (k13) compiles the new sources to `clif_A` 1339587 bytes sha256 `398a1d83be77710ac8d7bf36a88a33456a711cd7af12e8af70d0344d525da031`; build `A` from `clif_A`; `A` compiles the new sources to `clif_B` 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; build `B` from `clif_B`; `B` compiles the new sources to `clif_C` equal to `clif_B`. `cmp` exits 0 for `clif_B == clif_C == current/frozen.clif`; `A` and `B` self-emit equal the seed; `clif_A != clif_B` with `cmp` exit 1 shows the active select lowering because `clif_A` is emitted by the parent k13 compiler and `clif_B` by the child k14 compiler. The k2 precedent (`tiers/talma_k2/FREEZE_READINESS.md` lines 53-60) recorded `clif_A` 1273026 bytes sha256 `be682dc626301271a9dd1724b6b2cf3b4260abd3237f9f4bbfd96b81bde76937`, `clif_B` 1266105 bytes sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`, and used `clif_B == clif_C` as the freeze gate.

The two changed compiler files are `current/lib/cmp/emit.talma` and `current/lib/cmp/bytes.talma`; `current/src/compiler.talma` keeps its hash and the other 16 `current/lib/cmp/*.talma` modules stay byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`). All eight stdlib modules keep their recorded k13 hashes: `args.talma` `fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8`, `bytes.talma` `23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d`, `dir.talma` `c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0`, `env.talma` `3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b`, `io.talma` `fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499`, `path.talma` `2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e`, `stat.talma` `aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd`, `sys.talma` `1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7`. Falsifier: any `cmp` difference in `clif_B == clif_C == current/frozen.clif`, any `A`/`B` self-emit difference from the seed, any `clif_A == clif_B` equality, or any unexpected module hash change.

## talma_k14 before and after compiler self-compile measurements

`(measured)` `current/COMPILER_BENCHMARK.md` records the same-session parent-versus-child compiler benchmark under the compiler protocol with quiet check, N=9, one warm-up, emitted CLIF equality with `current/frozen.clif`, and fixture two-run equality. Parent seed is `tiers/talma_k13/frozen.clif`; child seed is `current/frozen.clif`. Every matched metric is within the pre-stated 10% regression margin: self-compile median 0.186240 s parent to 0.185602 s child (delta -0.000638 s, -0.34%), strict child-below-parent check passes; peak RSS 117348 to 116836 KiB (-0.44%), malloc 2456524 to 2456084 (-0.02%), free 55 to 55 (0.00%), live 2456469 to 2456029 (-0.02%), requested bytes 88200784 to 88187232 (-0.02%); scaling medians single M=250 0.005346 to 0.005318 s (-0.52%), single M=500 0.012638 to 0.012532 s (-0.84%), single M=1000 0.036246 to 0.036772 s (+1.45%), modules K=10 0.005400 to 0.005260 s (-2.60%), modules K=20 0.010094 to 0.010383 s (+2.86%), and modules K=40 0.026410 to 0.027041 s (+2.39%). Child min 0.183621 s, max 0.187140 s, variance 1.406e-06 s^2; empty-process floor 0.000846 s. The select lowering is one local value-position emission decision with a bounded 16-node arm walk and no new pass, module, or primitive. Falsifier: any matched metric delta above 10%, a child median not below the parent, or any output mismatch.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| T-C1 | self-compile median wall time | 0.665344 s | 0.186240 s | 0.185602 s | at or below 0.550 s | met | measured median above 0.550 s under the protocol |
| T-C2 | self-compile peak RSS | 151192 KiB | 117348 KiB | 116836 KiB | at or below 140000 KiB | met | measured peak RSS above 140000 KiB under the protocol |
| T-C3 | self-compile live count | 3668293 | 2456469 | 2456029 | at or below 1000 with malloc greater than free | not met | measured live count above 1000 or malloc not greater than free under the protocol |
| T-C4 | self-compile free count | 55 | 55 | 55 | at or above 3600000 | not met | measured free count below 3600000 under the protocol |
| T-C5 | self-compile requested bytes | 114703032 | 88200784 | 88187232 | at or below 100000000 | met | measured requested bytes above 100000000 under the protocol |

`T-C3`/`T-C4` stay not met under the unchanged `F049`/`F070` process-lifetime buffer tradeoff; owner later compiler-buffer release tier, trigger a later compiler-buffer release tier that adds buffer ownership/free, closure criterion live at or below 1000 and free at or above 3600000 under the protocol, falsifier measured live above 1000 or free below 3600000 under the protocol.

## talma_k14 target outcomes

Same-session workloads at the largest sizes under the corrected protocol; each row is a recorded goal in `docs/PERFORMANCE_MILESTONE.md`, not a CI rule.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| T-W1 | `literal_search` 256000000 buffer bytes N=9 Talma median and ratios | 0.415021 s, C-O2 0.114751 s, Rust 0.214980 s, T/C-O2 3.62x, T/Rust 1.93x (recorded k7) | 0.163309 s, C-O2 0.091539 s, Rust 0.199601 s, T/C-O2 1.78x, T/Rust 0.82x | 0.162792 s, C-O2 0.091465 s, Rust 0.199033 s, T/C-O2 1.78x, T/Rust 0.82x, output `256000000 62500 123 7999879687500` | median at or below 0.250 s; T/C-O2 at or below 2.00x; T/Rust at or below 1.25x | met | measured Talma median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x under the protocol |
| T-W2 | `dir_walk` 16384 files N=9 Talma median and ratios | 0.031886 s, T/C-O2 2.02x, T/Rust 2.01x (recorded k7) | 0.011735 s, C-O2 0.009696 s, Rust 0.011098 s, T/C-O2 1.21x, T/Rust 1.06x | 0.011482 s, C-O2 0.009590 s, Rust 0.011386 s, T/C-O2 1.20x, T/Rust 1.01x, output `16384 40 802777` | median at or below 0.020 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.25x | met | measured Talma median above 0.020 s, T/C-O2 above 1.25x, or T/Rust above 1.25x under the protocol |
| T-W3 | `json_filter` 1600000 JSON records N=9 Talma median and ratios | 0.264744 s, C-O2 0.114508 s, Rust 0.064543 s, T/C-O2 2.31x, T/Rust 4.10x | 0.141368 s, C-O2 0.071101 s, Rust 0.051413 s, T/C-O2 1.99x, T/Rust 2.75x | 0.141501 s, C-O2 0.070996 s, Rust 0.050435 s, T/C-O2 1.99x, T/Rust 2.81x, output `145600 39028` | median at or below 0.080 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.50x | not met | measured Talma median above 0.080 s, T/C-O2 above 1.25x, or T/Rust above 1.50x under the protocol |
| T-W4 | `expr_interp` 8000000 8-instruction groups N=9 Talma median and ratios | 0.164724 s, C-O2 0.114807 s, Rust 0.114839 s, T/C-O2 1.43x, T/Rust 1.43x | 0.084636 s, C-O2 0.091332 s, Rust 0.098796 s, T/C-O2 0.93x, T/Rust 0.86x | 0.087818 s, C-O2 0.091440 s, Rust 0.098498 s, T/C-O2 0.96x, T/Rust 0.89x, output `64000001 29913` | median at or below 0.130 s; T/C-O2 at or below 1.10x; T/Rust at or below 1.10x | met | measured Talma median above 0.130 s, T/C-O2 above 1.10x, or T/Rust above 1.10x under the protocol |
| T-W5 | `sort_map` 3200000 i64 elements N=9 Talma median and ratios | 0.314836 s, C-O2 0.264699 s, Rust 0.264718 s, T/C-O2 1.19x, T/Rust 1.19x | 0.274415 s, C-O2 0.257854 s, Rust 0.262303 s, T/C-O2 1.06x, T/Rust 1.05x | 0.183057 s, C-O2 0.257602 s, Rust 0.259745 s, T/C-O2 0.71x, T/Rust 0.70x, output `3200000 104856099188 14716` | median at or below 0.280 s; T/C-O2 at or below 1.05x; T/Rust at or below 1.05x | met | measured Talma median above 0.280 s, T/C-O2 above 1.05x, or T/Rust above 1.05x under the protocol |
| T-D1 | extended `dir_walk` N=21 Talma median at 16384 files | 0.020448 s (recorded k7 N=21) | 0.011605 s | 0.011575 s, output `16384 40 802777` | median at or below 0.020 s | met | measured N=21 median above 0.020 s under the protocol |
| T-D2 | extended N=21 ratios T/C-O2 and T/Rust | 1.89x and 1.65x (recorded k7 N=21) | T/C-O2 1.22x, T/Rust 1.05x | T/C-O2 1.22x, T/Rust 1.03x | T/C-O2 at or below 1.25x and T/Rust at or below 1.25x | met | measured ratio above 1.25x for either peer under the protocol |
| T-D3 | extended N=21 floor separation | 26.37x floor median (recorded k7 N=21) | 13.95x floor median (0.011605 s / 0.000832 s) | 14.30x floor median (0.011575 s / 0.000810 s) | Talma N=21 median at least 10x the N=21 empty-process floor | met | measured N=21 median below 10x the N=21 empty-process floor under the protocol |

Remaining gaps: `T-W3` median 0.141501 s against 0.080 s (gap 0.061501 s), T/C-O2 1.99x against 1.25x (gap 0.74x), T/Rust 2.81x against 1.50x (gap 1.31x); owner later workload/stdlib or JSON data-structure tier, trigger named consumer need for JSON parsing throughput, closure criterion measured median at or below 0.080 s with both ratios at or below goals and output equality, falsifier measured median above 0.080 s or either ratio above goal under the protocol. `T-W5` remaining gap: none; after median 0.183057 s is below the 0.280 s goal, T/C-O2 0.71x is below 1.05x, and T/Rust 0.70x is below 1.05x. `T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, and `T-D3` meet their goals. `T-C3`/`T-C4` stay not met under the unchanged `F049`/`F070` process-lifetime buffer tradeoff; owner compiler-buffer release tier, trigger a later compiler-buffer release tier that adds buffer ownership/free, closure criterion live at or below 1000 and free at or above 3600000 under the protocol, falsifier measured live above 1000 or free below 3600000 under the protocol.

## talma_k14 probe, helper, and instrument evidence

`(measured)` `current/test/k14_select_probe.talma` has expected stdout the 10-byte stream `K14 PROBE\n` and exit 0. It covers a pure `TVar`-arm value conditional, pure arithmetic arms, a nested select-safe conditional, a side-effecting condition evaluated once, a guarded `if` with a load arm that must remain a branch and not execute the null-pointer load, an arm with a call that must remain a branch and execute exactly once, an arm with `idiv` that must remain a branch, a `TLet` arm that must remain a branch, and an over-16-node pure arm that must remain a branch. Parent k13 CLIF is 16861 bytes sha256 `54afc0ebcef271c06f5479afc5398c806a12be06160807ead00104464a164c7e`; child k14 CLIF is 16491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`; both binaries exit 0 with the 10-byte `K14 PROBE\n` stream. Structural CLIF evidence: the pure value conditionals in the probe lower to `select` with `select vC, vThen, vElse` operand order, the side-effecting condition is evaluated once, and the load, call, `idiv`, `TLet`, and over-16-node arms keep `brif` branch/block lowering; `sort_map` `sift` lowers its inner value conditional `(if (icmpLt v1 v2) c2 child)` to one `select` while its load-bearing conditionals keep branch lowering.

`(measured)` Compiled-probe Valgrind reports `ERROR SUMMARY: 0 errors from 0 contexts` under the child build. Interposer compile counts are parent `27568/0/27568/996288` and child `27368/0/27368/990128`; the child difference is recorded because the select lowering changes compiler allocation counts. Compiler-binary Valgrind host skip reports `21 errors from 5 contexts` for both parent and child on the k14 probe, with the inherited `talma_k13` probe pin `33 errors from 8 contexts`, `talma_k12` probe pin `70 errors from 14 contexts`, `talma_k11` probe pin `74 errors from 14 contexts`, and `talma_k9` probe pin `133 errors from 17 contexts` preserved, while the compiled probe arm is clean; `F049`/`F070` process-lifetime buffers are retained. Fault compilers built from scratch source copies — select lowering disabled, select operands swapped, overbroad select including a load/effecting arm, corrupted lowering, and permissive arm-safety matching — compile, assemble, link, and run; each is rejected by structural guards or probe output/exit diagnostics. The inherited K12c corrupted-substitution and permissive-simple-argument fault compilers remain rejected.

## talma_k14 fire-on-fault and gate evidence

K14a checks rotation and pins (`tiers/talma_k13/` 52/52 copy identity, 52 pinned hashes, previous pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 / k3 39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47 / k9 48 / k10 49 / k11 50 / k12 51 / k13 52), the exact 54-file current list, current seed size/hash, the two-module compiler allowlist (`current/lib/cmp/emit.talma` and `current/lib/cmp/bytes.talma`) plus 17 unchanged compiler files, all eight stdlib hashes unchanged, fixed point `clif_B == clif_C == current/frozen.clif` with `A`/`B` self-emit equal to seed and `clif_A != clif_B` recorded with `clif_A` size/sha, and both `bash benchmarks/workloads/run.sh --check` and `bash benchmarks/compiler/run.sh --check`, with fire-on-fault arms (extra current file, missing current file, changed unallowed compiler modules, changed seed byte, unexpected stdlib change, retained `tiers/talma_k13` pin drift, fixed-point `clif_A == clif_B` fault arm, and a revert-current-change-to-k13 arm emitting `tiers/talma_k13/frozen.clif` and rejected by allowlist and seed guards). K14b checks the structural `select` guard positive on the probe and `sort_map`, a before-failing parent k13 compiler, and three fault compilers (select lowering disabled, select operands swapped, overbroad select including a load/effecting arm) compiled, linked, run, and rejected. K14c checks probe parent/child compile/output/exit parity, parent/child output parity for the k13/k12/k11/k10/k9/k8 probes and five workload sources, exact/block/semantic parity checks and the K9c 1% interposer bound, compiled-probe Valgrind, compiler-binary Valgrind host-skip pins with fault arms rejecting +1 error and +1 context, interposer counts, and corrupted/permissive fault compilers compiled, linked, run, and rejected. K14d checks findings/docs/root/milestone/progress/workload/license policies positive with `rows=79 sources=prereqs=51,compiler=25,closure=3`, `tiers=68 arcs=5`, `F079` open, `k13_pins=52`, and `LICENSE POLICY OK`, plus 22 fire-on-fault arms including the inherited eight, two K14d outcome arms on scratch copies of `README.md`, and twelve license-policy arms on scratch copies covering missing `LICENSE`, MIT `LICENSE`, MIT README statement, conflicting `Cargo.toml` license, removed `License (2026-12-23)` decision, removed `MITNC-1.0` rejection, removed `License evolution` watch item, removed hyperfart wording, root `LICENSE-MIT` and `COPYING` variants, removed root-hygiene `LICENSE` allowlist entry, and removed README `LICENSE` layout wording. `(measured)` Local final gate timing and CI results are recorded in `current/FREEZE_READINESS.md`. No timing pass/fail threshold is asserted.

## talma_k14 remaining gaps and next step

Under the corrected instrument, `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` are recorded met. `T-W3` remains not met with the gap, owner, trigger, and falsifier recorded above. The `talma_k13`, `talma_k12`, and pre-correction outcomes are historical. `F049`/`F070` process-lifetime buffers keep `T-C3`/`T-C4` not met; `F079` was tracked open at that freeze and resolved in `talma_k16`. No new primitive, SIMD, memchr, thread, or stdlib change is part of this tier.

## talma_k14 non-claims

- No timing threshold is asserted and no CI job gains a timing assertion.
- No performance claim is made beyond the measured conditions and recorded target outcomes; under the corrected instrument `T-W3` is not claimed met, and `T-W5` is claimed met at the recorded conditions.
- No new primitive, no stdlib change, and no workload-source change are included.
- `F079` was tracked open at that freeze and resolved in `talma_k16`; `rows=79` and `closure=3` are retained; no phase-2 tool claim is made.
- The select lowering is limited to pure scalar value-position conditionals with select-safe whitelisted arms, a 16-node per-arm bound, and the existing condition evaluation; non-selectable and tail-position conditionals keep branch/block lowering.

# Pre-application performance milestone progress record

## talma_k13 summary

This record covers the `talma_k13` compiler masked byte-load peephole increment, preserving the `talma_k12`, `talma_k11`, `talma_k10`, `talma_k9`, `talma_k8`, and earlier history below. The baseline on `main` is commit `e351501538f23155b84202b3fb65e4f940d20a43`. The parent compiler is built from retained `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`); the child compiler is built from `current/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`).

The retained baseline tree has 51 files with copy identity 51/51 against `tiers/talma_k12/`; the new current tree has 52 files and `tiers/` has 67 previous retained tiers. The bounded compiler change edits only `current/lib/cmp/emit.talma` (sha256 `59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and `current/lib/cmp/bytes.talma` (sha256 `6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k13_byte_mask_probe.talma`, and leaves all eight stdlib modules unchanged. The masked byte-load peephole emits one `uload8.i64` instruction for the exact pattern `(iand (loadI8 p) 255)` in both operand orders in place of `load.i8` + `sextend.i64` + `band`, with no change to unmasked `loadI8` semantics, non-load `(iand x 255)`, or workload source.

Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met): `T-W1` closes the `literal_search` ratio gap with same-session before median 0.185830 s and T/C-O2 2.02x to after median 0.160059 s and T/C-O2 1.76x, T/Rust 0.81x, and output equality; `T-W3` remains not met at 0.140290 s, T/C-O2 2.00x, T/Rust 2.79x; `T-W5` remains not met at 0.277455 s, T/C-O2 1.08x, T/Rust 1.06x; the `talma_k12` and pre-correction outcomes are historical. No timing value is a CI pass/fail rule and no CI job gains a timing assertion.

## talma_k13 conditions and commands

Measurements use the protocol in `docs/PERFORMANCE_MILESTONE.md`: host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, gcc `(Solus) 15.2.1 20260604`, rustc `1.99.1 (58cf8f9c3 2026-10-13)`, Python `3.14.11`, assembler `assembler/target/release/talma_assembler`, caps 4 GB compile vmem and 32 GB run vmem with 60 s per process, one warm-up, N=9 for workloads and compiler, N=21 for extended `dir_walk`, output equality with `cmp` before timing, and a quiet host check that passed before every run.

Exact commands:

```sh
cmp clif_B current/frozen.clif && cmp clif_C current/frozen.clif
! cmp -s clif_A clif_B
bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k12/frozen.clif --out current/COMPILER_BENCHMARK.md
bash benchmarks/compiler/run.sh --check
bash benchmarks/workloads/run.sh --seed tiers/talma_k12/frozen.clif --out /tmp/k13_before_workloads.md
bash benchmarks/workloads/run.sh --seed current/frozen.clif --out /tmp/k13_after_workloads.md
bash benchmarks/workloads/run.sh --check
python3 -B current/test/dir_walk_extended.py --seed tiers/talma_k12/frozen.clif --out /tmp/k13_before_extdirwalk.md
python3 -B current/test/dir_walk_extended.py --seed current/frozen.clif --out /tmp/k13_after_extdirwalk.md
bash current/check-docs.sh
/usr/bin/time -p bash current/check-step.sh
```

## talma_k13 compiler fixed point and source allowlist

`(measured)` Build chain from parent seed `tiers/talma_k12/frozen.clif`: `P` (k12) compiles the new sources to `clif_A` 1328552 bytes sha256 `1d890abe0107e87c009614a247730d5d1a133cfafc8ef433bc8d7078480594fd`; build `A` from `clif_A`; `A` compiles the new sources to `clif_B` 1327650 bytes sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`; build `B` from `clif_B`; `B` compiles the new sources to `clif_C` equal to `clif_B`. `cmp` exits 0 for `clif_B == clif_C == current/frozen.clif`; `A` and `B` self-emit equal the seed; `clif_A != clif_B` with `cmp` exit 1 shows the active peephole because `clif_A` is emitted by the parent k12 compiler and `clif_B` by the child k13 compiler. The k2 precedent (`tiers/talma_k2/FREEZE_READINESS.md` lines 53-60) recorded `clif_A` 1273026 bytes sha256 `be682dc626301271a9dd1724b6b2cf3b4260abd3237f9f4bbfd96b81bde76937`, `clif_B` 1266105 bytes sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`, and used `clif_B == clif_C` as the freeze gate.

The two changed compiler files are `current/lib/cmp/emit.talma` and `current/lib/cmp/bytes.talma`; `current/src/compiler.talma` keeps its hash and the other 16 `current/lib/cmp/*.talma` modules stay byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`). All eight stdlib modules keep their recorded k12 hashes: `args.talma` `fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8`, `bytes.talma` `23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d`, `dir.talma` `c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0`, `env.talma` `3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b`, `io.talma` `fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499`, `path.talma` `2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e`, `stat.talma` `aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd`, `sys.talma` `1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7`. Falsifier: any `cmp` difference in `clif_B == clif_C == current/frozen.clif`, any `A`/`B` self-emit difference from the seed, any `clif_A == clif_B` equality, or any unexpected module hash change.

## talma_k13 before and after compiler self-compile measurements

`(measured)` `current/COMPILER_BENCHMARK.md` records the same-session parent-versus-child compiler benchmark under the compiler protocol with quiet check, N=9, one warm-up, emitted CLIF equality with `current/frozen.clif`, and fixture two-run equality. Parent seed is `tiers/talma_k12/frozen.clif`; child seed is `current/frozen.clif`. Every matched metric is within the pre-stated 10% regression margin: self-compile median 0.184092 s parent to 0.182140 s child (delta -0.001952 s, -1.06%), strict child-below-parent check passes; peak RSS 116092 to 116092 KiB (0.00%), malloc 2436673 to 2436253 (-0.02%), free 55 to 55 (0.00%), live 2436618 to 2436198 (-0.02%), requested bytes 87588984 to 87576696 (-0.01%); scaling medians single M=250 0.005365 to 0.005220 s (-2.70%), single M=500 0.012520 to 0.012085 s (-3.47%), single M=1000 0.036861 to 0.036010 s (-2.31%), modules K=10 0.005304 to 0.005194 s (-2.07%), modules K=20 0.010463 to 0.010256 s (-1.98%), and modules K=40 0.026750 to 0.026532 s (-0.81%). Child min 0.181745 s, max 0.184482 s, variance 7.758e-07 s^2; empty-process floor 0.000832 s. The peephole is one local builtin emission match with no new pass, module, or primitive. Falsifier: any matched metric delta above 10%, a child median not below the parent, or any output mismatch.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k13 T-C1 | self-compile median wall time | 0.665344 s | 0.184092 s | 0.182140 s | at or below 0.550 s | met | measured median above 0.550 s under the protocol |
| talma_k13 T-C2 | self-compile peak RSS | 151192 KiB | 116092 KiB | 116092 KiB | at or below 140000 KiB | met | measured peak RSS above 140000 KiB under the protocol |
| talma_k13 T-C3 | self-compile live count | 3668293 | 2436618 | 2436198 | at or below 1000 with malloc greater than free | not met | measured live count above 1000 or malloc not greater than free under the protocol |
| talma_k13 T-C4 | self-compile free count | 55 | 55 | 55 | at or above 3600000 | not met | measured free count below 3600000 under the protocol |
| talma_k13 T-C5 | self-compile requested bytes | 114703032 | 87588984 | 87576696 | at or below 100000000 | met | measured requested bytes above 100000000 under the protocol |

`T-C3`/`T-C4` stay not met under the unchanged `F049`/`F070` process-lifetime buffer tradeoff; owner later compiler-buffer release tier, trigger a later compiler-buffer release tier that adds buffer ownership/free, closure criterion live at or below 1000 and free at or above 3600000 under the protocol, falsifier measured live above 1000 or free below 3600000 under the protocol.

## talma_k13 target outcomes

Same-session workloads at the largest sizes under the corrected protocol; each row is a recorded goal in `docs/PERFORMANCE_MILESTONE.md`, not a CI rule.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k13 T-W1 | `literal_search` 256000000 buffer bytes N=9 Talma median and ratios | 0.415021 s, C-O2 0.114751 s, Rust 0.214980 s, T/C-O2 3.62x, T/Rust 1.93x (recorded k7) | 0.185830 s, C-O2 0.091798 s, Rust 0.198819 s, T/C-O2 2.02x, T/Rust 0.93x | 0.160059 s, C-O2 0.091052 s, Rust 0.198807 s, T/C-O2 1.76x, T/Rust 0.81x, output `256000000 62500 123 7999879687500` | median at or below 0.250 s; T/C-O2 at or below 2.00x; T/Rust at or below 1.25x | met | measured Talma median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x under the protocol |
| talma_k13 T-W2 | `dir_walk` 16384 files N=9 Talma median and ratios | 0.031886 s, T/C-O2 2.02x, T/Rust 2.01x (recorded k7) | 0.011409 s, C-O2 0.009554 s, Rust 0.011177 s, T/C-O2 1.19x, T/Rust 1.02x | 0.011388 s, C-O2 0.009594 s, Rust 0.011159 s, T/C-O2 1.19x, T/Rust 1.02x, output `16384 40 802777` | median at or below 0.020 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.25x | met | measured Talma median above 0.020 s, T/C-O2 above 1.25x, or T/Rust above 1.25x under the protocol |
| talma_k13 T-W3 | `json_filter` 1600000 JSON records N=9 Talma median and ratios | 0.264744 s, C-O2 0.114508 s, Rust 0.064543 s, T/C-O2 2.31x, T/Rust 4.10x | 0.138335 s, C-O2 0.070359 s, Rust 0.050299 s, T/C-O2 1.97x, T/Rust 2.75x | 0.140290 s, C-O2 0.070159 s, Rust 0.050302 s, T/C-O2 2.00x, T/Rust 2.79x, output `145600 39028` | median at or below 0.080 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.50x | not met | measured Talma median above 0.080 s, T/C-O2 above 1.25x, or T/Rust above 1.50x under the protocol |
| talma_k13 T-W4 | `expr_interp` 8000000 8-instruction groups N=9 Talma median and ratios | 0.164724 s, C-O2 0.114807 s, Rust 0.114839 s, T/C-O2 1.43x, T/Rust 1.43x | 0.084622 s, C-O2 0.091485 s, Rust 0.099017 s, T/C-O2 0.92x, T/Rust 0.85x | 0.085236 s, C-O2 0.091533 s, Rust 0.098968 s, T/C-O2 0.93x, T/Rust 0.86x, output `64000001 29913` | median at or below 0.130 s; T/C-O2 at or below 1.10x; T/Rust at or below 1.10x | met | measured Talma median above 0.130 s, T/C-O2 above 1.10x, or T/Rust above 1.10x under the protocol |
| talma_k13 T-W5 | `sort_map` 3200000 i64 elements N=9 Talma median and ratios | 0.314836 s, C-O2 0.264699 s, Rust 0.264718 s, T/C-O2 1.19x, T/Rust 1.19x | 0.271351 s, C-O2 0.255493 s, Rust 0.261141 s, T/C-O2 1.06x, T/Rust 1.04x | 0.277455 s, C-O2 0.256875 s, Rust 0.261348 s, T/C-O2 1.08x, T/Rust 1.06x, output `3200000 104856099188 14716` | median at or below 0.280 s; T/C-O2 at or below 1.05x; T/Rust at or below 1.05x | not met | measured Talma median above 0.280 s, T/C-O2 above 1.05x, or T/Rust above 1.05x under the protocol |
| talma_k13 T-D1 | extended `dir_walk` N=21 Talma median at 16384 files | 0.020448 s (recorded k7 N=21) | 0.011626 s | 0.011706 s, output `16384 40 802777` | median at or below 0.020 s | met | measured N=21 median above 0.020 s under the protocol |
| talma_k13 T-D2 | extended N=21 ratios T/C-O2 and T/Rust | 1.89x and 1.65x (recorded k7 N=21) | T/C-O2 1.20x, T/Rust 1.04x | T/C-O2 1.23x, T/Rust 1.05x | T/C-O2 at or below 1.25x and T/Rust at or below 1.25x | met | measured ratio above 1.25x for either peer under the protocol |
| talma_k13 T-D3 | extended N=21 floor separation | 26.37x floor median (recorded k7 N=21) | 14.34x floor median (0.011626 s / 0.000811 s) | 13.73x floor median (0.011706 s / 0.000853 s) | Talma N=21 median at least 10x the N=21 empty-process floor | met | measured N=21 median below 10x the N=21 empty-process floor under the protocol |

Remaining gaps: `T-W3` median 0.140290 s against 0.080 s (gap 0.060290 s), T/C-O2 2.00x against 1.25x (gap 0.75x), T/Rust 2.79x against 1.50x (gap 1.29x); owner later workload/stdlib or JSON data-structure tier, trigger named consumer need for JSON parsing throughput, closure criterion measured median at or below 0.080 s with both ratios at or below goals and output equality, falsifier measured median above 0.080 s or either ratio above goal under the protocol. `T-W5` median 0.277455 s meets 0.280 s, T/C-O2 1.08x exceeds 1.05x by 0.03x and T/Rust 1.06x exceeds 1.05x by 0.01x; owner later array/sort or allocation tier, trigger named array/allocation optimization scope, closure criterion measured median at or below 0.280 s with both ratios at or below 1.05x and output equality, falsifier measured median above 0.280 s or either ratio above 1.05x under the protocol. `T-W1` remaining gap: none; after median 0.160059 s is below the 0.250 s goal, T/C-O2 1.76x is below 2.00x, and T/Rust 0.81x is below 1.25x. `T-D1`, `T-D2`, and `T-D3` meet their goals. `T-C3`/`T-C4` stay not met under the unchanged `F049`/`F070` process-lifetime buffer tradeoff; owner compiler-buffer release tier, trigger a later compiler-buffer release tier that adds buffer ownership/free, closure criterion live at or below 1000 and free at or above 3600000 under the protocol, falsifier measured live above 1000 or free below 3600000 under the protocol.

## talma_k13 probe, helper, and instrument evidence

`(measured)` `current/test/k13_byte_mask_probe.talma` has expected stdout the 10-byte stream `K13 PROBE\n` and exit 0. It covers masked byte loads for byte values 0, 127, 128, 200, and 255, both operand orders `(iand (loadI8 p) 255)` and `(iand 255 (loadI8 p))`, a masked comparison, a non-load `(iand x 255)` with `x = 300` yielding 44, and an unmasked `loadI8` of byte 255 yielding sign-extended -1. Parent k12 CLIF is 11360 bytes sha256 `69b2477a19a236ab71c318439ca75dfead46b29e937d9f43f0bef356ebebff99`; child k13 CLIF is 10358 bytes sha256 `21aead14aaafe14ad6bc2cc404463e00777e8673be4ddcde40e665707b2c1076`; both binaries exit 0 with the 10-byte `K13 PROBE\n` stream. Structural CLIF evidence: `literal_search` `matchAt` and `scanGo` each have 6 `uload8.i64` instructions, no `load.i8`, and no `band`; `fillGo` keeps its non-load `band`; `revRange` keeps its 2 unmasked `load.i8` plus `sextend.i64`; `json_filter` `jb` and `jExpect` use `uload8.i64` for masked loads, `appStr` keeps unmasked `load.i8` plus `sextend.i64`, and `jHex4` keeps its non-load bands.

`(measured)` Compiled-probe Valgrind reports `ERROR SUMMARY: 0 errors from 0 contexts` under the child build. Interposer compile counts are parent `16297/0/16297/601032` and child `15842/0/15842/587720`; the child difference is recorded because the peephole changes compiler allocation counts. Compiler-binary Valgrind host skip reports `33 errors from 8 contexts` for both parent and child on the k13 probe, with the inherited `talma_k12` probe pin `70 errors from 14 contexts`, `talma_k11` probe pin `74 errors from 14 contexts`, and `talma_k9` probe pin `133 errors from 17 contexts` preserved, while the compiled probe arm is clean; `F049`/`F070` process-lifetime buffers are retained. Fault compilers built from scratch source copies — peephole disabled, mask dropped with signed `load.i8`, overbroad non-load mask removal, corrupted peephole output, and permissive mask-constant matching — compile, assemble, link, and run; each is rejected by structural guards or probe output/exit diagnostics. The inherited K12c corrupted-substitution and permissive-simple-argument fault compilers remain rejected.

## talma_k13 fire-on-fault and gate evidence

K13a checks rotation and pins (`tiers/talma_k12/` 51/51 copy identity, 51 pinned hashes, previous pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 / k3 39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47 / k9 48 / k10 49 / k11 50 / k12 51), the exact 52-file current list, current seed size/hash, the two-module compiler allowlist (`current/lib/cmp/emit.talma` and `current/lib/cmp/bytes.talma`) plus 17 unchanged compiler files, all eight stdlib hashes unchanged, fixed point `clif_B == clif_C == current/frozen.clif` with `A`/`B` self-emit equal to seed and `clif_A != clif_B` recorded with `clif_A` size/sha, and both `bash benchmarks/workloads/run.sh --check` and `bash benchmarks/compiler/run.sh --check`, with fire-on-fault arms (extra current file, missing current file, changed unallowed compiler modules, changed seed byte, unexpected stdlib change, retained `tiers/talma_k12` pin drift, fixed-point `clif_A == clif_B` fault arm, and a revert-current-change-to-k12 arm emitting `tiers/talma_k12/frozen.clif` and rejected by allowlist and seed guards). K13b checks the structural `uload8.i64` guard positive on the probe, `literal_search`, and `json_filter`, a before-failing parent k12 compiler on all three, and three fault compilers (peephole disabled, mask dropped with signed `load.i8`, overbroad non-load mask removal) compiled, linked, run, and rejected. K13c checks probe parent/child compile/output/exit parity, parent/child output parity for the k12/k11/k10/k9/k8 probes and five workload sources, exact/block/semantic parity checks and the K9c 1% interposer bound, compiled-probe Valgrind, compiler-binary Valgrind host-skip pins with fault arms rejecting +1 error and +1 context, interposer counts, and corrupted-permutation/permissive-mask fault compilers compiled, linked, run, and rejected. K13d checks findings/docs/root/milestone/progress/workload policies positive with `rows=79 sources=prereqs=51,compiler=25,closure=3`, `tiers=67 arcs=5`, `F079` open, and `k12_pins=51`, plus ten fire-on-fault arms including the inherited eight and two K13d outcome arms on scratch copies of `README.md`: a reintroduced stale k12 current-tier phrase rejected with `carries stale k12 current-tier phrase:` and a removed corrected-outcome phrase rejected with the missing-token diagnostic. `(measured)` Local final gate timing and CI results are recorded in `current/FREEZE_READINESS.md`. No timing pass/fail threshold is asserted.

## talma_k13 remaining gaps and next step

Under the corrected instrument, `T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` are recorded met. `T-W3` and `T-W5` remain not met with the gaps, owners, triggers, and falsifiers recorded above. The `talma_k12` and pre-correction outcomes are historical. `F049`/`F070` process-lifetime buffers keep `T-C3`/`T-C4` not met; `F079` was tracked open at that freeze and resolved in `talma_k16`. No new primitive, SIMD, memchr, thread, or stdlib change is part of this tier.

## talma_k13 non-claims

- No timing threshold is asserted and no CI job gains a timing assertion.
- No performance claim is made beyond the measured conditions and recorded target outcomes; under the corrected instrument `T-W3` and `T-W5` are not claimed met, and `T-W1` is claimed met at the recorded conditions.
- No new primitive, no T24 unroll-depth change, no stdlib change, and no workload-source change are included.
- `F079` was tracked open at that freeze and resolved in `talma_k16`; `rows=79` and `closure=3` are retained; no phase-2 tool claim is made.
- The peephole is limited to the exact `(iand (loadI8 p) 255)` pattern in both operand orders; unmasked `loadI8` sign behavior and non-load `(iand x 255)` remain unchanged.

## talma_k12 summary

This record covers the `talma_k12` bounded single-use pure-argument extension of post-RC leaf-call inlining increment, preserving the `talma_k11`, `talma_k10`, `talma_k9`, `talma_k8`, and earlier history below. The baseline on `main` is commit `d388143b599c0ef8922b3378672e9abf3438f56e`. The parent compiler is built from retained `tiers/talma_k11/frozen.clif` (1312916 bytes, sha256 `17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`); the child compiler is built from `current/frozen.clif` (1324308 bytes, sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`).

The retained baseline tree has 50 files with copy identity 50/50 against `tiers/talma_k11/`; the new current tree has 51 files and `tiers/` has 66 previous retained tiers. The bounded compiler change edits only `current/lib/cmp/unroll.talma` (sha256 `ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`, adds `current/test/k12_inline_probe.talma`, and leaves the other 18 compiler modules and all eight stdlib modules unchanged. No new primitive, no T24 unroll-depth change, no stdlib change, and no `emit.talma` codegen-rule change is in scope. The pure-argument extension accepts a non-simple argument only when it is a pure scalar arithmetic/comparison expression using `iadd`, `isub`, `imul`, `iand`, `ior`, `ixor`, `ineg`, `icmpEq`, `icmpNe`, `icmpLt`, `icmpLe`, `icmpGt`, and `icmpGe` with at most 16 Term nodes and the corresponding callee parameter occurs exactly once in the eligible callee body.

Instrument-correction note: the pre-correction `talma_k12` measurements and the earlier `talma_k8`-`talma_k11` measurements in this record were taken with runners whose timed path used `subprocess.run(..., timeout=TIME_CAP)`, which polls with up to 50 ms sleeps in CPython 3.14.11. Those numbers are preserved below as historical records; the corrected-instrument measurements and outcomes below use the blocking `Popen` wait with a one-shot `SIGALRM` watchdog (no timeout polling). Corrected target outcomes: `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met; `T-W1`, `T-W3`, and `T-W5` not met with gaps, owners, triggers, and falsifiers below; `T-C3` and `T-C4` not met under the unchanged `F049`/`F070` process-lifetime tradeoff. Pre-correction recorded outcomes (historical): `T-W4` met; `T-W1`, `T-W2`, `T-D1`, and `T-D2` met; `T-W3`, `T-W5`, and `T-D3` not met; `T-C1`, `T-C2`, and `T-C5` met; `T-C3` and `T-C4` not met. No timing value is a CI pass/fail rule and no CI job gains a timing assertion.

## talma_k12 conditions and commands

Measurements use the protocol in `docs/PERFORMANCE_MILESTONE.md`: host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, gcc `(Solus) 15.2.1 20260604`, rustc `1.99.1 (58cf8f9c3 2026-10-13)`, Python `3.14.11`, assembler `assembler/target/release/talma_assembler`, caps 4 GB compile vmem and 32 GB run vmem with 60 s per process, one warm-up, N=9 for workloads and compiler, N=21 for extended `dir_walk`, output equality with `cmp` before timing, and a quiet host check that passed before every run.

Exact commands:

```sh
cmp clif_B current/frozen.clif && cmp clif_C current/frozen.clif
! cmp -s clif_A clif_B
bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k11/frozen.clif --out current/COMPILER_BENCHMARK.md
bash benchmarks/compiler/run.sh --check
bash benchmarks/workloads/run.sh --seed tiers/talma_k11/frozen.clif --out /tmp/k12_before_workloads.md
bash benchmarks/workloads/run.sh --seed current/frozen.clif --out /tmp/k12_after_workloads.md
bash benchmarks/workloads/run.sh --check
python3 -B current/test/dir_walk_extended.py --seed tiers/talma_k11/frozen.clif --out /tmp/k12_before_extdirwalk.md
python3 -B current/test/dir_walk_extended.py --seed current/frozen.clif --out /tmp/k12_after_extdirwalk.md
bash current/check-docs.sh
/usr/bin/time -p bash current/check-step.sh
```

## talma_k12 compiler fixed point and source allowlist

`(measured)` Build chain from parent seed `tiers/talma_k11/frozen.clif`: `P` (k11) compiles the new sources to `clif_A` 1323178 bytes sha256 `4fa70ef5f03c4cf43d1d486a2cca0dc90c28fd7f2d210034a0851a3405166975`; build `A` from `clif_A`; `A` compiles the new sources to `clif_B` 1324308 bytes sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`; build `B` from `clif_B`; `B` compiles the new sources to `clif_C` equal to `clif_B`. `cmp` exits 0 for `clif_B == clif_C == current/frozen.clif`; `A` and `B` self-emit equal the seed; `clif_A != clif_B` with `cmp` exit 1 shows the active pass because `clif_A` is emitted by the parent k11 compiler and `clif_B` by the child k12 compiler. The k2 precedent (`tiers/talma_k2/FREEZE_READINESS.md` lines 53-60) recorded `clif_A` 1273026 bytes sha256 `be682dc626301271a9dd1724b6b2cf3b4260abd3237f9f4bbfd96b81bde76937`, `clif_B` 1266105 bytes sha256 `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`, and used `clif_B == clif_C` as the freeze gate.

The one changed compiler file is `current/lib/cmp/unroll.talma`; `current/src/compiler.talma` and the other 18 compiler modules stay byte-identical to `tiers/talma_k11/`. All eight stdlib modules stay byte-identical to `tiers/talma_k11/`: `args.talma` `fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8`, `bytes.talma` `23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d`, `dir.talma` `c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0`, `env.talma` `3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b`, `io.talma` `fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499`, `path.talma` `2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e`, `stat.talma` `aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd`, `sys.talma` `1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7`. Falsifier: any `cmp` difference in `clif_B == clif_C == current/frozen.clif`, any `A`/`B` self-emit difference from the seed, any `clif_A == clif_B` equality, or any unexpected module hash change.

## talma_k12 before and after compiler self-compile measurements

Pre-correction historical compiler measurement (polling-quantized instrument; superseded by the corrected section below):

`(measured)` `current/COMPILER_BENCHMARK.md` records the same-session parent-versus-child compiler benchmark under the compiler protocol with quiet check, N=9, one warm-up, emitted CLIF equality with `current/frozen.clif`, and fixture two-run equality. Parent seed is `tiers/talma_k11/frozen.clif`; child seed is `current/frozen.clif`. Every matched metric is within the pre-stated 10% regression margin: self-compile median 0.214790 s parent to 0.214823 s child (+0.02%), peak RSS 116432 to 116432 KiB (0.00%), malloc 2427910 to 2429000 (+0.04%), free 55 to 55 (0.00%), live 2427855 to 2428945 (+0.04%), requested bytes 87060280 to 87088224 (+0.03%), single M=250 0.008075 to 0.008031 s (-0.54%), single M=500 0.016189 to 0.016084 s (-0.65%), single M=1000 0.064422 to 0.064512 s (+0.14%), modules K=10 0.008069 to 0.008038 s (-0.39%), modules K=20 0.016240 to 0.016167 s (-0.45%), and modules K=40 0.032336 to 0.032273 s (-0.19%). The inliner complexity bound is one structural pass over definitions and Terms; each candidate call checks a bounded argument subtree (at most 16 nodes) and a bounded callee body (at most 96 nodes) per parameter for exact-once use; total work is linear in program Term count with these fixed bounds and no superlinear loop. Falsifier: any matched metric delta above 10%, a measured scaling ratio showing superlinear inliner cost, or any output mismatch.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k12_pre T-C1 | self-compile median wall time | 0.665344 s | 0.214790 s | 0.214823 s | at or below 0.550 s | met | measured median above 0.550 s under the protocol |
| talma_k12_pre T-C2 | self-compile peak RSS | 151192 KiB | 116432 KiB | 116432 KiB | at or below 140000 KiB | met | measured peak RSS above 140000 KiB under the protocol |
| talma_k12_pre T-C3 | self-compile live count | 3668293 | 2427855 | 2428945 | at or below 1000 with malloc greater than free | not met | measured live count above 1000 or malloc not greater than free under the protocol |
| talma_k12_pre T-C4 | self-compile free count | 55 | 55 | 55 | at or above 3600000 | not met | measured free count below 3600000 under the protocol |
| talma_k12_pre T-C5 | self-compile requested bytes | 114703032 | 87060280 | 87088224 | at or below 100000000 | met | measured requested bytes above 100000000 under the protocol |

`T-C3`/`T-C4` stay not met under the unchanged `F049`/`F070` process-lifetime buffer tradeoff; owner compiler-buffer release tier, trigger a later compiler-buffer release tier that adds buffer ownership/free, closure criterion live at or below 1000 and free at or above 3600000 under the protocol, falsifier measured live above 1000 or free below 3600000 under the protocol.

## talma_k12 target outcomes

Pre-correction historical target outcomes (polling-quantized instrument; superseded by the corrected section below); each row is a recorded goal in `docs/PERFORMANCE_MILESTONE.md`, not a CI rule.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k12_pre T-W1 | `literal_search` 256000000 buffer bytes N=9 Talma median and ratios | 0.415021 s, C-O2 0.114751 s, Rust 0.214980 s, T/C-O2 3.62x, T/Rust 1.93x (recorded k7) | 0.214865 s, C-O2 0.114750 s, Rust 0.214863 s, T/C-O2 1.87x, T/Rust 1.00x | 0.214888 s, C-O2 0.114813 s, Rust 0.214911 s, T/C-O2 1.87x, T/Rust 1.00x, output `256000000 62500 123 7999879687500` | median at or below 0.250 s; T/C-O2 at or below 2.00x; T/Rust at or below 1.25x | met | measured Talma median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x under the protocol |
| talma_k12_pre T-W2 | `dir_walk` 16384 files N=9 Talma median and ratios | 0.031886 s, T/C-O2 2.02x, T/Rust 2.01x (recorded k7) | 0.016102 s, C-O2 0.016102 s, Rust 0.016104 s, T/C-O2 1.00x, T/Rust 1.00x | 0.016103 s, C-O2 0.016077 s, Rust 0.016114 s, T/C-O2 1.00x, T/Rust 1.00x, output `16384 40 802777` | median at or below 0.020 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.25x | met | measured Talma median above 0.020 s, T/C-O2 above 1.25x, or T/Rust above 1.25x under the protocol |
| talma_k12_pre T-W3 | `json_filter` 1600000 JSON records N=9 Talma median and ratios | 0.264744 s, C-O2 0.114508 s, Rust 0.064543 s, T/C-O2 2.31x, T/Rust 4.10x | 0.214741 s, C-O2 0.114623 s, Rust 0.064528 s, T/C-O2 1.87x, T/Rust 3.33x | 0.164616 s, C-O2 0.114553 s, Rust 0.064551 s, T/C-O2 1.44x, T/Rust 2.55x, output `145600 39028` | median at or below 0.080 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.50x | not met | measured Talma median above 0.080 s, T/C-O2 above 1.25x, or T/Rust above 1.50x under the protocol |
| talma_k12_pre T-W4 | `expr_interp` 8000000 8-instruction groups N=9 Talma median and ratios | 0.164724 s, C-O2 0.114807 s, Rust 0.114839 s, T/C-O2 1.43x, T/Rust 1.43x | 0.164866 s, C-O2 0.114833 s, Rust 0.114849 s, T/C-O2 1.44x, T/Rust 1.44x | 0.114805 s, C-O2 0.114744 s, Rust 0.114781 s, T/C-O2 1.00x, T/Rust 1.00x, output `64000001 29913` | median at or below 0.130 s; T/C-O2 at or below 1.10x; T/Rust at or below 1.10x | met | measured Talma median above 0.130 s, T/C-O2 above 1.10x, or T/Rust above 1.10x under the protocol |
| talma_k12_pre T-W5 | `sort_map` 3200000 i64 elements N=9 Talma median and ratios | 0.314836 s, C-O2 0.264699 s, Rust 0.264718 s, T/C-O2 1.19x, T/Rust 1.19x | 0.315282 s, C-O2 0.264797 s, Rust 0.264768 s, T/C-O2 1.19x, T/Rust 1.19x | 0.314915 s, C-O2 0.264766 s, Rust 0.264765 s, T/C-O2 1.19x, T/Rust 1.19x, output `3200000 104856099188 14716` | median at or below 0.280 s; T/C-O2 at or below 1.05x; T/Rust at or below 1.05x | not met | measured Talma median above 0.280 s, T/C-O2 above 1.05x, or T/Rust above 1.05x under the protocol |
| talma_k12_pre T-D1 | extended `dir_walk` N=21 Talma median at 16384 files | 0.020448 s (recorded k7 N=21) | 0.016050 s | 0.016113 s, output `16384 40 802777` | median at or below 0.020 s | met | measured N=21 median above 0.020 s under the protocol |
| talma_k12_pre T-D2 | extended N=21 ratios T/C-O2 and T/Rust | 1.89x and 1.65x (recorded k7 N=21) | T/C-O2 1.00x, T/Rust 1.00x | T/C-O2 1.00x, T/Rust 1.00x | T/C-O2 at or below 1.25x and T/Rust at or below 1.25x | met | measured ratio above 1.25x for either peer under the protocol |
| talma_k12_pre T-D3 | extended N=21 floor separation | 26.37x floor median (recorded k7 N=21) | 8.89x floor median (0.016050 s / 0.001805 s) | 8.86x floor median (0.016113 s / 0.001820 s) | Talma N=21 median at least 10x the N=21 empty-process floor | not met | measured N=21 median below 10x the N=21 empty-process floor under the protocol |

Pre-correction historical remaining gaps: `T-W3` remaining gap: after median 0.164616 s against goal 0.080 s, gap 0.084616 s; T/C-O2 1.44x against 1.25x (gap 0.19x); T/Rust 2.55x against 1.50x (gap 1.05x). Owner later workload/stdlib or JSON data-structure tier; trigger named consumer need for JSON parsing throughput; closure criterion measured median at or below 0.080 s with both ratios at or below goals and output equality; falsifier measured median above 0.080 s or either ratio above goal under the protocol. `T-W4` remaining gap: none; after median 0.114805 s is below the 0.130 s goal and both ratios 1.00x are below 1.10x. `T-W5` remaining gap: 0.314915 s against 0.280 s, gap 0.034915 s; both ratios 1.19x against 1.05x (gap 0.14x). Owner later array/sort or allocation tier; trigger named array/allocation optimization scope; closure criterion measured median at or below 0.280 s with both ratios at or below 1.05x and output equality; falsifier measured median above 0.280 s or either ratio above 1.05x under the protocol. `T-D3` remaining gap: N=21 median 0.016113 s is 8.86x floor median 0.001820 s, below the 10x goal; remaining gap 0.002087 s to the 10x boundary 0.018200 s; owner later workload/instrument tier; trigger floor-separation re-evaluation or larger-size `dir_walk` protocol; closure criterion measured N=21 median at or above 10x the N=21 empty-process floor with output equality; falsifier measured N=21 median below 10x the empty-process floor under the protocol.

## talma_k12 corrected instrument measurements and outcomes

`(measured)` Instrument correction: the committed pre-correction runners used
`subprocess.run(..., timeout=TIME_CAP)`, whose CPython 3.14.11
`Popen._wait(timeout=...)` polls with `time.sleep(delay)` up to 50 ms. Sleep
controls with the old instrument on `hakim-linux` measured 0.160 s -> 0.2140 s,
0.165 s -> 0.2139 s, 0.180 s -> 0.2139 s, and 0.195 s -> 0.2138 s (three runs
each). The corrected instrument uses a blocking `Popen` wait
(`proc.wait()`/`proc.communicate()` with no timeout argument) plus a one-shot
60 s `SIGALRM` watchdog kill and measured 0.160 s -> 0.1667 s, 0.165 s ->
0.1722 s, 0.180 s -> 0.1869 s, and 0.195 s -> 0.2027 s in the same session;
the 50 ms grid is absent.

`(measured)` Corrected compiler benchmark (`current/COMPILER_BENCHMARK.md`,
same session, N=9, one warm-up, quiet host, output equality before timing):
parent `tiers/talma_k11/frozen.clif` self-compile median 0.188528 s, child
`current/frozen.clif` median 0.185182 s, delta -0.003347 s (-1.78%), strict
child-below-parent check passes; child min 0.182352 s, max 0.188989 s,
variance 4.002e-06 s^2, empty-process floor 0.000862 s; peak RSS 115324 ->
115580 KiB (+0.22%), malloc 2428778 -> 2429868 (+0.04%), free 55 -> 55
(0.00%), live 2428723 -> 2429813 (+0.04%), requested bytes 87087712 -> 87115656
(+0.03%); scaling medians single M=250 0.005323 -> 0.005251 s, M=500 0.012693 ->
0.012742 s, M=1000 0.036170 -> 0.035504 s, modules K=10 0.005283 -> 0.005366 s,
K=20 0.010579 -> 0.010114 s, K=40 0.026815 -> 0.026784 s; every matched delta
is within the pre-stated 10% margin.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k12_corr T-C1 | self-compile median wall time | 0.665344 s | 0.188528 s | 0.185182 s | at or below 0.550 s | met | measured median above 0.550 s under the protocol |
| talma_k12_corr T-C2 | self-compile peak RSS | 151192 KiB | 115324 KiB | 115580 KiB | at or below 140000 KiB | met | measured peak RSS above 140000 KiB under the protocol |
| talma_k12_corr T-C3 | self-compile live count | 3668293 | 2428723 | 2429813 | at or below 1000 with malloc greater than free | not met | measured live count above 1000 or malloc not greater than free under the protocol |
| talma_k12_corr T-C4 | self-compile free count | 55 | 55 | 55 | at or above 3600000 | not met | measured free count below 3600000 under the protocol |
| talma_k12_corr T-C5 | self-compile requested bytes | 114703032 | 87087712 | 87115656 | at or below 100000000 | met | measured requested bytes above 100000000 under the protocol |

`(measured)` Corrected workload medians at the largest sizes under the workload
protocol with the corrected instrument (before `tiers/talma_k11/frozen.clif`,
after `current/frozen.clif`, N=9, one warm-up, quiet host, output equality `cmp`
exit 0 at all three sizes before timing, floor before 0.000818 s and after
0.000820 s): `literal_search` 256000000 bytes Talma median 0.185711 s before to
0.186682 s after, C-O0 0.229221 s, C-O2 0.091662 s, Rust 0.199965 s, T/C-O2
2.04x, T/Rust 0.93x; `dir_walk` 16384 files 0.011345 s -> 0.011662 s, C-O0
0.009671 s, C-O2 0.009539 s, Rust 0.011252 s, T/C-O2 1.22x, T/Rust 1.04x;
`json_filter` 1600000 records 0.201112 s -> 0.138698 s, C-O0 0.243927 s, C-O2
0.071047 s, Rust 0.050185 s, T/C-O2 1.95x, T/Rust 2.76x; `expr_interp` 8000000
groups 0.133734 s -> 0.085256 s, C-O0 0.167516 s, C-O2 0.091642 s, Rust
0.099192 s, T/C-O2 0.93x, T/Rust 0.86x; `sort_map` 3200000 elements 0.272898 s
-> 0.273971 s, C-O0 0.410283 s, C-O2 0.256466 s, Rust 0.259778 s, T/C-O2
1.07x, T/Rust 1.05x (1.0546x). Outputs at all sizes matched `cmp` exit 0.

`(measured)` Corrected extended `dir_walk` N=21 at 16384 files, output `16384
40 802777` with `cmp` exit 0 before timing: before Talma min 0.011075 s, median
0.011506 s, max 0.012027 s, variance 6.905e-08 s^2, C-O0 0.009655 s, C-O2
0.009600 s, Rust 0.011273 s, T/C-O2 1.20x, T/Rust 1.02x, floor min 0.000694 s
and median 0.000822 s, floor separation 13.99x median / 16.58x min; after Talma
min 0.010965 s, median 0.011416 s, max 0.013136 s, variance 2.046e-07 s^2,
C-O0 0.009640 s, C-O2 0.009694 s, Rust 0.011098 s, T/C-O2 1.18x, T/Rust
1.03x, floor min 0.000759 s and median 0.000813 s, floor separation 14.04x
median / 15.04x min.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k12_corr T-W1 | `literal_search` 256000000 buffer bytes N=9 Talma median and ratios | 0.415021 s, C-O2 0.114751 s, Rust 0.214980 s, T/C-O2 3.62x, T/Rust 1.93x (recorded k7) | 0.185711 s, C-O2 0.090794 s, Rust 0.199339 s, T/C-O2 2.05x, T/Rust 0.93x | 0.186682 s, C-O2 0.091662 s, Rust 0.199965 s, T/C-O2 2.04x, T/Rust 0.93x, output `256000000 62500 123 7999879687500` | median at or below 0.250 s; T/C-O2 at or below 2.00x; T/Rust at or below 1.25x | not met | measured Talma median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x under the protocol |
| talma_k12_corr T-W2 | `dir_walk` 16384 files N=9 Talma median and ratios | 0.031886 s, T/C-O2 2.02x, T/Rust 2.01x (recorded k7) | 0.011345 s, C-O2 0.009577 s, Rust 0.010997 s, T/C-O2 1.18x, T/Rust 1.03x | 0.011662 s, C-O2 0.009539 s, Rust 0.011252 s, T/C-O2 1.22x, T/Rust 1.04x, output `16384 40 802777` | median at or below 0.020 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.25x | met | measured Talma median above 0.020 s, T/C-O2 above 1.25x, or T/Rust above 1.25x under the protocol |
| talma_k12_corr T-W3 | `json_filter` 1600000 JSON records N=9 Talma median and ratios | 0.264744 s, C-O2 0.114508 s, Rust 0.064543 s, T/C-O2 2.31x, T/Rust 4.10x | 0.201112 s, C-O2 0.070291 s, Rust 0.050667 s, T/C-O2 2.86x, T/Rust 3.97x | 0.138698 s, C-O2 0.071047 s, Rust 0.050185 s, T/C-O2 1.95x, T/Rust 2.76x, output `145600 39028` | median at or below 0.080 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.50x | not met | measured Talma median above 0.080 s, T/C-O2 above 1.25x, or T/Rust above 1.50x under the protocol |
| talma_k12_corr T-W4 | `expr_interp` 8000000 8-instruction groups N=9 Talma median and ratios | 0.164724 s, C-O2 0.114807 s, Rust 0.114839 s, T/C-O2 1.43x, T/Rust 1.43x | 0.133734 s, C-O2 0.091039 s, Rust 0.098513 s, T/C-O2 1.47x, T/Rust 1.36x | 0.085256 s, C-O2 0.091642 s, Rust 0.099192 s, T/C-O2 0.93x, T/Rust 0.86x, output `64000001 29913` | median at or below 0.130 s; T/C-O2 at or below 1.10x; T/Rust at or below 1.10x | met | measured Talma median above 0.130 s, T/C-O2 above 1.10x, or T/Rust above 1.10x under the protocol |
| talma_k12_corr T-W5 | `sort_map` 3200000 i64 elements N=9 Talma median and ratios | 0.314836 s, C-O2 0.264699 s, Rust 0.264718 s, T/C-O2 1.19x, T/Rust 1.19x | 0.272898 s, C-O2 0.258475 s, Rust 0.259805 s, T/C-O2 1.06x, T/Rust 1.05x | 0.273971 s, C-O2 0.256466 s, Rust 0.259778 s, T/C-O2 1.07x, T/Rust 1.05x, output `3200000 104856099188 14716` | median at or below 0.280 s; T/C-O2 at or below 1.05x; T/Rust at or below 1.05x | not met | measured Talma median above 0.280 s, T/C-O2 above 1.05x, or T/Rust above 1.05x under the protocol |
| talma_k12_corr T-D1 | extended `dir_walk` N=21 Talma median at 16384 files | 0.020448 s (recorded k7 N=21) | 0.011506 s | 0.011416 s, output `16384 40 802777` | median at or below 0.020 s | met | measured N=21 median above 0.020 s under the protocol |
| talma_k12_corr T-D2 | extended N=21 ratios T/C-O2 and T/Rust | 1.89x and 1.65x (recorded k7 N=21) | T/C-O2 1.20x, T/Rust 1.02x | T/C-O2 1.18x, T/Rust 1.03x | T/C-O2 at or below 1.25x and T/Rust at or below 1.25x | met | measured ratio above 1.25x for either peer under the protocol |
| talma_k12_corr T-D3 | extended N=21 floor separation | 26.37x floor median (recorded k7 N=21) | 13.99x floor median (0.011506 s / 0.000822 s) | 14.04x floor median (0.011416 s / 0.000813 s) | Talma N=21 median at least 10x the N=21 empty-process floor | met | measured N=21 median below 10x the N=21 empty-process floor under the protocol |

Corrected remaining gaps: `T-W1` median 0.186682 s meets 0.250 s and T/Rust 0.93x
meets 1.25x, but T/C-O2 2.04x exceeds 2.00x by 0.04x; owner later
stdlib/compiler literal-scan optimization tier, trigger named consumer need for
faster literal search, closure criterion T/C-O2 at or below 2.00x with median
at or below 0.250 s, T/Rust at or below 1.25x, output equality, falsifier
measured T/C-O2 above 2.00x under the protocol. `T-W3` median 0.138698 s
against 0.080 s (gap 0.058698 s), T/C-O2 1.95x against 1.25x (gap 0.70x),
T/Rust 2.76x against 1.50x (gap 1.26x); owner later workload/stdlib or JSON
data-structure tier, trigger named consumer need for JSON parsing throughput,
closure criterion measured median at or below 0.080 s with both ratios at or
below goals and output equality, falsifier measured median above 0.080 s or
either ratio above goal under the protocol. `T-W5` median 0.273971 s meets
0.280 s, T/C-O2 1.07x exceeds 1.05x by 0.02x and T/Rust 1.05x (1.0546x) exceeds
1.05x by 0.0046x; owner later array/sort or allocation tier, trigger named
array/allocation optimization scope, closure criterion measured median at or
below 0.280 s with both ratios at or below 1.05x and output equality, falsifier
measured median above 0.280 s or either ratio above 1.05x under the protocol.
`T-D3` remaining gap: none; corrected N=21 median 0.011416 s is 14.04x floor
median 0.000813 s, at or above 10x. `T-C3`/`T-C4` stay not met under the
unchanged `F049`/`F070` process-lifetime buffer tradeoff; owner
compiler-buffer release tier, trigger a later compiler-buffer release tier
that adds buffer ownership/free, closure criterion live at or below 1000 and
free at or above 3600000 under the protocol, falsifier measured live above
1000 or free below 3600000 under the protocol.

## talma_k12 probe, helper, and instrument evidence

`(measured)` `current/test/k12_inline_probe.talma` has expected stdout the 10-byte stream `K12 PROBE\n` (write length 10; the `bytes` literal stores a trailing NUL byte that is not written) and exit 0. It covers: (a) single-use scalar parameter with complex pure arithmetic argument `(iadd (imul x 3) 1)` inlined; (b) single-use parameter with nested complex pure argument inlined; (c) twice-used parameter with complex pure argument left as a call; (d) unused parameter with complex pure argument left as a call under exactly-once; (e) single-use parameter with side-effecting call or load argument left as a call and executed once; (e2) single-use parameters with a side-effecting call argument that would reorder a load if inlined, left as a call; (f) drop-tracked `Box` argument wrapped in `talmaIncRc` left as a call; (g) recursive helper, store helper, and indirect closure call left as calls. Parent k11 CLIF is 29027 bytes sha256 `d9fc33ffbd7a2f4edcefd15421421387c10eb46201697a87b3412329c6a70d49`; child k12 CLIF is 28913 bytes sha256 `8b4fe1842a8dd0367338dffe5211fbfd5d28a3910c147905bb800d083db0c370`; both binaries exit 0 with the 10-byte `K12 PROBE\n` stream. Structural CLIF evidence: `expr_interp` `genGroup` has 2 `call` instructions, both to `mkWord`, with 2 `srem` instructions (the two `irem`-argument `mkWord` calls remain; the pure-argument `mkWord` sites are inlined); `json_filter` `jExpect` and `jHex4` have 0 `jb` calls, `jStrGo` retains only its `jHex4` call and no `jb` call, and `jb` remains a defn; k12 probe eligible helpers `k12Single` and `k12Nested` have no calls, while `k12Twice`, `k12Zero`, `k12NonPure`, `k12Order`, `idI64`, `recSum`, and `bumpCell` remain called.

`(measured)` Compiled-probe Valgrind reports `ERROR SUMMARY: 0 errors from 0 contexts` under the child build. Interposer compile counts are parent `57883/1/57882/2089656` and child `57877/1/57876/2089352`; the child difference is recorded because inlining allocates copied eligible bodies in the compiler AST. Compiler-binary Valgrind host skip reports `70 errors from 14 contexts` for both parent and child in the same pre-existing compiler field-read pattern named by earlier tiers, with `F049`/`F070` process-lifetime buffers retained while the compiled probe arm is clean; the inherited k11-probe pin remains `74 errors from 14 contexts` and the inherited k9-probe pin remains `133 errors from 17 contexts`. Fault compilers built from scratch source copies — one with the new rule disabled (k11 simple-argument behavior), one with the purity predicate bypassed, and one with the exactly-once check bypassed — compile, assemble, link, and run; the disabled-rule compiler emits the extra calls and the k12 probe / workload structural guards reject it, the purity-bypassed compiler fails the k12 probe output/exit and the structural guard, and the exactly-once-bypassed compiler emits no call for the twice-used site and is rejected by the structural guard. Inherited K11c corrupted-substitution and permissive-drop-wrapper fault compilers remain rejected.

## talma_k12 fire-on-fault and gate evidence

K12a checks rotation and pins (`tiers/talma_k11/` 50/50 copy identity, 50 pinned hashes, previous pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 / k3 39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47 / k9 48 / k10 49 / k11 50), the exact 51-file current list, current seed size/hash, the one-file compiler allowlist (`current/lib/cmp/unroll.talma`) plus 18 unchanged module hashes, all eight stdlib hashes unchanged, fixed point `clif_B == clif_C == current/frozen.clif` with `A`/`B` self-emit equal to seed and `clif_A != clif_B` recorded with `clif_A` size/sha, and both `bash benchmarks/workloads/run.sh --check` and `bash benchmarks/compiler/run.sh --check`, with fire-on-fault arms (extra current file, missing current file, changed unallowed compiler module `compiler.talma`/`emit.talma`, changed seed byte, unexpected stdlib change, retained `tiers/talma_k11` pin drift, fixed-point `clif_A == clif_B` fault arm, and a revert-current-change-to-k11 arm emitting `tiers/talma_k11/frozen.clif` and rejected by allowlist and seed guards). K12b checks the structural guard positive on `expr_interp`, `json_filter`, and the k12 probe, a before-failing arm with the parent `tiers/talma_k11/frozen.clif` compiler emitting the extra calls, three fire-on-fault compilers (new rule disabled, purity predicate bypassed, exactly-once check bypassed), plus compiler-benchmark policy positive and inherited fault arms for mutated delta/source/seed/threshold, parent-equals-child, and margin regression. K12c checks probe compile/output/exit under child and parent, parent/child output parity for k11/k10/k9/k8 probes and the five workload sources, exact/block/semantic parity checks and the K9c 1% interposer bound, compiled-probe Valgrind, compiler-binary Valgrind host-skip pins with fault arms rejecting +1 error and +1 context, interposer counts, and corrupted/permissive fault compilers compiled, linked, run, and rejected. K12d checks findings/docs/root/milestone/progress/workload policies positive with `rows=79 sources=prereqs=51,compiler=25,closure=3`, `tiers=66 arcs=5`, `F079` open, and `k11_pins=50`, plus ten fire-on-fault arms (eight inherited: wrong `F079` status, mutated progress value, mutated target outcome, mutated baseline value, forbidden role token, stale token, mutated frozen pin, root layout token; plus two K12d outcome arms on scratch copies of `README.md`: a reintroduced stale pre-correction outcome phrase rejected with `carries stale pre-correction k12 outcome phrase:` and a removed corrected-outcome phrase rejected with the missing-token diagnostic). `(measured)` Local final gate timing is `real 284.00` s for `/usr/bin/time -p bash current/check-step.sh` against the recorded k11 269.11 s (+14.89 s); `bash -n current/check-step.sh` and `bash current/check-docs.sh` exit 0. CI run `51328567312` for head `23c6689766a6aea3dd31dafbeb75fdcb09bd732f` is green with `check` 697 s (12:09:14Z-12:20:51Z) and `platform-arm64` 119 s (12:09:12Z-12:11:11Z); full gate evidence, CI projections from the 586 s merge base (600.89 s) and 688 s conservative base (702.89 s) against the 960 s ceiling, and the 720 s platform ceiling are recorded in `current/FREEZE_READINESS.md`. No timing pass/fail threshold is asserted.

## talma_k12 remaining gaps and next step

Under the corrected instrument, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` are recorded met. `T-W1`, `T-W3`, and `T-W5` remain not met with the gaps, owners, triggers, and falsifiers recorded above. The pre-correction historical outcomes recorded `T-W1` met and `T-D3` not met; those pre-correction numbers were taken with the polling-quantized instrument and are preserved as historical only. `F049`/`F070` process-lifetime buffers keep `T-C3`/`T-C4` not met; `F079` was tracked open at that freeze and resolved in `talma_k16`. No new primitive, T24 unroll depth, memchr/SIMD, thread, or stdlib change is part of this tier.

## talma_k12 non-claims

- No timing threshold is asserted and no CI job gains a timing assertion.
- No performance claim is made beyond the measured conditions and recorded target outcomes; under the corrected instrument `T-W1`, `T-W3`, `T-W5`, `T-C3`, and `T-C4` are not claimed met, and the historical pre-correction `T-D3` gap is superseded by the corrected 14.04x floor separation.
- No new primitive, no T24 unroll-depth change, no stdlib change, and no `emit.talma` codegen-rule change is included.
- `F079` was tracked open at that freeze and resolved in `talma_k16`; `rows=79` and `closure=3` are retained; no phase-2 tool claim is made.
- The stopped pre-RC attempt remains a rejected design recorded in the retained k11 records; it is not a shipped defect row.


## Summary

This record covers the `talma_k11` bounded compiler post-RC leaf-call inlining
increment, preserving the `talma_k10`, `talma_k9`, `talma_k8`, and earlier
history below. The baseline on `main` is commit
`7b427439cc472341db1d8dc7f2539a58822cee54`. The parent compiler is built from
retained `tiers/talma_k10/frozen.clif` (1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`); the
child compiler is built from `current/frozen.clif` (1312916 bytes, sha256
`17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`).

The retained baseline tree has 49 files with copy identity 49/49 against
`tiers/talma_k10/`; the new current tree has 50 files and `tiers/` has 65
previous retained tiers. The bounded compiler change edits only
`current/src/compiler.talma` (sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`) and
`current/lib/cmp/unroll.talma` (sha256
`6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9`), adds
`current/test/k11_inline_probe.talma` (sha256
`6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382`), and
leaves the other 17 compiler modules and all eight stdlib modules unchanged.
No new primitive, no T24 unroll-depth change, no stdlib change, and no
`emit.talma` codegen-rule change is in scope.

Target outcomes: `T-W1` met; `T-W2`, `T-D1`, and `T-D2` met; `T-W3`, `T-W4`,
`T-W5`, and `T-D3` not met with gaps, owners, triggers, and falsifiers below;
`T-C1`, `T-C2`, and `T-C5` met; `T-C3` and `T-C4` not met under the unchanged
`F049`/`F070` process-lifetime tradeoff. No timing value is a CI pass/fail
rule and no CI job gains a timing assertion.

## Conditions and commands

Measurements use the protocol in `docs/PERFORMANCE_MILESTONE.md`: host
`hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
Processor, 32 cores, Solus 4.9 Serenity, gcc `(Solus) 15.2.1 20260604`, rustc
`1.99.1 (58cf8f9c3 2026-10-13)`, Python `3.14.11`, assembler
`assembler/target/release/talma_assembler`, caps 4 GB compile vmem and 32 GB
run vmem with 60 s per process, one warm-up, N=9 for workloads and compiler,
N=21 for extended `dir_walk`, output equality with `cmp` before timing, and a
quiet host check that passed before every run.

Exact commands:

```sh
cmp clif_B current/frozen.clif && cmp clif_C current/frozen.clif
! cmp -s clif_A clif_B
bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k10/frozen.clif --out current/COMPILER_BENCHMARK.md
bash benchmarks/compiler/run.sh --check
bash benchmarks/workloads/run.sh --seed tiers/talma_k10/frozen.clif --out /tmp/k11_before_workloads.md
bash benchmarks/workloads/run.sh --seed current/frozen.clif --out /tmp/k11_after_workloads.md
bash benchmarks/workloads/run.sh --check
python3 -B current/test/dir_walk_extended.py --seed tiers/talma_k10/frozen.clif --out /tmp/k11_before_extdirwalk.md
python3 -B current/test/dir_walk_extended.py --seed current/frozen.clif --out /tmp/k11_after_extdirwalk.md
bash current/check-docs.sh
/usr/bin/time -p bash current/check-step.sh
```

## Compiler fixed point and source allowlist

`(measured)` Build chain from parent seed `tiers/talma_k10/frozen.clif`: `P`
(k10) compiles the new sources to `clif_A` 1330267 bytes sha256
`5453c9124c2ea55886fc985d6b701f2f46ced27be0841c6565dbe9f5d54da8a8`; build
`A` from `clif_A`; `A` compiles the new sources to `clif_B` 1312916 bytes
sha256 `17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`;
build `B` from `clif_B`; `B` compiles the new sources to `clif_C` equal to
`clif_B`. `cmp` exits 0 for `clif_B == clif_C == current/frozen.clif`; `A`
and `B` self-emit equal the seed; `clif_A != clif_B` with `cmp` exit 1 shows
the active pass because `clif_A` is emitted by the pre-inliner parent k10
compiler and `clif_B` by the child k11 compiler. The k2 precedent
(`tiers/talma_k2/FREEZE_READINESS.md` lines 53-60) recorded `clif_A` 1273026
bytes sha256 `be682dc626301271a9dd1724b6b2cf3b4260abd3237f9f4bbfd96b81bde76937`,
`clif_B` 1266105 bytes sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`, and used
`clif_B == clif_C` as the freeze gate. The fixed-point gate here is the same
k2-shaped gate; `clif_A == clif_B` is not claimed.

The two changed compiler files are listed above. The other 17 compiler modules
stay byte-identical to `tiers/talma_k10/`; all eight stdlib modules stay
byte-identical to `tiers/talma_k10/`: `args.talma`
`fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8`, `bytes.talma`
`23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d`,
`dir.talma` `c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0`,
`env.talma` `3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b`,
`io.talma` `fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499`,
`path.talma` `2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e`,
`stat.talma` `aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd`,
`sys.talma` `1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7`.
Falsifier: any `cmp` difference in `clif_B == clif_C == current/frozen.clif`,
any `A`/`B` self-emit difference from the seed, any `clif_A == clif_B`
equality, or any unexpected module hash change.

## Before and after compiler self-compile measurements

`(measured)` `current/COMPILER_BENCHMARK.md` records the same-session
parent-versus-child compiler benchmark under the compiler protocol with quiet
check, N=9, one warm-up, emitted CLIF equality with `current/frozen.clif`, and
fixture two-run equality. Parent seed is `tiers/talma_k10/frozen.clif`; child
seed is `current/frozen.clif`. Every matched metric is within the pre-stated
10% regression margin: self-compile median 0.214869 s parent to 0.214863 s
child (0.00%), peak RSS 114044 to 115664 KiB (+1.42%), malloc 2403322 to
2412694 (+0.39%), free 55 to 55 (0.00%), live 2403267 to 2412639 (+0.39%),
requested bytes 86154808 to 86585808 (+0.50%), single M=250 0.008025 to
0.008059 s (+0.42%), single M=500 0.016156 to 0.016142 s (-0.09%), single
M=1000 0.064434 to 0.064434 s (0.00%), modules K=10 0.008056 to 0.008136 s
(+1.00%), modules K=20 0.016216 to 0.016214 s (-0.01%), and modules K=40
0.032308 to 0.032307 s (0.00%). The inliner compile-time complexity is a
single pass over the definition list and Term nodes plus a hash-table lookup
per call node and structural copies of eligible bodies at inlined sites; the
expected bound is linear in the number of Term nodes plus copied eligible body
nodes, with no superlinear loop. Falsifier: any matched metric delta above 10%,
a measured scaling ratio showing superlinear inliner cost, or any output
mismatch.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k11 T-C1 | self-compile median wall time | 0.665344 s | 0.214869 s | 0.214863 s | at or below 0.550 s | met | measured median above 0.550 s under the protocol |
| talma_k11 T-C2 | self-compile peak RSS | 151192 KiB | 114044 KiB | 115664 KiB | at or below 140000 KiB | met | measured peak RSS above 140000 KiB under the protocol |
| talma_k11 T-C3 | self-compile live count | 3668293 | 2403267 | 2412639 | at or below 1000 with malloc greater than free | not met | measured live count above 1000 or malloc not greater than free under the protocol |
| talma_k11 T-C4 | self-compile free count | 55 | 55 | 55 | at or above 3600000 | not met | measured free count below 3600000 under the protocol |
| talma_k11 T-C5 | self-compile requested bytes | 114703032 | 86154808 | 86585808 | at or below 100000000 | met | measured requested bytes above 100000000 under the protocol |

`T-C3`/`T-C4` stay not met under the unchanged `F049`/`F070`
process-lifetime buffer tradeoff; owner compiler-buffer release tier, trigger a
later compiler-buffer release tier that adds buffer ownership/free, closure
criterion live at or below 1000 and free at or above 3600000 under the
protocol, falsifier measured live above 1000 or free below 3600000 under the
protocol.

## Target outcomes

Each row is a recorded goal in `docs/PERFORMANCE_MILESTONE.md`, not a CI rule.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k11 T-W1 | `literal_search` 256000000 buffer bytes N=9 Talma median and ratios | 0.415021 s, C-O2 0.114751 s, Rust 0.214980 s, T/C-O2 3.62x, T/Rust 1.93x (recorded k7) | 0.414965 s, C-O2 0.114710 s, Rust 0.214865 s, T/C-O2 3.62x, T/Rust 1.93x | 0.214807 s, C-O2 0.114738 s, Rust 0.214943 s, T/C-O2 1.87x, T/Rust 1.00x, output `256000000 62500 123 7999879687500` | median at or below 0.250 s; T/C-O2 at or below 2.00x; T/Rust at or below 1.25x | met | measured Talma median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x under the protocol |
| talma_k11 T-W2 | `dir_walk` 16384 files N=9 Talma median and ratios | 0.031886 s, T/C-O2 2.02x, T/Rust 2.01x (recorded k7) | 0.016013 s, C-O2 0.016140 s, Rust 0.016073 s, T/C-O2 0.99x, T/Rust 1.00x | 0.016057 s, C-O2 0.016056 s, Rust 0.016076 s, T/C-O2 1.00x, T/Rust 1.00x, output `16384 40 802777` | median at or below 0.020 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.25x | met | measured Talma median above 0.020 s, T/C-O2 above 1.25x, or T/Rust above 1.25x under the protocol |
| talma_k11 T-W3 | `json_filter` 1600000 JSON records N=9 Talma median and ratios | 0.264744 s, C-O2 0.114508 s, Rust 0.064543 s, T/C-O2 2.31x, T/Rust 4.10x | 0.264766 s, C-O2 0.114646 s, Rust 0.064483 s, T/C-O2 2.31x, T/Rust 4.11x | 0.214775 s, C-O2 0.114608 s, Rust 0.064574 s, T/C-O2 1.87x, T/Rust 3.33x, output `145600 39028` | median at or below 0.080 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.50x | not met | measured Talma median above 0.080 s, T/C-O2 above 1.25x, or T/Rust above 1.50x under the protocol |
| talma_k11 T-W4 | `expr_interp` 8000000 8-instruction groups N=9 Talma median and ratios | 0.164724 s, C-O2 0.114807 s, Rust 0.114839 s, T/C-O2 1.43x, T/Rust 1.43x | 0.164683 s, C-O2 0.114814 s, Rust 0.114809 s, T/C-O2 1.43x, T/Rust 1.43x | 0.164742 s, C-O2 0.114772 s, Rust 0.114595 s, T/C-O2 1.44x, T/Rust 1.44x, output `64000001 29913` | median at or below 0.130 s; T/C-O2 at or below 1.10x; T/Rust at or below 1.10x | not met | measured Talma median above 0.130 s, T/C-O2 above 1.10x, or T/Rust above 1.10x under the protocol |
| talma_k11 T-W5 | `sort_map` 3200000 i64 elements N=9 Talma median and ratios | 0.314836 s, C-O2 0.264699 s, Rust 0.264718 s, T/C-O2 1.19x, T/Rust 1.19x | 0.314877 s, C-O2 0.264718 s, Rust 0.264795 s, T/C-O2 1.19x, T/Rust 1.19x | 0.314896 s, C-O2 0.264800 s, Rust 0.264792 s, T/C-O2 1.19x, T/Rust 1.19x, output `3200000 104856099188 14716` | median at or below 0.280 s; T/C-O2 at or below 1.05x; T/Rust at or below 1.05x | not met | measured Talma median above 0.280 s, T/C-O2 above 1.05x, or T/Rust above 1.05x under the protocol |
| talma_k11 T-D1 | extended `dir_walk` N=21 Talma median at 16384 files | 0.020448 s (recorded k7 N=21) | 0.016105 s | 0.016044 s, output `16384 40 802777` | median at or below 0.020 s | met | measured N=21 median above 0.020 s under the protocol |
| talma_k11 T-D2 | extended N=21 ratios T/C-O2 and T/Rust | 1.89x and 1.65x (recorded k7 N=21) | T/C-O2 1.00x, T/Rust 1.00x | T/C-O2 1.00x, T/Rust 1.00x | T/C-O2 at or below 1.25x and T/Rust at or below 1.25x | met | measured ratio above 1.25x for either peer under the protocol |
| talma_k11 T-D3 | extended N=21 floor separation | 26.37x floor median (recorded k7 N=21) | 8.93x floor median (0.016105 s / 0.001804 s) | 8.88x floor median (0.016044 s / 0.001806 s) | Talma N=21 median at least 10x the N=21 empty-process floor | not met | measured N=21 median below 10x the N=21 empty-process floor under the protocol |

`T-W3` remaining gap: after median 0.214775 s against goal 0.080 s, gap
0.134775 s; T/C-O2 1.87x against 1.25x; T/Rust 3.33x against 1.50x. Owner
later workload/stdlib or data-structure tier; trigger named consumer need for
JSON parsing throughput or a larger workload scope; closure criterion measured
median at or below 0.080 s with both ratios at or below goals and output
equality; falsifier measured median above 0.080 s or either ratio above goal
under the protocol. `T-W4` remaining gap: 0.164742 s against 0.130 s, gap
0.034742 s; T/C-O2 and T/Rust 1.44x against 1.10x. Owner later interpreter or
closure-call tier; trigger named interpreter/closure-call optimization scope;
closure criterion measured median at or below 0.130 s with both ratios at or
below 1.10x and output equality; falsifier measured median above 0.130 s or
either ratio above 1.10x under the protocol. `T-W5` remaining gap: 0.314896 s
against 0.280 s, gap 0.034896 s; both ratios 1.19x against 1.05x. Owner later
array/sort or allocation tier; trigger named array/allocation optimization
scope; closure criterion measured median at or below 0.280 s with both ratios
at or below 1.05x and output equality; falsifier measured median above 0.280 s
or either ratio above 1.05x under the protocol. `T-D3` remaining gap: N=21
median 0.016044 s is 8.88x floor median 0.001806 s, below the 10x goal;
owner later workload/instrument tier; trigger floor-separation re-evaluation
or a larger-size `dir_walk` protocol; closure criterion measured N=21 median
at or above 10x the N=21 empty-process floor with output equality; falsifier
measured N=21 median below 10x the empty-process floor under the protocol.

## Probe, helper, and instrument evidence

`(measured)` `current/test/k11_inline_probe.talma` has expected stdout
the 11-byte stream `K11 PROBE\n\0` (a trailing NUL) and exit 0. It covers: (a) a pure eligible leaf
helper with i64/ptr params used in a loop; (b) a helper whose parameter names
match caller variables; (c) a recursive helper left as a call; (d) a helper
with a store side effect left as a call and executed once; (e) an eligible
helper with a non-simple argument left as a call; (f) nested eligible calls
under let/if inlined; (g) a scalar-parameter helper called with a drop-tracked
Box argument whose RC wrapper `talmaIncRc` keeps the call; (h) the minimal
`applyI64Fn`/`FnType` closure-call reproducer from the stopped pre-RC attempt.
Compiled CLIF is 28104 bytes sha256
`5e04fe03d0758a59854cc5c7588e14310d65fe46a7919bf1191ace7f09b570bc` under
the child compiler and 28835 bytes sha256
`9827656af9d5c64bc955157621f064f96d6ebecb399b6ebbb2e91d0c8dfd620a` under the
parent compiler; both binaries exit 0 with the 11-byte `K11 PROBE\n\0` stream. `literal_search`
child CLIF has `scanGo` with 0 `call` instructions and no `matchAt` call while
`matchAt` remains a defn; the parent k10 compiler still emits the `matchAt`
call in `scanGo`.

`(measured)` Compiled-probe Valgrind reports `ERROR SUMMARY: 0 errors from 0
contexts` under both parent and child builds. Interposer compile counts are
parent `55660/1/55659/2006360` and child `55791/1/55790/2016472`; the child
difference is recorded because inlining allocates copied eligible bodies in
the compiler AST, which is allowed to differ. Compiler-binary Valgrind host
skip reports `74 errors from 14 contexts` for both parent and child in the
same pre-existing compiler field-read pattern named by earlier tiers, with
`F049`/`F070` process-lifetime buffers retained while the compiled probe arm
is clean. `(measured)` Fault compilers built from scratch source copies — one
with substitution corrupted (swapped arguments), one with inlining disabled,
and one whose simple-argument predicate accepts a `talmaIncRc` call wrapper —
compile, assemble, link, and run the probe; the corrupted and permissive fault
compilers fail probe output/exit or the call/RC structural guard and the
disabled-inlining compiler emits the `matchAt` call and is rejected by the
structural guard.

## Fire-on-fault and gate evidence

K11a checks rotation and pins (`tiers/talma_k10/` 49/49 copy identity, 49
pinned hashes, previous pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 /
k3 39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47 / k9 48 / k10 49), the exact
50-file current list, current seed size/hash, the two-file compiler allowlist
plus 17 unchanged module hashes, all eight stdlib hashes unchanged, fixed
point `clif_B == clif_C == current/frozen.clif` with ``A``/``B`` self-emit
equal to seed and `clif_A != clif_B` recorded with `clif_A` size/sha, and both
`bash benchmarks/workloads/run.sh --check` and `bash
benchmarks/compiler/run.sh --check`, with fire-on-fault arms (extra current
file, missing current file, changed unallowed compiler module `emit.talma`,
changed seed byte, unexpected stdlib change, retained `tiers/talma_k10` pin
drift, and a fixed-point fault arm treating `clif_A == clif_B` as required
that rejects the changed compiler, demonstrating the k2 adaptation). K11b
checks the structural inlining guard positive on `literal_search` and the k11
probe, a before-failing arm from the parent `tiers/talma_k10/frozen.clif`
compiler, fire-on-fault compilers with inlining disabled and a permissive
simple-argument predicate, plus compiler-benchmark policy positive and
inherited fault arms for mutated delta/source/seed/threshold, parent-equals-
child, and margin regression. K11c checks probe compile/output/exit under
child and parent, semantic output parity for the k11 probe, k8/k9/k10 probes,
and the five workload sources via `run.sh --check`, restored exact identity,
target-block, and compiled-run parity for inherited checks (M1a/M1j and K9a
semantic parity where full CLIF differs; 25/25 K9a parity cases), compiled-probe
Valgrind, interposer counts bounded to 1% child-over-parent with fault arms,
pinned compiler-binary host skip `ERROR SUMMARY: 133 errors from 17 contexts`
with fault arms, and fault compilers compiled, linked, run, and rejected,
including the k11-source revert emitting the k10 parent seed. K11d checks
findings/docs/root/milestone/progress/workload policies positive with `rows=79
sources=prereqs=51,compiler=25,closure=3`, `tiers=65 arcs=5`, `F079` open, and
`k10_pins=49`, plus eight fire-on-fault arms (wrong `F079` status, mutated
progress value, mutated target outcome, mutated baseline value, forbidden role
token, stale token, mutated frozen pin, root layout token). `(measured)` Local
final gate: `/usr/bin/time -p bash current/check-step.sh` exits 0 with final
line `all checks passed (.clif size: 1312916 bytes)` and `real 269.11` s
against the recorded k10 local 264.49 s (+4.62 s, at or below the 30 s local
addition target); `bash current/check-docs.sh` exits 0. `(measured)` CI run
`51302497115` for `c4f6efd78ef1d8de2c6c094bb389ded5e92beab1` reports `check`
674 s (09:52:00Z–10:03:14Z) and `platform-arm64` 104 s
(09:51:58Z–09:53:42Z), both green. `(derived)` Projection from post-merge main
merge `check` 688 s (07:04:49–07:16:17Z) plus the 4.62 s local addition is
692.62 s, below the 16-minute (960 s) 80% ceiling; observed `check` 674 s is
below that ceiling and observed `platform-arm64` 104 s is below the 12-minute
(720 s) ceiling; the docs-only ledger fast path stays at 6 s check and 6 s
platform-arm64. No timing pass/fail threshold is asserted.

## talma_k11 rejected pre-RC design

The stopped pre-RC attempt is recorded as a rejected design, not a new
findings-register row (`docs/FINDINGS.md` stays unchanged at 79 rows with
`F079` open and `closure=3`). Mechanism trace: pre-RC inlining ran before
`captureRewriteDefns` and removed the call boundary before `crwTermArgs`
could insert `talmaIncRc`; the compiler bridges drop-tracked `Type`/`Term`/
`Surface` values through scalar `i64` parameters, so the removed call let an
early drop appear through `placeDeadDrop -> paramDropOwned -> crwDefns`. The
minimal `applyI64Fn`/`FnType` closure-call reproducer compiled with parent
`A` exit 0; child `B` exited 1 with `tier11: 1:1: callee expression is not a
function type`, and Valgrind on `B` added `Invalid read of size 4` in
`tcCallIndirect` (11 errors/5 contexts versus 10/4 on `A`). Post-RC
placement avoids the defect because `captureRewriteDefns` already wrapped a
drop-tracked argument needing `talmaIncRc` as a call term, which is not a
simple argument and is excluded by the simple-argument rule; simple arguments
that remain lose no call-boundary RC increment. The fixed-point adaptation
records `clif_A != clif_B` with the k2 precedent values above instead of
claiming `clif_A == clif_B`. Rejected-design owner: `compiler/RC ownership
tier`; trigger: any future pre-RC call-site inliner or any change removing
call-boundary RC increment for drop-tracked arguments; falsifier: a compiler
build that inlines a call whose drop-tracked argument needs `talmaIncRc`
wrapping or loses that wrapper, with the minimal `applyI64Fn`/`FnType`
reproducer failing exit 1 with `callee expression is not a function type` and
Valgrind invalid read in `tcCallIndirect`.

## Remaining gaps and next step

The named target `T-W1` is met and `T-W2`, `T-D1`, `T-D2`, `T-C1`, `T-C2`,
and `T-C5` remain met. `T-W3`, `T-W4`, `T-W5`, and `T-D3` remain not met with
the gaps, owners, triggers, and falsifiers recorded in the target table and
prose above. `F049`/`F070` process-lifetime buffers keep `T-C3`/`T-C4` not met;
`F079` was tracked open at that freeze and resolved in `talma_k16`. No new primitive, T24 unroll depth, memchr/SIMD, thread, or
stdlib change is part of this tier.

## Non-claims

- No timing threshold is asserted and `no CI job` gains a timing assertion.
- No performance claim is made beyond the measured conditions and recorded
  target outcomes; `T-W3`, `T-W4`, `T-W5`, `T-C3`, `T-C4`, and `T-D3` are not
  claimed met.
- No new primitive, no T24 unroll-depth change, no stdlib change, and no
  `emit.talma` codegen-rule change is included.
- `F079` was tracked open at that freeze and resolved in `talma_k16`; `rows=79` and `closure=3` are retained; no phase-2 tool claim is
  made.
- The stopped pre-RC attempt is a rejected design recorded here and in the
  tier records; it is not a shipped defect row.


## talma_k10 history

### talma_k10 record

### talma_k10 Summary

This record covers the `talma_k10` bounded stdlib `dir_walk`
direct-load/store optimization increment, preserving the `talma_k9` and
`talma_k8` history below. The baseline on `main` is commit
`459a619c32fdbaac05dbba304fa39a6b7ac9065e`. The parent compiler is built from
retained `tiers/talma_k9/frozen.clif` (1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`); the
child compiler is built from `current/frozen.clif`, which is byte-identical to
the parent seed (1281727 bytes, same sha256).

The retained baseline tree has 48 files with copy identity 48/48 against
`tiers/talma_k9/`; the new current tree has 49 files and `tiers/` has 64
previous retained tiers. The bounded change edits only three live stdlib modules:
`stdlib/lib/std/dir.talma` removes the per-byte `dirByteAt` helper calls from
`dirHasNul`, `dirCopyPath`, `dirNameLen`, and `dirCopyName`;
`stdlib/lib/std/path.talma` removes the per-byte `pathByteAt` helper calls
from `pathHasNul`, `pathCopyRange`, `pathStripTrailSlash`,
`pathSegStartBack`, `pathSegIsDot`, `pathSegIsDotDot`, `pathLastSlash`,
`pathJoin`, and `pathNormalize`; and `stdlib/lib/std/stat.talma` removes the
per-byte `statByteAt` helper calls from `statHasNul` and `statCopyPath`. Each
loop uses direct `(loadI8 (iadd ...))`/`storeI8` expressions with the same
bounds, NUL, capacity, error-code, scratch-size, export, signature, and
one-cell 48-byte `Stat` behavior. No compiler source, seed, workload source,
or CI timing assertion changes.

Target outcomes: `T-W2`, `T-D1`, and `T-D2` met; `T-D3` not met because the
N=21 Talma median 0.016682 s is 9.01x the N=21 empty-process floor median
0.001851 s, below the 10x floor-separation goal. No timing value is a CI
pass/fail rule and no CI job gains a timing assertion.

### talma_k10 Conditions and commands

Measurements use the workload protocol in `docs/PERFORMANCE_MILESTONE.md`:
host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D
16-Core Processor, 32 cores, Solus 4.9 Serenity, gcc `(Solus) 15.2.1
20260604`, rustc `1.99.1 (58cf8f9c3 2026-10-13)`, Python `3.14.11`,
assembler `assembler/target/release/talma_assembler`, caps 32 GB vmem and 60 s
per run, 4 GB vmem compile cap, one warm-up, N=9 for `dir_walk`, N=21 for the
extended `dir_walk`, output equality with `cmp` before timing, and a quiet
host check. The quiet checks passed before every run (`machine quiet at start
(no process above 5% CPU)`).

Exact commands:

```sh
bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload dir_walk --out /tmp/k10_before_dirwalk.md
python3 -B current/test/dir_walk_extended.py --seed current/frozen.clif --out /tmp/k10_before_extdirwalk.md
bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload dir_walk --out /tmp/k10_after_dirwalk.md
python3 -B current/test/dir_walk_extended.py --seed current/frozen.clif --out /tmp/k10_after_extdirwalk.md
bash benchmarks/workloads/run.sh --check
bash benchmarks/compiler/run.sh --check
```

### talma_k10 Compiler fixed point and source allowlist

`(measured)` The nineteen compiler sources (`current/src/compiler.talma` plus
eighteen `current/lib/cmp/*.talma`) and `current/frozen.clif` are
byte-identical to `tiers/talma_k9/` (copy identity 20/20, seed delta 0). The
fixed-point chain `clif_A == clif_B == clif_C == current/frozen.clif` has `cmp`
exit 0 for every comparison; `current/frozen.clif` is 1281727 bytes with
sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`.
Falsifier: any `cmp` difference between the compiler sources, seeds, or
emitted CLIF.

Changed stdlib allowlist relative to baseline `main`
`459a619c32fdbaac05dbba304fa39a6b7ac9065e`:

| path | baseline sha256 | new sha256 |
|---|---|---|
| `stdlib/lib/std/dir.talma` | `0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553` | `c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0` |
| `stdlib/lib/std/path.talma` | `8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667` | `2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e` |
| `stdlib/lib/std/stat.talma` | `8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392` | `aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd` |

The other five stdlib modules stay byte-identical to baseline:
`args.talma` `fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8`,
`bytes.talma` `23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d`,
`env.talma` `3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b`,
`io.talma` `fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499`,
`sys.talma` `1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7`.
`M3c`, `M6c`, and `M7c` contracts remain active: `std/path` has no `use`,
`extern`, `data`, `malloc`, or `free` declarations; `std/stat` keeps exports
`Stat statPath lstatPath statIsDir statIsReg statIsLink`, externs `malloc`,
`stat`, `lstat`, one `Stat` data with `MkStat`, and scratch buffers 4096 and
144 bytes; `std/dir` keeps exports `dirOpen dirNextInto dirClose`, externs
`opendir`, `readdir`, `closedir`, `__errno_location`, and one 4096-byte
scratch buffer. Falsifier: any other module hash changes or any contract check
fails.

### talma_k10 Before and after compiler self-compile measurements

`(derived)` Compiler source and seed are byte-identical to `tiers/talma_k9/`
(20/20 copy identity, seed delta 0), so the parent-versus-child compiler
benchmark delta is 0 and no compiler benchmark timing rerun is needed.
Falsifier: any compiler source or seed byte difference, any emitted CLIF sha
difference, or any measured matched-metric delta above 0. The k9 compiler
self-compile record is preserved in the `talma_k9` history below: median
0.214759 s, peak RSS 110696 KiB, interposer
2320927/55/2320872/83488752, `T-C1`, `T-C2`, `T-C5` met and `T-C3`/`T-C4` not
met under the unchanged `F049`/`F070` tradeoff. `bash
benchmarks/compiler/run.sh --check` exits 0 with self-compile CLIF equal to
the seed and fixture two-run equality.

### talma_k10 Target outcomes

Each row is a recorded goal in `docs/PERFORMANCE_MILESTONE.md`, not a CI rule.

| id | metric | pre-change baseline | same-session before | after | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k10 T-W2 | `dir_walk` 16384 files N=9 Talma median and ratios | 0.031886 s, T/C-O2 2.02x, T/Rust 2.01x (recorded k7) | 0.032215 s, C-O2 0.016098 s, Rust 0.016100 s, T/C-O2 2.00x, T/Rust 2.00x | 0.016018 s, C-O2 0.016028 s, Rust 0.016090 s, T/C-O2 1.00x, T/Rust 1.00x, output `16384 40 802777` | median at or below 0.020 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.25x | met | measured Talma median above 0.020 s, T/C-O2 above 1.25x, or T/Rust above 1.25x under the protocol |
| talma_k10 T-D1 | extended `dir_walk` N=21 Talma median at 16384 files | 0.020448 s (recorded k7 N=21) | 0.032218 s | 0.016682 s, output `16384 40 802777` | median at or below 0.020 s | met | measured N=21 median above 0.020 s under the protocol |
| talma_k10 T-D2 | extended N=21 ratios T/C-O2 and T/Rust | 1.89x and 1.65x (recorded k7 N=21) | T/C-O2 2.01x, T/Rust 2.00x | T/C-O2 1.05x, T/Rust 1.05x | T/C-O2 at or below 1.25x and T/Rust at or below 1.25x | met | measured ratio above 1.25x for either peer under the protocol |
| talma_k10 T-D3 | extended N=21 floor separation | 26.37x floor median (recorded k7 N=21) | 17.85x floor median (0.032218 s / 0.001805 s) | 9.01x floor median (0.016682 s / 0.001851 s) | Talma N=21 median at least 10x the N=21 empty-process floor | not met | measured N=21 median below 10x the N=21 empty-process floor under the protocol |

`(measured)` Full N=9 before/after values: at 16384 files Talma median
0.032215 s before and 0.016018 s after, C-O2 0.016098 s to 0.016028 s, Rust
0.016100 s to 0.016090 s, peak RSS 16304 to 16456 KiB, floor 0.001811 s to
0.001783 s, output `16384 40 802777`; at 4096 files Talma 0.007969 s to
0.003874 s with output `4096 40 200677`; at 1024 files Talma 0.003875 s to
0.001889 s with output `1024 40 50200`. Full N=21 before/after values at
16384 files: C-O0 median 0.016084 s before and 0.016363 s after, C-O2
0.016052 s before and 0.015843 s after, Rust 0.016086 s before and 0.015900 s
after, Talma peak RSS 15736 to 15540 KiB, output `16384 40 802777` with `cmp`
exit 0. The recorded k7 N=21 baseline was Talma median 0.020448 s, C-O0
0.011302 s, C-O2 0.010797 s, Rust 0.012367 s with floor separation 26.37x.

`T-D3` remaining gap and ownership: N=21 median 0.016682 s is 9.01x floor
median 0.001851 s (9.23x floor min 0.001807 s), below the 10x goal boundary
0.018510 s; gap 0.001828 s. This is a floor-separation guard made tight by the
speedup toward peer time, not a regression; owner later workload/instrument
tier; trigger floor-separation re-evaluation or a larger-size `dir_walk`
protocol; closure criterion measured N=21 median at or above 10x floor with
output equality; falsifier measured N=21 median below 10x the N=21
empty-process floor under the protocol. `T-D3` is not claimed met.

### talma_k10 Probe, helper, and instrument evidence

`(measured)` `current/test/k10_dir_walk_probe.talma` (sha256
`9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82`) has
expected stdout `K10 PROBE\n` (10 bytes) and exit 0. It exercises `pathJoin`
normal, trailing-slash, absolute-b, empty, cap-failure, negative-length, and
embedded-NUL cases; `pathNormalize`, `pathBase`, `pathDir`, and
`pathToCString` boundary cases; `statPath` on a missing path and an
embedded-NUL path returning status `-1`; and `dirOpen`/`dirNextInto`/
`dirClose` invalid-handle, embedded-NUL, and capacity cases. Compiled CLIF is
97489 bytes sha256
`8f7987af13e5593f3a10a447931e9dd87a3c138b366b2e1eaeab34354ae1c417`; the
compiled program exits 0 with the expected 10 bytes; Valgrind 3.28.1 reports
`ERROR SUMMARY: 0 errors from 0 contexts` with 4 allocs and 4 frees (192
bytes); interposer compile counts are 162802/1/162801/5800152. The
compiler-binary Valgrind host skip names the unchanged pre-existing compiler
field-read pattern and `F049`/`F070` process-lifetime buffers while the
compiled probe arm is clean.

`(measured)` `K10b` compiles `benchmarks/workloads/dir_walk/dir_walk.talma`
and the k10 probe with the current compiler and current stdlib and checks 13
hot functions (`dirHasNul`, `dirCopyPath`, `dirNameLen`, `dirCopyName`,
`statHasNul`, `statCopyPath`, `pathHasNul`, `pathCopyRange`,
`pathStripTrailSlash`, `pathSegStartBack`, `pathSegIsDot`, `pathSegIsDotDot`,
`pathLastSlash`) for direct `load.i8`/`store.i8` and no call instructions; no
`pathByteAt`, `statByteAt`, or `dirByteAt` function or symbol is emitted. A
scratch baseline-style helper-call stdlib and a scratch single reverted loop
both compile and are rejected. `(measured)` `K10c` builds two fault stdlibs
(corrupted `pathCopyRange` destination offset and dropped `dirOpen` NUL
check); both compile, link, and run the probe and fail its expected
output/exit. `current/test/dir_walk_extended.py` is statically syntax-checked
in K10c/K10d without a timing run in CI; `bash benchmarks/workloads/run.sh
--check` exits 0 with five workloads at three sizes byte-equal.

### talma_k10 Fire-on-fault and gate evidence

K10a checks rotation and pins (`tiers/talma_k9/` 48/48 copy identity, 48
pinned hashes, previous pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 /
k3 39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47 / k9 48), the exact 49-file
current list, current seed size/hash, compiler source and seed identity to
`tiers/talma_k9/` 20/20, the stdlib allowlist pins (three changed modules with
new hashes and five unchanged baseline hashes; changed files differ from
baseline), fixed point `clif_A == clif_B == clif_C == current/frozen.clif`,
and `bash benchmarks/workloads/run.sh --check`, with six fire-on-fault arms
(extra current file, missing current file, changed compiler source, changed
seed, unexpected stdlib change including `env.talma` and extra module,
retained k9 pin drift). K10b checks the structural direct-load/store guard
positive on dir_walk and the probe, a before-failing baseline-style
helper-call stdlib compiled before rejection, and a fire-on-fault single
reverted loop compiled before rejection. K10c checks k10 probe
compile/output/exit, interposer counts, compiled-probe Valgrind, the named
compiler-binary host skip, `dir_walk` outputs `1024 40 50200` and
`16384 40 802777`, and two fault stdlibs compiled, linked, run, and rejected.
K10d checks findings/docs/root/milestone/progress/workload policies positive
with `rows=79 sources=prereqs=51,compiler=25,closure=3`, `tiers=64 arcs=5`,
and `k9_pins=48`, and eight fire-on-fault arms (wrong `F079` status, mutated
progress value, mutated target outcome, mutated baseline value, forbidden
role token, stale token, mutated frozen record pin, root layout token).
Recorded adaptations: current file count 48 -> 49 in K2a through K10a and
exact lists in K7a/K8a/K9a/K10a add `test/k10_dir_walk_probe.talma`;
root-hygiene tier count 63 -> 64 in K2f/K3f/K4d/K5c/K6d/K7d/K8d/K9d/K10d;
current-tier aliases `talma_k9` -> `talma_k10`; parent seed
`tiers/talma_k9/frozen.clif`; old stdlib hash checks in 24 inherited blocks
plus the O3A old-root block updated to the three new pinned hashes while the
five unchanged module hashes stay baseline; R1/R2/R10 old-root manifest checks
and R10/X/L/D closure validator invocations use scratch copies of the frozen
R1 manifest and R10 closure record with only the three updated stdlib hashes
substituted while the frozen manifest, closure record, and R10_HASHES pins
stay byte-identical; and `M3b` path fault seds adapted to direct-load
expressions with the same assertions. `(measured)` Local final gate:
`/usr/bin/time -p bash current/check-step.sh` exits 0 with final line
`all checks passed (.clif size: 1281727 bytes)` and `real 264.49` s against the
recorded k9 local `260.01` s (+4.48 s, at or below the 30 s local addition
target); `bash current/check-docs.sh` exits 0 and reports `real 0.32` s.
`bash benchmarks/compiler/run.sh --check` exits 0 with self-compile CLIF equal
to seed and fixture two-run equality; `bash benchmarks/workloads/run.sh
--check` exits 0 with `workloads=5 sizes=3 output=byte-equal no timing
performed no record written`. `(derived)` Projection from observed post-merge
main merge `check` 485 s (05:35:27Z–05:43:32Z) plus the 4.48 s local addition
is 489.48 s, below the 13-minute (780 s) projected target and the 16-minute
(960 s) 80% ceiling; `platform-arm64` 107 s (05:35:26Z–05:37:13Z) plus under
one second of static docs work stays far below the 12-minute (720 s) ceiling;
the docs-only ledger fast path stays at 7 s check and 6 s platform-arm64. No
CI job gains a timing assertion.

### talma_k10 Remaining gaps and next step

`T-D3` remains not met for the recorded floor-separation guard with gap
0.001828 s to 10x floor median; owner later workload/instrument tier, trigger
floor-separation re-evaluation or a larger-size `dir_walk` protocol. `T-W2`,
`T-D1`, and `T-D2` are met. No new primitive, compiler pass, workload source,
or CI timing assertion is added. `docs/FINDINGS.md` stays unchanged at
`rows=79` and `closure=3`; `F079` was tracked open at that freeze and resolved in `talma_k16`, and the seven `talma_k6` rows
stay resolved with unchanged carried dispositions. Frozen records stay
unchanged with sha256: `arcs/closure/ARC-PROPOSAL.md`
`3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35`,
`arcs/closure/ARC-AMENDMENT.md`
`8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8`,
`benchmarks/workloads/RESULTS.md`
`10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e`,
`benchmarks/workloads/dir_walk/dir_walk.talma`
`03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7`, and
`benchmarks/compiler/RESULTS.md`
`4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b`.

### talma_k10 Non-claims

No timing threshold is asserted and no CI job gains a timing assertion. No
timing value in this record is a shared-CI pass/fail rule. The increment adds
no new primitive, compiler pass, workload source, or library module, and makes
no performance claim beyond these measured single-host, single-session
conditions and instrument limits. No frozen record or finding row is changed.

## talma_k9 history

### talma_k9 summary

This record covers the `talma_k9` bounded compiler hot-accessor and call-overhead
reduction increment, preserving the `talma_k8` history below. The baseline on
`main` is commit `f18a2f7d55120df8db69815e7fc100cdcaa9dfee`. The parent
compiler is built from retained `tiers/talma_k8/frozen.clif` (1278610 bytes,
sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`); the child
compiler is built from `current/frozen.clif` (1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`).

The bounded change is compiler-internal helper and call-site simplification in
four allowed modules: `current/lib/cmp/base.talma` makes `listGet` a direct
load through the three-word raw list state cell, adds a first-byte mismatch
fast path to `sliceEq`, and adds a length check before dereference plus a
first-byte mismatch fast path to `sliceEqCstr`; `current/lib/cmp/types.talma`
reads `tagOf` and payload-slot fields directly for the final A4 layout and
inlines the hot linear-table lookup loops (`fnFindGo`, `dataFindGo`, `vtFindGo`,
`vtFindParentGo`, `vtFindByTagGo`, and the variant-table scans) with a
length-plus-first-byte filter before `sliceEq`; `current/lib/cmp/borrow.talma`
reads raw borrow-signature entry fields directly in its lookup and fixpoint
summary paths; and `current/lib/cmp/reuse.talma` short-circuits GATE-B so
`gateBHolds` runs only for defns that pass GATE-A instead of eagerly for all
1164 defns under strict `iand`, and reads `DefnEntry` fields directly in the
gate walk. Emitted codegen rules and user-program codegen are unchanged.

Target outcomes: `T-C1` (median wall time), `T-C2` (peak RSS), and `T-C5`
(requested bytes) are met; `T-C3` (live count) and `T-C4` (free count) remain
not met under the unchanged process-lifetime `F049`/`F070` tradeoff. The
bounded increment target at or below `0.620 s` is met. No timing value is a CI
pass/fail rule, and no CI job gains a timing assertion.

### talma_k9 conditions and commands

Measurements use the compiler self-compile protocol in
`docs/PERFORMANCE_MILESTONE.md`: host `hakim-linux`, kernel
`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores,
Solus 4.9 Serenity, gcc `(Solus) 15.2.1 20260604`, rustc `1.99.1
(58cf8f9c3 2026-10-13)`, Python `3.14.11`, assembler
`assembler/target/release/talma_assembler`, caps 4 GB vmem and 60 s per compile,
one warm-up and N=9 timed runs with `python3 time.perf_counter`, separate
`os.fork`/`os.wait4` peak-RSS pass, and separate `LD_PRELOAD` malloc/free
interposer. The quiet check passed before the recorded run (no process above 5%
CPU at start). The empty-process floor was 0.001781 s (empty C process, best of
9). Emitted CLIF equality was checked with `cmp` before timing.

Exact commands:

```sh
bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k8/frozen.clif --out current/COMPILER_BENCHMARK.md
python3 -B /tmp/k9_parent_selfcompile.py
bash benchmarks/workloads/run.sh --check
perf record -q -o /tmp/k9_before.data -e cycles:u -F 999 <parent-compiler> -I current/lib current/src/compiler.talma
perf record -q -o /tmp/k9_after.data -e cycles:u -F 999 <child-compiler> -I current/lib current/src/compiler.talma
```

The parent full-statistics helper `/tmp/k9_parent_selfcompile.py` has sha256
`e44d65dddcf23e642ad0566665108ee2195897fcdd00db848ddf08d46e2b06f5`; it is a
scratch script outside the repository that mirrors the runner's caps, warm-up,
N=9 timing, peak-RSS pass, interposer pass, and output equality check for the
parent compiler built from `tiers/talma_k8/frozen.clif` compiling
`current/src/compiler.talma` with `-I current/lib`. Its quiet check reported
`machine quiet at start (no process above 5% CPU)`.

Profile evidence before the change (parent compiler built from
`tiers/talma_k8/frozen.clif`, `perf 7.3.9`, one profiled self-compile, about
`3.20e9` cycles) reported top functions `sliceEq` 19.38%, `listGet` 10.98%,
`bsNl` 9.65%, `gateBInBody` 7.23%, `FnEntryNl` 5.42%, `FnEntryNp` 5.03%,
`memcmp` 4.49%, `bsNp` 4.13%, `gateBInBodyArgs` 3.78%, `listData` 2.91%,
`talmaRcGuard` 2.40%, and `layoutA4` 1.70%. After the change on the child
compiler (about `9.82e8` cycles; same command, flags, and source), the top
functions are `borrowSigFindGo` 12.08%, `listGet` 10.44%, `sliceEq` 9.23%,
`fnFindGo` 8.05%, `memcmp` 5.87%, allocation floor 5.87%, `talmaIncRc` 3.87%,
`sliceEqCstr` 3.78%, `paramEscapesFix` 3.29%, and `bufLen` 2.98%; `gateBInBody`,
`listData`, `bsNp`, `bsNl`, `FnEntryNp`, and `FnEntryNl` leave the top list.
Falsifier for the call-overhead mechanism: if inlining and call-site
simplification did not reduce self-compile cycles or median wall time, the
call-overhead hypothesis is refuted; both the profiled cycle count and median
wall time fell.

### talma_k9 compiler fixed point and source allowlist

`(measured)` The fixed-point chain from parent seed `tiers/talma_k8/frozen.clif`
is `P -> clif_A -> A -> clif_B -> B -> clif_C`. `P` is built from the parent
seed, `A` from `clif_A`, and `B` from `clif_B`; `P`, `A`, and `B` each compile
`current/src/compiler.talma` with `-I current/lib`. All three emits equal
`current/frozen.clif` byte-for-byte: 1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, with
`clif_B == clif_C` (`cmp` exit 0) and `A`/`B` self-emit equal to
`current/frozen.clif`. Falsifier: any `cmp` difference between `clif_A`,
`clif_B`, `clif_C`, or `current/frozen.clif`.

Changed compiler source allowlist relative to `tiers/talma_k8/`:

| path | sha256 | role |
|---|---|---|
| `current/lib/cmp/base.talma` | `d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6` | direct `listGet`; first-byte `sliceEq` and length-checked first-byte `sliceEqCstr`; section 6 comment |
| `current/lib/cmp/borrow.talma` | `afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79` | direct borrow-signature fields in hot lookup and fixpoint paths |
| `current/lib/cmp/reuse.talma` | `daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711` | short-circuit GATE-B and direct `DefnEntry` reads |
| `current/lib/cmp/types.talma` | `26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb` | direct A4 `tagOf`/field reads and hot table lookups |

`current/src/compiler.talma` and the other fourteen compiler modules are
byte-identical to `tiers/talma_k8/`; the source root keeps sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`. The
layout-dependent direct reads assume the stage-3 final A4 read and emit layout;
the K9a gate asserts `layoutA4` returns 1, `readLayout` and `emitLayout` return
`layoutA4`, and `current/lib/cmp/base.talma` keeps the three-word raw state-cell
offsets and the updated section 6 comment.

`(measured)` Parent and child compilers emitted byte-identical CLIF for the
committed probes `current/test/k8_compiler_probe.talma` and
`current/test/k9_compiler_probe.talma`, for all five workload sources
(`literal_search`, `dir_walk`, `json_filter`, `expr_interp`, `sort_map`), and
for the 18 fixture compiles; all comparisons had zero differences. Because
codegen did not change, no workload timing run was repeated;
`bash benchmarks/workloads/run.sh --check` exits 0 with five workloads at three
sizes byte-equal across Talma, C-O0, C-O2, and Rust (`WORKLOAD BENCHMARK CHECK
OK: workloads=5 sizes=3 output=byte-equal no timing performed no record
written`).

### talma_k9 before and after compiler self-compile measurements

Pre-change k8 recorded values are preserved in the `talma_k8` history section
below and in `docs/PERFORMANCE_BASELINE.md`: median 0.716012 s, peak RSS
109680 KiB, interposer malloc/free/live/requested bytes
2308582/55/2308527/83115760.

Same-session parent and child self-compile measurements from
`current/COMPILER_BENCHMARK.md`:

| metric | parent (`tiers/talma_k8/frozen.clif`) | child (`current/frozen.clif`) |
|---|---:|---:|
| median wall time (s) | 0.615349 | 0.214759 |
| minimum wall time (s) | 0.615028 (separate parent run) | 0.214512 |
| maximum wall time (s) | 0.615267 (separate parent run) | 0.214906 |
| population variance (s^2) | 7.216e-09 (separate parent run) | 1.127e-08 |
| peak RSS (KiB) | 110716 | 110696 |
| interposer malloc | 2320927 | 2320927 |
| interposer free | 55 | 55 |
| interposer live | 2320872 | 2320872 |
| interposer requested bytes | 83488752 | 83488752 |
| single M=250 median (s) | 0.016097 | 0.008018 |
| single M=500 median (s) | 0.032186 | 0.016108 |
| single M=1000 median (s) | 0.114527 | 0.064460 |
| modules K=10 per=25 median (s) | 0.016218 | 0.008065 |
| modules K=20 per=25 median (s) | 0.032292 | 0.016128 |
| modules K=40 per=25 median (s) | 0.114572 | 0.032342 |

The separate parent run recorded minimum 0.615028 s, median 0.615107 s, maximum
0.615267 s, population variance 7.216e-09 s^2, peak RSS 110460 KiB, and
interposer 2320927/55/2320872/83488752; its median differs from the
same-invocation parent median 0.615349 s by 0.000120 s. Parent-versus-child
relative deltas from `current/COMPILER_BENCHMARK.md`: self-compile median wall
time -65.10%, peak RSS +0.00%, malloc +0.00%, free +0.00%, live +0.00%,
requested bytes +0.00%; scaling single M=250 -50.19%, single M=500 -49.95%,
single M=1000 -43.72%, modules K=10 -50.27%, modules K=20 -50.06%, modules K=40
-71.77%. No matched metric increases above the pre-stated 10% margin; the
largest relative increase is +0.00%. The interposer counts are equal for parent
and child because the change adds no allocation; the wall-time reduction is the
measured effect of removing call and accessor overhead. Falsifier: any matched
metric relative increase above 10%, a child median not below the parent, or any
`cmp` mismatch before timing.

### talma_k9 target outcomes

Each row is a recorded goal in `docs/PERFORMANCE_MILESTONE.md`, not a CI rule.
Target outcomes under the protocol:

| id | metric | pre-change baseline | same-session parent | child | goal | outcome | falsifier |
|---|---|---|---|---|---|---|---|
| talma_k9 T-C1 | self-compile median wall time | 0.716012 s | 0.615349 s | 0.214759 s | at or below 0.550 s | met | measured median above 0.550 s under the protocol |
| talma_k9 T-C2 | self-compile peak RSS | 109680 KiB | 110716 KiB | 110696 KiB | at or below 140000 KiB | met | measured peak RSS above 140000 KiB under the protocol |
| talma_k9 T-C3 | self-compile live count | 2308527 | 2320872 | 2320872 | at or below 1000 | not met | measured live count above 1000 under the protocol |
| talma_k9 T-C4 | self-compile free count | 55 | 55 | 55 | at or above 3600000 | not met | measured free count below 3600000 under the protocol |
| talma_k9 T-C5 | self-compile requested bytes | 83115760 | 83488752 | 83488752 | at or below 100000000 | met | measured requested bytes above 100000000 under the protocol |

`T-C1` bounded target outcome: child median 0.214759 s is at or below the
bounded target 0.620 s and at or below the `T-C1` goal 0.550 s; the measured
reduction is 0.400590 s (-65.10%) against the same-session parent and
0.501253 s (-70.01%) against the recorded k8 median 0.716012 s. Falsifier: a
measured median above the bounded target or `T-C1` goal under the protocol.

`T-C3` and `T-C4` tradeoff and remaining gap: the live count is 2320872 and the
free count is 55 because the compiler buffer and list backing blocks remain
process-lifetime by the closed `F049`/`F070` design; the parent and child
allocation counts are equal because the increment adds no allocation and frees
no process-lifetime block. Owner: later compiler-buffer release tier or broader
compiler ownership/RC tier. Trigger: named tool compile-memory bound, a
measured self-compile peak RSS or live-bytes increase beyond the recorded
bound, or an explicit compiler-buffer release tier. Closure criterion:
after-passing `T-C3` live at or below 1000 and `T-C4` free at or above 3600000
under the protocol with output equality, recorded with the release design and
`F049`/`F070` reopen evidence. Falsifier: measured live count above 1000 or
free count below 3600000 under the protocol. These targets are not claimed met,
and `F049` and `F070` remain closed and unchanged.

### talma_k9 probe, helper, and instrument evidence

`(measured)` `current/test/k9_compiler_probe.talma` (sha256
`175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0`) has
expected stdout `K9 PROBE\n` (9 bytes) and exit 0. Parent and child compilers
emit byte-identical CLIF (29096 bytes, sha256
`d0f9cb1a0bb5f0e5119a42525ebcd66475178d74887f15f79af021d77bf0519b`);
compiled and linked probe binaries exit 0 and print the expected 10 bytes. Under
the `LD_PRELOAD` interposer compiling the probe, parent and child compilation
counts are equal: malloc 55314, free 2, live 55312, requested bytes 1988912;
child is not above parent (equality recorded). Falsifier: child malloc count
above parent for the same probe and flags. Valgrind 3.28.1 on the compiled
probe program runs with `--leak-check=full --error-exitcode=99` and exits 0
with `ERROR SUMMARY: 0 errors from 0 contexts`, `in use at exit: 0 bytes in 0
blocks`, and `total heap usage: 5 allocs, 5 frees, 125 bytes allocated`.
Compiler-binary Valgrind host skip: `--leak-check=no` on the parent and child
compilers compiling the K9 probe reports identical output and `133 errors from
17 contexts` in both binaries (pre-existing invalid reads in the compiler
field-read paths, measured identically on the parent compiler); the compiler
binary also retains process-lifetime buffers (`F049`/`F070`), so
compiler-binary invalid-access-only and leak-clean Valgrind arms are a named
host skip for this increment, while the compiled probe program arm is clean.

`(measured)` The committed helper `current/test/dir_walk_extended.py` (sha256
`bbc12fe4fc957181fd84aaab38efa7fd4b0cce5b68eb7cce7fda75a522765167`) remains
statically syntax-checked in K9c and K9d; no timing run occurs in CI, and
`N=21` output `16384 40 802777` remains recorded in the k8 history.

### talma_k9 fire-on-fault and gate evidence

K9a checks rotation and pins (`tiers/talma_k8/` 47/47 copy identity and 47
pinned hashes, previous pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 / k3
39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47), the exact 48-file current list,
the new child seed size and sha256, the four-module changed source allowlist
with pinned hashes and all other sources unchanged, the layout assertion, fixed
point, parent/child emitted CLIF parity for 25 cases (two probes, five workload
sources, and 18 fixtures), with five fire-on-fault arms (extra current file,
missing current file, changed seed byte, unexpected changed source such as
`emit.talma`, retained k8 pin drift). K9b checks compiler benchmark policy
positive, a before-failing k8-like baseline tree, the 10% parent-versus-child
margin, and 11 fire-on-fault arms (parent seed file, parent hash in record,
record row, delta row, record source hash, changed source outside the
allowlist, unchanged allowed source, frozen baseline, timing threshold
injection, parent-equals-child, margin regression). K9c checks K9 probe
parent/child CLIF equality, compile/run output and exit, interposer counts not
above parent with equality recorded, before-failing parent-as-child assertion,
Valgrind clean compiled probe, compiler-binary host skip, and two fault
compilers actually compiled, assembled, linked, and run: a corrupted inlined
accessor offset fails probe correctness, and a tree reverting the four sources
to `tiers/talma_k8/` emits the parent seed and is rejected by the
seed/fixed-point/allowlist assertion. K9d checks findings, docs, root hygiene
`tiers=63 arcs=5`, milestone policy with this progress record, and eight
fire-on-fault arms (wrong `F079` status, mutated progress value, mutated target
outcome, mutated after-baseline value, forbidden role token, stale token,
mutated frozen record pin, root layout token).

`(measured)` Local final gate: `/usr/bin/time -p bash current/check-step.sh`
exits 0 with final line `all checks passed (.clif size: 1281727 bytes)` and
`real 260.01` s against the recorded k8 local `292.26` s (-32.25 s; at most
30 s addition satisfied); `bash current/check-docs.sh` reports `real 0.31` s.
`bash benchmarks/compiler/run.sh --check` exits 0 with self-compile CLIF equal
to the seed and fixture two-run equality; `bash benchmarks/workloads/run.sh
--check` exits 0 with `workloads=5 sizes=3 output=byte-equal no timing
performed no record written`. `(derived)` Projection from observed post-merge
`check` 719 s plus the bounded static gate addition stays below the 13-minute
(780 s) projected target and the 16-minute (960 s) 80% ceiling;
`platform-arm64` observed 71 s plus under two seconds of static work stays
below the 12-minute (720 s) 80% ceiling; no CI job runs a timing assertion.

`docs/FINDINGS.md` stays unchanged at `rows=79` and `closure=3`; `F079` stays
open; the seven `talma_k6` rows stay resolved with unchanged carried
dispositions; `F049` and `F070` stay closed and unchanged. Frozen records stay
unchanged with sha256: `arcs/closure/ARC-PROPOSAL.md`
`3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35`,
`arcs/closure/ARC-AMENDMENT.md`
`8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8`,
`benchmarks/workloads/RESULTS.md`
`10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e`,
`benchmarks/workloads/dir_walk/dir_walk.talma`
`03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7`, and
`benchmarks/compiler/RESULTS.md`
`4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b`.

### talma_k8 history

The previous bounded increment, `talma_k8`, used baseline commit
`0cb5ed7fc8173d9a7a61b6e67e2e12114481416e`, parent seed
`tiers/talma_k7/frozen.clif` (1277522 bytes, sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`), and child
seed `current/frozen.clif` (1278610 bytes, sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`). Its
changed compiler source allowlist was `current/lib/cmp/base.talma` sha256
`5599a4d0bde97f0157f7ff36d24e835d59726f0ed282d10320f2de54f39fcda4`,
`current/lib/cmp/loader.talma` sha256
`2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381`, and
`current/lib/cmp/prelude.talma` sha256
`ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160`; the
source root kept sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`. The
recorded k7 pre-change baseline was median 0.765880 s (parent live 3849328),
same-session parent median 0.765946 s, child median 0.716012 s (min 0.715829 s, max 0.716514 s,
variance 5.991e-08 s^2), peak RSS 109680 KiB, interposer
2308582/55/2308527/83115760. `T-C1` was not met by 0.166012 s against `0.550`
s; `T-C2` met at 109680 KiB against 140000 KiB; `T-C5` met at 83115760 bytes
against 100000000 bytes; `T-C3` live 2308527 and `T-C4` free 55 were not met
under the process-lifetime `F049`/`F070` tradeoff (live at or below 1000, free
at or above 3600000). The k8 probe `current/test/k8_compiler_probe.talma` had
expected stdout `K8 PROBE\n` and CLIF sha256
`4f1268fc5931f4e77197a81bcc3d0704a143ca6cce800d21ca320b9cb42fac28`; interposer
compile counts were malloc 31434, free 1, live 31433, requested bytes 980624
(parent) and malloc 17881, free 1, live 17880, requested bytes 655216 (child);
compiled-probe Valgrind was `ERROR SUMMARY: 0 errors`; the compiler-binary
host skip reported `51 errors from 12 contexts`; `workloads=5 sizes=3` output
was byte-equal; gate arms were `K8a`, `K8b`, `K8c`, `K8d`; `N=21` extended
`dir_walk` output was `16384 40 802777`.

### talma_k9 remaining gaps and next step

The bounded increment meets `T-C1`, `T-C2`, and `T-C5`, meets the bounded
median target at or below 0.620 s, and records the unchanged unmet
`T-C3`/`T-C4` process-lifetime tradeoff. No new primitive, workload source,
codegen rule, or CI timing assertion is added. The next step is a separate
compiler-buffer release design that reopens `F049`/`F070` with recorded
evidence, or a bounded phase measurement for the remaining lexer/parser/emit
costs.

### talma_k9 non-claims

No timing value in this record is a shared-CI pass/fail rule and no CI job
gains a timing assertion. No timing threshold is asserted. The increment adds
no new primitive; no workload-source change or phase-2 tool claim is made. No
performance claim is made beyond these measured single-host, single-session
conditions and instrument limits. No frozen record or finding row is changed,
and no claim is made that the pre-application milestone as a whole is
complete.

Rejected-design record reference: `rejected-design` limit recorded above.

## talma_k18 summary

The `talma_k18` tier is the measurement and proposal tier for the
`F049`/`F070` process-lifetime compiler-buffer tradeoff. It rotates `talma_k17`
into retained `tiers/talma_k17/` (59 files, copy identity 59/59, 59 pinned
sha256 rows; 71 previous retained tiers in the current map), keeps 62 files in
`current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`,
and `current/frozen.clif` byte-identical to `tiers/talma_k17/`, and adds
`current/BUFFER_RELEASE_PROPOSAL.md`, `current/test/heap_attribution.py`, and
`current/test/buffer_release_policy.py` emitting `BUFFER RELEASE POLICY OK`.
`current/frozen.clif` stays 1351823 bytes sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`; parent
`tiers/talma_k14/frozen.clif` stays 1338739 bytes sha256
`032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed
point stays `clif_B == clif_C == current/frozen.clif` with `clif_A` 1350425
bytes sha256
`e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and
`clif_A != clif_B`. The exit-heap baseline is `malloc=2468649 free=56
live=2468593 requested_bytes=88864584` with complete size-class and
caller-symbol attribution; the ownership constraints, at least four release
candidate ladder entries, instrument limits, falsifier, and explicit human
decision request are recorded in `current/BUFFER_RELEASE_PROPOSAL.md`. Gate
arms `K18a`, `K18b`, `K18c`, and `K18d` cover the increment; `F049` and `F070`
carry the proposal pointer and decision request; `F079` stays resolved with
`closure:3`; `rows=79` and `closure:3` are retained; `LICENSE POLICY OK` and
`BUFFER RELEASE POLICY OK` remain enforced.

## talma_k18 conditions and commands

`(measured)` Host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9
9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, Python 3.14.11,
`cc`/`gcc` `(Solus) 15.2.1 20260604`; caps 4 GB vmem and 60 s per compile
process and 32 GB vmem and 60 s per run process with `ulimit -c 0`; fixed
33-character scratch root so compiler argument lengths are lib 45 and source
60; single-host single-session. Commands: `python3 -B
current/test/heap_attribution.py --root "$PWD"`, `bash current/check-docs.sh`,
`bash benchmarks/compiler/run.sh --check`, `bash benchmarks/workloads/run.sh
--check`, and `/usr/bin/time -p bash current/check-step.sh`. Compiler-binary
Valgrind evidence uses `--leak-check=no` with inherited host-skip pin `21
errors from 5 contexts` on the k14 probe when host skip occurs; compiled probe
Valgrind clean; self-compile `--leak-check=no` reports 30729 errors from 52
contexts of pre-existing invalid reads.

## talma_k18 compiler fixed point and source allowlist

`(measured)` Compiler source and seed are byte-identical to retained
`tiers/talma_k17/` (copy identity 20/20, seed delta 0); `current/frozen.clif`
is 1351823 bytes sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`;
`current/src/compiler.talma` sha256 is
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`;
`current/lib/cmp/rc.talma` sha256 is
`32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`;
`current/lib/cmp/borrow.talma` sha256 is
`f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`; fixed
point stays `clif_A != clif_B` with `clif_A` 1350425 bytes sha256
`e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and
`clif_B == clif_C == current/frozen.clif`. Falsifier: any compiler source or
seed byte difference from `tiers/talma_k17/`.

## talma_k18 exit-heap attribution

`(measured)` `python3 -B current/test/heap_attribution.py --root "$PWD"` exits
0 and prints `TOTAL malloc=2468649 free=56 live=2468593 requested_bytes=88864584
freed_requested_bytes=2240 live_requested_bytes=88862344`. The size-class
partition has 72 classes summing to 2468593 blocks and 88862344 bytes; the
caller-symbol partition has 169 rows including explicit `<unknown>` at 0 blocks
and 0 bytes and sums to 2468593 blocks and 88862344 bytes. Top caller symbols
by blocks are `D$$cmp_2flexer$$lsAdvance` (685492 blocks, 27419680 bytes),
`D$$cmp_2femit$$cwWithBuf` (522554 blocks, 16721728 bytes),
`D$$cmp_2fbase$$listNew` (199556 blocks, 5960784 bytes), and
`D$$cmp_2fparser$$pp` (73818 blocks, 1181088 bytes); top 30 symbols cover
2246898 blocks (91.02%) and 73323424 bytes (82.51%). The structural family
mapping and complete tables are in `current/BUFFER_RELEASE_PROPOSAL.md`.

## talma_k18 target outcomes

T-C3 and T-C4 remain not met. T-C3 requires live at or below 1000 with malloc
greater than free, so a release must free at least 2467593 live blocks and
leave 1..1000 live blocks (total free at least 2467649). T-C4 free count at or
above 3600000 cannot hold because `free` count cannot exceed `malloc` count and
3600000 exceeds measured malloc 2468649. The target table and goal text in
`docs/PERFORMANCE_MILESTONE.md` stay unchanged; neither target is marked met;
the explicit human decision request is recorded. The ownership constraints and
at least four release candidate ladder entries show that no bounded candidate
meets T-C3 alone and that T-C4 is infeasible at the measured malloc count.

## talma_k18 probe, helper, and instrument evidence

`(measured)` The new helper `current/test/heap_attribution.py` builds the
current seed compiler in scratch, runs the self-compile under its libc
`malloc`/`free` interposer without Valgrind, verifies the live count and
requested-byte partitions, and prints a stable report; two consecutive runs are
byte-identical. The new checker `current/test/buffer_release_policy.py` emits
`BUFFER RELEASE POLICY OK`. Instrument limits: libc `malloc`/`free` and
requested bytes only, no calloc/realloc/mmap; return-address caller resolution
by ELFsymbol can merge inlined or tail-called sites and has no call stack or
DWARF; unknown or external sites go to `<unknown>`; peak RSS includes
loader/runtime with no phase attribution; Valgrind compiler-binary runs use
`--leak-check=no` with host-skip pin 21 errors from 5 contexts on the k14 probe
when host skip occurs and 30729 errors from 52 contexts on self-compile;
compiled probe is Valgrind clean; heaptrack is absent; single-host
single-session.

## talma_k18 fire-on-fault and gate evidence

K18a checks rotation, retained `tiers/talma_k17/` copy identity 59/59 and 59
pinned sha256 rows, pin counts h1 through k17 (k16 56, k17 59), exact 62-file
current list, seed check, compiler copy identity with `tiers/talma_k17/`, eight
stdlib hashes unchanged, compiler and workload `--check`, fixed point
unchanged, and fault arms for extra and missing current files, changed seed
byte, changed compiler module, mutated retained k17 pin, and changed current
file list. K18b checks the buffer-release proposal policy positive and
fire-on-fault arms for missing proposal, dropped attribution class, altered
baseline number, missing candidate, missing falsifier, false T-C3/T-C4 met
claim, changed target table, and missing decision request, plus before-failing
state showing retained `tiers/talma_k17/` has no proposal record and k17-style
F049/F070 rows lack the proposal pointer. K18c runs the helper, checks measured
totals and partition sums, preserves Valgrind host-skip pins and compiled-probe
clean checks with named skips when Valgrind is absent, and rejects mutated
attribution output for dropped class, wrong live count, wrong requested-byte
sum, and false T-C4 feasibility. K18d checks findings, docs, root, milestone,
progress, workload, license, instruction-cost, and buffer-release policies
positive with `rows=79`, `closure=3`, F049/F070 owner, reproducer pointer,
trigger, closure criterion, instrument limits, falsifier, and proposal pointer,
and fire-on-fault arms for wrong F049/F070 evidence, dropped row, stale
`talma_k17` current-tier phrase in `README.md` and `BENCHMARKS.md`, changed
frozen pin, changed license/frozen-tree hash, and root layout token; no timing
threshold and no CI timing assertion are asserted.

## talma_k18 remaining gaps and next step

T-C3 and T-C4 remain not met; the explicit human decision request asks whether
to revise T-C4 to a bound consistent with the measured malloc count and
authorize a release tier or release tiers, or record a different explicit
resolution. No compiler source, seed, ownership behavior, stdlib, workload
source, or target table change is included.

## talma_k18 non-claims

- No timing threshold is asserted and no CI timing assertion is added.
- No performance improvement claim is made beyond the measured conditions.
- No compiler source, seed, ownership-behavior, stdlib, or workload-source
  change is included.
- T-C3 and T-C4 are not marked met; the existing tradeoff is not accepted or
  waived; no phase-2 tool claim is made.

## talma_k19 target outcomes

`(measured)` The `talma_k19` tier is the target revision, carried debt, and multi-compile steady-state baseline tier. It rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, leaves `current/src/compiler.talma`, all 19 `current/lib/cmp/*.talma` modules, and `current/frozen.clif` byte-identical to `tiers/talma_k18/` (copy identity 20/20, seed delta 0; `clif_A != clif_B` unchanged), and adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py`, and `current/MULTI_COMPILE_BASELINE.md`.

`(measured)` Replacement `T-C3` is not met on the current non-releasing compiler. The multi-compile baseline over one warm-up cycle 0 plus N=6 measured cycles 1 through 6 on fixed input `current/test/k14_select_probe.talma` sha256 `c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2` recorded cycle 0 `malloc=27169 free=0 live=27169 requested_bytes=987664 live_requested_bytes=987664 peak_requested_bytes=987664 peak_rss_kib=35636` and cycle 6 `malloc=190183 free=0 live=190183 live_delta=163014 requested_bytes=6913648 live_requested_bytes=6913648 live_bytes_delta=5925984 peak_requested_bytes=6913648 peak_rss_kib=42804`; every measured cycle grew live blocks by 27169 and live requested bytes by 987664 relative to the previous cycle. Positive allocation held on every measured cycle (`malloc_delta=27169`, `requested_delta=987664`), `free <= malloc`, `live == malloc - free`, `requested_bytes == freed_requested_bytes + live_requested_bytes`, invalid-free and double-free counts were zero, all seven cycle outputs were byte-identical to the production compiler output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) and cycle 1, two independent driver runs were series-identical, and same-binary control peak RSS spread was 248 KiB. Valgrind `--leak-check=no` on the bounded two-cycle run reported `invalid_access=reported errors=63 contexts=5` (`63 errors from 5 contexts`) pre-existing compiler field-read invalid reads. The report prints `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread,valgrind_invalid_access_reported`; no target is marked met.

The active `T-C3` target wording is the exact replacement target recorded in `docs/PERFORMANCE_MILESTONE.md` and `current/MULTI_COMPILE_BASELINE.md`; `T-C4` is removed from the active target table while its recorded not-met history stays in `docs/PERFORMANCE_PROGRESS.md`. `F049` and `F070` are `carried` open debt for the long-lived cleanup objective with reproducer pointers to `current/test/multi_compile_driver.talma`, `current/test/multi_compile.py`, and `current/MULTI_COMPILE_BASELINE.md`, and keep their historical `k1` and `k18` closure text, `current/BUFFER_RELEASE_PROPOSAL.md` pointer, measured baseline numbers, instrument limits, falsifier, and decision request. Gate arms `K19a`, `K19b`, `K19c`, and `K19d` cover the increment; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; no timing threshold and no CI timing assertion are added.

## talma_k20 candidate 1 release outcomes

`(measured)` The `talma_k20` tier with gate arms `K20a`, `K20b`, `K20c`, and `K20d` rotates `talma_k19` into retained `tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; 73 previous retained tiers in the current map), keeps 71 files in `current/`, changes only `current/lib/cmp/base.talma` (sha256 `3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`) under the base-only source allowlist among `current/src/compiler.talma` and the 18 `current/lib/cmp/*.talma` modules, and adds `current/OWNERSHIP_RELEASE.md`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, and `current/test/k20_growth_policy.py` emitting `K20 GROWTH POLICY OK`. `current/frozen.clif` is 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; immediate-parent fixed point is `clif_A == clif_B == clif_C == current/frozen.clif`; inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1350580 bytes sha256 `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92` and `clif_B == clif_C == current/frozen.clif`.

`(measured)` The audit finds 24 `bufData`, 19 `listData`, and 19 `bufPushBytes` sites with 0 live-alias and 0 source-alias; the growth fixture moves parent k19 malloc=26 free=0 live=26 to child k20 malloc=26 free=12 live=14, and the fault compiler with the two free calls removed fails. Self-compile interposer moves from parent k19 `malloc=2468649 free=56 live=2468593 requested_bytes=88864584` to child k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600`; same-source release is 9180 blocks and 3949664 bytes, current-source release is 9183 blocks and 3950016 bytes inside the candidate 1 bound 7899328 bytes. Multi-compile cycles 0 and 6 move from live_delta=163014/live_bytes_delta=5925984 and free=0 to live_delta=162642/live_bytes_delta=5665440 and free=434 (43424 freed bytes per cycle), with output equality, zero invalid/double free, Valgrind `63 errors from 5 contexts` on the compiler and `errors=0 contexts=0` on the fixture. The report prints `OUTCOME T-C3=not met`; no target is marked met. `F049` and `F070` remain `carried` with k1 and k18 historical text preserved; `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced, no timing threshold is asserted, and no CI timing assertion is added.

## talma_k21 output and source-buffer release outcomes

The current tier is `talma_k21`, the output and source-buffer release tier. It rotates `talma_k20` into retained `tiers/talma_k20/` (71 files, copy identity 71/71, 71 pinned sha256 rows; 74 previous retained tiers in the repository), keeps 73 files in `current/`, changes exactly `current/src/compiler.talma` (sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), `current/lib/cmp/loader.talma` (sha256 `51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`) among the compiler source (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `src/compiler.talma`), the other 16 modules are byte-identical to `tiers/talma_k20/`), and adds `current/test/k21_release.py` and `current/test/k21_release_policy.py` (emitting `K21 RELEASE POLICY OK`) plus the k21 section of `current/OWNERSHIP_RELEASE.md`. `current/frozen.clif` is 1354548 bytes sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`; the immediate-parent fixed point from `tiers/talma_k20/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1353150 bytes sha256 `af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585` and `clif_B == clif_C == current/frozen.clif`. The output buffer state cell and final backing block are released by `mlFreeOutputBuffer` after the terminal write, the final source buffers and loader source list are released by `mlFreeSourceBuffers`, and `readAllGo` frees each abandoned growth buffer. Child-minus-all-removed self-compile release is 26 blocks and 3735856 bytes, with output 2 blocks and 2097176 bytes and source-side 24 blocks and 1638680 bytes; self-compile interposer totals move from parent k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600` to child k21 `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216 freed_requested_bytes=7688592 live_requested_bytes=81388624`. Fixed-input multi-compile releases 5 blocks and 98416 bytes per cycle, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), Valgrind `63 errors from 5 contexts`, and `OUTCOME T-C3=not met`. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k21 self-compile median 0.185792 s to 0.171022 s (`-7.95%`) and `self-compile free` 55 to 9276 (`+16765.45%`) under the single `self-compile free` exemption. `F049` and `F070` remain `carried` with k21 evidence while preserving historical k1, k18, k19, and k20 text and source keys; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` are retained; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; gate arms `K21a`, `K21b`, `K21c`, and `K21d` cover the increment; no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The `talma_k22` tier is the compiler invalid-read triage and guard-fix tier. It rotates `talma_k21` into retained `tiers/talma_k21/` (73 files, copy identity 73/73, 73 pinned sha256 rows; the map holds 75 retained tiers), keeps 76 files in `current/`, changes 3 changed modules `current/lib/cmp/borrow.talma` (`79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c`), `current/lib/cmp/rc.talma` (`7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d`), and `current/lib/cmp/reuse.talma` (`4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56`) among 19 compiler source files (18 `current/lib/cmp/*.talma` modules including `base.talma`), leaves 15 unchanged `lib/cmp/*.talma` modules and `current/src/compiler.talma`, `current/lib/cmp/base.talma`, and `current/lib/cmp/loader.talma` unchanged from `tiers/talma_k21/`, and adds `current/INVALID_READ_TRIAGE.md`, `current/test/k22_valgrind_triage.py`, and `current/test/k22_valgrind_policy.py` emitting `K22 INVALID READ POLICY OK`; the triage runner emits `K22 VALGRIND TRIAGE OK`. `current/frozen.clif` is 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`; the immediate-parent fixed point from `tiers/talma_k21/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. Before-failing parent k21 reports 30772 errors from 52 contexts on k21 source and 30811 errors from 52 contexts on k22 source, and 63 errors from 5 contexts on the fixed-input driver; child k22 reports `0 errors from 0 contexts` on both self-compile sources and the fixed-input driver, and the seven compiled probes are clean under `--leak-check=full`. The reverted-fix fault compiler reports 30811 errors from 52 contexts with `TVarNl` and `DataTypeNl` invalid reads and is rejected by the clean `0/0` pin. Output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21 text and source keys plus k22 reproducer pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, and no target is marked met.

The `talma_k23` tier is the live-heap classification and root-drop readiness tier. It rotates `talma_k22` into retained `tiers/talma_k22/` (76 files, copy identity 76/76, 76 pinned sha256 rows; the repository holds 76 retained tiers), keeps 78 files in `current/`, leaves 0 changed compiler-source files versus `tiers/talma_k22/` (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`), unchanged seed `current/frozen.clif` 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`, source sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), and adds `current/LIVE_HEAP_CLASSIFICATION.md` and `current/test/k23_heap_classification.py` emitting `K23 HEAP CLASSIFICATION OK` or `K23 HEAP CLASSIFICATION FAIL`. The immediate-parent fixed point from `tiers/talma_k22/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and the inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. Fresh heap attribution records `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384` with 69 size classes and 168 caller symbols, `unknown_blocks=0 unknown_bytes=0`, `t_c3_required_frees=2468148`, and `t_c4_infeasible=ok`; `current/LIVE_HEAP_CLASSIFICATION.md` classifies 377239 ADT blocks / 14857960 ADT bytes and 2091909 non-constructor blocks / 66658424 non-constructor bytes across 12 families and makes no source, seed, or release change. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21/k22 text plus k23 classification pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `OUTCOME T-C3=not met` remains, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K23a`, `K23b`, `K23c`, and `K23d` cover the increment.

The `talma_k24` tier is the `vt_tables` raw-record release and candidate 2 slice 2 deferral tier. It rotates `talma_k23` into retained `tiers/talma_k23/` (78 files, copy identity 78/78, 78 pinned sha256 rows; the repository holds 77 retained tiers), keeps 80 files in `current/`, changes 2 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)): `current/lib/cmp/types.talma` (sha256 `1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16`) and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`), leaves 17 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k23/`, and adds `current/test/k24_release.py` (emitting `K24 RELEASE OK`) and `current/test/k24_release_policy.py` (emitting `K24 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1358090 bytes sha256 `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`; immediate-parent fixed point from `tiers/talma_k23/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1356692 bytes sha256 `a817571dc7029dbf1020e0d3d21680c7f650cb6a0243a8cba1b56162ff91b7ee`. The `vt_tables` release reduces `D$$cmp_2ftypes$$vEntry` from 55 blocks / 3080 bytes to 0 blocks / 0 bytes; parent self-compile heap attribution is `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384`, child is `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864 freed_requested_bytes=7692632 live_requested_bytes=81596232`, and isolated release is 55 blocks / 3080 bytes with cross-pairs x1 2478444/9351/2469093 and x2 2480936/9299/2471637. Fault compilers for removed free, double free, and free before emit fail as expected; child Valgrind `--leak-check=no` reports `0 errors from 0 contexts`, the k14 probe parent pin retains `21 errors from 5 contexts`, and the k22 reverted-fix comparison retains `30811 errors from 52 contexts`. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) is explicitly deferred with rationale, owner long-lived compiler ownership, cleanup, and memory safety objective, trigger a bounded charter that introduces compiler-side transient-builder escape analysis or an explicit raw owner-handle contract, and remaining-debt note that non-escaping transient builders remain unreleased and candidate 2 is not closed; candidate 3 root-drop implementation has not started. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k24 self-compile median 0.189606 s to 0.172033 s (`-9.27%`), `self-compile free` 55 to 9354 (`+16907.27%`) under the single `self-compile free` exemption, and no non-free metric above 10%. Fixed-input output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) with `OUTCOME T-C3=not met`. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21/k22/k23/k24 text and deferral pointer, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure=3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K24a`, `K24b`, `K24c`, and `K24d` cover the increment.

The `talma_k25` tier is the borrow-signature table pass-lifetime release tier. It rotates `talma_k24` into retained `tiers/talma_k24/` (80 files, copy identity 80/80, 80 pinned sha256 rows; the repository holds 78 retained tiers), keeps 82 files in `current/`, changes 2 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)): `current/lib/cmp/borrow.talma` (sha256 `819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a`) adds the raw `free` extern, exports `freeBorrowSigs`, adds `freeBorrowSigs`/`freeBorrowSigsGo` that free each entry's nonzero mask pointer and then the entry tuple cell, and frees the `arr` sort pointer array inside `sortBorrowSigs` after `sigArrToList` returns, and `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) calls `freeBorrowSigs borrows` once in `captureRewriteDefns` after `crwDefns` returns `newDefns` and before returning the program; leaves 16 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma` byte-identical to `tiers/talma_k24/`, and adds `current/test/k25_release.py` (emitting `K25 RELEASE OK`) and `current/test/k25_release_policy.py` (emitting `K25 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359508 bytes sha256 `a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90`; immediate-parent fixed point from `tiers/talma_k24/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358110 bytes sha256 `23dcf2ed27a6fbc4694690b6b6fe2f4a605cdd8284df1366add0dfc6c5befd85`. The release reduces `borrow_reuse_tables` to 0 blocks / 0 bytes: parent k24 self-compile heap totals are `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864 freed_requested_bytes=7692632 live_requested_bytes=81596232` with rows `borrowSigEntry` 1221/39072, `buildBorrowSigsZero` 1131/30184, and `sortBorrowSigs` 1/9768; child k25 self-compile heap totals are `malloc=2484236 free=11714 live=2472522 requested_bytes=89395592 freed_requested_bytes=7771896 live_requested_bytes=81623696` with all three caller rows 0 blocks / 0 bytes; isolated parent-source release is 2353/79024 and current-source release is 2357/79136. Cross-pairs are x1 `malloc=2480936 free=11707 live=2469229 requested_bytes=89288864 freed_requested_bytes=7771656 live_requested_bytes=81517208` with zero borrow rows and x2 `malloc=2484236 free=9357 live=2474879 requested_bytes=89395592 freed_requested_bytes=7692760 live_requested_bytes=81702832` with rows `borrowSigEntry` 1223/39136, `buildBorrowSigsZero` 1133/30216, and `sortBorrowSigs` 1/9784. The isolated good-versus-fault moved-release delta is 2356/69352 (entry tuples and masks) and the removed sort-array free delta is 1/9784, summing to 2357/79136. Fixed-input multi-compile releases 48 blocks / 1432 bytes per cycle (29 entries / 928 bytes, 18 masks / 272 bytes, 1 sort array / 232 bytes; 21 source probe definitions plus 8 injected prelude definitions); the removed-release fault delta is 47 / 1200 and the removed-sort-array fault delta is 1 / 232. Fault compilers for removed release, removed sort-array free, double free, and free before last read fail as expected; the free-before-read Valgrind pin is 281822 errors from 100 contexts. Child k25 self-compile and child fixed-input Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs inside `captureRewriteDefns` before the existing `talma_mc_cycle` mark so the pre-cleanup snapshot observes it, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k25 self-compile median 0.196529 s to 0.179630 s (`-8.60%`), `self-compile free` 55 to 11714 (`+21198.18%`) under the single `self-compile free` exemption, and no non-free metric above 10%. The open `raw_buf_list` debt remains: the two `listNew` list backings contain stale element pointers after the entry tuples are freed, no code reads them, owner is the `raw_buf_list` process-lifetime owner contract, and trigger is a later raw-buffer/list owner tier. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note recorded in `current/OWNERSHIP_RELEASE.md`; candidate 2 is not closed and candidate 3 root-drop implementation has not started. Fixed-input output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) with `OUTCOME T-C3=not met`; `F049` and `F070` remain `carried` with historical k1 and k18 through k25 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K25a`, `K25b`, `K25c`, and `K25d` cover the increment.


The `talma_k26` tier is the borrow-signature list backing and state release tier. It rotates `talma_k25` into retained `tiers/talma_k25/` (82 files, copy identity 82/82, 82 pinned sha256 rows; the repository holds 79 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `borrow.talma`, and `current/src/compiler.talma`): `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`) frees the original borrow-signature list backing block and state cell in `sortBorrowSigs` after `sigArrToList` returns and the returned list backing block and state cell in `freeBorrowSigs` after the entry and mask walk; `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k25/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k26_release.py` (emitting `K26 RELEASE OK`) and `current/test/k26_release_policy.py` (emitting `K26 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359822 bytes sha256 `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`; immediate-parent fixed point from `tiers/talma_k25/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358424 bytes sha256 `fbfbd1d699c7b954f92f3dce0718dafdfc300201eb0f5a878568e689238db861`. Parent k25 self-compile heap totals are `malloc=2484236 free=11714 live=2472522 requested_bytes=89395592 freed_requested_bytes=7771896 live_requested_bytes=81623696` with rows `listNew` 193455/5749512 and `listGrow` 7365/2074176; child k26 self-compile heap totals are `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544 freed_requested_bytes=7798112 live_requested_bytes=81628432` with rows `listNew` 193544/5742432 and `listGrow` 7364/2057792. Cross-pairs are x1 `malloc=2484236 free=11718 live=2472518 requested_bytes=89395592 freed_requested_bytes=7798112 live_requested_bytes=81597480` with rows 193452/5739680 and 7364/2057792 and x2 `malloc=2485215 free=11714 live=2473501 requested_bytes=89426544 freed_requested_bytes=7771896 live_requested_bytes=81654648` with rows 193547/5752264 and 7365/2074176. The isolated parent-source release and current-source release are both 4/26216; the three isolated good-versus-fault deltas are 4/26216 removed all, 2/16408 removed original, and 2/9808 removed returned; the two borrow-signature list backings and state cells no longer carry stale element pointers, and all three borrow caller rows remain at 0 blocks / 0 bytes. Fixed-input multi-compile releases 4 blocks / 536 bytes per cycle (listGrow 1/256, listNew 3/280 for 29 entries) with fault deltas 4/536 removed all, 2/280 removed original, and 2/256 removed returned, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`, and `OUTCOME T-C3=not met`. Fault compilers for removed all list frees, removed original free, removed returned free, double free, and free before last read fail as expected; the free-before-read Valgrind pin is 2446 errors from 3 contexts, the double-free fault reports 1/1, child k26 self-compile and child fixed-input Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs inside `captureRewriteDefns` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The remaining `raw_buf_list` debt stays open with owner the `raw_buf_list` process-lifetime owner contract and trigger a later raw-buffer/list owner tier. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k26 self-compile median 0.193663 s to 0.177332 s (`-8.43%`), peak RSS 118652 KiB to 113676 KiB, malloc 2496024 to 2485215, `self-compile free` 55 to 11718 (`+21205.45%`) under the single `self-compile free` exemption, live 2495969 to 2473497, and requested bytes 89471344 to 89426544, with no non-free metric above 10%; no compiler pass or translation rule changed. `F049` and `F070` remain `carried` with historical k1 and k18 through k26 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K26a`, `K26b`, `K26c`, and `K26d` cover the increment.

The `talma_k27` tier is the `readAll` result-tuple release tier. It rotates `talma_k26` into retained `tiers/talma_k26/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 80 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7`) frees the caller-owned raw 2-tuple result cell returned by `readAll` at `mlTryReadZ` and the stdin branch of `mlLoadProgram` after copying its scalar fields, and documents the caller-owns-return contract at both sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k26/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k27_release.py` (emitting `K27 RELEASE OK`) and `current/test/k27_release_policy.py` (emitting `K27 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359982 bytes sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`; immediate-parent fixed point from `tiers/talma_k26/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358584 bytes sha256 `f64b5b742e90f93144fa2711b21f0d31ab41414d42b0ff7fecbbfa30704bab5e`. Parent k26 self-compile heap totals are `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544 freed_requested_bytes=7798112 live_requested_bytes=81628432` with row `readAllGo` 19/304; child k27 self-compile heap totals are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584 freed_requested_bytes=7798448 live_requested_bytes=81672136` with `readAllGo` row 0/0. Cross-pairs are x1 `malloc=2485215 free=11737 live=2473478 requested_bytes=89426544 freed_requested_bytes=7798416 live_requested_bytes=81628128` with row 0/0 and x2 `malloc=2486446 free=11719 live=2474727 requested_bytes=89470584 freed_requested_bytes=7798144 live_requested_bytes=81672440` with row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304), and the isolated good-versus-fault deltas are 19/304 removed all, 19/304 removed file, and 0/0 removed stdin; the k26 `source_output_released` row `D$$cmp_2fbase$$readAllGo` 19/304 moves to 0 blocks / 0 bytes and family `source_output_released` moves to 0 blocks / 0 bytes. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault deltas 1/16 removed all, 1/16 removed file, and 0/0 removed stdin, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`. The stdin arm uses the good child compiler with `current/test/k14_select_probe.talma` on stdin and records stdin output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) with good-versus-fault output equality; the stdin `readAllGo` row is 0/0 for good, 1/16 for removed stdin, 1/16 for removed all, and 0/0 for removed file, with good-minus-fault delta 1/16 for removed stdin. Fault compilers for removed all frees, removed file-site free, removed stdin-site free, double free, and free before last read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/4, child k27 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the file-site release is exercised by the fixed input and the stdin site is covered by a separate stdin arm; no post-cleanup snapshot is added and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The benchmark host-row follow-up is fixed in k27: `benchmarks/compiler/run.sh` measures `/proc/loadavg` and `/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq` with `/proc/cpuinfo` `cpu MHz` fallback and emits both rows in the run that writes the record, with no manual post-edit; `current/COMPILER_BENCHMARK.md` was regenerated by the runner and the four host-row fault arms are covered by K27d; no finding row change is made. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k27 self-compile median 0.189790 s to 0.171655 s (`-9.56%`), peak RSS 119764 KiB to 114972 KiB, malloc 2497257 to 2486446, `self-compile free` 55 to 11738 (`+21241.82%`) under the single `self-compile free` exemption, live 2497202 to 2474708, and requested bytes 89515384 to 89470584, with no non-free metric above 10%; no compiler pass or translation rule changed. Remaining open debt: `transmutes` list and `ctNameCell` tuples, `loader_records` including `mlTryReadZ` 3-tuples and loader module/context records, the rest of `raw_buf_list`, the `vt` list, `raw_tuple_scratch`, `other_raw`, residual source buffer and other tuples, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. `F049` and `F070` remain `carried` with historical k1 and k18 through k27 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K27a`, `K27b`, `K27c`, and `K27d` cover the increment.

The `talma_k28` tier is the `mlTryReadZ` result-tuple release tier. It rotates `talma_k27` into retained `tiers/talma_k27/` (86 files, copy identity 86/86, 86 pinned sha256 rows; the repository holds 81 retained tiers), keeps 88 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`) frees the caller-owned raw 3-tuple `(found, len, src)` returned by `mlTryReadZ` at both consumer paths, freeing failed candidate tuples in `mlSearchRoots` before recursing and the successful or final tuple in `mlLoadModule` after copying `len` and `src` and before later use, with comments documenting the caller-owns-return contract at the definition and both consumer sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k27/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k28_release.py` (emitting `K28 RELEASE OK`) and `current/test/k28_release_policy.py` (emitting `K28 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1360245 bytes sha256 `fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`; immediate-parent fixed point from `tiers/talma_k27/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358847 bytes sha256 `b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5`. Parent k27 self-compile heap totals are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584 freed_requested_bytes=7798448 live_requested_bytes=81672136` with row `mlTryReadZ` 37/888 and `mlLoadProgram` 1/32; child k28 self-compile heap totals are `malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216` with `mlTryReadZ` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2486446 free=11775 live=2474671 requested_bytes=89470584 freed_requested_bytes=7799336 live_requested_bytes=81671248` with row 0/0 and x2 `malloc=2488148 free=11740 live=2476408 requested_bytes=89532712 freed_requested_bytes=7798608 live_requested_bytes=81734104` with row 37/888. The isolated parent-source release and current-source release are both 37 blocks / 888 bytes (compact 37/888); isolated good-versus-fault deltas are 37/888 removed all, 19/456 removed success-path, and 18/432 removed failed-path; the k27 `loader_records` row `D$$cmp_2floader$$mlTryReadZ` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuple remains 1/32 open debt. Fixed-input multi-compile releases 1 block / 24 bytes per cycle (compact 1/24) with fault deltas 1/24 removed all, 1/24 removed success-path, and 0/0 removed failed-path, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`. The stdin control uses the good child compiler with `current/test/k14_select_probe.talma` on stdin and records stdin output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) with good-versus-fault output equality; stdin `mlTryReadZ` rows are 0/0 good and 0/0 for all faults with delta 0/0, `readAllGo` is 0/0, and stdin is a control only because the stdin path does not call `mlTryReadZ`. Fault compilers for removed all frees, removed success-path free, removed failed-path free, double free, and free before last read fail as expected; double-free Valgrind pin is 19/2, free-before-read Valgrind pin is 38/6, child k28 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, k14 probe parent pin retains 21 errors from 5 contexts, and k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in the loader before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k28 self-compile median 0.188849 s to 0.172731 s (`-8.53%`), peak RSS 118652 KiB to 114784 KiB, malloc 2498963 to 2488148, `self-compile free` 55 to 11777 (`+21312.73%`) under the single `self-compile free` exemption, live 2498908 to 2476371, and requested bytes 89577512 to 89532712, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. Remaining open debt: `transmutes` list and `ctNameCell` tuples, `mlLoadProgram` 4-tuples, `mlAlloc` records, `mlPair` tuples, `mlLoadModule` return records, other loader records, the rest of `raw_buf_list`, the `vt` list, `raw_tuple_scratch`, `other_raw`, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. `F049` and `F070` remain `carried` with historical k1 and k18 through k28 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K28a`, `K28b`, `K28c`, and `K28d` cover the increment. `OUTCOME T-C3=not met`.

The `talma_k29` tier is the gate-cost reduction tier. It rotates `talma_k28` into retained `tiers/talma_k28/` (88 files, copy identity 88/88, 88 pinned sha256 rows; the repository holds 82 retained tiers), keeps 90 files in `current/`, and leaves 0 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`), `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k28/`, `current/frozen.clif` is unchanged seed 1360245 bytes sha256 `fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`, immediate-parent fixed point from `tiers/talma_k28/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358847 bytes sha256 `b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5`. The tier adds `current/GATE_COST.md` (timing record only, with instrument and conditions) and `current/test/k29_gate_cost_policy.py` (emitting `GATE COST POLICY OK`), and adds gate arms `K29a`, `K29b`, `K29c`, and `K29d`. The gate-cost mechanisms are `warm assembler target reuse` for O5b with scratch manifest provenance, a `bounded parallel release-runner group` for K24c, K25c, and K26c with deterministic output replay and child failure propagation, a `validated heap and multi-compile cache` with input-hash keys and sidecar report digest validation, and `immutable-report Valgrind pin reuse` verified by immutable tier and input hashes. In this tier no compiler pass or translation rule changed, `current/COMPILER_BENCHMARK.md` is unchanged, no new benchmark record or fixed input is added, no timing threshold is asserted, and no CI timing assertion is added. `F049` and `F070` remain `carried` with a k29 no-release statement, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, candidate 2 slice 2 stays deferred, and candidate 3 root-drop implementation has not started. `OUTCOME T-C3=not met`.

The `talma_k30` tier is the `mlLoadModule` label-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k29` into retained `tiers/talma_k29/` (90 files, copy identity 90/90, 90 pinned sha256 rows; the repository holds 83 retained tiers), keeps 92 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d`) frees the caller-frame raw 2-tuple `lab` in `mlLoadModule` once after copying `labelP` and `labelL` and before `mlDiagSet` and later uses, with the caller-owned module record and frame-owned label tuple contract documented at the definition and release point; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k29/`, and the tier adds `current/test/k30_release.py` (emitting `K30 RELEASE OK`) and `current/test/k30_release_policy.py` (emitting `K30 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360269 bytes sha256 `0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75`; immediate-parent fixed point from `tiers/talma_k29/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358871 bytes sha256 `f414c481c329734b1212c1f164736141a07094ccb5de94064d1a0a03ac8b0628`. Parent k29 self-compile heap totals are `malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216` with row `mlLoadModule` 19/304 and `mlLoadProgram` 1/32; child k30 self-compile heap totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with `mlLoadModule` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2488148 free=11796 live=2476352 requested_bytes=89532712 freed_requested_bytes=7799800 live_requested_bytes=81732912` with `mlLoadModule` row 0/0 and x2 `malloc=2489044 free=11777 live=2477267 requested_bytes=89567160 freed_requested_bytes=7799496 live_requested_bytes=81767664` with `mlLoadModule` row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304); isolated good-versus-fault deltas are 19/304 removed all, 1/16 removed direct-root only (1 block / 16 bytes), and 18/288 removed searched/import only (18 blocks / 288 bytes); the k29 `loader_records` row `D$$cmp_2floader$$mlLoadModule` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuples remain 1/32 and `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, other loader records, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault deltas 1/16 removed all, 1/16 removed direct-root, and 0/0 removed searched/import, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, `mlLoadModule` rows 0/0 for good and all faults, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call `mlLoadModule`. Fault compilers for removed all frees, removed direct-root free only, removed searched/import free only, double free, and free before read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/6, child k30 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k30 self-compile median 0.188042 s to 0.170889 s (`-9.12%`), peak RSS 118652 KiB to 114720 KiB, malloc 2499860 to 2489044, `self-compile free` 55 to 11796 (`+21347.27%`) under the single `self-compile free` exemption, live 2499805 to 2477248, and requested bytes 89611960 to 89567160, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k30 gate-cost reduction adds a `bounded parallel doc-policy group` for K8d through K10d and K11d through K14d with deterministic output replay, child failure propagation, and fault counts carried through files, plus a `concurrency-safe policy cache`; the inherited k29 mechanisms remain intact (`warm assembler target reuse`, bounded K21c-K23c and K24c-K26c groups, validated heap and multi-compile cache, and immutable-report Valgrind pin reuse), and `current/GATE_COST.md` records the k30 timing arithmetic without a timing threshold. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k30 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K30a`, `K30b`, `K30c`, and `K30d` cover the increment. `OUTCOME T-C3=not met`.

The `talma_k31` tier is the `mlEncodeId` result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k30` into retained `tiers/talma_k30/` (92 files, copy identity 92/92, 92 pinned sha256 rows; the repository holds 84 retained tiers), keeps 94 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `a036436732513d8837cf94bd3b76a8d60c825c505925991ebf66f12efa0b8835`) frees the caller-owned raw 2-tuple `enc` returned by `mlEncodeId` at its single call site in `mlLoadModule`, after copying `encP` and `encL` and before `mlModNew` and later uses, with the caller-owns-return contract documented at the definition and call site; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k30/`, and the tier adds `current/test/k31_release.py` (emitting `K31 RELEASE OK`) and `current/test/k31_release_policy.py` (emitting `K31 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360293 bytes sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`; immediate-parent fixed point from `tiers/talma_k30/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358895 bytes sha256 `e22caa171cd708c1643c7117445a5e94f73ded8fabc42738b29d523c00781bfd`. Parent k30 self-compile heap totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with row `mlEncodeId` 19/304 and `mlLoadProgram` 1/32; child k31 self-compile heap totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with `mlEncodeId` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2489044 free=11815 live=2477229 requested_bytes=89567160 freed_requested_bytes=7800104 live_requested_bytes=81767056` with `mlEncodeId` row 0/0 and x2 `malloc=2489876 free=11796 live=2478080 requested_bytes=89598240 freed_requested_bytes=7799800 live_requested_bytes=81798440` with `mlEncodeId` row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304); isolated good-versus-fault delta is 19/304 removed all (19 blocks / 304 bytes); the k30 `loader_records` row `D$$cmp_2floader$$mlEncodeId` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuples remain 1/32 and `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, `mlFinishRoot`, `mlCollectDefnEntry`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault delta 1/16 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, `mlEncodeId` rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call `mlLoadModule` or `mlEncodeId`. Fault compilers for removed all frees, double free, and free before read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/6, child k31 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k31 self-compile median 0.189392 s to 0.174710 s (`-7.75%`), peak RSS 118652 KiB to 114872 KiB, malloc 2500693 to 2489876, `self-compile free` 55 to 11815 (`+21381.82%`) under the single `self-compile free` exemption, live 2500638 to 2478061, and requested bytes 89643040 to 89598240, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k31 gate-cost reduction adds a bounded parallel release-runner group for K27c, K28c, K30c, and K31c after the K24c-K26c group using immutable K26 report pins and file-propagated fault counts, while the inherited k29 and k30 mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k31 timing arithmetic without a timing threshold. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k31 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K31a`, `K31b`, `K31c`, and `K31d` cover the increment. `OUTCOME T-C3=not met`.

The `talma_k32` tier is the loader mangle result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k31` into retained `tiers/talma_k31/` (94 files, copy identity 94/94, 94 pinned sha256 rows; the repository holds 85 retained tiers), keeps 96 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071`) frees the caller-owned raw 2-tuple returned by `mlMangleName` at its four loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, and `mlCollectDataVariants`, and frees the root-main raw 2-tuple at the same `mlCollectDefnEntry` binding, with caller-owns-return contract comments at `mlMangleName` and all four sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k31/`, and the tier adds `current/test/k32_release.py` (emitting `K32 RELEASE OK`) and `current/test/k32_release_policy.py` (emitting `K32 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360608 bytes sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`; immediate-parent fixed point from `tiers/talma_k31/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359210 bytes sha256 `4940d74729b3531e593a3c17209b9a6b3ee9cf110d0560a150bd8e5c1e22e5c5`. Parent k31 self-compile heap totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with rows `mlMangleName` 1402/22432, `mlCollectDefnEntry` 1/16, and `mlLoadProgram` 1/32; child k32 totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with `mlMangleName` row 0/0, `mlCollectDefnEntry` row 0/0, and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2489876 free=13218 live=2476658 requested_bytes=89598240 freed_requested_bytes=7822552 live_requested_bytes=81775688` with rows 0/0, and x2 is `malloc=2491833 free=11816 live=2480017 requested_bytes=89667112 freed_requested_bytes=7800136 live_requested_bytes=81866976` with rows 1402/22432 and 1/16. The isolated good-versus-fault delta on the same current source is 1403 blocks / 22448 bytes (compact 1403/22448) for removed all, with per-site split removed_defn 973/15568 (mlMangleName 972/15552 plus mlCollectDefnEntry 1/16), removed_bytes 364/5824, removed_data_type 11/176, and removed_variant 55/880; no other caller row changes and each fault emits current CLIF equal to the good child. The k31 `loader_records` rows `D$$cmp_2floader$$mlMangleName` 1402/22432 and `D$$cmp_2floader$$mlCollectDefnEntry` 1/16 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32 and `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 22 blocks / 352 bytes per cycle (compact 22/352) with fault delta 22/352 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good mangle rows 0/0, isolated fault deltas removed_all 36/576, removed_defn 31/496, removed_bytes 1/16, removed_data_type 2/32, and removed_variant 2/32, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, `mlMangleName` and `mlCollectDefnEntry` rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the mangle functions. Fault compilers for removed all frees, removed_defn, removed_bytes, removed_data_type, removed_variant, double free, and free before read fail as expected; the double-free Valgrind pin is 364/1, the free-before-read Valgrind pin is 728/2, child k32 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlCollectLocalMappings` during `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 data-bearing arm. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k32 self-compile median 0.188742 s to 0.171405 s (`-9.19%`), peak RSS 119404 KiB to 114916 KiB, malloc 2502654 to 2491833, `self-compile free` 55 to 13219 (`+23934.55%`) under the single `self-compile free` exemption, live 2502599 to 2478614, and requested bytes 89711912 to 89667112, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k32 gate-cost section adds K32c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, and K31c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k32 timing arithmetic without a timing threshold. Gate arms `K32a`, `K32b`, `K32c`, and `K32d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k32 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k33` tier is the loader name-extractor result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k32` into retained `tiers/talma_k32/` (96 files, copy identity 96/96, 96 pinned sha256 rows; the repository holds 86 retained tiers), keeps 98 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171`) frees the caller-owned raw result tuples returned by `mlDefnName` (4-tuple), `mlBytesName` (4-tuple), and `mlDataTypeName` (5-tuple) at their six loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, `mlRewriteDefnForm`, `mlRewriteDataForm`, and `mlRewriteBytesForm`, with caller-owns-return contract comments at all three definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k32/`, and the tier adds `current/test/k33_release.py` (emitting `K33 RELEASE OK`) and `current/test/k33_release_policy.py` (emitting `K33 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360923 bytes sha256 `dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1`; immediate-parent fixed point from `tiers/talma_k32/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359525 bytes sha256 `869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3`. Parent k32 self-compile heap totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880, and `mlLoadProgram` 1/32; child k33 totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2491833 free=15915 live=2475918 requested_bytes=89667112 freed_requested_bytes=7909032 live_requested_bytes=81758080` with rows 0/0, and x2 is `malloc=2495803 free=13217 live=2482586 requested_bytes=89810064 freed_requested_bytes=7822520 live_requested_bytes=81987544` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880. The isolated good-versus-fault delta on the same current source is 2696 blocks / 86448 bytes (compact 2696/86448) for removed all, with per-site splits 973/31136 each for `removed_defn_collect` and `removed_defn_rewrite`, 364/11648 each for `removed_bytes_collect` and `removed_bytes_rewrite`, and 11/440 each for `removed_data_collect` and `removed_data_rewrite`; no other caller row changes and each fault emits current CLIF equal to the good child. The k32 `loader_records` rows `D$$cmp_2floader$$mlDefnName` 1946/62272, `D$$cmp_2floader$$mlBytesName` 728/23296, and `D$$cmp_2floader$$mlDataTypeName` 22/880 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 44 blocks / 1408 bytes per cycle (compact 44/1408) with fault delta 44/1408 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 68/2208, removed_defn_collect 31/992, removed_defn_rewrite 31/992, removed_bytes_collect 1/32, removed_bytes_rewrite 1/32, removed_data_collect 2/80, and removed_data_rewrite 2/80, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the name extractors. Fault compilers for removed all frees, the six per-site removals, double free, and free before read fail as expected; the double-free Valgrind pin is 364/1, the free-before-read Valgrind pin is 1456/4, child k33 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the extractor sites for a single file compile, the release occurs in `mlLoadProgram` during `mlCollectLocalMappings` or `mlRewriteAllModules` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k33 self-compile median 0.194420 s to 0.175729 s (`-9.61%`), peak RSS 119164 KiB to 114952 KiB, malloc 2506630 to 2495803, `self-compile free` 55 to 15913 (`+28832.73%`) under the single `self-compile free` exemption, live 2506575 to 2479890, and requested bytes 89854864 to 89810064, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k33 gate-cost section adds K33c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, K31c, and K32c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k33 timing arithmetic without a timing threshold. Gate arms `K33a`, `K33b`, `K33c`, and `K33d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k33 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k34` tier is the loader rewrite-parameter result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k33` into retained `tiers/talma_k33/` (98 files, copy identity 98/98, 98 pinned sha256 rows; the repository holds 87 retained tiers), keeps 100 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c`) frees the caller-owned raw 2-tuple result cells returned by `mlRewriteParamsGo` and `mlRewriteParams` at their five consumer sites, with caller-owns-return contract comments at both definitions and all five sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k33/`, and the tier adds `current/test/k34_release.py` (emitting `K34 RELEASE OK`) and `current/test/k34_release_policy.py` (emitting `K34 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`; immediate-parent fixed point from `tiers/talma_k33/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259`. Parent k33 self-compile heap totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows `mlRewriteParamsGo` 997/15952, `mlRewriteParams` 997/15952, and `mlLoadProgram` 1/32; child k34 totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with both rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2495803 free=17907 live=2477896 requested_bytes=89810064 freed_requested_bytes=7940872 live_requested_bytes=81869192` with rows 0/0 and 1/32, and x2 is `malloc=2499060 free=15913 live=2483147 requested_bytes=89927824 freed_requested_bytes=7908968 live_requested_bytes=82018856` with rows 997/15952 and 1/32. The isolated good-versus-fault delta on the same current source is 1994 blocks / 31904 bytes (compact 1994/31904) for removed all, with per-site splits removed_go 997/15952, removed_wrapper_fnrec 1/16, removed_wrapper_defn 973/15568, removed_wrapper_extern 23/368, and removed_wrapper_fn 0/0 on self-compile, exercised by the k11 inline probe at 1/16; no other caller row changes and each fault emits current CLIF equal to the good child. The k33 `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 48 blocks / 768 bytes per cycle (compact 48/768) with per-site fault deltas removed_all 48/768, removed_go 24/384, removed_wrapper_fn 0/0, removed_wrapper_fnrec 0/0, removed_wrapper_defn 21/336, and removed_wrapper_extern 3/48, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 78/1248, removed_go 39/624, removed_wrapper_defn 31/496, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 106/1696, removed_go 53/848, removed_wrapper_fn 1/16, removed_wrapper_defn 44/704, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k11 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the rewrite passes. Fault compilers for removed_all, removed_go, removed_wrapper_fn, removed_wrapper_fnrec, removed_wrapper_defn, removed_wrapper_extern, double_free, and before_read fail or are covered as expected; the double-free Valgrind pin is 973/1, the free-before-read Valgrind pin is 1946/2, child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms, no single-file fixture with fn-rec exists, the mlRewriteFnRec wrapper site is covered by self-compile only and its per-site delta is 0/0 on k14, k9, and k11, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms. The k34 gate-cost section adds `bounded parallel policy group` groups for K24b-K34b and K24d-K28d and K29d-K33d plus K34c in the `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k34 timing arithmetic. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k35` tier is the `loader_records` helper result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k34` into retained `tiers/talma_k34/` (100 files, copy identity 100/100, 100 pinned sha256 rows; the repository holds 88 retained tiers), keeps 102 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`) releases the fresh raw result tuples returned by `mlFinishRoot`, `mlExtractUsePath`, `mlExternNameOf`, and the per-iteration `mlBuildExportMap` pair at their six consumer sites with `caller-owns-return` contract comments at all four definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k34/`, and the tier adds `current/test/k35_release.py` (emitting `K35 RELEASE OK`) and `current/test/k35_release_policy.py` (emitting `K35 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; immediate-parent fixed point from `tiers/talma_k34/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1360300 bytes sha256 `3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc`. Parent k34 self-compile heap totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with rows `mlBuildExportMap` 454/7264, `mlExtractUsePath` 81/1296, `mlExternNameOf` 69/1104, `mlFinishRoot` 1/40, `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, and `mlLoadProgram` 1/32; child k35 totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` with all four helper rows 0/0 and stored `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2499060 free=18512 live=2480548 requested_bytes=89927824 freed_requested_bytes=7950576 live_requested_bytes=81977248` with rows 0/0, and x2 is `malloc=2503394 free=17907 live=2485487 requested_bytes=90085344 freed_requested_bytes=7940936 live_requested_bytes=82144408` with rows 454/7264, 81/1296, 69/1104, 1/40. The isolated good-versus-fault delta on the same current source is 605 blocks / 9704 bytes (compact 605/9704) for removed all, with per-site splits removed_build_export 454/7264, removed_extract_use 81/1296, removed_extern_collect 23/368, removed_extern_rewrite 23/368, removed_extern_merge 23/368, and removed_finish_root 1/40; the three extern-name site deltas sum to 69/1104 and the six site deltas sum to 605/9704; no other caller row changes and each fault emits current CLIF equal to the good child. The k34 `loader_records` rows `D$$cmp_2floader$$mlBuildExportMap`, `D$$cmp_2floader$$mlExtractUsePath`, `D$$cmp_2floader$$mlExternNameOf`, and `D$$cmp_2floader$$mlFinishRoot` move to 0 blocks / 0 bytes; `mlCollectExternName` 23/368 and `mlMergeExternForm` 9/216 stored tuples, `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, other `loader_records`, the rest of `raw_buf_list` with `stale element pointers`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 10 blocks / 184 bytes per cycle (compact 10/184) with per-site fault deltas removed_all 10/184, removed_build_export 0/0, removed_extract_use 0/0, removed_extern_collect 3/48, removed_extern_rewrite 3/48, removed_extern_merge 3/48, and removed_finish_root 1/40, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; the inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; k9 and k11 are single-compile file arms. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32. Fault compilers for removed_all, removed_build_export, removed_extract_use, removed_extern_collect, removed_extern_rewrite, removed_extern_merge, removed_finish_root, double_free, and before_read fail as expected; the double-free Valgrind pin is 23/1, the free-before-read Valgrind pin is 46/2, child k35 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k14 does not exercise `mlBuildExportMap` or `mlExtractUsePath`, k9 and k11 are single-compile file arms, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms; the release occurs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and post-cleanup residual status is not measured by this rung. The k35 gate-cost section extends the `bounded parallel policy group` and `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k35 timing arithmetic. Gate arms `K35a`, `K35b`, `K35c`, and `K35d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k35 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k36` tier is the gate architecture tier. It rotates `talma_k35` into retained `tiers/talma_k35/` as an exact copy with copy identity 102/102 and 102 pinned sha256 rows, leaving 89 retained tiers in `tiers/`, and keeps 82 files in `current/`. It changes 0 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma`), and keeps `current/frozen.clif` at 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; `current/src/compiler.talma` sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`, `current/lib/cmp/base.talma` sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`, `current/lib/cmp/borrow.talma` sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`, `current/lib/cmp/rc.talma` sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`, and `current/lib/cmp/loader.talma` sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f` stay byte-identical to `tiers/talma_k35/`, so no compiler source or seed changed and no compiler pass or translation rule changed. The tier adds `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`; the active gate runs the current behavioral regression suite, the frozen-history manifest audit `current/frozen_history_audit.py` with fixed-record evidence, the consolidated live policy suite, mechanism self-test `B-GATE-MECH`, and current-tier certification arm `K36a`; retired historical per-tier K1a-K35d arms leave the active path with one-to-one replacements recorded in `current/GATE_ARCHITECTURE.md`, and there is no ownership release rung. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, `OUTCOME T-C3=not met`, and no timing threshold and no CI timing assertion are added.

The `talma_k37` tier is the stored loader record tuple cell release tier. It rotates `talma_k36` into retained `tiers/talma_k36/` (82 files, copy identity 82/82, 82 pinned sha256 rows; the repository holds 90 retained tiers), keeps 83 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 unchanged compiler source files and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`) adds `mlFreeStoredCellsGo`, `mlFreeStoredCells`, `mlFreeModuleStoredCellsGo`, and `mlReleaseStoredRecords` and calls `mlReleaseStoredRecords ctx` at the end of `mlLoadProgram` after the `tp`, `tl`, and `srcs` captures; the parent `tiers/talma_k36/lib/cmp/loader.talma` sha256 is `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`. `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k36/`; the tier adds `current/test/loader_stored_records_release.py` (emitting `K37 RELEASE OK`), the capability-named runner carried by `B-STORED-RECORDS`, and gate certification `K37a`, with no per-tier release policy copy. `current/frozen.clif` is 1364180 bytes sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`; the immediate-parent fixed point from `tiers/talma_k36/frozen.clif` (1361698 bytes, sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`) holds `clif_A == clif_B == clif_C == current/frozen.clif`. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. The stored export-name 4-tuple cells (`mlCollectExportNamesGo`) at `mod + 48`, extern-name 2-tuple cells (`mlCollectExternName`) at `mod + 80`, and external-table 3-tuple cells (`mlMergeExternForm`) at `ctx + 56` move from parent rows `454/14528`, `23/368`, and `9/216` (454 blocks / 14,528 bytes, 23 blocks / 368 bytes, 9 blocks / 216 bytes; 486 blocks / 15,112 bytes, compact 486/15112) to 0/0 with isolated same-input good-versus-fault delta 486/15112 and per-site deltas 454/14528, 23/368, and 9/216; parent self-compile totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` and child totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984`. Fixed-input `current/test/k14_select_probe.talma` releases 6 blocks / 120 bytes per cycle (compact 6/120; `mlCollectExternName` 3/48 and `mlMergeExternForm` 3/72; it exercises no export-name forms), the data-bearing k9 arm is 32/840, the inline k11 arm is 31/816, and the stdin control is 0/0; output equality is `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) for k14, `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) for stdin, `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) for k9, and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) for k11, with zero invalid free and zero double free, `series_identical=yes`, and `fault_per_cycle_malloc_equality=yes`. Fault compilers removed_all, removed_export_names, removed_extern_names, removed_extern_table, double_free (Valgrind 1/1), and before_read (Valgrind 2270/5) fail as expected; child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 parent pin is 21/5, and the k22 reverted-fix pin is 30811/52; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak cleanliness is asserted. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input, k9 and k11 are single-compile file arms, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k37 self-compile median 0.188478 s to 0.170555 s (`-9.51%`), peak RSS 120788 KiB to 115636 KiB, malloc 2519788 to 2508929, `self-compile free` 55 to 19031 (`+34501.82%`) under the single `self-compile free` exemption, live 2519733 to 2489898, and requested bytes 90309592 to 90264696, with no non-free metric above 10%; no compiler pass or translation rule changed. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md`; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k37 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not met`; no target is marked met; stale element pointers remain in the open `raw_buf_list` debt under the `raw_buf_list` process-lifetime owner contract; no timing threshold and no CI timing assertion are added.

The `talma_k38` tier is the loader allocation record release tier. It rotates `talma_k37` into retained `tiers/talma_k37/` (83 files, copy identity 83/83, 83 pinned sha256 rows; the repository holds 91 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 unchanged compiler source files and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) adds `mlFreeEntryCellsGo`, `mlFreeEntryCells`, `mlFreeModuleAllocRecordsGo`, `mlFreeContextRecord`, and `mlReleaseAllocRecords`, frees each fresh mapping entry cell once from `mod + 56` and `mod + 64`, frees each module record once through the `ctx + 16` order list, and frees the context record once in both the file and stdin branches; the parent `tiers/talma_k37/lib/cmp/loader.talma` sha256 is `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`. `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k37/`; the tier adds `current/test/loader_alloc_records_release.py` (emitting `K38 RELEASE OK`), the capability-named runner carried by `B-LOADER-ALLOC-RECORDS`, and gate certification `K38a`, with no per-tier release policy copy. `current/frozen.clif` is 1366982 bytes sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`; the immediate-parent fixed point from `tiers/talma_k37/frozen.clif` (1364180 bytes, sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`) holds `clif_A == clif_B == clif_C == current/frozen.clif`. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. Parent k37 stored loader record rows remain 0/0 and parent k37 `mlAlloc` row is 12792/1024144; child k38 `mlAlloc` row is 0/0 on the current source. The isolated same-input good-versus-fault release is 12797 blocks / 1024544 bytes (compact 12797/1024544), explained by 12792 parent-source entries plus 5 added loader definition entries (5 blocks / 400 bytes; `source_entry_growth=5/400`); per-class deltas are `removed_modules` 19/2280, `removed_entries` 12777/1022160, and `removed_context` 1/104, summing to 12797/1024544. Parent self-compile totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984`; child totals are `malloc=2515635 free=31868 live=2483767 requested_bytes=90486688 freed_requested_bytes=8992288 live_requested_bytes=81494400`; cross-pairs x1 are `malloc=2508929 free=31823 live=2477106 requested_bytes=90264696 freed_requested_bytes=8990856 live_requested_bytes=81273840` and x2 are `malloc=2515635 free=19071 live=2496564 requested_bytes=90486688 freed_requested_bytes=7967744 live_requested_bytes=82518944`. Fixed-input `current/test/k14_select_probe.talma` releases 24 blocks / 1984 bytes per cycle (24/1984; per-class deltas removed_modules 1/120, removed_entries 22/1760, removed_context 1/104), the data-bearing k9 arm is 80/6504, the inline k11 arm is 87/7064, and the stdin control is 1/104; output equality is `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) for k14, `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) for stdin, `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) for k9, and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) for k11, with zero invalid free and zero double free, `series_identical=yes`, and `fault_per_cycle_malloc_equality=yes`. Fault compilers removed_all, removed_modules, removed_entries, removed_context, double_free (Valgrind 1/1), and before_read (Valgrind 1/1) fail as expected; child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 parent pin is 21/5, and the k22 reverted-fix pin is 30811/52; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak cleanliness is asserted. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input, k9 and k11 are single-compile file arms, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k38 self-compile median 0.188823 s to 0.172013 s (`-8.90%`), peak RSS 120980 KiB to 114668 KiB, malloc 2526516 to 2515635, `self-compile free` 55 to 31868 (`+57841.82%`) under the single `self-compile free` exemption, live 2526461 to 2483767, and requested bytes 90531640 to 90486688, with no non-free metric above 10%; no compiler pass or translation rule changed. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md`; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k38 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not met`; no target is marked met; stale element pointers remain in the open `raw_buf_list` debt under the `raw_buf_list` process-lifetime owner contract; no timing threshold and no CI timing assertion are added.

## talma_k39 workload measurement record tier

The `talma_k39` tier is the measurement and docs tier that rotates `talma_k38` into retained `tiers/talma_k38/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 92 retained tiers), keeps 84 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files; all 19 compiler source files and `current/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) stay byte-identical to `tiers/talma_k38/`, so there is no compiler source or seed change, no compiler pass or translation rule changed, and no ownership release rung. `talma_k39` performs no workload rerun and no compiler benchmark rerun (only `bash benchmarks/compiler/run.sh --check`); `K39a` certifies the rotation copy, exact 84-file current list, unchanged source and seed, immediate-parent fixed point, and fire-on-fault arms. `K38a` is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k38/` with its one-to-one replacement `K39a` and the consolidated policy suite.

The fresh k31 workload rerun is recorded in `benchmarks/workloads/RESULTS.md` and was measured on the merged `talma_k31` tree with seed `tiers/talma_k31/frozen.clif` (1360293 bytes, sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`), not on the `talma_k39` or `talma_k38` seed; no later workload rerun through `talma_k39` exists. Conditions: host `hakim-linux`, AMD Ryzen 9 9950X3D, 32 cores, gcc 15.2.1, rustc 1.99.1, Python 3.14.11, N=9, one warm-up, quiet host, 4 GB compile and 32 GB run vmem caps, 60 s watchdog, output equality checked with `cmp` before timing. Largest-size Talma medians: `literal_search` 0.163000 s with T/C-O0 0.71x, T/C-O2 1.77x, and T/Rust 0.82x; `dir_walk` 0.011635 s with T/C-O0 1.22x, T/C-O2 1.22x, and T/Rust 1.04x; `json_filter` 0.140291 s with T/C-O0 0.58x, T/C-O2 1.98x, and T/Rust 2.81x; `expr_interp` 0.087715 s with T/C-O0 0.52x, T/C-O2 0.96x, and T/Rust 0.89x; `sort_map` 0.192703 s with T/C-O0 0.48x, T/C-O2 0.75x, and T/Rust 0.74x. Extended `dir_walk` N=21 at 16384 files: Talma min 0.011099 s, median 0.011309 s, max 0.012926 s, variance 2.067e-07 s^2, peak RSS 15764 KiB, C-O0 median 0.009567 s, C-O2 median 0.009406 s, Rust median 0.010974 s, ratios T/C-O0 1.18x, T/C-O2 1.20x, T/Rust 1.03x, empty-process floor min 0.000814 s and median 0.000827 s, floor separation 13.67x median and 13.90x min, output `16384 40 802777`, N=21 with one warm-up, quiet host, caps, and output equality.

Target outcomes under the unchanged protocol: `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, and `T-D3` remain met; `T-W1` and `T-W2` remain met under their recorded thresholds while trailing C-O2 at 1.77x and 1.22x, and `T-W4` and `T-W5` beat C-O2 at 0.96x and 0.75x; `T-W3` is not met at 0.140291 s with ratios 1.98x/2.81x; `T-C3` is not met; `T-C4` stays dropped. No new target is marked met, no target is changed, no timing threshold is added, and no CI timing assertion is added. Instrument limits: timing includes process start and cannot separate generation, parsing, scanning, or transformation phases; `dir_walk` is filesystem and page-cache sensitive; peak RSS includes loader/runtime; the empty-process floor bounds the smallest rows; output equality is checked with `cmp` before timing; no phase-2 tool claim is made.

`OUTCOME T-C3=not met`; `F049` and `F070` remain `carried` with historical k1 and k18 through k38 evidence; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` remain. `mlPair` 8,267/132,272, `mlLoadProgram` 1/32, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families remain open debt. `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. Commands: `bash benchmarks/workloads/run.sh --seed tiers/talma_k31/frozen.clif`, `python3 -B current/test/dir_walk_extended.py --seed tiers/talma_k31/frozen.clif`, `bash benchmarks/workloads/run.sh --check`, and `bash benchmarks/compiler/run.sh --check`.

## talma_k40 mlLoadProgram return tuple release

The `talma_k40` tier is the caller-owned mlLoadProgram return tuple release tier. It rotates `talma_k39` into retained `tiers/talma_k39/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 93 retained tiers), keeps 85 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) adds the raw `free` extern and binds the fresh raw 4-tuple returned by `mlLoadProgram`, copies fields 0 through 3 with `getField`, and frees the cell once with raw `free` after the four reads and before the compile body, with the caller-owns-return contract documented in a comment; `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k39/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) applies the same bind, field-copy, free sequence in `compileOnce` with the same contract comment. The tier adds `current/test/loader_return_tuple_release.py` (emitting `K40 RELEASE OK`) as the capability-named runner carried by `B-LOADER-RETURN-TUPLE` and current-tier certification `K40a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1367066 bytes sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`; the immediate-parent fixed point from `tiers/talma_k39/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1365668 bytes sha256 `14f518ccad80d6a707a72f45493b5894eab2cb8dbfdefcea564b858eb0d9ac13`, `clif_B == clif_C == current/frozen.clif`.

Parent k39 self-compile `mlLoadProgram` is 1 block / 32 bytes (1/32); child k40 `mlLoadProgram` is 0/0; the isolated same-input good-versus-fault release is 1/32 with `removed_caller_free`, no other caller row changes, and `mlPair` grows from 8,267/132,272 to 8,269/132,304 (source-level loader env pair growth from the compiler main binding split), while `mlAlloc` and stored rows remain 0/0. Fault compilers `removed_caller_free`, `removed_driver_free`, `double_free`, and `before_read` are rejected as expected; fixed-input multi-compile per-cycle 1/32, the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` 1/32, the inline k11 arm on `current/test/k11_inline_probe.talma` 1/32, and the stdin control 1/32 preserve output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 1/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the caller free runs in compiler main or `compileOnce` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k40 self-compile median 0.190886 s to 0.177739 s (`-6.89%`), peak RSS 120420 KiB to 114528 KiB, malloc 2527391 to 2516509, `self-compile free` 55 to 31876 (`+57856.36%`) under the single `self-compile free` exemption, live 2527336 to 2484633, and requested bytes 90570392 to 90525440, with no non-free metric above 10%; no compiler pass or translation rule changed. The k23 hazard inventory argument for the release is that each `mlLoadProgram` call returns one fresh raw 4-tuple cell, the tuple cell pointer is never stored in the payload, callers copy scalar fields and lists, no tuple field is read after the free, the cell is freed once per call with raw `free`, and the cell is not a header or RC cell. Remaining open debt is `mlPair` 8,269/132,304 with transient env-list aliases, the rest of `raw_buf_list` with stale element pointers under the `raw_buf_list` process-lifetime owner contract, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k39 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k40 occurs, and the k31 workload record preserved values and conditions stay unchanged.

## talma_k41 per-module localAll pair and list release

The `talma_k41` tier is the per-module localAll pair and list release tier. It rotates `talma_k40` into retained `tiers/talma_k40/` (85 files, copy identity 85/85, 85 pinned sha256 rows; the repository holds 94 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`) releases the per-module `mod + 72` `localAll` pair cells, final list backing block, and list state cell with `mlFreeLocalPairsGo` and `mlFreeLocalPairsList` called from `mlFreeModuleAllocRecordsGo` after `mlValidateRootMain` and after `mlReleaseStoredRecords`; the parent `tiers/talma_k40/lib/cmp/loader.talma` sha256 is `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k40/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_local_pairs_release.py` (emitting `K41 RELEASE OK`) as the capability-named runner carried by `B-LOADER-LOCAL-PAIRS` and current-tier certification `K41a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1368403 bytes sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`; the immediate-parent fixed point from `tiers/talma_k40/frozen.clif` (1367066 bytes, sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1367005 bytes sha256 `51d896f60f3b78081e52ff01cd8108b6c65a7f768d5dde6279d8ee8742003b69`, `clif_B == clif_C == current/frozen.clif`.

Parent k40 self-compile rows are `mlPair` 8,269/132,304, `listNew` 195,598/5,803,184, and `listGrow` 7,372/2,062,784; child k41 rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 1,683 blocks / 46,200 bytes (1683/46200): `removed_pair_frees` 1,645/26,320 on `mlPair`, `removed_list_frees` 38/19,880 with `listNew` 20/488 and `listGrow` 18/19392, and `removed_both` 1,683/46,200; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_list_frees`, `removed_both`, `double_free`, and `before_read` are rejected as expected; the pair fields are unowned source slices that are never freed. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 24 blocks / 632 bytes per cycle (24/632), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 47/1120, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 54/1360, and the stdin control is 0/0 with no modules; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 19/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k41 self-compile median 0.224035 s to 0.211851 s (`-5.44%`), peak RSS 120700 KiB to 114124 KiB, malloc 2531914 to 2521020, `self-compile free` 55 to 33577 (`+60949.09%`) under the single `self-compile free` exemption, live 2531859 to 2487443, and requested bytes 90725448 to 90680472, with no non-free metric above 10%; no compiler pass or translation rule changed. The ownership and escape contract (`local_all_ownership`) is that each module created by `mlModNew` owns one fresh `localAll` list at `mod + 72` from `(listNew 4)`, each `mlPushLocalThen` pair cell is stored only in that distinct per-module list, `op` and `ol` are unowned source slices and are never freed, no list copy or `mlPushCopy` aliases these pairs, no pair or list escapes into Surface, `Program`, an emitted CLIF tuple, or a returned structure, the last read of `mod + 72` is `mlOtherLocalHasGo` during module rewriting, cleanup runs after `mlValidateRootMain` and after `mlReleaseStoredRecords`, and cleanup reads no module, pair, list state, or list backing field after its free. Remaining open debt includes the other `mlPair` sites: `mlParseCliArgs` include-dir pairs, `mlFinishRoot` root pairs, `mlEnvAdd` environment pairs, and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern; and the rest of `raw_buf_list` (other list backings/state cells, `bufNew`/`bufGrow` final buffers), plus `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k40 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k41 occurs, and the k31 workload record preserved values and conditions stay unchanged.

## talma_k42 loader root and include-dir pair and list release

The `talma_k42` tier is the loader root and include-dir pair and list release tier. It rotates `talma_k41` into retained `tiers/talma_k41/` (86 files, copy identity 86/86, 86 pinned sha256 rows; the repository holds 95 retained tiers), keeps 87 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d`) releases the roots-list pair cells and the `idirs` and roots list state cells and final backing blocks; the parent `tiers/talma_k41/lib/cmp/loader.talma` sha256 is `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k41/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_root_pairs_release.py` (emitting `K42 RELEASE OK`) as the capability-named runner carried by `B-LOADER-ROOT-PAIRS` and current-tier certification `K42a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1369806 bytes sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`; the immediate-parent fixed point from `tiers/talma_k41/frozen.clif` (1368403 bytes, sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1368408 bytes sha256 `d22489e6506be7ca5a79325245c24ce478abb8f4330eec4b5f0cc4a5839e6c41`, `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed.

The ownership and escape contract (`root_pairs_ownership`) is that `mlParseCliArgs` creates one fresh `mlPair` cell per `-I` include-dir entry and `mlFinishRoot` creates one fresh root `mlPair` cell; `mlAppendPairs` copies pair pointers by reference from the `idirs` list into the roots list, and after `mlAppendPairs` returns `mlFinishRoot` frees the `idirs` list state cell and final backing block once with `mlFreeListStateAndBacking`; pair cells are never freed through `idirs`; `ctx + 0` owns the roots list, which `mlFreeContextRecord` cleans after `mlReleaseStoredRecords` by freeing each roots pair cell once with `mlFreeRootPairsGo`, then reading `listData` and freeing the roots final backing block and state cell, then freeing the context record; the last roots reads are `mlRootsToDetail` and `mlSearchRoots` before `mlValidateRootMain`; pair fields are unowned source/argv slices and are never freed; the argc==1 stdin path has an empty roots list from `(listNew 4)` with zero pair cells and releases its backing and state cell; cleanup does not read a pair, roots list, or context field after its free. Remaining open debt stays open: `mlEnvAdd` environment pairs and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern, loader module list backings and states, other `raw_buf_list` backings and states, `bufNew`/`bufGrow` final buffers, `transmutes` list and `ctNameCell`, `raw_tuple_scratch`, `other_raw`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; no timing threshold and no CI timing assertion are added; no workload rerun in k42 occurs; the k31 workload record preserved values and conditions stay unchanged.

Parent k41 self-compile rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520; child k42 rows are `mlPair` 6,640/106,240, `listNew` 196,112/5,817,984, and `listGrow` 7,358/2,043,648, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 6 blocks / 208 bytes (6/208): `removed_pair_frees` 2/32 on `mlPair`, `removed_idirs_list_free` 2/88 on `listNew`, `removed_roots_list_free` 2/88 on `listNew`, and `removed_all` 6/208; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_idirs_list_free`, `removed_roots_list_free`, `removed_all`, `double_free`, and `before_read` are rejected as expected; the double-free Valgrind pin is 2/1 and the before-read Valgrind pin is 1/1. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 6 blocks / 208 bytes per cycle (6/208), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 6/208, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 6/208, the single-file k14 arm releases 6/208, and the stdin control releases 2 blocks / 56 bytes (2/56) with zero `mlPair` delta; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k42 self-compile median 0.192757 s to 0.175919 s (`-8.74%`), peak RSS 120968 KiB to 114564 KiB, malloc 2538298 to 2527392, `self-compile free` 55 to 33603 (`+60996.36%`) under the single `self-compile free` exemption, live 2538243 to 2493789, and requested bytes 90954320 to 90909336, with no non-free metric above 10%; no compiler pass or translation rule changed.

## talma_k43 loader context internal-list release

The `talma_k43` tier is the loader context internal-list release tier. It rotates `talma_k42` into retained `tiers/talma_k42/` (87 files, copy identity 87/87, 87 pinned sha256 rows; the repository holds 96 retained tiers), keeps 88 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc`) releases the four internal context lists (`ctx + 8` loaded, `ctx + 16` order, `ctx + 56` extTable, and `ctx + 72` formsOut) state cells and final backing blocks in `mlFreeContextRecord`; the parent `tiers/talma_k42/lib/cmp/loader.talma` sha256 is `2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k42/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_context_lists_release.py` (emitting `K43 RELEASE OK`) as the capability-named runner carried by `B-LOADER-CONTEXT-LISTS` and current-tier certification `K43a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1370177 bytes sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`; the immediate-parent fixed point from `tiers/talma_k42/frozen.clif` (1369806 bytes, sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1368779 bytes sha256 `f74f9203d6d05182409420cc2a6ff33960e1afb7aa97a8e7c8820124310f0167`, `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed.

The ownership and escape contract (`context_lists_ownership`) is that `mlCtxNew` creates four fresh internal lists per context: `ctx + 8` loaded modules `(listNew 8)`, `ctx + 16` module order `(listNew 8)`, `ctx + 56` external table `(listNew 4)`, and `ctx + 72` formsOut `(listNew 16, unused)`. No list handle is copied to another context, module, entry, or returned structure. `ctx + 8` and `ctx + 16` hold shared module pointers and are never freed through these lists; `ctx + 56` element tuple cells are owned and freed once by `mlReleaseStoredRecords` through `mlFreeStoredCells`; `ctx + 72` has no elements. `ctx + 64 mergedExterns` is returned by `mlRewriteAllModules` as `forms2` and `ctx + 96 srcs` is returned and freed by `mlFreeSourceBuffers`; neither is freed by `mlFreeContextRecord`. Cleanup frees each of the four list state cells and final backing blocks once through `mlFreeListStateAndBacking`, never reads or frees element pointers, captures the handles from `ctx` before freeing `ctx`, and reads no list or context field after its free. The last reads of `ctx + 8` and `ctx + 56` are in `mlReleaseStoredRecords`, the last read of `ctx + 16` is in `mlReleaseAllocRecords`, and `ctx + 72` is never read. In the file branch `mlLoadProgram` runs `mlReleaseStoredRecords`, then `mlReleaseAllocRecords`, then `mlFreeContextRecord`; in the stdin branch `mlFreeContextRecord` runs directly. `listGrow` already freed earlier backing blocks. Remaining open debt stays open: `mlEnvAdd` environment pairs and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern, loader module metadata list backings and states, other `raw_buf_list` backings and states, `bufNew`/`bufGrow` final buffers, `transmutes`/`ctNameCell`, `raw_tuple_scratch`, `other_raw`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; no timing threshold and no CI timing assertion are added; no workload rerun in k43 occurs; the k31 workload record preserved values and conditions stay unchanged.

Parent k42 self-compile rows are `mlPair` 6,640/106,240, `listNew` 196,112/5,817,984, and `listGrow` 7,358/2,043,648; child k43 rows are `mlPair` 6,640/106,240, `listNew` 196,251/5,822,112, and `listGrow` 7,355/2,043,008, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 8 blocks / 864 bytes (8/864): `removed_loaded_order_list_frees` 4/560 with `listNew` 2/48 and `listGrow` 2/512; `removed_ext_forms_list_frees` 4/304 with `listNew` 3/176 and `listGrow` 1/128; and `removed_all` 8/864 with `listNew` 5/224 and `listGrow` 3/640, equal to the sum of the two site deltas; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_loaded_order_list_frees`, `removed_ext_forms_list_frees`, `removed_all`, `double_free`, and `before_read` are rejected as expected; the double-free Valgrind pin is 3/3 and the before-read Valgrind pin is 22/6. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 8 blocks / 384 bytes per cycle (8/384), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 8/416 with `listNew` 7/352 and `listGrow` 1/64, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 8/416, the single-file k14 arm releases 8/384, and the stdin control releases 8 blocks / 384 bytes (8/384) with only context list state/backing release and no module or pair cells; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k43 self-compile median 0.192666 s to 0.178312 s (`-7.45%`), peak RSS 121748 KiB to 114852 KiB, malloc 2541396 to 2530478, `self-compile free` 55 to 33611 (`+61010.91%`) under the single `self-compile free` exemption, live 2541341 to 2496867, and requested bytes 91067040 to 91021960, with no non-free metric above 10%; no compiler pass or translation rule changed.

## talma_k44 L2 byte-induction fill peephole

The `talma_k44` tier is the L2 byte-induction fill peephole tier. It rotates `talma_k43` into retained `tiers/talma_k43/` (88 files, copy identity 88/88, 88 pinned sha256 rows; the repository holds 97 retained tiers), keeps 89 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/emit.talma` (sha256 `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`) adds the L2 byte-induction fill peephole in the T22 loop lowering; the parent `tiers/talma_k43/lib/cmp/emit.talma` sha256 is `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k43/`, so 18 unchanged compiler source files keep their recorded hashes. The tier adds `current/test/byte_induction_fill.py` (emitting `K44 BYTE-INDUCTION OK`) as the capability runner carried by `B-BYTE-INDUCTION-FILL` and current-tier certification `K44a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1408892 bytes sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`; the immediate-parent fixed point from `tiers/talma_k43/frozen.clif` (1370177 bytes, sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`) holds `clif_A == clif_B == clif_C == current/frozen.clif`.

The L2 conditions attributed to the 2026-12-25 study are binding: the loop accumulator initial value derives from the loop entry index, a constant initial value or an accumulator that ignores a nonzero entry index is not L2; band removal is valid only where the masked value is consumed as low 8 bits; low-byte equality holds under i64 wrap for entry index i0, constant stride C, offset K, and iteration count k as `((i0*C + K) + k*C) mod 256 == ((i0 + k)*C + K) mod 256`; the refuted masked accumulator `c2` variant is not selected, and the carried accumulator is not masked when the sole consumer is an `i8` store or reduce. The pass recognizes the conservative fill-loop shape with one low-8-bit `storeI8` consumer, derives `acc0 = i0*C + K` once at loop entry, carries the unmasked accumulator as an extra loop-header parameter, increments it by C per iteration, and leaves any non-matching loop on the unchanged T22 path with its band. Fault compilers `band_retained`, `c2_masked_accumulator`, `constant_entry_index`, and `full_width_band_removed` are rejected as expected, and report mutation arms reject missing CLIF size, false L2 positive, band-present claim, masked-accumulator claim, and output-mismatch claim. The study prototype numbers attributed to the 2026-12-25 peer-codegen study, not re-measured in this repository, are `literal_search` full 0.162947 s to 0.138334 s (-15.1%), fill-only 0.078294 s to 0.054350 s (-30.6%), CLIF -77 B, `.text` -8 B, output parity at 16M/64M/256M bytes, about 1.52x C-O2, with self-compile and fixed-point unmeasured in the study.

On this tree `literal_search` CLIF bytes change from 21193 to 21211 (+18), fillGo CLIF bytes from 688 to 706 (+18), and host `size` `.text` bytes from 4007 to 3999 (-8); the host `.text` delta matches the study -8 B while this tree's CLIF total differs from the study -77 B. Same-session `literal_search` 256000000-byte N=9 median is 0.170755 s parent to 0.139730 s child (-18.17%), with child C-O2 0.095306 s, T/C-O2 1.47x, T/Rust 0.67x, and output parity exact at 16M/64M/256M bytes; `T-W1` remains met; falsifier: matched improvement below 10%, any T-W1 failure, or output mismatch. Emits target-independent CLIF and compiles for `linux-glibc-x86_64` and `linux-glibc-aarch64` with identical body excluding the marker; aarch64 execution is not measured on the x86_64 host. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k44 self-compile median 0.200397 s to 0.183567 s (-8.40%), peak RSS 123516 KiB to 118156 KiB, malloc 2606550 to 2595325, `self-compile free` 55 to 34105 (+61909.09%) under the single `self-compile free` exemption, live 2606495 to 2561220, and requested bytes 93093824 to 93047192, with no non-free metric above 10%; the same-session k43-parent to k44-child compiler self-compile median is 0.182881 s to 0.183620 s (+0.40%). Child Valgrind `--leak-check=no` reports 0 errors from 0 contexts and `no leak cleanliness is claimed`. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced; no timing threshold and no CI timing assertion are added; no committed workload record rewrite in k44 occurs; the matched parent/child literal_search rerun is recorded in this tier's evidence; the k31 workload record preserved values and conditions stay unchanged.

### K44 Phase 1 experiment table

| candidate or variant | mechanism | CLIF and .text delta | literal_search 256000000-byte N=9 median | output parity and guards | decision | warrant |
|---|---|---|---:|---|---|---|
| baseline k43 band-per-iteration fill (measured) | `fillGo` computes `(iand (iadd (imul i 37) 11) 255)` each iteration and stores `ireduce.i8`; parent seed `tiers/talma_k43/frozen.clif` | literal_search CLIF 21193 B, fillGo 688 B, host `.text` 4007 B | 0.170755 s, C-O2 0.094866 s, T/C-O2 1.80x, T/Rust 0.83x | exact at 16M/64M/256M bytes | baseline | measured in this session |
| refuted masked accumulator `c2` (derived and fault-compiler tested) | carries the accumulator with `band acc, 255` retained on it; study reports refuted and the invariant rejects carried band | fault compiler `c2_masked_accumulator` fails the invariant with band present in the fill loop; no timing claim | not selected for timing; study reports refutation | fails the carried-band invariant arm | rejected | 2026-12-25 study attribution plus measured fault-compiler rejection |
| selected L2 unmasked accumulator (measured) | derives `acc0 = i0*37 + 11` once at loop entry from the entry index, carries unmasked `acc` as an extra loop-header parameter, increments by 37 per iteration, and stores low 8 bits via `storeI8`'s `ireduce.i8`; non-matching loops keep T22 unchanged | literal_search CLIF 21211 B (+18 B), fillGo 706 B (+18 B), host `.text` 3999 B (-8 B) | 0.139730 s, C-O2 0.095306 s, T/C-O2 1.47x, T/Rust 0.67x | exact at 16M/64M/256M bytes; nonzero-entry-index probe exact; full-width consumer keeps band | selected | measured in this session; relative median change -18.17% |
| study prototype `c2b` (attributed to the 2026-12-25 peer-codegen study, not re-measured as landed evidence) | the study's hand-CLIF prototype reported the unmasked carried accumulator | study reported CLIF -77 B and `.text` -8 B | study reported full 0.162947 s to 0.138334 s (-15.1%) and fill-only 0.078294 s to 0.054350 s (-30.6%), about 1.52x C-O2 | study reported parity at 16M/64M/256M bytes; self-compile and fixed point unmeasured in the study | attributed target | 2026-12-25 peer-codegen study; this tree measured `.text` -8 B matching and CLIF +18 B differing, with median -18.17% |

Target implications: both `linux-glibc-x86_64` and `linux-glibc-aarch64` compiles succeeded with identical CLIF body excluding the `;@target` marker; aarch64 execution is not measured on the x86_64 host. Child Valgrind `--leak-check=no` reports 0 errors from 0 contexts; no leak cleanliness is claimed. Falsifier for the main claim: matched improvement below 10%, any `T-W1` failure (`literal_search` child median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x), or output mismatch; none occurred in this session.

## talma_k45 L4 STOP record and json_filter profiling tier

The `talma_k45` tier is the L4 STOP record and json_filter profiling tier. It rotates `talma_k44` into retained `tiers/talma_k44/` (89 files, copy identity 89/89, 89 pinned sha256 rows; the repository holds 98 retained tiers), keeps 89 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`), and `current/frozen.clif` (1408892 bytes, sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`) are byte-identical to `tiers/talma_k44/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k44/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K45a`, retires `K44a` with one-to-one replacement `K45a`, and keeps the three-layer gate architecture, `(B-BYTE-INDUCTION-FILL)`, the six `B-LOADER-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k44/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k45`; the `matched json_filter baseline is recorded in k45 evidence` and the `k31 workload record preserved` values and conditions stay unchanged. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`.

The L4 STOP Phase 1 evidence on `dir_walk` with output `16384 40 802777` is: baseline `v0` parent k44 CLIF `65,593` B, `.text` `11,387` B, matched N=9 median `0.011655` s, pinned interleaved median `10.591` ms, N=21 median `0.011534` s; `vA word-8 loops` CLIF `68,869` B (`+3,276 B`), `.text` `11,747` B (`+360 B`), matched N=9 median `0.010857` s (`-6.85%`), pinned median `10.081` ms (`-4.8%`), N=21 `0.010926` s (`-5.27%`), exact parity, rejected for missing the 10% payoff and for CLIF and `.text` moving opposite the study estimate; `vB` word loops with NUL scans disabled CLIF `+5,894 B`, `.text` `+152 B`, `-6.7%`, rejected for broken NUL semantics and still below 10%; `vC` 32-byte unrolled copies CLIF `+6,369 B`, `.text` `+568 B`, instruction count `25,826,253` vs `vA` `25,824,358`, unpinned `0.010337` s, rejected for no instruction reduction and no gain; `vH` skip stat copy CLIF `+2,966 B`, `.text` `+288 B`, pinned `10.080` vs `10.591` ms (`-4.8%`), rejected for API overreach and out-of-bounds write; `vMax` maximal broken diagnostic CLIF `+2,658 B`, `.text` `-8 B`, pinned `9.840` vs `10.738` ms (`-8.36%`), rejected as the semantics-breaking upper bound that still misses 10%; `vG` no-libc-stat floor CLIF `+2,074 B`, `.text` `+144 B`, pinned `1.964` ms, cycles `4.47M` vs `vA` `7.16M` and parent `9.68M`, instrument floor only with parity failing by construction. The `2026-12-25` study attribution records that `dir_walk` retires `12.3x` C-O2 user instructions (`44.7M` vs `3.63M`), identical libc call counts, warm-cache stat floor about `7.7 ms`, and the study gap decomposition; the study estimated CLIF `-2 to -5 KB` and `.text` `-150 to -400 B`, which the tested candidates did not reproduce. Falsifier result: matched `-6.85%` and pinned `-4.8%`, with the broken `vMax` upper bound at `-8.36%`, `refute` the pre-stated 10% payoff claim for the `tested stdlib-only candidates`. Conclusion: the tested stdlib-only candidates do not meet the `10% threshold` under the `M6/M7/API constraints` and `no talma_k45 performance tier landed`; this is `not a proof` that no stdlib-only design could ever pass. `untested legal candidates` are `Stat representation/allocation removal` (expected cost: a compiler data-layout/constructor or API change touching all callers and M6/M7 shape checks), `compiler-side RC/drop/accessor work` (expected cost: a compiler-source change with fixed-point and seed rebuild and possible effects on F049/F070 and other workloads), a `new stdlib API` (expected cost: a public export/API change with M6/M7/export guard updates and caller updates), and `relaxing M6/M7 declarations` (expected cost: a policy and structural-guard change with revalidation of the stat/dir fault tests); these require a `separate charter` and decision.

Fresh matched k44-tree `json_filter` baseline: commands `bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload json_filter --out /tmp/k45_json_baseline.md` and `bash benchmarks/workloads/run.sh --check`; conditions host `hakim-linux`, AMD Ryzen 9 9950X3D, 32 cores, gcc 15.2.1, rustc 1.99.1, Python 3.14.11, seed `current/frozen.clif`, N=9 with one warm-up, `quiet host` at start (no process above 5% CPU), caps `32 GB vmem` run and `4 GB compile`, `60 s watchdog`, `output equality` checked with `cmp` before timing, empty-process floor `0.000798` s, peak RSS at 1600000 Talma `107296` KiB, C-O0 `107792` KiB, C-O2 `107556` KiB, Rust `108160` KiB. Largest size 1600000 medians: Talma `0.140644` s, C-O0 `0.243268` s, C-O2 `0.070222` s, Rust `0.050229` s, ratios T/C-O0 `0.58x`, T/C-O2 `2.00x`, T/Rust `2.80x`, output `145600 39028`; min and variance rows: Talma min `0.137152` var `2.902e-06`; C-O0 min `0.241427` var `1.984e-06`; C-O2 min `0.069819` var `9.927e-08`; Rust min `0.049507` var `1.023e-07`. Size 400000 medians: Talma `0.034968`, C-O0 `0.061321`, C-O2 `0.018250`, Rust `0.013184`, ratios `0.57x`, `1.92x`, `2.65x`, output `36400 16383`, mins `0.033932`, `0.060292`, `0.017804`, `0.012652`, variances `3.286e-07`, `2.157e-07`, `4.890e-08`, `1.283e-07`. Size 100000 medians: Talma `0.009274`, C-O0 `0.016015`, C-O2 `0.005059`, Rust `0.003915`, ratios `0.58x`, `1.83x`, `2.37x`, output `9100 8082`, mins `0.009036`, `0.015780`, `0.004954`, `0.003805`, variances `4.213e-08`, `1.815e-08`, `3.099e-08`, `1.971e-08`. Scaling step ratios `3.77x` and `4.02x`.

Profiling with `perf version 7.3.9` and `perf_event_paranoid=2`: `LC_ALL=C perf stat -e instructions:u,cycles:u -- <binary> 1600000` on `/tmp/k45_prof/json_talma`, `/tmp/k45_prof/json_c2`, and `/tmp/k45_prof/json_rs` (five runs each) had no skip and no scaling metadata. Median counts: Talma `instructions:u` `3,172,584,692` and `cycles:u` `742,556,370`; C-O2 `instructions:u` `2,090,897,343` and `cycles:u` `360,612,526`; Rust `instructions:u` `1,397,727,920` and `cycles:u` `251,576,501`; ratios Talma/C-O2 `1.52x` instructions and `2.06x` cycles, Talma/Rust `2.27x` instructions and `2.95x` cycles; user/sys medians Talma `0.136432`/`0.002003` s, C-O2 `0.065400`/`0.004279` s, Rust `0.045519`/`0.004035` s; `page-faults:u` `446`, `452`, `465`. `LC_ALL=C perf record -o /tmp/k45_prof/talma.perf.data -- /tmp/k45_prof/json_talma 1600000` captured `563 samples`, event count approx `752,742,585`, lost samples 0; `perf report --stdio --no-children` shares: `jExpect` `21.10%`, `jNumGo` `17.11%`, `digGo` `16.56%`, `appStr` `16.07%`, `appNum` `8.67%`, `jRec` `5.59%`, `revRange` `3.90%`, `jStrGo` `3.43%`, `genGo` `3.32%`, `jHex4` `3.07%`, `jArrayGo` `0.72%`, giving generation `48.52%` and parse/filter `51.02%`. A scratch phase clock copy `/tmp/k45_prof/json_filter_phase2.talma` is a scratch instrument whose totals are `not production timing`; output parity is exact `145600 39028`, production median `0.139842` s, scratch median `0.138417` s (`-1.02%`), and `instrumentation overhead` is `+3,325` instructions; phase medians over 11 runs: init `0.000240` ms, alloc `0.003080` ms, `generation` `69.658059` ms, `parse/filter` `68.607643` ms, `output` `0.016110` ms, dealloc `0.164919` ms, total inside main `137.908784` ms, process start/loader about `0.508` ms. The `heap interposer` `HEAPCOUNT` run reports Talma `2 malloc` and `2 free`, `204,800,128` malloc bytes, C-O2 malloc=2 free=1, Rust malloc=10 free=11 calloc=1 realloc=2; allocation/drop is about 0.12% and no RC samples appear, so `allocation/RC/drop` is small in the split; `libc` and `syscall` work is bounded by the measured user/sys split and the heap call counts. Instruments `cannot see`: user instruction counts exclude `kernel time`; sampling gives no `line-level` cost without symbols and inlines C-O2/Rust phases; the scratch clock adds clock reads and code-layout change; the heap interposer sees libc malloc/free only and cannot see compiler-generated `scalar/stack` work, RC imbalance, or `overreads`. Ranked `dominant` components are `generation` (about half; digit conversion and string append) and `parse/filter` (about half; literal match and number parse), while start/loader, allocation, drop, and output are small and `not separated` page-touch cost inside generation remains mixed with byte-loop work; a future `T-W3` charter should target those two dominant components, with candidates: digit conversion/append lowering in `T-W3` (expected cost compiler or stdlib helper work, modest CLIF/.text change; falsifier: below 10% json_filter median reduction or instruction-count gain with output mismatch); literal match and number parse optimization in `T-W3` (expected cost parser/codegen work, higher complexity; falsifier: below 10% json_filter median reduction, regression on another workload, or output mismatch); allocation/RC/drop removal is not a ranked T-W3 candidate because the measured share is about 0.12% and its upper bound is far below the dominant gap. `no T-W3 code change in k45`.

### K45 Phase 1 L4 STOP experiment table

| variant | mechanism | CLIF bytes | .text bytes | matched N=9 median | pinned interleaved median | N=21 or instructions | output parity and guards | decision |
|---|---|---:|---:|---:|---:|---|---|---|
| `v0` baseline parent k44 | parent k44 seed and tree | `65,593` B | `11,387` B | `0.011655` s | `10.591` ms | N=21 `0.011534` s | output `16384 40 802777`, exact parity | baseline |
| `vA word-8 loops` | word-8 NUL scan and copy loops in stdlib path/stat/dir | `68,869` B (`+3,276 B`) | `11,747` B (`+360 B`) | `0.010857` s (`-6.85%`) | `10.081` ms (`-4.8%`) | N=21 `0.010926` s (`-5.27%`) | exact parity | rejected: below the 10% payoff and CLIF/.text moved opposite the study estimate |
| `vB` | word loops with NUL scans disabled | `+5,894 B` | `+152 B` | `-6.7%` | not recorded | not recorded | NUL semantics broken | rejected: broken NUL semantics and still below 10% |
| `vC` | 32-byte unrolled copies | `+6,369 B` | `+568 B` | unpinned `0.010337` s | not recorded | instruction count `25,826,253` vs `vA` `25,824,358` | same output | rejected: no instruction reduction and no gain |
| `vH` | skip stat copy | `+2,966 B` | `+288 B` | not recorded | `10.080` vs `10.591` ms (`-4.8%`) | not recorded | out-of-bounds write | rejected: API overreach and out-of-bounds write |
| `vMax` | maximal broken diagnostic | `+2,658 B` | `-8 B` | not recorded | `9.840` vs `10.738` ms (`-8.36%`) | not recorded | output parity yes; NUL/validation/API semantics broken by construction | rejected: semantics-breaking upper bound still misses 10% |
| `vG` | no-libc-stat floor | `+2,074 B` | `+144 B` | not recorded | `1.964` ms | cycles `4.47M` vs `vA` `7.16M` and parent `9.68M` | parity fails by construction | instrument floor only; not a legal candidate |

### K45 json_filter fresh baseline table

| size | Talma min/med/var | C-O0 min/med/var | C-O2 min/med/var | Rust min/med/var | T/C-O0 | T/C-O2 | T/Rust | output |
|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 100000 | `0.009036` / `0.009274` / `4.213e-08` | `0.015780` / `0.016015` / `1.815e-08` | `0.004954` / `0.005059` / `3.099e-08` | `0.003805` / `0.003915` / `1.971e-08` | `0.58x` | `1.83x` | `2.37x` | `9100 8082` |
| 400000 | `0.033932` / `0.034968` / `3.286e-07` | `0.060292` / `0.061321` / `2.157e-07` | `0.017804` / `0.018250` / `4.890e-08` | `0.012652` / `0.013184` / `1.283e-07` | `0.57x` | `1.92x` | `2.65x` | `36400 16383` |
| 1600000 | `0.137152` / `0.140644` / `2.902e-06` | `0.241427` / `0.243268` / `1.984e-06` | `0.069819` / `0.070222` / `9.927e-08` | `0.049507` / `0.050229` / `1.023e-07` | `0.58x` | `2.00x` | `2.80x` | `145600 39028` |

Peak RSS at 1600000: Talma `107296` KiB, C-O0 `107792` KiB, C-O2 `107556` KiB, Rust `108160` KiB. Empty-process floor `0.000798` s. Quiet host at start, caps `32 GB vmem` run and `4 GB compile`, `60 s watchdog`, and byte-equal `cmp` output at all three sizes.

### K45 json_filter profiling table

| component | instrument | measured value | share or note |
|---|---|---:|---|
| generation | scratch phase clock / `perf report` | `69.658059` ms / `48.52%` | dominant; `digGo` `16.56%`, `appStr` `16.07%`, `appNum` `8.67%`, `revRange` `3.90%`, `genGo` `3.32%` |
| parse/filter | scratch phase clock / `perf report` | `68.607643` ms / `51.02%` | dominant; `jExpect` `21.10%`, `jNumGo` `17.11%`, `jRec` `5.59%`, `jStrGo` `3.43%`, `jHex4` `3.07%`, `jArrayGo` `0.72%` |
| output | scratch phase clock | `0.016110` ms | about 0.01% |
| allocation | scratch phase clock / heap interposer | `0.003080` ms / `2 malloc`, `2 free`, `204,800,128` bytes | about 0.002% call cost; page-touch cost inside generation not separated |
| deallocation / RC / drop | scratch phase clock / heap interposer / `perf report` | `0.164919` ms | about 0.12%; no RC samples; interposer sees libc malloc/free only |
| process start/loader | wall minus in-main total | about `0.508` ms | about 0.37% |
| libc or syscall | `perf stat` user/sys medians | `0.136432`/`0.002003` s; `page-faults:u` `446` | user instruction counts exclude kernel time; syscall work small |
| scratch overhead | wall comparison and perf count | scratch `0.138417` s vs production `0.139842` s (`-1.02%`); `+3,325` instructions | scratch totals are `not production timing` |

The scratch phase clock is `/tmp/k45_prof/json_filter_phase2.talma`; production output parity is exact `145600 39028`. The heap interposer output is `HEAPCOUNT` with C-O2 malloc=2 free=1 and Rust malloc=10 free=11 calloc=1 realloc=2. Instrument limits: user instruction counts exclude `kernel time`; sampling gives no `line-level` cost and inlines C-O2/Rust phases; the scratch clock adds clock reads and code-layout change; the heap interposer cannot see compiler-generated `scalar/stack` work, RC imbalance, or `overreads`; page-touch cost inside generation is `not separated` from byte-loop work. Ranked `dominant` components are `generation` and `parse/filter`; start/loader, allocation, drop, and output are small. Future `T-W3` candidates ranked by expected effect: digit conversion and append lowering, then literal match and number parse optimization; allocation/RC/drop removal is not ranked because its measured share is about 0.12%. No `T-W3` code change lands in k45.

### K45 profiling commands and instrument conditions

- perf stat: `LC_ALL=C perf stat -e instructions:u,cycles:u -- /tmp/k45_prof/json_talma 1600000`, and the same form for `/tmp/k45_prof/json_c2` and `/tmp/k45_prof/json_rs`, five runs each; `perf version 7.3.9`, `perf_event_paranoid=2`, no skip, no scaling metadata.
- perf record/report: `LC_ALL=C perf record -o /tmp/k45_prof/talma.perf.data -- /tmp/k45_prof/json_talma 1600000`; `LC_ALL=C perf report -i /tmp/k45_prof/talma.perf.data --stdio --no-children --percent-limit 0.1`.
- page faults: `LC_ALL=C perf stat -e page-faults:u -- /tmp/k45_prof/json_talma 1600000`, same form for `/tmp/k45_prof/json_c2` and `/tmp/k45_prof/json_rs`.
- scratch phase clock build: `/tmp/k45_prof/compiler -I stdlib/lib /tmp/k45_prof/json_filter_phase2.talma > /tmp/k45_prof/json_phase2.clif; assembler/target/release/talma_assembler /tmp/k45_prof/json_phase2.clif /tmp/k45_prof/json_phase2.o; cc -o /tmp/k45_prof/json_phase2 /tmp/k45_prof/json_phase2.o`; run `/tmp/k45_prof/json_phase2 1600000` over 11 runs with one warm-up for phase medians; scratch instrument totals are `not production timing`.
- heap interposer: `LD_PRELOAD=/tmp/k45_prof/libheapcount.so /tmp/k45_prof/json_talma 1600000`, same form for `/tmp/k45_prof/json_c2` and `/tmp/k45_prof/json_rs`; counts libc malloc/free/calloc/realloc only.
