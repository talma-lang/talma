# literal_search layout-sensitivity record

This record classifies the `literal_search` wall change between `tier/tw3-static-bytes` and `tier/assembler-inline-candidate2` as a supported layout-sensitivity finding with the exact microarchitectural mechanism unisolated. Deterministic Callgrind `Ir` refuted the extra-instructions hypothesis, and the quiet-host wall regression reproduced at all three sizes. A bounded scratch layout check supported hot-function address layout as the cause. Tier `assembler-inline-candidate2` is kept, T-W1 remains `semi-met`, and no timing threshold or CI timing assertion applies.

## Decision and classification

Callgrind `Ir` decreased by 21 instructions on `literal_search` at each tested size, and the hot loops were instruction-identical. The extra-instructions hypothesis is refuted.

The quiet-host wall comparison measured child medians 16.96%, 18.35%, and 19.86% above parent at 16000000, 64000000, and 256000000 bytes. The child was slower at every size beyond trial spread, so the wall regression is not noise.

In scratch builds, padding functions that shifted `fillGo` and `scanGo` by 160 bytes put them at parent A's linked addresses and returned child B's wall medians near parent A's measured range, while remaining far from `B_base`; exact `pad160`-versus-`A_ref` differences are recorded below. Five other shifts of 67, 116, 148, 180, and 244 bytes stayed at child B's slow medians. The evidence supports hot-function address layout as the cause and does not isolate the microarchitectural feature.

Decision: keep tier `assembler-inline-candidate2` and accept the measured layout sensitivity. No source, seed, workload, gate, test, CI, `TIERS.md`, or `BENCHMARKS.md` change is made. T-W1 remains `semi-met`; this record changes no performance claim.

## Parent and child identities

| item | parent A | child B |
|---|---|---|
| tier tag | `tier/tw3-static-bytes` | `tier/assembler-inline-candidate2` |
| commit | `c4bd34b1bfc0b1dbada1f8b1bd33bc8c17cbb84a` | `c219b675f72e2bde5556b3bad8bad818882e6fec` |
| assembler sha256 | `efcff2dbf201942aaaf9f31e6a30d3131fad664fd7e8e43062b2ca8b75f46465` | `7d1a37a4062bfa3db9a4eef7ccac76d8f830003d1a42b8105f324b660b659241` |
| assembler bytes | 7162840 | 7356056 |
| compiler sha256 | `983adcb04811db1046d21a9e643b2de12d27a6a895c7622ba7556d9add6a9511` | `bc0ce39f154f415b62f968a2515f3022b576a0e724008c27d0570afa33efd357` |
| compiler bytes | 460744 | 460744 |
| seed sha256 | `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce` | same |
| seed bytes | 1569191 | 1569191 |
| compiler source sha256 | `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` | same |

Changed assembler sources: parent A `assembler/src/main.rs` is `b557617e83fd9dee7699bbd370672b7e6cc7d7dc6ccf0c46a01d98bcd0b27c44`. Child B has `assembler/src/main.rs` `ca3a55e8ff8a005d8e05b01e6517475e23ff2bce87758e48dba085487a2dfdd8` and new `assembler/src/inline_pass.rs` `fcd9e59132afaf8cf27e3a7ecdf9934e5d1d06c9d160ec8a6f5d3303a0e55c56`. The compiler source, seed, stdlib, and workload sources are byte-identical between the two tiers.

## Host, caps, and protocol

| item | value |
|---|---|
| host | `hakim-linux` |
| kernel | `Linux 7.3.8-378.current` |
| CPU | `AMD Ryzen 9 9950X3D 16-Core Processor` |
| cores | 32 |
| distro | `Solus 4.9 Serenity` |
| gcc | `gcc (Solus) 15.2.1 20260604` |
| rustc | `rustc 1.99.1 (58cf8f9c3 2026-10-13)` |
| Python | 3.14.11 |
| Valgrind | `valgrind-3.28.1` |
| callgrind_annotate | `callgrind_annotate-3.28.1` |
| objdump, nm, size | GNU Binutils 2.47.0 |
| session date | 2026-12-29 UTC |
| load average before wall run | `1.90 1.37 1.28 4/4647 2131` |
| load average after wall run | `1.90 1.37 1.28 5/4647 2201` |
| quiet check | passed before start and at each size; no process above 5% CPU |
| compile cap | `RLIMIT_AS=4000000000` bytes, 60 s CPU and wall cap |
| workload run cap | `RLIMIT_AS=32000000000` bytes, `RLIMIT_CPU=60`, 60 s wall watchdog |
| Callgrind cap | `RLIMIT_AS=32000000000` bytes, 120 s wall cap, no CPU cap |
| normalized pathname | `/tmp/inline-regression-XuZz9r/normalized/workload` |
| instrumentation | Callgrind `Ir` from `callgrind_annotate --threshold=100` `PROGRAM TOTALS`; wall from `python3 time.perf_counter` around one process lifecycle |

The raw evidence directory is `/tmp/inline-regression-XuZz9r/`, which is ephemeral scratch evidence; the committed record stands on its recorded numbers, commands, conditions, and limits. The sibling artifact directory under `talma-public-artifacts-2026-12-29/` was read-only in the implementer sandbox, and the full evidence index and command list are at `/tmp/inline-regression-XuZz9r/COMMANDS.md`. The main commands were:

```sh
git archive tier/tw3-static-bytes current assembler stdlib benchmarks/workloads | tar -x -C /tmp/inline-regression-XuZz9r/A
git archive tier/assembler-inline-candidate2 current assembler stdlib benchmarks/workloads | tar -x -C /tmp/inline-regression-XuZz9r/B
CARGO_TARGET_DIR=/tmp/inline-regression-XuZz9r/A/assembler/target cargo build --release --locked --manifest-path /tmp/inline-regression-XuZz9r/A/assembler/Cargo.toml
CARGO_TARGET_DIR=/tmp/inline-regression-XuZz9r/B/assembler/target cargo build --release --locked --manifest-path /tmp/inline-regression-XuZz9r/B/assembler/Cargo.toml
/tmp/inline-regression-XuZz9r/A/assembler/target/release/talma_assembler /tmp/inline-regression-XuZz9r/A/current/frozen.clif /tmp/inline-regression-XuZz9r/build/compilerA.o
cc -o /tmp/inline-regression-XuZz9r/binA/compiler /tmp/inline-regression-XuZz9r/build/compilerA.o
/tmp/inline-regression-XuZz9r/B/assembler/target/release/talma_assembler /tmp/inline-regression-XuZz9r/B/current/frozen.clif /tmp/inline-regression-XuZz9r/build/compilerB.o
cc -o /tmp/inline-regression-XuZz9r/binB/compiler /tmp/inline-regression-XuZz9r/build/compilerB.o
cp /tmp/inline-regression-XuZz9r/binA_w/literal_search /tmp/inline-regression-XuZz9r/normalized/workload
valgrind --tool=callgrind --callgrind-out-file=/tmp/inline-regression-XuZz9r/callgrind/literal_search_256000000_A_run1.callgrind --quiet /tmp/inline-regression-XuZz9r/normalized/workload 256000000
callgrind_annotate --threshold=100 /tmp/inline-regression-XuZz9r/callgrind/literal_search_256000000_A_run1.callgrind
```

For each workload, A and B compiled with their own compiler and stdlib root, then assembled with their own assembler and linked with `cc`. For each Callgrind row, one executable was copied to the normalized pathname and run with the `benchmarks/workloads/run.sh` arguments. The `dir_walk` tree held 16384 files with the runner layout and was shared by both sides. The workload wall comparison used one warm-up and N=9 timed process lifecycles, matching `benchmarks/workloads/run.sh`, and checked output parity before timing.

## Workload CLIF and inline pass

All five workload CLIF pairs were byte-identical with `cmp` exit code 0:

| workload | CLIF sha256 | bytes |
|---|---|---:|
| `literal_search` | `eaa370b5384af6ca62ce0b14ce04d852a6561f5a4cdab9cadf9e15e32ca26184` | 24794 |
| `dir_walk` | `3a4cd41912641cff40cf59f5224a2903f8aaf73f418ececaee8c53996f92fde7` | 70416 |
| `json_filter` | `5145acb0caeb7398d27ab15a8ea4cfe3c5e4e2a6dadc3ec4c193fb659bd2c242` | 49969 |
| `expr_interp` | `ff49251abda0fb152afbf895b30f23b3f5f55e9882b6dd0833efefcb93ea7797` | 27901 |
| `sort_map` | `d8ffd1f6662b28be4ef6318618260e1a55df0cfce6390da7262876ade849081a` | 22264 |

Child B `TALMA_ASM_INLINE_STATS=1` counts and inlined pairs from `nm -S` size deltas and disassembly:

| workload | functions | eligible callees | inlined sites | preserved roots | DCE functions | DCE data | inlined pairs |
|---|---:|---:|---:|---:|---:|---:|---|
| `literal_search` | 25 | 1 | 1 | 25 | 0 | 0 | `argsScanLen` into `argInto` |
| `dir_walk` | 64 | 2 | 2 | 64 | 0 | 0 | `argsScanLen` into `argInto`; `pathLastSlash` into `pathDir` |
| `json_filter` | 27 | 3 | 3 | 27 | 0 | 0 | `argsScanLen` into `argInto`; `jb` into `argGo`; `jHex4` into `jStrGo` |
| `expr_interp` | 24 | 2 | 2 | 24 | 0 | 0 | `argsScanLen` into `argInto`; `jb` into `argGo` |
| `sort_map` | 25 | 2 | 2 | 25 | 0 | 0 | `argsScanLen` into `argInto`; `jb` into `argGo` |

## Deterministic Callgrind Ir

Callgrind stdout matched native stdout byte-for-byte on every row and side, and A and B stdout matched byte-for-byte. The `literal_search` 256000000 repeat produced identical totals: A `4,613,210,322` and B `4,613,210,301`, with output sha256 `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5`.

| workload | size | parent A Ir | child B Ir | signed delta Ir | relative | output sha256 |
|---|---:|---:|---:|---:|---:|---|
| `literal_search` | 16000000 | 288,464,181 | 288,464,160 | -21 | -0.000007% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| `literal_search` | 64000000 | 1,153,413,406 | 1,153,413,385 | -21 | -0.000002% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| `literal_search` | 256000000 | 4,613,210,322 | 4,613,210,301 | -21 | -0.000000% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| `dir_walk` | 16384 | 10,247,673 | 10,247,652 | -21 | -0.000205% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| `json_filter` | 1600000 | 1,882,114,373 | 1,837,314,248 | -44,800,125 | -2.380308% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| `expr_interp` | 8000000 | 2,328,147,503 | 2,328,147,378 | -125 | -0.000005% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| `sort_map` | 3200000 | 1,259,208,715 | 1,259,208,590 | -125 | -0.000010% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

The `-21` delta on `literal_search` is constant across the three sizes. It has no size-scaling component.

## Disassembly, symbols, and sizes

In `literal_search`, every function except `D$$std_2fargs$$argInto` has byte-identical instruction bytes between A and B. The exact changed-function sets for all five workload object files are:

| workload | changed functions |
|---|---|
| `literal_search` | 1: `D$$std_2fargs$$argInto` |
| `dir_walk` | 3: `D$$dir_5fwalk$$walkDir`, `D$$std_2fargs$$argInto`, `D$$std_2fpath$$pathDir` |
| `json_filter` | 4: `D$$json_5ffilter$$argGo`, `D$$json_5ffilter$$jHex4`, `D$$json_5ffilter$$jStrGo`, `D$$std_2fargs$$argInto` |
| `expr_interp` | 3: `D$$expr_5finterp$$argGo`, `D$$expr_5finterp$$mkWord`, `D$$std_2fargs$$argInto` |
| `sort_map` | 3: `D$$sort_5fmap$$argGo`, `D$$sort_5fmap$$mapFold`, `D$$std_2fargs$$argInto` |

In `literal_search`, `scanGo` has 54 instructions in both sides and `fillGo` has 14 instructions in both sides, with identical bytes.

`argInto` changed from 101 instructions to 63 instructions and from 381 bytes to 221 bytes. Parent A calls `argsScanLen` through `lea` and `call`. `argsScanLen` is an 11-instruction function of 38 bytes out of line in both sides. The inlined sequence in B `argInto` is six instructions from linked `0x11f0` to `0x1208` (object offsets `0xc0` to `0xd8`): `xor`, `movzbq`, `test`, `je`, `add`, and `jmp`, or five instructions for the loop body excluding the initial `xor`.

Linked addresses in `literal_search`:

| symbol | A object | A linked | B object | B linked | linked shift |
|---|---:|---:|---:|---:|---:|
| `argInto` | `0x71` | `0x11a1` | `0x71` | `0x11a1` | 0 |
| `fillGo` | `0x2d0` | `0x1400` | `0x230` | `0x1360` | -160 |
| `scanGo` | `0x3d7` | `0x1507` | `0x337` | `0x1467` | -160 |

Object and executable sizes:

| workload | object `.text` A / B | executable `.text` A / B | object file A / B | executable file A / B |
|---|---:|---:|---:|---:|
| `literal_search` | 3291 / 3131 (-160) | 4775 / 4615 (-160) | 6384 / 6200 (-184) | 19624 / 19624 (0) |
| `dir_walk` | 10664 / 10520 (-144) | 12721 / 12577 (-144) | 26576 / 26384 (-192) | 38696 / 38696 (0) |
| `json_filter` | 6963 / 6747 (-216) | 8447 / 8231 (-216) | 11176 / 10888 (-288) | 24608 / 24608 (0) |
| `expr_interp` | 3915 / 3683 (-232) | 5399 / 5167 (-232) | 6824 / 6544 (-280) | 23560 / 19448 (-4112) |
| `sort_map` | 3227 / 2995 (-232) | 4711 / 4479 (-232) | 6168 / 5888 (-280) | 19472 / 19472 (0) |

## Quiet-host wall re-measurement

The warm-up and nine timed trials are reported for each side and size. The child median was above the parent median at every size.

| size | side | timed trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---:|---|---|---:|---:|---:|---:|
| 16000000 | A | 0.009212, 0.010304, 0.008889, 0.009743, 0.009915, 0.009335, 0.009385, 0.009685, 0.009351 | 0.008889 | 0.009385 | 0.010304 | 1.577e-07 |
| 16000000 | B | 0.012962, 0.010888, 0.011349, 0.010970, 0.010903, 0.011195, 0.010977, 0.011308, 0.010715 | 0.010715 | 0.010977 | 0.012962 | 4.042e-07 |
| 64000000 | A | 0.035493, 0.035055, 0.035594, 0.037611, 0.036678, 0.034127, 0.038312, 0.034680, 0.035057 | 0.034127 | 0.035493 | 0.038312 | 1.738e-06 |
| 64000000 | B | 0.043845, 0.041527, 0.041663, 0.042485, 0.044792, 0.041539, 0.042007, 0.042275, 0.041921 | 0.041527 | 0.042007 | 0.044792 | 1.138e-06 |
| 256000000 | A | 0.140531, 0.137688, 0.135785, 0.137667, 0.139252, 0.134703, 0.144413, 0.137286, 0.135947 | 0.134703 | 0.137667 | 0.144413 | 7.737e-06 |
| 256000000 | B | 0.165240, 0.164383, 0.165187, 0.165370, 0.165003, 0.165216, 0.164119, 0.163312, 0.164651 | 0.163312 | 0.165003 | 0.165370 | 4.110e-07 |

Child-to-parent median ratios were 1.1696x at 16000000, 1.1835x at 64000000, and 1.1986x at 256000000. The quiet check passed before start and at each size, and output parity held at all sizes.

## Bounded scratch layout check

The layout check followed `docs/PERFORMANCE_DISCIPLINE.md` `## Layout policy` with padding-function insertion first and scratch copies only. Scratch copies of `literal_search.talma` had unused padding functions inserted immediately before `(defn fillGo`, compiled with the child B compiler and B stdlib, assembled with the child B assembler, and linked with `cc`.

Every variant produced byte-identical output to the official output at 16000000, 64000000, and 256000000, and the child B compiler self-compile was byte-identical to `current/frozen.clif`. Two passes were run, with one warm-up and N=9 timed runs per variant and size in each pass; the quiet check passed before each pass, and load average before pass 1 was `2.88 1.74 1.41` and before pass 2 was `3.52 1.93 1.48`.

| variant | hot shift bytes | `fillGo` linked | `scanGo` linked | object `.text` | 16M median p1 / p2 (s) | 64M median p1 / p2 (s) | 256M median p1 / p2 (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `A_ref` | baseline A | `0x1400` | `0x1507` | 3291 | 0.009724 / 0.010172 | 0.036854 / 0.036943 | 0.143409 / 0.145257 |
| `B_base` | 0 | `0x1360` | `0x1467` | 3131 | 0.011275 / 0.011587 | 0.043679 / 0.043429 | 0.170701 / 0.169491 |
| `pad67` | +67 | `0x13a3` | `0x14aa` | 3203 | 0.011216 / 0.011265 | 0.044137 / 0.043673 | 0.170827 / 0.170162 |
| `pad116` | +116 | `0x13d4` | `0x14db` | 3251 | 0.011452 / 0.011333 | 0.043274 / 0.043449 | 0.170892 / 0.169887 |
| `pad148` | +148 | `0x13f4` | `0x14fb` | 3283 | 0.011391 / 0.011481 | 0.043038 / 0.043391 | 0.170591 / 0.169647 |
| `pad160` | +160 | `0x1400` | `0x1507` | 3291 | 0.009520 / 0.010034 | 0.037535 / 0.036198 | 0.149056 / 0.146510 |
| `pad180` | +180 | `0x1414` | `0x151b` | 3315 | 0.011611 / 0.011716 | 0.043869 / 0.043223 | 0.170203 / 0.170365 |
| `pad244` | +244 | `0x1454` | `0x155b` | 3379 | 0.011597 / 0.011540 | 0.043765 / 0.043413 | 0.169771 / 0.171227 |

`pad160` places `fillGo` and `scanGo` at A's exact linked addresses and returns child B's wall medians near parent A's measured range, while remaining far from `B_base`. The exact median differences for `pad160` versus `A_ref` are:

| size | pass | `pad160` median (s) | `A_ref` median (s) | `pad160` - `A_ref` (s) | relative | `B_base` median (s) |
|---:|---:|---:|---:|---:|---:|---:|
| 16000000 | 1 | 0.009520 | 0.009724 | -0.000204 | -2.10% | 0.011275 |
| 16000000 | 2 | 0.010034 | 0.010172 | -0.000138 | -1.36% | 0.011587 |
| 64000000 | 1 | 0.037535 | 0.036854 | +0.000681 | +1.85% | 0.043679 |
| 64000000 | 2 | 0.036198 | 0.036943 | -0.000745 | -2.02% | 0.043429 |
| 256000000 | 1 | 0.149056 | 0.143409 | +0.005647 | +3.94% | 0.170701 |
| 256000000 | 2 | 0.146510 | 0.145257 | +0.001253 | +0.86% | 0.169491 |

All other tested shifts remain at B's slow medians. A Callgrind run of `pad160` at 256000000 gave `Ir` `4,613,210,301`, equal to B, with B's stdout sha256 `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5`.

## Instrument limits

- Callgrind `Ir` is dynamic instruction count under Valgrind instrumentation. It includes process startup and is not wall time, cycles, cache behavior, or RSS.
- Wall time includes process start and host scheduling. No timing threshold or CI timing assertion applies.
- The layout result is from one host and one session. Padding functions can shift multiple symbols and data addresses, so the test does not isolate one microarchitectural feature.
- The `pad160` and other scratch builds are not tier inputs. Official seeds, workloads, peers, protocol, and assembler were not modified.

## Falsifier and recorded decision

The extra-instructions hypothesis was falsified by a negative, constant `Ir` delta and instruction-identical hot loops. The noise classification was falsified by the reproducible three-size wall regression. The layout finding is falsified by a controlled shift of at least 64 bytes in a hot function with byte-identical output and constant `Ir` that does not change the wall direction. The measured +160-byte shift changes the wall direction toward parent A, while five other shifts do not.

Recorded decision: keep tier `assembler-inline-candidate2`, accept the layout sensitivity, and make no source change. T-W1 remains `semi-met`, and this record changes no performance claim.

## Vector or widened fill emission scratch experiment

This section records a scratch-only, hypothesis-driven experiment for T-W1 `literal_search` fill emission under a bounded charter.

Candidate 1, 32-byte vectorized fill, met the workload recommendation criterion and passed the scratch semantics, fixed-point, parity, and fallback probes for the canonical `C=37`, `K=11` shape.

Candidates 2 and 3 were not attempted. No production tier, compiler source, seed, workload, gate, test, CI, `TIERS.md`, or `BENCHMARKS.md` change is made. T-W1 remains `semi-met`.

### Decision and classification

The experiment tested whether vectorized fill emission or widened scalar fill emission reduces deterministic Callgrind `Ir` on `literal_search` while preserving output, fixed-point, fallback, and memory behavior, and whether the compiler-engine cost fits the deterministic `+0.10%` allowance.

Candidate 1 reduced `literal_search` total `Ir` at 256,000,000 bytes from `4,613,210,296` to `3,157,210,323` (`-1,455,999,973`, `-31.561535%`). It reduced `fillGo` function `Ir` from `1,536,000,010` to `80,000,037` while `scanGo` and `overlayGo` function `Ir` stayed unchanged.

All seven compiler-engine rows had delta `0` and satisfied `delta * 1000 <= parent`. Wall medians were layout-sensitive across scratch variants and are inconclusive, so the recommendation rests on deterministic `Ir`.

The vector path applies only to the exact canonical three-parameter fill shape with `C=37`, `K=11` and embeds lane constants for that stride; it does not test general `C`/`K` vector fill emission.

Recorded decision: candidate 1 qualifies only for that canonical-shape specialization to justify a separate later production-tier charter.

That charter needs a production source change, seed regeneration, `clif_A == clif_B == clif_C == current/frozen.clif`, the full correctness gate, and the deterministic engine gate. No allowance waiver is needed from the recorded engine rows (`delta = 0`).

### Baseline and scratch setup

Baseline verification ran before any scratch edit on `origin/main` `2ed8ee51301227470375b911944a266adb04bf67`. The working tree was clean. `TIERS.md` last row is `assembler-inline-candidate2` with parent `tw3-static-bytes`.

The seed `current/frozen.clif` is 1,569,191 bytes with sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`. Compiler source `current/src/compiler.talma` sha256 is `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`. `current/lib/cmp/emit.talma` sha256 is `8fd27d50284af00fe6c5704cde20da9d43294b57b1ac1ddec1eaa600cf445b13` with 4481 lines.

The official parent assembler was built from `assembler/src` with `cargo build --release --locked --manifest-path assembler/Cargo.toml`. Its path is `/tmp/vector-fill-yIdWNb/assembler/target/release/talma_assembler`, 7,356,520 bytes, sha256 `5e8f2eca3da9d543488c94d0c1b26b943df4010f623e05ea0ad7902c9ff0d085`.

The parent compiler was built from `current/frozen.clif` with that assembler and `cc`: `/tmp/vector-fill-yIdWNb/bin/compiler_parent`, 460,744 bytes, sha256 `bc0ce39f154f415b62f968a2515f3022b576a0e724008c27d0570afa33efd357`. Parent self-compile emitted `current/frozen.clif` byte-identically (`cmp` exit 0).

The scratch root was `/tmp/vector-fill-yIdWNb/`, populated from `git archive origin/main`. The sibling artifact directory `/home/hakim/Projects/talma-public-artifacts-2026-12-29/` was read-only in this sandbox, so raw evidence stayed in the ephemeral scratch root and no artifact copy was made.

Before coding, the scratch note recorded H1 (vector width fill reduces `fillGo` `Ir` and total `literal_search` `Ir`), H2 (widened scalar fill reduces both), and the falsifier. The falsifier is no deterministic `literal_search` total `Ir` reduction beyond the criterion, output or fixed-point mismatch, fallback or canary failure, other-workload CLIF change, or compiler-engine `Ir` cost above `+0.10%` without a later allowance decision.

Host and instruments: `hakim-linux`, `Linux 7.3.8-378.current`, `AMD Ryzen 9 9950X3D 16-Core Processor`, 32 cores, `Solus 4.9 Serenity`, gcc `15.2.1 20260604`, rustc `1.99.1 (58cf8f9c3 2026-10-13)`, Python 3.14.11, `valgrind-3.28.1`, `callgrind_annotate-3.28.1`.

Compile and assembler runs used a 4 GB `RLIMIT_AS` and 60 s CPU and wall caps. Native workload runs used 32 GB `RLIMIT_AS`, `RLIMIT_CPU=60`, and a 60 s wall cap. Callgrind runs used 32 GB `RLIMIT_AS` and a 120 s wall cap with no CPU cap.

Main commands:

```sh
git fetch origin --tags
git rev-parse origin/main
git status --porcelain
git show origin/main:TIERS.md | tail -n 2
git show origin/main:current/frozen.clif | sha256sum
git show origin/main:current/src/compiler.talma | sha256sum
git show origin/main:current/lib/cmp/emit.talma | sha256sum
git archive origin/main | tar -x -C /tmp/vector-fill-yIdWNb
cargo build --release --locked --manifest-path /tmp/vector-fill-yIdWNb/assembler/Cargo.toml
talma_assembler current/frozen.clif compiler_parent.o && cc -o compiler_parent compiler_parent.o
compiler_parent -I current/lib -I stdlib/lib -I collections/lib -I arcs/prereqs/lib current/src/compiler.talma > parent_self.clif
cmp parent_self.clif current/frozen.clif
```

### Candidate 1 emission and eligibility

Only the scratch `current/lib/cmp/emit.talma` changed for candidate emission. The file grew from 191,723 bytes to 204,820 bytes (`+13,097`). The existing K44 fill peephole selects a vector path only for the exact canonical three-parameter fill shape with `C=37`, `K=11`, loop condition `(icmpGe i n)`, store address `(iadd buf i)`, and the existing K44 single-consumer and self-tail-call checks.

Other K44-eligible fill shapes with different strides fall back to the existing K44 scalar loop. Non-low-byte consumer shapes are K44-ineligible because two consumers read the masked byte and fall back to the existing T22 scalar emission path byte-identically.

The vector path emits a signed guard `i >= 0`, `n >= 0`, and `n - i >= 32`, then a loop with two `i8x16` stores per iteration. The initial vector is `splat.i8x16` of `acc0 mod 256` added to the lane vector `[0, 37, 74, 111, 148, 185, 222, 3, 40, 77, 114, 151, 188, 225, 6, 43]`; the second vector adds lane step `80` (`16*37 mod 256`); each iteration advances both vectors by lane step `160` (`32*37 mod 256`).

The loop exits to the existing scalar K44 fill loop for the remaining `n - i < 32` bytes. No buffer read is emitted; vector stores cover `i..i+15` and `i+16..i+31` only when `n - i >= 32`. The initializer and vector steps are embedded for the `C=37` stride.

### Fixed point, parity, and probes

The scratch fixed point used the parent compiler with the scratch include roots and the scratch compiler built from `clif_A`. It produced three byte-identical files: `clif_A`, `clif_B`, and `clif_C` each 1,591,756 bytes with sha256 `0c60a3acf7f1e7c124bba273c672f7bfcf921e881380fb37447aee03bda55286`.

The scratch compiler binary is 466,096 bytes sha256 `a203044c1b9c4d8d092cb4f75c7f6ca00c174c96f0e8e9e0a42014db46a10908`; its object `.text` is 335,439 bytes. Parent compiler object `.text` is 330,127 bytes.

`literal_search` CLIF changed only in `fillGo`: parent sha256 `eaa370b5384af6ca62ce0b14ce04d852a6561f5a4cdab9cadf9e15e32ca26184` (24,794 bytes), candidate sha256 `1ef001900a8df5c4acb69156f4a1acfbdd6b1b02524f35a411dfaa1a286d9eda` (26,009 bytes).

The other four workloads had byte-identical CLIF to the parent compiler: `dir_walk` `3a4cd41912641cff40cf59f5224a2903f8aaf73f418ececaee8c53996f92fde7`, `json_filter` `5145acb0caeb7398d27ab15a8ea4cfe3c5e4e2a6dadc3ec4c193fb659bd2c242`, `expr_interp` `ff49251abda0fb152afbf895b30f23b3f5f55e9882b6dd0833efefcb93ea7797`, `sort_map` `d8ffd1f6662b28be4ef6318618260e1a55df0cfce6390da7262876ade849081a`.

Parent and candidate raw stdout matched with `cmp` at 16,000,000, 64,000,000, and 256,000,000 bytes and at edge sizes 6, 7, 15, 16, 17, 31, 32, 33, 63, 64, 65, 255, 256, 257, 4095, 4096, and 4097 bytes. Output sha256 values are in the Callgrind table below.

Other four workloads matched the parent binary at their largest sizes. Their output sha256 values are `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` (`dir_walk`), `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` (`json_filter`), `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` (`expr_interp`), and `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` (`sort_map`).

Scratch probes:

| probe | CLIF result | run result |
|---|---|---|
| `probe_canary` (27 cases: edge sizes, nonzero entry indices 3 and 5, unaligned `buf = base + 1`, canary bytes at `buf - 1` and `buf + n .. buf + n + 15`, internal exit 3 on canary change) | candidate differs in `fillGo` with 11 `i8x16` occurrences; parent has 0 | parent and candidate exit 0, stdout sha256 `fa038e0b4b4bf7dccb229684038ea919e4282f208f3f6e525cd8d7c55058dad1` for both |
| `probe_fallback_stride` (`C=5`, `K=7`, K44-eligible, vector-ineligible) | byte-identical CLIF, sha256 `29f71186bdfaac47ac89e434311383b55b8ec4559c4a0293b353bf2052c1f24d` | parent and candidate stdout match byte-for-byte; falls back to the existing K44 scalar loop |
| `probe_nonlow` (extra non-low-byte `storeI64` consumer of the masked byte) | byte-identical CLIF, sha256 `5c935e4dab516046977d0d8560e82907a02cddb79f54a5a1b5cf07ae5cc7e396` | parent and candidate stdout match byte-for-byte; K44-ineligible, falls back to the existing T22 scalar emission path |

### Disassembly, symbols, and sizes

Parent and candidate `literal_search` object and executable records:

| item | parent | candidate 1 |
|---|---:|---:|
| `fillGo` object offset | `0x230` | `0x230` |
| `fillGo` linked address | `0x1360` | `0x1360` |
| `scanGo` object offset | `0x337` | `0x413` |
| `scanGo` linked address | `0x1467` | `0x1543` |
| `overlayGo` linked address | `0x1394` | `0x1470` |
| `argInto` linked address | `0x11a1` | `0x11a1` |
| object `.text` bytes | 3,131 | 3,355 |
| executable `.text` section bytes | 3,371 | 3,595 |
| `size` executable `text` bytes | 4,615 | 4,839 |
| object file bytes | 6,384 | 6,556 |
| executable file bytes | 19,624 | 19,624 |

`fillGo` has 14 instructions through `ret` (52 bytes) in the parent and 47 instructions through `ret` (182 bytes) in the candidate; the candidate symbol is 272 bytes including embedded vector constants. The candidate `fillGo` disassembly shows the scalar guard, vector initialization, the loop at linked `0x13d4` with two `vmovdqu` stores and two `vpaddb` steps per 32 bytes, and the scalar tail at `0x13ef` with one byte `mov` and scalar accumulator update.

The reviewer read the emitted CLIF and disassembly and found no buffer read and no store beyond `buf + n - 1`. `scanGo` has 54 instructions and 233 instruction bytes through `ret`; those instruction bytes are byte-identical between parent and candidate, with the candidate followed by two zero alignment bytes before the next linked symbol. `overlayGo` is byte-identical (66 bytes).

### Deterministic Callgrind Ir

Each row copied one executable to `/tmp/vector-fill-yIdWNb/normalized/workload` and ran `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <normalized> <args>` with `RLIMIT_AS=32000000000` and a 120 s wall cap. Callgrind stdout matched native stdout byte-for-byte for every row and side; parent and candidate stdout matched. Totals came from `callgrind_annotate --threshold=100` `PROGRAM TOTALS`.

| workload | size | parent total Ir | candidate total Ir | delta Ir | relative | output sha256 |
|---|---:|---:|---:|---:|---:|---|
| `literal_search` | 16000000 | 288,464,155 | 197,464,182 | -90,999,973 | -31.546371% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| `literal_search` | 64000000 | 1,153,413,380 | 789,413,407 | -363,999,973 | -31.558501% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| `literal_search` | 256000000 | 4,613,210,296 | 3,157,210,323 | -1,455,999,973 | -31.561535% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| `literal_search` repeat | 256000000 | 4,613,210,296 | 3,157,210,323 | -1,455,999,973 | -31.561535% | same |
| `dir_walk` | 16384 | 10,001,715 | 10,001,715 | 0 | 0.000000% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| `json_filter` | 1600000 | 1,837,314,243 | 1,837,314,243 | 0 | 0.000000% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| `expr_interp` | 8000000 | 2,328,147,373 | 2,328,147,373 | 0 | 0.000000% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| `sort_map` | 3200000 | 1,259,208,585 | 1,259,208,585 | 0 | 0.000000% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

The 256,000,000 `literal_search` repeat produced identical totals on each side. Function rows:

| size | `fillGo` parent / candidate | `scanGo` parent / candidate | `overlayGo` parent / candidate |
|---:|---:|---:|---:|
| 16000000 | 96,000,010 / 5,000,037 | 192,273,403 / 192,273,403 | 42,986 / 42,986 |
| 64000000 | 384,000,010 / 20,000,037 | 769,093,699 / 769,093,699 | 171,884 / 171,884 |
| 256000000 | 1,536,000,010 / 80,000,037 | 3,076,374,949 / 3,076,374,949 | 687,509 / 687,509 |

### Compiler engine Ir and recorded cost

Engine rows used one normalized compiler path `/tmp/vector-fill-yIdWNb/normalized/compiler`, one include-root string `-I /tmp/vector-fill-yIdWNb/current/lib`, and identical fixture paths under `/tmp/vector-fill-yIdWNb/engine_fixtures/`. Both compilers compiled the modified scratch source for controlled-input self-compile, and the fixtures had the same path and include-root strings for both sides.

The controlled-input repeat matched exactly on both sides. Every row satisfies exact integer `delta * 1000 <= parent` (`+0.10%`).

| measurement | parent total Ir | child total Ir | delta Ir | relative | parent output sha256 | child output sha256 |
|---|---:|---:|---:|---:|---|---|
| controlled-input self-compile | 3,590,701,964 | 3,590,701,964 | 0 | +0.0000% | `0c60a3acf7f1e7c124bba273c672f7bfcf921e881380fb37447aee03bda55286` | `0c60a3acf7f1e7c124bba273c672f7bfcf921e881380fb37447aee03bda55286` |
| single M=250 | 86,481,190 | 86,481,190 | 0 | +0.0000% | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` | `404224f0c6356efb269f3a7a8218311218bff235ab6363bdd814bce4f5a7a207` |
| single M=500 | 243,879,517 | 243,879,517 | 0 | +0.0000% | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` | `1939e264f8b4f702ec61af8a9585b7aed89c76a4d009a7ee7558b3655b48f66a` |
| single M=1000 | 796,850,121 | 796,850,121 | 0 | +0.0000% | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` | `0197f8bafec1999abc4e205209ca3b6f9fae86695b086bd600e052c27afd9900` |
| modules K=10 per=25 | 79,895,832 | 79,895,832 | 0 | +0.0000% | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` | `d35de8abda35874edb033eff3443fbcc17bc5f13bd9aa8a48c4c570a4f223672` |
| modules K=20 per=25 | 183,457,814 | 183,457,814 | 0 | +0.0000% | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` | `c21d4e18db213f2ec5cf4cbfc94697c030dab40fa7853e5f5f5e62a80894bcba` |
| modules K=40 per=25 | 526,529,363 | 526,529,363 | 0 | +0.0000% | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` | `9aa6f822eba1a2c250abfd3c23d345a1142c4f902a23285411196f41b9fd98a7` |

Recorded cost fields:

| field | parent | child |
|---|---:|---:|
| compiler `.text` bytes | 330,127 | 335,439 |
| compiler executable bytes | 460,744 | 466,096 |
| own-source compiler source bytes | 789,500 | 802,597 |
| own-source CLIF bytes | 1,569,191 | 1,591,756 |
| controlled-input self-compile CLIF bytes | 1,591,756 | 1,591,756 |
| controlled-input peak RSS (KiB) | 133,356 | 133,404 |
| controlled-input wall median (s) | 0.264215 | 0.264708 |
| controlled-input wall population variance (s^2) | 5.54e-04 | 4.33e-04 |

Compiler controlled-input wall timing passed the quiet check before start with load average `1.45 2.79 2.49` and no process above 5% CPU. Wall is recorded cost only and has no threshold.

Parent trials were `0.264265, 0.214268, 0.264215, 0.264373, 0.214200, 0.264187, 0.264317, 0.264296, 0.214589` seconds. Child trials were `0.264767, 0.264723, 0.264762, 0.214625, 0.264708, 0.264654, 0.264666, 0.264766, 0.214690` seconds.

### Layout-controlled wall cost

The wall comparison used one warm-up and N=9 timed process lifecycles per variant and size with `python3 time.perf_counter`, 32 GB `RLIMIT_AS`, `RLIMIT_CPU=60`, and a 60 s wall cap. The quiet check passed before start and at each size, with no non-self process above 5% CPU. Load average was `2.39 3.12 2.58` at start and 16M, `2.39 3.12 2.58` at 64M, and `2.28 3.09 2.57` at 256M.

Every variant produced byte-identical output to the parent at all three sizes. Padding functions were inserted immediately before `fillGo` in scratch workload sources.

Candidate `fillGo` growth shifts `scanGo` by +220 bytes (object `0x337` to `0x413`; linked `0x1467` to `0x1543`). Padding-before-`fillGo` shifts can only move `scanGo` upward from `0x1543` and cannot reach parent `0x1467`.

`pad_parent_scan` therefore uses the layout policy function-order permutation mechanism (moving `matchAt` and `scanGo` before `fillGo`) plus a 263-byte `padZ` function to place `scanGo` at parent `0x1467`. This is a recorded deviation from the pure padding-before-`fillGo` form.

Variant identities and symbol records:

| variant | padding symbols (linked) | `fillGo` linked | `scanGo` linked | object `.text` | executable `.text` | hot shift from `c1_base` |
|---|---|---:|---:|---:|---:|---|
| `parent` | none | `0x1360` | `0x1467` | 3131 | 3371 | none |
| `c1_base` | none | `0x1360` | `0x1543` | 3355 | 3595 | baseline |
| `pad16` | pad160 0x1360 | `0x1370` | `0x1553` | 3371 | 3611 | +16 |
| `pad64` | pad640..pad643 0x1360, 0x136d, 0x137a, 0x1387 | `0x13a0` | `0x1583` | 3419 | 3659 | +64 |
| `pad160` | pad1600..pad1609 0x1360, 0x136d, 0x137a, 0x1387, 0x1394, 0x13a1, 0x13b1, 0x13c1, 0x13d1, 0x13e1 | `0x1400` | `0x15e3` | 3515 | 3755 | +160 |
| `pad_parent_scan` | padZ 0x1360; matchAt 0x13d6; order permutation | `0x1550` | `0x1467` | 3475 | 3715 | scanGo at parent address |

Wall medians and full trials (seconds):

| size | variant | timed trials (s) | min (s) | median (s) | max (s) | population variance (s^2) |
|---:|---|---|---:|---:|---:|---:|
| 16,000,000 | `parent` | 0.016058, 0.015980, 0.015956, 0.015947, 0.015829, 0.015919, 0.015987, 0.015874, 0.015887 | 0.015829 | 0.015947 | 0.016058 | 4.212e-09 |
| 16,000,000 | `c1_base` | 0.007837, 0.007864, 0.007828, 0.007809, 0.007761, 0.007767, 0.007770, 0.007862, 0.007711 | 0.007711 | 0.007809 | 0.007864 | 2.400e-09 |
| 16,000,000 | `pad16` | 0.015994, 0.015919, 0.015899, 0.015851, 0.015888, 0.015878, 0.015879, 0.015897, 0.015909 | 0.015851 | 0.015897 | 0.015994 | 1.415e-09 |
| 16,000,000 | `pad64` | 0.007844, 0.007828, 0.007845, 0.007811, 0.007753, 0.007735, 0.007844, 0.007734, 0.007817 | 0.007734 | 0.007817 | 0.007845 | 1.985e-09 |
| 16,000,000 | `pad160` | 0.015961, 0.015911, 0.015886, 0.015814, 0.015759, 0.015772, 0.015776, 0.015838, 0.015767 | 0.015759 | 0.015814 | 0.015961 | 4.716e-09 |
| 16,000,000 | `pad_parent_scan` | 0.015749, 0.015854, 0.015768, 0.015897, 0.015914, 0.015929, 0.016074, 0.016040, 0.015930 | 0.015749 | 0.015914 | 0.016074 | 1.043e-08 |
| 64,000,000 | `parent` | 0.065061, 0.064671, 0.064599, 0.064720, 0.064684, 0.064433, 0.064726, 0.064749, 0.064539 | 0.064433 | 0.064684 | 0.065061 | 2.675e-08 |
| 64,000,000 | `c1_base` | 0.032251, 0.032003, 0.032036, 0.032009, 0.032224, 0.032142, 0.032102, 0.032121, 0.032092 | 0.032003 | 0.032102 | 0.032251 | 6.836e-09 |
| 64,000,000 | `pad16` | 0.031996, 0.032110, 0.032137, 0.032045, 0.032105, 0.032055, 0.032102, 0.032014, 0.031975 | 0.031975 | 0.032055 | 0.032137 | 2.878e-09 |
| 64,000,000 | `pad64` | 0.032082, 0.032154, 0.032047, 0.032102, 0.032049, 0.032133, 0.032107, 0.032107, 0.031973 | 0.031973 | 0.032102 | 0.032154 | 2.622e-09 |
| 64,000,000 | `pad160` | 0.064300, 0.064464, 0.032259, 0.064620, 0.065071, 0.064678, 0.032581, 0.031975, 0.064074 | 0.031975 | 0.064300 | 0.065071 | 2.314e-04 |
| 64,000,000 | `pad_parent_scan` | 0.031960, 0.032019, 0.031971, 0.031995, 0.032093, 0.032188, 0.032031, 0.032007, 0.031950 | 0.031950 | 0.032007 | 0.032188 | 5.027e-09 |
| 256,000,000 | `parent` | 0.164568, 0.164693, 0.214694, 0.164339, 0.164311, 0.164552, 0.164631, 0.164485, 0.164769 | 0.164311 | 0.164568 | 0.214694 | 2.484e-04 |
| 256,000,000 | `c1_base` | 0.114597, 0.114590, 0.114564, 0.114661, 0.114960, 0.114428, 0.114563, 0.114844, 0.114529 | 0.114428 | 0.114590 | 0.114960 | 2.419e-08 |
| 256,000,000 | `pad16` | 0.164823, 0.164803, 0.164900, 0.165078, 0.164844, 0.164388, 0.164951, 0.165380, 0.164880 | 0.164388 | 0.164880 | 0.165380 | 6.060e-08 |
| 256,000,000 | `pad64` | 0.114594, 0.114620, 0.114724, 0.114980, 0.115071, 0.114725, 0.114642, 0.114721, 0.115140 | 0.114594 | 0.114724 | 0.115140 | 3.765e-08 |
| 256,000,000 | `pad160` | 0.165331, 0.164860, 0.164746, 0.165108, 0.165144, 0.164848, 0.165127, 0.164908, 0.165080 | 0.164746 | 0.165080 | 0.165331 | 3.085e-08 |
| 256,000,000 | `pad_parent_scan` | 0.165195, 0.165027, 0.164873, 0.164822, 0.164810, 0.165071, 0.164875, 0.164920, 0.164857 | 0.164810 | 0.164875 | 0.165195 | 1.517e-08 |

At 16,000,000 bytes, `c1_base` and `pad64` median `0.007809`/`0.007817` against parent `0.015947`. At that size `pad16`, `pad160`, and `pad_parent_scan` median `0.015897`, `0.015814`, and `0.015914`.

At 64,000,000 bytes, four variants median about `0.0320` against parent `0.064684`. `pad160` is bimodal with median `0.064300` and trials spanning `0.031975` to `0.065071`.

At 256,000,000 bytes, `c1_base` and `pad64` median `0.114590`/`0.114724` against parent `0.164568`. At that size `pad16`, `pad160`, and `pad_parent_scan` median `0.164880`, `0.165080`, and `0.164875`.

The direction across layout variants is inconsistent, so the wall gain is inconclusive and the recommendation relies on deterministic `Ir`.

### C peer control

`benchmarks/workloads/literal_search/literal_search.c` was built unchanged with `gcc -O2` and `gcc -O2 -fno-tree-vectorize`. Both peers matched parent stdout at all three sizes.

In the same quiet session (load average `2.18 3.05 2.56`, no process above 5% CPU), the 256,000,000-byte medians were `0.114626` (`gcc -O2`, population variance `2.67e-08`) and `0.114423` (`gcc -O2 -fno-tree-vectorize`, population variance `1.60e-08`). `gcc -O2` contains SSE vector instructions in the disassembly and the no-vectorize build does not.

The recorded difference is `+0.18%` for `-O2` in this session, so the cited ~19% C vectorization effect did not reproduce here. This is recorded cost only and no C source or flag changed.

### Hypothesis outcomes, deviations, and limits

H1 is supported under the recorded conditions: candidate 1 reduced `fillGo` `Ir` by 94.79% at 256,000,000 bytes and total `literal_search` `Ir` by 31.56%. It kept `scanGo` and `overlayGo` `Ir` unchanged, preserved byte-identical output, satisfied `clif_A == clif_B == clif_C`, kept other-workload CLIF identity, and passed the canary and fallback probes. The falsifier did not fire.

H2 was not tested because candidate 1 met the criterion first; no claim is made for widened scalar fill. Candidate 2 (16-byte vector) and candidate 3 (widened scalar) were not attempted.

The falsifier for the candidate claim is any failure of output parity, fixed point, other-workload CLIF identity, canary or fallback probes, memory safety, or the `+0.10%` engine allowance. None of those conditions occurred in the recorded rows. Wall evidence remains inconclusive across layout variants because the direction varies with linked symbol addresses; wall is recorded cost only and does not support a wall claim.

The recorded candidate is a canonical `C=37`, `K=11` specialization with embedded lane constants. General `C`/`K` vector fill emission remains untested, and this record does not claim qualification for general fill emission.

Instrument limits: Callgrind `Ir` is dynamic guest instruction count under Valgrind; it includes process startup and is not wall time, cycles, cache behavior, or RSS. The 256,000,000-byte `literal_search` repeat is deterministic at the recorded normalized path; the other workload totals depend on the session path string and are compared only within the session.

Wall time includes process start and host scheduling; no timing threshold or CI assertion applies. The layout variants are scratch builds and are not tier inputs. Compiler `.text` excludes data, loader, and runtime. Own-source compiler source bytes count the selected root source plus all `.talma` files under the selected include root.

The artifact directory was read-only, so raw evidence is ephemeral under `/tmp/vector-fill-yIdWNb/`; the record stands on the recorded numbers, commands, and conditions.

No STOP-and-surface condition fired. A later production-tier charter needs the candidate emission in the production emitter, seed regeneration, `clif_A == clif_B == clif_C == current/frozen.clif`, the full `bash tests/check.sh` gate, the immediate-parent workload record, and the deterministic engine gate. It must also decide whether to generalize the initializer and vector step to arbitrary `C`/`K` or record a canonical-shape specialization. No allowance decision is needed for the recorded seven rows.

## Production tier literal-vector-fill

Tier `literal-vector-fill` has parent `assembler-inline-candidate2` and promotes the scratch candidate 1 vector fill emission to the production compiler for the generalized canonical three-parameter K44 fill shape with literal `C` and `K`. The scratch section above remains the historical scratch record; this section records the production change and its measured result.

### Source change and fixed point

The only changed compiler source is `current/lib/cmp/emit.talma`. `current/src/compiler.talma` is unchanged at sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`.

The emitter recognizes the exact canonical three-parameter fill shape already checked by K44: parameters `(buf, n, i)` with index at position 2, loop condition `(icmpGe i n)`, store address `(iadd buf i)`, one low-byte consumer, and the existing self-tail-call update. Vector emission computes the first lane vector `[j*C mod 256]` for `j=0..15`, the broadcast step `(16*C mod 256)`, and the per-iteration broadcast step `(32*C mod 256)` from the recognized literal `C` with existing `cwDec` and `bufPushDec` primitives.

It broadcasts the runtime low-byte accumulator, emits the signed guard `i >= 0`, `n >= 0`, `n - i >= 32`, performs two `store.i8x16` stores per 32-byte iteration, and falls into the existing scalar K44 fill loop for the remaining `n - i < 32` bytes. No buffer read is emitted. Other K44 shapes use the scalar K44 path, and non-low-byte consumers stay on T22 with byte-identical CLIF to the parent.

The generalized `C=37`, `K=11` shape emits CLIF identical to the scratch candidate: `literal_search` child CLIF sha256 `1ef001900a8df5c4acb69156f4a1acfbdd6b1b02524f35a411dfaa1a286d9eda` (26,009 bytes), matching the scratch candidate hash. Non-canonical literal pairs now emit vector fill: `C=5,K=7` emits lanes `[0 5 10 15 20 25 30 35 40 45 50 55 60 65 70 75]` with steps 80 and 160; `C=13,K=300` emits lanes `[0 13 26 39 52 65 78 91 104 117 130 143 156 169 182 195]` with steps 208 and 160.

The regenerated seed `current/frozen.clif` is 1,594,736 bytes with sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`.

The parent compiler built from `tier/assembler-inline-candidate2` (`c219b675f72e2bde5556b3bad8bad818882e6fec`) compiles the child source and include root to `clif_A`; the child compiler built from `clif_A` emits `clif_B` and `clif_C`. All four files (`clif_A`, `clif_B`, `clif_C`, `current/frozen.clif`) are byte-identical with that size and sha256. The parent compiler self-compile of the parent source emits the parent seed byte-identically: 1,569,191 bytes, sha256 `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce`.

### Compiler engine and own-source cost

The immediate-parent compiler record in `BENCHMARKS.md` used parent seed `18869887f7e85969e0aa8c93a94a9416b0961f845460265c2a4f44b4ef5e97ce` (1,569,191 bytes), parent source/lib from `assembler-inline-candidate2`, and the parent assembler built from that tree. All seven engine rows have delta `0` and satisfy exact integer `delta * 1000 <= parent` (+0.10% allowance):

| measurement | parent total Ir | child total Ir | delta Ir | relative |
|---|---:|---:|---:|---:|
| controlled-input self-compile | 3597083201 | 3597083201 | 0 | +0.0000% |
| single M=250 | 86481544 | 86481544 | 0 | +0.0000% |
| single M=500 | 243879871 | 243879871 | 0 | +0.0000% |
| single M=1000 | 796850489 | 796850489 | 0 | +0.0000% |
| modules K=10 per=25 | 79896200 | 79896200 | 0 | +0.0000% |
| modules K=20 per=25 | 183458182 | 183458182 | 0 | +0.0000% |
| modules K=40 per=25 | 526529731 | 526529731 | 0 | +0.0000% |

Parent and child output sha256 values agree on every row; controlled-input self-compile output equals the child seed sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192`.

Recorded own-source cost fields (no absolute rejection threshold):

| field | parent | child |
|---|---:|---:|
| compiler `.text` bytes | 330,127 | 335,943 |
| compiler executable bytes | 460,744 | 470,064 |
| own-source compiler source bytes | 789,500 | 804,100 |
| own-source CLIF bytes | 1,569,191 | 1,594,736 |
| controlled-input self-compile CLIF bytes | 1,594,736 | 1,594,736 |
| self-compile peak RSS (KiB) | 131,020 | 133,020 |
| self-compile wall median (s) | 0.209947 | 0.213270 |
| controlled-input self-compile wall median (s) | 0.214043 | 0.213270 |

Wall values are recorded cost only; no timing threshold or CI timing assertion applies.

### Immediate-parent workload summary

The workload record in `BENCHMARKS.md` used the parent seed, parent assembler, parent stdlib root, and parent workloads root from `assembler-inline-candidate2`, with N=9 quiet trials after one warm-up. All five workloads at all three sizes matched five ways (Talma-parent, Talma, C-O0, C-O2, Rust) byte-for-byte before timing. Largest-size medians, peer ratios, and peak RSS:

| workload | largest size | parent median (s) | child median (s) | delta relative | T/C-O2 | T/Rust | parent/child peak RSS (KiB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `literal_search` | 256000000 | 0.161895 | 0.097076 | -40.04% | 1.07x | 0.49x | 251508 / 251504 |
| `dir_walk` | 16384 | 0.009852 | 0.010000 | +1.50% | 1.05x | 0.89x | 18760 / 18760 |
| `json_filter` | 1600000 | 0.073725 | 0.072858 | -1.18% | 1.03x | 1.46x | 107228 / 107228 |
| `expr_interp` | 8000000 | 0.087175 | 0.088061 | +1.02% | 0.97x | 0.89x | 501504 / 501504 |
| `sort_map` | 3200000 | 0.230982 | 0.230984 | +0.00% | 0.86x | 0.84x | 26504 / 26508 |

At the 16,000,000 and 64,000,000 `literal_search` sizes the parent/child medians were `0.011127`/`0.006739` (`-39.44%`) and `0.041095`/`0.024733` (`-39.82%`). Output sha256 matched for every workload and size; the recorded `literal_search` sha256 values are `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` (16M), `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` (64M), and `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` (256M).

The recorded workload session keeps `T-W1` as `semi-met`: at 256,000,000 bytes the child median `0.097076` s trails C-O2 `0.091014` s (1.07x) while beating Rust `0.199346` s (0.49x). No wall gain is claimed from `Ir` alone and no timing threshold or CI assertion is added.

### Deterministic workload Ir

Deterministic workload `Ir` used one normalized executable path `/tmp/literal-vector-fill-i1PdKd/cg/normalized/workload`, copied one side at a time, with `valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <normalized> <args>`, `RLIMIT_AS=32000000000`, and a 120 s wall cap. Callgrind stdout matched native stdout byte-for-byte for every row. Totals came from `callgrind_annotate --threshold=100` `PROGRAM TOTALS`; function rows came from the same annotation. Parent is the compiler built from the parent seed; child is the compiler built from `current/frozen.clif`.

| workload | size | parent total Ir | child total Ir | delta Ir | relative | output sha256 |
|---|---:|---:|---:|---:|---:|---|
| `literal_search` | 16000000 | 288,464,146 | 197,464,173 | -90,999,973 | -31.546372% | `121b132cf4717c297a5918517957d766f79c951333ee2539ae7ee1d1eb3846e1` |
| `literal_search` | 64000000 | 1,153,413,371 | 789,413,398 | -363,999,973 | -31.558501% | `9da1c311fe861d505e0c632c41c4778e090f662409dca759fb928312b2383dc8` |
| `literal_search` | 256000000 | 4,613,210,301 | 3,157,210,328 | -1,455,999,973 | -31.561535% | `27ecdfea323b75f98d412f0e7a5c8cc83de7ccc2df47da7213eabfde6e5521d5` |
| `literal_search` repeat | 256000000 | 4,613,210,301 | 3,157,210,328 | -1,455,999,973 | -31.561535% | same |
| `dir_walk` | 16384 | 10,247,588 | 10,247,588 | 0 | 0.000000% | `05201066638c34e1e9684f339e4f33ad54171136dd86995c29121a481639df8c` |
| `json_filter` | 1600000 | 1,837,314,248 | 1,837,314,248 | 0 | 0.000000% | `cefcb20ce94c25084bf8fd0268a877f761829421b392b43c413e7e331d558b7e` |
| `expr_interp` | 8000000 | 2,328,147,378 | 2,328,147,378 | 0 | 0.000000% | `d87c35fc385a5d6a57b3b6f5b967a44891a7d762ef731d63e26d168458486974` |
| `sort_map` | 3200000 | 1,259,208,590 | 1,259,208,590 | 0 | 0.000000% | `c9868ccfcb2bed52d4401c149f629027c57aeddcca0a67f142b5c1fa5aadf63a` |

The 256,000,000 `literal_search` repeat produced identical totals on each side. Function rows:

| size | `fillGo` parent / child | `scanGo` parent / child | `overlayGo` parent / child |
|---:|---:|---:|---:|
| 16000000 | 96,000,010 / 5,000,037 | 192,273,403 / 192,273,403 | 42,986 / 42,986 |
| 64000000 | 384,000,010 / 20,000,037 | 769,093,699 / 769,093,699 | 171,884 / 171,884 |
| 256000000 | 1,536,000,010 / 80,000,037 | 3,076,374,949 / 3,076,374,949 | 687,509 / 687,509 |

At 256,000,000 bytes `fillGo` `Ir` fell by `1,455,999,973` (`-94.79%`), while `scanGo` and `overlayGo` were unchanged. The four non-`literal_search` workloads at their largest sizes had identical totals and unchanged output sha256.

### CLIF and disassembly evidence

Parent `literal_search` CLIF sha256 `eaa370b5384af6ca62ce0b14ce04d852a6561f5a4cdab9cadf9e15e32ca26184` (24,794 bytes) has zero `i8x16` occurrences. Child `literal_search` CLIF sha256 `1ef001900a8df5c4acb69156f4a1acfbdd6b1b02524f35a411dfaa1a286d9eda` (26,009 bytes) changes only `fillGo` and carries 2 `store.i8x16`, 3 `vconst.i8x16`, 1 `splat.i8x16`, and 4 `iadd.i8x16` occurrences, with lane constants `[0 37 74 111 148 185 222 3 40 77 114 151 188 225 6 43]`, `[80 ...]`, and `[160 ...]`.

The other four workloads have byte-identical parent/child CLIF: `dir_walk` `3a4cd41912641cff40cf59f5224a2903f8aaf73f418ececaee8c53996f92fde7`, `json_filter` `5145acb0caeb7398d27ab15a8ea4cfe3c5e4e2a6dadc3ec4c193fb659bd2c242`, `expr_interp` `ff49251abda0fb152afbf895b30f23b3f5f55e9882b6dd0833efefcb93ea7797`, and `sort_map` `d8ffd1f6662b28be4ef6318618260e1a55df0cfce6390da7262876ade849081a`.

In the child binary, `fillGo` moves from the parent's 14-instruction scalar loop through `ret` to a vector function at the same linked address `0x1360`. Its 47 instructions through `ret` occupy 182 bytes, and the 272-byte symbol size is `0x110` including the vector body and embedded constants.

The initial signed guard spans `0x1360`..`0x139e`, and the vector setup spans `0x139f`..`0x13d3`, with `vpbroadcastb` at `0x13af`. The loop header condition begins at `0x13d4`, the two `vmovdqu` stores and two `vpaddb` steps are in the loop body at `0x1416`..`0x1430`, and the scalar tail spans `0x13ef`..`0x1415` with `ret` at `0x1415`.

`scanGo` moves from linked `0x1467` to `0x1543` because `fillGo` grows by 220 bytes; `overlayGo` moves from `0x1394` to `0x1470`. Object `.text` grows from 3,131 to 3,355 bytes and executable `.text` from 3,371 to 3,595 bytes.

### Test arms and limits

`tests/restored.py` adds suite `tvec` with 7 positive arms and 7 fault arms. Positive arms cover canonical `C=37,K=11` and non-canonical `C=5,K=7` and `C=13,K=300` vector CLIF and output hashes at edge sizes 6 through 4097, including tail/guard boundaries, nonzero entry indices 3 and 5, unaligned `buf = base + 1`, and canary bytes at `buf - 1` and `buf + n .. buf + n + 15`.

Positive arms also check internal exact bytes, scalar K44 fallback for a K44-eligible index-at-1 shape, T22 scalar fallback for a non-low-byte `storeI64` consumer, heap interposer balance, and Valgrind cleanliness. Fault arms rebuild mutated compilers and require rejection for weakened guard (canary exit 3), corrupted lane constant, corrupted step, removed scalar tail, vector-only offset mutation, vector path forced on the ineligible shape, and forced K44/vector recognition on the non-low-byte consumer.

`tests/parent.py` keeps `json_filter` marker checks and parent/child CLIF identity for `dir_walk`, `expr_interp`, and `sort_map`, permits the `literal_search` difference only with the vector op counts and canonical lane constants above, and accepts equal parent/child CLIF only when both carry those vector ops and lanes. It adds a positive equal-vector arm and 3 fire-on-fault arms rejecting missing vector ops, wrong vector count, and unexpected parent vector ops.

Limits: Callgrind `Ir` is dynamic guest instruction count under Valgrind; it includes process startup and is not wall time, cycles, cache behavior, or RSS. Totals for the non-`literal_search` workloads depend on the normalized path string and are compared only within this session. Wall time includes process start and host scheduling; no timing threshold or CI timing assertion applies. The artifact directory was read-only, so raw evidence stayed in the ephemeral scratch root `/tmp/literal-vector-fill-i1PdKd/`; the committed record stands on the recorded numbers, commands, and conditions.
