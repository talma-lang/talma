# Compiler lifetime and steady-state profile

## Current status: stage 3c STOP and attribution corrections

This current-status section records the main baseline at `66510265b8e162609475ee1dc044fd80875b598d` (PR #132, tier `compiler-lifetime-rc-scratch`), the unmerged stage 3c `compiler-lifetime-t-env` STOP branch at `37b4622536c4511a7dc6909466679f8854cd3a4e`, and the F098/F100 attribution corrections resolved by `stage3c-stop-record`.

| item | value |
|---|---|
| baseline main | `66510265b8e162609475ee1dc044fd80875b598d` (PR #132, tier `compiler-lifetime-rc-scratch`); tree clean |
| baseline seed | `current/frozen.clif` 2,517,853 bytes sha256 `0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca` |
| fixed probe | 8,722 blocks / 312,704 bytes |
| per-cycle growth | 8,721 blocks / 312,672 bytes |
| gate | 977 positive / 631 fault arms |
| tracked status | F049 `carried`; F070 `carried`; T-C3 `not met`; F098 `resolved`; F099 `open`; F100 `resolved`; F101 `open` |
| stage 3c branch | `compiler-lifetime-t-env` at `37b4622536c4511a7dc6909466679f8854cd3a4e`, parent `66510265b8e162609475ee1dc044fd80875b598d`, seed 2,520,295 bytes sha256 `5e70f2e1b81242e4aeb2d0490663d95ee3c4b18ac94d49e4566633b66b5f6fac`, unmerged, no PR, no tag |
| stage 3c status | STOP on the seven-row deterministic Callgrind engine gate; no post-measurement allowance granted or implied; fixed design contract unchanged |

The historical tier records below label F098, F099, and F100 `open`; those fields describe the tier at that time and are superseded for F098 and F100 by this current section, while F099 remains open.

### Stage 3c STOP and F101

The stage 3c branch `compiler-lifetime-t-env` implements the chartered `tEnvExtend` owner-registry mechanism in `types.talma`/`typecheck.talma`/`rc.talma`. The STOP note records fixed point, output parity, and Valgrind cleanliness preserved; fixed probe 8,722 / 312,704 to 8,572 / 307,904 (-150 / -4,800); and self reduction -29,007 / -928,224 on the same child source.

Fresh `tEnvExtend` attribution is design recorded/derived 28,492 blocks / 911,744 bytes, fresh pre-edit 28,943 / 926,176, and fresh edited 29,007 / 928,224. The derived deltas are pre-edit minus design +451 / +14,432, edited minus pre-edit +64 / +2,048, and edited minus design +515 / +16,480.

All seven deterministic Callgrind engine rows fail `delta * 1000 <= parent` at the existing +0.10% allowance: controlled-input +0.1938%, M=250 +0.2143%, M=500 +0.2064%, M=1000 +0.1958%, modules K=10 +0.2493%, K=20 +0.2245%, and K=40 +0.2064%.

The recorded cause from the STOP note, not a fresh measurement in `stage3c-stop-record`, is mandatory per-cell `listPush` recording plus per-cell libc `free` and registry backing growth/release; allocator cost dominates and the implementer found no in-contract change that removes it. No post-measurement allowance was pre-declared or granted; the +0.10% gate is not weakened; the branch remains unmerged and inspection-only.

### Attribution corrections and F099

F098 and F100 are resolved by `stage3c-stop-record` with pointers to the post-design corrections section in `docs/OWNERSHIP_ROOT_DROP.md`. F098 records the loader environment pair self bucket 13,046 / 208,736 as recorded/derived and not a fresh `a989c8d` measurement, fresh `nm -n` source-read attribution 12,592 / 201,472 pre-edit (12,593 / 201,488 with the elab extern line restored) and 12,638 / 202,208 edited at `85ff5aa`, and the separate 45-block / 1,536-byte elab extern-removal self-total provenance offset. F100 records the `scopeExtend` self bucket 13,586 / 326,064 as recorded/derived and not a fresh `68af2f86` measurement, fresh parent-on-child-source attribution 13,738 / 329,712 pre-edit and 13,781 / 330,744 edited, fresh-vs-recorded delta +152 / +3,648, and scope-attributed source delta +43 / +1,032 plus non-scope +2,063 / +80,696.

F099 remains open with `D$$cmp_2ftypes$$fnTableNew` 1 block / 16 bytes in the fresh parent-probe attribution at `85ff5aa` (graph/other raw residual bucket), fresh non-stage-2 residual 449 / 11,160 versus the 448 / 11,120 frontier residual, and the unresolved 24-byte excess between the 18,200-byte sub-bucket sum and the 18,176-byte frontier residual; stage 3a leaves 373 / 9,320 and stage 3b leaves the fixed-probe residual unchanged. F101 is open with the stage 3c STOP recorded.

## Historical compiler-lifetime-rc-scratch tier record on compiler-lifetime-elab-structures

This section records the fresh parent/child compiler lifetime measurement at `5fe462e30ee8497d203afaced56edb7871a7e4b6` (parent tier `compiler-lifetime-elab-structures`, annotated tag `tier/compiler-lifetime-elab-structures`, parent seed 2,515,482 bytes sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec`) and the measured result of tier `compiler-lifetime-rc-scratch` (stage 3b RC phase-local scratch tuples). The `compiler-lifetime-elab-structures` record below is historical parent baseline evidence; its parent-on-child-source figures are not reused as this tier's fresh measurement. This tier implements stage 3b only: one RC phase-local owner registry in `captureRewriteDefns` (`rc.talma:40`, owner at `:52`) records each fresh `borrowEnvAdd` chain cell once (`:857`, callers `seedBorrowEnv` `:575` and `crwLetNormal` `:1532`) and each fresh `ownedTempName` (`:1360`) and `ownedTempEntry` (`:1367`) tuple once through the `litCollect` (`:1405`) and `wrapLitCall` (`:1488`) chain; `rcOwnerPush` (`:20`) records cells, `rcFreeOwnedGo` (`:24`) frees each recorded cell once by value without dereferencing fields, `rcFreeOwned` (`:31`) frees the registry final backing block and state cell, and `captureRewriteDefns` calls it after `crwDefns` and before returning (`:62`); registry net live is zero. The owner handle is threaded only through `rc.talma` internal functions (`crwDefns`, `crwTerm`, `crwTermArgs`, `crwTermArgsGo`, `crwTermCases`, `crwTermCasesGo`, `crwLetNormal`, `seedBorrowEnv`, `litCollect`, `wrapLitCall`, `ownedTempEntry`, `ownedTempName`); parent handles and name slices are borrowed; the `entries` list state/backing stays for stage 7; `litTempName`/`litTempEntry` tuples, graph arrays, buffers, and existing owners are not freed; trap paths are noreturn and need no drop. The public exports `captureRewriteDefns` and `liftLambdas` are unchanged; no primitive, intrinsic, tag, type, pass, core-IR change, recognizer, or per-call-site ownership special case is added. All other stage 3 sites (`types.talma:658 tEnvExtend`, `prelude.talma:373 lowerStringLits`, `names.talma:57-104`, `data.talma:309 expandDataDecls`) and stages 4 through 7 remain deferred with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`; `docs/OWNERSHIP_ROOT_DROP.md` and `docs/INDEX.md` are not edited. T-C3 remains `not met`; F049 and F070 remain `carried`; F098, F099, and F100 remain `open`.

| item | value |
|---|---|
| scope | current compiler lifetime, stage 3b `rc.talma:857 borrowEnvAdd` chain cells and `rc.talma:1360-1369 ownedTempName`/`ownedTempEntry` tuple cells only; fresh parent/child attribution, fixed-probe, multi-compile N=6, same-child-source self-compile, Valgrind invalid-access and full-leak summaries, fire-on-fault arms for F049/F070/T-C3 |
| parent commit and tier | `5fe462e30ee8497d203afaced56edb7871a7e4b6`, tier `compiler-lifetime-elab-structures` |
| parent source | `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; parent `current/lib/cmp/rc.talma` sha256 `bd232a85d6dfe710c345373be7196ae72f85b893b435b6820fc46b45b421b8ba` (121,969 bytes); parent `current/lib/cmp/elab.talma` sha256 `7de042175474c50ed772ffa27dfe17ddaa0041ed2b472a7e160c54e826608d16`; parent `current/lib/cmp/emit.talma` sha256 `f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70`; parent `current/lib/cmp/loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11`; parent driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` |
| child source | `current/lib/cmp/rc.talma` sha256 `2dd6f7cc7e5c014794550943e9c0cd2674957522f2415ca43c65f9db25c95b46` (123,703 bytes); `current/src/compiler.talma`, `current/lib/cmp/elab.talma`, `current/lib/cmp/emit.talma`, `current/lib/cmp/loader.talma`, and `tests/fixtures/current/multi_compile_driver.talma` hashes unchanged; public `captureRewriteDefns` and `liftLambdas` exports unchanged |
| child seed | `current/frozen.clif` 2,517,853 bytes sha256 `0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca` |
| parent seed | 2,515,482 bytes sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec` |
| fixed point | `clif_A == clif_B == clif_C == current/frozen.clif` (2,517,853 bytes, sha256 `0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca`) |
| mechanism | RC phase-local owner registry: `captureRewriteDefns` creates `owner = (listNew 16)` at `rc.talma:52`; `rcOwnerPush` (`:20`) records each fresh `borrowEnvAdd`, `ownedTempName`, and `ownedTempEntry` cell once; `rcFreeOwnedGo` (`:24`) frees each recorded cell once by value; `rcFreeOwned` (`:31`) frees final backing then state cell at `:62`. Parent/name slices are borrowed; registry net live zero. |
| destination | source in `current/lib/cmp/rc.talma`; general destination remains typed core-IR ownership/borrow analysis between elaboration and RC/drop insertion above `cmp/emit` |
| shape and size change | `borrowEnvAdd` cell stays 24 bytes / 3 fields, `ownedTempName` 16 bytes / 2 fields, `ownedTempEntry` 32 bytes / 4 fields; activeCell stays 16 bytes / 2 fields; internal helper signatures gain the owner handle only inside `rc.talma`; `rc.talma` grows 121,969 to 123,703 bytes (+1,734) |
| boundary | stage 3b cells only; borrowed parent/name slices not freed; `litTempName`/`litTempEntry` tuples, graph cells, list state/backing (stage 7), graph arrays (stage 6), buffers (stage 4), loader records, output buffer, and cw cell keep existing owners; trap paths noreturn; leak closure normal-completing paths only |
| scratch workspace | `/tmp/talma-rcscratch` (parent materialized from `tier/compiler-lifetime-elab-structures` as `/tmp/talma-rcscratch/parent`; instruments and builds outside repository) |
| host and conditions | `hakim-linux`, Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, cc (Solus) 15.2.1 20260604, Valgrind 3.28.1, Python 3.14.11, 2027-01-02 UTC; normal compiles capped at `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`; multi-compile and Valgrind capped at 32 GB AS |
| instruments | `LD_PRELOAD` libc `malloc`/`free` interposer from `tests/fixtures/compiler-lifetime/interposer.c` (sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`; built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), `nm -n` return-address attribution, Valgrind 3.28.1 `--leak-check=no` and `--leak-check=full --show-leak-kinds=all`, deterministic Callgrind `Ir` engine gate |
| findings and targets | F049 `carried`; F070 `carried`; T-C3 `not met`; F098 `open`; F099 `open`; F100 `open`; stage 3b measured only; no target marked `met` |

### Build and fixed-point commands

Parent materialized with `git archive tier/compiler-lifetime-elab-structures current stdlib benchmarks/workloads tests/fixtures/current | tar -x -C /tmp/talma-rcscratch/parent`; parent seed 2,515,482 bytes sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec`; parent compiler built from parent seed with `assembler/target/release/talma_assembler` and `cc`, binary sha256 `43936c066355a57584babac8b793d75c8aeacac29b99b016def11a23e5d520f9`, object `.text` 553,263 bytes. The parent compiler emitted `clif_A` from edited `current/src/compiler.talma` with relative `-I current/lib`; `clif_A` 2,517,853 bytes sha256 `0c27e679f9207f69430dd6343d1d7263dbece0cf2f958ceed4685012bc399eca` was written to `current/frozen.clif`, assembled and linked to child compiler (binary sha256 `a18048cd227be3f3d7875230cda062ba0f357164913bea031cefdbf9822ec013`, object `.text` 554,535 bytes). Child emitted `clif_B` and `clif_C` from same source with `-I current/lib`; `clif_A == clif_B == clif_C == current/frozen.clif`. Parent and child self-compile on the same child source both emit the seed byte-for-byte. `current/src/compiler.talma`, `current/lib/cmp/elab.talma`, `current/lib/cmp/emit.talma`, `current/lib/cmp/loader.talma`, and driver source are byte-identical to parent.

### Fixed probe

`tests/fixtures/current/k14_select_probe.talma` compiled with relative `-I current/lib`; both compilers emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`. Run 1 values shown; second run per side recorded identical allocation and output fields.

| metric | parent | child | delta |
|---|---:|---:|---:|
| malloc | 9,496 | 9,498 | +2 |
| free | 774 | 776 | +2 |
| live blocks | 8,722 | 8,722 | 0 |
| requested bytes | 485,712 | 485,864 | +152 |
| freed requested bytes | 173,008 | 173,160 | +152 |
| live requested bytes | 312,704 | 312,704 | 0 |
| peak live requested bytes | 427,912 | 427,912 | 0 |

Attribution (`nm -n`, one return address per `malloc`): both sides retain only excluded `D$$cmp_2frc$$crwTermArgs` 143/2,672 and zero live `borrowEnvAdd`, `ownedTempEntry`, or `ownedTempName`. The requested delta +152 and freed delta +152 are one registry `listNew 16` (state 24 plus initial backing 128); child malloc/free delta +2/+2; registry net live zero. The fixed-probe live counts stay 8,722 / 312,704 and the residual emit/raw-scratch frontier stays 373 blocks / 9,320 bytes; F099's `fnTableNew` 1/16 and the 24-byte sub-bucket excess remain open and unmodified.

### Positive fixture

`tests/fixtures/rc-scratch/positive.talma` exercises borrow-classified tracked `Box` parameters and a `TLet` alias (`borrowEnvAdd` 5/120) and one fresh owned producer passed to a borrow-classified parameter (`ownedTempEntry` 1/32, `ownedTempName` 1/16); parent interposer live 3,630 blocks / 133,000 bytes to child 3,623 / 132,832 (exact 7 cells / 168 bytes; parent malloc 4,029 free 399 requested 232,688 freed 99,688 peak 210,544; child malloc 4,031 free 408 requested 232,840 freed 100,008 peak 210,376; zero invalid/double free; two runs per side identical). Child CLIF equals parent CLIF (7,704 bytes sha256 `7402fda6d797ba3eddaed38877f75c8b686648cee77eec18348d4243327add81`), expected stdout `rc scratch ok\n`, exit 0; `tests/fixtures/rc-scratch/error.talma` gives exit 1 and `unbound variable` diagnostic parity.

### Self-compile on the same child source

Both compilers compiled `current/src/compiler.talma` with relative `-I current/lib` under the recorded interposer and caps, two runs per side. Pre-edit parent baseline on the unedited current source measured 1,316,320 blocks / 49,791,312 bytes (malloc 1,447,297 free 130,977 requested 69,910,392 freed 20,119,080 peak 58,133,992), output 2,515,482 bytes sha256 `70de460c...`; its fresh `nm -n` target attribution is `borrowEnvAdd` 259/6,216, `ownedTempEntry` 54/1,728, `ownedTempName` 54/864 = 367/8,808, matching the design recorded buckets exactly. Editing `rc.talma` raises the parent-on-edited-source total to 1,318,048 / 49,858,056, a source delta of +1,728 / +66,744 (RC-attributed `crwTermArgs` +16 / +984; non-RC +1,712 / +65,760), with target attribution unchanged. Run 1 edited-source values shown.

| metric | parent (edited source) | child | delta |
|---|---:|---:|---:|
| malloc count | 1,449,215 | 1,449,222 | +7 |
| free count | 131,167 | 131,541 | +374 |
| live blocks | 1,318,048 | 1,317,681 | -367 |
| requested bytes | 69,985,472 | 69,993,560 | +8,088 |
| freed requested bytes | 20,127,416 | 20,144,312 | +16,896 |
| live requested bytes | 49,858,056 | 49,849,248 | -8,808 |
| peak live requested bytes | 58,200,912 | 58,192,104 | -8,808 |

Attribution (`nm -n`, one return address per `malloc`): the measured live delta is exactly `borrowEnvAdd` parent 259/6,216 to child 0, `ownedTempEntry` parent 54/1,728 to child 0, and `ownedTempName` parent 54/864 to child 0; child target symbols are zero. The registry adds 7 mallocs / 8,088 requested bytes (state 24 plus initial backing 128 plus growth backings 256, 512, 1,024, 2,048, 4,096) and 7 frees net zero live; child free count +374 = 367 cells + 7 registry; freed requested +16,896 = 8,808 cells + 8,088 registry. Measured child equals 1,318,048 - 367 = 1,317,681 and 49,858,056 - 8,808 = 49,849,248; output is 2,517,853 bytes sha256 `0c27e679...` for both.

### Multi-compile N=6

Parent driver CLIF 2,515,741 bytes sha256 `e590386ed9121a798210cd7f7bbec6ab9924706e961469b65bfab1a672e8710c`; child driver CLIF 2,518,112 bytes sha256 `b9efa23f14f71a938180e792c53028d9ea05ce933dfef5c6cfbb766517cec4c7`. Both used fixed 33-character root, one warm-up cycle 0 plus N=6 measured cycles, `TALMA_MC_MAX_CYCLE=6`, recorded interposer. Every cycle emitted 16,491 bytes sha256 `3093e6d8...` equal to direct compile; two runs per side recorded identical allocation and output fields. Parent and child per-cycle live growth both 8,721 blocks / 312,672 bytes (delta 0 / 0); child cycle 0 live 8,727 / 411,120 and cycle 6 live 61,053 / 2,287,152, with child malloc/free overhead +2/+2 and requested +152 per cycle from the registry; live blocks, live requested bytes, and peaks rise every cycle, so T-C3 remains `not met`; no steady-state claim is made.

### Valgrind

| run | command | result |
|---|---|---|
| child fixed probe invalid access | `valgrind --leak-check=no --error-exitcode=99` on child compiler compiling `k14_select_probe.talma` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 312,704 bytes / 8,722 blocks, output 16,491 bytes sha256 `3093e6d8...` |
| child driver two cycles invalid access | same with `TALMA_MC_MAX_CYCLE=2` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 938,016 bytes / 26,163 blocks, cycles 0..2 emitted 16,491 bytes sha256 `3093e6d8...` |
| parent fixed probe full leak summary | `valgrind --leak-check=full --show-leak-kinds=all` | exit 0, in use 312,704 bytes / 8,722 blocks, definitely lost 63,536 / 2,937, indirectly lost 249,168 / 5,785, possibly lost 0, still reachable 0, suppressed 0 |
| child fixed probe full leak summary | same on child compiler | exit 0, in use 312,704 bytes / 8,722 blocks, definitely lost 63,536 / 2,937, indirectly lost 249,168 / 5,785, possibly lost 0, still reachable 0, suppressed 0 |
| child driver two cycles full leak summary | same with `TALMA_MC_MAX_CYCLE=2` | exit 0, in use 938,016 bytes / 26,163 blocks, definitely lost 190,512 / 8,808, indirectly lost 747,504 / 17,355, possibly lost 0, still reachable 0, suppressed 0 |

Definite-plus-indirect reduction from parent to child on the fixed probe is 0 bytes / 0 blocks, matching the measured live delta. Valgrind changes execution and timing. `--leak-check=no` arms cover invalid memory access only. Full summaries include remaining follow-up classes and trap-path exits; no whole-compiler leak cleanliness claim is made.

### Cost and gate summary

Engine gate command in `BENCHMARKS.md` `## compiler-lifetime-rc-scratch tier record`; all seven rows satisfy `delta * 1000 <= parent`, equal parent/child output hashes, and controlled-input output equal to child seed: controlled-input self-compile 3,730,496,617 -> 3,731,477,616 (+980,999, +0.0263%; 980,999 of 3,730,496 delta allowance); single M=250 56,182,339 -> 56,199,340 (+17,001, +0.0303%); M=500 116,860,515 -> 116,892,281 (+31,766, +0.0272%); M=1000 247,996,259 -> 248,058,255 (+61,996, +0.0250%); modules K=10 48,545,815 -> 48,563,030 (+17,215, +0.0355%); K=20 103,681,825 -> 103,714,441 (+32,616, +0.0315%); K=40 220,790,898 -> 220,854,280 (+63,382, +0.0287%). No allowance was pre-declared or added after measurement. Cost: `.text` 553,263 -> 554,535 bytes (+1,272, +0.23%), own-source source 1,171,401 -> 1,173,135 bytes (+1,734, +0.15%), own-source CLIF 2,515,482 -> 2,517,853 bytes (+2,371, +0.09%), self-compile median wall 0.210000 -> 0.210441 s (+0.21%), controlled-input self-compile median wall 0.209859 -> 0.210441 s (+0.28%), peak RSS 72,332 -> 73,892 KiB (+2.16%), source rate 5,578,100 -> 5,574,650 bytes/s, CLIF rate 11,978,486 -> 11,964,650 bytes/s. Cumulative deltas against `#114` (946,927 source, 1,951,735 CLIF, 414,631 `.text`, 0.219891 s wall, 161,332 KiB RSS): source +23.89%, CLIF +29.01%, `.text` +33.74%, wall -4.30%, RSS -54.20%; against `#110` (879,850, 1,759,195, 369,111, 0.197644, 147,060): +33.33%, +43.13%, +50.24%, +6.47%, -49.75%; against `e51451d` (1,160,006, 2,535,248, 552,399, 0.289794, 206,792): source +1.13%, CLIF -0.69%, `.text` +0.39%, wall -27.38%, RSS -64.27%. Per-tier source +0.15% and CLIF +0.09% and `e51451d`-relative source +1.13% and CLIF -0.69% stay inside the 10% per-tier and 20% cumulative cost-review triggers. `bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes in 10.8 s; runtime sources and workload CLIF are unchanged and no workload timing rows were regenerated. New `rc-scratch-lifetime` suite records 11 positive and 4 fire-on-fault arms; existing `compiler-lifetime`, `emit-lifetime`, `emit-pair-lifetime`, `raw-scratch-lifetime`, `loader-pair-lifetime`, `emit-structure-lifetime`, and `elab-scope-lifetime` suites preserve 6/6, 6/5, 6/5, 9/13, 10/4, 11/4, and 11/4 arms with provenance-only child count updates. Local gates passed: `python3 tests/structural.py` in 0 s with 21 positive / 101 fault arms, `bash assembler/check-step.sh` in 43 s, `bash platform/check-platform.sh` in 0.5 s, and `bash tests/check.sh` in 247 s with 977 positive / 631 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 787/244, strings-model 6/3; section durations structural 0 s, child-compiler-build 0 s, parent 12 s, legacy 61 s, behavior 23 s, restored 151 s, strings-model 0 s); new `rc-scratch-lifetime` suite records 11 positive / 4 fault arms in restored. PR #132 CI run `53261373487` at implementation head `fffda21c14211365f7d06bc6c15566fb744cb17f` (all green): `check` 06:39:58Z to 06:50:20Z = 622 s (10m22s; Build assembler 38 s, Assembler gate 116 s, Install Valgrind 26 s, Behavioral gate 419 s, other steps 23 s), `platform-arm64` 06:39:52Z to 06:41:26Z = 94 s (1m34s; Build assembler 18 s, Assembler gate 59 s, Platform gate 1 s, other steps 16 s); both below the 14m00s F072 warning reference, 16m00s 80% ceiling, and 15-minute platform timeout. No CI job, timeout, or assertion is changed.

## Historical compiler-lifetime-elab-structures tier record on compiler-lifetime-emit-structures

This section records the fresh parent/child compiler lifetime measurement at `68af2f86b0d035fca3054ca9f8bb1538ab4b6aed` (parent tier `compiler-lifetime-emit-structures`, annotated tag `tier/compiler-lifetime-emit-structures`, parent seed 2,512,989 bytes sha256 `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75`) and the measured result of tier `compiler-lifetime-elab-structures` (stage 3a elaboration scope chain cells). The `compiler-lifetime-emit-structures` record below is historical parent baseline evidence; its parent-on-child-source figures are not reused as this tier's fresh measurement. This tier implements stage 3a only: one per-elaboration phase-local scope owner registry in `elaborate` (`elab.talma:1051`, owner at `:1055`) records each fresh 24-byte 3-tuple `(parent, np, nl)` scope cell once through `scopeExtend` (`:104`) and `listPush`, and releases each recorded cell once by value through `scopeFreeOwnedGo`/`scopeFreeOwned` (`:109`, `:116`) before `elaborate` returns, then frees the registry final backing block and state cell; registry net live is zero. The registry handle is threaded only through `elab.talma` scope creators and helpers (`scopeFromParamsGo` `:308`, `elabExpr` `:320`, `elabForm` `:339`, `elabFormGo` `:348`, `elabLambda` `:429`, `elabLambdaRec` `:463`, `elabDestructureLet` `:498`, `destructScopeExtend` `:513`, `elabLet` `:537`, `elabIf` `:559`, `elabSwitch` `:568`, `elabCases` `:582`, `elabCasesGo` `:586`, `elabOneCase` `:595`, `matchScopeExtend` `:669`, `elabMatchArm` `:732`, `elabMatchArms` `:774`, `elabMatch` `:809`, `elabTuple` `:856`, `elabArgs` `:863`, `elabGetfield` `:872`, `elabBuiltin` `:896`, `elabCall` `:933`, `elabCallIndirectVar` `:966`, `elabDefnBody` `:1021`, `elaboratePass2` `:1068`). Parent handles and `np`/`nl` name slices are borrowed views and are not freed through scope cells; no scope handle escapes into `Term`, `Surface`, `Program`, `DefnEntry`, or returned `vt`; trap paths are noreturn and need no drop. The public `elaborate` export and 24-byte cell shape are unchanged; no primitive, intrinsic, tag, type, pass, core-IR change, recognizer, or per-call-site ownership special case is added. All other stage 3 sites (`types.talma:658 tEnvExtend`, `rc.talma:828 borrowEnvAdd`, `prelude.talma:373 lowerStringLits`, `names.talma:57-104`, `data.talma:309 expandDataDecls`, `rc.talma:1331-1339` owned-temp tuples) and stages 4 through 7 remain deferred with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`; `docs/OWNERSHIP_ROOT_DROP.md` is not edited. T-C3 remains `not met`; F049 and F070 remain `carried`; F098 remains `open`; F099 remains `open`; new F100 records the fresh scopeExtend recorded-vs-fresh attribution delta.

| item | value |
|---|---|
| scope | current compiler lifetime, stage 3a `elab.talma:97 scopeExtend` phase-local scope chain cells only (`scopeExtend`, `scopeFromParamsGo`, `elabLambda`, `elabLambdaRec`, `elabDestructureLet`, `destructScopeExtend`, `elabLet`, `matchScopeExtend`), fresh parent/child attribution, fixed-probe, multi-compile N=6, same-child-source self-compile, Valgrind invalid-access and full-leak summaries, fire-on-fault arms for F049/F070/T-C3 |
| parent commit and tier | `68af2f86b0d035fca3054ca9f8bb1538ab4b6aed`, tier `compiler-lifetime-emit-structures` |
| parent source | `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; parent `current/lib/cmp/elab.talma` sha256 `066b6dcba52770cdab1a44c2727da5b616640a9ad727c508bfd864c6a5d301a7`; parent `current/lib/cmp/emit.talma` sha256 `f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70`; parent `current/lib/cmp/loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11`; parent driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` |
| child source | `current/lib/cmp/elab.talma` sha256 `7de042175474c50ed772ffa27dfe17ddaa0041ed2b472a7e160c54e826608d16` (52,635 bytes); `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2` unchanged; `current/lib/cmp/emit.talma` sha256 `f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70` unchanged; `current/lib/cmp/loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11` unchanged; `tests/fixtures/current/multi_compile_driver.talma` sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` unchanged; public `elaborate` export unchanged |
| child seed | `current/frozen.clif` 2,515,482 bytes sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec` |
| parent seed | 2,512,989 bytes sha256 `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75` |
| fixed point | `clif_A == clif_B == clif_C == current/frozen.clif` (2,515,482 bytes, sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec`) |
| mechanism | per-elaboration scope owner registry: `elaborate` creates `owner = (listNew 16)` after pass 1 (`elab.talma:1055`); `scopeExtend` records each fresh 3-tuple cell once (`:104`); `scopeFreeOwnedGo` frees each recorded cell once by value (`:109`); `scopeFreeOwned` frees final backing then state cell (`:116`), called before `program` return (`:1057`). Parent/name slices are borrowed; registry net live zero. |
| destination | source in `current/lib/cmp/elab.talma`; general destination remains typed core-IR ownership/borrow analysis between elaboration and RC/drop insertion above `cmp/emit` |
| shape and size change | scope cell stays 24 bytes / 3 fields; internal helper signatures gain the owner handle only inside `elab.talma`; `current/src/compiler.talma`, `emit.talma`, `loader.talma`, and driver unchanged; `elab.talma` grows 50,139 to 52,635 bytes (+2,496) |
| boundary | stage 3a scope cells only; borrowed parent/name slices not freed; graph cells, list state/backing (stage 7), graphs arrays (stage 6), buffers (stage 4), loader records, output buffer, and cw cell keep existing owners; trap paths noreturn; leak closure normal-completing paths only |
| scratch workspace | `/tmp/talma-elabscope` (parent materialized from `tier/compiler-lifetime-emit-structures` as `/tmp/talma-elabscope/parent`; instruments and builds outside repository) |
| host and conditions | `hakim-linux`, Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, cc (Solus) 15.2.1 20260604, Valgrind 3.28.1, Python 3.14.11, 2027-01-02 UTC; normal compiles capped at `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`; multi-compile and Valgrind capped at 32 GB AS |
| instruments | `LD_PRELOAD` libc `malloc`/`free` interposer from `tests/fixtures/compiler-lifetime/interposer.c` (sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`; built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), `nm -n` return-address attribution, Valgrind 3.28.1 `--leak-check=no` and `--leak-check=full --show-leak-kinds=all`, deterministic Callgrind `Ir` engine gate |
| findings and targets | F049 `carried`; F070 `carried`; T-C3 `not met`; F098 `open`; F099 `open`; F100 `open`; stage 3a measured only; no target marked `met` |

### Build and fixed-point commands

Parent materialized with `git archive tier/compiler-lifetime-emit-structures current stdlib benchmarks/workloads tests/fixtures/current | tar -x -C /tmp/talma-elabscope/parent`; parent seed 2,512,989 bytes sha256 `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75`; parent compiler built from parent seed with `assembler/target/release/talma_assembler` and `cc`; binary sha256 `6f4b0136d99e845e556a56da51735ed6a64229635ba9b0645615142b32a12416`, object `.text` 552,111 bytes. The parent compiler emitted `clif_A` from edited `current/src/compiler.talma` with relative `-I current/lib`; `clif_A` 2,515,482 bytes sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec` was written to `current/frozen.clif`, assembled and linked to child compiler (`43936c066355a57584babac8b793d75c8aeacac29b99b016def11a23e5d520f9`, object `.text` 553,263 bytes). Child emitted `clif_B` and `clif_C` from same source with `-I current/lib`; `clif_A == clif_B == clif_C == current/frozen.clif`. Parent and child self-compile on the same child source both emit the seed byte-for-byte. `current/src/compiler.talma`, `current/lib/cmp/emit.talma`, `current/lib/cmp/loader.talma`, and driver source are byte-identical to parent.

### Self-compile on the same child source

Both compilers compiled `current/src/compiler.talma` with relative `-I current/lib` under the recorded interposer and caps at one normalized compiler path (`/tmp/talma-elabscope/normalized/compiler`), two runs per side; both runs emitted 2,515,482 bytes sha256 `70de460c9896a02b7ff7a6960afa5668c4b28611cd7b5406ce962872db3df3ec`, and each side recorded identical allocation totals across its two runs. Run 1 values are shown.

| metric | parent compiler | child compiler | delta |
|---|---:|---:|---:|
| malloc count | 1,447,285 | 1,447,297 | +12 |
| free count | 117,184 | 130,977 | +13,793 |
| live blocks | 1,330,101 | 1,316,320 | -13,781 |
| requested bytes | 69,648,352 | 69,910,392 | +262,040 |
| freed requested bytes | 19,526,296 | 20,119,080 | +592,784 |
| live requested bytes | 50,122,056 | 49,791,312 | -330,744 |
| peak live requested bytes | 58,464,736 | 58,133,992 | -330,744 |

Attribution (`nm -n`, one return address per `malloc`): the measured live delta is exactly `D$$cmp_2felab$$scopeExtend` parent 13,781 blocks / 330,744 bytes to child 0; no other live symbol differs on the edited child source; registry helpers have zero live. The registry adds 12 mallocs / 262,040 bytes (state 24 + backings 128 + 256 + 512 + 1,024 + 2,048 + 4,096 + 8,192 + 16,384 + 32,768 + 65,536 + 131,072) and 12 frees net zero live; child free count 130,977 = parent 117,184 + 13,781 scope cell frees + 12 registry frees; requested delta +262,040, freed requested delta +592,784 = 330,744 cells + 262,040 registry.

Self-compile source/attribution reconciliation: pre-edit parent on the unedited current source measured 1,327,995 / 50,040,328 with fresh `scopeExtend` 13,738 / 329,712; editing `elab.talma` adds parent-on-child-source source delta +2,106 / +81,728 (scope-attributed +43 / +1,032; non-scope +2,063 / +80,696), yielding parent 1,330,101 / 50,122,056 with `scopeExtend` 13,781 / 330,744. Fresh parent pre-edit `scopeExtend` 13,738 / 329,712 differs from the recorded design bucket 13,586 / 326,064 by +152 / +3,648 attribution delta at `68af2f86` (F100). Measured child equals 1,327,995 + 2,106 - 13,781 = 1,316,320 and 50,040,328 + 81,728 - 330,744 = 49,791,312. The design recorded-baseline projection after stage 3a is 1,314,409 / 49,714,264 (parent 1,327,995 minus recorded 13,586); measured child differs by +1,911 / +77,048 = source delta 2,106/81,728 minus (fresh edited scope 13,781/330,744 minus recorded bucket 13,586/326,064). The design record and F099 residual are not edited or smoothed.

### Fixed probe

`tests/fixtures/current/k14_select_probe.talma` compiled with relative `-I current/lib`; both compilers emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`. Run 1 values shown; second run per side recorded identical allocation and output fields.

| metric | parent | child | delta |
|---|---:|---:|---:|
| malloc | 9,491 | 9,496 | +5 |
| free | 694 | 774 | +80 |
| live blocks | 8,797 | 8,722 | -75 |
| requested bytes | 483,768 | 485,712 | +1,944 |
| freed requested bytes | 169,264 | 173,008 | +3,744 |
| live requested bytes | 314,504 | 312,704 | -1,800 |
| peak live requested bytes | 429,712 | 427,912 | -1,800 |

Attribution: the measured reduction is exactly 75 `D$$cmp_2felab$$scopeExtend` cells / 1,800 bytes to child scope live 0. The requested delta +1,944 is 5 registry mallocs (state 24 + backings 128 + 256 + 512 + 1,024); freed delta +3,744 is 1,800 cells + 1,944 registry; child free count 774 = parent 694 + 75 + 5; registry net live zero. The remaining residual emit/raw-scratch frontier after this tier is 373 blocks / 9,320 bytes (448 - 75; 11,120 - 1,800); F099's `fnTableNew` 1/16 and the 24-byte sub-bucket excess remain open and unmodified.

### Multi-compile N=6

Parent driver source `tests/fixtures/current/multi_compile_driver.talma` (4,129 bytes sha256 `6501b294...`) built with parent compiler/lib; child driver source unchanged built with child compiler/lib. Parent driver CLIF 2,513,248 bytes sha256 `156585d5ff75542a0aa455902bfc3ae28520120c169bcf4435a24b28fc164283`; child driver CLIF 2,515,741 bytes sha256 `e590386ed9121a798210cd7f7bbec6ab9924706e961469b65bfab1a672e8710c`. Both used fixed 33-character root `/tmp/talma-elabscope/cycles-final-parent-6`, one warm-up cycle 0 plus N=6 measured cycles, `TALMA_MC_MAX_CYCLE=6`, recorded interposer. Every cycle emitted 16,491 bytes sha256 `3093e6d8...` equal to direct compile; two runs per side recorded identical allocation and output fields (peak RSS varied at most 24 KiB parent and 224 KiB child in the collect runs). Child run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 9,495 | 768 | 8,727 | 0 | 411,120 | 0 | 427,880 | 231,884 | 0 | 0 |
| 1 | 18,990 | 1,542 | 17,448 | 8,721 | 723,792 | 312,672 | 740,552 | 232,396 | 0 | 0 |
| 2 | 28,485 | 2,316 | 26,169 | 17,442 | 1,036,464 | 625,344 | 1,053,224 | 232,652 | 0 | 0 |
| 3 | 37,980 | 3,090 | 34,890 | 26,163 | 1,349,136 | 938,016 | 1,365,896 | 233,164 | 0 | 0 |
| 4 | 47,475 | 3,864 | 43,611 | 34,884 | 1,661,808 | 1,250,688 | 1,678,568 | 233,420 | 0 | 0 |
| 5 | 56,970 | 4,638 | 52,332 | 43,605 | 1,974,480 | 1,563,360 | 1,991,240 | 233,932 | 0 | 0 |
| 6 | 66,465 | 5,412 | 61,053 | 52,326 | 2,287,152 | 1,876,032 | 2,303,912 | 234,444 | 0 | 0 |

Parent run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 9,490 | 688 | 8,802 | 0 | 412,920 | 0 | 429,680 | 232,112 | 0 | 0 |
| 1 | 18,980 | 1,382 | 17,598 | 8,796 | 727,392 | 314,472 | 744,152 | 232,624 | 0 | 0 |
| 2 | 28,470 | 2,076 | 26,394 | 17,592 | 1,041,864 | 628,944 | 1,058,624 | 232,880 | 0 | 0 |
| 3 | 37,960 | 2,770 | 35,190 | 26,388 | 1,356,336 | 943,416 | 1,373,096 | 233,392 | 0 | 0 |
| 4 | 47,450 | 3,464 | 43,986 | 35,184 | 1,670,808 | 1,257,888 | 1,687,568 | 233,904 | 0 | 0 |
| 5 | 56,940 | 4,158 | 52,782 | 43,980 | 1,985,280 | 1,572,360 | 2,002,040 | 234,160 | 0 | 0 |
| 6 | 66,430 | 4,852 | 61,578 | 52,776 | 2,299,752 | 1,886,832 | 2,316,512 | 234,672 | 0 | 0 |

Per-cycle growth drops from 8,796 blocks / 314,472 bytes to 8,721 / 312,672, reduction exactly 75 / 1,800 matching fixed probe. Child cycle 6 live 61,053 / 2,287,152 versus parent 61,578 / 2,299,752; live blocks, live requested bytes, peak requested bytes, and peak RSS rise every cycle, so `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`. T-C3 stays `not met`.

### Valgrind

| run | command | result |
|---|---|---|
| child fixed probe invalid access | `valgrind --leak-check=no --error-exitcode=99` on child compiler compiling `k14_select_probe.talma` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 312,704 bytes / 8,722 blocks, output 16,491 bytes sha256 `3093e6d8...` |
| child driver two cycles invalid access | `valgrind --leak-check=no --error-exitcode=99` with `TALMA_MC_MAX_CYCLE=2` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 938,016 bytes / 26,163 blocks, cycles 0..2 emitted 16,491 bytes sha256 `3093e6d8...` |
| parent fixed probe full leak summary | `valgrind --leak-check=full --show-leak-kinds=all` | exit 0, in use at exit 314,504 bytes / 8,797 blocks, definitely lost 64,064 bytes / 2,959 blocks, indirectly lost 250,440 bytes / 5,838 blocks, possibly lost 0, still reachable 0, suppressed 0 |
| child fixed probe full leak summary | same on child compiler | exit 0, in use at exit 312,704 bytes / 8,722 blocks, definitely lost 63,536 bytes / 2,937 blocks, indirectly lost 249,168 bytes / 5,785 blocks, possibly lost 0, still reachable 0, suppressed 0 |
| child driver two cycles full leak summary | same with `TALMA_MC_MAX_CYCLE=2` | exit 0, in use at exit 938,016 bytes / 26,163 blocks, definitely lost 190,512 bytes / 8,808 blocks, indirectly lost 747,504 bytes / 17,355 blocks, possibly lost 0, still reachable 0, suppressed 0 |

Definite-plus-indirect reduction from parent to child on the fixed probe is 1,800 bytes / 75 blocks (314,504/8,797 to 312,704/8,722), matching measured live delta. Valgrind changes execution and timing. `--leak-check=no` arms cover invalid memory access only. Full summaries include remaining follow-up classes and trap-path exits; no whole-compiler leak cleanliness claim is made.

### Cost and gate summary

Engine gate command in `BENCHMARKS.md` `## compiler-lifetime-elab-structures tier record`; all seven rows satisfy `delta * 1000 <= parent`, equal parent/child output hashes, and controlled-input output equal to child seed: controlled-input self-compile 3,718,188,445 -> 3,721,106,829 (+2,918,384, +0.0785%; 78.5% of 3,718,188 delta allowance); single M=250 56,172,894 -> 56,182,339 (+9,445, +0.0168%); M=500 116,845,406 -> 116,860,515 (+15,109, +0.0129%); M=1000 247,969,947 -> 247,996,259 (+26,312, +0.0106%); modules K=10 48,536,685 -> 48,545,815 (+9,130, +0.0188%); K=20 103,666,710 -> 103,681,825 (+15,115, +0.0146%); K=40 220,765,994 -> 220,790,898 (+24,904, +0.0113%). No allowance was pre-declared or added after measurement. Cost: `.text` 552,111 -> 553,263 bytes (+1,152, +0.21%), own-source source 1,169,663 -> 1,171,401 bytes (+1,738, +0.15%), own-source CLIF 2,512,989 -> 2,515,482 bytes (+2,493, +0.10%), self-compile median wall 0.208969 -> 0.208287 s (-0.33%), controlled-input self-compile median wall 0.208880 -> 0.208287 s (-0.28%), peak RSS 73,264 -> 73,428 KiB (+0.22%), source rate 5,597,304 -> 5,623,976 bytes/s, CLIF rate 12,025,655 -> 12,077,000 bytes/s. Cumulative deltas against `#114` (946,927 source, 1,951,735 CLIF, 414,631 `.text`, 0.219891 s wall, 161,332 KiB RSS): source +23.71%, CLIF +28.88%, `.text` +33.44%, wall -5.28%, RSS -54.49%; against `#110` (879,850, 1,759,195, 369,111, 0.197644, 147,060): +33.14%, +42.99%, +49.89%, +5.38%, -50.07%; against `e51451d` (1,160,006, 2,535,248, 552,399, 0.289794, 206,792): source +0.98%, CLIF -0.78%, `.text` +0.16%, wall -28.13%, RSS -64.49%. Per-tier source +0.15% and CLIF +0.10% and `e51451d`-relative source +0.98% and CLIF -0.78% stay inside the 10% per-tier and 20% cumulative cost-review triggers. `bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes in 11 s; runtime sources and workload CLIF are unchanged and no workload timing rows were regenerated. New `elab-scope-lifetime` suite records 11 positive and 4 fire-on-fault arms and measured 7 s isolated local; existing `compiler-lifetime`, `emit-lifetime`, `emit-pair-lifetime`, `raw-scratch-lifetime`, `loader-pair-lifetime`, and `emit-structure-lifetime` suites preserve 6/6, 6/5, 6/5, 9/13, 10/4, and 11/4 arms with provenance-only child count updates. Local `bash tests/check.sh` passed in 240 s with 966 positive / 627 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 776/240, strings-model 6/3; section durations structural 1 s, child-compiler-build 0 s, parent 11 s, legacy 61 s, behavior 23 s, restored 144 s, strings-model 0 s); `python3 tests/structural.py`, `bash assembler/check-step.sh` (43 s), and `bash platform/check-platform.sh` passed. PR #131 CI run `53256102809` at implementation head `0724686d28e8afc3f627e622a85bd7c88e24a4dd` (all green): `check` 05:47:23Z to 05:58:06Z = 643 s (10m43s; Build assembler 37 s, Assembler gate 109 s, Install Valgrind 15 s, Behavioral gate 461 s, other steps 21 s), `platform-arm64` 05:47:25Z to 05:49:55Z = 150 s (2m30s; Build assembler 33 s, Assembler gate 99 s, Platform gate 2 s, other steps 16 s); both below the 14m00s F072 warning reference, 16m00s 80% ceiling, and 15-minute platform timeout; check grew +70 s against parent #130 implementation head `53248584069` (573 s -> 643 s), within the expected +30-90 s. The follow-up record commit CI run is verified on the forge. No CI job, timeout, or assertion is changed.


## Historical compiler-lifetime-emit-structures tier record on compiler-lifetime-loader-pairs

This section records the fresh parent/child compiler lifetime measurement at `85ff5aa8891ace3e77955c0602673840c01e0769` (parent tier `compiler-lifetime-loader-pairs`, annotated tag `tier/compiler-lifetime-loader-pairs` peels to that commit, tag object `53f4435147a9989836c6772550f3a6c6626740ff`, parent seed 2,504,144 bytes sha256 `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6`) and the measured result of tier `compiler-lifetime-emit-structures` (stage 2 emit phase-local structures). The `compiler-lifetime-loader-pairs` record below is historical parent baseline evidence; its parent-on-child-source figures are not reused as this tier's fresh measurement. This tier implements stage 2 only: one per-function emit owner registry records each fresh stage 2 cell or array once and releases each recorded live handle once in `emitFreeOwned` at the end of `emitFunction`, with `emitCtx` widened from 12 to 13 fields (96 to 104 bytes). Nameref tuples are recorded in the owner registry through `namerefAdd`; env/ctx/feenv cells and all transient emit arrays are recorded in the owner registry through `emitOwnerPush`; tiny lookup pairs are recorded in the owner registry; structural analysis tuples are released once at their consumers after field extraction. Borrowed `Term`/`Type`/`FnSig`/name slices, per-function `fnRefs`/`dataRefs`/`paramSigs` list state/backing (stage 7), graph-owned arrays, output buffer, and cw cell are not freed. Stages 3 through 7 remain follow-up with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`. T-C3 remains `not met`; F049 and F070 remain `carried`; F098 remains `open`.

| item | value |
|---|---|
| scope | current compiler lifetime, stage 2 emit phase-local structures (`emit.talma` `nameref`/`namerefAdd`/`collectRefs`, `emitCtx`/`ecWithLoop`/`ecWithFeenv`, `eenvExtend`, `feenvExtend`/`feenvLookup`/`feenvNameSig`/`feenvExtendLet`, transient arrays `emitCallArgs`, `emitFunction` `rawBuf`/`widBuf`, `emitSelfJumpArgs`, `allocLoopVids`, `emitValueList`, `emitTuple` `argBuf`, `prependVidToList`, `emitCaptureValueList`, `emitClosurePtr` `argBuf`, `emitBuiltinStrCall`, tiny lookup pairs `recoverIndirectCallSig`, structural analysis tuples and the 4-tuple `k49aEmitFastRoot`), fresh parent/child attribution, fixed-probe, multi-compile N=6, self-compile, Valgrind invalid-access and full-leak summaries, fire-on-fault arms for F049/F070/T-C3 |
| parent commit and tier | `85ff5aa8891ace3e77955c0602673840c01e0769`, tier `compiler-lifetime-loader-pairs` (tag object `53f4435147a9989836c6772550f3a6c6626740ff`) |
| parent source | `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; parent `current/lib/cmp/loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11`; parent `current/lib/cmp/emit.talma` sha256 `6d855fe71d3e97870d1114e2e6883f760f994617459aa55da7809815e09e1ef9`; parent driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` |
| child source | `current/lib/cmp/emit.talma` sha256 `f31d842242489c1b1930b99d3a29c8b0996a2b1f8be4c51e4b1f8eba1fdedd70` (279,264 bytes); `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2` unchanged; `current/lib/cmp/loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11` unchanged; `tests/fixtures/current/multi_compile_driver.talma` sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` unchanged; public exports `cwBuf`, `cwMake`, `cwRelease`, `emitProgram`, `emitTargetMarker` unchanged |
| child seed | `current/frozen.clif` 2,512,989 bytes sha256 `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75` |
| parent seed | 2,504,144 bytes sha256 `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6` |
| fixed point | `clif_A == clif_B == clif_C == current/frozen.clif` (2,512,989 bytes, sha256 `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75`) |
| mechanism | per-function emit owner registry: `emitFunction` creates `owner = (listNew 16)` at `emit.talma:5951`; `emitOwnerPush` (`:16`) appends one fresh handle; `emitFreeOwned` (`:26`) walks the registry once and calls `free` on each recorded handle by value without dereferencing it, then frees the registry final backing block and state cell. `emitCtx` (`:611`) records each fresh 13-field ctx tuple (104 bytes), `eenvExtend` (`:663`) records each 4-field env tuple, `feenvExtend` (`:712`) records each 5-field feenv tuple, `feenvLookup` (`:721`) and `feenvNameSig` (`:733`) record each fresh 2-field lookup tuple, and `recoverIndirectCallSig` (`:3115`) records each fresh 2-field result tuple. `namerefAdd` (`:432`) records each fresh nameref tuple. Transient arrays are recorded in `emitCallArgs` (`:1225`), `emitValueList` (`:2371`), `emitSelfJumpArgs` (`:2844`), `emitTuple` `argBuf` (`:2336`), `emitBuiltinStrCall` (`:2476`), `emitClosurePtr` `argBuf` (`:2980`), `emitCaptureValueList` (`:3063`), `prependVidToList` (`:3211`), `allocLoopVids` (`:5794`), and `emitFunction` `rawBuf`/`widBuf` (`:5952-5957`). Structural analysis tuples are released at their consumers after field extraction (`staticGuardedCallSpec` `:1585`, `staticCallSpec` `:1931`, `staticNumAccumSpec` `:1835`, `rangeCheckInfo` `:2567`, `emitCallValue` `:2266`, `emitBuiltinDispatch`, `k49nRangeCondOk`, `k44AddInfo`, `k44FillLoopInfoInner` `:3755`, `k46StoreAddrInfo` `:4215`, `k46AppendLetBody` `:4301`, `k47mPairVarsOk` `:4485`, `k49dPairVarsOk` `:4850`, and `k49aEmitFastRoot` consumer `:5730`). |
| destination | source in `current/lib/cmp/emit.talma`; general destination for compiler-owned lifetime handling remains typed core-IR ownership/borrow analysis between elaboration and RC/drop insertion above `cmp/emit`; this tier adds no primitive, intrinsic, tag, type, compiler pass, core-IR change, recognizer, or per-call-site ownership special case |
| shape and size change | internal `emitCtx` tuple widens from 12 fields (96 bytes) to 13 fields (104 bytes) with field 12 `owner` (`ecOwner`, `emit.talma:641`); measured leaked stage-2 bytes under the removed-free mutant rise by 30 * 8 = 240 bytes on the fixed probe (247 blocks / 7,296 bytes), while the freed child live heap stays 8,797 blocks / 314,504 bytes because all ctx cells are released before exit; helper signatures `namerefAdd`, `collectRefs`/`Args`/`Cases`, `eenvExtend`, `feenvExtend`, `feenvLookup`, `collectParamSigs`/`Go`, `allocParamVids`, `bindParamVidsGo`, `bindLoopEnv`, `prependVidToList`, `allocLoopVids`, `emitCtx`, `k46EmitAppendLoop`, `k47mEmitExpectLoop`, `k49dEmitDigitLoop`, `k49rEmitRevLoop`, `k49aEmitDigitLoop`, `k49aEmitRevLoop`, and `k49aEmitFusedAppNum` change only inside `emit.talma` |
| boundary | stage 2 cells and arrays only; borrowed `Term`/`Type`/`FnSig`/name slices are not freed; per-function `fnRefs`/`dataRefs`/`paramSigs` list state/backing belong only to stage 7 and are not freed; graph-owned `Term`/`Surface`/`Type` arrays and `k44AccStepTerm`/`k44AppendArg` rewritten graph arrays are not freed; `cwMake` cell, output buffer, source buffers, and graph/loader records keep existing owners; `current/src/compiler.talma`, `current/lib/cmp/loader.talma`, and driver source are byte-identical; trap paths (`mlDie`/`lexDie` fatal exits and emitted `cwcTrap` noreturn blocks) require no owned drop; leak closure applies to normal-completing paths only |
| scratch workspace | `/tmp/talma-emitstruct` (parent materialized from `tier/compiler-lifetime-loader-pairs` as `/tmp/talma-emitstruct/parent`; instruments and builds outside the repository) |
| host and conditions | `hakim-linux`, Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, cc (Solus) 15.2.1 20260604, Valgrind 3.28.1, Python 3.14.11, 2027-01-02 UTC; compiles capped at `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`; multi-compile and Valgrind capped at 32 GB AS |
| instruments | `LD_PRELOAD` libc `malloc`/`free` interposer from `tests/fixtures/compiler-lifetime/interposer.c` (sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`; built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), `nm -n` return-address attribution, Valgrind 3.28.1 `--leak-check=no` and `--leak-check=full --show-leak-kinds=all`, deterministic Callgrind `Ir` engine gate |
| findings and targets | F049 `carried`; F070 `carried`; T-C3 `not met`; F098 `open`; stage 2 measured only; no target is marked `met` |

### Build and fixed-point commands

The parent compiler was built from the materialized parent seed (2,504,144 bytes sha256 `92be3920...`) with `assembler/target/release/talma_assembler` and `cc`; binary sha256 `5870b21d806f59efa1b48351b75b60443757827edb612c49dd158654863f024c`, object `.text` 549,975 bytes. The parent compiler emitted `clif_A` from the edited `current/src/compiler.talma` with relative `-I current/lib`; `clif_A` was written to `current/frozen.clif` (2,512,989 bytes sha256 `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75`), assembled and linked to the child compiler (assembled binary sha256 `6f4b0136d99e845e556a56da51735ed6a64229635ba9b0645615142b32a12416`; object `.text` 552,111 bytes). The child compiler emitted `clif_B` and `clif_C` from the same source with `-I current/lib`; `clif_A == clif_B == clif_C == current/frozen.clif`. The child compiler self-compile emits the same seed from both parent and child compilers on the same child source; the `emit-structure-lifetime` suite asserts this and the seed/source hashes. `current/src/compiler.talma`, `current/lib/cmp/loader.talma`, and `tests/fixtures/current/multi_compile_driver.talma` are byte-identical to the parent.

### Self-compile on the same child source

Both compilers compiled `current/src/compiler.talma` with `-I current/lib` under the recorded interposer and caps at one normalized compiler path (`/tmp/talma-emitstruct/normalized/compiler` for the child and `/tmp/talma-emitstruct/normalized/parent-compiler` for the parent), run twice per side; both runs emitted 2,512,989 bytes sha256 `beccedf54c09be83949f33d657bc9942a467d60ac48e920e1f0dce49ec3a2d75` and recorded identical allocation totals per side. Run 1 values are shown; run 2 wall time was parent 0.321484 s and child 0.317500 s (run 1 parent 0.323650 s, child 0.324688 s).

| metric | parent compiler | child compiler | delta |
|---|---:|---:|---:|
| malloc count | 1,439,461 | 1,444,924 | +5,463 |
| free count | 61,838 | 116,929 | +55,091 |
| live blocks | 1,377,623 | 1,327,995 | -49,628 |
| requested bytes | 68,548,128 | 69,553,376 | +1,005,248 |
| freed requested bytes | 17,128,496 | 19,513,048 | +2,384,552 |
| live requested bytes | 51,419,632 | 50,040,328 | -1,379,304 |
| peak live requested bytes | 59,559,560 | 58,383,264 | -1,176,296 |
| wall time (s, interposer run 1) | 0.323650 | 0.324688 | +0.001038 |

Attribution (`nm -n`, single return address per `malloc`) reconciles the measured live delta exactly: fresh parent-on-child-source emit live is 49,628 blocks / 1,379,304 bytes across `eenvExtend` 17,653/564,896, `emitCallArgs` 13,270/238,048, `emitCtx` 2,435/233,760, `nameref` 10,822/173,152, `emitFunction` 3,822/110,704, `emitSelfJumpArgs` 734/30,696, `allocLoopVids` 524/22,224, `emitValueList` 179/4,200, `emitTuple` 179/1,432, `feenvExtend` 2/80, `prependVidToList` 2/32, `feenvLookup` 2/32, `recoverIndirectCallSig` 2/32, `emitClosurePtr` 1/8, and `emitCaptureValueList` 1/8; child emit live is 0 for every emit symbol. The registry adds temporary list mallocs and frees that net to zero live and are included in the measured totals above. No non-emit live symbol differs beyond the source delta below.

Self-compile baseline provenance and design projection reconciliation. On the pre-edit current tree the fresh parent compiler measured 1,370,657 blocks / 51,158,880 bytes with fresh parent-side emit attribution 49,355 blocks / 1,371,864 bytes (`eenvExtend` 17,536/561,152, `emitCallArgs` 13,194/236,608, `emitCtx` 2,429/233,184, `nameref` 10,760/172,160, `emitFunction` 3,812/110,224, `emitSelfJumpArgs` 733/30,576, `allocLoopVids` 523/22,144, `emitValueList` 179/4,192, `emitTuple` 179/1,432, `feenvExtend` 2/80, `prependVidToList` 2/32, `feenvLookup` 2/32, `recoverIndirectCallSig` 2/32, `emitClosurePtr` 1/8, and `emitCaptureValueList` 1/8). The recorded #125 emit residual is 49,429 blocks / 1,369,512 bytes; the fresh pre-edit parent attribution differs by -74 blocks / +2,352 bytes, labeled recorded-vs-fresh attribution at `85ff5aa` rather than a measurement failure (`docs/OWNERSHIP_ROOT_DROP.md` already labels that self bucket recorded/derived, not freshly measured at `a989c8d`). Editing `emit.talma` adds source delta 6,966 blocks / 260,752 bytes to the parent-on-child-source total (1,377,623 - 1,370,657; 51,419,632 - 51,158,880), of which +273 blocks / +7,440 bytes are emit-attributed source delta (`eenvExtend` +117/3,744, `emitCallArgs` +76/1,440, `emitCtx` +6/576, `nameref` +62/992, `emitFunction` +10/480, `emitSelfJumpArgs` +1/120, `allocLoopVids` +1/80, `emitValueList` 0/+8) and +6,693 blocks / +253,312 bytes are non-emit graph/list/other source growth. The exact child equality is 1,370,657 + 6,966 - 49,628 = 1,327,995 blocks and 51,158,880 + 260,752 - 1,379,304 = 50,040,328 bytes with registry net live 0. The design recorded-baseline self projection after stage 2 is 1,318,530 / 49,696,144; the refreshed parent arithmetic is 1,321,228 / 49,789,368; measured child 1,327,995 / 50,040,328 equals the refreshed projection plus source delta 6,767 / 250,960 (6,966/260,752 source delta minus the 199/9,792 fresh-vs-recorded stage 2 attribution difference). The design record is not edited.

### Fixed probe

`tests/fixtures/current/k14_select_probe.talma` compiled with `-I current/lib`; both compilers emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`. Run 1 values are shown; run 2 wall time was parent 0.012974 s and child 0.015321 s (run 1 parent 0.014269 s, child 0.012375 s), and both runs per side recorded identical allocation totals.

| metric | parent | child | delta |
|---|---:|---:|---:|
| malloc | 9,432 | 9,491 | +59 |
| free | 388 | 694 | +306 |
| live blocks | 9,044 | 8,797 | -247 |
| requested bytes | 478,864 | 483,768 | +4,904 |
| freed requested bytes | 157,304 | 169,264 | +11,960 |
| live requested bytes | 321,560 | 314,504 | -7,056 |
| peak live requested bytes | 436,376 | 429,712 | -6,664 |
| wall time (s, interposer run 1) | 0.014269 | 0.012375 | -0.001894 |

Attribution: the measured reduction is exactly the 247 stage 2 cells / 7,056 bytes (`emitCtx` 30/2,880, `eenvExtend` 78/2,496, `nameref` 37/592, `emitFunction` 58/544, `emitCallArgs` 42/496, `allocLoopVids` 1/24, `emitSelfJumpArgs` 1/24), matching the refreshed parent 9,044 / 321,560 and derived projection 247 / 7,056 and projected remaining 8,797 / 314,504. Child emit live after release is 0 for every emit symbol. The requested delta +4,904 is 59 registry mallocs / 4,664 bytes (29 per-function owner lists: 29 * (128 + 24) = 4,408 plus one 256-byte growth backing) plus 240 bytes from widening the 30 `emitCtx` cells from 96 to 104 bytes. The freed requested delta +11,960 is 7,296 new-size stage 2 frees (7,056 + 240) plus 4,664 registry frees; child free count includes 247 stage 2 frees plus 59 registry frees (388 + 247 + 59 = 694); registry net live is 0. The `emitCtx` widening does not change child live because all ctx cells are freed; it changes the removed-free mutant leak by +240 bytes to 247 blocks / 7,296 bytes.

The frontier residual class after stage 1 is 695 blocks / 18,176 bytes; stage 2 removes 247 / 7,056 and leaves 448 blocks / 11,120 bytes for stages 3 and 6. Fresh parent probe attribution lists stage 3 sub-buckets `tEnvExtend` 150/4,800, `scopeExtend` 75/1,800, `lowerStringLits` 1/16, `expandDataDeclsGo` 1/16 (227/6,632, equal to the recorded stage 3 sub-bucket sum) and graph/other raw sub-buckets `crwTermArgs` 143/2,672, `param` 74/1,776, `inlineRewriteArgsScan` 4/64, `fnTableNew` 1/16 (222/4,528). The fresh non-stage-2 residual total is 449 blocks / 11,160 bytes, 1 block / 40 bytes above the 448/11,120 frontier residual: `fnTableNew` 1/16 is not in the design residual sub-buckets and the recorded 24-byte sub-bucket excess remains unresolved; neither is assigned to stage 2 or freed by this tier.

### Multi-compile N=6

Parent driver source `tests/fixtures/current/multi_compile_driver.talma` (4,129 bytes sha256 `6501b294...`) was built by the parent compiler with parent lib; child driver source (unchanged 4,129 bytes sha256 `6501b294...`) was built by the child compiler with child lib. Driver CLIF: parent 2,504,403 bytes sha256 `971b205daa4123ed0ae7bcc8226d97b1b433396bb38748063369c71f05a202b5`; child 2,513,248 bytes sha256 `156585d5ff75542a0aa455902bfc3ae28520120c169bcf4435a24b28fc164283`. Both used the fixed 33-character root `/tmp/talma-emitstruct/mc33cycles`, one warm-up cycle 0 plus N=6 measured cycles, `TALMA_MC_MAX_CYCLE=6`, and the recorded interposer. Every cycle emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, equal to direct compile; two runs per side recorded identical allocation and output fields (peak RSS varied at most 4 KiB parent and 436 KiB child in the collect run).

Child run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 9,490 | 688 | 8,802 | 0 | 412,920 | 0 | 429,680 | 232,092 | 0 | 0 |
| 1 | 18,980 | 1,382 | 17,598 | 8,796 | 727,392 | 314,472 | 744,152 | 232,604 | 0 | 0 |
| 2 | 28,470 | 2,076 | 26,394 | 17,592 | 1,041,864 | 628,944 | 1,058,624 | 232,860 | 0 | 0 |
| 3 | 37,960 | 2,770 | 35,190 | 26,388 | 1,356,336 | 943,416 | 1,373,096 | 233,372 | 0 | 0 |
| 4 | 47,450 | 3,464 | 43,986 | 35,184 | 1,670,808 | 1,257,888 | 1,687,568 | 233,884 | 0 | 0 |
| 5 | 56,940 | 4,158 | 52,782 | 43,980 | 1,985,280 | 1,572,360 | 2,002,040 | 234,140 | 0 | 0 |
| 6 | 66,430 | 4,852 | 61,578 | 52,776 | 2,299,752 | 1,886,832 | 2,316,512 | 234,652 | 0 | 0 |

Parent run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 9,431 | 382 | 9,049 | 0 | 419,976 | 0 | 436,344 | 231,860 | 0 | 0 |
| 1 | 18,862 | 770 | 18,092 | 9,043 | 741,504 | 321,528 | 757,872 | 232,372 | 0 | 0 |
| 2 | 28,293 | 1,158 | 27,135 | 18,086 | 1,063,032 | 643,056 | 1,079,400 | 232,628 | 0 | 0 |
| 3 | 37,724 | 1,546 | 36,178 | 27,129 | 1,384,560 | 964,584 | 1,400,928 | 233,140 | 0 | 0 |
| 4 | 47,155 | 1,934 | 45,221 | 36,172 | 1,706,088 | 1,286,112 | 1,722,456 | 233,652 | 0 | 0 |
| 5 | 56,586 | 2,322 | 54,264 | 45,215 | 2,027,616 | 1,607,640 | 2,043,984 | 233,908 | 0 | 0 |
| 6 | 66,017 | 2,710 | 63,307 | 54,258 | 2,349,144 | 1,929,168 | 2,365,512 | 234,420 | 0 | 0 |

Per-cycle growth drops from 9,043 blocks / 321,528 bytes to 8,796 blocks / 314,472 bytes, a reduction of exactly 247 blocks / 7,056 bytes matching the stage 2 cells and the derived per-cycle projection 247 / 7,056 and projected remaining 8,796 / 314,472. Child cycle 6 live is 61,578 blocks / 2,299,752 bytes versus parent 63,307 / 2,349,144; live blocks, live requested bytes, and peaks rise on every cycle, so `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`. T-C3 stays `not met`.

### Valgrind

| run | command | result |
|---|---|---|
| child fixed probe invalid access | `valgrind --leak-check=no --error-exitcode=99` on child compiler compiling `k14_select_probe.talma` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 314,504 bytes / 8,797 blocks, output 16,491 bytes sha256 `3093e6d8...` |
| child driver two cycles invalid access | `valgrind --leak-check=no --error-exitcode=99` with `TALMA_MC_MAX_CYCLE=2` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 943,416 bytes / 26,388 blocks, cycles 0..2 emitted 16,491 bytes sha256 `3093e6d8...` |
| parent fixed probe full leak summary | `valgrind --leak-check=full --show-leak-kinds=all` | exit 0, in use at exit 321,560 bytes / 9,044 blocks, definitely lost 66,640 bytes / 3,026 blocks, indirectly lost 254,920 bytes / 6,018 blocks, possibly lost 0, still reachable 0, suppressed 0 |
| child fixed probe full leak summary | same on child compiler | exit 0, in use at exit 314,504 bytes / 8,797 blocks, definitely lost 64,064 bytes / 2,959 blocks, indirectly lost 250,440 bytes / 5,838 blocks, possibly lost 0, still reachable 0, suppressed 0 |
| child driver two cycles full leak summary | same with `TALMA_MC_MAX_CYCLE=2` | exit 0, in use at exit 943,416 bytes / 26,388 blocks, definitely lost 192,096 bytes / 8,874 blocks, indirectly lost 751,320 bytes / 17,514 blocks, possibly lost 0, still reachable 0, suppressed 0 |

Definite-plus-indirect leak reduction from parent to child on the fixed probe is 7,056 bytes / 247 blocks (321,560/9,044 to 314,504/8,797), matching the measured live delta. Valgrind changes execution and timing. The `--leak-check=no` arms cover invalid memory access only. The `--leak-check=full` summaries report remaining retained allocations from the follow-up classes and trap-path exits; they do not assert whole-compiler leak cleanliness, and no such claim is made.

### Cost and gate summary

Engine gate `bash benchmarks/compiler/run.sh --seed current/frozen.clif --src current/src/compiler.talma --lib current/lib --parent-seed /tmp/talma-emitstruct/parent/current/frozen.clif --parent-src current/src/compiler.talma --parent-lib /tmp/talma-emitstruct/parent/current/lib --asm assembler/target/release/talma_assembler --parent-asm assembler/target/release/talma_assembler` passed all seven `Ir` rows with `delta * 1000 <= parent`, equal parent/child output hashes, and controlled-input output equal to the child seed: controlled-input self-compile 3,704,166,613 -> 3,707,612,542 (+3,445,929, +0.0930%); single M=250 56,150,455 -> 56,172,894 (+22,439, +0.0400%); M=500 116,802,440 -> 116,845,406 (+42,966, +0.0368%); M=1000 247,885,924 -> 247,969,947 (+84,023, +0.0339%); modules K=10 48,510,690 -> 48,536,685 (+25,995, +0.0536%); K=20 103,614,210 -> 103,666,710 (+52,500, +0.0507%); K=40 220,660,641 -> 220,765,994 (+105,353, +0.0477%). No allowance was pre-declared or added after measurement; the largest row is controlled-input self-compile at 3,445,929 of the 3,704,166 delta allowance (93.0% of the allowance, passing). Cost: `.text` 549,975 -> 552,111 bytes (+2,136, +0.39%), own-source source 1,164,922 -> 1,169,663 bytes (+4,741, +0.41%), own-source CLIF 2,504,144 -> 2,512,989 bytes (+8,845, +0.35%), self-compile median wall 0.206641 -> 0.208871 s (+1.08%), controlled-input self-compile median wall 0.207828 -> 0.208871 s (+0.50%), peak RSS 74,684 -> 74,200 KiB (-0.65%), source rate 5,637,419 -> 5,599,930 bytes/s, CLIF rate 12,118,331 -> 12,031,297 bytes/s. Cumulative deltas against `#114` (946,927 source, 1,951,735 CLIF, 414,631 `.text`, 0.219891 s wall, 161,332 KiB RSS): source +23.52%, CLIF +28.76%, `.text` +33.16%, wall -5.01%, RSS -54.01%; against `#110` (879,850, 1,759,195, 369,111, 0.197644, 147,060): +32.94%, +42.85%, +49.58%, +5.68%, -49.54%; against `e51451d` (1,160,006, 2,535,248, 552,399, 0.289794, 206,792): source +0.83%, CLIF -0.88%, `.text` -0.05%, wall -27.92%, RSS -64.12%. Per-tier source +0.41% and CLIF +0.35% growth and `e51451d`-relative source +0.83% and CLIF -0.88% growth stay inside the 10% per-tier and 20% cumulative cost-review triggers. `bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes in 10.8 s; runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record and no workload timing rows were regenerated. The new `emit-structure-lifetime` suite records 11 positive and 4 fire-on-fault arms and measured 6.36 s isolated local; its structural-consumer regression arm compiles `h2-num-inline/num_accum_positive.talma` with zero live emit symbols and `vector_fill/vec_c13_k300.talma` with only stage 6 graph-owned `k44AccStepTerm` 1/16 and `k44AppendArg` 1/32 live. Existing `compiler-lifetime`, `emit-lifetime`, `emit-pair-lifetime`, `raw-scratch-lifetime`, and `loader-pair-lifetime` suites keep 6/6, 6/5, 6/5, 9/13, and 10/4 arms with provenance-only child-count updates (fixed probe 8,797 / 314,504; per-cycle growth 8,796 / 314,472; fault deltas preserved; positive cumulative reductions updated for the stage 2 child baseline). Local `bash tests/check.sh` passed in 231 s with 955 positive / 623 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 765/236, strings-model 6/3; section durations structural 0 s, child-compiler-build 0 s, parent 11 s, legacy 61 s, behavior 23 s, restored 136 s, strings-model 0 s); `python3 tests/structural.py`, `bash assembler/check-step.sh` (43 s), and `bash platform/check-platform.sh` (0.5 s) passed. Parent tier #129 CI run `53238466494` at head `65d2ff7a63ebe725fcf0c6170190a64946660f85` recorded `check` 712 s (11m52s; Build assembler 46 s, Assembler gate 140 s, Install Valgrind 12 s, Behavioral gate 492 s, other steps 22 s) and `platform-arm64` 94 s (1m34s), both below the 14m00s F072 warning reference, 16m00s 80% ceiling, and 15-minute platform timeout; no CI job, timeout, or assertion is changed. PR #130 CI run `53248584069` at head `6668a04ebe5dcccc06556589b34f1480a6cfa6bd` (all green): `check` 04:31:57Z to 04:41:30Z = 573 s (9m33s; Build assembler 38 s, Assembler gate 111 s, Install Valgrind 18 s, Behavioral gate 384 s, other steps 22 s), `platform-arm64` 04:31:52Z to 04:34:39Z = 167 s (2m47s; Build assembler 36 s, Assembler gate 112 s, Platform gate 2 s, other steps 17 s); both below the 14m00s F072 warning reference, 16m00s 80% ceiling, and 15-minute platform timeout. The follow-up record commit's own CI run is verified on the forge.

## Historical compiler-lifetime-loader-pairs tier record on compiler-lifetime-raw-scratch

This section records the fresh parent/child compiler lifetime measurement at `5935f349227a60e7081857078d7cbdcac941c692` (parent tier `compiler-lifetime-raw-scratch`, annotated tag `tier/compiler-lifetime-raw-scratch` resolving to `a989c8d1bcdf778486118ff3a7ba567ee844dac4`, parent seed 2,501,041 bytes sha256 `fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3`) and the measured result of tier `compiler-lifetime-loader-pairs` (stage 1 loader environment pair cells). The `compiler-lifetime-raw-scratch` record below is historical parent baseline evidence; its parent-on-child-source figures are not reused as this tier's fresh measurement. This tier implements stage 1 only: loader module-rewrite environment pair cells released once through a phase-local pair owner registry on normal-completing paths. Stages 2 through 7 remain follow-up with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`. T-C3 remains `not met` and F049/F070 remain `carried`.

| item | value |
|---|---|
| scope | current compiler lifetime, stage 1 loader environment pair cells (`mlEnvAdd`, `mlTypeParamEnvGo`, `mlPair` pair creation through `mlRewriteParams`, `mlTypeParamEnvList`, `mlPushCopy`), fresh parent/child attribution, fixed-probe, multi-compile N=6, self-compile, Valgrind invalid-access and full-leak summaries, fire-on-fault arms for F049/F070/T-C3 |
| parent commit and tier | `a989c8d1bcdf778486118ff3a7ba567ee844dac4`, tier `compiler-lifetime-raw-scratch` |
| parent source | `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; parent `current/lib/cmp/loader.talma` sha256 `86dc2578f454f24f5b49c4a7d8ab0bf06f66908830a5899997f635b6ffe71b02`; parent driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` |
| child source | `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2` unchanged; `current/lib/cmp/loader.talma` sha256 `6a0817f621320f88a63334257951c25b3d6f360617d735bb6a371f3f21d71d11` (113,397 bytes); `tests/fixtures/current/multi_compile_driver.talma` sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` unchanged |
| child seed | `current/frozen.clif` 2,504,144 bytes sha256 `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6` |
| parent seed | 2,501,041 bytes sha256 `fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3` |
| fixed point | `clif_A == clif_B == clif_C == current/frozen.clif` (2,504,144 bytes, sha256 `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6`) |
| mechanism | phase-local module-rewrite pair owner registry created in `mlLoadProgram` before `mlCollectExternsAll` and threaded through extern and module rewriting; `mlEnvAddPair` records each fresh pair from `mlEnvAdd` and `mlTypeParamEnvGo` once in a `listNew 16` registry; copied env lists hold borrowed pair handles; `mlFreeEnvPairsList` frees each recorded pair cell once by index without reading pair fields or walking copied env lists after `mlRewriteAllModules` and before `mlValidateRootMain` and `mlLoadProgram` return, then frees registry backing and state |
| destination | source in `current/lib/cmp/loader.talma`; general destination for compiler-owned lifetime handling remains typed core-IR ownership/borrow analysis between elaboration and RC/drop insertion above `cmp/emit`; this tier adds no primitive, intrinsic, tag, type, compiler pass, core-IR change, recognizer, or per-call-site ownership special case |
| boundary | stage 1 pair cells only; pair fields are unowned source slices and are not freed; no pair handle escapes into returned forms, `Surface`, `Term`, or `Program`; copied env lists hold borrowed pair handles and release never walks copied lists; env list state/backing belongs only to stage 7; loader records and CLI/root/localAll pairs untouched; public `mlLoadProgram`/`mlFreeOutputBuffer`/`mlFreeSourceBuffers` exports unchanged; `current/src/compiler.talma` and `tests/fixtures/current/multi_compile_driver.talma` byte-identical; trap paths (`mlDie`/`lexDie` fatal exits) are noreturn and require no owned drop; leak closure applies to normal-completing paths only |
| scratch workspace | `/tmp/talma-loaderpairs` (parent materialized from `tier/compiler-lifetime-raw-scratch` as `/tmp/talma-loaderpairs/rs-parent`; instruments and builds outside the repository) |
| host and conditions | `hakim-linux`, Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, cc (Solus) 15.2.1 20260604, Valgrind 3.28.1, Python 3.14.11, 2027-01-02 UTC; compiles capped at `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`; multi-compile and Valgrind capped at 32 GB AS |
| instruments | `LD_PRELOAD` libc `malloc`/`free` interposer from `tests/fixtures/raw-scratch/interposer.c` (sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`; built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), `nm -n` return-address attribution, Valgrind 3.28.1 `--leak-check=no` and `--leak-check=full --show-leak-kinds=all`, deterministic Callgrind `Ir` engine gate |
| findings and targets | F049 `carried`; F070 `carried`; T-C3 `not met`; stage 1 measured only; no target is marked `met` |

### Build and fixed-point commands

The parent compiler was built from the materialized parent seed (2,501,041 bytes sha256 `fa89062b...`) with `assembler/target/release/talma_assembler` and `cc`; binary sha256 `cab88eebd65b000ff1824cfcd69e39b9e38f718f57482e5059d99f582ff84df2`, object `.text` 548,975 bytes. The parent compiler emitted `clif_A` from the edited `current/src/compiler.talma` with relative `-I current/lib`; `clif_A` was written to `current/frozen.clif` (2,504,144 bytes sha256 `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6`), assembled and linked to the child compiler (binary sha256 `5870b21d806f59efa1b48351b75b60443757827edb612c49dd158654863f024c`; object `.text` 549,975 bytes). The child compiler emitted `clif_B` and `clif_C` from the same source with `-I current/lib`; `clif_A == clif_B == clif_C == current/frozen.clif`. The child compiler self-compile emits the same seed from both parent and child compilers on the same child source; the `loader-pair-lifetime` suite asserts this and the seed/source hashes. `current/src/compiler.talma` and `tests/fixtures/current/multi_compile_driver.talma` are byte-identical to the parent.

### Self-compile on the same child source

Both compilers compiled `current/src/compiler.talma` with `-I current/lib` under the recorded interposer and caps at one normalized compiler path (`/tmp/talma-loaderpairs/normalized/compiler`), run twice per side; both runs emitted 2,504,144 bytes sha256 `92be39208a4b82d03f5b701026efe3d75e31cabf234503ed5f00b517879015c6` and recorded identical allocation totals per side. Run 1 values are shown; run 2 wall time and peak RSS are parent 0.325041 s / 305,512 KiB and child 0.321760 s / 305,076 KiB.

| metric | parent compiler | child compiler | delta |
|---|---:|---:|---:|
| malloc count | 1,432,240 | 1,432,252 | +12 |
| free count | 48,945 | 61,595 | +12,650 |
| live blocks | 1,383,295 | 1,370,657 | -12,638 |
| requested bytes | 68,017,560 | 68,279,600 | +262,040 |
| freed requested bytes | 16,656,472 | 17,120,720 | +464,248 |
| live requested bytes | 51,361,088 | 51,158,880 | -202,208 |
| peak live requested bytes | 59,505,904 | 59,303,696 | -202,208 |
| peak RSS (KiB, interposer run) | 306,036 | 305,184 | -852 |
| wall time (s, interposer run) | 0.326313 | 0.325431 | -0.000882 |

Attribution (`nm -n`, single return address per `malloc`) reconciles the measured live delta exactly: `D$$cmp_2floader$$mlPair` live 12,638 blocks / 202,208 bytes in parent to 0 in child, difference 12,638 blocks / 202,208 bytes; registry net live is 0. The registry adds temporary list mallocs and frees that net to zero live and are included in the measured totals above. No other live symbol differs between the two reports.

Self-compile baseline provenance and design projection reconciliation. On the pre-edit current tree the parent compiler measured 1,380,960 blocks / 51,272,856 bytes, 45 blocks / 1,536 bytes below the recorded #126 self figure 1,381,005 / 51,274,392. Restoring the removed `(extern "free" ((p ptr)) ptr)` line in a scratch copy of `current/lib/cmp/elab.talma` (50,897 to 50,927 bytes) reproduces 1,381,005 / 51,274,392 exactly with byte-identical seed `fa89062b...`; the recorded #126 self figure predates that line removal and is a provenance offset in the historical record, not a measurement failure. Fresh `nm -n` loader pair attribution is 12,592 blocks / 201,472 bytes on the pre-edit current tree (12,593 / 201,488 with the elab line restored) and 12,638 / 202,208 on the edited child source, against the design recorded/derived projection 13,046 / 208,736. The gap is labeled derived-bucket vs fresh source-read attribution: the 45 / 1,536 elab extern contribution is a separate self-total provenance offset, the edited loader source adds 46 pair cells, and `docs/OWNERSHIP_ROOT_DROP.md` already labels that self bucket recorded/derived, not freshly measured at `a989c8d`. The design self-bucket correction is tracked for a later docs increment and `docs/OWNERSHIP_ROOT_DROP.md` is not edited.

### Fixed probe

`tests/fixtures/current/k14_select_probe.talma` compiled with `-I current/lib` at the normalized compiler path; both compilers emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`. Run 1 values are shown; run 2 wall time and peak RSS are parent 0.017037 s / 232,104 KiB and child 0.015941 s / 232,220 KiB, and both runs per side recorded identical allocation totals.

| metric | parent | child | delta |
|---|---:|---:|---:|
| malloc | 9,428 | 9,432 | +4 |
| free | 332 | 388 | +56 |
| live blocks | 9,096 | 9,044 | -52 |
| requested bytes | 477,944 | 478,864 | +920 |
| freed requested bytes | 155,552 | 157,304 | +1,752 |
| live requested bytes | 322,392 | 321,560 | -832 |
| peak live requested bytes | 437,208 | 436,376 | -832 |
| peak RSS (KiB, interposer run) | 232,380 | 232,204 | -176 |
| wall time (s, interposer run) | 0.013982 | 0.013851 | -0.000131 |

Attribution: the measured reduction is exactly the 52 loader environment pair cells / 832 bytes (52 sixteen-byte pair cells), matching the derived probe projection 52 / 832 and projected remaining 9,044 / 321,560. The registry net live is 0; it adds 4 mallocs / 920 requested bytes (initial backing 128, state 24, growth backing 256 and 512) and 4 frees, so child free count includes 52 pair frees plus 4 registry frees.

### Multi-compile N=6

Parent driver source `tests/fixtures/current/multi_compile_driver.talma` at the parent tier (4,129 bytes sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046`) was built by the parent compiler with parent lib; child driver source (unchanged, 4,129 bytes sha256 `6501b294...`) was built by the child compiler with child lib. Driver CLIF: parent 2,501,300 bytes sha256 `0625d0216d9f8730f23c367810a6363a6de667dabfb9f239382d105183784575`; child 2,504,403 bytes sha256 `971b205daa4123ed0ae7bcc8226d97b1b433396bb38748063369c71f05a202b5`. Both used the fixed 33-character root `/tmp/talma-loaderpairs/mc33cycles`, one warm-up cycle 0 plus N=6 measured cycles, `TALMA_MC_MAX_CYCLE=6`, and the recorded interposer. Every cycle emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, equal to direct compile; two runs per side recorded identical allocation and output fields (peak RSS varied at most 1,020 KiB parent and 548 KiB child).

Child run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 9,431 | 382 | 9,049 | 0 | 419,976 | 0 | 436,344 | 232,156 | 0 | 0 |
| 1 | 18,862 | 770 | 18,092 | 9,043 | 741,504 | 321,528 | 757,872 | 232,668 | 0 | 0 |
| 2 | 28,293 | 1,158 | 27,135 | 18,086 | 1,063,032 | 643,056 | 1,079,400 | 232,924 | 0 | 0 |
| 3 | 37,724 | 1,546 | 36,178 | 27,129 | 1,384,560 | 964,584 | 1,400,928 | 233,436 | 0 | 0 |
| 4 | 47,155 | 1,934 | 45,221 | 36,172 | 1,706,088 | 1,286,112 | 1,722,456 | 233,948 | 0 | 0 |
| 5 | 56,586 | 2,322 | 54,264 | 45,215 | 2,027,616 | 1,607,640 | 2,043,984 | 234,204 | 0 | 0 |
| 6 | 66,017 | 2,710 | 63,307 | 54,258 | 2,349,144 | 1,929,168 | 2,365,512 | 234,716 | 0 | 0 |

Parent run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 9,427 | 326 | 9,101 | 0 | 420,808 | 0 | 437,176 | 232,128 | 0 | 0 |
| 1 | 18,854 | 658 | 18,196 | 9,095 | 743,168 | 322,360 | 759,536 | 232,640 | 0 | 0 |
| 2 | 28,281 | 990 | 27,291 | 18,190 | 1,065,528 | 644,720 | 1,081,896 | 232,896 | 0 | 0 |
| 3 | 37,708 | 1,322 | 36,386 | 27,285 | 1,387,888 | 967,080 | 1,404,256 | 233,408 | 0 | 0 |
| 4 | 47,135 | 1,654 | 45,481 | 36,380 | 1,710,248 | 1,289,440 | 1,726,616 | 233,920 | 0 | 0 |
| 5 | 56,562 | 1,986 | 54,576 | 45,475 | 2,032,608 | 1,611,800 | 2,048,976 | 234,176 | 0 | 0 |
| 6 | 65,989 | 2,318 | 63,671 | 54,570 | 2,354,968 | 1,934,160 | 2,371,336 | 234,688 | 0 | 0 |

Per-cycle growth drops from 9,095 blocks / 322,360 bytes to 9,043 blocks / 321,528 bytes, a reduction of exactly 52 blocks / 832 bytes matching the 52 loader environment pair cells and matching the derived per-cycle projection 52 / 832 and projected remaining 9,043 / 321,528. Child cycle 6 live is 63,307 blocks / 2,349,144 bytes versus parent 63,671 / 2,354,968; live blocks, live requested bytes, and peaks rise on every cycle, so `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`. T-C3 stays `not met`.

### Valgrind

| run | command | result |
|---|---|---|
| child fixed probe invalid access | `valgrind --leak-check=no --error-exitcode=99` on child compiler compiling `k14_select_probe.talma` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 321,560 bytes / 9,044 blocks, output 16,491 bytes sha256 `3093e6d8...` |
| child driver two cycles invalid access | `valgrind --leak-check=no --error-exitcode=99` with `TALMA_MC_MAX_CYCLE=2` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 964,584 bytes / 27,129 blocks, cycles 0..2 emitted 16,491 bytes sha256 `3093e6d8...` |
| parent fixed probe full leak summary | `valgrind --leak-check=full --show-leak-kinds=all` (no error-exitcode) | exit 0, in use at exit 322,392 bytes / 9,096 blocks, definitely lost 66,640 bytes / 3,026 blocks, indirectly lost 255,752 bytes / 6,070 blocks, possibly lost 0, still reachable 0, suppressed 0 |
| child fixed probe full leak summary | same on child compiler | exit 0, in use at exit 321,560 bytes / 9,044 blocks, definitely lost 66,640 bytes / 3,026 blocks, indirectly lost 254,920 bytes / 6,018 blocks, possibly lost 0, still reachable 0, suppressed 0 |
| child driver two cycles full leak summary | same with `TALMA_MC_MAX_CYCLE=2` | exit 0, in use at exit 964,584 bytes / 27,129 blocks, definitely lost 199,824 bytes / 9,075 blocks, indirectly lost 764,760 bytes / 18,054 blocks, possibly lost 0, still reachable 0, suppressed 0 |

Definite-plus-indirect leak reduction from parent to child on the fixed probe is 832 bytes / 52 blocks, matching the measured live delta. Valgrind changes execution and timing. The `--leak-check=no` arms cover invalid memory access only. The `--leak-check=full` summaries report remaining retained allocations from the follow-up classes and trap-path exits; they do not assert whole-compiler leak cleanliness, and no such claim is made.

### Cost and gate summary

Engine gate `bash benchmarks/compiler/run.sh` with parent args from materialized `tier/compiler-lifetime-raw-scratch` passed all seven `Ir` rows with equal output hashes and controlled-input output equal to the child seed: controlled-input self-compile 3,684,248,607 -> 3,686,050,891 (+1,802,284, +0.0489%); single M=250 56,115,486 -> 56,150,455 (+34,969, +0.0623%); M=500 116,734,273 -> 116,802,440 (+68,167, +0.0584%); M=1000 247,752,581 -> 247,885,924 (+133,343, +0.0538%); modules K=10 48,466,462 -> 48,510,690 (+44,228, +0.0913%); K=20 103,530,130 -> 103,614,210 (+84,080, +0.0812%); K=40 220,522,732 -> 220,660,641 (+137,909, +0.0625%). No allowance was pre-declared or added after measurement. Cost: `.text` 548,975 -> 549,975 bytes (+1,000, +0.18%), own-source source 1,161,356 -> 1,164,922 bytes (+3,566, +0.31%), own-source CLIF 2,501,041 -> 2,504,144 bytes (+3,103, +0.12%), self-compile median wall 0.207102 -> 0.207126 s (+0.01%), controlled-input self-compile median wall 0.208110 -> 0.207126 s (-0.47%), peak RSS 75,704 -> 74,648 KiB (-1.39%), source rate 5,581,805 -> 5,624,219 bytes/s, CLIF rate 12,020,710 -> 12,089,955 bytes/s. Cumulative deltas against `#114` (946,927 source, 1,951,735 CLIF, 414,631 `.text`, 0.219891 s wall, 161,332 KiB RSS): source +23.02%, CLIF +28.30%, `.text` +32.64%, wall -5.81%, RSS -53.73%; against `#110` (879,850, 1,759,195, 369,111, 0.197644, 147,060): +32.40%, +42.35%, +49.00%, +4.80%, -49.24%; against `e51451d` (1,160,006, 2,535,248, 552,399, 0.289794, 206,792): source +0.42%, CLIF -1.23%, `.text` -0.44%, wall -28.53%, RSS -63.90%. Per-tier source +0.31% and CLIF +0.12% growth and `e51451d`-relative source +0.42% and CLIF -1.23% growth stay inside the 10% per-tier and 20% cumulative cost-review triggers. `bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes in 11 s; runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record and no workload timing rows were regenerated. The new `loader-pair-lifetime` suite records 10 positive and 4 fire-on-fault arms and measured 6.23 s isolated local; existing `compiler-lifetime`, `emit-lifetime`, `emit-pair-lifetime`, and `raw-scratch-lifetime` suites keep 6/6, 6/5, 6/5, and 9/13 arms with provenance-only child-count updates (fixed probe 9,096 / 322,392 to 9,044 / 321,560; per-cycle growth 9,095 / 322,360 to 9,043 / 321,528; fault deltas preserved). Local `bash tests/check.sh` passed in 224 s with 944 positive / 619 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 754/232, strings-model 6/3; section durations structural 0 s, child-compiler-build 0 s, parent 12 s, legacy 60 s, behavior 23 s, restored 129 s, strings-model 0 s); `python3 tests/structural.py`, `bash assembler/check-step.sh` (43 s), and `bash platform/check-platform.sh` passed.. PR #129 CI run `53238466494` at head `65d2ff7a63ebe725fcf0c6170190a64946660f85` (all green): `check` 02:53:28Z to 03:05:20Z = 712 s (11m52s; Build assembler 46 s, Assembler gate 140 s, Install Valgrind 12 s, Behavioral gate 492 s, other steps 22 s), `platform-arm64` 02:53:30Z to 02:55:04Z = 94 s (1m34s); both below the 14m00s F072 warning reference and 16m00s 80% ceiling. The follow-up record commit's own CI run is verified on the forge.. F049 and F070 remain `carried`; T-C3 remains `not met`. Falsifier: fixed-point divergence, parent/child output or CLIF difference, any engine row over `delta * 1000 <= parent`, fixed-probe/per-cycle/self reduction differing from loader `mlPair` attribution plus registry/source delta, Valgrind invalid access/double free or leak-arm failure, a whole-compiler leak claim from `--leak-check=no`, or a fire-on-fault arm failing or accepted.

### Remaining stages after this tier

Stages 2 through 7 from `docs/OWNERSHIP_ROOT_DROP.md` are not implemented in this tier and keep owner `next compiler lifetime release tier` with trigger `next architect dispatch based on the refreshed profile`: stage 2 emit phase-local structures; stage 3 other phase-local raw scratch; stage 4 buffer state and final backing; stage 5 leaf ADT cells; stage 6 remaining non-leaf ADT graph cells and graph-owned raw scratch; stage 7 list state and final backing. `docs/OWNERSHIP_ROOT_DROP.md` remains the fixed design contract and is not edited; the design self-bucket correction (recorded/derived 13,046 / 208,736 versus fresh source-read attribution 12,592 / 201,472 pre-edit and 12,638 / 202,208 edited) is tracked as a deferred docs finding for a later docs increment. `docs/INDEX.md` stays unchanged.

## Historical compiler-lifetime-raw-scratch tier record on compiler-lifetime-emit-pairs

This section records the fresh parent/child compiler lifetime baseline at `3e1b3ca63f4d6be5c4185e9d756d8ad39010073b` (parent tier `compiler-lifetime-emit-pairs`, annotated tag `tier/compiler-lifetime-emit-pairs`, parent seed 2,505,962 bytes sha256 `4b01aa50ac8920f0978c500fdc7044881bd963b86d63d158fed309d521d6cf93`) and the measured parent/child result of tier `compiler-lifetime-raw-scratch` (candidate-3 subset: literal-lowering state cell, RC scratch return collapse, unroll leaf-table free, elab header/match/name helper collapse). The `compiler-lifetime-emit-pairs` record below is historical parent baseline evidence; its parent-on-child-source figures are not reused as this tier's fresh parent-on-child-source measurement. This tier measures only the admitted four-mechanism raw-scratch subset; retained arrays and cells owned by Term/Type/Program graphs, lexical scope/env/borrow-env chains, synthesized-name pairs, tiny literal-temp and data-expansion pairs, and candidates 4 through 7 remain recorded follow-up. T-C3 remains `not met` and F049/F070 remain `carried`.

| item | value |
|---|---|
| scope | current compiler lifetime, candidate-3 subset (prelude literal-lowering state cell and `externName` handle, RC scratch return/accumulator collapse, unroll leaf-table free, elab header/match/name helper collapse), fresh parent/child attribution, fixed-probe, multi-compile N=6, Valgrind invalid-access and full-leak summaries for F049/F070/T-C3 |
| parent commit and tier | `3e1b3ca63f4d6be5c4185e9d756d8ad39010073b`, tier `compiler-lifetime-emit-pairs` |
| parent source | `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; parent `current/lib/cmp/emit.talma` sha256 `6d855fe71d3e97870d1114e2e6883f760f994617459aa55da7809815e09e1ef9`; parent driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` |
| child source | `current/lib/cmp/rc.talma` sha256 `bd232a85d6dfe710c345373be7196ae72f85b893b435b6820fc46b45b421b8ba`; `current/lib/cmp/prelude.talma` sha256 `3e26d44a541222c9de59fbdc972decb0e9ec0d6dc9f54d2c539175b0e6b14bef`; `current/lib/cmp/unroll.talma` sha256 `f5ebe7b46039aad51e34fe2e85a0296eb8e7bb0717c28163f988265b1f334382`; `current/lib/cmp/elab.talma` sha256 `066b6dcba52770cdab1a44c2727da5b616640a9ad727c508bfd864c6a5d301a7`; `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2` unchanged; `current/lib/cmp/emit.talma` sha256 `6d855fe71d3e97870d1114e2e6883f760f994617459aa55da7809815e09e1ef9` unchanged; `tests/fixtures/current/multi_compile_driver.talma` sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` unchanged |
| child seed | `current/frozen.clif` 2,501,041 bytes sha256 `fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3` |
| parent seed | 2,505,962 bytes sha256 `4b01aa50ac8920f0978c500fdc7044881bd963b86d63d158fed309d521d6cf93` |
| fixed point | `clif_A == clif_B == clif_C == current/frozen.clif` (2,501,041 bytes, sha256 `fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3`) |
| mechanism | prelude `lowerStringLits` allocates one single-owner mutable 32-byte state cell (`out-forms` at +0, flag at +8, counter at +16, data-tbl at +24), mutated in place by `lowerStringLitsGo`/`lowerExpr`/`lowerExprList`/`lowerStrNode`/`lslFreshName` and freed once after reading output/flag; `externName` returns the `SString` handle or 0; `crwTerm`/`crwLetNormal` write result type into the pass-local scratch slot at `activeCell+8` (widen existing single-owner `activeCell` from 8 to 16 bytes; `aliasMode` stays at +0; existing single free at pass end) and return the rewritten Term scalar, `m2Decide` writes the alias-safe flag into the scratch slot and returns the new value scalar, and every site loads the slot immediately before any later writer; `collectLambdas`/`collectLambdasArgs`/`collectLambdasCases`/`liftWalkDefns` mutate stable `fns`/`defns` handles and return 0; `litCollect` mutates `outArgs` in place and returns entries; `wrapLitCall` returns the Term scalar; `inlineLeafCalls` frees the `leafTableBuild` table once on both empty and non-empty return paths; `collectHeader`/`collectHeaderGo`/`elaboratePass1` mutate stable `fnTbl`/`dataTbl` handles and return 0; `elaborate` uses `fnTableNew`/`listNew 16` handles directly; `elabMatchArms` returns the default body scalar and mutates `cases` in place; `gensymName`/`lambdaName` return the name buffer handle and callers read `bufData`/`bufLen` |
| destination | source in `current/lib/cmp/rc.talma`, `current/lib/cmp/prelude.talma`, `current/lib/cmp/unroll.talma`, and `current/lib/cmp/elab.talma`; general destination for compiler-owned lifetime handling remains the typed core-IR ownership/borrow analysis between elaboration and RC/drop insertion above `cmp/emit`; this tier adds no primitive, intrinsic, tag, type, compiler pass, core-IR change, recognizer, or per-call-site ownership special case |
| boundary | admitted four-mechanism candidate-3 raw-scratch subset only; public `lowerStringLits`/`captureRewriteDefns`/`liftLambdas`/`inlineLeafCalls`/`unrollDefns`/`elaborate` signatures unchanged; `current/src/compiler.talma` and `tests/fixtures/current/multi_compile_driver.talma` byte-identical; retained arrays/cells owned by Term/Type/Program graphs (`crwTermArgs`, `buildDropCall`, `incIfBorrow`, `tailMoveParam`, `wrapRcIncTerm`, `parseFnTypeForm`, `buildMatchBinds`, `emitTagReadTerm`, `substArgs`, `inlineRewriteArgsScan`, `inlineRewriteCasesScan`, `fnSigToFnType`, `param`, `caseCell`, `fnTableNew`), lexical scope/env/borrow-env chains (`scopeExtend`, `tEnvExtend`, `borrowEnvAdd`), synthesized-name pairs (`synth*Name`), tiny literal-temp/data-expansion pairs (`ownedTempEntry`, `ownedTempName`, `expandVariant`/`expandDataVariants`/`expandDataDeclsGo`), `current/lib/cmp/names.talma`, `current/lib/cmp/types.talma`, `current/lib/cmp/data.talma`, `current/lib/cmp/loader.talma`, `current/lib/cmp/mono.talma`, `current/lib/cmp/reuse.talma`, and `current/lib/cmp/bounds.talma` unchanged; trap paths (`lexDie`/fatal exits) require no owned drop; leak closure is claimed only for normal-completing paths |
| scratch workspace | `/tmp/talma-rawscratch` (parent materialized from `tier/compiler-lifetime-emit-pairs`; instruments and builds outside the repository) |
| host and conditions | `hakim-linux`, Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, cc (Solus) 15.2.1 20260604, Valgrind 3.28.1, Python 3.14.11, 2027-01-01 UTC; compiles capped at `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`; multi-compile and Valgrind capped at 32 GB AS |
| instruments | `LD_PRELOAD` libc `malloc`/`free` interposer copied byte-identically to `tests/fixtures/raw-scratch/interposer.c` (sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`; built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), `nm -n` return-address attribution, Valgrind 3.28.1 `--leak-check=no` and `--leak-check=full --show-leak-kinds=all`, deterministic Callgrind `Ir` engine gate |
| findings and targets | F049 `carried`; F070 `carried`; T-C3 `not met`; candidate 3 measured only for the four-mechanism raw-scratch subset; no target is marked `met` |

### Build and fixed-point commands

The parent compiler was built from the parent seed (2,505,962 bytes sha256 `4b01aa50...`) with `assembler/target/release/talma_assembler` (sha256 `ecdc90405b5d68b3f68a2446a33e508d9e678c0eb2be3719f5f05ccd12fb1223`) and `cc`; binary sha256 `724b2bc9527c894abd0102c6ad100d600320d67047116a2858d1b9a95eb72564` (session-built; parent seed sha256 is the load-bearing provenance). The parent compiler emitted `clif_A` from the edited `current/src/compiler.talma` with `-I current/lib`; `clif_A` was written to `current/frozen.clif` (2,501,041 bytes sha256 `fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3`), assembled and linked to the child compiler (binary sha256 `275ccf02eafa5b857a8135eb3abf97d5bb34df42abe7017cb91e942ecba27a7a`; object `.text` 548,975 bytes). The child compiler emitted `clif_B` and `clif_C` from the same source with `-I current/lib`; `clif_A == clif_B == clif_C == current/frozen.clif`. Parent and child emitted byte-identical CLIF for `tests/fixtures/raw-scratch/positive.talma` (stdout `raw-scratch ok\n`, exit 0), `tests/fixtures/raw-scratch/no_leaf.talma` (stdout `no leaf ok\n`, exit 0), `tests/fixtures/emit-lifetime/emit_pair_positive.talma`, `tests/fixtures/emit-lifetime/emit_positive.talma`, the fixed probe (16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`), and passed all five-workload raw/safe parity checks at all three sizes. The unused `(extern "free" ((p ptr)) ptr)` declaration formerly at `current/lib/cmp/elab.talma` line 9 was removed; the parent compiler re-emitted `clif_A` byte-identical to `current/frozen.clif` (sha256 `fa89062b...`), and no engine, lifetime, Valgrind, or fixture measurement changed; `current/lib/cmp/elab.talma` sha256 changed from `56a2d4923f4c5759dcc931a5a2f96d517569f1b25c1b9547e0b8fdafb0785a31` to `066b6dcba52770cdab1a44c2727da5b616640a9ad727c508bfd864c6a5d301a7`, own-source source bytes changed 1,161,409 -> 1,161,356 (-53), and source rate changed 5,582,060 -> 5,581,805 bytes/s.

### Self-compile on the same child source

Both compilers compiled `current/src/compiler.talma` with `-I current/lib` under the recorded interposer and caps at one normalized compiler path (`/tmp/talma-rawscratch/normalized/compiler`), run twice per side; both runs emitted 2,501,041 bytes sha256 `fa89062b...` and recorded identical allocation totals per side. Run 1 values are shown; run 2 wall time and peak RSS are parent 0.358303 s / 316,168 KiB and child 0.395566 s / 304,248 KiB.

| metric | parent compiler | child compiler | delta |
|---|---:|---:|---:|
| malloc count | 1,754,754 | 1,429,859 | -324,895 |
| free count | 48,851 | 48,854 | +3 |
| live blocks | 1,705,903 | 1,381,005 | -324,898 |
| requested bytes | 73,322,560 | 67,926,488 | -5,396,072 |
| freed requested bytes | 16,520,928 | 16,652,096 | +131,168 |
| live requested bytes | 56,801,632 | 51,274,392 | -5,527,240 |
| peak live requested bytes | 64,947,856 | 59,420,616 | -5,527,240 |
| peak RSS (KiB, interposer run) | 314,888 | 304,584 | -10,304 |
| wall time (s, interposer run) | 0.360046 | 0.388750 | +0.028704 |

Attribution (`nm -n`, single return address per `malloc`) reconciles exactly to the measured live delta of 324,898 blocks / 5,527,240 bytes. The four admitted mechanisms account for 324,897 blocks / 5,527,200 bytes on the fresh child source: prelude 130,704 / 2,128,112 (`lowerExpr` 78,260/1,252,160, `lowerExprList` 31,677/506,832, `externName` 18,464/295,424, `lowerStringLitsGo` 2,303/73,680, `lowerStringLits` net 0 blocks/+16 bytes from parent 1/32 to child 1/16 residual final return pair); rc 191,428 / 3,223,776 (`crwTerm` 68,613/1,097,808, `collectLambdas` 44,890/718,240, `collectLambdasArgs` 24,460/391,360, `wrapLitCall` 20,116/482,784, `litCollect` 19,311/308,976, `m2Decide` 6,918/110,688, `crwLetNormal` 6,918/110,688, `collectLambdasCases` 201/3,216, `liftWalkDefns` 1/16); elab 2,764 / 44,224 (`collectHeaderGo` 2,321/37,136, `gensymName` 255/4,080, `elabMatchArms` 186/2,976, `elaboratePass1` 1/16, `lambdaName` 1/16); unroll 1 / 131,088 (`leafTableBuild`). One additional live `Program` cell (1 block / 40 bytes) is released by the child compiler binary: both binaries allocate five `Program` cells, parent `v$$cmp_2ftypes$$Program` SITE_LIVE is 5/200 bytes and child 4/160; the child seed `%D$$cmp_2funroll$$inlineLeafCalls` block2 calls `%talmaDropT$$cmp_2ftypes$$Program` (`fn8`/`v22`; `current/frozen.clif` around lines 5995 and 6021) on input `prog` after constructing the new `Program` and freeing `tbl`, while the parent seed block2 has no such call; a gdb break on `talmaDropT$$cmp_2ftypes$$Program` hits only in the child binary with stack `inlineLeafCalls` <- `main`; `talmaDropT$$cmp_2ftypes$$Program` only decrements RC and frees the 40-byte `Program` cell (its fields are i64 handles copied into the new `Program`). This is a compiler-inserted RC drop caused by the new source shape in `inlineLeafCalls` (let `result` plus `free tbl` before returning `result`), a fifth automatic release that is not one of the four chartered mechanisms and not a hand-written free. Safety condition: the input `Program` is consumed on the non-empty path and is not reused; a caller retaining it would have a use-after-free; compiler `main` and the driver do not use the input after `inlineLeafCalls`, and Valgrind `--leak-check=no` probe and driver runs report zero invalid accesses. The fresh four-mechanism self reduction is 70.80% / 64.62% of the recorded pre-edit measured candidate-3 raw-scratch self bucket (458,865 blocks / 8,553,816 bytes) and 19.05% / 9.73% of current parent live; it is a candidate-3 subset only.

### Fixed probe

`tests/fixtures/current/k14_select_probe.talma` compiled with `-I current/lib` at the normalized compiler path; both compilers emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`. Run 1 values are shown; run 2 wall time and peak RSS are parent 0.015322 s / 232,200 KiB and child 0.015831 s / 231,852 KiB, and both runs per side recorded identical allocation totals.

| metric | parent | child | delta |
|---|---:|---:|---:|
| malloc | 11,516 | 9,428 | -2,088 |
| free | 329 | 332 | +3 |
| live blocks | 11,187 | 9,096 | -2,091 |
| requested bytes | 512,968 | 477,944 | -35,024 |
| freed requested bytes | 151,360 | 155,552 | +4,192 |
| live requested bytes | 361,608 | 322,392 | -39,216 |
| peak live requested bytes | 476,424 | 437,208 | -39,216 |
| peak RSS (KiB, interposer run) | 232,200 | 232,348 | +148 |
| wall time (s, interposer run) | 0.014856 | 0.016880 | +0.002024 |

Attribution on the probe reconciles exactly to the measured 2,091 blocks / 39,216 bytes delta: the four admitted mechanisms account for 2,090 blocks / 39,176 bytes (prelude 849/14,000: `externName` 274/4,384, `lowerExpr` 382/6,112, `lowerExprList` 167/2,672, `lowerStringLitsGo` 26/816, `lowerStringLits` net 0/+16 from 1/32 to 1/16; rc 1,205/20,504: `crwTerm` 428/6,848, `collectLambdas` 248/3,968, `collectLambdasArgs` 152/2,432, `wrapLitCall` 153/3,672, `litCollect` 141/2,256, `m2Decide` 41/656, `crwLetNormal` 41/656, `collectLambdasCases` 0, `liftWalkDefns` 1/16; elab 35/560: `collectHeaderGo` 34/544, `elaboratePass1` 1/16; unroll 1/4,112: `leafTableBuild`) plus the same 1 block / 40 bytes compiler-inserted RC drop of the consumed input `Program` in `inlineLeafCalls` (fifth automatic release; see self-compile attribution). Against the recorded pre-edit measured candidate-3 probe bucket (2,539 blocks / 50,336 bytes), the four mechanisms are 82.32% / 77.83%. Probe child residual in touched modules: `prelude.lowerStringLits` final return pair 1/16, `rc.crwTermArgs` 143/2,672 (retained array class), `elab.scopeExtend` 75/1,800 (scope chain), `unroll.inlineRewriteArgsScan` 4/64 (retained scan).

### Multi-compile N=6

Parent driver source `tests/fixtures/current/multi_compile_driver.talma` at the parent tier (4,129 bytes sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046`) was built by the parent compiler with parent lib; child driver source (unchanged, 4,129 bytes sha256 `6501b294...`) was built by the child compiler with child lib. Driver CLIF: parent 2,506,221 bytes sha256 `950c24162e852c8f58b746f6101627af6288e7bb6cc4cd28d977d855ce63505d`; child 2,501,300 bytes sha256 `0625d0216d9f8730f23c367810a6363a6de667dabfb9f239382d105183784575`. Both used the fixed normalized driver path `/tmp/talma-rawscratch/normalized/mc-driver`, one warm-up cycle 0 plus N=6 measured cycles, `TALMA_MC_MAX_CYCLE=6`, and the recorded interposer. Every cycle emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, equal to direct compile; two runs per side recorded identical allocation and output fields, with peak RSS varying by at most 244 KiB parent and 268 KiB child.

Child run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 9,427 | 326 | 9,101 | 0 | 420,808 | 0 | 437,176 | 231,624 | 0 | 0 |
| 1 | 18,854 | 658 | 18,196 | 9,095 | 743,168 | 322,360 | 759,536 | 232,136 | 0 | 0 |
| 2 | 28,281 | 990 | 27,291 | 18,190 | 1,065,528 | 644,720 | 1,081,896 | 232,392 | 0 | 0 |
| 3 | 37,708 | 1,322 | 36,386 | 27,285 | 1,387,888 | 967,080 | 1,404,256 | 232,904 | 0 | 0 |
| 4 | 47,135 | 1,654 | 45,481 | 36,380 | 1,710,248 | 1,289,440 | 1,726,616 | 233,416 | 0 | 0 |
| 5 | 56,562 | 1,986 | 54,576 | 45,475 | 2,032,608 | 1,611,800 | 2,048,976 | 233,672 | 0 | 0 |
| 6 | 65,989 | 2,318 | 63,671 | 54,570 | 2,354,968 | 1,934,160 | 2,371,336 | 234,184 | 0 | 0 |

Parent run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 11,515 | 323 | 11,192 | 0 | 460,024 | 0 | 476,392 | 231,620 | 0 | 0 |
| 1 | 23,030 | 652 | 22,378 | 11,186 | 821,600 | 361,576 | 837,968 | 232,132 | 0 | 0 |
| 2 | 34,545 | 981 | 33,564 | 22,372 | 1,183,176 | 723,152 | 1,199,544 | 232,644 | 0 | 0 |
| 3 | 46,060 | 1,310 | 44,750 | 33,558 | 1,544,752 | 1,084,728 | 1,561,120 | 233,156 | 0 | 0 |
| 4 | 57,575 | 1,639 | 55,936 | 44,744 | 1,906,328 | 1,446,304 | 1,922,696 | 233,668 | 0 | 0 |
| 5 | 69,090 | 1,968 | 67,122 | 55,930 | 2,267,904 | 1,807,880 | 2,284,272 | 234,180 | 0 | 0 |
| 6 | 80,605 | 2,297 | 78,308 | 67,116 | 2,629,480 | 2,169,456 | 2,645,848 | 234,692 | 0 | 0 |

Per-cycle growth drops from 11,186 blocks / 361,576 bytes to 9,095 blocks / 322,360 bytes, a reduction of 2,091 blocks / 39,216 bytes (the four mechanisms 2,090 / 39,176 plus the 1 / 40 `Program` container drop). Child cycle 6 live is 63,671 blocks / 2,354,968 bytes versus parent 78,308 / 2,629,480; live blocks and live requested bytes grow on every cycle with rising peaks, so `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`. T-C3 stays `not met`.

### Valgrind

| run | command | result |
|---|---|---|
| child fixed probe invalid access | `valgrind --leak-check=no --error-exitcode=99` on child compiler compiling `k14_select_probe.talma` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 322,392 bytes / 9,096 blocks, output 16,491 bytes sha256 `3093e6d8...` |
| parent driver two cycles invalid access | `valgrind --leak-check=no --error-exitcode=99` with `TALMA_MC_MAX_CYCLE=2` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 1,084,728 bytes / 33,558 blocks |
| child driver two cycles invalid access | same on child driver | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, in use 967,080 bytes / 27,285 blocks, cycles 0..2 emitted 16,491 bytes each sha256 `3093e6d8...` |
| parent fixed probe full leak summary | `valgrind --leak-check=full --show-leak-kinds=all` (no error-exitcode) | exit 0, in use at exit 361,608 bytes / 11,187 blocks, definitely lost 97,288 bytes / 4,767 blocks, indirectly lost 264,320 bytes / 6,420 blocks, possibly lost 0, still reachable 0, suppressed 0, 1,217 error contexts |
| child fixed probe full leak summary | same on child compiler | exit 0, in use at exit 322,392 bytes / 9,096 blocks, definitely lost 66,640 bytes / 3,026 blocks, indirectly lost 255,752 bytes / 6,070 blocks, possibly lost 0, still reachable 0, suppressed 0, 902 error contexts |
| child driver two cycles full leak summary | same with `TALMA_MC_MAX_CYCLE=2` | exit 0, in use at exit 967,080 bytes / 27,285 blocks, definitely lost 199,824 bytes / 9,075 blocks, indirectly lost 767,256 bytes / 18,210 blocks, possibly lost 0, still reachable 0, suppressed 0, 901 error contexts |

Definite-plus-indirect leak reduction from parent to child on the fixed probe is 39,216 bytes / 2,091 blocks, matching the measured live delta. Valgrind changes execution and timing. The `--leak-check=no` arms cover invalid memory access only. The `--leak-check=full` summaries report remaining retained allocations from the follow-up classes and trap-path exits; they do not assert whole-compiler leak cleanliness, and no such claim is made.

### Remaining candidates after this tier

This tier is a measured candidate-3 subset only. The following classes are not changed and retain owner `next compiler lifetime release tier` with trigger `next architect dispatch based on the refreshed profile` unless another owner is named: retained arrays and cells owned by Term/Type/Program graphs (rc `crwTermArgs` 143/2,672 probe, `buildDropCall` 561/4,488 self, `incIfBorrow` 502/4,016, `tailMoveParam` 16/992, `wrapRcIncTerm` 1/8; elab `parseFnTypeForm` 2/16, `buildMatchBinds` 1,778/14,224; data `emitTagReadTerm` 372/4,464; unroll `substArgs` 2,615/31,896, `inlineRewriteArgsScan` 1,260/27,000, `inlineRewriteCasesScan` 14/1,048; types `fnSigToFnType` 3/24, `param` 13,702/328,848 self / 74/1,776 probe, `caseCell` 1,915/30,640, `fnTableNew` 1/16); lexical scope/env/borrow-env chain nodes (elab `scopeExtend` 13,586/326,064 self / 75/1,800 probe, types `tEnvExtend` 28,492/911,744 self / 150/4,800 probe, rc `borrowEnvAdd` 259/6,216 self; no ad hoc frees in this tier); synthesized-name pairs `synthTagName`/`synthDropName`/`synthCtorName`/`synthAccessorName` 47,618/761,888 self, owner `next compiler lifetime release tier that includes the names callers or a names-caller sweep`; tiny literal-temp and data-expansion pairs (rc `ownedTempEntry` 54/1,728, `ownedTempName` 54/864, data `expandVariant`/`expandDataVariants`/`expandDataDeclsGo` 67/1,072 self / 1/16 probe; `expandDataDecls` root pair consumed by `cmp/loader`); retained emitter env/ctx, `nameref` list elements, transient array buffers, tiny lookup pairs, structural tuples, and 4-tuple `k49aEmitFastRoot` from prior candidate-2b record; loader environment pair cells candidate 4 (13,046/208,736 self); raw list state/backing candidate 5 (372,294/14,527,056 self); raw buffer state/backing candidate 6 (101,534/4,406,976 self); persistent ADT graph root cells candidate 7 (719,094/28,059,896 self). The recorded candidate-3 raw-scratch bucket (pre-edit measurement 458,865 blocks / 8,553,816 bytes self and 2,539 / 50,336 probe) is reduced by this tier's four mechanisms for 324,897 / 5,527,200 self (70.80% / 64.62%) and 2,090 / 39,176 probe (82.32% / 77.83%); no target is marked `met`.

### Cost and CI gate summary

Engine gate `bash benchmarks/compiler/run.sh` with parent args from `tier/compiler-lifetime-emit-pairs` passed all seven `Ir` rows with equal output hashes and controlled-input output equal to the child seed: controlled-input self-compile 3,723,817,415 -> 3,664,371,610 (-59,445,805, -1.5964%); single M=250 57,883,726 -> 56,115,486 (-1,768,240, -3.0548%); M=500 120,187,596 -> 116,734,273 (-3,453,323, -2.8733%); M=1000 254,567,057 -> 247,752,581 (-6,814,476, -2.6769%); modules K=10 50,252,276 -> 48,466,462 (-1,785,814, -3.5537%); K=20 107,021,615 -> 103,530,130 (-3,491,485, -3.2624%); K=40 227,414,480 -> 220,522,732 (-6,891,748, -3.0305%). Cost: `.text` 550,031 -> 548,975 bytes (-1,056, -0.19%), own-source source 1,159,079 -> 1,161,356 bytes (+2,277, +0.20%), own-source CLIF 2,505,962 -> 2,501,041 bytes (-4,921, -0.20%), self-compile median wall 0.214020 -> 0.208061 s (-2.78%), controlled-input self-compile median wall 0.215074 -> 0.208061 s (-3.26%), peak RSS 85,308 -> 75,988 KiB (-10.93%), source rate 5,415,750 -> 5,581,805 bytes/s, CLIF rate 11,709,008 -> 12,020,710 bytes/s. Cumulative deltas against `#114` (946,927 source, 1,951,735 CLIF, 414,631 `.text`, 0.219891 s wall, 161,332 KiB RSS): source +22.64%, CLIF +28.14%, `.text` +32.40%, wall -5.38%, RSS -52.90%; against `#110` (879,850, 1,759,195, 369,111, 0.197644, 147,060): +31.99%, +42.17%, +48.73%, +5.27%, -48.33%; against `e51451d` (1,160,006, 2,535,248, 552,399, 0.289794, 206,792): source +0.12%, CLIF -1.35%, `.text` -0.62%, wall -28.20%, RSS -63.25%. Per-tier source +0.20% and CLIF -0.20% growth and `e51451d`-relative source +0.12% and CLIF -1.35% growth stay inside the 10% per-tier and 20% cumulative cost-review triggers. `bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes in 13.06 s; runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record and no workload timing rows were regenerated. The new `raw-scratch-lifetime` suite records 9 positive and 13 fire-on-fault arms and measured 10.42 s isolated local; the empty-path leaf-table arms force the empty predicate on `no_leaf.talma` because the unmodified compile takes the non-empty path from the injected rc prelude (unmodified empty-only free removal leaves 2,448 / 89,408 unchanged; forced-empty control 2,424 / 87,920, empty-only-free-removal mutant 2,425 / 89,984 = +1 block / +2,064 bytes, duplicated empty-path free rejected by Valgrind `Invalid free`); existing `compiler-lifetime`, `emit-lifetime`, and `emit-pair-lifetime` suites keep 6/6, 6/5, and 6/5 arms with provenance-only child count updates (fixed probe 11,187 / 361,608 to 9,096 / 322,392; per-cycle growth 11,186 / 361,576 to 9,095 / 322,360; fault deltas preserved). Local `bash tests/check.sh` passed in 221 s with 934 positive / 615 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 744/228, strings-model 6/3; section durations structural 0 s, child-compiler-build 0 s, parent 11 s, legacy 61 s, behavior 23 s, restored 125 s, strings-model 1 s). PR #126 CI run `53203505021` at head `8ef8d4f7cc36a001ca1111ee68a356c3d81e8f22` (all green): `check` 21:38:16Z to 21:46:18Z = 482 s (8m2s; Build assembler 29 s, Assembler gate 90 s, Install Valgrind 9 s, Behavioral gate 339 s, other steps 15 s), `platform-arm64` 21:38:21Z to 21:39:58Z = 97 s (1m37s); both below the 14m00s F072 warning reference and 16m00s ceiling. PR #126 CI run `53204553934` at head `d51d4c43813709e378e1025c9fcb4d9826173303` (all green): `check` 21:47:13Z to 21:59:05Z = 712 s (11m52s; Build assembler 41 s, Assembler gate 133 s, Install Valgrind 13 s, Behavioral gate 506 s, other steps 19 s), `platform-arm64` 21:47:18Z to 21:49:50Z = 152 s (2m32s); both below the 14m00s F072 warning reference and 16m00s ceiling. PR #126 CI run `53205956331` at head `4bc6cad6821e0436f085e6c7487d89b26083f027` (all green, latest reviewed head): `check` 21:59:34Z to 22:11:18Z = 704 s (11m44s; Build assembler 41 s, Assembler gate 133 s, Install Valgrind 13 s, Behavioral gate 499 s, other steps 18 s), `platform-arm64` 21:59:36Z to 22:01:04Z = 88 s (1m28s); both below the 14m00s F072 warning reference and 16m00s ceiling. The follow-up commit's own CI run is verified on the forge.

### Remaining-class ownership and root-drop record at a989c8d

The current-state design record for the remaining compiler lifetime classes is `docs/OWNERSHIP_ROOT_DROP.md`. It records the `a989c8d` frontier partition supplied by the architect dispatch, which is a recorded partition and not a new implementer measurement. F049 and F070 remain `carried`, T-C3 remains `not met`, and no release is implemented by this document update.

| recorded fixed-probe class at `a989c8d` | blocks | bytes | share of bytes |
|---|---:|---:|---:|
| persistent ADT graph cells | 5,584 | 204,912 | 63.6% |
| list state and final backing | 2,708 | 96,296 | 29.9% |
| residual emit and raw-scratch pairs | 695 | 18,176 | 5.6% |
| buffer state and final backing | 56 | 2,144 | 0.7% |
| loader environment pairs | 52 | 832 | 0.3% |
| `main` | 1 | 32 | 0.0% |
| total | 9,096 | 322,392 | 100.0% |

The recorded fixed-probe total is 9,096 blocks / 322,392 bytes, the recorded per-cycle growth is 9,095 blocks / 322,360 bytes, and the recorded self-compile total remains 1,381,005 blocks / 51,274,392 bytes from the #126 record. The six probe classes sum exactly to 9,096 blocks / 322,392 bytes with residual 0 blocks / 0 bytes (derived arithmetic).

Self-compile class buckets and the release stage split are recorded, derived, or source-read in `docs/OWNERSHIP_ROOT_DROP.md`; no fresh six-class self split was measured at `a989c8d`. The ownership graph, shared-handle rules, release order, trap-path policy, staged projections, and typed waist destination are in `docs/OWNERSHIP_ROOT_DROP.md`.

## Historical compiler-lifetime-emit-pairs tier record on compiler-lifetime-emit

Historical parent baseline evidence: this section records the refreshed compiler lifetime baseline at `f6644dbfae1ed2b68f22949d4f004eed15729d74` (parent tier `compiler-lifetime-emit`, annotated tag `tier/compiler-lifetime-emit` peels to that commit, parent seed 2,533,926 bytes sha256 `71797d8cf33b4acd350c8480c33e64e9b45ad0b6b9a82668441f3ae57f05615e`) and the measured parent/child result of tier `compiler-lifetime-emit-pairs` (candidate 2b, collapsed returned emitter pairs). The `compiler-lifetime-emit` record below is the historical parent baseline evidence; its parent-on-old-source self-compile figure is not reused as the fresh parent-on-child-source measurement. This tier covers only the transient returned `(cw, result)` and `(mutable-handle, result)` pairs in the emitter writer/counter/accumulator chain; retained env/ctx/list cells, transient array buffers, tiny lookup pairs, structural tuples, and candidates 3 through 7 remain recorded follow-up.

| item | value |
|---|---|
| scope | current compiler lifetime, candidate-2b collapsed returned-pair release, fresh parent/child attribution, fixed-probe, multi-compile N=6, Valgrind invalid-access and full-leak summaries for F049/F070/T-C3 |
| parent commit and tier | `f6644dbfae1ed2b68f22949d4f004eed15729d74`, tier `compiler-lifetime-emit` |
| parent source | `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; parent `current/lib/cmp/emit.talma` sha256 `ccb1de039e757091d63620e84114d58b9242ff0e3683b59b4390293a50a7609a`; parent driver source sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` |
| child source | `current/lib/cmp/emit.talma` sha256 `6d855fe71d3e97870d1114e2e6883f760f994617459aa55da7809815e09e1ef9`; `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; `tests/fixtures/current/multi_compile_driver.talma` sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` |
| child seed | `current/frozen.clif` 2,505,962 bytes sha256 `4b01aa50ac8920f0978c500fdc7044881bd963b86d63d158fed309d521d6cf93` |
| parent seed | 2,533,926 bytes sha256 `71797d8cf33b4acd350c8480c33e64e9b45ad0b6b9a82668441f3ae57f05615e` |
| fixed point | `clif_A == clif_B == clif_C == current/frozen.clif` (2,505,962 bytes, sha256 `4b01aa50ac8920f0978c500fdc7044881bd963b86d63d158fed309d521d6cf93`) |
| mechanism | emitter writer/counter/accumulator returns collapse to scalar or void: `cwFreshV`/`cwFreshB` return the fresh id and mutate the cw cell; writer primitives return the produced vid/buf/handle or void; `collectRefs`/`collectRefsArgs`/`collectRefsCases` mutate stable `fns`/`data` lists and return 0; `collectParamSigs`/`collectParamSigsGo` mutate `paramSigs` and return the `feenv` head; `emitFunction` allocates `rawBuf`/`widBuf` and `allocParamVids` returns `envFull`; trap arms preserve `cwcTrap` emission then return 0; `defnTakesClosureByNameGo` reads `getField de 0`/`getField de 1` directly to preserve the assembler bounded inliner hot-accessor set under its 256-site cap |
| destination | source in `current/lib/cmp/emit.talma`; general destination for compiler-owned lifetime handling remains the typed core-IR ownership/borrow analysis pass between elaboration and RC/drop insertion consumed before `cmp/emit`; this tier adds no compiler pass, primitive, intrinsic, tag, type, or core-IR change |
| boundary | returned transient `(cw, result)` and `(mutable-handle, result)` pairs in `cmp/emit` only; cw state cell and `cwRelease` root call unchanged; `current/src/compiler.talma` and `tests/fixtures/current/multi_compile_driver.talma` byte-identical; output buffer state/backing, retained env/ctx/`feenv` cells, `nameref` list elements, transient array buffers (including `rawBuf`/`widBuf` moved into `emitFunction`), tiny lookup pairs (`feenvLookup`, `recoverIndirectCallSig`, `feenvNameSig`), structural analysis tuples, the 4-tuple `k49aEmitFastRoot`, and Token/Surface/Term/Type ADT cells unchanged; public `cwMake`/`cwWithBuf`/`cwBuf`/`cwRelease`/`emitProgram`/`emitTargetMarker` signatures unchanged; traps are noreturn exits and require no owned-token drop |
| scratch workspace | `/tmp/talma-epl` (parent materialized from `tier/compiler-lifetime-emit`; instruments and builds outside the repository) |
| host and conditions | `hakim-linux`, Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, cc (Solus) 15.2.1 20260604, Valgrind 3.28.1, Python 3.14.11, 2027-01-01 UTC; compiles capped at `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`; multi-compile and Valgrind capped at 32 GB AS |
| instruments | recorded scratch `LD_PRELOAD` libc `malloc`/`free` interposer copied from `/tmp/talma-lifetime-prep/interposer.c` (sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`; built `interposer.so`), `nm -n` return-address attribution, Valgrind 3.28.1 `--leak-check=no` and `--leak-check=full --show-leak-kinds=all`, deterministic Callgrind `Ir` engine gate |
| findings and targets | F049 `carried`; F070 `carried`; T-C3 `not met`; candidate 2b measured for the collapsed returned-pair subset only; no target is marked `met` |

Counterfactual warrant for the `defnTakesClosureByNameGo` adjustment. Without-adjustment counterfactual warrant (measured on the pre-adjustment source/seed before the `defnTakesClosureByNameGo` edit; parent binary `a8ee2998...`, pre-adjustment seed sha256 `f59d6423...`): controlled-input self-compile parent 3,754,579,048 -> child 3,817,145,742, delta +62,566,694 Ir (+1.6664%, FAIL); single M=250 58,807,197 -> 58,494,700, -312,497 (-0.5314%, pass); single M=500 121,956,631 -> 122,533,320, +576,689 (+0.4729%, FAIL); single M=1000 258,027,265 -> 263,757,281, +5,730,016 (+2.2207%, FAIL); modules K=10 per=25 51,188,259 -> 50,863,250, -325,009 (-0.6349%, pass); modules K=20 per=25 108,816,872 -> 109,367,339, +550,467 (+0.5059%, FAIL); modules K=40 per=25 230,927,819 -> 236,604,704, +5,676,885 (+2.4583%, FAIL). Thus the two smaller rows passed and the other five rows failed the +0.10% allowance (`delta * 1000 <= parent`). The exact adjustment made was limited to `defnTakesClosureByNameGo` reading `(getField de 0)` and `(getField de 1)` directly in place of the synthesized accessors `(defnEntryNp de)` and `(defnEntryNl de)`; the accessors themselves and all other emitter code are unchanged. The final source with the adjustment passes all seven rows with negative deltas as recorded below.

### Build and fixed-point commands

The parent compiler was built from the parent seed (2,533,926 bytes sha256 `71797d8c...`) with `assembler/target/release/talma_assembler` and `cc`; binary sha256 `a8ee2998a0d50c210e68c8b5fb6a5f8e4b4e87b7fa35d4afc3ae1426bfee6211`. The parent compiler emitted `clif_A` from the edited `current/src/compiler.talma` with `-I current/lib`; `clif_A` was written to `current/frozen.clif` (2,505,962 bytes sha256 `4b01aa50ac8920f0978c500fdc7044881bd963b86d63d158fed309d521d6cf93`), assembled and linked to the child compiler (binary sha256 `fe591ae00cebc412b9788a415996d93c19e730eafe16984ce56c798d9bbdd284`; object `.text` 550,031 bytes). The child compiler emitted `clif_B` and `clif_C` from the same source with `-I current/lib`; `clif_A == clif_B == clif_C == current/frozen.clif`. Parent and child emitted byte-identical fixed-probe CLIF (16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`), byte-identical `tests/fixtures/emit-lifetime/emit_pair_positive.talma` CLIF (14,547 bytes sha256 `fa37933df04fb0f62a66fe1ebbb56d9917287479954469825a4095a5052e9d40`; stdout `emit pair ok\n`), and passed all five-workload raw/safe output parity and parent/child workload CLIF checks in the gate.

### Self-compile on the same new child source

Both compilers compiled `current/src/compiler.talma` with `-I current/lib` under the recorded prep interposer and caps at one normalized compiler path (`/tmp/talma-epl/normalized/compiler`), run twice per side; both runs emitted 2,505,962 bytes sha256 `4b01aa50...` and recorded identical allocation totals per side. Run 1 values are shown; run 2 wall time and peak RSS are parent 0.387441 s / 321,520 KiB and child 0.356263 s / 315,144 KiB.

| metric | parent compiler | child compiler | delta |
|---|---:|---:|---:|
| malloc count | 2,012,833 | 1,751,251 | -261,582 |
| free count | 48,822 | 48,822 | 0 |
| live blocks | 1,964,011 | 1,702,429 | -261,582 |
| requested bytes | 77,386,432 | 73,201,120 | -4,185,312 |
| freed requested bytes | 16,519,088 | 16,519,088 | 0 |
| live requested bytes | 60,867,344 | 56,682,032 | -4,185,312 |
| peak live requested bytes | 68,317,624 | 64,826,552 | -3,491,072 |
| peak RSS (KiB, interposer run) | 320,992 | 314,536 | -6,456 |
| wall time (s, interposer run) | 0.392307 | 0.363733 | -0.028574 |

Attribution (`nm -n`, single return address per `malloc`) reconciles exactly to the measured live delta: parent emit symbols 311,011 blocks / 5,554,824 bytes, child emit symbols 49,429 blocks / 1,369,512 bytes, difference 261,582 blocks / 4,185,312 bytes. The measured collapsed pair subset is 261,582 blocks / 4,185,312 bytes, matching the total live delta exactly. Largest removed parent symbols: `cwFreshV` 49,182 / 786,912; `collectRefs` 44,844 / 717,504; `emitTVarValue` 34,202 / 547,232; `cwiCoerceFromI64` 29,703 / 475,248; `collectRefsArgs` 24,411 / 390,576; `emitCallArgsGo` 13,199 / 211,184; `emitCallValueGeneric` 11,818 / 189,088; `cwiIconst` 11,045 / 176,720; `cwFreshB` 10,827 / 173,232; `allocParamVids` 7,612 / 170,368; `cwiBinop` 4,668 / 74,688; `collectParamSigsGo` 3,806 / 60,896; `cwiIcmp` 3,770 / 60,320; `cwiUnop` 3,605 / 57,680; `cwiLoadOff` 3,099 / 49,584; `bindParamVidsGo` 1,903 / 30,448; `allocRawVidsGo` 1,903 / 30,448; `emitFunction` pair 1,903 / 30,448; `emitAddrof` 1,173 / 18,768; `emitSelfJumpArgsGo` 730 / 11,680; `allocLoopVidsGo` 522 / 8,352; `emitBuiltinStore` 280 / 4,480; `emitValueIf` 263 / 4,208; `emitValueListGo` 244 / 3,904; `collectRefsCases` 201 / 3,216; `allocBlocksGo` 201 / 3,216; `emitTuple` pair 189 / 3,024; `cwiSelect` 67 / 1,072; `emitValueSwitch` 16 / 256; `emitFnRefByName` 1 / 16; `emitCaptureValueListGo` 1 / 16. Child emit residual 49,429 blocks / 1,369,512 bytes: retained env/ctx 19,901 / 792,048 (`eenvExtend` 17,474 / 559,168, `feenvExtend` 2 / 80, `emitCtx` 2,425 / 232,800); retained `nameref` list elements 10,775 / 172,400; transient array buffers 18,749 / 405,000 (`emitCallArgs` 13,199 / 235,792, `emitFunction` 3,806 / 109,472 for `rawBuf`/`widBuf`, `emitSelfJumpArgs` 730 / 30,360, `allocLoopVids` 522 / 22,032, `emitValueList` 244 / 5,344, `emitTuple` 244 / 1,952, `prependVidToList` 2 / 32, `emitCaptureValueList` 1 / 8, `emitClosurePtr` 1 / 8); tiny lookup pairs 4 / 64 (`recoverIndirectCallSig` 2 / 32, `feenvLookup` 2 / 32).

### Fixed probe

`tests/fixtures/current/k14_select_probe.talma` compiled with `-I current/lib` at the normalized compiler path; both compilers emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`. Run 1 values are shown; run 2 wall time and peak RSS are parent 0.014243 s / 231,936 KiB and child 0.015255 s / 232,068 KiB, and both runs per side recorded identical allocation totals.

| metric | parent | child | delta |
|---|---:|---:|---:|
| malloc | 13,209 | 11,516 | -1,693 |
| free | 329 | 329 | 0 |
| live blocks | 12,880 | 11,187 | -1,693 |
| requested bytes | 540,056 | 512,968 | -27,088 |
| freed requested bytes | 151,360 | 151,360 | 0 |
| live requested bytes | 388,696 | 361,608 | -27,088 |
| peak live requested bytes | 503,352 | 476,424 | -26,928 |
| peak RSS (KiB, interposer run) | 231,896 | 231,900 | +4 |
| wall time (s, interposer run) | 0.015226 | 0.015865 | +0.000639 |

Attribution: parent emit symbols 1,940 blocks / 34,144 bytes, child emit symbols 247 blocks / 7,056 bytes; reduction 1,693 blocks / 27,088 bytes equals the probe pair subset and the total live delta. Child probe emit residual: retained env/ctx 108 / 5,376, `nameref` 37 / 592, transient array buffers 102 / 1,088, tiny lookup pairs 0 / 0.

### Multi-compile N=6

Parent driver source `tests/fixtures/current/multi_compile_driver.talma` at the parent tier (4,129 bytes sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046`) was built by the parent compiler with parent lib; child driver source (unchanged, 4,129 bytes sha256 `6501b294...`) was built by the child compiler with child lib. Driver CLIF: parent 2,534,185 bytes sha256 `8f99cca4dcfb81caa983c1e2c58877724b84c0a1e997d53c4b68280750aa8055`; child 2,506,221 bytes sha256 `950c24162e852c8f58b746f6101627af6288e7bb6cc4cd28d977d855ce63505d`. Both used the fixed 33-character root path, one warm-up cycle 0 plus N=6 measured cycles, `TALMA_MC_MAX_CYCLE=6`, and the prep interposer. Every cycle emitted 16,491 bytes sha256 `3093e6d8...`, equal to direct compile; two runs per side recorded identical allocation and output fields, with peak RSS varying by at most 248 KiB parent and 240 KiB child.

Child run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 11,515 | 323 | 11,192 | 0 | 460,024 | 0 | 476,392 | 231,864 | 0 | 0 |
| 1 | 23,030 | 652 | 22,378 | 11,186 | 821,600 | 361,576 | 837,968 | 232,376 | 0 | 0 |
| 2 | 34,545 | 981 | 33,564 | 22,372 | 1,183,176 | 723,152 | 1,199,544 | 232,888 | 0 | 0 |
| 3 | 46,060 | 1,310 | 44,750 | 33,558 | 1,544,752 | 1,084,728 | 1,561,120 | 233,400 | 0 | 0 |
| 4 | 57,575 | 1,639 | 55,936 | 44,744 | 1,906,328 | 1,446,304 | 1,922,696 | 233,912 | 0 | 0 |
| 5 | 69,090 | 1,968 | 67,122 | 55,930 | 2,267,904 | 1,807,880 | 2,284,272 | 234,424 | 0 | 0 |
| 6 | 80,605 | 2,297 | 78,308 | 67,116 | 2,629,480 | 2,169,456 | 2,645,848 | 234,936 | 0 | 0 |

Parent run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 13,208 | 323 | 12,885 | 0 | 487,112 | 0 | 503,320 | 231,672 | 0 | 0 |
| 1 | 26,416 | 652 | 25,764 | 12,879 | 875,776 | 388,664 | 891,984 | 232,440 | 0 | 0 |
| 2 | 39,624 | 981 | 38,643 | 25,758 | 1,264,440 | 777,328 | 1,280,648 | 232,952 | 0 | 0 |
| 3 | 52,832 | 1,310 | 51,522 | 38,637 | 1,653,104 | 1,165,992 | 1,669,312 | 233,464 | 0 | 0 |
| 4 | 66,040 | 1,639 | 64,401 | 51,516 | 2,041,768 | 1,554,656 | 2,057,976 | 233,976 | 0 | 0 |
| 5 | 79,248 | 1,968 | 77,280 | 64,395 | 2,430,432 | 1,943,320 | 2,446,640 | 234,488 | 0 | 0 |
| 6 | 92,456 | 2,297 | 90,159 | 77,274 | 2,819,096 | 2,331,984 | 2,835,304 | 235,000 | 0 | 0 |

Per-cycle growth drops from 12,879 blocks / 388,664 bytes to 11,186 blocks / 361,576 bytes, a reduction of exactly 1,693 blocks / 27,088 bytes (the measured pair subset). Child cycle 6 live is 78,308 blocks / 2,629,480 bytes versus parent 90,159 / 2,819,096; live blocks and live requested bytes grow on every cycle with rising peaks, so `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`. T-C3 stays `not met`.

### Valgrind

| run | command | result |
|---|---|---|
| child fixed probe invalid access | `valgrind --leak-check=no --error-exitcode=99` on child compiler compiling `k14_select_probe.talma` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, output 16,491 bytes sha256 `3093e6d8...` |
| child driver two cycles invalid access | `valgrind --leak-check=no --error-exitcode=99` with `TALMA_MC_MAX_CYCLE=2` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, cycles 0..2 emitted 16,491 bytes each sha256 `3093e6d8...` |
| parent fixed probe full leak summary | `valgrind --leak-check=full --show-leak-kinds=all` (no error-exitcode) | exit 0, in use at exit 388,696 bytes / 12,880 blocks, definitely lost 122,328 bytes / 6,299 blocks, indirectly lost 266,368 bytes / 6,581 blocks, possibly lost 0, still reachable 0, suppressed 0, 1,686 error contexts |
| child fixed probe full leak summary | same on child compiler | exit 0, in use at exit 361,608 bytes / 11,187 blocks, definitely lost 97,288 bytes / 4,767 blocks, indirectly lost 264,320 bytes / 6,420 blocks, possibly lost 0, still reachable 0, suppressed 0, 1,217 error contexts |
| child driver two cycles full leak summary | same with `TALMA_MC_MAX_CYCLE=2` (no error-exitcode) | exit 0, in use at exit 1,084,728 bytes / 33,558 blocks, definitely lost 291,768 bytes / 14,298 blocks, indirectly lost 792,960 bytes / 19,260 blocks, possibly lost 0, still reachable 0, suppressed 0, 1,216 error contexts |

Definite plus indirect leak reduction from parent to child on the fixed probe is 27,088 bytes / 1,693 blocks, matching the probe pair subset. Valgrind changes execution and timing. The `--leak-check=no` arms cover invalid memory access only. The `--leak-check=full` summaries report remaining retained allocations from the follow-up classes and trap-path exits; they do not assert whole-compiler leak cleanliness, and no such claim is made.

### Remaining candidates after this tier

Candidate 2 is partially measured: the collapsed returned emitter pairs are released; retained env/ctx cells, `nameref` list elements, transient array buffers (including `rawBuf`/`widBuf` moved into `emitFunction`), tiny lookup pairs, structural analysis tuples, the 4-tuple `k49aEmitFastRoot`, and candidates 3 through 7 remain with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`. Fresh child self-compile emit residual is 49,429 blocks / 1,369,512 bytes (retained env/ctx 19,901 / 792,048; `nameref` list elements 10,775 / 172,400; transient array buffers 18,749 / 405,000; tiny lookup pairs 4 / 64). Fresh child fixed-probe emit residual is 247 blocks / 7,056 bytes (retained env/ctx 108 / 5,376; `nameref` 37 / 592; transient array buffers 102 / 1,088; tiny lookup pairs 0 / 0). Candidates 3 through 7 remain recorded with the same owner and trigger; their buckets below are parent-tier historical values and were not re-measured independently in this tier.

| order | candidate state and module | parent-tier refresh live self bucket | owner | trigger |
|---:|---|---:|---|---|
| 2b (remaining) | retained emitter env/ctx, `nameref` list elements, transient array buffers, tiny lookup pairs, structural tuples, 4-tuple `k49aEmitFastRoot` (`cmp/emit`) | child residual 49,429 blocks / 1,369,512 bytes (probe 247 / 7,056) | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 3 | raw tuple/array scratch (`cmp/rc`, `cmp/prelude`, `cmp/names`, `cmp/elab`, `cmp/unroll`, `cmp/data`, raw `cmp/types` helpers) | 465,754 blocks / 8,694,864 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 4 | loader environment pair cells (`cmp/loader`) | 13,046 blocks / 208,736 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 5 | raw list state cells and final backings (`cmp/base`) | 372,294 blocks / 14,527,056 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 6 | raw buffer state cells and final backings (`cmp/base`, loader buffers) | 101,534 blocks / 4,406,976 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 7 | persistent ADT graph root cells (`cmp/types` constructors) | 719,094 blocks / 28,059,896 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |

### Cost and CI gate summary

Engine gate `bash benchmarks/compiler/run.sh` with parent args passed all seven `Ir` rows with equal output hashes and controlled-input output equal to the child seed: controlled-input self-compile 3,754,515,607 -> 3,710,143,226 (-44,372,381, -1.1818%); single M=250 58,807,197 -> 57,883,726 (-923,471, -1.5703%); M=500 121,956,631 -> 120,187,596 (-1,769,035, -1.4505%); M=1000 258,027,265 -> 254,567,057 (-3,460,208, -1.3410%); modules K=10 51,188,259 -> 50,252,276 (-935,983, -1.8285%); K=20 108,816,872 -> 107,021,615 (-1,795,257, -1.6498%); K=40 230,927,819 -> 227,414,480 (-3,513,339, -1.5214%). Cost: `.text` 551,119 -> 550,031 bytes (-1,088, -0.20%), own-source source 1,162,860 -> 1,159,079 bytes (-3,781, -0.33%), own-source CLIF 2,533,926 -> 2,505,962 bytes (-27,964, -1.10%), self-compile median wall 0.231015 -> 0.229397 s (-0.70%), controlled-input self-compile median wall 0.228969 -> 0.229397 s (+0.19%), peak RSS 93,024 -> 84,560 KiB (-9.10%), source rate 5,033,699 -> 5,052,721 bytes/s, CLIF rate 10,968,664 -> 10,924,127 bytes/s. Cumulative deltas against `#114` (946,927 source, 1,951,735 CLIF, 414,631 `.text`, 0.219891 s wall, 161,332 KiB RSS): source +22.40%, CLIF +28.40%, `.text` +32.66%, wall +4.32%, RSS -47.59%; against `#110` (879,850, 1,759,195, 369,111, 0.197644, 147,060): +31.74%, +42.45%, +49.02%, +16.07%, -42.50%; against `e51451d` (1,160,006, 2,535,248, 552,399, 0.289794, 206,792): source -0.08%, CLIF -1.16%, `.text` -0.43%, wall -20.84%, RSS -59.11%. Per-tier and `e51451d`-relative source and CLIF growth stay inside the 10% per-tier and 20% cumulative cost-review triggers. `bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes (11.2 s), and runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record and no workload timing rows were regenerated. Local `bash tests/check.sh` passed in 218 s with 925 positive / 602 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 735/215, strings-model 6/3; section durations structural 0 s, parent 12 s, legacy 62 s, behavior 23 s, restored 121 s, strings-model 0 s); `emit-pair-lifetime` contributes 6 positive and 5 fire-on-fault arms; `emit-lifetime` contributes 6 positive and 5 fire-on-fault arms and `compiler-lifetime` keeps 6 positive and 6 fire-on-fault arms with updated current-child exact counts. The new suite measured 5.2 s isolated local. CI cost note: prior normal PR `check` runs at `compiler-lifetime` were 9m22s-9m41s (562-581 s) against the 14m00s F072 warning reference and 16m00s 80% ceiling; the bounded new suite is expected to add below the +10-30 s local and +30-60 s CI estimates, keeping `check` below the warning reference. PR #125 CI runs (all green, all `check` durations below the 14m00s F072 warning reference and 16m00s ceiling): earlier run `53192846891` (head `3cff000a...`): `check` 532 s (8m52s, 20:09:50Z to 20:18:42Z; Build assembler 37 s, Assembler gate 109 s, Install Valgrind 20 s, Behavioral gate 344 s, other steps 22 s), `platform-arm64` 151 s (2m31s, 20:09:35Z to 20:12:06Z); prior-head run `53194053767` at head `b88c3ef12ccc587138b414e615486c589ca61667`: `check` 20:19:34Z to 20:31:03Z = 689 s (11m29s; Build assembler 46 s, Assembler gate 134 s, Install Valgrind 14 s, Behavioral gate 472 s, other steps 23 s), `platform-arm64` 20:19:37Z to 20:22:10Z = 153 s (2m33s); current-head run `53195730161` at head `5801c0c8e048b5f0275bf76e93296b28ec7143bf`: `check` 20:33:32Z to 20:42:48Z = 556 s (9m16s; Build assembler 39 s, Assembler gate 118 s, Install Valgrind 24 s, Behavioral gate 353 s, other steps 22 s), `platform-arm64` 20:33:22Z to 20:35:55Z = 153 s (2m33s). No CI job, timeout, or timing assertion was added.

## Historical compiler-lifetime-emit tier record on compiler-lifetime


This section records the refreshed compiler lifetime baseline at `c82bffa1a51b6bb2e678eedb80224c63c3fddab8` (parent tier `compiler-lifetime`, annotated tag `tier/compiler-lifetime` peels to that commit, parent seed 2,534,444 bytes sha256 `95844f67a9bf7df3fff2e42c483204117a306c71e3222489e7dc8f7c57f2b79e`) and the measured parent/child result of tier `compiler-lifetime-emit` (candidate-2 subset, code-writer thread state tuples). The parent-tier `compiler-lifetime` record below is historical parent baseline evidence; its 3,026,448-block self-compile figure was measured on the parent source and is not reused as the parent-on-child-source measurement. This tier is an honest candidate-2 subset: it covers only the code-writer thread state tuples and keeps the `(cw, n)` result pairs and per-node emit result pairs as recorded follow-up.

| item | value |
|---|---|
| scope | current compiler lifetime, candidate-2 code-writer thread tuple release, fresh parent/child attribution, fixed-probe, multi-compile N=6, Valgrind invalid-access and full-leak summaries for F049/F070/T-C3 |
| parent commit and tier | `c82bffa1a51b6bb2e678eedb80224c63c3fddab8`, tier `compiler-lifetime` |
| parent source | `current/src/compiler.talma` sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb`; parent lexer/parser are the `compiler-lifetime` versions |
| child source | `current/lib/cmp/emit.talma` sha256 `ccb1de039e757091d63620e84114d58b9242ff0e3683b59b4390293a50a7609a`; `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2`; `tests/fixtures/current/multi_compile_driver.talma` sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046` |
| child seed | `current/frozen.clif` 2,533,926 bytes sha256 `71797d8cf33b4acd350c8480c33e64e9b45ad0b6b9a82668441f3ae57f05615e` |
| parent seed | 2,534,444 bytes sha256 `95844f67a9bf7df3fff2e42c483204117a306c71e3222489e7dc8f7c57f2b79e` |
| fixed point | `clif_A == clif_B == clif_C == current/frozen.clif` (2,533,926 bytes, sha256 `71797d8cf33b4acd350c8480c33e64e9b45ad0b6b9a82668441f3ae57f05615e`) |
| mechanism | `cwMake` allocates one single-owner mutable 32-byte cell with `malloc 32` and stores `(0, 0, conv, buf)` at byte offsets 0, 8, 16, 24; `cwWithBuf`, `cwReset`, `cwFreshV`, and `cwFreshB` mutate the cell in place and return the same handle; `cwNv`/`cwNb`/`cwConv`/`cwBuf` read with `loadI64`; exported `cwRelease` calls `free` once on the normal root completion path after `mlFreeOutputBuffer`; `cwFreshV`/`cwFreshB` still return `(cw, n)` result pairs and per-node emit tuples remain |
| destination | source in `current/lib/cmp/emit.talma`, with one `cwRelease` call in `current/src/compiler.talma` and one in `tests/fixtures/current/multi_compile_driver.talma`; general destination for a compiler-owned form remains the typed core-IR ownership/borrow analysis pass between elaboration and RC/drop insertion consumed before `cmp/emit`; this tier adds no compiler pass, primitive, intrinsic, tag, type, or core-IR change |
| boundary | single-owner code-writer state handle (`cwMake`/`cwWithBuf`/`cwReset`/`cwFreshV`/`cwFreshB` cw cell); output buffer state/backing owned and released by `mlFreeOutputBuffer`; `(cw, n)` result pairs, per-node emit result pairs, `emitCtx`/`ecWithLoop`/`ecWithFeenv`, `feenv`/`feenvExtend`, `eenvExtend`, `collectRefs`/`collectRefsArgs`/`collectRefsCases` result pairs, `nameref` tuples stored in `fnRefs`/`dataRefs`, `allocParamVids`/`allocRawVidsGo`/`bindParamVidsGo` returned buffers, `emitFunction`/`emitSelfJumpArgs` tuples, and Token/Surface/Term/Type ADT cells unchanged; public `cwMake`/`cwWithBuf`/`cwBuf`/`emitProgram`/`emitTargetMarker` signatures unchanged; `cwcTrap` exits are noreturn and trap paths require no cw drop |
| scratch workspace | `/tmp/talma-cle` (parent materialized from `tier/compiler-lifetime`; instruments and builds outside the repository) |
| host and conditions | `hakim-linux`, Linux 7.3.8-378.current, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, cc (Solus) 15.2.1 20260604, Valgrind 3.28.1, Python 3.14.11, 2027-01-01 UTC; compiles capped at `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`; multi-compile and Valgrind capped at 32 GB AS |
| instruments | recorded scratch `LD_PRELOAD` libc `malloc`/`free` interposer copied from `/tmp/talma-lifetime-prep/interposer.c` (sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`; built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), `nm -n` return-address attribution, Valgrind 3.28.1 `--leak-check=no` and `--leak-check=full --show-leak-kinds=all` |
| findings and targets | F049 `carried`; F070 `carried`; T-C3 `not met`; candidate 2 partially measured (cw thread state tuples only); no target is marked `met` |

### Build and fixed-point commands

The parent compiler was built from the parent seed (2,534,444 bytes sha256 `95844f67...`) with `assembler/target/release/talma_assembler` and `cc`; binary sha256 `990eb3527a587a9eedb0fe94a485d225f775933170b8ea103351fc981d83c09a`. The parent compiler emitted `clif_A` from the edited `current/src/compiler.talma` with `-I current/lib`; `clif_A` was written to `current/frozen.clif` (2,533,926 bytes sha256 `71797d8cf33b4acd350c8480c33e64e9b45ad0b6b9a82668441f3ae57f05615e`), assembled and linked to the child compiler (binary sha256 `a8ee2998a0d50c210e68c8b5fb6a5f8e4b4e87b7fa35d4afc3ae1426bfee6211`; object `.text` 551,119 bytes). The child compiler emitted `clif_B` and `clif_C` from the same source with `-I current/lib`; `clif_A == clif_B == clif_C == current/frozen.clif`. Parent and child emitted byte-identical fixed-probe CLIF (16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`), byte-identical `tests/fixtures/emit-lifetime/emit_positive.talma` CLIF (9,266 bytes sha256 `a456f58bf1467deffcdf603c3fe9cda7c5959e3d6f7dd2b3c8c694b28a446ac9`), and passed all five-workload raw/safe output parity and parent/child workload CLIF checks in the gate.

### Self-compile on the same new child source

Both compilers compiled `current/src/compiler.talma` with `-I current/lib` under the recorded prep interposer and caps at one normalized compiler path (`/tmp/talma-cle/normalized/compiler`), run twice per side; both runs emitted 2,533,926 bytes sha256 `71797d8c...` and recorded identical allocation totals per side. Run 1 values are shown; run 2 wall time and peak RSS are parent 0.592827 s / 370,868 KiB and child 0.445986 s / 322,916 KiB.

| metric | parent compiler | child compiler | delta |
|---|---:|---:|---:|
| malloc count | 3,076,678 | 2,040,573 | -1,036,105 |
| free count | 48,819 | 48,820 | +1 |
| live blocks | 3,027,859 | 1,991,753 | -1,036,106 |
| requested bytes | 111,345,504 | 78,190,144 | -33,155,360 |
| freed requested bytes | 16,519,000 | 16,519,032 | +32 |
| live requested bytes | 94,826,504 | 61,671,112 | -33,155,392 |
| peak live requested bytes | 101,121,344 | 69,059,960 | -32,061,384 |
| peak RSS (KiB, interposer run) | 372,028 | 323,476 | -48,552 |
| wall time (s, interposer run) | 0.577891 | 0.461449 | -0.116442 |

Attribution (`nm -n`, single return address per `malloc`) reconciles exactly to the measured live delta. Parent cw thread symbols: `cwWithBuf` 973,264 blocks / 31,144,448 bytes; `cwReset` 1,903 / 60,896; `cwMake` 1 / 32; `cwFreshV` 100,222 / 2,405,328 blocks/bytes total at two sites (50,111 inner 32-byte cw tuples / 1,603,552 bytes plus 50,111 result pairs / 801,776 bytes); `cwFreshB` 21,654 / 519,696 total (10,827 inner 32-byte cw tuples / 346,464 bytes plus 10,827 result pairs / 173,232 bytes). The cw thread subset released is 1,036,106 blocks / 33,155,392 bytes (973,264 + 1,903 + 1 + 50,111 + 10,827 blocks; 31,144,448 + 60,896 + 32 + 1,603,552 + 346,464 bytes), matching the measured live delta exactly. Child residual emit symbols total 315,744 blocks / 5,642,944 bytes, of which 60,938 blocks / 975,008 bytes are the kept `cwFreshV`/`cwFreshB` result pairs (`cwFreshV` 50,111 / 801,776 and `cwFreshB` 10,827 / 173,232) and 254,806 blocks / 4,667,936 bytes are remaining per-node emit and helper tuples. Parent emit-module symbols total 1,351,850 blocks / 38,798,336 bytes. The earlier preliminary 1,036,308-block cw planning estimate differed from this fresh measured 1,036,106-block delta by 202 blocks; the fresh measurement and attribution are recorded here.

### Fixed probe

`tests/fixtures/current/k14_select_probe.talma` compiled with `-I current/lib` at the normalized compiler path; both compilers emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`. Run 1 values are shown; run 2 wall time and peak RSS are parent 0.020322 s / 232,392 KiB and child 0.020327 s / 231,896 KiB, and both runs per side recorded identical allocation totals.

| metric | parent | child | delta |
|---|---:|---:|---:|
| malloc | 19,768 | 13,209 | -6,559 |
| free | 328 | 329 | +1 |
| live blocks | 19,440 | 12,880 | -6,560 |
| requested bytes | 749,944 | 540,056 | -209,888 |
| freed requested bytes | 151,328 | 151,360 | +32 |
| live requested bytes | 598,616 | 388,696 | -209,920 |
| peak live requested bytes | 711,736 | 503,352 | -208,384 |
| peak RSS (KiB, interposer run) | 232,188 | 231,744 | -444 |
| wall time (s, interposer run) | 0.020449 | 0.020313 | -0.000136 |

Attribution: parent cw symbols total 7,065 blocks / 218,000 bytes (`cwWithBuf` 6,025 / 192,800; `cwReset` 29 / 928; `cwMake` 1 / 32; `cwFreshV` 844 / 20,256 total = 422 inner 32-byte tuples / 13,504 bytes plus 422 result pairs / 6,752 bytes; `cwFreshB` 166 / 3,984 total = 83 inner 32-byte tuples / 2,656 bytes plus 83 result pairs / 1,328 bytes); child cw residual result pairs are 505 blocks / 8,080 bytes (`cwFreshV` 422 / 6,752 and `cwFreshB` 83 / 1,328). The cw thread subset released is 6,560 blocks / 209,920 bytes (6,025 + 29 + 1 + 422 + 83 blocks; 192,800 + 928 + 32 + 13,504 + 2,656 bytes), matching the measured probe delta exactly. Parent emit-module symbols total 8,500 blocks / 244,064 bytes; child emit-module symbols total 1,940 blocks / 34,144 bytes, of which 1,435 blocks / 26,064 bytes remain per-node emit and helper tuples.

### Multi-compile N=6

Parent driver source `tests/fixtures/current/multi_compile_driver.talma` at the parent tier (4,043 bytes sha256 `187a1698f1c5a6dbafbba40a808dcd573f9be4e4d3f97f1d4b097b3f8fe7862d`) was built by the parent compiler with parent lib; child driver source (4,129 bytes sha256 `6501b2949f517676f47d859410bf59ee7b2521f2c6c5a2398230a7610f6f2046`) was built by the child compiler with child lib. Driver CLIF: parent 2,534,705 bytes sha256 `73e10142d5b2a1ff365a395176268d5234d5c3c1074b5374e1b3294e83d89c32`; child 2,534,185 bytes sha256 `8f99cca4dcfb81caa983c1e2c58877724b84c0a1e997d53c4b68280750aa8055`. Both used the fixed 33-character root path, one warm-up cycle 0 plus N=6 measured cycles, `TALMA_MC_MAX_CYCLE=6`, and the prep interposer. Every cycle emitted 16,491 bytes sha256 `3093e6d8...`, equal to direct compile; two runs per side recorded identical allocation and output fields, with only peak RSS varying by at most 256 KiB parent and 520 KiB child.

Child run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 13,208 | 323 | 12,885 | 0 | 487,112 | 0 | 503,320 | 231,680 | 0 | 0 |
| 1 | 26,416 | 652 | 25,764 | 12,879 | 875,776 | 388,664 | 891,984 | 232,448 | 0 | 0 |
| 2 | 39,624 | 981 | 38,643 | 25,758 | 1,264,440 | 777,328 | 1,280,648 | 232,960 | 0 | 0 |
| 3 | 52,832 | 1,310 | 51,522 | 38,637 | 1,653,104 | 1,165,992 | 1,669,312 | 233,472 | 0 | 0 |
| 4 | 66,040 | 1,639 | 64,401 | 51,516 | 2,041,768 | 1,554,656 | 2,057,976 | 233,984 | 0 | 0 |
| 5 | 79,248 | 1,968 | 77,280 | 64,395 | 2,430,432 | 1,943,320 | 2,446,640 | 234,496 | 0 | 0 |
| 6 | 92,456 | 2,297 | 90,159 | 77,274 | 2,819,096 | 2,331,984 | 2,835,304 | 234,752 | 0 | 0 |

Parent run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 19,767 | 323 | 19,444 | 0 | 697,000 | 0 | 711,704 | 232,144 | 0 | 0 |
| 1 | 39,534 | 651 | 38,883 | 19,439 | 1,295,584 | 598,584 | 1,310,288 | 232,912 | 0 | 0 |
| 2 | 59,301 | 979 | 58,322 | 38,878 | 1,894,168 | 1,197,168 | 1,908,872 | 233,680 | 0 | 0 |
| 3 | 79,068 | 1,307 | 77,761 | 58,317 | 2,492,752 | 1,795,752 | 2,507,456 | 234,704 | 0 | 0 |
| 4 | 98,835 | 1,635 | 97,200 | 77,756 | 3,091,336 | 2,394,336 | 3,106,040 | 235,472 | 0 | 0 |
| 5 | 118,602 | 1,963 | 116,639 | 97,195 | 3,689,920 | 2,992,920 | 3,704,624 | 236,240 | 0 | 0 |
| 6 | 138,369 | 2,291 | 136,078 | 116,634 | 4,288,504 | 3,591,504 | 4,303,208 | 237,264 | 0 | 0 |

Per-cycle growth drops from 19,439 blocks / 598,584 bytes to 12,879 blocks / 388,664 bytes, a reduction of exactly 6,560 blocks / 209,920 bytes (the cw thread tuple subset). Child cycle 6 live is 90,159 blocks / 2,819,096 bytes versus parent 136,078 / 4,288,504; live blocks and live requested bytes grow on every cycle with rising peaks, so `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`. T-C3 stays `not met`.

### Valgrind

| run | command | result |
|---|---|---|
| child fixed probe invalid access | `valgrind --leak-check=no --error-exitcode=99` on child compiler compiling `k14_select_probe.talma` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, output 16,491 bytes sha256 `3093e6d8...` |
| child driver two cycles invalid access | `valgrind --leak-check=no --error-exitcode=99` with `TALMA_MC_MAX_CYCLE=2` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, cycles 0..2 emitted 16,491 bytes each sha256 `3093e6d8...` |
| parent fixed probe full leak summary | `valgrind --leak-check=full --show-leak-kinds=all` (no error-exitcode) | exit 0, in use at exit 598,616 bytes / 19,440 blocks, definitely lost 302,712 bytes / 11,936 blocks, indirectly lost 295,904 bytes / 7,504 blocks, possibly lost 0, still reachable 0, suppressed 0, 3,223 error contexts |
| child fixed probe full leak summary | same on child compiler | exit 0, in use at exit 388,696 bytes / 12,880 blocks, definitely lost 122,328 bytes / 6,299 blocks, indirectly lost 266,368 bytes / 6,581 blocks, possibly lost 0, still reachable 0, suppressed 0, 1,686 error contexts |
| child driver two cycles full leak summary | same with `TALMA_MC_MAX_CYCLE=2` (no error-exitcode) | exit 0, in use at exit 1,165,992 bytes / 38,637 blocks, definitely lost 366,888 bytes / 18,894 blocks, indirectly lost 799,104 bytes / 19,743 blocks, possibly lost 0, still reachable 0, suppressed 0, 1,685 error contexts |

Definite plus indirect leak reduction from parent to child on the fixed probe is 209,920 bytes / 6,560 blocks, matching the cw thread tuple subset. Valgrind changes execution and timing. The `--leak-check=no` arms cover invalid memory access only. The `--leak-check=full` summaries report remaining retained allocations from candidates 2b through 7 and trap-path exits; they do not assert whole-compiler leak cleanliness, and no such claim is made.

### Remaining candidates after this tier

Candidate 2 is partially measured: the code-writer thread state tuples are released; the remaining candidate-2 per-node emit result pairs and helper tuples stay unchanged with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`. Remaining candidate-2 sites: `emitValue`, `emitTail`, `cwiIconst`, `cwiBinop`, `cwiUnop`, `cwiIcmp`, `cwiLoadOff`, `cwiStoreOff`, `cwiCoerceFromI64`, `emitTVarValue`, `emitCallArgs`, `emitCallArgsGo`, `emitCallValueGeneric`, `emitValueList`, `cwiSelect`, `cwc*`, the `(cw, n)` result pairs still returned by `cwFreshV`/`cwFreshB` (60,938 blocks / 975,008 bytes self; 505 blocks / 8,080 bytes probe), and the remaining emit pair sites measured in the child emit-module residual (254,806 blocks / 4,667,936 bytes self; 1,435 blocks / 26,064 bytes probe). Candidates 3 through 7 remain recorded with the same owner and trigger; their buckets below are the parent-tier historical refresh values and were not re-measured independently in this tier.

| order | candidate state and module | parent-tier refresh live self bucket | owner | trigger |
|---:|---|---:|---|---|
| 2 (remaining) | per-node emit result pairs and helper tuples (`cmp/emit`) | child residual 254,806 blocks / 4,667,936 bytes plus kept `(cw, n)` pairs 60,938 blocks / 975,008 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 3 | raw tuple/array scratch (`cmp/rc`, `cmp/prelude`, `cmp/names`, `cmp/elab`, `cmp/unroll`, `cmp/data`, raw `cmp/types` helpers) | 465,754 blocks / 8,694,864 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 4 | loader environment pair cells (`cmp/loader`) | 13,046 blocks / 208,736 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 5 | raw list state cells and final backings (`cmp/base`) | 372,294 blocks / 14,527,056 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 6 | raw buffer state cells and final backings (`cmp/base`, loader buffers) | 101,534 blocks / 4,406,976 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 7 | persistent ADT graph root cells (`cmp/types` constructors) | 719,094 blocks / 28,059,896 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |

### Cost and CI gate summary

Engine gate `bash benchmarks/compiler/run.sh` with parent args passed all seven `Ir` rows with equal output hashes and controlled-input output equal to the child seed: controlled-input self-compile 4,096,926,793 -> 3,799,186,837 (-297,739,956, -7.2674%); single M=250 63,262,120 -> 58,807,197 (-4,454,923, -7.0420%); M=500 131,663,919 -> 121,956,631 (-9,707,288, -7.3728%); M=1000 281,612,133 -> 258,027,265 (-23,584,868, -8.3749%); modules K=10 55,690,627 -> 51,188,259 (-4,502,368, -8.0846%); K=20 118,624,495 -> 108,816,872 (-9,807,623, -8.2678%); K=40 254,718,532 -> 230,927,819 (-23,790,713, -9.3400%). Cost: `.text` 551,583 -> 551,119 bytes (-464, -0.08%), own-source source 1,161,783 -> 1,162,860 bytes (+1,077, +0.09%), own-source CLIF 2,534,444 -> 2,533,926 bytes (-518, -0.02%), self-compile median wall 0.280901 -> 0.271987 s (-3.17%), peak RSS 141,492 -> 93,100 KiB (-34.20%), source rate 4,275,425 bytes/s, CLIF rate 9,316,350 bytes/s. Cumulative deltas against `#114` (946,927 source, 1,951,735 CLIF, 414,631 `.text`, 0.219891 s wall, 161,332 KiB RSS): source +22.80%, CLIF +29.83%, `.text` +32.92%, wall +23.69%, RSS -42.29%; against `#110` (879,850, 1,759,195, 369,111, 0.197644, 147,060): +32.17%, +44.04%, +49.31%, +37.61%, -36.69%; against `e51451d` (1,160,006, 2,535,248, 552,399, 0.289794, 206,792): source +0.25%, CLIF -0.05%, `.text` -0.23%, wall -6.14%, RSS -54.98%. Per-tier and `e51451d`-relative source and CLIF growth stay inside the 10% per-tier and 20% cumulative cost-review triggers; the `e51451d`-relative source growth is +0.25% and CLIF growth is -0.05%. `bash benchmarks/workloads/run.sh --check` passed five-workload raw/safe byte-equal output at all three sizes (11.8 s), and runtime sources and workload CLIF are unchanged, so the `## Workloads` section remains the last measured parent-tier workload record and no workload timing rows were regenerated. Local `bash tests/check.sh` passed in 220 s with 919 positive / 597 fault arms (structural 21/101, parent 83/140, legacy 28/31, behavior 52/112, restored 729/210, strings-model 6/3); `emit-lifetime` contributes 6 positive and 5 fire-on-fault arms and `compiler-lifetime` keeps 6 positive and 6 fire-on-fault arms. CI cost note: prior normal PR `check` runs at `compiler-lifetime` were 9m22s-9m41s (562-581 s) against the 14m00s F072 warning reference and 16m00s 80% ceiling; the bounded new suite is expected to add about +10-30 s local and +30-60 s CI, keeping `check` below the warning reference, and no CI job, timeout, or timing assertion was added.

## Historical compiler-lifetime tier record on e51451d

This is the parent-tier historical record, superseded by the historical `compiler-lifetime-emit` baseline above and the current `compiler-lifetime-emit-pairs` record at the top. Its parent is tier `waist-bulk-specialize` at `e51451d`; its child is tier `compiler-lifetime` at `c82bffa`. The numbers below are parent-tier evidence and are not reused as parent-on-child-source measurements.

### Previous record detail


This section records the refreshed compiler lifetime baseline at `e51451dbe0493575f5468f22ed8ca21fa08426b5` (parent tier `waist-bulk-specialize`, seed 2,535,248 bytes sha256 `c03eb7b5630392590bceab3236c73030d77e4121c14b89f04c5d5f97af1003b1`) and the measured parent/child result of tier `compiler-lifetime` (candidate 1, lexer and parser transient tuples). It replaces the older `1ffd8cb` numbers as the current record; the `1ffd8cb` diagnostic below is historical.

| item | value |
|---|---|
| scope | current compiler lifetime, candidate-1 lexer/parser release, attribution, fixed-probe and multi-compile measurements, Valgrind invalid-access and full-leak summaries for F049/F070/T-C3 |
| parent commit and tier | `e51451dbe0493575f5468f22ed8ca21fa08426b5`, tier `waist-bulk-specialize` |
| child source | `current/lib/cmp/lexer.talma`, `current/lib/cmp/parser.talma`; `current/src/compiler.talma` sha256 `bb42e728e2d70461798b93bf5d095dc1fdcdabc7e54f29615a6be0dc069d03eb` unchanged |
| child seed | `current/frozen.clif` 2,534,444 bytes sha256 `95844f67a9bf7df3fff2e42c483204117a306c71e3222489e7dc8f7c57f2b79e` |
| parent seed | 2,535,248 bytes sha256 `c03eb7b5630392590bceab3236c73030d77e4121c14b89f04c5d5f97af1003b1` |
| fixed point | `clif_A == clif_B == clif_C == current/frozen.clif` (2,534,444 bytes, sha256 `95844f67a9bf7df3fff2e42c483204117a306c71e3222489e7dc8f7c57f2b79e`) |
| mechanism | lexer uses one single-owner mutable 40-byte state cell per `tokenize` (`lsMake` allocates with `malloc 40`, `lsAdvance` mutates in place, `tokenize` frees once after `tokenizeGo` on the normal path); parser uses one single-owner mutable 8-byte cursor cell per `parseUnit` (`malloc 8`, `pcSet`/`pcGet`, `parseUnit` frees once after `parseUnitGo` on the normal path); all `(state, token)` and `(next, node)` tuple returns removed; `lsAdvanceNoop` removed |
| destination | source in `current/lib/cmp/lexer.talma` and `current/lib/cmp/parser.talma`; general destination remains the typed core-IR ownership/borrow analysis pass between elaboration and RC/drop insertion consumed before `cmp/emit`; this tier adds no compiler pass, primitive, intrinsic, tag, type, or core-IR change |
| boundary | single-owner threaded state/cursor tuples and `(state-or-cursor, result)` pairs that are not stored in a Token, Surface, Term, Type, list, buffer, or other retained structure; public `tokenize` and `parseUnit` signatures unchanged; Token cells, Surface nodes, TString buffer state/backing, source buffers, and the `tokAt` borrow/inc contract unchanged; trap arms call `lexDie` (noreturn) and require no phase-cell drop |
| scratch workspace | `/tmp/talma-cl-lifetime` (parent materialized from `tier/waist-bulk-specialize`; instruments and builds outside the repository) |
| host and conditions | `hakim-linux`, Linux 7.3.8-378.current, Ryzen 9 9950X3D, 32 cores, cc 15.2.1, Valgrind 3.28.1, Python 3.14.11, 2027-01-01 UTC; compiles capped at `RLIMIT_AS=4,000,000,000`, `RLIMIT_CPU=60`, `RLIMIT_CORE=0`, 60 s wall, `LC_ALL=C`; multi-compile and Valgrind capped at 32 GB AS |
| instruments | scratch `LD_PRELOAD` libc `malloc`/`free` interposer copied from `/tmp/talma-lifetime-prep/interposer.c` (sha256 `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764`; built `interposer.so` sha256 `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5`), `nm -n` return-address attribution, Valgrind 3.28.1 `--leak-check=no` and `--leak-check=full` |
| findings and targets | F049 `carried`; F070 `carried`; T-C3 `not met`; no target is marked `met` |

### Build and fixed-point commands

The parent compiler was built from the parent seed (`$S/parent/current/frozen.clif`, assembled with `assembler/target/release/talma_assembler` and linked with `cc`; binary sha256 `fceae98a364aee57ca51042959bf895507da1d2dc35c7d78cd30e41ee1fb57a9`). The child seed was emitted by that parent compiler from `current/src/compiler.talma` with `-I current/lib`, assembled and linked to the child compiler; the reproducible auditor-session child binary sha256 is `114330e42149ca9eeb959643bee7cbd177b04ddb9d4dd1db5fe226df504eae96` (built twice from `current/frozen.clif` with the recorded assembler and `cc`; the earlier implementer scratch build hash `990eb3527a587a9eedb0fe94a485d225f775933170b8ea103351fc981d83c09a` was session- and local-assembler-build-specific; seed sha256 `95844f67a9bf7df3fff2e42c483204117a306c71e3222489e7dc8f7c57f2b79e` is the load-bearing provenance). Both compilers copied one at a time to the same normalized pathname were run with relative arguments `-I current/lib current/src/compiler.talma`; `clif_A`, `clif_B`, `clif_C`, and `current/frozen.clif` all equal 2,534,444 bytes sha256 `95844f67a9bf7df3fff2e42c483204117a306c71e3222489e7dc8f7c57f2b79e`.

### Self-compile on the same child source

Both compilers compiled `current/src/compiler.talma` with `-I current/lib` under the interposer and recorded caps; output was 2,534,444 bytes sha256 `95844f67...` for both.

| metric | parent compiler | child compiler | delta |
|---|---:|---:|---:|
| malloc count | 4,562,727 | 3,075,257 | -1,487,470 |
| free count | 48,767 | 48,809 | +42 |
| live blocks | 4,513,960 | 3,026,448 | -1,487,512 |
| requested bytes | 163,012,744 | 111,304,584 | -51,708,160 |
| freed requested bytes | 16,517,696 | 16,518,704 | +1,008 |
| live requested bytes | 146,495,048 | 94,785,880 | -51,709,168 |
| peak live requested bytes | 152,789,888 | 101,080,720 | -51,709,168 |
| peak RSS (KiB, interposer run) | 436,116 | 371,668 | -64,448 |
| wall time (s, interposer run) | 0.746842 | 0.531921 | -0.214921 |

Attribution (`nm -n`, single return address per `malloc`): parent lexer/parser candidate-1 symbols have 1,487,512 live blocks / 51,709,168 bytes (`lsAdvance` 1,162,853 / 46,514,120; `pp` 141,023 / 2,256,368; `lexIdent` 90,171 / 1,442,736; `lexOneGo` 85,142 / 1,362,272; `lexIntFinish` 7,754 / 124,064; `lexStringStep` 527 / 8,432; `lsMake` 21 / 840; `lexOne` 21 / 336); the child has 0 live blocks / 0 bytes in those symbols. The measured live-block and live-byte reduction matches that candidate-1 bucket exactly. These interposer walls include hook and startup overhead and are not the benchmark timing record; the benchmark self-compile median wall and peak RSS are in `BENCHMARKS.md` and the cost table below.

### Fixed probe

`tests/fixtures/current/k14_select_probe.talma` compiled with `-I current/lib`; both compilers emitted 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`.

| metric | parent | child | delta |
|---|---:|---:|---:|
| malloc | 27,212 | 19,768 | -7,444 |
| free | 324 | 328 | +4 |
| live blocks | 26,888 | 19,440 | -7,448 |
| requested bytes | 990,096 | 749,944 | -240,152 |
| freed requested bytes | 151,232 | 151,328 | +96 |
| live requested bytes | 838,864 | 598,616 | -240,248 |
| peak live requested bytes | 951,984 | 711,736 | -240,248 |
| peak RSS (KiB, interposer run) | 232,620 | 232,148 | -472 |
| wall time (s, interposer run) | 0.016890 | 0.015212 | -0.001678 |

Attribution: parent candidate-1 symbols have 7,448 live blocks / 240,248 bytes (`lsAdvance` 5,043 / 201,720; `pp` 1,033 / 16,528; `lexOneGo` 670 / 10,720; `lexIdent` 547 / 8,752; `lexIntFinish` 145 / 2,320; `lexStringStep` 6 / 96; `lsMake` 2 / 80; `lexOne` 2 / 32); the child has 0 live blocks / 0 bytes in those symbols. This equals the projected full candidate-1 bucket release 7,448 blocks / 240,248 bytes.

### Multi-compile N=6

The updated `tests/fixtures/current/multi_compile_driver.talma` (4,043 bytes, sha256 `187a1698f1c5a6dbafbba40a808dcd573f9be4e4d3f97f1d4b097b3f8fe7862d`) was built by each compiler with its own lib at a fixed 33-character root path (`/tmp/...` symlink to a stage containing the lib and `tests/fixtures/current`; input path 79 characters, driver path 83 characters), with `TALMA_MC_MAX_CYCLE=6` and one warm-up cycle 0 plus N=6 measured cycles. Two runs per side recorded identical allocation and output fields; every cycle emitted 16,491 bytes sha256 `3093e6d8...`, equal to direct compile. Driver CLIF: parent 2,535,509 bytes sha256 `d2238922d10c46f5f1751c4b8f64bca05904d36950abf87591c8168a5ea69172`; child 2,534,705 bytes sha256 `73e10142d5b2a1ff365a395176268d5234d5c3c1074b5374e1b3294e83d89c32`. The parent driver source hash is the updated driver, so the pass sequence matches `current/src/compiler.talma`.

Child run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 19,767 | 323 | 19,444 | 0 | 697,000 | 0 | 711,704 | 232,136 | 0 | 0 |
| 1 | 39,534 | 651 | 38,883 | 19,439 | 1,295,584 | 598,584 | 1,310,288 | 232,904 | 0 | 0 |
| 2 | 59,301 | 979 | 58,322 | 38,878 | 1,894,168 | 1,197,168 | 1,908,872 | 233,672 | 0 | 0 |
| 3 | 79,068 | 1,307 | 77,761 | 58,317 | 2,492,752 | 1,795,752 | 2,507,456 | 234,696 | 0 | 0 |
| 4 | 98,835 | 1,635 | 97,200 | 77,756 | 3,091,336 | 2,394,336 | 3,106,040 | 235,464 | 0 | 0 |
| 5 | 118,602 | 1,963 | 116,639 | 97,195 | 3,689,920 | 2,992,920 | 3,704,624 | 236,232 | 0 | 0 |
| 6 | 138,369 | 2,291 | 136,078 | 116,634 | 4,288,504 | 3,591,504 | 4,303,208 | 237,256 | 0 | 0 |

Parent run 1 per-cycle rows:

| cycle | malloc | free | live | live delta | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid | double |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 27,211 | 319 | 26,892 | 0 | 937,248 | 0 | 951,952 | 232,376 | 0 | 0 |
| 1 | 54,422 | 643 | 53,779 | 26,887 | 1,776,080 | 838,832 | 1,790,784 | 233,400 | 0 | 0 |
| 2 | 81,633 | 967 | 80,666 | 53,774 | 2,614,912 | 1,677,664 | 2,629,616 | 234,680 | 0 | 0 |
| 3 | 108,844 | 1,291 | 107,553 | 80,661 | 3,453,744 | 2,516,496 | 3,468,448 | 235,704 | 0 | 0 |
| 4 | 136,055 | 1,615 | 134,440 | 107,548 | 4,292,576 | 3,355,328 | 4,307,280 | 236,984 | 0 | 0 |
| 5 | 163,266 | 1,939 | 161,327 | 134,435 | 5,131,408 | 4,194,160 | 5,146,112 | 238,008 | 0 | 0 |
| 6 | 190,477 | 2,263 | 188,214 | 161,322 | 5,970,240 | 5,032,992 | 5,984,944 | 239,288 | 0 | 0 |

Per-cycle growth drops from 26,887 blocks / 838,832 bytes to 19,439 blocks / 598,584 bytes, a reduction of exactly 7,448 blocks / 240,248 bytes (the candidate-1 bucket; cycle 0 includes 1 block / 32 bytes `main` offset versus direct probe). Child cycle 6 live is 136,078 blocks / 4,288,504 bytes versus parent 188,214 / 5,970,240; child peak RSS rises to 237,256 KiB versus 239,288 KiB parent (run 2 child cycle 6 RSS 237,260 KiB; run-to-run spread on stable fields is zero). Per-cycle allocation remains positive and live blocks and live requested bytes grow on every cycle with rising peaks, so `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`. T-C3 stays `not met`.

### Valgrind

| run | command | result |
|---|---|---|
| child fixed probe invalid access | `valgrind --leak-check=no --error-exitcode=99` on child compiler compiling `k14_select_probe.talma` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, output 16,491 bytes sha256 `3093e6d8...` |
| child driver two cycles invalid access | `valgrind --leak-check=no --error-exitcode=99` with `TALMA_MC_MAX_CYCLE=2` | exit 0, `ERROR SUMMARY: 0 errors from 0 contexts`, cycles 0..2 emitted |
| child driver full leak summary | `valgrind --leak-check=full --show-leak-kinds=all` with `TALMA_MC_MAX_CYCLE=2` (no error-exitcode) | exit 0, in use at exit 1,795,752 bytes / 58,317 blocks, definitely lost 908,040 bytes / 35,805 blocks, indirectly lost 887,712 bytes / 22,512 blocks, possibly lost 0, still reachable 0, suppressed 0, 3,222 error contexts |
| parent fixed probe full leak summary | `valgrind --leak-check=full --show-leak-kinds=all` (no error-exitcode) | exit 0, in use at exit 838,864 bytes / 26,888 blocks, definitely lost 488,200 bytes / 18,015 blocks, indirectly lost 350,664 bytes / 8,873 blocks, possibly lost 0, still reachable 0, suppressed 0, 3,274 error contexts |
| child fixed probe full leak summary | same on child compiler | exit 0, in use at exit 598,616 bytes / 19,440 blocks, definitely lost 302,712 bytes / 11,936 blocks, indirectly lost 295,904 bytes / 7,504 blocks, possibly lost 0, still reachable 0, suppressed 0, 3,223 error contexts |

Valgrind changes execution and timing. The `--leak-check=no` arms cover invalid memory access only. The `--leak-check=full` summaries report remaining retained allocations from candidates 2 through 7 and trap-path exits; they do not assert whole-compiler leak cleanliness, and no such claim is made. Definite plus indirect leak reduction from parent to child on the fixed probe is 240,248 bytes / 7,448 blocks.

### Remaining candidates after this tier

Candidate 1 is implemented and measured; candidates 2 through 7 remain recorded with owner `next compiler lifetime release tier` and trigger `next architect dispatch based on the refreshed profile`. Their 1ffd8cb/e51451d buckets are listed for ordering; this tier measured only candidate 1.

| order | candidate state and module | e51451d refresh live self bucket | owner | trigger |
|---:|---|---:|---|---|
| 2 | emit code-writer thread tuples and per-node emit tuples (`cmp/emit`) | 1,352,181 blocks / 38,811,056 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 3 | raw tuple/array scratch (`cmp/rc`, `cmp/prelude`, `cmp/names`, `cmp/elab`, `cmp/unroll`, `cmp/data`, raw `cmp/types` helpers) | 465,754 blocks / 8,694,864 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 4 | loader environment pair cells (`cmp/loader`) | 13,046 blocks / 208,736 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 5 | raw list state cells and final backings (`cmp/base`) | 372,294 blocks / 14,527,056 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 6 | raw buffer state cells and final backings (`cmp/base`, loader buffers) | 101,534 blocks / 4,406,976 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |
| 7 | persistent ADT graph root cells (`cmp/types` constructors) | 719,094 blocks / 28,059,896 bytes | next compiler lifetime release tier | next architect dispatch based on the refreshed profile |

### CI cost and F072 reopen-trigger status

PR #123 CI run `53176626482` `check` job ran 17:55:54Z to 18:14:29Z = 1,115 s (18m35s) against `timeout-minutes: 20` (1,200 s), 92.9% of timeout with 85 s (1m25s) margin. It crosses the F072 14m00s warning reference and the 16-minute 80% ceiling. Baseline post-merge main CI at `e51451d` run `53080381574` `check` job ran 03:10:27Z to 03:20:38Z = 611 s (10m11s), run duration 10m14s. Isolated step breakdown: `Install Valgrind for retained legacy arms` 444 s (7m24s) versus 12 s baseline, +432 s (7m12s) of the +504 s (8m24s) job increase; `Behavioral gate` 473 s (7m53s) versus 427 s (7m07s), +46 s, consistent with the bounded local `tests/check.sh` growth of +9-16 s on the slower CI runner and the new `compiler-lifetime` arms; `Assembler gate` 132 s versus 115 s, +17 s; `Build assembler` 45 s versus 38 s, +7 s; rust toolchain 9 s versus 8 s, +1 s; remaining steps differ by about 1 s. `platform-arm64` ran 157 s (2m37s) against the 15-minute timeout (17.4%, 743 s / 12m23s margin). The reopen trigger is caused by the external Valgrind-install step; the 80% ceiling is crossed; this is not a code-gate regression; no CI timeout or configuration changed. Recorded PR run `53176626482` is for head `2fda2600133ab24368787735b7c7e1709be3d504`; normal rerun run `53180346308` at follow-up head `af56cf044cbaf592014ad1962aee7d81b510d9bb` passed `check` in 562 s (9m22s, 18:26:02Z to 18:35:24Z, below the 14m00s warning reference and 16-minute 80% ceiling) and `platform-arm64` in 152 s (2m32s, 18:26:04Z to 18:28:36Z), run duration 9m26s.

### Instrument limits and uncertainty

- The interposer intercepts libc `malloc` and `free` only, records requested bytes rather than allocator usable sizes, does not intercept `calloc`, `realloc`, `mmap`, or other allocators, and cannot see stack, static data, non-libc storage, overreads, or every reference-count imbalance. A zero live count is not proof of leak absence or presence beyond the libc records.
- The interposer tracks live blocks in open-addressed `mmap` tables that add virtual memory; measured RSS includes the loader, runtime, and interposer tables. Peak requested bytes is the maximum observed live requested-byte total, not allocator RSS.
- Call-site attribution stores one return address per `malloc` and resolves it to the nearest preceding `nm -n` symbol; it merges multiple call sites inside one symbol, has no call stack, and cannot separate inlined or cloned sites. Source line references come from source reading; `addr2line` has no line table for generated functions.
- Counts include process startup and depend on command and argument strings; the fixed-probe measurement used relative `-I current/lib` and fixture paths, the multi-compile measurement used the fixed 33-character root, and path-length variation was checked to leave fixed-probe live counts unchanged at the tested paths. A different environment can change counts.
- Valgrind changes execution and timing; `--leak-check=full` error contexts count leak records, not memory-safety faults, and trap paths are outside leak closure. All numbers are single-host, single-session; two runs were identical on stable allocation and output fields.

## Historical 1ffd8cb diagnostic

The following sections are the historical diagnostic measured at commit `1ffd8cb9aa93f91137321396b98abc6ee048df68` (seed 1,759,195 bytes). Their numbers and candidate projections are historical and superseded by the current `e51451d` refresh and `compiler-lifetime` record above.

# Compiler lifetime and steady-state profile

This record reports a current-seed diagnostic profile of F049/F070 process-lifetime compiler state and T-C3 compile-cycle steady state at commit `1ffd8cb9aa93f91137321396b98abc6ee048df68`. It measures self-compile and fixed-probe libc `malloc`/`free` totals, exact requested-size histograms, repeat determinism, call-site attribution, a current-source ownership inventory, and an ad hoc in-process multi-compile cycle series using `tests/fixtures/current/multi_compile_driver.talma` and `tests/fixtures/current/multi_compile_mark.c`.

This increment is diagnostic only. It changes no compiler, runtime, workload, test, gate, runner, CI, seed, `BENCHMARKS.md`, or `TIERS.md` file, adds no tier row or tag, leaves F049 and F070 `carried`, and leaves T-C3 `not met`; no target is marked `met`.

| item | value |
|---|---|
| scope | current-seed compiler lifetime, attribution, ownership inventory, and multi-compile steady-state diagnostic for F049/F070/T-C3 |
| current commit | `1ffd8cb9aa93f91137321396b98abc6ee048df68` |
| seed and source | `current/frozen.clif` 1,759,195 bytes sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`; `current/src/compiler.talma` sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| self-compile interposer totals | `malloc=3249870 free=39049 live=3210821 requested_bytes=115466056 freed_requested_bytes=10626456 live_requested_bytes=104839600 peak_live_requested_bytes=108775144`; both runs equal |
| self-compile output | 1,759,195 bytes sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` in both runs, equal to the seed |
| fixed-probe interposer totals | `malloc=27211 free=323 live=26888 requested_bytes=989712 freed_requested_bytes=150848 live_requested_bytes=838864 peak_live_requested_bytes=951984`; both runs equal |
| fixed-probe output | 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` in both runs |
| attribution coverage | 3,210,821 live blocks and 104,839,600 live bytes across 144 main-executable symbols; 0 external or unknown live blocks; histogram and attribution reconcile exactly |
| multi-compile result | cycles 1 through 6 each add 26,887 live blocks and 838,832 live requested bytes; cycle 6 live is 188,214 blocks versus cycle 0 26,892; peak RSS rises from 232,376 to 239,288 KiB in run 1 and 232,396 to 239,308 KiB in run 2 |
| Valgrind | `--leak-check=no`, `TALMA_MC_MAX_CYCLE=2`, `0 errors from 0 contexts`, `invalid_access=none`; leak cleanliness is not asserted |
| findings status | F049 `carried`; F070 `carried`; T-C3 `not met` |
| disposition | diagnostic only; no fix is decided or implemented; ordered candidate release targets follow below |

## Disposition and classification

| item | value |
|---|---|
| classification | current-seed diagnostic measurement, attribution, and source-reading ownership inventory |
| instrument | scratch `LD_PRELOAD` libc `malloc`/`free` interposer with live-block size and return-address tables; bounded Valgrind `--leak-check=no` invalid-access check; current source reading for ownership and free sites |
| measured inputs | self-compile of `current/src/compiler.talma` with `-I current/lib`; fixed input `tests/fixtures/current/k14_select_probe.talma`; one warm-up plus N=6 multi-compile cycles of the same fixed input in two independent runs |
| rule outcome | T-C3 is `not met` because live blocks and live requested bytes grow on every measured cycle and peak requested bytes and peak RSS grow above the same-binary control spread |
| disposition | no fix is decided or implemented by this profile; ordered candidate release targets are for a later bounded release tier |
| owner | `next compiler lifetime release tier` |
| trigger | `architect dispatch of a bounded release tier based on this profile` |
| tracked findings | F049 and F070 remain `carried` in `docs/FINDINGS.md`; T-C3 remains `not met` in `docs/PERFORMANCE_MILESTONE.md`; no target is marked `met` |
| source, seed, workload, gate changes | none |

Historical records at `pre-cleanup:current/MULTI_COMPILE_BASELINE.md`, `pre-cleanup:current/test/multi_compile.py`, `pre-cleanup:current/test/multi_compile_driver.talma`, `pre-cleanup:current/test/multi_compile_mark.c`, `pre-cleanup:current/LIVE_HEAP_CLASSIFICATION.md`, and `pre-cleanup:current/OWNERSHIP_RELEASE.md` are historical attribution and protocol references only. They are not current measurements.

The current seed and compiler source moved since the historical pre-cleanup baseline, so no direct release target is scoped from historical evidence alone. All counts, sizes, and line numbers below are current-tree records.

## Build, conditions, and scratch instruments

| item | value |
|---|---|
| repository path | `/home/hakim/Projects/talma-public`, branch `compiler-lifetime-profile` from `main` at `1ffd8cb9aa93f91137321396b98abc6ee048df68` |
| baseline tree and CI | clean working tree at start; post-merge main CI run `52783632311` status completed, conclusion success, head `1ffd8cb9aa93f91137321396b98abc6ee048df68` |
| seed | `current/frozen.clif`, 1,759,195 bytes, sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` |
| compiler source | `current/src/compiler.talma`, sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| assembler | `assembler/target/release/talma_assembler`, 7,356,312 bytes, sha256 `2dd12e723132a251e49adea47d427cc846a243114dabe98af13ea2bdb834c8e3` |
| compiler object | `/tmp/compiler-lifetime-profile-1798646070/build/compiler.o`, 743,576 bytes, sha256 `115884d3c96efdf754f4bd2179d18e59ff81482893c68a9bd4a53ed6b371275b` |
| compiler binary | `/tmp/compiler-lifetime-profile-1798646070/build/compiler`, 508,760 bytes, sha256 `13b15049e102c69a3fef738c3ecac8653044ff620837b7ca2b0d8127adef681d` |
| normalized compiler pathname | `/tmp/compiler-lifetime-profile-1798646070/normalized/compiler`, 61 characters, copied from the build compiler and used for every self-compile and fixed-probe run |
| session date | 2026-12-30 UTC |
| host | `hakim-linux`, `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity |
| toolchain | `cc (Solus) 15.2.1 20260604`; `Python 3.14.11`; `valgrind-3.28.1` |
| compile caps | `RLIMIT_AS=4000000000` bytes, `RLIMIT_CPU=60` s, `RLIMIT_CORE=0`, 60 s wall timeout, `LC_ALL=C` |
| multi-compile and Valgrind caps | `RLIMIT_AS=32000000000` bytes, `RLIMIT_CPU=60` s, `RLIMIT_CORE=0`, 60 s wall timeout, `LC_ALL=C` |
| self-compile argument paths | relative `-I current/lib` (11 characters) and `current/src/compiler.talma` (26 characters) |
| fixed-probe argument paths | relative `-I current/lib` and `tests/fixtures/current/k14_select_probe.talma` (45 characters) |
| multi-compile fixed root | `/tmp/mcl169879ec59cc2db608ebb4e55`, 33 characters; fixed input path `/tmp/mcl169879ec59cc2db608ebb4e55/tests/fixtures/current/k14_select_probe.talma`, 79 characters; driver path `/tmp/mcl169879ec59cc2db608ebb4e55/tests/fixtures/current/multi_compile_driver.talma`, 83 characters; library path `/tmp/mcl169879ec59cc2db608ebb4e55/current/lib` |
| scratch directory | `/tmp/compiler-lifetime-profile-1798646070/`; ephemeral; scratch scripts, interposer, instrumented outputs, and compiler copies are not committed |
| fixed input | `tests/fixtures/current/k14_select_probe.talma`, 3,973 bytes, sha256 `c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`, 0 data declarations |
| driver source | `tests/fixtures/current/multi_compile_driver.talma`, sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec` |
| mark source | `tests/fixtures/current/multi_compile_mark.c`, sha256 `865de7a286208693f4357158f1bc9b8b7564edcf8ab36aaf1cf65ab762358f5f` |

Scratch instruments:

| path | bytes | sha256 | use |
|---|---:|---|---|
| `/tmp/compiler-lifetime-profile-1798646070/interposer.c` | 10,099 | `b83f5c70719a9d33767060a05d796a75adba6c132d34291486a677a181730764` | scratch libc `malloc`/`free` interposer with size and return-address tables and `talma_mc_snapshot` |
| `/tmp/compiler-lifetime-profile-1798646070/interposer.so` | 22,128 | `9509baedeff0bc140490325bd9308a205a957bd96bee2560716967ced173abf5` | built with `cc -shared -fPIC -O2 ... -ldl`; loaded by `LD_PRELOAD` |
| `/tmp/compiler-lifetime-profile-1798646070/run_measure.py` | 1,110 | `f6910e1f64cea8a4b4d16cd2d3d39f567c291a42fcd999b71828a8d7685949e0` | capped runner for self-compile and fixed-probe runs |
| `/tmp/compiler-lifetime-profile-1798646070/analyze_report.py` | 3,404 | `2ddf5aea73a77a1b42c1d968ee37f3a9913aafe25a4d8b91fb2659a00a10fdc2` | histogram reconciliation and symbol aggregation |
| `/tmp/compiler-lifetime-profile-1798646070/parse_report.py` | 4,812 | `27b29be9495a98afebcafb8e847920d621cb592bf75ebd15983e994d62392107` | initial report parser and site resolver |
| `/tmp/compiler-lifetime-profile-1798646070/mc_measure.py` | 12,149 | `2a96252c57c5f0a9054285029e2351081a8722072f4ffad4d777bebdd3b0f3d5` | scratch multi-compile build, run, equality, determinism, and Valgrind driver |

The scratch interposer is loaded for self-compile, fixed-probe, and multi-compile driver runs. The scratch runner sets the recorded `RLIMIT_AS`, `RLIMIT_CPU`, `RLIMIT_CORE`, wall timeout, and `LC_ALL=C` before executing the target command. The multi-compile script builds its temporary compiler, driver, and helper under a separate scratch directory and removes that directory after the run. The fixed-length root symlink is removed after each run. The session scratch path is ephemeral; this record stands on its recorded numbers, commands, conditions, and hashes.

Exact build and self-compile/fixed-probe commands:

```sh
cd /home/hakim/Projects/talma-public
SESSION=/tmp/compiler-lifetime-profile-1798646070
assembler/target/release/talma_assembler current/frozen.clif "$SESSION/build/compiler.o"
cc -o "$SESSION/build/compiler" "$SESSION/build/compiler.o"
cp -p "$SESSION/build/compiler" "$SESSION/normalized/compiler"
cc -shared -fPIC -O2 -o "$SESSION/interposer.so" "$SESSION/interposer.c" -ldl
for i in 1 2; do
  python3 "$SESSION/run_measure.py" 4000000000 60 \
    "$SESSION/runs/self_$i.clif" "$SESSION/runs/self_$i.err" \
    env LD_PRELOAD="$SESSION/interposer.so" \
    CLP_REPORT="$SESSION/runs/self_$i.report" \
    "$SESSION/normalized/compiler" -I current/lib current/src/compiler.talma
done
for i in 1 2; do
  python3 "$SESSION/run_measure.py" 4000000000 60 \
    "$SESSION/runs/probe_$i.clif" "$SESSION/runs/probe_$i.err" \
    env LD_PRELOAD="$SESSION/interposer.so" \
    CLP_REPORT="$SESSION/runs/probe_$i.report" \
    "$SESSION/normalized/compiler" -I current/lib \
    tests/fixtures/current/k14_select_probe.talma
done
python3 "$SESSION/analyze_report.py" "$SESSION/runs/self_1.report" \
  "$SESSION/build/compiler" alloc
python3 "$SESSION/analyze_report.py" "$SESSION/runs/probe_1.report" \
  "$SESSION/build/compiler" alloc
```

Exact multi-compile command and the commands run inside the scratch script:

```sh
cd /home/hakim/Projects/talma-public
python3 /tmp/compiler-lifetime-profile-1798646070/mc_measure.py \
  --out /tmp/compiler-lifetime-profile-1798646070/runs/mc.json
```

```text
assembler/target/release/talma_assembler current/frozen.clif $SCRATCH/seed.o
cc -o $SCRATCH/seed_compiler $SCRATCH/seed.o
$SCRATCH/seed_compiler -I $LINK/current/lib $LINK/tests/fixtures/current/multi_compile_driver.talma > $SCRATCH/driver.clif
assembler/target/release/talma_assembler $SCRATCH/driver.clif $SCRATCH/driver.o
cc -O2 -c tests/fixtures/current/multi_compile_mark.c -o $SCRATCH/mark.o
cc -o $SCRATCH/driver $SCRATCH/driver.o $SCRATCH/mark.o -ldl
$SCRATCH/seed_compiler -I $LINK/current/lib $LINK/tests/fixtures/current/k14_select_probe.talma > $SCRATCH/production.clif
LD_PRELOAD=/tmp/compiler-lifetime-profile-1798646070/interposer.so \
  TALMA_MC_DIR=$SCRATCH/run$i TALMA_MC_REPORT=$SCRATCH/run$i.raw \
  TALMA_MC_MAX_CYCLE=6 LC_ALL=C $SCRATCH/driver \
  -I $LINK/current/lib $LINK/tests/fixtures/current/k14_select_probe.talma
TALMA_MC_DIR=$SCRATCH/valgrind TALMA_MC_REPORT=$SCRATCH/valgrind.raw \
  TALMA_MC_MAX_CYCLE=2 LC_ALL=C valgrind --leak-check=no $SCRATCH/driver \
  -I $LINK/current/lib $LINK/tests/fixtures/current/k14_select_probe.talma
```

The multi-compile scratch build produced `driver.clif` 1,759,457 bytes sha256 `60513c8adb0a804eaca384d71ad090772ac1eda57d88b933e68dffe9f03dad45`, driver binary 513,592 bytes sha256 `82a5d048c7af5ae1e61157e48496573bd559650671c02703e339a95354443fb5`, and production compiler output 16,491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`.

The driver omits only the root's dead self-test `sumAcc` closure computation; its pass sequence matches `current/src/compiler.talma` through `mlLoadProgram`, `expandDataDecls (monoForms forms)`, `lowerStringLits`, the prelude injection sequence, `appendDropWalkers`, `elaborate`, `unrollDefns`, `captureRewriteDefns`, `inlineLeafCalls`, `liftLambdas`, `typeCheck`, `bufNew`, `cwMake`, `emitTargetMarker`, `emitProgram`, `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`.

The current driver and mark fixtures are byte-identical to their historical pre-cleanup copies at `pre-cleanup:current/test/multi_compile_driver.talma` and `pre-cleanup:current/test/multi_compile_mark.c`; the historical files remain historical pointers, not current measurements.

## Self-compile measurement

Interposer exit status was 0 for both self-compile runs. Run 1 wall time was 0.515192 s and run 2 wall time was 0.515098 s under the recorded caps. Both runs emitted 1,759,195 bytes with sha256 `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4`, equal to `current/frozen.clif` byte-for-byte. Both runs recorded identical totals, identical 125-class allocation histograms, identical 122-class live histograms, and identical live attribution.

| metric | run 1 | run 2 | benchmark cross-reference |
|---|---:|---:|---:|
| exit status | 0 | 0 | n/a |
| stdout bytes | 1,759,195 | 1,759,195 | n/a |
| stdout sha256 | `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` | `7ebdd459e265448d5d71a797f067cd9e82dde104ed17622fde2db9d6d71f80a4` | n/a |
| malloc count | 3,249,870 | 3,249,870 | 3,249,872 |
| free count | 39,049 | 39,049 | 39,051 |
| live count | 3,210,821 | 3,210,821 | 3,210,821 |
| invalid free count | 0 | 0 | not recorded |
| double free count | 0 | 0 | not recorded |
| requested bytes | 115,466,056 | 115,466,056 | 115,466,312 |
| freed requested bytes | 10,626,456 | 10,626,456 | not recorded |
| live requested bytes | 104,839,600 | 104,839,600 | not recorded |
| peak live requested bytes | 108,775,144 | 108,775,144 | not recorded |

The benchmark cross-reference is the current `BENCHMARKS.md` compiler record at the same seed and source; `BENCHMARKS.md` was not edited. The fresh record differs from the benchmark reference by 2 malloc calls, 2 free calls, and 256 requested bytes, with equal live count 3,210,821. The exact delta is not isolated; the benchmark interposer at `benchmarks/compiler/run.sh:438-455` reports through `fprintf` and the benchmark command path differs from this profile's relative argument paths. That cause is a labeled hypothesis; the test is to run both interposers with identical paths and environment.

The scratch interposer records one exact requested-size bin per distinct libc `malloc` size; no size classes are merged. Bytes are requested bytes, not allocator usable sizes. The allocation histogram sums to 3,249,870 blocks and 115,466,056 bytes; the live histogram sums to 3,210,821 blocks and 104,839,600 bytes. Both sums reconcile exactly with the recorded totals.

### Self-compile size histogram

| size | alloc blocks | alloc bytes | live blocks | live bytes |
|---:|---:|---:|---:|---:|
| 0 | 387 | 0 | 387 | 0 |
| 8 | 11223 | 89784 | 10876 | 87008 |
| 16 | 756648 | 12106368 | 749516 | 11992256 |
| 24 | 265744 | 6377856 | 265420 | 6370080 |
| 32 | 946609 | 30291488 | 931418 | 29805376 |
| 40 | 904923 | 36196920 | 904666 | 36186640 |
| 48 | 277329 | 13311792 | 277273 | 13309104 |
| 56 | 2446 | 136976 | 2329 | 130424 |
| 64 | 55678 | 3563392 | 54043 | 3458752 |
| 72 | 727 | 52344 | 705 | 50760 |
| 80 | 14001 | 1120080 | 866 | 69280 |
| 88 | 7830 | 689040 | 7818 | 687984 |
| 96 | 2252 | 216192 | 2243 | 215328 |
| 104 | 268 | 27872 | 257 | 26728 |
| 112 | 276 | 30912 | 274 | 30688 |
| 120 | 159 | 19080 | 156 | 18720 |
| 128 | 1809 | 231552 | 1563 | 200064 |
| 136 | 85 | 11560 | 85 | 11560 |
| 144 | 104 | 14976 | 104 | 14976 |
| 152 | 57 | 8664 | 57 | 8664 |
| 160 | 67 | 10720 | 67 | 10720 |
| 168 | 43 | 7224 | 43 | 7224 |
| 176 | 39 | 6864 | 39 | 6864 |
| 184 | 30 | 5520 | 30 | 5520 |
| 192 | 42 | 8064 | 42 | 8064 |
| 200 | 27 | 5400 | 27 | 5400 |
| 208 | 29 | 6032 | 29 | 6032 |
| 216 | 22 | 4752 | 22 | 4752 |
| 224 | 22 | 4928 | 22 | 4928 |
| 232 | 15 | 3480 | 15 | 3480 |
| 240 | 14 | 3360 | 14 | 3360 |
| 248 | 12 | 2976 | 12 | 2976 |
| 256 | 233 | 59648 | 123 | 31488 |
| 264 | 8 | 2112 | 8 | 2112 |
| 272 | 7 | 1904 | 7 | 1904 |
| 280 | 7 | 1960 | 7 | 1960 |
| 288 | 6 | 1728 | 6 | 1728 |
| 296 | 6 | 1776 | 6 | 1776 |
| 304 | 5 | 1520 | 5 | 1520 |
| 312 | 4 | 1248 | 4 | 1248 |
| 320 | 4 | 1280 | 4 | 1280 |
| 328 | 4 | 1312 | 4 | 1312 |
| 336 | 4 | 1344 | 4 | 1344 |
| 344 | 4 | 1376 | 4 | 1376 |
| 352 | 4 | 1408 | 4 | 1408 |
| 360 | 4 | 1440 | 4 | 1440 |
| 368 | 4 | 1472 | 4 | 1472 |
| 376 | 4 | 1504 | 4 | 1504 |
| 384 | 4 | 1536 | 4 | 1536 |
| 392 | 4 | 1568 | 4 | 1568 |
| 400 | 4 | 1600 | 4 | 1600 |
| 408 | 4 | 1632 | 4 | 1632 |
| 416 | 4 | 1664 | 4 | 1664 |
| 424 | 4 | 1696 | 4 | 1696 |
| 432 | 4 | 1728 | 4 | 1728 |
| 440 | 5 | 2200 | 5 | 2200 |
| 448 | 4 | 1792 | 4 | 1792 |
| 456 | 4 | 1824 | 4 | 1824 |
| 464 | 4 | 1856 | 4 | 1856 |
| 472 | 4 | 1888 | 4 | 1888 |
| 480 | 4 | 1920 | 4 | 1920 |
| 488 | 4 | 1952 | 4 | 1952 |
| 496 | 4 | 1984 | 4 | 1984 |
| 504 | 2 | 1008 | 2 | 1008 |
| 512 | 125 | 64000 | 25 | 12800 |
| 520 | 2 | 1040 | 2 | 1040 |
| 528 | 2 | 1056 | 2 | 1056 |
| 536 | 1 | 536 | 1 | 536 |
| 544 | 1 | 544 | 1 | 544 |
| 552 | 1 | 552 | 1 | 552 |
| 560 | 1 | 560 | 1 | 560 |
| 568 | 1 | 568 | 1 | 568 |
| 576 | 1 | 576 | 1 | 576 |
| 584 | 1 | 584 | 1 | 584 |
| 592 | 1 | 592 | 1 | 592 |
| 600 | 1 | 600 | 1 | 600 |
| 608 | 1 | 608 | 1 | 608 |
| 616 | 1 | 616 | 1 | 616 |
| 624 | 1 | 624 | 1 | 624 |
| 632 | 1 | 632 | 1 | 632 |
| 640 | 1 | 640 | 1 | 640 |
| 648 | 1 | 648 | 1 | 648 |
| 656 | 1 | 656 | 1 | 656 |
| 664 | 1 | 664 | 1 | 664 |
| 672 | 1 | 672 | 1 | 672 |
| 680 | 1 | 680 | 1 | 680 |
| 688 | 1 | 688 | 1 | 688 |
| 696 | 1 | 696 | 1 | 696 |
| 704 | 1 | 704 | 1 | 704 |
| 712 | 1 | 712 | 1 | 712 |
| 720 | 1 | 720 | 1 | 720 |
| 728 | 1 | 728 | 1 | 728 |
| 736 | 1 | 736 | 1 | 736 |
| 744 | 1 | 744 | 1 | 744 |
| 752 | 1 | 752 | 1 | 752 |
| 760 | 1 | 760 | 1 | 760 |
| 768 | 1 | 768 | 1 | 768 |
| 776 | 1 | 776 | 1 | 776 |
| 784 | 1 | 784 | 1 | 784 |
| 792 | 1 | 792 | 1 | 792 |
| 800 | 1 | 800 | 1 | 800 |
| 808 | 1 | 808 | 1 | 808 |
| 816 | 1 | 816 | 1 | 816 |
| 824 | 1 | 824 | 1 | 824 |
| 832 | 1 | 832 | 1 | 832 |
| 840 | 1 | 840 | 1 | 840 |
| 848 | 1 | 848 | 1 | 848 |
| 856 | 1 | 856 | 1 | 856 |
| 864 | 1 | 864 | 1 | 864 |
| 872 | 1 | 872 | 1 | 872 |
| 880 | 1 | 880 | 1 | 880 |
| 1024 | 94 | 96256 | 7 | 7168 |
| 2048 | 84 | 172032 | 3 | 6144 |
| 4096 | 81 | 331776 | 15 | 61440 |
| 8192 | 59 | 483328 | 15 | 122880 |
| 11856 | 2 | 23712 | 0 | 0 |
| 16384 | 31 | 507904 | 16 | 262144 |
| 32768 | 13 | 425984 | 4 | 131072 |
| 65536 | 28 | 1835008 | 5 | 327680 |
| 131072 | 7 | 917504 | 1 | 131072 |
| 131088 | 1 | 131088 | 1 | 131088 |
| 262144 | 4 | 1048576 | 1 | 262144 |
| 524288 | 3 | 1572864 | 1 | 524288 |
| 1048576 | 1 | 1048576 | 0 | 0 |
| 2097152 | 1 | 2097152 | 0 | 0 |
| total | 3249870 | 115466056 | 3210821 | 104839600 |

### Self-compile call-site attribution

The attribution method stores `__builtin_return_address(0)` from each `malloc` call in the interposer's live-block table, subtracts the main executable base from `dl_iterate_phdr` at exit, and aggregates live blocks and bytes by relative return address. A Python resolver maps each relative address to the nearest preceding symbol in `nm -n` output for the compiled compiler binary.

`addr2line -f` reported no line table for compiler-generated functions, so source file and line references in the inventory come from current source reading, not from DWARF. The method merges multiple call sites inside one symbol, has no call stack, and does not separate inlined or cloned call sites. All 3,210,821 live blocks and 104,839,600 live bytes map to 144 symbols in the main executable; external or unknown live blocks are 0. The table below lists the 30 largest symbols by live bytes and groups the remaining 114 symbols.

| symbol | live blocks | live bytes | call sites |
|---|---:|---:|---:|
| `D$$cmp_2flexer$$lsAdvance` | 880920 | 35236800 | 2 |
| `D$$cmp_2femit$$cwWithBuf` | 677328 | 21674496 | 1 |
| `D$$cmp_2fbase$$listNew` | 251814 | 7616352 | 2 |
| `v$$cmp_2ftypes$$SList` | 83586 | 4012128 | 1 |
| `v$$cmp_2ftypes$$SIdent` | 76306 | 3662688 | 1 |
| `v$$cmp_2ftypes$$TIdent` | 62734 | 3011232 | 1 |
| `D$$cmp_2fbase$$bufNew` | 66554 | 2849448 | 2 |
| `D$$cmp_2fbase$$listGrow` | 9710 | 2548352 | 1 |
| `D$$cmp_2femit$$cwFreshV` | 69770 | 1674480 | 2 |
| `D$$cmp_2fparser$$pp` | 98307 | 1572912 | 1 |
| `v$$cmp_2ftypes$$Prim` | 53678 | 1288272 | 1 |
| `D$$cmp_2flexer$$lexIdent` | 62734 | 1003744 | 1 |
| `D$$cmp_2flexer$$lexOneGo` | 59654 | 954464 | 2 |
| `v$$cmp_2ftypes$$TLParen` | 29827 | 954464 | 1 |
| `v$$cmp_2ftypes$$TRParen` | 29827 | 954464 | 1 |
| `v$$cmp_2ftypes$$TCall` | 17866 | 857568 | 1 |
| `D$$cmp_2fprelude$$lowerExpr` | 53357 | 853712 | 1 |
| `D$$cmp_2frc$$crwTerm` | 53353 | 853648 | 14 |
| `v$$cmp_2ftypes$$Long` | 49586 | 793376 | 1 |
| `v$$cmp_2ftypes$$TVar` | 23575 | 754400 | 1 |
| `v$$cmp_2ftypes$$TLet` | 15615 | 749520 | 1 |
| `D$$cmp_2ftypes$$tEnvExtend` | 22310 | 713920 | 1 |
| `v$$cmp_2ftypes$$DefnEntry` | 7412 | 652256 | 1 |
| `v$$cmp_2ftypes$$TBuiltin` | 12084 | 580032 | 1 |
| `D$$cmp_2femit$$collectRefs` | 30977 | 495632 | 4 |
| `D$$cmp_2frc$$collectLambdas` | 30976 | 495616 | 3 |
| `D$$cmp_2fnames$$synthAccessorName` | 29607 | 473712 | 1 |
| `D$$cmp_2femit$$eenvExtend` | 13256 | 424192 | 1 |
| `D$$cmp_2frc$$crwTermArgs` | 14491 | 393904 | 1 |
| `D$$cmp_2femit$$emitTVarValue` | 23563 | 377008 | 1 |
| remaining 114 symbols | 300044 | 6356808 | 135 |

## Fixed-probe measurement

Interposer exit status was 0 for both fixed-probe runs. Run 1 wall time was 0.016154 s and run 2 wall time was 0.032179 s under the recorded caps; the wall values are single observations and are not a timing claim. Both runs emitted 16,491 bytes with sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, and both runs recorded identical totals and histograms.

| metric | run 1 | run 2 |
|---|---:|---:|
| exit status | 0 | 0 |
| stdout bytes | 16,491 | 16,491 |
| stdout sha256 | `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` | `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` |
| malloc count | 27,211 | 27,211 |
| free count | 323 | 323 |
| live count | 26,888 | 26,888 |
| invalid free count | 0 | 0 |
| double free count | 0 | 0 |
| requested bytes | 989,712 | 989,712 |
| freed requested bytes | 150,848 | 150,848 |
| live requested bytes | 838,864 | 838,864 |
| peak live requested bytes | 951,984 | 951,984 |

The fixed-probe allocation histogram sums to 27,211 blocks and 989,712 bytes; the live histogram sums to 26,888 blocks and 838,864 bytes. Both reconcile exactly with the totals. The probe declares no `data` types, so it creates no `vEntry` records and no synthesized `data` names; the live attribution table has no `vEntry` or `names` bucket.

### Fixed-probe size histogram

| size | alloc blocks | alloc bytes | live blocks | live bytes |
|---:|---:|---:|---:|---:|
| 0 | 31 | 0 | 31 | 0 |
| 8 | 64 | 512 | 57 | 456 |
| 16 | 7334 | 117344 | 7219 | 115504 |
| 24 | 2759 | 66216 | 2738 | 65712 |
| 32 | 8712 | 278784 | 8603 | 275296 |
| 40 | 5485 | 219400 | 5484 | 219360 |
| 48 | 2367 | 113616 | 2367 | 113616 |
| 56 | 2 | 112 | 2 | 112 |
| 64 | 202 | 12928 | 192 | 12288 |
| 80 | 22 | 1760 | 0 | 0 |
| 88 | 145 | 12760 | 145 | 12760 |
| 96 | 30 | 2880 | 30 | 2880 |
| 104 | 1 | 104 | 0 | 0 |
| 128 | 22 | 2816 | 5 | 640 |
| 232 | 2 | 464 | 0 | 0 |
| 256 | 15 | 3840 | 9 | 2304 |
| 512 | 5 | 2560 | 3 | 1536 |
| 1024 | 2 | 2048 | 0 | 0 |
| 2048 | 2 | 4096 | 0 | 0 |
| 4096 | 3 | 12288 | 1 | 4096 |
| 4112 | 1 | 4112 | 1 | 4112 |
| 8192 | 2 | 16384 | 1 | 8192 |
| 16384 | 1 | 16384 | 0 | 0 |
| 32768 | 1 | 32768 | 0 | 0 |
| 65536 | 1 | 65536 | 0 | 0 |
| total | 27211 | 989712 | 26888 | 838864 |

### Fixed-probe call-site attribution

The fixed-probe attribution uses the same interposer, base subtraction, and `nm -n` resolution as self-compile. All 26,888 live blocks and 838,864 live bytes map to 98 main-executable symbols with 0 external or unknown live blocks. The table lists the 20 largest symbols by live bytes and groups the remaining 78 symbols.

| symbol | live blocks | live bytes | call sites |
|---|---:|---:|---:|
| `D$$cmp_2flexer$$lsAdvance` | 5043 | 201720 | 2 |
| `D$$cmp_2femit$$cwWithBuf` | 6025 | 192800 | 1 |
| `D$$cmp_2fbase$$listNew` | 2664 | 78184 | 2 |
| `v$$cmp_2ftypes$$SList` | 769 | 36912 | 1 |
| `v$$cmp_2ftypes$$SIdent` | 597 | 28656 | 1 |
| `v$$cmp_2ftypes$$TIdent` | 547 | 26256 | 1 |
| `v$$cmp_2ftypes$$Prim` | 857 | 20568 | 1 |
| `D$$cmp_2femit$$cwFreshV` | 844 | 20256 | 2 |
| `D$$cmp_2fbase$$listGrow` | 44 | 18112 | 1 |
| `D$$cmp_2fparser$$pp` | 1033 | 16528 | 1 |
| `v$$cmp_2ftypes$$DefnEntry` | 145 | 12760 | 1 |
| `v$$cmp_2ftypes$$Long` | 796 | 12736 | 1 |
| `D$$cmp_2flexer$$lexOneGo` | 670 | 10720 | 2 |
| `v$$cmp_2ftypes$$TLParen` | 335 | 10720 | 1 |
| `v$$cmp_2ftypes$$TRParen` | 335 | 10720 | 1 |
| `v$$cmp_2ftypes$$TBuiltin` | 222 | 10656 | 1 |
| `D$$cmp_2flexer$$lexIdent` | 547 | 8752 | 1 |
| `D$$cmp_2frc$$crwTerm` | 469 | 7504 | 8 |
| `D$$cmp_2fprelude$$lowerExpr` | 382 | 6112 | 1 |
| `v$$cmp_2ftypes$$SInt` | 145 | 5800 | 1 |
| remaining 78 symbols | 4419 | 102392 | 97 |

## Ownership inventory from current source

This inventory combines the measured self-compile and fixed-probe live attribution with current source reading. Line numbers refer to the current tree at `1ffd8cb9`. The categories partition the measured self-compile live heap exactly: 3,210,821 blocks and 104,839,600 bytes across the seven candidate buckets below, and the fixed-probe partition also sums to 26,888 blocks and 838,864 bytes. Measured counts are labeled measured; counts derived by summing measured symbol buckets or by an exact source relation are labeled derived; entries with no isolated bucket are labeled source-read.

| module | state and category | allocation site | owner or free site | retained count and bytes | classification | evidence kind |
|---|---|---|---|---|---|---|
| `cmp/lexer` | lexer state tuple and token/state result tuples | `lexer.talma:40-41 lsMake`; `:66-69 lsAdvance`; `:143-154 lexOne`; `:164-181 lexOneGo`; `:232-239 lexIntFinish`; `:241-248 lexIdent`; `:271-281 lexStringStep` | missing free; tuples are returned and consumed per token or character and never released | self 1,009,094 blocks / 37,288,064 bytes; probe 6,415 / 223,720 | per-process residual; per-cycle growth | measured attribution and source read |
| `cmp/parser` | parser `(next, node)` pair tuples | `parser.talma:51 pp`; callers `parseUnitGo` and `parseListGo` | missing free; caller destructures the pair and retains only scalar fields or Surface nodes | self 98,307 / 1,572,912; probe 1,033 / 16,528 | per-process residual; per-cycle growth | measured attribution and source read |
| `cmp/emit` | code-writer thread tuples and per-node emit tuples | `emit.talma:14 cwMake`; `:25-26 cwWithBuf`; `:30-31 cwReset`; `:35-38 cwFreshV`; `:41-44 cwFreshB`; `:554-555 emitCtx`; `:1099-1101 emitCallArgs`; `:2234-2236 emitValueList`; 47 symbols total | missing free for cw and emit tuples; output buffer backing and state are released by `mlFreeOutputBuffer`, not the cw tuples | self 939,649 / 26,991,544; probe 8,500 / 244,064 | per-process residual; per-cycle growth | measured attribution and source read |
| `cmp/types` | raw type-environment, parameter, case, and table tuples; type-array buffers | `types.talma:658-659 tEnvExtend`; `:421 param`; `:431 caseCell`; `:478 fnTableNew`; `:854-859 fnSigToFnType` | missing free; `fnTable` entry and index lists stay in the list category | types raw self 33,834 / 979,960; probe 225 / 6,592 | per-process residual; per-cycle growth | measured attribution and source read |
| `cmp/rc` | rewrite tuples, arg/type arrays, literal-call tuples, and borrow-env tuples | `rc.talma:1043 crwTerm`; `:1258-1263 crwTermArgs`; `:998 wrapLitCall`; `:1589 collectLambdas`; `:929 litCollect`; `:255 m2Decide`; `:570 borrowEnvAdd` | missing free; some arg and type arrays are stored in rewritten Terms and cannot be freed before root drop | self 148,739 / 2,645,400; probe 1,348 / 23,176 | per-process residual; per-cycle growth | measured attribution and source read |
| `cmp/prelude`, `cmp/names`, `cmp/elab`, `cmp/unroll`, `cmp/data` | expression lowerer tuples, synthesized-name tuples, scope tuples, substitution arrays, leaf table, synthetic arg buffers | `prelude.talma:328 lowerExpr`, `:337 lowerExprList`, `:33 externName`; `names.talma:104 synthAccessorName`, `:57 synthTagName`, `:69 synthDropName`, `:77 synthCtorName`; `elab.talma:97 scopeExtend`, `:59 parseFnTypeForm`; `unroll.talma:177 substArgs`, `:517-520 leafTableBuild`; `data.talma:606-632` | missing free; `leafTableBuild` table and synthetic arg arrays have no release site | self prelude 92,021 / 1,502,000; names 30,435 / 486,960; elab 14,445 / 307,680; unroll 2,600 / 171,080; data 395 / 5,008; probe prelude 850 / 14,016; names 0; elab 110 / 2,360; unroll 5 / 4,176; data 1 / 16 | per-process residual; per-cycle growth | measured attribution and source read |
| `cmp/base` | raw list state cells and final backing blocks | `base.talma:224-227 listNew`; `:239-251 listGrow` | old backing freed in `listGrow` at `base.talma:250`; final backing and state have no free site | self 261,524 / 10,164,704; probe 2,708 / 96,296 | per-process residual; per-cycle growth after per-growth release | measured attribution and derived exact relation: 130,762 state cells = 121,052 `listNew` final backings + 9,710 `listGrow` final backings |
| `cmp/base` | raw buffer state cells and final backing blocks | `base.talma:14-17 bufNew`; `:33-45 bufGrow`; `:279-294 readAll` and `readAllGo` | old backing freed in `bufGrow` at `base.talma:44` and `readAllGo` growth at `:294`; final output and source buffers freed by `mlFreeOutputBuffer` and `mlFreeSourceBuffers`; final backing and state of surviving buffers have no free site | self 66,740 / 2,885,384; probe 56 / 2,144 | per-process residual; per-cycle growth after per-growth release | measured attribution and derived exact relation: 33,370 state cells = 33,184 `bufNew` final backings + 186 `bufGrow` final backings |
| `cmp/types` | ADT cells for Token, Surface, Term, Type, CoreType, CallConv, FnSig, FnEntry, DataEntry, DefnEntry, and Program | `types.talma:33 Token`; `:44 Surface`; `:88 Term`; `:125 FnSig`; `:129 FnEntry`; `:133 DataEntry`; `:179 DefnEntry`; `:188 Program`; `:219 Type`; `:233 CoreType`; `:256 CallConv`; constructors synthesized by the data desugarer | missing root drop and missing per-cell free; no destructor | self 503,490 / 19,686,120 (Token 128,154 / 5,154,552; Surface 165,943 / 7,920,768; Term 87,052 / 3,562,536; Type and CoreType and CallConv 111,176 / 2,221,760; FnSig and FnEntry and DataEntry and DefnEntry and Program 11,165 / 826,504); probe 5,584 / 204,912 | per-process residual; per-cycle growth | measured attribution and derived family sums |
| `cmp/types` | 56-byte variant-table `vEntry` records | `types.talma:308-321 vEntry`, `malloc 56` at `:310` | `types.talma:342-351 freeVtEntries` and `freeVtEntriesGo`, called at `compiler.talma:108`; vt list state and backing stay in the list category | 0 live blocks at exit; no live bucket | freed per process and per cycle | source read and measured absence in live attribution |
| `cmp/loader` | module records, context record, entry records, localAll pair cells, roots pair cells, stored export/extern/external tuple cells, and module/context list state and backing | `loader.talma:23 mlAlloc`; `:37 mlModNew`; `:75 mlCtxNew`; `:93 mlEntryNew`; `:195 mlPair` via `mlPushLocalThen`, `mlFinishRoot`, `mlParseCliArgs`; `mlCollectExportNamesGo`, `mlCollectExternName`, and stored record sites | `loader.talma:2278 mlReleaseStoredRecords`; `:2399 mlReleaseAllocRecords`; `:2336 mlFreeModuleAllocRecordsGo`; `:2377 mlFreeContextRecord`; `:2354 mlFreeRootPairsGo`; `:2315 mlFreeLocalPairsList`; `:375 mlFreeListStateAndBacking`; individual `free` sites at `:2304`, `:2311`, `:2322`, `:2345`, `:2358`, `:2386` | 0 live blocks at exit; no live bucket | freed per process and per cycle | source read and measured absence in live attribution |
| `cmp/loader` | rewrite environment and type-parameter environment pair cells | `loader.talma:1428-1432 mlEnvAdd` and `:1492-1498 mlTypeParamEnvGo`, both through `:195 mlPair` | missing free | self 9,547 / 152,752; probe 52 / 832 | per-process residual; per-cycle growth | measured attribution and source read |
| `cmp/loader` | label, encoded-id, mangled-name, and search-path buffers created through `bufNew` | `loader.talma:475 mlMakeLabel`; `:144 mlEncodeId`; `:156 mlMangleName`; `:461 mlBuildPath` | missing free for final buffer state and backing; slices from these buffers are stored in module fields or consumed during search; release requires ordering before module and Surface teardown | included in base buffer and list categories; not separately measured | per-process residual; per-cycle growth | source read; caller split is approximate within base buffer category |
| `cmp/borrow`, `cmp/rc` | borrow-signature table, mask arrays, sort array, and borrow-env tuples | `borrow.talma:471 buildBorrowSigsFix`; `:441 sortBorrowSigs` arr; `:332` mask arrays; `rc.talma:570 borrowEnvAdd` | `borrow.talma:456-469 freeBorrowSigs` frees masks, entries, and list; `sortBorrowSigs` frees sort array and superseded list at `:445-448`; called at `rc.talma:31`; borrow-env tuples have no free site | borrow-env tuple residual self 257 / 6,168; probe not present in live table; tables 0 live blocks at exit | tables freed per process and cycle; borrow-env tuples per-process residual | measured attribution and source read |
| `cmp/reuse` | transmute builtin arg buffers | `reuse.talma:505-506 buildStoreI64`; `:513-514 tGetFieldAddr` | missing free | 0 live blocks in self-compile and fixed-probe attribution; no measured bucket on these inputs | per-process residual when executed; not observed live on these inputs | source read and measured absence; does not establish absence on other inputs |
| `cmp/diag` | 16-byte static `mlDiagState` and fatal-error diagnostic buffers | `diag.talma:11 mlDiagState` static bytes; `:45 lexDie` and `:60 mlDie` diagnostic `bufNew` | `diag.talma:21-23 mlDiagClear` called at `loader.talma:2408` clears the state each cycle; diagnostic buffers are allocated only on fatal error exit | 16 static bytes; 0 live heap buckets in successful runs | per-process mutable state cleared per cycle; error buffers per fatal error | source read |

Output and source buffer state is released per process and per cycle: `compiler.talma:100` creates the output buffer, `compiler.talma:106-107` calls `mlFreeOutputBuffer` and `mlFreeSourceBuffers`, `loader.talma:2227-2231` frees the output backing and state, `loader.talma:2241-2247` frees each source buffer and the source list backing and state, and `base.talma:294` frees abandoned `readAllGo` growth buffers. These categories contribute 0 live blocks at exit in the self-compile measurement.

The multi-compile fixed-input series releases 323 blocks and 150,848 requested bytes per cycle in total; that measured release combines loader record cleanup and root output/source release, and the split is not isolated by this interposer. Read-only `(bytes ...)` module data and stack storage are not libc `malloc` blocks and are outside the interposer.

## Multi-compile steady-state measurement

The multi-compile driver ran one warm-up cycle (cycle 0) plus N=6 measured cycles (cycles 1 through 6) of `tests/fixtures/current/k14_select_probe.talma` twice under `LD_PRELOAD` and `TALMA_MC_MAX_CYCLE=6`, at the fixed 33-character scratch root and the recorded 32 GB and 60 s caps.

Every cycle in both runs emitted 16,491 bytes with sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`, equal to the production compiler output and to cycle 1. Every cycle performed positive allocation: `malloc_delta=27210` and `requested_delta=989680` on cycles 1 through 6. Every cycle recorded zero invalid free and zero double free, `free <= malloc`, `live == malloc - free`, and `requested_bytes == freed_requested_bytes + live_requested_bytes`.

| cycle | malloc | free | live | live delta | malloc delta | requested bytes | requested delta | freed requested bytes | live requested bytes | live bytes delta | peak requested bytes | peak RSS KiB | invalid free | double free |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 27,210 | 318 | 26,892 | 0 | 27,210 | 989,680 | 989,680 | 52,432 | 937,248 | 0 | 951,952 | 232,376 | 0 | 0 |
| 1 | 54,420 | 641 | 53,779 | 26,887 | 27,210 | 1,979,360 | 989,680 | 203,280 | 1,776,080 | 838,832 | 1,790,784 | 233,400 | 0 | 0 |
| 2 | 81,630 | 964 | 80,666 | 53,774 | 27,210 | 2,969,040 | 989,680 | 354,128 | 2,614,912 | 1,677,664 | 2,629,616 | 234,680 | 0 | 0 |
| 3 | 108,840 | 1,287 | 107,553 | 80,661 | 27,210 | 3,958,720 | 989,680 | 504,976 | 3,453,744 | 2,516,496 | 3,468,448 | 235,704 | 0 | 0 |
| 4 | 136,050 | 1,610 | 134,440 | 107,548 | 27,210 | 4,948,400 | 989,680 | 655,824 | 4,292,576 | 3,355,328 | 4,307,280 | 236,984 | 0 | 0 |
| 5 | 163,260 | 1,933 | 161,327 | 134,435 | 27,210 | 5,938,080 | 989,680 | 806,672 | 5,131,408 | 4,194,160 | 5,146,112 | 238,008 | 0 | 0 |
| 6 | 190,470 | 2,256 | 188,214 | 161,322 | 27,210 | 6,927,760 | 989,680 | 957,520 | 5,970,240 | 5,032,992 | 5,984,944 | 239,288 | 0 | 0 |

Run 2 recorded the same malloc, free, live, delta, requested-byte, freed-requested-byte, live-requested-byte, peak-requested-byte, invalid-free, double-free, output-byte, and output-sha256 values on every cycle. Run 2 peak RSS values for cycles 0 through 6 were 232,396, 233,420, 234,700, 235,980, 237,004, 238,028, and 239,308 KiB.

The same-binary control peak-requested-byte spread is 0 bytes; the maximum per-cycle absolute peak RSS difference between runs is 276 KiB (276 KiB at cycle 3, 20 KiB at the other six cycles), run 1 peak RSS is 239,288 KiB, and run 2 peak RSS is 239,308 KiB. The two runs are series-identical for all stable allocation and output fields.

Baseline-return statement: live blocks and live requested bytes do not return to the post-warm-up baseline on any measured cycle. Cycle 1 is 53,779 live blocks and 1,776,080 live requested bytes versus cycle 0 26,892 blocks and 937,248 bytes; each measured cycle adds 26,887 live blocks and 838,832 live requested bytes, while 323 blocks and 150,848 requested bytes are freed per cycle.

Peak requested bytes rise on every cycle from 951,952 to 5,984,944, and peak RSS rises on every cycle above the 276 KiB control spread. Output equality, positive per-cycle allocation, zero invalid free, zero double free, and deterministic series all hold, so T-C3 is `not met` for the live-block growth, live-requested-byte growth, peak-requested-byte growth, and peak-RSS growth reasons.

Valgrind check: `valgrind --leak-check=no` ran the driver with `TALMA_MC_MAX_CYCLE=2` (cycle 0 warm-up plus measured cycles 1 and 2) at the recorded 32 GB and 60 s caps with `LC_ALL=C` and no `LD_PRELOAD` interposer. It exited 0 in 0.350 s with `ERROR SUMMARY: 0 errors from 0 contexts` and `invalid_access=none`. `--leak-check=no` cannot assert leak cleanliness, Valgrind changes the execution environment, and the interposer snapshot values are not recorded in the Valgrind run because the interposer is not loaded; the check covers invalid memory access only.

`OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`. T-C3 remains `not met` in `docs/PERFORMANCE_MILESTONE.md`; no target is marked `met`, and F049 and F070 remain `carried`.

## Ordered candidate release targets

The candidate order is ordered by boundedness and expected T-C3 and process-lifetime effect: per-call transient tuples with no stored aliases come first, local loader rewrite pairs next, then final list and buffer backings, then the shared ADT graph root drop. The seven buckets partition the measured self-compile live heap and fixed-probe live heap exactly.

Retained counts are measured; expected per-cycle and self-compile effects are derived projections from the measured buckets and are not post-fix measurements. Each candidate needs its own before/after measurement and fire-on-fault arm in its own tier. No fix is decided or implemented by this profile.

| order | candidate state and module/functions | what must be freed per process or cycle | ownership and escape invariants and risk | retained self-compile (measured) | fixed-probe per-cycle bucket (measured; derived projection if released) | expected self-compile effect (derived) |
|---:|---|---|---|---|---|---|
| 1 | Lexer and parser transient raw tuples: `lexer.talma lsMake`, `lsAdvance`, `lexOne`, `lexOneGo`, `lexIntFinish`, `lexIdent`, `lexStringStep`; `parser.talma pp` | Free each state tuple and `(next, node)` pair after its last read per token or character; keep Token cells owned by the token list and Surface nodes owned by the parse result | Tuples are immediately destructured; lexer state is threaded forward and replaced; scalar fields are copied; stored token cells and Surface nodes must not be freed with the tuple. Main risk is freeing a state tuple before the caller reads its fields; aliasing risk is low after last read | 1,107,401 blocks / 38,860,976 bytes (37.07% of live bytes; lexer 1,009,094 / 37,288,064; parser 98,307 / 1,572,912) | 7,448 blocks / 240,248 bytes (28.64% of live bytes; 7,448 / 26,888 blocks) | 37.07% of measured live requested bytes if released with no replacement allocation |
| 2 | Emit code-writer thread tuples and per-node emit tuples: `emit.talma cwMake`, `cwWithBuf`, `cwReset`, `cwFreshV`, `cwFreshB`, `emitCtx`, `emitCallArgs`, `emitValueList`, and remaining emit tuple sites | Free each cw thread tuple and per-node emit tuple after its last read per emitted node; keep the output buffer state and backing owned by `mlFreeOutputBuffer`; keep Type and Term pointees borrowed from the program | cw tuples are threaded as immutable values and returned upward; the raw fields reference borrowed program graph pointers and must not free pointees; callers may hold a cw value across a write sequence. Main risks are stale cw values and cleanup ordering with the output buffer; aliasing risk is medium because 47 symbols share tuple shape | 939,649 blocks / 26,991,544 bytes (25.75% of live bytes) | 8,500 blocks / 244,064 bytes (29.10% of live bytes; 8,500 / 26,888 blocks) | 25.75% of measured live requested bytes if released with no replacement allocation |
| 3 | Remaining raw tuple and raw array scratch: `rc.talma crwTerm`, `crwTermArgs`, `wrapLitCall`, `collectLambdas`, `litCollect`, `m2Decide`, `borrowEnvAdd`; `prelude.talma lowerExpr`, `lowerExprList`, `externName`; `types.talma tEnvExtend`, `param`, `caseCell`, `fnTableNew`, `fnSigToFnType`; `names.talma synthAccessorName`, `synthTagName`, `synthDropName`, `synthCtorName`; `elab.talma scopeExtend`, `parseFnTypeForm`; `unroll.talma substArgs`, `leafTableBuild`; `data.talma` synthetic arg buffers | Free transient environment, scope, case, name, and lowerer tuples after their last read; free arg and type arrays only after the owning Term is no longer read; free the leaf table after leaf inlining completes | Many tuples and arrays escape into rewritten Term fields, Surface fields, and environments; some buffers are referenced by Terms until root drop. Main risks are freeing an array still referenced by a Term, stale element pointers, and cleanup ordering with the ADT graph; aliasing risk is medium to high for stored arrays and low for scope and env tuples | 322,470 blocks / 6,098,120 bytes (5.82% of live bytes; rc 148,739 / 2,645,400; prelude 92,021 / 1,502,000; types raw 33,834 / 979,960; names 30,435 / 486,960; elab 14,445 / 307,680; unroll 2,600 / 171,080; data 395 / 5,008; main 1 / 32) | 2,540 blocks / 50,368 bytes (6.00% of live bytes; 2,540 / 26,888 blocks) | 5.82% of measured live requested bytes if released with no replacement allocation; stored arrays need the root-drop dependency |
| 4 | Loader rewrite environment and type-parameter environment pair cells: `loader.talma mlEnvAdd` and `mlTypeParamEnvGo` through `mlPair` | Free each `(ptr, len)` pair cell after the rewrite environment or type-parameter environment is no longer read per process or cycle | Pair fields are unowned source slices and must not be freed through the pair; pair cells live in copied environment lists whose lifetime is bounded by module rewriting. Main risks are freeing a pair still read by a later rewrite pass and list ownership ordering; aliasing risk is medium | 9,547 blocks / 152,752 bytes (0.15% of live bytes) | 52 blocks / 832 bytes (0.10% of live bytes; 52 / 26,888 blocks) | 0.15% of measured live requested bytes if released with no replacement allocation |
| 5 | Raw list state cells and final backing blocks: `base.talma listNew` and `listGrow` | Free final backing block and 24-byte state cell once per list after all readers finish; old growth backings are already freed in `listGrow` | Lists are shared through raw handles in Surface, Term, loader, vt, and emitted values; backing blocks hold element pointers and slices into other cells. Main risks are stale element pointers, double free through shared handles, and cleanup ordering after ADT readers; aliasing risk is high | 261,524 blocks / 10,164,704 bytes (9.70% of live bytes; `listNew` 251,814 / 7,616,352; `listGrow` 9,710 / 2,548,352) | 2,708 blocks / 96,296 bytes (11.48% of live bytes; 2,708 / 26,888 blocks) | 9.70% of measured live requested bytes if released with no replacement allocation; requires shared-handle ownership proof |
| 6 | Raw buffer state cells and final backing blocks: `base.talma bufNew` and `bufGrow`, including loader label, encoded-id, mangled-name, and search-path buffers created through `bufNew` | Free final backing block and 24-byte state cell once per buffer after all readers finish; old growth backings are already freed in `bufGrow`; output and source buffers are already released at root | Buffer backings hold source slices, synthesized names, labels, and path strings stored in module and Surface fields. Main risks are stale pointer slices into freed backing blocks, freeing a buffer before module or Surface teardown, and double free through copied raw pointers; aliasing risk is high | 66,740 blocks / 2,885,384 bytes (2.75% of live bytes; `bufNew` 66,554 / 2,849,448; `bufGrow` 186 / 35,936) | 56 blocks / 2,144 bytes (0.26% of live bytes; 56 / 26,888 blocks) | 2.75% of measured live requested bytes if released with no replacement allocation; loader buffer slice split is source-read, not separately measured |
| 7 | Persistent ADT graph root drop: `types.talma` Token, Surface, Term, Type, CoreType, CallConv, FnSig, FnEntry, DataEntry, DefnEntry, and Program cells | Free each ADT cell once per process or cycle through a root traversal after emit finishes; list and buffer backing blocks associated with the graph follow candidates 5 and 6; `vEntry` records are already freed | Cells are shared and borrowed across raw i64 handles, Term and Type fields, parser token list borrows, environments, and loader slices; recursion depth and shared Type cells require ownership rules. Main risks are use-after-free, double free, stale shared pointers, and cleanup ordering; aliasing risk is high and this graph is the least bounded bucket | 503,490 blocks / 19,686,120 bytes (18.78% of live bytes; Token 128,154 / 5,154,552; Surface 165,943 / 7,920,768; Term 87,052 / 3,562,536; Type and CoreType and CallConv 111,176 / 2,221,760; entries and Program 11,165 / 826,504) | 5,584 blocks / 204,912 bytes (24.43% of live bytes; 5,584 / 26,888 blocks) | 18.78% of measured live requested bytes if released with no replacement allocation; depends on shared-handle and slice-lifetime proofs |

Shared candidate fields: owner `next compiler lifetime release tier`; trigger `architect dispatch of a bounded release tier based on this profile`; required evidence in a later tier is a before/after measurement on the recorded self-compile and fixed-probe protocol plus a fire-on-fault arm for removed release, double free, or stale reference.

The ordered percentages are derived from measured partitions and are not a fix decision or a promise of a T-C3 met outcome; T-C3 requires zero per-cycle growth, stable peaks, output equality, validity, positive allocation, and separately enumerated bounded persistent state.

## Instrument limits and uncertainties

- The interposer intercepts libc `malloc` and `free` calls only. It records requested bytes, not allocator usable sizes. It does not intercept `calloc`, `realloc`, `mmap`, or other allocators, and it cannot see stack, static data, non-libc storage, overreads, or every reference-count imbalance. It cannot establish leak cleanliness; a zero free count or live block count is not proof of leak absence or presence beyond the libc records.
- The interposer tracks live blocks in open-addressed `mmap` tables and adds its own table memory to process virtual memory; measured RSS includes the loader, runtime, and interposer tables. Peak requested bytes is the maximum observed live requested-byte total, not allocator RSS.
- Call-site attribution uses a single return address per `malloc`, resolved to the nearest preceding ELF text symbol. It merges multiple call sites inside one function, has no call stack, and cannot separate inlined or cloned sites. `addr2line` has no line table for the generated compiler functions, so source lines in the ownership inventory are source-read facts, not DWARF measurements.
- The self-compile and fixed-probe counts include process startup and depend on argument path lengths. The self-compile run used relative `-I current/lib` and source paths; the multi-compile run used a fixed 33-character scratch root and fixed relative paths. A different path length or environment yields different counts.
- The multi-compile driver measures the same compiler pass sequence as the root except the root's dead self-test `sumAcc` closure computation. It runs one warm-up and N=6 measured cycles; N=6 is a run count, not a pass/fail threshold. The marker snapshot occurs inside `talma_mc_cycle` before the cycle's `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries` calls complete, so each snapshot includes the preceding cycle's release accounting. The fixed input is the only multi-compile input and declares no data types, so it creates no `vEntry` records and no synthesized data names.
- Valgrind `--leak-check=no` covers a bounded run at `TALMA_MC_MAX_CYCLE=2` and cannot assert leak cleanliness; Valgrind changes the execution environment, and the run did not load the interposer, so it produces invalid-access evidence only.
- Measurements are from one host and one session. The candidate ordering is derived from measured buckets and source reading, not from a post-fix experiment. Historical `pre-cleanup:` records are attribution and protocol references only; their counts and line numbers are not current measurements.

## Falsifiers

- The self-compile measurement claim is falsified by a repeat under the recorded normalized compiler pathname, relative arguments, caps, and `LC_ALL=C` conditions that produces different totals, histogram bins, attribution totals, or stdout sha256, or by a live histogram or symbol-table sum that does not reconcile with `malloc`, `live`, `requested_bytes`, or `live_requested_bytes`.
- The fixed-probe measurement claim is falsified by a repeat under the recorded conditions that produces different totals, histograms, output sha256, or nonzero invalid or double free.
- The attribution claim is falsified by a repeat with live blocks outside the main executable, an unknown symbol bucket, or symbol aggregation whose block or byte sum differs from the live histogram.
- The multi-compile steady-state result is falsified by a repeat under the recorded fixed root and caps in which any measured cycle 1 through 6 returns live blocks and live requested bytes to the cycle 0 baseline, differs from cycle 1 or production output, fails positive allocation, reports invalid or double free, differs across the two runs on a stable allocation field, has peak requested bytes or peak RSS within the recorded control spread, or reports an invalid access under Valgrind.
- A candidate order is falsified by a bounded before/after tier measurement showing a later candidate has a smaller aliasing surface with a measured effect at least as large, by a candidate's measured release differing from its recorded bucket without a stated source delta, or by any release that adds invalid access, double free, output mismatch, or stale reference; each candidate requires its own fire-on-fault arm.
- The historical-pointer boundary is falsified by using a `pre-cleanup:` count or historical line as a current measurement without a current-seed run. The T-C3 `not met` outcome and the F049/F070 `carried` status are refuted only by a later recorded tier with before/after measurement, fire-on-fault arms, and a separate bounded persistent-state record satisfying the T-C3 definition in `docs/PERFORMANCE_MILESTONE.md`.

## References and tracked status

- `docs/FINDINGS.md`: F049 and F070 remain `carried`; F098 and F100 are `resolved` by `stage3c-stop-record`; F099 and F101 remain `open`; current-seed evidence is this profile; no closure claim is made for F049/F070.
- `docs/OWNERSHIP_ROOT_DROP.md`: ownership and root-drop design record, fixed trap-path policy, and post-design attribution corrections for F098/F100 and F099 state; stage 3c STOP status note.
- stage 3c branch `compiler-lifetime-t-env` at `37b4622536c4511a7dc6909466679f8854cd3a4e`: unmerged inspection-only STOP branch, seed 2,520,295 bytes sha256 `5e70f2e1b81242e4aeb2d0490663d95ee3c4b18ac94d49e4566633b66b5f6fac`, no PR, no tag, no post-measurement allowance.
- `docs/PERFORMANCE_MILESTONE.md`: T-C3 remains `not met`; the steady-state definition, target recorded values, and thresholds are unchanged.
- `BENCHMARKS.md`: compiler record cross-reference for self-compile `malloc=3249872 free=39051 live=3210821 requested_bytes=115466312`; this profile's fresh measurement is the current-seed record.
- `pre-cleanup:current/MULTI_COMPILE_BASELINE.md`, `pre-cleanup:current/test/multi_compile.py`, `pre-cleanup:current/test/multi_compile_driver.talma`, and `pre-cleanup:current/test/multi_compile_mark.c`: historical protocol and attribution pointers.
- `pre-cleanup:current/LIVE_HEAP_CLASSIFICATION.md` and `pre-cleanup:current/OWNERSHIP_RELEASE.md`: historical ownership-category and release pointers.
- `tests/fixtures/current/multi_compile_driver.talma`, `tests/fixtures/current/multi_compile_mark.c`, and `tests/fixtures/current/k14_select_probe.talma`: unchanged current fixtures; hashes are recorded above.
- `docs/INDEX.md`: documentation index entry for this profile.
