# Pre-application performance baseline measurement record

## At a glance

This record is the current-condition baseline for the `talma_k7` pre-application
performance milestone proposal in `docs/PERFORMANCE_MILESTONE.md`. It measures
all five `benchmarks/workloads/` workloads at their largest sizes, the
compiler self-compile metrics, and the extended `dir_walk` measurement at
N=21 and 16384 files. Measurements use the protocol pre-stated in
`docs/PERFORMANCE_MILESTONE.md`. The committed
`benchmarks/workloads/RESULTS.md` and `benchmarks/compiler/RESULTS.md` are
frozen and were not rewritten; the runner outputs were written to scratch paths
under `/tmp`.

Single-host, single-session measurements on `hakim-linux` with the compiler
built from `current/frozen.clif` (1277522 bytes, sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`). Output
equality was checked with `cmp` before timing for every workload and for the
compiler self-compile and fixtures. Ratios use medians. No timing value is a
pass/fail rule, and no performance improvement is claimed.

| item | largest size | Talma med | C-O0 med | C-O2 med | Rust med | T/C-O2 | T/Rust |
|---|---:|---:|---:|---:|---:|---:|---:|
| `literal_search` | 256000000 buffer bytes | 0.465266 s | 0.264814 s | 0.114661 s | 0.214948 s | 4.06x | 2.16x |
| `dir_walk` | 16384 generated files | 0.031886 s | 0.015786 s | 0.015789 s | 0.015891 s | 2.02x | 2.01x |
| `json_filter` | 1600000 JSON records | 0.264774 s | 0.264819 s | 0.114600 s | 0.064505 s | 2.31x | 4.10x |
| `expr_interp` | 8000000 8-instruction groups | 0.214826 s | 0.214923 s | 0.114728 s | 0.114709 s | 1.87x | 1.87x |
| `sort_map` | 3200000 i64 elements | 0.415175 s | 0.615602 s | 0.314974 s | 0.415102 s | 1.32x | 1.00x |

| compiler or extended item | measured value |
|---|---:|
| self-compile median wall time | 0.765880 s |
| self-compile peak RSS | 158624 KiB |
| self-compile interposer malloc/free/live/requested bytes | 3849383 / 55 / 3849328 / 119980344 |
| extended `dir_walk` N=21 Talma median at 16384 files | 0.020448 s |
| extended `dir_walk` N=21 T/C-O2 and T/Rust ratios | 1.89x / 1.65x |
| extended `dir_walk` N=21 empty-process floor | 0.000594 s min, 0.000775 s median |

These current-condition values are baseline evidence. They differ from the
committed reference values named in the proposal goals (for example the
compiler median 0.665344 s and live count 3668293 in
`benchmarks/compiler/RESULTS.md`, and the `sort_map` median 0.314836 s in
`benchmarks/workloads/RESULTS.md`). No proposal target is claimed met in this
increment.

## Conditions

| item | value |
|---|---|
| host | hakim-linux |
| kernel | Linux 7.3.8-378.current |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| distro | Solus 4.9 Serenity |
| gcc | gcc (Solus) 15.2.1 20260604 |
| rustc | rustc 1.99.1 (58cf8f9c3 2026-10-13) |
| python | 3.14.11 |
| seed | `current/frozen.clif` (1277522 bytes, sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`) |
| compiler source | `current/src/compiler.talma` (sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`) |
| compiler modules | `current/lib/cmp/` |
| assembler | `assembler/target/release/talma_assembler` |
| compiler build | `talma_assembler current/frozen.clif child.o; cc -o child_compiler child.o` |
| C flags | `gcc -O0`, `gcc -O2` |
| Rust flags | `rustc -O` |
| Talma compile flags | `-I stdlib/lib` for workloads; `-I current/lib` for self-compile |
| workload N and warm-up | N=9, one warm-up |
| compiler N and warm-up | N=9, one warm-up |
| extended `dir_walk` N and warm-up | N=21, one warm-up |
| compile caps | 4 GB vmem (`RLIMIT_AS`, 4000000000 bytes), 60 s per process (`RLIMIT_CPU` and wall timeout) |
| run caps | 32 GB vmem (`RLIMIT_AS`, 32000000000 bytes), 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one process exec |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| allocation instrument | `LD_PRELOAD` malloc/free interposer recording malloc, free, live, and requested bytes |
| quiet check | machine quiet at start (no process above 5% CPU) for the workload run, the compiler run, and the extended `dir_walk` run |
| empty-process floor | 0.001524 s min (workload run, best of 9); 0.001869 s min (compiler run, best of 9); 0.000594 s min and 0.000775 s median (extended `dir_walk`, N=21) |

## Commands and frozen records

Exact commands used for the measurements:

```sh
bash benchmarks/workloads/run.sh --seed current/frozen.clif --out /tmp/talma_k7_workloads.md
bash benchmarks/compiler/run.sh --seed current/frozen.clif --src current/src/compiler.talma --lib current/lib --out /tmp/talma_k7_compiler.md
python3 -B /tmp/talma_k7_ext_dirwalk.py
```

The extended `dir_walk` scratch script is `/tmp/talma_k7_ext_dirwalk.py`
(sha256 `34650d82e9eabeb99c0b393bcb6a9637ecaffe6f88e9e520b216c88dd96f582d`)
and mirrors `benchmarks/workloads/run.sh` compiler build, peer flags, caps,
quiet check, and empty-process floor. It is not committed; all outputs went to
scratch paths and the scratch tree and binaries were removed after the
measurement.

Frozen records stayed unchanged (sha256):

| record | sha256 |
|---|---|
| `arcs/closure/ARC-PROPOSAL.md` | `3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35` |
| `arcs/closure/ARC-AMENDMENT.md` | `8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8` |
| `benchmarks/workloads/RESULTS.md` | `10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e` |
| `benchmarks/workloads/dir_walk/dir_walk.talma` | `03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7` |
| `benchmarks/compiler/RESULTS.md` | `4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b` |

`benchmarks/workloads/RESULTS.md` and `benchmarks/compiler/RESULTS.md` are
frozen records and were not rewritten by this increment. The workload runner
and compiler runner wrote scratch outputs under `/tmp`.

## talma_k16 ownership temporary closure baseline

`(measured)` The `talma_k16` tier with gate arms `K16a`, `K16b`, `K16c`, and `K16d` is the compiler RC ownership closure for unbound owned drop-tracked argument temporaries passed to borrow-classified parameters. It resolves `F079` (`closure:3`) by changing only `current/lib/cmp/rc.talma` (sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`) and `current/lib/cmp/borrow.talma` (sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`) and keeping `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; the other 16 `current/lib/cmp/*.talma` modules are byte-identical to retained `tiers/talma_k14/` (54 files, copy identity 54/54), `current/` has 56 files, and `tiers/` holds 69 previous retained tiers. It adds `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, regenerates `current/frozen.clif` to 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` from parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), and records fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif`. The `compiler/RC ownership tier` closure evidence: before-failing parent k14 `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1 blocks`; after-passing child k16 `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output, and fire-on-fault `K16b`; bound-let control `current/test/f079_buffer_rebuild_control.talma` stays balanced on both; `tiers/talma_c3/test/arr_rebuild.talma` records `MFL 4 4 0 136` on both; `LICENSE POLICY OK` remains enforced. Compiler benchmark medians: self-compile 0.177639 s, peak RSS 117884 KiB, interposer malloc/free/live/requested 2468649/56/2468593/88864584, scaling medians single M=250 0.005291 s, M=500 0.012302 s, M=1000 0.034138 s, modules K=10 0.005216 s, K=20 0.010158 s, K=40 0.025041 s. The `docs/PERFORMANCE_PROGRESS.md` record carries the corrected target outcomes; no timing threshold is asserted and no CI timing assertion is added. The parent-versus-child compiler benchmark is within the 10% margin on every matched metric: self-compile median 0.193249 s parent to 0.177639 s child (-8.08%), peak RSS 118140 to 117884 KiB (-0.22%), malloc 2479408 to 2468649 (-0.43%), free 55 to 56 (+1.82%), live 2479353 to 2468593 (-0.43%), requested bytes 88909720 to 88864584 (-0.05%), single M=250 0.005464 to 0.005291 s (-3.16%), single M=500 0.013012 to 0.012302 s (-5.46%), single M=1000 0.036918 to 0.034138 s (-7.53%), modules K=10 0.005326 to 0.005216 s (-2.07%), K=20 0.010593 to 0.010158 s (-4.10%), K=40 0.027835 to 0.025041 s (-10.04%). Workload output equality is checked at three sizes with `bash benchmarks/workloads/run.sh --check` and no record write; no full workload timing run is recorded in this increment. Falsifier: any matched metric above the 10% margin, any output mismatch, or any reproducer/control leak or invalid access.

## talma_k14 branchless select lowering baseline

`(measured)` The previous retained `talma_k14` tier with gate arms `K14a`, `K14b`, `K14c`, and `K14d` is the bounded compiler branchless select lowering for pure scalar value-position conditionals on clean `main` commit `f25418a9b84b75246e45baef16e42c952beddbc8` (PR #15 `Add AGPL-3.0-only license and project intent statement`). It preserves the #15 `AGPL-3.0-only` license statement verbatim, keeps the compiler source, seed, probe bytes, and recorded measurements unchanged from the earlier `talma_k14` branch head `7bd8885e94fa6da219506120473cdc637c6648e9`, and enforces the license policy with `current/test/license_policy.py` (sha256 `2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`, `LICENSE POLICY OK`). It rotates `talma_k13` into retained `tiers/talma_k13/` (52 files, copy identity 52/52; 68 previous retained tiers), keeps 54 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and `current/lib/cmp/bytes.talma` (sha256 `468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k13/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k14_select_probe.talma` and `current/test/license_policy.py`, and regenerates `current/frozen.clif` to 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337` from parent seed `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`). Fixed point: `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif`, following the `talma_k2` precedent; `clif_A` is 1339587 bytes sha256 `398a1d83be77710ac8d7bf36a88a33456a711cd7af12e8af70d0344d525da031`.

`(measured)` Corrected-instrument `talma_k14` workload medians at the largest sizes (parent `tiers/talma_k13/frozen.clif` before, child `current/frozen.clif` after, N=9, one warm-up, quiet host, output equality `cmp` exit 0 at all sizes before timing, 4 GB compile and 32 GB run vmem with 60 s watchdog): `literal_search` 256000000 bytes Talma median 0.163309 s before (min 0.159720 s, variance 6.723e-06 s^2) to 0.162792 s after (min 0.158826 s, variance 3.875e-06 s^2), C-O0 0.231713 s, C-O2 0.091465 s, Rust 0.199033 s, T/C-O2 1.78x, T/Rust 0.82x, peak RSS 251436 KiB; `dir_walk` 16384 files 0.011735 s (min 0.011192 s, variance 8.150e-08 s^2) to 0.011482 s (min 0.011250 s, variance 3.977e-08 s^2), C-O0 0.009604 s, C-O2 0.009590 s, Rust 0.011386 s, T/C-O2 1.20x, T/Rust 1.01x, peak RSS 16596 KiB; `json_filter` 1600000 records 0.141368 s (min 0.138241 s, variance 3.612e-06 s^2) to 0.141501 s (min 0.135595 s, variance 4.980e-06 s^2), C-O0 0.242665 s, C-O2 0.070996 s, Rust 0.050435 s, T/C-O2 1.99x, T/Rust 2.81x, peak RSS 107300 KiB; `expr_interp` 8000000 groups 0.084636 s (min 0.082942 s, variance 9.862e-07 s^2) to 0.087818 s (min 0.086587 s, variance 6.345e-07 s^2), C-O0 0.167098 s, C-O2 0.091440 s, Rust 0.098498 s, T/C-O2 0.96x, T/Rust 0.89x, peak RSS 501504 KiB; `sort_map` 3200000 elements 0.274415 s (min 0.270728 s, variance 2.084e-05 s^2) to 0.183057 s (min 0.179504 s, variance 7.019e-05 s^2), C-O0 0.415751 s, C-O2 0.257602 s, Rust 0.259745 s, T/C-O2 0.71x, T/Rust 0.70x, peak RSS 26504 KiB. Output equality held with `cmp` exit 0 at all three sizes. `T-W5` is met at 0.183057 s, T/C-O2 0.71x, and T/Rust 0.70x; `T-W1`, `T-W2`, and `T-W4` remain met; `T-W3` remains not met at 0.141501 s with ratios 1.99x and 2.81x.

`(measured)` Corrected-instrument extended `dir_walk` N=21 at 16384 files, output `16384 40 802777` with `cmp` exit 0 before timing: before Talma min 0.011118 s, median 0.011605 s, max 0.013579 s, variance 3.542e-07 s^2, peak RSS 15860 KiB, C-O0 0.009685 s, C-O2 0.009551 s, Rust 0.011054 s, ratios T/C-O0 1.20x, T/C-O2 1.22x, T/Rust 1.05x, floor min 0.000638 s / median 0.000832 s / max 0.001047 s / variance 8.047e-09 s^2, floor separation 13.95x median / 18.19x min; after Talma min 0.011195 s, median 0.011575 s, max 0.012583 s, variance 1.509e-07 s^2, peak RSS 15852 KiB, C-O0 0.009809 s, C-O2 0.009507 s, Rust 0.011270 s, ratios T/C-O0 1.18x, T/C-O2 1.22x, T/Rust 1.03x, floor min 0.000709 s / median 0.000810 s / max 0.000937 s / variance 3.937e-09 s^2, floor separation 14.30x median / 16.33x min. Outcomes: `T-D1`, `T-D2`, and `T-D3` met with after median 0.011575 s, ratios T/C-O2 1.22x and T/Rust 1.03x, and floor separation 14.30x.

`(measured)` Corrected-instrument compiler benchmark parent-versus-child deltas: self-compile median 0.186240 s to 0.185602 s (-0.000638 s, -0.34%), child min 0.183621 s, max 0.187140 s, variance 1.406e-06 s^2, empty-process floor 0.000846 s; peak RSS 117348 to 116836 KiB (-0.44%); malloc 2456524 to 2456084 (-0.02%); free 55 to 55 (0.00%); live 2456469 to 2456029 (-0.02%); requested bytes 88200784 to 88187232 (-0.02%); single M=250 0.005346 to 0.005318 s (-0.52%), single M=500 0.012638 to 0.012532 s (-0.84%), single M=1000 0.036246 to 0.036772 s (+1.45%), modules K=10 0.005400 to 0.005260 s (-2.60%), modules K=20 0.010094 to 0.010383 s (+2.86%), modules K=40 0.026410 to 0.027041 s (+2.39%); all matched deltas are within the pre-stated 10% margin. Outcomes: `T-C1`, `T-C2`, `T-C5` met; `T-C3` and `T-C4` not met under the unchanged `F049`/`F070` process-lifetime tradeoff; `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, and `T-D3` met; `T-W3` not met. Probe `current/test/k14_select_probe.talma` expected stdout is the 10-byte stream `K14 PROBE\n` with exit 0; parent k13 CLIF is 16861 bytes sha256 `54afc0ebcef271c06f5479afc5398c806a12be06160807ead00104464a164c7e`, child k14 CLIF is 16491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`; compiled-probe Valgrind reports `ERROR SUMMARY: 0 errors from 0 contexts`; interposer compile counts are parent `27568/0/27568/996288` and child `27368/0/27368/990128`; compiler-binary Valgrind host skip reports `21 errors from 5 contexts` for both parent and child with inherited pins `33 errors from 8 contexts`, `70 errors from 14 contexts`, `74 errors from 14 contexts`, and `133 errors from 17 contexts` preserved. Pre-correction and `talma_k13` outcomes are historical.

## talma_k13 masked byte-load peephole baseline

`(measured)` The `talma_k13` tier with gate arms `K13a`, `K13b`, `K13c`, and `K13d` is the bounded compiler masked byte-load peephole on clean `main` commit `e351501538f23155b84202b3fb65e4f940d20a43`. It rotates `talma_k12` into retained `tiers/talma_k12/` (51 files, copy identity 51/51; 67 previous retained tiers), keeps 52 files in `current/`, changes only `current/lib/cmp/emit.talma` (sha256 `59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and `current/lib/cmp/bytes.talma` (sha256 `6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` unchanged, leaves the other 16 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k12/` (17 unchanged compiler source files including `current/src/compiler.talma`), adds `current/test/k13_byte_mask_probe.talma`, and regenerates `current/frozen.clif` to 1327650 bytes sha256 `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a` from parent seed `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`). Fixed point: `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif`, following the `talma_k2` precedent; `clif_A` is 1328552 bytes sha256 `1d890abe0107e87c009614a247730d5d1a133cfafc8ef433bc8d7078480594fd`.

`(measured)` Corrected-instrument `talma_k13` workload medians at the largest sizes (parent `tiers/talma_k12/frozen.clif` before, child `current/frozen.clif` after, N=9, one warm-up, quiet host, output equality `cmp` exit 0 at all sizes before timing, 4 GB compile and 32 GB run vmem with 60 s watchdog): `literal_search` 256000000 bytes Talma median 0.185830 s before (min 0.184522 s, variance 9.514e-07 s^2) to 0.160059 s after (min 0.159139 s, variance 1.910e-05 s^2), C-O0 0.226363 s, C-O2 0.091052 s, Rust 0.198807 s, T/C-O2 1.76x, T/Rust 0.81x, peak RSS 251508 KiB; `dir_walk` 16384 files 0.011409 s (min 0.011266 s, variance 2.128e-07 s^2) to 0.011388 s (min 0.011162 s, variance 6.259e-08 s^2), C-O0 0.009526 s, C-O2 0.009594 s, Rust 0.011159 s, T/C-O2 1.19x, T/Rust 1.02x, peak RSS 16588 KiB; `json_filter` 1600000 records 0.138335 s (min 0.133745 s, variance 2.262e-06 s^2) to 0.140290 s (min 0.138715 s, variance 1.467e-06 s^2), C-O0 0.242304 s, C-O2 0.070159 s, Rust 0.050302 s, T/C-O2 2.00x, T/Rust 2.79x, peak RSS 107236 KiB; `expr_interp` 8000000 groups 0.084622 s (min 0.083588 s, variance 4.074e-07 s^2) to 0.085236 s (min 0.084138 s, variance 1.657e-06 s^2), C-O0 0.167657 s, C-O2 0.091533 s, Rust 0.098968 s, T/C-O2 0.93x, T/Rust 0.86x, peak RSS 501508 KiB; `sort_map` 3200000 elements 0.271351 s (min 0.269732 s, variance 1.369e-05 s^2) to 0.277455 s (min 0.270466 s, variance 1.425e-05 s^2), C-O0 0.400202 s, C-O2 0.256875 s, Rust 0.261348 s, T/C-O2 1.08x, T/Rust 1.06x, peak RSS 26508 KiB. Output equality held with `cmp` exit 0 at all three sizes.

`(measured)` Corrected-instrument extended `dir_walk` N=21 at 16384 files, output `16384 40 802777` with `cmp` exit 0 before timing: before Talma min 0.011282 s, median 0.011626 s, max 0.013051 s, variance 2.036e-07 s^2, peak RSS 15844 KiB, C-O0 0.009658 s, C-O2 0.009690 s, Rust 0.011188 s, ratios T/C-O0 1.20x, T/C-O2 1.20x, T/Rust 1.04x, floor min 0.000746 s / median 0.000811 s / max 0.001005 s / variance 3.804e-09 s^2, floor separation 14.34x median / 15.59x min; after Talma min 0.011218 s, median 0.011706 s, max 0.016598 s, variance 2.576e-06 s^2, peak RSS 15860 KiB, C-O0 0.009741 s, C-O2 0.009492 s, Rust 0.011132 s, ratios T/C-O0 1.20x, T/C-O2 1.23x, T/Rust 1.05x, floor min 0.000712 s / median 0.000853 s / max 0.001092 s / variance 7.273e-09 s^2, floor separation 13.73x median / 16.43x min. Outcomes: `T-D1`, `T-D2`, and `T-D3` met.

`(measured)` Corrected-instrument compiler benchmark parent-versus-child deltas: self-compile median 0.184092 s to 0.182140 s (-0.001952 s, -1.06%), child min 0.181745 s, max 0.184482 s, variance 7.758e-07 s^2, empty-process floor 0.000832 s; peak RSS 116092 to 116092 KiB (0.00%); malloc 2436673 to 2436253 (-0.02%); free 55 to 55 (0.00%); live 2436618 to 2436198 (-0.02%); requested bytes 87588984 to 87576696 (-0.01%); single M=250 0.005365 to 0.005220 s (-2.70%), single M=500 0.012520 to 0.012085 s (-3.47%), single M=1000 0.036861 to 0.036010 s (-2.31%), modules K=10 0.005304 to 0.005194 s (-2.07%), modules K=20 0.010463 to 0.010256 s (-1.98%), modules K=40 0.026750 to 0.026532 s (-0.81%); all matched deltas are within the pre-stated 10% margin. Outcomes: `T-C1`, `T-C2`, `T-C5`, `T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, and `T-D3` met; `T-W3` not met (0.140290 s, ratios 2.00x/2.79x); `T-W5` not met (median 0.277455 s meets 0.280 s, T/C-O2 1.08x and T/Rust 1.06x exceed 1.05x); `T-C3` and `T-C4` not met under the unchanged `F049`/`F070` process-lifetime tradeoff. Pre-correction and `talma_k12` outcomes are historical.
Probe `current/test/k13_byte_mask_probe.talma` expected stdout is the 10-byte stream `K13 PROBE\n` with exit 0; parent k12 CLIF is 11360 bytes sha256 `69b2477a19a236ab71c318439ca75dfead46b29e937d9f43f0bef356ebebff99`, child k13 CLIF is 10358 bytes sha256 `21aead14aaafe14ad6bc2cc404463e00777e8673be4ddcde40e665707b2c1076`, and both binaries match that output and exit 0.

## talma_k12 pure-argument inlining baseline

Instrument-correction note: the `talma_k8`-`talma_k11` numbers and the
`talma_k12` paragraphs below were recorded with runners whose timed path used
`subprocess.run(..., timeout=TIME_CAP)`, which polls with up to 50 ms sleeps in
CPython 3.14.11; they are preserved as historical records. The next paragraph
records the corrected `talma_k12` tier facts; the pre-correction `talma_k12`
measurement paragraphs after it are labeled historical, and the
corrected-instrument measurements with the blocking `Popen` wait and one-shot
60 s `SIGALRM` watchdog (no timeout polling) follow those historical
paragraphs. Sleep controls with the old instrument measured 0.160 s -> 0.2140 s,
0.165 s -> 0.2139 s, 0.180 s -> 0.2139 s, and 0.195 s -> 0.2138 s; with the
corrected instrument they measured 0.160 s -> 0.1667 s, 0.165 s -> 0.1722 s,
0.180 s -> 0.1869 s, and 0.195 s -> 0.2027 s in the same session.

`(measured)` The `talma_k12` tier with gate arms `K12a`, `K12b`, `K12c`, and `K12d` is the bounded single-use pure-argument extension of post-RC leaf-call inlining on clean `main` commit `d388143b599c0ef8922b3378672e9abf3438f56e`. It rotates `talma_k11` into retained `tiers/talma_k11/` (50 files, copy identity 50/50; 66 previous retained tiers), keeps 51 files in `current/`, changes only `current/lib/cmp/unroll.talma` (sha256 `ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5`), keeps `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`, adds `current/test/k12_inline_probe.talma`, and regenerates `current/frozen.clif` to 1324308 bytes sha256 `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3` from parent seed `tiers/talma_k11/frozen.clif` (1312916 bytes, sha256 `17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`). Fixed point: `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif`, following the `talma_k2` precedent; `clif_A` is 1323178 bytes sha256 `4fa70ef5f03c4cf43d1d486a2cca0dc90c28fd7f2d210034a0851a3405166975`. The other 18 compiler modules and all eight stdlib modules stay byte-identical to `tiers/talma_k11/`.

Pre-correction historical measurement paragraphs (polling-quantized instrument; retained as historical and superseded by the corrected-instrument measurements below):

`(measured)` Pre-correction historical record: same-session workload medians at the largest sizes under the workload protocol (parent seed `tiers/talma_k11/frozen.clif`, child seed `current/frozen.clif`, N=9, one warm-up, quiet host, output equality with `cmp` exit 0, 4 GB compile vmem, 32 GB run vmem, 60 s per process): instrument floor before run 0.001785 s and after run 0.001809 s. Output equality held at all five workloads and all three sizes: `literal_search` 16000000 `16000000 3907 123 31254480177`, 64000000 `64000000 15625 123 499969921875`, 256000000 `256000000 62500 123 7999879687500`; `dir_walk` 1024 `1024 40 50200`, 4096 `4096 40 200677`, 16384 `16384 40 802777`; `json_filter` 100000 `9100 8082`, 400000 `36400 16383`, 1600000 `145600 39028`; `expr_interp` 500000 `4000001 53625`, 2000000 `16000001 62425`, 8000000 `64000001 29913`; `sort_map` 200000 `200000 6553549456 54816`, 800000 `800000 26214019037 7213`, 3200000 `3200000 104856099188 14716`.

| workload (largest size) | phase | Talma min (s) | Talma median (s) | Talma variance (s^2) | C-O0 median (s) | C-O2 median (s) | Rust median (s) | T/C-O2 | T/Rust | Talma peak RSS (KiB) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `literal_search` 256000000 | before | 0.214657 | 0.214865 | 1.035e-08 | 0.264898 | 0.114750 | 0.214863 | 1.87x | 1.00x | 251504 |
| `literal_search` 256000000 | after | 0.214745 | 0.214888 | 5.139e-09 | 0.264888 | 0.114813 | 0.214911 | 1.87x | 1.00x | 251512 |
| `dir_walk` 16384 | before | 0.016009 | 0.016102 | 1.347e-09 | 0.016113 | 0.016102 | 0.016104 | 1.00x | 1.00x | 16572 |
| `dir_walk` 16384 | after | 0.015991 | 0.016103 | 2.219e-09 | 0.016135 | 0.016077 | 0.016114 | 1.00x | 1.00x | 16560 |
| `json_filter` 1600000 | before | 0.214578 | 0.214741 | 5.876e-09 | 0.264867 | 0.114623 | 0.064528 | 1.87x | 3.33x | 107224 |
| `json_filter` 1600000 | after | 0.164518 | 0.164616 | 5.749e-08 | 0.264850 | 0.114553 | 0.064551 | 1.44x | 2.55x | 107228 |
| `expr_interp` 8000000 | before | 0.164582 | 0.164866 | 3.642e-08 | 0.214982 | 0.114833 | 0.114849 | 1.44x | 1.44x | 501500 |
| `expr_interp` 8000000 | after | 0.114697 | 0.114805 | 5.042e-09 | 0.214861 | 0.114744 | 0.114781 | 1.00x | 1.00x | 501504 |
| `sort_map` 3200000 | before | 0.314764 | 0.315282 | 2.474e-03 | 0.415074 | 0.264797 | 0.264768 | 1.19x | 1.19x | 26444 |
| `sort_map` 3200000 | after | 0.314745 | 0.314915 | 4.873e-09 | 0.415044 | 0.264766 | 0.264765 | 1.19x | 1.19x | 26508 |

`(measured)` Pre-correction historical record: extended `dir_walk` N=21 at 16384 generated files: before Talma median 0.016050 s (min 0.015897, max 0.016244, variance 6.274e-09, peak RSS 15784 KiB), C-O0 0.016041 s, C-O2 0.016068 s, Rust 0.016105 s, floor min 0.001766 s / median 0.001805 s / max 0.001957 s / variance 2.384e-09, floor separation 8.89x median and 9.09x min; after Talma median 0.016113 s (min 0.015986, max 0.016285, variance 5.709e-09, peak RSS 15780 KiB), C-O0 0.016109 s, C-O2 0.016048 s, Rust 0.016062 s, floor min 0.001694 s / median 0.001820 s / max 0.001983 s / variance 4.774e-09, floor separation 8.86x median and 9.51x min; output `16384 40 802777` with `cmp` exit 0 before timing on both runs. `T-D1` and `T-D2` met; `T-D3` not met with gap 0.002087 s to the 10x boundary 0.018200 s, owner later workload/instrument tier, trigger floor-separation re-evaluation or larger-size protocol, falsifier measured N=21 median below 10x floor.

`(measured)` Pre-correction historical record: compiler benchmark parent-versus-child deltas under the compiler protocol: self-compile median 0.214790 s to 0.214823 s (+0.02%), peak RSS 116432 to 116432 KiB (0.00%), malloc 2427910 to 2429000 (+0.04%), free 55 to 55 (0.00%), live 2427855 to 2428945 (+0.04%), requested bytes 87060280 to 87088224 (+0.03%), single M=250 0.008075 to 0.008031 s (-0.54%), single M=500 0.016189 to 0.016084 s (-0.65%), single M=1000 0.064422 to 0.064512 s (+0.14%), modules K=10 0.008069 to 0.008038 s (-0.39%), modules K=20 0.016240 to 0.016167 s (-0.45%), and modules K=40 0.032336 to 0.032273 s (-0.19%); all matched deltas are within the 10% margin. `T-C1`, `T-C2`, and `T-C5` met; `T-C3` and `T-C4` not met under the unchanged `F049`/`F070` process-lifetime tradeoff.

`(measured)` Pre-correction historical record: probe `current/test/k12_inline_probe.talma` expected stdout the 10-byte stream `K12 PROBE\n` and exit 0; parent k11 CLIF 29027 bytes sha256 `d9fc33ffbd7a2f4edcefd15421421387c10eb46201697a87b3412329c6a70d49`, child k12 CLIF 28913 bytes sha256 `8b4fe1842a8dd0367338dffe5211fbfd5d28a3910c147905bb800d083db0c370`; compiled-probe Valgrind clean (`ERROR SUMMARY: 0 errors from 0 contexts`); interposer compile counts parent `57883/1/57882/2089656`, child `57877/1/57876/2089352`; compiler-binary Valgrind host skip `70 errors from 14 contexts` for both parent and child on the k12 probe with inherited `74 errors from 14 contexts` on the k11 probe and `133 errors from 17 contexts` on the k9 probe; `F049`/`F070` retained. Structural: `expr_interp` `genGroup` has 2 calls to `mkWord` (the two `irem` arguments) and 2 inlined pure-argument sites; `json_filter` `jExpect` and `jHex4` have no `jb` calls and `jStrGo` retains only its `jHex4` call; `jb` remains a defn. Pre-correction historical target outcomes (`T-W4` met; `T-W1`, `T-W2`, `T-D1`, `T-D2`, `T-C1`, `T-C2`, `T-C5` met; `T-W3`, `T-W5`, `T-D3`, `T-C3`, `T-C4` not met with gaps, owners, triggers, and falsifiers) are recorded in `docs/PERFORMANCE_PROGRESS.md`. No timing value is a pass/fail rule and no CI job gains a timing assertion.

`(measured)` Corrected-instrument `talma_k12` workload medians at the largest
sizes (parent `tiers/talma_k11/frozen.clif` before, child `current/frozen.clif`
after, N=9, one warm-up, quiet host, output equality `cmp` exit 0 at all sizes
before timing, 4 GB compile and 32 GB run vmem with 60 s watchdog; floor
0.000818 s before and 0.000820 s after): `literal_search` 256000000 bytes Talma
median 0.185711 s before (min 0.184582 s, variance 3.050e-07 s^2) to 0.186682 s
after (min 0.184867 s, variance 7.357e-07 s^2), C-O0 0.229221 s, C-O2 0.091662
s, Rust 0.199965 s, T/C-O2 2.04x, T/Rust 0.93x, peak RSS 251436 KiB;
`dir_walk` 16384 files 0.011345 s (min 0.011121 s, variance 5.490e-08 s^2) to
0.011662 s (min 0.011236 s, variance 2.955e-07 s^2), C-O0 0.009671 s, C-O2
0.009539 s, Rust 0.011252 s, T/C-O2 1.22x, T/Rust 1.04x, peak RSS 16448 KiB;
`json_filter` 1600000 records 0.201112 s (min 0.196160 s, variance 5.711e-06
s^2) to 0.138698 s (min 0.135105 s, variance 2.829e-06 s^2), C-O0 0.243927 s,
C-O2 0.071047 s, Rust 0.050185 s, T/C-O2 1.95x, T/Rust 2.76x, peak RSS 107232
KiB; `expr_interp` 8000000 groups 0.133734 s (min 0.132563 s, variance 3.175e-07
s^2) to 0.085256 s (min 0.084116 s, variance 2.615e-07 s^2), C-O0 0.167516 s,
C-O2 0.091642 s, Rust 0.099192 s, T/C-O2 0.93x, T/Rust 0.86x, peak RSS 501508
KiB; `sort_map` 3200000 elements 0.272898 s (min 0.270628 s, variance 5.765e-06
s^2) to 0.273971 s (min 0.271442 s, variance 2.011e-05 s^2), C-O0 0.410283 s,
C-O2 0.256466 s, Rust 0.259778 s, T/C-O2 1.07x, T/Rust 1.05x (1.0546x), peak
RSS 26432 KiB. Output equality held with `cmp` exit 0 at all three sizes.

`(measured)` Corrected-instrument extended `dir_walk` N=21 at 16384 files,
output `16384 40 802777` with `cmp` exit 0 before timing: before Talma min
0.011075 s, median 0.011506 s, max 0.012027 s, variance 6.905e-08 s^2, peak
RSS 15600 KiB, C-O0 0.009655 s, C-O2 0.009600 s, Rust 0.011273 s, ratios
T/C-O0 1.19x, T/C-O2 1.20x, T/Rust 1.02x, floor min 0.000694 s / median
0.000822 s / max 0.001097 s / variance 5.831e-09 s^2, floor separation 13.99x
median / 16.58x min; after Talma min 0.010965 s, median 0.011416 s, max
0.013136 s, variance 2.046e-07 s^2, peak RSS 15708 KiB, C-O0 0.009640 s, C-O2
0.009694 s, Rust 0.011098 s, ratios T/C-O0 1.18x, T/C-O2 1.18x, T/Rust 1.03x,
floor min 0.000759 s / median 0.000813 s / max 0.001003 s / variance
3.459e-09 s^2, floor separation 14.04x median / 15.04x min.

`(measured)` Corrected-instrument compiler benchmark parent-versus-child deltas:
self-compile median 0.188528 s to 0.185182 s (-1.78%), child min 0.182352 s,
max 0.188989 s, variance 4.002e-06 s^2, empty-process floor 0.000862 s; peak
RSS 115324 to 115580 KiB (+0.22%); malloc 2428778 to 2429868 (+0.04%); free 55
to 55 (0.00%); live 2428723 to 2429813 (+0.04%); requested bytes 87087712 to
87115656 (+0.03%); single M=250 0.005323 to 0.005251 s (-1.37%), single M=500
0.012693 to 0.012742 s (+0.38%), single M=1000 0.036170 to 0.035504 s (-1.84%),
modules K=10 0.005283 to 0.005366 s (+1.56%), modules K=20 0.010579 to 0.010114
s (-4.39%), modules K=40 0.026815 to 0.026784 s (-0.12%); all matched deltas
are within the pre-stated 10% margin. Corrected outcomes: `T-C1`, `T-C2`,
`T-C5`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, and `T-D3` met; `T-W1` not met (median
0.186682 s meets 0.250 s and T/Rust 0.93x meets 1.25x, but T/C-O2 2.04x exceeds
2.00x by 0.04x); `T-W3` not met (0.138698 s, ratios 1.95x/2.76x); `T-W5` not
met (median 0.273971 s meets 0.280 s, T/C-O2 1.07x and T/Rust 1.05x exceed
1.05x); `T-C3` and `T-C4` not met under the unchanged `F049`/`F070`
process-lifetime tradeoff. Pre-correction historical outcomes for this tier
recorded `T-W1` met and `T-D3` not met; those values came from the
polling-quantized instrument and are not used for the corrected status.

## talma_k11 leaf-call inlining baseline

The `talma_k11` tier with gate arms `K11a`, `K11b`, `K11c`, and `K11d` is the bounded compiler post-RC leaf-call inlining tier on clean `main` commit `7b427439cc472341db1d8dc7f2539a58822cee54` rotates
`talma_k10` into retained `tiers/talma_k10/` (49 files, copy identity 49/49;
65 previous retained tiers), keeps 50 files in `current/`, changes only
`current/src/compiler.talma` (sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`) and
`current/lib/cmp/unroll.talma` (sha256
`6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9`), adds
`current/test/k11_inline_probe.talma`, and regenerates `current/frozen.clif`
to 1312916 bytes sha256
`17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`. Fixed
point: `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif`,
following the `talma_k2` precedent; `clif_A` is 1330267 bytes sha256
`5453c9124c2ea55886fc985d6b701f2f46ced27be0841c6565dbe9f5d54da8a8`.

Same-session parent-versus-child workload medians at the largest sizes under
the workload protocol (parent seed `tiers/talma_k10/frozen.clif`, child seed
`current/frozen.clif`, N=9, one warm-up, quiet host, output equality with `cmp`
exit 0): `literal_search` 256000000 buffer bytes before 0.414965 s with
T/C-O2 3.62x and T/Rust 1.93x, after 0.214807 s with C-O0 0.264851 s, C-O2
0.114738 s, Rust 0.214943 s, T/C-O2 1.87x and T/Rust 1.00x; `dir_walk` 16384
files before 0.016013 s after 0.016057 s with T/C-O2 and T/Rust 1.00x;
`json_filter` 1600000 records before 0.264766 s after 0.214775 s with C-O2
0.114608 s, Rust 0.064574 s, T/C-O2 1.87x, T/Rust 3.33x; `expr_interp`
8000000 groups before 0.164683 s after 0.164742 s with T/C-O2 and T/Rust
1.44x; `sort_map` 3200000 elements before 0.314877 s after 0.314896 s with
T/C-O2 and T/Rust 1.19x. Instrument floor after run 0.001713 s; before run
0.001809 s. `T-W1` is met; `T-W2`, `T-D1`, and `T-D2` are met; `T-W3`,
`T-W4`, `T-W5`, and `T-D3` are not met with gaps recorded in
`docs/PERFORMANCE_PROGRESS.md`.

Extended `dir_walk` N=21 at 16384 generated files: before Talma median
0.016105 s with floor median 0.001804 s (8.93x floor), after Talma median
0.016044 s with floor median 0.001806 s (8.88x floor), C-O2 0.016001 s, Rust
0.016063 s, T/C-O2 and T/Rust 1.00x, output `16384 40 802777` with `cmp` exit 0; `T-D1` and `T-D2` met, `T-D3` not met.

Compiler benchmark parent-versus-child deltas under the compiler protocol:
self-compile median 0.214869 s to 0.214863 s (0.00%), peak RSS 114044 to
115664 KiB (+1.42%), malloc 2403322 to 2412694 (+0.39%), free 55 to 55
(0.00%), live 2403267 to 2412639 (+0.39%), requested bytes 86154808 to
86585808 (+0.50%), single M=250 through M=1000 and modules K=10 through K=40
within 1.00% relative change; all matched deltas are within the 10% margin.
`T-C1`, `T-C2`, and `T-C5` are met; `T-C3` and `T-C4` are not met under the
unchanged `F049`/`F070` process-lifetime tradeoff.

Probe: `current/test/k11_inline_probe.talma` expected stdout the 11-byte stream `K11 PROBE\n\0`
(trailing NUL) and exit 0; parent CLIF 28835 bytes sha256
`9827656af9d5c64bc955157621f064f96d6ebecb399b6ebbb2e91d0c8dfd620a`; child
CLIF 28104 bytes sha256
`5e04fe03d0758a59854cc5c7588e14310d65fe46a7919bf1191ace7f09b570bc`;
compiled-probe Valgrind clean (`ERROR SUMMARY: 0 errors from 0 contexts`);
interposer compile counts parent `55660/1/55659/2006360`, child
`55791/1/55790/2016472`; compiler-binary Valgrind host skip `74 errors from
14 contexts` for both parent and child in the pre-existing compiler field-read
pattern with `F049`/`F070` retained. `literal_search` child `scanGo` has 0
`call` instructions and no `matchAt` call, while `matchAt` remains a defn.

The stopped pre-RC design is a rejected-design limit: owner `compiler/RC
ownership tier`; trigger any future pre-RC call-site inliner or any change
removing call-boundary RC increment for drop-tracked arguments; falsifier a
compiler build that inlines a call whose drop-tracked argument needs
`talmaIncRc` wrapping or loses that wrapper, failing the minimal
`applyI64Fn`/`FnType` reproducer with exit 1 `callee expression is not a
function type` and Valgrind invalid read in `tcCallIndirect`. No timing value
is a pass/fail rule and no CI job gains a timing assertion.

## Workload baseline

Command:
`bash benchmarks/workloads/run.sh --seed current/frozen.clif --out /tmp/talma_k7_workloads.md`.
Conditions: workload protocol in `docs/PERFORMANCE_MILESTONE.md`; N=9 with one
warm-up; quiet host check; 32 GB vmem and 60 s per run; output equality with
`cmp` exit 0 before timing; ratios from medians. The workload run took 66.10 s
wall time under `/usr/bin/time -p` and printed `wrote
/tmp/talma_k7_workloads.md`.

Common output equality for every workload and all three sizes: raw stdout of
Talma, C-O0, C-O2, and Rust compared with `cmp` exit 0 before timing. Largest
size rows report minimum, median, and population variance (s^2) over the N=9
timed runs; peak RSS is from the separate `os.fork`/`os.wait4` pass.

### literal_search

Largest size 256000000 buffer bytes; empty-process floor 0.001524 s min (best
of 9); output `256000000 62500 123 7999879687500`.

| impl | min (s) | median (s) | variance (s^2) | peak RSS (KiB) |
|---|---:|---:|---:|---:|
| Talma | 0.465068 | 0.465266 | 1.427e-08 | 251496 |
| C-O0 | 0.264712 | 0.264814 | 6.307e-09 | 251764 |
| C-O2 | 0.114572 | 0.114661 | 6.045e-09 | 251752 |
| Rust | 0.214654 | 0.214948 | 1.778e-08 | 252344 |

Ratios: T/C-O0 1.76x, T/C-O2 4.06x, T/Rust 2.16x. Output at the other sizes:
16000000 `16000000 3907 123 31254480177`, 64000000 `64000000 15625 123
499969921875`; all byte-equal with `cmp` exit 0.

### dir_walk

Largest size 16384 generated files; empty-process floor 0.001524 s min (best
of 9); output `16384 40 802777`.

| impl | min (s) | median (s) | variance (s^2) | peak RSS (KiB) |
|---|---:|---:|---:|---:|
| Talma | 0.031807 | 0.031886 | 1.295e-08 | 16684 |
| C-O0 | 0.015699 | 0.015786 | 2.555e-05 | 16684 |
| C-O2 | 0.015766 | 0.015789 | 1.780e-08 | 16684 |
| Rust | 0.015738 | 0.015891 | 5.672e-05 | 16684 |

Ratios: T/C-O0 2.02x, T/C-O2 2.02x, T/Rust 2.01x. Output at the other sizes:
1024 `1024 40 50200`, 4096 `4096 40 200677`; all byte-equal with `cmp` exit 0.

### json_filter

Largest size 1600000 JSON records; empty-process floor 0.001524 s min (best of
9); output `145600 39028`.

| impl | min (s) | median (s) | variance (s^2) | peak RSS (KiB) |
|---|---:|---:|---:|---:|
| Talma | 0.264671 | 0.264774 | 4.269e-09 | 107300 |
| C-O0 | 0.264610 | 0.264819 | 9.644e-09 | 107556 |
| C-O2 | 0.114457 | 0.114600 | 4.560e-09 | 107552 |
| Rust | 0.064443 | 0.064505 | 1.138e-08 | 108172 |

Ratios: T/C-O0 1.00x, T/C-O2 2.31x, T/Rust 4.10x. Output at the other sizes:
100000 `9100 8082`, 400000 `36400 16383`; all byte-equal with `cmp` exit 0.

### expr_interp

Largest size 8000000 8-instruction groups; empty-process floor 0.001524 s min
(best of 9); output `64000001 29913`.

| impl | min (s) | median (s) | variance (s^2) | peak RSS (KiB) |
|---|---:|---:|---:|---:|
| Talma | 0.214690 | 0.214826 | 1.294e-08 | 501504 |
| C-O0 | 0.214721 | 0.214923 | 7.298e-09 | 501992 |
| C-O2 | 0.114596 | 0.114728 | 1.353e-08 | 501764 |
| Rust | 0.114557 | 0.114709 | 1.570e-08 | 502316 |

Ratios: T/C-O0 1.00x, T/C-O2 1.87x, T/Rust 1.87x. Output at the other sizes:
500000 `4000001 53625`, 2000000 `16000001 62425`; all byte-equal with `cmp`
exit 0.

### sort_map

Largest size 3200000 i64 elements; empty-process floor 0.001524 s min (best of
9); output `3200000 104856099188 14716`.

| impl | min (s) | median (s) | variance (s^2) | peak RSS (KiB) |
|---|---:|---:|---:|---:|
| Talma | 0.314992 | 0.415175 | 9.919e-04 | 26440 |
| C-O0 | 0.615457 | 0.615602 | 1.178e-03 | 27004 |
| C-O2 | 0.314835 | 0.314974 | 2.471e-04 | 26760 |
| Rust | 0.314874 | 0.415102 | 1.675e-03 | 27012 |

Ratios: T/C-O0 0.67x, T/C-O2 1.32x, T/Rust 1.00x. Output at the other sizes:
200000 `200000 6553549456 54816`, 800000 `800000 26214019037 7213`; all
byte-equal with `cmp` exit 0. The largest-size Talma and Rust distributions
show a bimodal spread between approximately 0.315 s and 0.415 s, reflected in
the variance above; the median is recorded as measured.

## Compiler self-compile baseline

Command: `bash benchmarks/compiler/run.sh --seed current/frozen.clif --src
current/src/compiler.talma --lib current/lib --out
/tmp/talma_k7_compiler.md`. Conditions: compiler self-compile protocol in
`docs/PERFORMANCE_MILESTONE.md`; N=9 with one warm-up; quiet host check; 4 GB
vmem and 60 s per compile; empty-process floor 0.001869 s min (best of 9). The
compiler run took 14.26 s wall time under `/usr/bin/time -p` and printed
`wrote /tmp/talma_k7_compiler.md`.

Self-compile emitted CLIF equals `current/frozen.clif` byte-for-byte (`cmp`
exit 0; 1277522 bytes, sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`). Each of
the six scaling fixtures was compiled twice before timing and the two CLIF
outputs are byte-identical (`cmp` exit 0).

| metric | value |
|---|---:|
| self-compile min (s) | 0.715773 |
| self-compile median (s) | 0.765880 |
| self-compile max (s) | 0.766346 |
| self-compile population variance (s^2) | 2.484e-04 |
| self-compile CLIF bytes | 1277522 |
| self-compile peak RSS (KiB) | 158624 |
| interposer malloc count | 3849383 |
| interposer free count | 55 |
| interposer live count | 3849328 |
| interposer requested bytes | 119980344 |
| single M=250 median (s) | 0.016319 |
| single M=500 median (s) | 0.064004 |
| single M=1000 median (s) | 0.114916 |
| modules K=10 per=25 median (s) | 0.016340 |
| modules K=20 per=25 median (s) | 0.032498 |
| modules K=40 per=25 median (s) | 0.114684 |

Interposer run: `malloc=3849383 free=55 live=3849328
requested_bytes=119980344`. The free count of 55 and live count of 3849328
match the recorded compiler process-lifetime allocation behavior in
`benchmarks/compiler/RESULTS.md` (free 55, live 3668293 at the committed
measurement); no unexpected `MALLOC != FREE` or `LIVE > 0` appears beyond that
recorded behavior, and `F079` was tracked open at that freeze and resolved in `talma_k16`.

## Post-change compiler baseline

This section records the post-change `talma_k8` compiler self-compile values
under the same protocol and host/session, while the pre-change `talma_k7`
baseline above stays preserved as history. Target outcomes and the
`T-C3`/`T-C4` process-lifetime tradeoff are recorded in
`docs/PERFORMANCE_PROGRESS.md`.

Command:
`bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k7/frozen.clif --out current/COMPILER_BENCHMARK.md`.
Conditions: compiler self-compile protocol in `docs/PERFORMANCE_MILESTONE.md`;
parent seed `tiers/talma_k7/frozen.clif` (1277522 bytes, sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`); child
seed `current/frozen.clif` (1278610 bytes, sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`); N=9 with
one warm-up; quiet host check; 4 GB vmem and 60 s per compile; empty-process
floor 0.001856 s (best of 9); emitted CLIF equality with `cmp` exit 0 before
timing.

Changed compiler source allowlist: `current/lib/cmp/base.talma` sha256
`5599a4d0bde97f0157f7ff36d24e835d59726f0ed282d10320f2de54f39fcda4`,
`current/lib/cmp/loader.talma` sha256
`2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381`, and
`current/lib/cmp/prelude.talma` sha256
`ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160`.
`current/src/compiler.talma` keeps sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`.

| metric | parent compiler | child compiler |
|---|---:|---:|
| self-compile min (s) | 0.765831 (separate parent run) | 0.715829 |
| self-compile median (s) | 0.765946 | 0.716012 |
| self-compile max (s) | 0.818675 (separate parent run) | 0.716514 |
| self-compile population variance (s^2) | 4.575e-04 (separate parent run) | 5.991e-08 |
| self-compile peak RSS (KiB) | 156992 | 109680 |
| interposer malloc count | 3856972 | 2308582 |
| interposer free count | 55 | 55 |
| interposer live count | 3856917 | 2308527 |
| interposer requested bytes | 120198960 | 83115760 |
| single M=250 median (s) | 0.016822 | 0.016862 |
| single M=500 median (s) | 0.065361 | 0.065353 |
| single M=1000 median (s) | 0.114838 | 0.115288 |
| modules K=10 per=25 median (s) | 0.016693 | 0.016706 |
| modules K=20 per=25 median (s) | 0.064321 | 0.032480 |
| modules K=40 per=25 median (s) | 0.115197 | 0.114702 |

The separate parent full-statistics run `/tmp/k8_parent_selfcompile.py`
(sha256 `f497c18b647578abe560d8728ea16a4d21603ea8707b315fdc31af88bd886dc3`)
recorded parent minimum 0.765831 s, median 0.766223 s, maximum 0.818675 s,
population variance 4.575e-04 s^2, peak RSS 157312 KiB, and interposer
3856972/55/3856917/120198960. `current/COMPILER_BENCHMARK.md` records the
parent-versus-child delta and every matched relative delta stays within the
pre-stated 10% margin. The child self-compile CLIF equals `current/frozen.clif`
byte-for-byte (1278610 bytes, sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`), and each
of the six scaling fixtures emits byte-identical CLIF across two compiles. No
timing value in this section is a pass/fail rule, and the frozen
`benchmarks/compiler/RESULTS.md` and `benchmarks/workloads/RESULTS.md` stay
unchanged.

## Extended dir_walk baseline

Command: `python3 -B /tmp/talma_k7_ext_dirwalk.py`. Conditions: extended
`dir_walk` protocol in `docs/PERFORMANCE_MILESTONE.md`; 16384 generated files;
N=21 with one warm-up; quiet host check; 32 GB vmem and 60 s per process; output
equality with `cmp` exit 0 before timing; ratios from medians. The run printed
`RC=0` and the output line `16384 40 802777` with `cmp` exit 0 across Talma,
C-O0, C-O2, and Rust.

Tree generation: under a temporary root outside the repository, create
`a{i % 3}/b{(i // 3) % 4}/c{(i // 12) % 2}/f{i:05d}.bin` for `i` in
`0..16383`, with size `1 + ((i * 37 + 11) % 97)` bytes and byte `j` equal to
`((j * 37) + 11) & 255`. The tree was generated once outside timing.

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS (KiB) |
|---|---:|---:|---:|---:|---:|
| Talma | 0.016529 | 0.020448 | 0.023861 | 4.787e-06 | 12296 |
| C-O0 | 0.009370 | 0.011302 | 0.016589 | 5.329e-06 | 12304 |
| C-O2 | 0.009673 | 0.010797 | 0.015930 | 4.252e-06 | 12308 |
| Rust | 0.011040 | 0.012367 | 0.018286 | 6.808e-06 | 12308 |

Empty-process floor under the same N=21 instrument: min 0.000594 s, median
0.000775 s, max 0.001074 s, variance 7.590e-09 s^2. Ratios: T/C-O0 1.81x,
T/C-O2 1.89x, T/Rust 1.65x. Floor separation: Talma median divided by the
N=21 floor median is 26.37x and divided by the floor min is 34.42x.

## talma_k9 post-change compiler baseline

This section records the post-change `talma_k9` compiler self-compile values
under the same protocol and host/session, while the pre-change `talma_k7`
baseline and the `talma_k8` post-change baseline above stay preserved as
history. Target outcomes and the `T-C3`/`T-C4` process-lifetime tradeoff are
recorded in `docs/PERFORMANCE_PROGRESS.md`.

Command:
`bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k8/frozen.clif --out current/COMPILER_BENCHMARK.md`.
Conditions: compiler self-compile protocol in `docs/PERFORMANCE_MILESTONE.md`;
parent seed `tiers/talma_k8/frozen.clif` (1278610 bytes, sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`); child
seed `current/frozen.clif` (1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`); N=9 with
one warm-up; quiet host check; 4 GB vmem and 60 s per compile; empty-process
floor 0.001781 s (best of 9); emitted CLIF equality with `cmp` exit 0 before
timing.

Changed compiler source allowlist: `current/lib/cmp/base.talma` sha256
`d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6`,
`current/lib/cmp/borrow.talma` sha256
`afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79`,
`current/lib/cmp/reuse.talma` sha256
`daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711`, and
`current/lib/cmp/types.talma` sha256
`26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb`.
`current/src/compiler.talma` keeps sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`.

| metric | parent compiler | child compiler |
|---|---:|---:|
| self-compile min (s) | 0.615028 (separate parent run) | 0.214512 |
| self-compile median (s) | 0.615349 | 0.214759 |
| self-compile max (s) | 0.615267 (separate parent run) | 0.214906 |
| self-compile population variance (s^2) | 7.216e-09 (separate parent run) | 1.127e-08 |
| self-compile peak RSS (KiB) | 110716 | 110696 |
| interposer malloc count | 2320927 | 2320927 |
| interposer free count | 55 | 55 |
| interposer live count | 2320872 | 2320872 |
| interposer requested bytes | 83488752 | 83488752 |
| single M=250 median (s) | 0.016097 | 0.008018 |
| single M=500 median (s) | 0.032186 | 0.016108 |
| single M=1000 median (s) | 0.114527 | 0.064460 |
| modules K=10 per=25 median (s) | 0.016218 | 0.008065 |
| modules K=20 per=25 median (s) | 0.032292 | 0.016128 |
| modules K=40 per=25 median (s) | 0.114572 | 0.032342 |

The separate parent full-statistics run `/tmp/k9_parent_selfcompile.py`
(sha256 `e44d65dddcf23e642ad0566665108ee2195897fcdd00db848ddf08d46e2b06f5`)
recorded parent minimum 0.615028 s, median 0.615107 s, maximum 0.615267 s,
population variance 7.216e-09 s^2, peak RSS 110460 KiB, and interposer
2320927/55/2320872/83488752. `current/COMPILER_BENCHMARK.md` records the
parent-versus-child delta and every matched relative delta stays within the
pre-stated 10% margin. The child self-compile CLIF equals `current/frozen.clif`
byte-for-byte (1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`), and each
of the six scaling fixtures emits byte-identical CLIF across two compiles. No
timing value in this section is a pass/fail rule, and the frozen
`benchmarks/compiler/RESULTS.md` and `benchmarks/workloads/RESULTS.md` stay
unchanged.

## talma_k10 dir_walk baseline

`(measured)` Baseline commit `459a619c32fdbaac05dbba304fa39a6b7ac9065e` is
`talma_k9` with 48 files and seed 1281727 bytes sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`. The
`talma_k10` increment rotates `talma_k9` to retained `tiers/talma_k9/` (48
files, copy identity 48/48, 48 pinned hashes; 64 previous retained tiers) and
keeps 49 files in `current/` with compiler source and seed byte-identical
(20/20, seed delta 0). The three changed live stdlib modules baseline hashes were
`dir.talma` `0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553`,
`path.talma` `8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667`,
and `stat.talma` `8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392`;
after optimization the three modules are
`stdlib/lib/std/dir.talma` sha256
`c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0`,
`stdlib/lib/std/path.talma` sha256
`2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e`, and
`stdlib/lib/std/stat.talma` sha256
`aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd`; the
probe is `current/test/k10_dir_walk_probe.talma`. Commands:
`bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload
dir_walk --out /tmp/k10_before_dirwalk.md`, `python3 -B
current/test/dir_walk_extended.py --seed current/frozen.clif --out
/tmp/k10_before_extdirwalk.md`, and the same `after` commands on the same
quiet `hakim-linux` host/session with 32 GB vmem and 60 s per run, 4 GB vmem
compile cap, one warm-up, and `cmp` exit 0 output equality before timing.

`(measured)` N=9 `dir_walk` before and after:

| size | phase | Talma min (s) | Talma median (s) | Talma var (s^2) | C-O0 median (s) | C-O2 median (s) | Rust median (s) | T/C-O2 | T/Rust | output |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1024 | before | 0.003847 | 0.003875 | 3.323e-09 | 0.001809 | 0.001807 | 0.001833 | 2.14x | 2.11x | `1024 40 50200` |
| 1024 | after | 0.001814 | 0.001889 | 4.261e-07 | 0.001821 | 0.001812 | 0.001822 | 1.04x | 1.04x | `1024 40 50200` |
| 4096 | before | 0.007827 | 0.007969 | 7.190e-09 | 0.003873 | 0.003883 | 0.003867 | 2.05x | 2.06x | `4096 40 200677` |
| 4096 | after | 0.003825 | 0.003874 | 1.588e-06 | 0.003872 | 0.003870 | 0.003882 | 1.00x | 1.00x | `4096 40 200677` |
| 16384 | before | 0.032145 | 0.032215 | 2.414e-09 | 0.016092 | 0.016098 | 0.016100 | 2.00x | 2.00x | `16384 40 802777` |
| 16384 | after | 0.015945 | 0.016018 | 4.646e-09 | 0.016098 | 0.016028 | 0.016090 | 1.00x | 1.00x | `16384 40 802777` |

Largest-size peak RSS: 16304 KiB (Talma before) and 16456 KiB (Talma after);
before peers were 16504 KiB each and after peers were 16456 KiB each.
Empty-process floor: 0.001811 s before and 0.001783 s after (best of 9). The
recorded k7 largest-size baseline was Talma median 0.031886 s, C-O2 0.015789 s,
Rust 0.015891 s, ratios 2.02x/2.01x; same-session before is Talma 0.032215 s
(2.00x/2.00x) and after is Talma 0.016018 s (1.00x/1.00x).

`(measured)` Extended N=21 `dir_walk` at 16384 files before and after:
Talma before min/median/max/variance 0.016202 s / 0.032218 s / 0.032354 s /
2.209e-05 s^2, after 0.016097 s / 0.016682 s / 0.032679 s / 6.314e-05 s^2;
C-O0 before median 0.016084 s, after 0.016363 s; C-O2 before 0.016052 s, after
0.015843 s; Rust before 0.016086 s, after 0.015900 s; ratios before T/C-O0
2.00x, T/C-O2 2.01x, T/Rust 2.00x, after T/C-O0 1.02x, T/C-O2 1.05x, T/Rust
1.05x; floor before min/median/max/variance 0.001681 s / 0.001805 s /
0.001991 s / 4.457e-09 s^2, after 0.001807 s / 0.001851 s / 0.001990 s /
1.965e-09 s^2; floor separation before 17.85x median and 19.17x min, after
9.01x median and 9.23x min; peak RSS before Talma 15736 KiB, after 15540 KiB;
output `16384 40 802777` with `cmp` exit 0 before timing on both runs. The
recorded k7 extended baseline was Talma median 0.020448 s, C-O0 0.011302 s,
C-O2 0.010797 s, Rust 0.012367 s, floor separation 26.37x median.

Target outcomes recorded in `docs/PERFORMANCE_PROGRESS.md`: `T-W2` met,
`T-D1` met, `T-D2` met, `T-D3` not met (0.016682 s is 9.01x floor median,
below 10x; remaining gap 0.001828 s to 0.018510 s; owner later
workload/instrument tier; trigger floor-separation re-evaluation or
larger-size protocol; falsifier measured N=21 median below 10x floor). No
timing value is a CI pass/fail rule and no CI job gains a timing assertion; no
improvement claim is made beyond these measured conditions. Gate arms `K10a`,
`K10b`, `K10c`, and `K10d` cover rotation, structural direct-load/store checks,
probe/fault evidence, and policy checks; no CI timing assertion is added.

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
- The extended `dir_walk` measurement uses a scratch script outside the
  repository and does not alter the committed workload runner.
- `perf stat` is whole-process and was not used for the baseline timing claim;
  measurements are single-host, single-session, best-of-N.
- CLIF equality checks determinism and self-reproduction only, not runtime
  correctness.

## Non-claims

- No performance improvement is claimed in `talma_k7`; this record measures
  current conditions only.
- No target in `docs/PERFORMANCE_MILESTONE.md` is claimed met in this record.
- No timing value in this record, the proposal, or `benchmarks/workloads/` and
  `benchmarks/compiler/` is a CI pass/fail rule, and no CI job gains a timing
  assertion.
- No new primitive, tool, library, compiler feature, or downstream application
  is added.
- No phase-2 tool claim is made; `bdu`, `bfd`, `bjq`, and `bgrep` remain
  separate repositories behind the milestone.
- `F079` was tracked open at that freeze and resolved in `talma_k16`; the seven `talma_k6` rows stay resolved; the findings
  register stays at `rows=79` and `closure=3` with no row changed.

## talma_k17 instruction cost record

`(measured)` The `talma_k17` tier with gate arms `K17a`, `K17b`, `K17c`, and `K17d` is the record-only fixed-input compiler instruction cost instrument using single-event `perf stat -e instructions:u` (`current/test/perf_instructions.py`, record `current/INSTRUCTION_COST.md`, checker `current/test/instruction_cost_policy.py` emitting `INSTRUCTION COST POLICY OK`). It rotates `talma_k16` into retained `tiers/talma_k16/` (56 files, copy identity 56/56, 56 pinned sha256 rows; 70 previous retained tiers in the current map), keeps 59 files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`, and `current/frozen.clif` byte-identical to `tiers/talma_k16/`, and adds `current/INSTRUCTION_COST.md`, `current/test/perf_instructions.py`, and `current/test/instruction_cost_policy.py`. `current/frozen.clif` stays 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`; parent `tiers/talma_k14/frozen.clif` stays 1338739 bytes sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; fixed point stays `clif_B == clif_C == current/frozen.clif` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_A != clif_B`. The first `talma_k16` transition measurement on `current/src/compiler.talma` with `-I current/lib` uses parent `tiers/talma_k14/frozen.clif`, child `current/frozen.clif`, `LC_ALL=C`, single event `instructions:u`, one warm-up per compiler, 3 measured runs per side, interleaved old,new,control_a,control_b, CPU pin `cpu 0 (taskset -c 0)`, and host `hakim-linux` kernel `7.3.8-378.current` with perf version `7.3.9` and `perf_event_paranoid=2`: old median `3646226141` instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), per-side spread old `0.000000%` and new `0.000001%`, same-binary control spread `0.000001%`, emitted CLIF old `1350425` bytes and new `1351823` bytes with `clif_A != clif_B` so the delta is not emission-neutral, beside the k16 wall delta `0.193249` s to `0.177639` s (`-8.08%`). Reading rule and instrument limits are in `current/INSTRUCTION_COST.md`; the record-only instrument is not a gate, asserts no timing threshold, and adds no CI timing assertion. `F079` stays resolved with `closure:3`, `rows=79` and `closure=3` are retained, the `F049`/`F070` process-lifetime tradeoff is unchanged, and `LICENSE POLICY OK` remains enforced. Falsifier: a failed perf probe, a missing `instructions:u` parse, a nondeterministic repeat CLIF, a per-run CLIF difference, a CLIF mismatch hidden behind a claimed emission-neutral delta, a wall-as-cost substitution, or a claimed threshold that CI enforces.

## talma_k18 buffer release baseline

`(measured)` The `talma_k18` tier is the measurement and proposal tier for the
`F049`/`F070` process-lifetime compiler-buffer tradeoff. It rotates `talma_k17`
into retained `tiers/talma_k17/` (59 files, copy identity 59/59, 59 pinned
sha256 rows; 71 previous retained tiers in the current map), keeps 62 files in
`current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`,
and `current/frozen.clif` byte-identical to `tiers/talma_k17/` (copy identity
20/20, `clif_A != clif_B` unchanged), and adds `current/BUFFER_RELEASE_PROPOSAL.md`,
`current/test/heap_attribution.py`, and `current/test/buffer_release_policy.py`
(emitting `BUFFER RELEASE POLICY OK`); gate arms `K18a`, `K18b`, `K18c`, and
`K18d` cover the increment.
Seed `current/frozen.clif` is 1351823 bytes sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`; parent
`tiers/talma_k14/frozen.clif` is 1338739 bytes sha256
`032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; `clif_A`
is 1350425 bytes sha256
`e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e`; source
`current/src/compiler.talma` sha256 is
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`.

Conditions: host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9
9950X3D 16-Core Processor, 32 cores, Solus 4.9 Serenity, Python 3.14.11,
`cc`/`gcc` `(Solus) 15.2.1 20260604`; caps 4 GB vmem and 60 s per compile
process and 32 GB vmem and 60 s per run process with `ulimit -c 0`; fixed
33-character scratch root so the compiler argument lengths are lib 45 and
source 60; single-host single-session. Exact command:
`python3 -B current/test/heap_attribution.py --root "$PWD"`.

`(measured)` Exit-heap baseline: `malloc=2468649 free=56 live=2468593
requested_bytes=88864584 freed_requested_bytes=2240 live_requested_bytes=88862344`.
The complete exact requested-size-class partition has 72 classes summing to
2468593 live blocks and 88862344 live bytes; the complete caller-symbol
attribution has 169 rows including the explicit `<unknown>` bucket with 0
blocks and 0 bytes and sums to 2468593 blocks and 88862344 bytes. Top 30 caller
symbols cover 2246898 live blocks (91.02%) and 73323424 live bytes (82.51%);
top size classes are 32 bytes (723783 blocks), 40 bytes (703789 blocks), and
16 bytes (562058 blocks). `current/BUFFER_RELEASE_PROPOSAL.md` records the
structural family mapping, ownership constraints under
`arcs/prereqs/OWNERSHIP-MODEL.md` §3 rule 10, at least four release candidates in the release candidate ladder, instrument limits, falsifier, and
the explicit human decision request.

`(derived)` T-C3 requires live at or below 1000 with malloc greater than free,
so a release must free at least 2467593 live blocks and leave 1..1000 live
blocks (total free count at least 2467649). T-C4 free count at or above 3600000
cannot hold because `free` count cannot exceed `malloc` count and 3600000
exceeds measured malloc 2468649. Neither T-C3 nor T-C4 is marked met; the
target table and goal text stay unchanged. Instrument limits: libc
`malloc`/`free` and requested bytes only; return-address caller resolution by
ELFsymbol can merge inlined or tail-called sites and has no call stack or DWARF;
unknown or external sites go to `<unknown>`; peak RSS includes loader/runtime
with no phase attribution; Valgrind on the compiler binary uses
`--leak-check=no` with host-skip pin `21 errors from 5 contexts` on the k14
probe when host skip occurs and 30729 errors from 52 contexts on self-compile
pre-existing invalid reads; compiled probe is Valgrind clean; heaptrack is
absent; no Valgrind in the attribution helper. Falsifier: sound run with free
count exceeding malloc count, malloc at or above 3600000, partition mismatch,
nondeterministic report, release candidate use-after-free/double-free, or
fixed-point mismatch. No timing threshold is asserted and no CI timing
assertion is added.

## talma_k19 multi-compile steady-state baseline

`(measured)` The `talma_k19` tier records the revised long-lived compiler ownership target before any release implementation and adds the multi-compile in-process steady-state measurement. It rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, leaves `current/src/compiler.talma`, all 19 `current/lib/cmp/*.talma` modules, and `current/frozen.clif` byte-identical to `tiers/talma_k18/` (copy identity 20/20, seed delta 0; `clif_A != clif_B` unchanged), and adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py`, and `current/MULTI_COMPILE_BASELINE.md`. The revision baseline commit is `791eacca6a482a0f22971a2c8311e1f7ab39025a`; `T-C4` is dropped from the active target table and its not-met history stays recorded; no target is marked met.

Conditions: host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Python 3.14.11, `cc` `(Solus) 15.2.1 20260604`; fixed input `current/test/k14_select_probe.talma` sha256 `c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`; one warm-up cycle 0 excluded from the measured series, N=6 measured cycles 1 through 6, 4 GB compile vmem and 60 s compile cap, 32 GB run vmem and 60 s run cap, `LC_ALL=C`, fixed-length scratch root, single host and session, two independent driver runs for series determinism and peak RSS spread. Exact command: `python3 -B current/test/multi_compile.py --root "$PWD" --out /tmp/talma_k19_multi_compile.txt`.

`(measured)` Baseline series on the current non-releasing compiler: cycle 0 `malloc=27169 free=0 live=27169 requested_bytes=987664 live_requested_bytes=987664 peak_requested_bytes=987664 peak_rss_kib=35636`; cycle 1 `malloc=54338 free=0 live=54338 live_delta=27169 requested_bytes=1975328 live_requested_bytes=1975328 live_bytes_delta=987664 peak_requested_bytes=1975328 peak_rss_kib=36660`; cycle 2 `malloc=81507 free=0 live=81507 live_delta=54338 requested_bytes=2962992 live_requested_bytes=2962992 live_bytes_delta=1975328 peak_requested_bytes=2962992 peak_rss_kib=37940`; cycle 3 `malloc=108676 free=0 live=108676 live_delta=81507 requested_bytes=3950656 live_requested_bytes=3950656 live_bytes_delta=2962992 peak_requested_bytes=3950656 peak_rss_kib=38964`; cycle 4 `malloc=135845 free=0 live=135845 live_delta=108676 requested_bytes=4938320 live_requested_bytes=4938320 live_bytes_delta=3950656 peak_requested_bytes=4938320 peak_rss_kib=40244`; cycle 5 `malloc=163014 free=0 live=163014 live_delta=135845 requested_bytes=5925984 live_requested_bytes=5925984 live_bytes_delta=4938320 peak_requested_bytes=5925984 peak_rss_kib=41524`; cycle 6 `malloc=190183 free=0 live=190183 live_delta=163014 requested_bytes=6913648 live_requested_bytes=6913648 live_bytes_delta=5925984 peak_requested_bytes=6913648 peak_rss_kib=42804`. Every measured cycle performed positive allocation (`malloc_delta=27169`, `requested_delta=987664`), `free <= malloc`, `live == malloc - free`, `requested_bytes == freed_requested_bytes + live_requested_bytes`, invalid-free and double-free counts were zero, all seven cycle outputs matched the production compiler output and cycle 1 byte-for-byte with sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` and 16491 bytes, two independent runs were series-identical, and same-binary control peak RSS spread was 248 KiB (`run1_peak_rss_kib=42804`, `run2_peak_rss_kib=43052`, `control_peak_requested_spread_bytes=0`). Valgrind `--leak-check=no` on the bounded two-cycle run reported `VALGRIND status=ran tool=valgrind-3.28.1 args=--leak-check=no max_cycle=2 invalid_access=reported errors=63 contexts=5 leak_check=no leak_cleanliness=not_asserted` (`63 errors from 5 contexts`, pre-existing compiler field-read invalid reads). The report records `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread,valgrind_invalid_access_reported`, persistent compiler state enumeration of `mlDiagState` (16 bytes), read-only module `(bytes ...)` data, and driver scalar locals, and instrument limits that the interposer sees libc `malloc`/`free` only, cannot see non-libc storage or overreads, peak RSS includes the interposer table, and Valgrind `--leak-check=no` cannot assert leak cleanliness. Falsifier: measured live-block or live-requested-byte growth on any post-warm-up cycle, cycle output differing from cycle 1 or from the production compiler output, peak requested-byte growth or peak RSS growth above the recorded same-binary control spread, zero allocation on a measured cycle, free count exceeding malloc count, invalid free/double-free/invalid access reported, missing persistent-state enumeration, or a target marked met without the recorded command and conditions. Replacement `T-C3` is not met on the current non-releasing compiler; no target is marked met.

## talma_k20 candidate 1 growth release baseline

`(measured)` The `talma_k20` tier rotates `talma_k19` into retained `tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; 73 previous retained tiers in the current map), keeps 71 files in `current/`, changes only `current/lib/cmp/base.talma` (sha256 `3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`) among `current/src/compiler.talma` (sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`) and the 18 `current/lib/cmp/*.talma` modules under the base-only source allowlist, and adds `current/OWNERSHIP_RELEASE.md`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, and `current/test/k20_growth_policy.py` emitting `K20 GROWTH POLICY OK`. `current/frozen.clif` is 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; parent retained `tiers/talma_k19/frozen.clif` is 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`. Fixed-point records are distinct: immediate-parent holds `clif_A == clif_B == clif_C == current/frozen.clif`; inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1350580 bytes sha256 `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92` and `clif_B == clif_C == current/frozen.clif`.

`(measured)` Raw-alias audit counts in `current/OWNERSHIP_RELEASE.md`: 24 `bufData`, 19 `listData`, and 19 `bufPushBytes` sites, with 0 live-alias and 0 source-alias sites. Growth fixture `current/test/k20_growth_ownership.talma` covers empty, single-element, repeated growth, content preservation, and post-growth handle reads; parent k19 yields malloc=26 free=0 live=26, child k20 yields malloc=26 free=12 live=14, and the fault compiler with the two free calls removed fails. Valgrind on the fixture reports `errors=0 contexts=0` with `--leak-check=no`.

`(measured)` Fixed-input multi-compile on `current/test/k14_select_probe.talma` sha256 `c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`, one warm-up plus N=6 measured cycles, two independent runs, fixed 33-character scratch root, `LC_ALL=C`, libc `malloc`/`free` interposer: before parent k19 cycle 0 `malloc=27169 free=0 live=27169 requested_bytes=987664` and cycle 6 `malloc=190183 free=0 live=190183 live_delta=163014 requested_bytes=6913648 live_requested_bytes=6913648 live_bytes_delta=5925984 peak_requested_bytes=6913648 peak_rss_kib=43308`; after child k20 cycle 0 `malloc=27169 free=62 live=27107 requested_bytes=987664 freed_requested_bytes=43424 live_requested_bytes=944240 peak_requested_bytes=958944 peak_rss_kib=43940` and cycle 6 `malloc=190183 free=434 live=189749 live_delta=162642 requested_bytes=6913648 live_requested_bytes=6609680 live_bytes_delta=5665440 peak_requested_bytes=6624384 peak_rss_kib=51108`. Each compile cycle frees 62 blocks and 43424 requested bytes; output equality holds at production and cycle 1 sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), invalid-free and double-free counts are zero, both series are deterministic, and Valgrind `--leak-check=no` reports `63 errors from 5 contexts` on the compiler with no new invalid access in the changed path. The report records `OUTCOME T-C3=not met` and no target is marked met.

`(measured)` Self-compile exit-heap attribution: before parent k19 `TOTAL malloc=2468649 free=56 live=2468593 requested_bytes=88864584 freed_requested_bytes=2240 live_requested_bytes=88862344` with 72 size classes and 169 caller symbols; after child k20 `TOTAL malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600` with 70 size classes and 169 caller symbols, unknown_blocks=0 unknown_bytes=0. Same-source cross-pair release is 9180 blocks and 3949664 bytes, equal to the block upper bound and below the candidate 1 byte upper bound 7899328; current-source release is 9183 blocks and 3950016 bytes, inside the bound after the stated +3 source growth effect. The 503 fewer net allocations are measured from the source-text cross-pair. `F049` and `F070` remain `carried`; `F079` remains resolved with `closure=3`; `rows=79` and `closure=3` are retained. Instruments are single-host single-session; the libc interposer sees only libc `malloc`/`free` and requested bytes, cannot see non-libc storage or overreads, and `--leak-check=no` cannot assert leak cleanliness.

## talma_k21 output and source-buffer release baseline

The current tier is `talma_k21`, the output and source-buffer release tier. It rotates `talma_k20` into retained `tiers/talma_k20/` (71 files, copy identity 71/71, 71 pinned sha256 rows; 74 previous retained tiers in the repository), keeps 73 files in `current/`, changes exactly `current/src/compiler.talma` (sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), `current/lib/cmp/loader.talma` (sha256 `51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`) among the compiler source (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `src/compiler.talma`), the other 16 modules are byte-identical to `tiers/talma_k20/`), and adds `current/test/k21_release.py` and `current/test/k21_release_policy.py` (emitting `K21 RELEASE POLICY OK`) plus the k21 section of `current/OWNERSHIP_RELEASE.md`. `current/frozen.clif` is 1354548 bytes sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`; the immediate-parent fixed point from `tiers/talma_k20/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1353150 bytes sha256 `af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585` and `clif_B == clif_C == current/frozen.clif`. The output buffer state cell and final backing block are released by `mlFreeOutputBuffer` after the terminal write, the final source buffers and loader source list are released by `mlFreeSourceBuffers`, and `readAllGo` frees each abandoned growth buffer. Child-minus-all-removed self-compile release is 26 blocks and 3735856 bytes, with output 2 blocks and 2097176 bytes and source-side 24 blocks and 1638680 bytes; self-compile interposer totals move from parent k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600` to child k21 `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216 freed_requested_bytes=7688592 live_requested_bytes=81388624`. Fixed-input multi-compile releases 5 blocks and 98416 bytes per cycle, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), Valgrind `63 errors from 5 contexts`, and `OUTCOME T-C3=not met`. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k21 self-compile median 0.185792 s to 0.171022 s (`-7.95%`) and `self-compile free` 55 to 9276 (`+16765.45%`) under the single `self-compile free` exemption. `F049` and `F070` remain `carried` with k21 evidence while preserving historical k1, k18, k19, and k20 text and source keys; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` are retained; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; gate arms `K21a`, `K21b`, `K21c`, and `K21d` cover the increment; no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The `talma_k22` tier is the compiler invalid-read triage and guard-fix tier. It rotates `talma_k21` into retained `tiers/talma_k21/` (73 files, copy identity 73/73, 73 pinned sha256 rows; the map holds 75 retained tiers), keeps 76 files in `current/`, changes 3 changed modules `current/lib/cmp/borrow.talma` (`79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c`), `current/lib/cmp/rc.talma` (`7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d`), and `current/lib/cmp/reuse.talma` (`4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56`) among 19 compiler source files (18 `current/lib/cmp/*.talma` modules including `base.talma`), leaves 15 unchanged `lib/cmp/*.talma` modules and `current/src/compiler.talma`, `current/lib/cmp/base.talma`, and `current/lib/cmp/loader.talma` unchanged from `tiers/talma_k21/`, and adds `current/INVALID_READ_TRIAGE.md`, `current/test/k22_valgrind_triage.py`, and `current/test/k22_valgrind_policy.py` emitting `K22 INVALID READ POLICY OK`; the triage runner emits `K22 VALGRIND TRIAGE OK`. `current/frozen.clif` is 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`; the immediate-parent fixed point from `tiers/talma_k21/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. Before-failing parent k21 reports 30772 errors from 52 contexts on k21 source and 30811 errors from 52 contexts on k22 source, and 63 errors from 5 contexts on the fixed-input driver; child k22 reports `0 errors from 0 contexts` on both self-compile sources and the fixed-input driver, and the seven compiled probes are clean under `--leak-check=full`. The reverted-fix fault compiler reports 30811 errors from 52 contexts with `TVarNl` and `DataTypeNl` invalid reads and is rejected by the clean `0/0` pin. Output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21 text and source keys plus k22 reproducer pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, and no target is marked met.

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
