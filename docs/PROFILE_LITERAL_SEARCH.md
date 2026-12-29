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
