# Multi-compile steady-state baseline

## Status and target revision

The `talma_k19` target revision records the revised long-lived compiler ownership target before any release implementation. Baseline commit is `791eacca6a482a0f22971a2c8311e1f7ab39025a`; this recording occurs before any release implementation. `T-C4` is dropped as a stale absolute proxy. No historical record is rewritten and no target is marked met. The revision rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, leaves `current/src/compiler.talma`, all 19 `current/lib/cmp/*.talma` modules, and `current/frozen.clif` byte-identical to `tiers/talma_k18/` (copy identity 20/20, seed delta 0), and adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py`, and `current/MULTI_COMPILE_BASELINE.md`.

Exact replacement target wording:

> After one warm-up compile, every subsequent in-process compile of the fixed input returns live blocks and live requested bytes to the post-warm-up baseline with zero per-cycle growth; peak requested bytes return to the post-warm-up value and peak RSS does not grow above the recorded same-binary control spread; every cycle emits byte-identical CLIF; no invalid free, double-free, or invalid access occurs in the multi-compile path; every measured cycle performs positive allocation (malloc count delta > 0 and requested-byte delta > 0); and persistent compiler state is enumerated in `current/MULTI_COMPILE_BASELINE.md` and bounded separately.

`T-C3` is not met on the current non-releasing compiler, and no target is marked met. `T-C4` is removed from the active target table and its recorded not-met history remains in `docs/PERFORMANCE_PROGRESS.md`.

Derivation: after the warm-up, any live block or requested byte not in the enumerated persistent set that remains after a cycle is state carried into the next cycle, so repeated compiles of the same input must return live blocks and live requested bytes to the same baseline. Zero per-cycle growth follows from the definition of steady state and does not depend on input size or allocation count.

## Fixed input and driver pass sequence

Fixed input path `current/test/k14_select_probe.talma`, sha256 `c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`. Seed `current/frozen.clif` is 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`; source `current/src/compiler.talma` sha256 is `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`.

`current/test/multi_compile_driver.talma` is a Talma root compiled by the seed compiler with `-I current/lib`. It imports the compiler modules and performs one warm-up plus N=6 measured in-process compilations of the fixed input. Each cycle calls the same pass sequence as `current/src/compiler.talma`: `mlLoadProgram`, `expandDataDecls (monoForms forms)`, `lowerStringLits`, the `formsUseView`/`formsUseS3`/`formsUseFmt`/`formsUseString` predicates, the `injectRcPrelude`/`injectStrPrelude`/`injectViewPrelude`/`injectUtf8Prelude`/`injectFmtPrelude` sequence, `appendDropWalkers`, `elaborate`, `unrollDefns`, `captureRewriteDefns`, `inlineLeafCalls`, `liftLambdas`, `typeCheck`, `bufNew`, `cwMake`, `emitTargetMarker`, and `emitProgram`. The only omission from the compiler root is its dead self-test `sumAcc` closure computation. The driver does not shell out to the compiler binary per cycle and does not call a stub, so it measures the real compile path in one process.

`current/test/multi_compile_mark.c` is linked with the driver and exports the C function called after each cycle. It takes the cycle number, output buffer pointer, and output length, takes the interposer snapshot first, writes that cycle's CLIF bytes to a scratch file using raw file syscalls, and records the cycle line to a report file. It does not call libc `malloc`. The interposer exports `talma_mc_snapshot`, records invalid free and double free in separate fields, and does not call the real `free` on an unknown or already-freed pointer.

`current/test/multi_compile.py` builds the seed compiler, driver, helper, and interposer in scratch, runs the driver for one warm-up plus N=6 measured cycles twice under the `LD_PRELOAD` libc `malloc`/`free` interposer, compares every cycle's output byte-for-byte with the production compiler output and with cycle 1, and prints the report. Production compiler output is 16491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`; every cycle output matched it and cycle 1.

## Persistent compiler state enumeration

Persistent compiler state is enumerated as:

- `mlDiagState`: 16 bytes in `current/lib/cmp/diag.talma`, cleared by `mlDiagClear` at the start of each `mlLoadProgram` call.
- Read-only module `(bytes ...)` data: constant per process, not allocated per cycle.
- Driver scalar locals: the cycle loop counter and its recursion locals.

A static check of `current/lib/cmp/*.talma` shows that every `addrOf` target used as a store destination is `mlDiagState` (the only such stores are in `current/lib/cmp/diag.talma`); other `addrOf` uses pass read-only `(bytes ...)` data pointers. Any other per-cycle residual allocation is growth, not enumerated state. No numeric bound is used as a per-cycle allowance.

## Conditions and commands

Conditions: fixed input path and sha256, one warm-up cycle excluded from the measured series, N=6 measured cycles recorded as a run count and not a pass/fail threshold, 4 GB compile vmem and 60 s compile cap, 32 GB run vmem and 60 s run cap, `LC_ALL=C`, fixed-length scratch root, single host and session, host metadata recorded, and two independent driver runs for series determinism and peak RSS spread. Host `hakim-linux`, kernel `Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Python 3.14.11, `cc` `(Solus) 15.2.1 20260604`.

Exact commands:

```sh
python3 -B current/test/multi_compile.py --root "$PWD" --out /tmp/talma_k19_multi_compile.txt
python3 -B current/test/multi_compile.py --root "$PWD" --validate-report /tmp/talma_k19_multi_compile.txt
python3 -B current/test/multi_compile_policy.py --root .
```

Instrument: `current/test/multi_compile_driver.talma` compiled from the current compiler modules, linked with `current/test/multi_compile_mark.c`, run by `current/test/multi_compile.py` under an `LD_PRELOAD` libc `malloc`/`free` interposer that snapshots `malloc`, `free`, `live`, `requested_bytes`, and `live_requested_bytes` after each cycle, records peak requested bytes and `ru_maxrss`, compares each cycle's emitted CLIF with the production compiler's output and with cycle 1, detects invalid and double free in the interposer, and runs a bounded two-cycle Valgrind invalid-access check when Valgrind is available with a named skip when it is unavailable. The interposer sees libc `malloc`/`free` only and cannot see non-libc storage or overreads, and Valgrind `--leak-check=no` cannot assert leak cleanliness.

## Measured baseline series

`(measured)` Local run on the baseline non-releasing compiler. Cycle 0 is the warm-up baseline excluded from the measured series; cycles 1 through 6 are measured. Live deltas and live-requested-byte deltas are relative to the post-warm-up baseline cycle 0.

| cycle | malloc | free | live | live_delta | requested_bytes | live_requested_bytes | live_bytes_delta | peak_requested_bytes | peak_rss_kib | invalid_free | double_free |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 27169 | 0 | 27169 | 0 | 987664 | 987664 | 0 | 987664 | 35636 | 0 | 0 |
| 1 | 54338 | 0 | 54338 | 27169 | 1975328 | 1975328 | 987664 | 1975328 | 36660 | 0 | 0 |
| 2 | 81507 | 0 | 81507 | 54338 | 2962992 | 2962992 | 1975328 | 2962992 | 37940 | 0 | 0 |
| 3 | 108676 | 0 | 108676 | 81507 | 3950656 | 3950656 | 2962992 | 3950656 | 38964 | 0 | 0 |
| 4 | 135845 | 0 | 135845 | 108676 | 4938320 | 4938320 | 3950656 | 4938320 | 40244 | 0 | 0 |
| 5 | 163014 | 0 | 163014 | 135845 | 5925984 | 5925984 | 4938320 | 5925984 | 41524 | 0 | 0 |
| 6 | 190183 | 0 | 190183 | 163014 | 6913648 | 6913648 | 5925984 | 6913648 | 42804 | 0 | 0 |

Per-cycle validity: `malloc_delta=27169` and `requested_delta=987664` on every measured cycle, `free <= malloc`, `live == malloc - free`, `requested_bytes == freed_requested_bytes + live_requested_bytes`, and zero invalid-free and double-free counts. Output equality: all 7 cycles match the production compiler and cycle 1 byte-for-byte with sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes). Series spread over measured cycles 1 through 6: live_delta min 27169 max 163014 population variance 2152950802.916667; live_bytes_delta min 987664 max 5925984 population variance 2845150515946.666504; peak_requested min 1975328 max 6913648; peak_rss min 36660 max 42804. Two independent driver runs are series-identical (`series_identical=yes`); run 1 peak RSS 42804 KiB, run 2 peak RSS 43052 KiB, same-binary control peak RSS spread 248 KiB; control peak-requested-byte spread 0 bytes.

Valgrind status: `VALGRIND status=ran tool=valgrind-3.28.1 args=--leak-check=no max_cycle=2 invalid_access=reported errors=63 contexts=5 leak_check=no leak_cleanliness=not_asserted` (`63 errors from 5 contexts`). The invalid reads are pre-existing compiler field-read paths, not multi-compile residuals; `--leak-check=no` cannot assert leak cleanliness. When Valgrind is unavailable the tool records `VALGRIND status=skip name=valgrind-invalid-access-check reason=valgrind_not_installed`.

Outcome: `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread,valgrind_invalid_access_reported`.

## Instrument limits

- The libc `malloc`/`free` interposer sees only libc `malloc` and `free` calls and requested bytes; it does not intercept `calloc`, `realloc`, `mmap`, or other allocation paths, cannot see non-libc storage or overreads, and does not measure phase time.
- Peak requested bytes is the maximum live requested-byte total observed by the interposer up to the cycle snapshot; peak RSS is `ru_maxrss` and includes the loader, runtime, and the interposer tracking table.
- Valgrind uses `--leak-check=no` and cannot assert leak cleanliness; it covers a bounded two-cycle run and reports pre-existing compiler invalid reads.
- Measurements are single-host single-session with `LC_ALL=C`, fixed-length scratch root, and the fixed input above; a different input or path length yields different allocation counts.

## Falsifier

Measured live-block or live-requested-byte growth on any post-warm-up cycle, cycle output differing from cycle 1 or from the production compiler output, peak requested-byte growth or peak RSS growth above the recorded same-binary control spread, zero allocation on a measured cycle, free count exceeding malloc count, invalid free/double-free/invalid access reported, missing persistent-state enumeration, or a target marked met without the recorded command and conditions.

## talma_k20 candidate 1 growth release baseline

`(measured)` The `talma_k20` tier rotates `talma_k19` into retained `tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; 73 previous retained tiers in the current map), keeps 71 files in `current/`, changes only `current/lib/cmp/base.talma` (sha256 `3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`) among `current/src/compiler.talma` and the 18 `current/lib/cmp/*.talma` modules under the base-only source allowlist, and adds `current/OWNERSHIP_RELEASE.md`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, and `current/test/k20_growth_policy.py` emitting `K20 GROWTH POLICY OK`. `current/frozen.clif` is 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; immediate-parent fixed point holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1350580 bytes sha256 `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92`.

`(measured)` Before parent `tiers/talma_k19/frozen.clif` with `tiers/talma_k19/lib` on fixed input `current/test/k14_select_probe.talma` sha256 `c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`: cycle 0 `malloc=27169 free=0 live=27169 requested_bytes=987664 live_requested_bytes=987664 peak_requested_bytes=987664 peak_rss_kib=35628`; cycle 6 `malloc=190183 free=0 live=190183 live_delta=163014 requested_bytes=6913648 live_requested_bytes=6913648 live_bytes_delta=5925984 peak_requested_bytes=6913648 peak_rss_kib=43308`; output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes); Valgrind `63 errors from 5 contexts`. After child `current/frozen.clif` with `current/lib`: cycle 0 `malloc=27169 free=62 live=27107 requested_bytes=987664 freed_requested_bytes=43424 live_requested_bytes=944240 peak_requested_bytes=958944 peak_rss_kib=43940`; cycle 6 `malloc=190183 free=434 live=189749 live_delta=162642 requested_bytes=6913648 live_requested_bytes=6609680 live_bytes_delta=5665440 peak_requested_bytes=6624384 peak_rss_kib=51108`; every compile cycle frees 62 blocks and 43424 requested bytes; output equality holds with zero invalid/double free, both runs series-identical, and Valgrind `--leak-check=no` still reports `63 errors from 5 contexts` pre-existing compiler invalid reads with no new invalid access in the changed path. Self-compile interposer moves from `malloc=2468649 free=56 live=2468593 requested_bytes=88864584` to `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600`; same-source release is 9180 blocks and 3949664 bytes, current-source release is 9183 blocks and 3950016 bytes inside the candidate 1 bound. The series prints `OUTCOME T-C3=not met`; no target is marked met. Commands: `python3 -B current/test/multi_compile.py --root "$PWD" --seed tiers/talma_k19/frozen.clif --lib tiers/talma_k19/lib --out /tmp/k20_mc_before.txt`, `python3 -B current/test/multi_compile.py --root "$PWD" --out /tmp/k20_mc_after.txt`, and `python3 -B current/test/heap_attribution.py --root "$PWD" --seed tiers/talma_k19/frozen.clif --lib tiers/talma_k19/lib --source tiers/talma_k19/src/compiler.talma --out /tmp/k20_heap_before.txt`, `python3 -B current/test/heap_attribution.py --root "$PWD" --out /tmp/k20_heap_after.txt`.

## talma_k21 output and source-buffer release baseline

The current tier is `talma_k21`, the output and source-buffer release tier. It rotates `talma_k20` into retained `tiers/talma_k20/` (71 files, copy identity 71/71, 71 pinned sha256 rows; 74 previous retained tiers in the repository), keeps 73 files in `current/`, changes exactly `current/src/compiler.talma` (sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), `current/lib/cmp/loader.talma` (sha256 `51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`) among the compiler source (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `src/compiler.talma`), the other 16 modules are byte-identical to `tiers/talma_k20/`), and adds `current/test/k21_release.py` and `current/test/k21_release_policy.py` (emitting `K21 RELEASE POLICY OK`) plus the k21 section of `current/OWNERSHIP_RELEASE.md`. `current/frozen.clif` is 1354548 bytes sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`; the immediate-parent fixed point from `tiers/talma_k20/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1353150 bytes sha256 `af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585` and `clif_B == clif_C == current/frozen.clif`. The output buffer state cell and final backing block are released by `mlFreeOutputBuffer` after the terminal write, the final source buffers and loader source list are released by `mlFreeSourceBuffers`, and `readAllGo` frees each abandoned growth buffer. Child-minus-all-removed self-compile release is 26 blocks and 3735856 bytes, with output 2 blocks and 2097176 bytes and source-side 24 blocks and 1638680 bytes; self-compile interposer totals move from parent k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600` to child k21 `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216 freed_requested_bytes=7688592 live_requested_bytes=81388624`. Fixed-input multi-compile releases 5 blocks and 98416 bytes per cycle, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), Valgrind `63 errors from 5 contexts`, and `OUTCOME T-C3=not met`. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k21 self-compile median 0.185792 s to 0.171022 s (`-7.95%`) and `self-compile free` 55 to 9276 (`+16765.45%`) under the single `self-compile free` exemption. `F049` and `F070` remain `carried` with k21 evidence while preserving historical k1, k18, k19, and k20 text and source keys; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` are retained; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; gate arms `K21a`, `K21b`, `K21c`, and `K21d` cover the increment; no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

`(measured)` On fixed input `current/test/k14_select_probe.talma` the child k21
cycle 0 is `malloc=27171 free=62 live=27109 requested_bytes=987768
freed_requested_bytes=43424 live_requested_bytes=944344`, cycle 1 is
`malloc=54342 free=129 live=54213`, and cycle 6 is `malloc=190197 free=464
live=189733`; the marker snapshot precedes the release, so measured cycles 1
through 6 each carry 5 blocks and 98416 freed bytes of release relative to
parent k20. Valgrind `--leak-check=no` remains `63 errors from 5 contexts` and
the series prints `OUTCOME T-C3=not met`.

## talma_k22 invalid-read guard-fix multi-compile baseline

The triage record is `current/INVALID_READ_TRIAGE.md`; the triage runner `current/test/k22_valgrind_triage.py` emits `K22 VALGRIND TRIAGE OK` and the policy checker `current/test/k22_valgrind_policy.py` emits `K22 INVALID READ POLICY OK`. The triage runner records parent k21 `30772 errors from 52 contexts` on k21 source and `30811 errors from 52 contexts` on k22 source, and child k22 `0 errors from 0 contexts` on both self-compile sources and the fixed-input driver. The `talma_k22` tier changes 3 changed modules `current/lib/cmp/borrow.talma`, `current/lib/cmp/rc.talma`, and `current/lib/cmp/reuse.talma` among 19 compiler source files (18 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma`), leaves 15 unchanged `lib/cmp/*.talma` modules and `current/src/compiler.talma` identical to `tiers/talma_k21/`, rotates `talma_k21` into retained `tiers/talma_k21/` (73 files, copy identity 73/73, 73 pinned sha256 rows; the map holds 75 retained tiers), and keeps 76 files in `current/`. `current/frozen.clif` is 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`; immediate-parent fixed point holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334`.

`(measured)` Fixed-input parent k21 (`tiers/talma_k21/frozen.clif`, `tiers/talma_k21/lib`, `tiers/talma_k21/test/multi_compile_driver.talma`) and child k22 (`current/frozen.clif`, `current/lib`, `current/test/multi_compile_driver.talma`) both produce cycle 0 `malloc=27171 free=62 live=27109 requested_bytes=987768 freed_requested_bytes=43424 live_requested_bytes=944344` and cycle 6 `malloc=190197 free=464 live=189733 live_delta=162624 requested_bytes=6914376 freed_requested_bytes=894464 live_requested_bytes=6019912 live_bytes_delta=5075568`; each measured cycle has `malloc_delta=27171` and `requested_delta=987768`, with 67 freed blocks and 141840 freed requested bytes per cycle in both series. Output equality holds for every cycle at 16491 bytes sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`; both runs are deterministic with zero invalid and double free. Valgrind `--leak-check=no` reports parent k21 `63 errors from 5 contexts` and child k22 `0 errors from 0 contexts`; child outcome is `OUTCOME T-C3=not met reason=live_block_growth,live_requested_byte_growth,peak_requested_growth,peak_rss_growth_above_control_spread`, with the previous invalid-access reason removed and no target marked met.

`(measured)` Self-compile heap attribution parent k21 totals are `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216 freed_requested_bytes=7688592 live_requested_bytes=81388624`; child k22 totals are `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384`, with partition `size_classes=69 size_class_blocks=2469148 size_class_bytes=81516384 caller_symbols=168 caller_blocks=2469148 caller_bytes=81516384 unknown_blocks=0 unknown_bytes=0`. Reproduction commands: `python3 -B current/test/multi_compile.py --root "$PWD" --seed tiers/talma_k21/frozen.clif --lib tiers/talma_k21/lib --out "$SCRATCH/k22_mc_parent.txt"`, `python3 -B current/test/multi_compile.py --root "$PWD" --out "$SCRATCH/k22_mc_child.txt"`, `python3 -B current/test/k22_valgrind_triage.py --root "$PWD" --out "$SCRATCH/k22_triage.txt"`, and `python3 -B current/test/heap_attribution.py --root "$PWD" --out "$SCRATCH/k22_heap_child.txt"`. `F049` and `F070` remain `carried`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` remain; no target is marked met.

## talma_k23 live-heap classification baseline

The `talma_k23` tier is the live-heap classification and root-drop readiness tier with no compiler source, seed, multi-compile, or measurement change. It rotates `talma_k22` into retained `tiers/talma_k22/` (76 files, copy identity 76/76, 76 pinned sha256 rows; the repository holds 76 retained tiers), keeps 78 files in `current/`, leaves 0 changed compiler-source files versus `tiers/talma_k22/` (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`), unchanged seed `current/frozen.clif` 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`), and adds `current/LIVE_HEAP_CLASSIFICATION.md` and `current/test/k23_heap_classification.py` emitting `K23 HEAP CLASSIFICATION OK`. Fresh heap attribution records `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384` with 69 size classes, 168 caller symbols, `unknown_blocks=0 unknown_bytes=0`, `t_c3_required_frees=2468148`, and `t_c4_infeasible=ok`; the record classifies 377239 ADT blocks / 14857960 ADT bytes and 2091909 non-constructor blocks / 66658424 non-constructor bytes across 12 families. The multi-compile conditions, persistent-state enumeration, fixed-input baseline, instrument limits, and falsifier above stay unchanged; `OUTCOME T-C3=not met` remains, no target is marked met, `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, and `rows=79` and `closure=3` remain.

## talma_k24 vt_tables release multi-compile baseline

The `talma_k24` tier rotates `talma_k23` into retained `tiers/talma_k23/` (78
files, copy identity 78/78, 78 pinned sha256 rows; 77 retained tiers), keeps 80
files in `current/`, changes exactly 2 compiler-source files
(`current/lib/cmp/types.talma` sha256
`1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16` and
`current/src/compiler.talma` sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) among 19
compiler source files (18 `current/lib/cmp/*.talma` modules, 17 others plus
`base.talma`), and adds `current/test/k24_release.py` emitting `K24 RELEASE OK`
and `current/test/k24_release_policy.py` emitting `K24 RELEASE POLICY OK`.
`current/frozen.clif` is 1358090 bytes sha256
`7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`;
immediate-parent fixed point from `tiers/talma_k23/frozen.clif` holds
`clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass
from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A`
1356692 bytes sha256
`a817571dc7029dbf1020e0d3d21680c7f650cb6a0243a8cba1b56162ff91b7ee`.

`(measured)` Fresh fixed-input multi-compile parent k23
(`tiers/talma_k23/frozen.clif`, `tiers/talma_k23/lib`,
`tiers/talma_k23/test/multi_compile_driver.talma`) and child k24
(`current/frozen.clif`, `current/lib`, `current/test/multi_compile_driver.talma`)
were run with one warm-up, N=6 measured cycles, two independent runs, fixed
input `current/test/k14_select_probe.talma` (3973 bytes sha256
`c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`, 0 data
declarations). Both series record cycle 0 `malloc=27171 free=62 live=27109
requested_bytes=987768 freed_requested_bytes=43424 live_requested_bytes=944344`
and cycle 6 `malloc=190197 free=464 live=189733 live_delta=162624
requested_bytes=6914376 freed_requested_bytes=894464 live_requested_bytes=6019912
live_bytes_delta=5075568`; every measured cycle has `malloc_delta=27171`,
`requested_delta=987768`, positive allocation, zero invalid free, and zero
double free. Because the fixed input declares no data types, it creates no
`vEntry` records, so the per-cycle `vEntry` release on the fixed input is 0
blocks / 0 bytes for both parent and child; the `vEntry` release is measured by
the self-compile heap attribution (55 blocks / 3080 bytes isolated on identical
source). Output equality holds at 16491 bytes sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` on every
cycle, both runs are series-identical, child fixed-input Valgrind
`--leak-check=no` reports `0 errors from 0 contexts`, and the series prints
`OUTCOME T-C3=not met`.

Self-compile heap attribution parent k23 is `malloc=2478444 free=9296
live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232
live_requested_bytes=81516384` with `D$$cmp_2ftypes$$vEntry 55 3080` and 168
caller symbols; child k24 is `malloc=2480936 free=9354 live=2471582
requested_bytes=89288864 freed_requested_bytes=7692632 live_requested_bytes=81596232`
with `vEntry` 0/0 and 167 caller symbols, 69 size classes, `unknown_blocks=0
unknown_bytes=0`, `t_c3_required_frees=2470582`, and `t_c4_infeasible=ok`.
Cross-pair isolation: child k24 runtime on retained k23 source reports
`malloc=2478444 free=9351 live=2469093 requested_bytes=89205616
freed_requested_bytes=7692312 live_requested_bytes=81513304` with `vEntry` 0/0;
parent k23 runtime on current k24 source reports `malloc=2480936 free=9299
live=2471637 requested_bytes=89288864 freed_requested_bytes=7689552
live_requested_bytes=81599312` with `vEntry` 55/3080. Isolated release is 55
blocks / 3080 bytes inside the at-most 55-block / 3080-byte bound. Fault
isolation: removed free keeps `vEntry` 55/3080 with release delta 0/0, double
free fails heap attribution and reports 55 errors from 1 contexts under
Valgrind, and free-before-emit reports 31684 errors from 4 contexts. Child
self-compile Valgrind reports `0 errors from 0 contexts`, the k14 probe parent
pin remains `21 errors from 5 contexts`, and the k22 reverted-fix comparison
remains `30811 errors from 52 contexts`; leak checking is disabled. candidate 2
slice 2 is explicitly deferred in `current/OWNERSHIP_RELEASE.md` with owner,
trigger, and remaining-debt note; candidate 3 root-drop implementation has not
started. `F049` and `F070` remain `carried` with k24 deferral and release
pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure=3`
remain, `OUTCOME T-C3=not met` remains, and no target is marked met.

## talma_k25 borrow-signature release multi-compile baseline

`talma_k25` rotates `talma_k24` into retained `tiers/talma_k24/` (80 files,
copy identity 80/80, 80 pinned sha256 rows; 78 retained tiers), keeps 82 files
in `current/`, and changes exactly 2 compiler-source files versus
`tiers/talma_k24/`: `current/lib/cmp/borrow.talma` (sha256
`819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a`) and
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`).
`current/frozen.clif` is 1359508 bytes sha256
`a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90`.
`current/test/k25_release.py` emits `K25 RELEASE OK`; `current/test/multi_compile.py`, `current/test/multi_compile_mark.c`, and
`current/test/multi_compile_driver.talma` are unchanged.

Parent k24 fixed-input series: cycle 0 `malloc=27171 free=62 live=27109`, cycle
6 `malloc=190197 free=464 live=189733`; child k25 series: cycle 0
`malloc=27171 free=110 live=27061`, cycle 6 `malloc=190197 free=800
live=189397`. The full per-cycle malloc, free, live, deltas, requested bytes,
freed requested bytes, live requested bytes, peak requested bytes, peak RSS,
and control spread are rendered by `current/test/k25_release.py` for parent,
child, and both faults. Self-compile heap attribution parent k24 is
`malloc=2480936 free=9354 live=2471582 requested_bytes=89288864
freed_requested_bytes=7692632 live_requested_bytes=81596232`; child k25 is
`malloc=2484236 free=11714 live=2472522 requested_bytes=89395592
freed_requested_bytes=7771896 live_requested_bytes=81623696`; `borrow_reuse_tables`
moves to 0 blocks / 0 bytes.

Per-cycle release is 48 blocks / 1432 bytes (29 entries / 928 bytes, 18 masks /
272 bytes, 1 sort array / 232 bytes; 21 source probe definitions plus 8 injected
prelude definitions). Isolated good-versus-fault fixed-input delta: removed
release per cycle is 47 blocks / 1200 bytes and removed sort-array free per
cycle is 1 block / 232 bytes; both faults emit identical output and have
identical per-cycle malloc counts. Output equality on every cycle is sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491
bytes), zero invalid free and zero double free occur, `series_identical=yes`,
and child fixed-input Valgrind `--leak-check=no` reports `0 errors from 0
contexts`.

single-input limitation: `current/test/k14_select_probe.talma` is the only fixed
input; the release occurs inside `captureRewriteDefns` before the existing
`talma_mc_cycle` mark, so the existing pre-cleanup snapshot observes it, no
post-cleanup snapshot is added, and no claim is made for data-bearing or
multi-module fixed inputs beyond self-compile. `F049` and `F070` remain
`carried` with k25 evidence, `F079` remains `resolved` with `closure:3`,
`rows=79` and `closure:3` remain, `OUTCOME T-C3=not met` remains, and no target
is marked met. candidate 2 slice 2 remains explicitly deferred and candidate 3
root-drop implementation has not started.

## talma_k26 borrow-signature list release multi-compile baseline

`talma_k26` rotates `talma_k25` into retained `tiers/talma_k25/` (82 files,
copy identity 82/82, 82 pinned sha256 rows; 79 retained tiers), keeps 84 files
in `current/`, and changes exactly 1 compiler-source file versus
`tiers/talma_k25/`: `current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`).
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) and
`current/src/compiler.talma` are byte-identical to `tiers/talma_k25/`.
`current/frozen.clif` is 1359822 bytes sha256
`eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`.
`current/test/k26_release.py` emits `K26 RELEASE OK`; `current/test/multi_compile.py`,
`current/test/multi_compile_mark.c`, and
`current/test/multi_compile_driver.talma` are unchanged.

Parent k25 fixed-input series: cycle 0 `malloc=27171 free=110 live=27061`, cycle
6 `malloc=190197 free=800 live=189397`; child k26 series: cycle 0
`malloc=27171 free=114 live=27057`, cycle 6 `malloc=190197 free=828
live=189369`. The full per-cycle malloc, free, live, deltas, requested bytes,
freed requested bytes, live requested bytes, peak requested bytes, peak RSS,
and control spread are rendered by `current/test/k26_release.py` for parent,
child, and all three removal faults. Self-compile heap attribution parent k25 is
`malloc=2484236 free=11714 live=2472522 requested_bytes=89395592
freed_requested_bytes=7771896 live_requested_bytes=81623696`; child k26 is
`malloc=2485215 free=11718 live=2473497 requested_bytes=89426544
freed_requested_bytes=7798112 live_requested_bytes=81628432`.

Per-cycle release is 4 blocks / 536 bytes (compact 4/536; listGrow 1/256, listNew 3/280 for
two state cells and the sorted backing; 21 source probe definitions plus 8
injected prelude definitions giving 29 entries). Isolated good-versus-fault
fixed-input deltas are 4 blocks / 536 bytes per cycle removed all, 2 blocks /
280 bytes per cycle removed original, and 2 blocks / 256 bytes per cycle removed
returned (compact 4/536, 2/280, and 2/256); all three faults emit identical output and have identical per-cycle
malloc counts (`fault_per_cycle_malloc_equality=yes`). Output equality on every
cycle is sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491
bytes), zero invalid free and zero double free occur, `series_identical=yes`,
and child fixed-input Valgrind `--leak-check=no` reports `0 errors from 0
contexts`.

single-input limitation: `current/test/k14_select_probe.talma` is the only fixed
input; the release occurs inside `captureRewriteDefns` before the existing
`talma_mc_cycle` mark, so the existing pre-cleanup snapshot observes it, no
post-cleanup snapshot is added, and no claim is made for data-bearing or
multi-module fixed inputs beyond self-compile. `F049` and `F070` remain
`carried` with k26 evidence, `F079` remains `resolved` with `closure:3`,
`rows=79` and `closure:3` remain, `OUTCOME T-C3=not met` remains, and no target
is marked met. candidate 2 slice 2 remains explicitly deferred and candidate 3
root-drop implementation has not started.

## talma_k27 readAll tuple release multi-compile baseline

`talma_k27` rotates `talma_k26` into retained `tiers/talma_k26/` (84 files,
copy identity 84/84, 84 pinned sha256 rows; 80 retained tiers), keeps 86 files
in `current/`, and changes exactly 1 changed compiler-source file versus
`tiers/talma_k26/`: `current/lib/cmp/loader.talma` (sha256
`23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7`).
`current/lib/cmp/base.talma` (sha256
`bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`),
`current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`),
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and
`current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) are
byte-identical to `tiers/talma_k26/`. `current/frozen.clif` is 1359982 bytes
sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`.
`current/test/k27_release.py` emits `K27 RELEASE OK`; `current/test/multi_compile.py`,
`current/test/multi_compile_mark.c`, and
`current/test/multi_compile_driver.talma` are unchanged.

Parent k26 fixed-input series: cycle 0 `malloc=27171 free=114 live=27057`, cycle
6 `malloc=190197 free=828 live=189369`; child k27 series: cycle 0
`malloc=27171 free=115 live=27056`, cycle 6 `malloc=190197 free=835
live=189362`. The full per-cycle malloc, free, live, deltas, requested bytes,
freed requested bytes, live requested bytes, peak requested bytes, peak RSS,
and control spread are rendered by `current/test/k27_release.py` for parent,
child, and all three removal faults. Self-compile heap attribution parent k26 is
`malloc=2485215 free=11718 live=2473497 requested_bytes=89426544
freed_requested_bytes=7798112 live_requested_bytes=81628432` with row
`readAllGo` 19/304; child k27 is `malloc=2486446 free=11738 live=2474708
requested_bytes=89470584 freed_requested_bytes=7798448
live_requested_bytes=81672136` with row 0/0.

Per-cycle release is 1 block / 16 bytes (compact 1/16); isolated
good-versus-fault fixed-input deltas are 1 block / 16 bytes per cycle removed
all, 1 block / 16 bytes per cycle removed file, and 0 block / 0 bytes per cycle
removed stdin; all three faults emit identical output and have identical
per-cycle malloc counts (`fault_per_cycle_malloc_equality=yes`). Output equality
on every cycle is sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491
bytes), zero invalid free and zero double free occur, `series_identical=yes`,
and child fixed-input Valgrind `--leak-check=no` reports `0 errors from 0
contexts`. The stdin arm output is sha256
`280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes)
with good-versus-fault output equality and stdin `readAllGo` row 0/0 good
versus 1/16 removed stdin; child stdin Valgrind reports `0 errors from 0
contexts`.

single-input limitation: `current/test/k14_select_probe.talma` is the only fixed
input; the file-site release is exercised by the fixed input and the stdin site
is covered by the separate stdin arm; no post-cleanup snapshot is added and no
claim is made for data-bearing or multi-module fixed inputs beyond self-compile.
`F049` and `F070` remain `carried` with k27 evidence, `F079` remains `resolved`
with `closure:3`, `rows=79` and `closure:3` remain, `OUTCOME T-C3=not met`
remains, and no target is marked met. candidate 2 slice 2 remains explicitly
deferred and candidate 3 root-drop implementation has not started.

## talma_k28 mlTryReadZ tuple release multi-compile baseline

`talma_k28` rotates `talma_k27` into retained `tiers/talma_k27/` (86 files,
copy identity 86/86, 86 pinned sha256 rows; 81 retained tiers), keeps 88 files
in `current/`, and changes exactly 1 changed compiler-source file
`current/lib/cmp/loader.talma` among 19 compiler source files;
`current/lib/cmp/base.talma` (sha256
`bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`),
`current/lib/cmp/borrow.talma` (sha256
`1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`),
`current/lib/cmp/rc.talma` (sha256
`ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and
`current/src/compiler.talma` (sha256
`b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) are
byte-identical to `tiers/talma_k27/`; `current/lib/cmp/loader.talma` is sha256
`399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728` and
`current/frozen.clif` is 1360245 bytes sha256
`fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`.
`current/test/k28_release.py` emits `K28 RELEASE OK`. Parent k27 fixed-input
series has cycle 0 `malloc=27171 free=115 live=27056` and cycle 6
`malloc=190197 free=835 live=189362`; child k28 series has cycle 0
`malloc=27171 free=116 live=27055` and cycle 6 `malloc=190197 free=842 live=189355`.
The isolated per-cycle release is 1 block / 24 bytes (compact 1/24) with fault
deltas 1/24 removed all, 1/24 removed success-path, and 0/0 removed failed-path;
per-cycle malloc equality is `fault_per_cycle_malloc_equality=yes`, output
equality is byte-identical at sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491
bytes), zero invalid free and zero double free, and `series_identical=yes`. The
stdin control with `current/test/k14_select_probe.talma` on stdin has output
sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441
bytes), good-versus-fault output equality, and `mlTryReadZ` rows 0/0 good and
0/0 for all faults with delta 0/0; stdin is a control only because the stdin
path does not call `mlTryReadZ`. The single-input limitation is that
`current/test/k14_select_probe.talma` is the only fixed input; the release
occurs in the loader before the existing `talma_mc_cycle` mark, no post-cleanup
snapshot is added, and no claim is made for data-bearing or multi-module fixed
inputs beyond self-compile. Child fixed-input and child self-compile Valgrind
`--leak-check=no` report `0 errors from 0 contexts`. Self-compile parent totals
are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584
freed_requested_bytes=7798448 live_requested_bytes=81672136` and child totals
are `malloc=2488148 free=11777 live=2476371 requested_bytes=89532712
freed_requested_bytes=7799496 live_requested_bytes=81733216` with isolated
release 37/888 with isolated good-versus-fault deltas 37/888 removed all, 19/456 removed success-path, and 18/432 removed failed-path, and row `mlTryReadZ` 37/888 to 0/0. `OUTCOME T-C3=not met`; no
target is marked met; candidate 2 slice 2 remains explicitly deferred and
candidate 3 root-drop implementation has not started.

## talma_k30 mlLoadModule label-tuple release multi-compile baseline

`talma_k30` rotates `talma_k29` into retained `tiers/talma_k29/` (90 files,
copy identity 90/90, 90 pinned sha256 rows; 83 retained tiers), keeps 92 files
in `current/`, and changes 1 changed compiler-source file
`current/lib/cmp/loader.talma` (sha256
`b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d`) among 19
compiler source files; `current/frozen.clif` is 1360269 bytes sha256
`0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75`.
`current/test/k30_release.py` emits `K30 RELEASE OK`. Parent k29 fixed-input
series has cycle 0 `malloc=27171 free=116 live=27055` and cycle 6
`malloc=190197 free=842 live=189355`; child k30 series has cycle 0
`malloc=27171 free=117 live=27054` and cycle 6 `malloc=190197 free=849
live=189348`. The isolated per-cycle release is 1 block / 16 bytes (compact
1/16) with fault deltas 1/16 removed all, 1/16 removed direct-root, and 0/0
removed searched/import; per-cycle malloc equality is
`fault_per_cycle_malloc_equality=yes`, output equality is byte-identical at
sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`
(16491 bytes), zero invalid free and zero double free, and
`series_identical=yes`. The stdin control with
`current/test/k14_select_probe.talma` on stdin has output sha256
`280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441
bytes), good-versus-fault output equality, `mlLoadModule` rows 0/0 good and all
faults, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin
path does not call `mlLoadModule`. The single-input limitation is that
`current/test/k14_select_probe.talma` is the only fixed input; the release
occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no
post-cleanup snapshot is added, and no claim is made for data-bearing or
multi-module fixed inputs beyond self-compile. Child fixed-input and child
self-compile Valgrind `--leak-check=no` report 0 errors from 0 contexts; self
and fixed parent/child totals are
`malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216`
and
`malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360`
with isolated release 19/304 and isolated good-versus-fault deltas 19/304
removed all, 1/16 removed direct-root only, and 18/288 removed searched/import
only. Remaining open debt includes `mlLoadProgram` 1/32, `mlAlloc`, `mlPair`,
`mlLoadModule` module records, other `loader_records`, the rest of
`raw_buf_list`, `raw_tuple_scratch`, `other_raw`, and all ADT families with
owner the `raw_buf_list` process-lifetime owner contract and trigger a later
loader or raw-buffer ownership tier; `OUTCOME T-C3=not met`, no target is
marked met, candidate 2 slice 2 stays explicitly deferred with remaining-debt
note, and candidate 3 root-drop implementation has not started.

## talma_k31 mlEncodeId result-tuple release multi-compile baseline

The `talma_k31` tier rotates `talma_k30` into retained `tiers/talma_k30/` (92 files, copy identity 92/92, 92 pinned sha256 rows; the repository holds 84 retained tiers), keeps 94 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `a036436732513d8837cf94bd3b76a8d60c825c505925991ebf66f12efa0b8835`). `current/frozen.clif` is 1360293 bytes sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`; immediate-parent `clif_A == clif_B == clif_C == current/frozen.clif` and inherited active-pass keeps `clif_A != clif_B` with `clif_A` 1358895 bytes sha256 `e22caa171cd708c1643c7117445a5e94f73ded8fabc42738b29d523c00781bfd`. Parent k30 self-compile totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with `mlEncodeId` 19/304 and `mlLoadProgram` 1/32; child k31 totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with `mlEncodeId` 0/0 and `mlLoadProgram` 1/32; cross-pairs x1 `malloc=2489044 free=11815 live=2477229 requested_bytes=89567160 freed_requested_bytes=7800104 live_requested_bytes=81767056` and x2 `malloc=2489876 free=11796 live=2478080 requested_bytes=89598240 freed_requested_bytes=7799800 live_requested_bytes=81798440` hold rows 0/0 and 19/304 respectively. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault delta 1/16 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The stdin control with `current/test/k14_select_probe.talma` records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `mlEncodeId` rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; no post-cleanup snapshot is added and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. Child fixed-input and child self-compile Valgrind `--leak-check=no` report 0 errors from 0 contexts; the k14 parent pin stays 21 errors from 5 contexts and the reverted k22 pin stays 30811 errors from 52 contexts; double-free is 19/2 and free-before-read is 38/6; the leak-check trigger is a later charter or named tool requirement; no leak-clean claim is made. `mlLoadProgram` 1/32, `mlAlloc`, `mlPair`, `mlLoadModule` module records, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, and ADT families remain open debt; `OUTCOME T-C3=not met`, no target is marked met, candidate 2 slice 2 stays explicitly deferred with remaining-debt note, and candidate 3 root-drop implementation has not started.

## talma_k32 loader mangle result-tuple release multi-compile baseline

The `talma_k32` tier rotates `talma_k31` into retained `tiers/talma_k31/` (94 files, copy identity 94/94, 94 pinned sha256 rows; the repository holds 85 retained tiers), keeps 96 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071`). `current/frozen.clif` is 1360608 bytes sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`; immediate-parent `clif_A == clif_B == clif_C == current/frozen.clif` and inherited active-pass keeps `clif_A != clif_B` with `clif_A` 1359210 bytes sha256 `4940d74729b3531e593a3c17209b9a6b3ee9cf110d0560a150bd8e5c1e22e5c5`. Parent k31 self-compile totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with `mlMangleName` 1402/22432, `mlCollectDefnEntry` 1/16, and `mlLoadProgram` 1/32; child k32 totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with `mlMangleName` 0/0, `mlCollectDefnEntry` 0/0, and `mlLoadProgram` 1/32; cross-pairs x1 `malloc=2489876 free=13218 live=2476658 requested_bytes=89598240 freed_requested_bytes=7822552 live_requested_bytes=81775688` and x2 `malloc=2491833 free=11816 live=2480017 requested_bytes=89667112 freed_requested_bytes=7800136 live_requested_bytes=81866976` hold rows 0/0 and 1402/22432 with 1/16 respectively. The isolated good-versus-fault self-compile delta is 1403 blocks / 22448 bytes (compact 1403/22448) with mlMangleName 1402/22432 and mlCollectDefnEntry 1/16 before and 0/0 after. Fixed-input multi-compile releases 22 blocks / 352 bytes per cycle (compact 22/352) with fault delta 22/352 removed_all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good mangle rows 0/0, and isolated deltas removed_all 36/576, removed_defn 31/496, removed_bytes 1/16, removed_data_type 2/32, and removed_variant 2/32. The stdin control with `current/test/k14_select_probe.talma` records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `mlMangleName` and `mlCollectDefnEntry` rows 0/0 for good and removed_all, and `mlLoadProgram` row 1/32. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the data and bytes mangle sites for a single compile; the release occurs in `mlCollectLocalMappings` during `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm. Child fixed-input and child self-compile Valgrind `--leak-check=no` report `0 errors from 0 contexts`; the k14 parent pin stays 21 errors from 5 contexts and the reverted k22 pin stays 30811 errors from 52 contexts; double-free is 364/1 and free-before-read is 728/2; the leak-check trigger is a later charter or named tool requirement; no leak-clean claim is made. Remaining open debt includes `mlLoadProgram` 1/32, `mlAlloc`, `mlPair`, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, and ADT families; `OUTCOME T-C3=not met`, no target is marked met, candidate 2 slice 2 stays explicitly deferred with remaining-debt note, and candidate 3 root-drop implementation has not started.



## talma_k33 loader name-extractor result-tuple release multi-compile baseline

The `talma_k33` tier is the loader name-extractor result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k32` into retained `tiers/talma_k32/` (96 files, copy identity 96/96, 96 pinned sha256 rows; the repository holds 86 retained tiers), keeps 98 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171`) frees the caller-owned raw result tuples returned by `mlDefnName` (4-tuple), `mlBytesName` (4-tuple), and `mlDataTypeName` (5-tuple) at their six loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, `mlRewriteDefnForm`, `mlRewriteDataForm`, and `mlRewriteBytesForm`, with caller-owns-return contract comments at all three definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k32/`, and the tier adds `current/test/k33_release.py` (emitting `K33 RELEASE OK`) and `current/test/k33_release_policy.py` (emitting `K33 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360923 bytes sha256 `dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1`; immediate-parent fixed point from `tiers/talma_k32/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359525 bytes sha256 `869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3`. Parent k32 self-compile heap totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880, and `mlLoadProgram` 1/32; child k33 totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2491833 free=15915 live=2475918 requested_bytes=89667112 freed_requested_bytes=7909032 live_requested_bytes=81758080` with rows 0/0, and x2 is `malloc=2495803 free=13217 live=2482586 requested_bytes=89810064 freed_requested_bytes=7822520 live_requested_bytes=81987544` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880. The isolated good-versus-fault delta on the same current source is 2696 blocks / 86448 bytes (compact 2696/86448) for removed all, with per-site splits 973/31136 each for `removed_defn_collect` and `removed_defn_rewrite`, 364/11648 each for `removed_bytes_collect` and `removed_bytes_rewrite`, and 11/440 each for `removed_data_collect` and `removed_data_rewrite`; no other caller row changes and each fault emits current CLIF equal to the good child. The k32 `loader_records` rows `D$$cmp_2floader$$mlDefnName` 1946/62272, `D$$cmp_2floader$$mlBytesName` 728/23296, and `D$$cmp_2floader$$mlDataTypeName` 22/880 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 44 blocks / 1408 bytes per cycle (compact 44/1408) with fault delta 44/1408 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 68/2208, removed_defn_collect 31/992, removed_defn_rewrite 31/992, removed_bytes_collect 1/32, removed_bytes_rewrite 1/32, removed_data_collect 2/80, and removed_data_rewrite 2/80, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the name extractors. Fault compilers for removed all frees, the six per-site removals, double free, and free before read fail as expected; the double-free Valgrind pin is 364/1, the free-before-read Valgrind pin is 1456/4, child k33 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the extractor sites for a single file compile, the release occurs in `mlLoadProgram` during `mlCollectLocalMappings` or `mlRewriteAllModules` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k33 self-compile median 0.194420 s to 0.175729 s (`-9.61%`), peak RSS 119164 KiB to 114952 KiB, malloc 2506630 to 2495803, `self-compile free` 55 to 15913 (`+28832.73%`) under the single `self-compile free` exemption, live 2506575 to 2479890, and requested bytes 89854864 to 89810064, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k33 gate-cost section adds K33c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, K31c, and K32c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k33 timing arithmetic without a timing threshold. Gate arms `K33a`, `K33b`, `K33c`, and `K33d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k33 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

`loader_records` open debt remains with `raw_buf_list` stale element pointers and owner the `raw_buf_list` process-lifetime owner contract.

## talma_k34 loader rewrite-parameter result-tuple release multi-compile baseline

The `talma_k34` tier is the loader rewrite-parameter result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k33` into retained `tiers/talma_k33/` (98 files, copy identity 98/98, 98 pinned sha256 rows; the repository holds 87 retained tiers), keeps 100 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c`) frees the caller-owned raw 2-tuple result cells returned by `mlRewriteParamsGo` and `mlRewriteParams` at their five consumer sites, with caller-owns-return contract comments at both definitions and all five sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k33/`, and the tier adds `current/test/k34_release.py` (emitting `K34 RELEASE OK`) and `current/test/k34_release_policy.py` (emitting `K34 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`; immediate-parent fixed point from `tiers/talma_k33/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259`. Parent k33 self-compile heap totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows `mlRewriteParamsGo` 997/15952, `mlRewriteParams` 997/15952, and `mlLoadProgram` 1/32; child k34 totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with both rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2495803 free=17907 live=2477896 requested_bytes=89810064 freed_requested_bytes=7940872 live_requested_bytes=81869192` with rows 0/0 and 1/32, and x2 is `malloc=2499060 free=15913 live=2483147 requested_bytes=89927824 freed_requested_bytes=7908968 live_requested_bytes=82018856` with rows 997/15952 and 1/32. The isolated good-versus-fault delta on the same current source is 1994 blocks / 31904 bytes (compact 1994/31904) for removed all, with per-site splits removed_go 997/15952, removed_wrapper_fnrec 1/16, removed_wrapper_defn 973/15568, removed_wrapper_extern 23/368, and removed_wrapper_fn 0/0 on self-compile, exercised by the k11 inline probe at 1/16; no other caller row changes and each fault emits current CLIF equal to the good child. The k33 `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 48 blocks / 768 bytes per cycle (compact 48/768) with per-site fault deltas removed_all 48/768, removed_go 24/384, removed_wrapper_fn 0/0, removed_wrapper_fnrec 0/0, removed_wrapper_defn 21/336, and removed_wrapper_extern 3/48, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 78/1248, removed_go 39/624, removed_wrapper_defn 31/496, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 106/1696, removed_go 53/848, removed_wrapper_fn 1/16, removed_wrapper_defn 44/704, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k11 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the rewrite passes. Fault compilers for removed_all, removed_go, removed_wrapper_fn, removed_wrapper_fnrec, removed_wrapper_defn, removed_wrapper_extern, double_free, and before_read fail or are covered as expected; the double-free Valgrind pin is 973/1, the free-before-read Valgrind pin is 1946/2, child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms, no single-file fixture with fn-rec exists, the mlRewriteFnRec wrapper site is covered by self-compile only and its per-site delta is 0/0 on k14, k9, and k11, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms. The k34 gate-cost section adds `bounded parallel policy group` groups for K24b-K34b and K24d-K28d and K29d-K33d plus K34c in the `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k34 timing arithmetic. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

## talma_k35 loader helper result-tuple release multi-compile baseline

The `talma_k35` tier is the `loader_records` helper result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k34` into retained `tiers/talma_k34/` (100 files, copy identity 100/100, 100 pinned sha256 rows; the repository holds 88 retained tiers), keeps 102 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`) releases the fresh raw result tuples returned by `mlFinishRoot`, `mlExtractUsePath`, `mlExternNameOf`, and the per-iteration `mlBuildExportMap` pair at their six consumer sites with `caller-owns-return` contract comments at all four definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k34/`, and the tier adds `current/test/k35_release.py` (emitting `K35 RELEASE OK`) and `current/test/k35_release_policy.py` (emitting `K35 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; immediate-parent fixed point from `tiers/talma_k34/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1360300 bytes sha256 `3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc`. Parent k34 self-compile heap totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with rows `mlBuildExportMap` 454/7264, `mlExtractUsePath` 81/1296, `mlExternNameOf` 69/1104, `mlFinishRoot` 1/40, `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, and `mlLoadProgram` 1/32; child k35 totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` with all four helper rows 0/0 and stored `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2499060 free=18512 live=2480548 requested_bytes=89927824 freed_requested_bytes=7950576 live_requested_bytes=81977248` with rows 0/0, and x2 is `malloc=2503394 free=17907 live=2485487 requested_bytes=90085344 freed_requested_bytes=7940936 live_requested_bytes=82144408` with rows 454/7264, 81/1296, 69/1104, 1/40. The isolated good-versus-fault delta on the same current source is 605 blocks / 9704 bytes (compact 605/9704) for removed all, with per-site splits removed_build_export 454/7264, removed_extract_use 81/1296, removed_extern_collect 23/368, removed_extern_rewrite 23/368, removed_extern_merge 23/368, and removed_finish_root 1/40; the three extern-name site deltas sum to 69/1104 and the six site deltas sum to 605/9704; no other caller row changes and each fault emits current CLIF equal to the good child. The k34 `loader_records` rows `D$$cmp_2floader$$mlBuildExportMap`, `D$$cmp_2floader$$mlExtractUsePath`, `D$$cmp_2floader$$mlExternNameOf`, and `D$$cmp_2floader$$mlFinishRoot` move to 0 blocks / 0 bytes; `mlCollectExternName` 23/368 and `mlMergeExternForm` 9/216 stored tuples, `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, other `loader_records`, the rest of `raw_buf_list` with `stale element pointers`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 10 blocks / 184 bytes per cycle (compact 10/184) with per-site fault deltas removed_all 10/184, removed_build_export 0/0, removed_extract_use 0/0, removed_extern_collect 3/48, removed_extern_rewrite 3/48, removed_extern_merge 3/48, and removed_finish_root 1/40, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; the inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; k9 and k11 are single-compile file arms. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32. Fault compilers for removed_all, removed_build_export, removed_extract_use, removed_extern_collect, removed_extern_rewrite, removed_extern_merge, removed_finish_root, double_free, and before_read fail as expected; the double-free Valgrind pin is 23/1, the free-before-read Valgrind pin is 46/2, child k35 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k14 does not exercise `mlBuildExportMap` or `mlExtractUsePath`, k9 and k11 are single-compile file arms, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms; the release occurs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and post-cleanup residual status is not measured by this rung. The k35 gate-cost section extends the `bounded parallel policy group` and `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k35 timing arithmetic. Gate arms `K35a`, `K35b`, `K35c`, and `K35d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k35 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

`loader_records` open debt remains with `raw_buf_list` stale element pointers and owner the `raw_buf_list` process-lifetime owner contract.


## talma_k37 stored loader record tuple cell release multi-compile baseline

The `talma_k37` tier is the stored loader record tuple cell release tier. It rotates `talma_k36` into retained `tiers/talma_k36/` (82 files, copy identity 82/82, 82 pinned sha256 rows; 90 retained tiers), keeps 83 files in `current/`, changes 1 changed compiler-source file `current/lib/cmp/loader.talma` (sha256 `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`), and adds `current/test/loader_stored_records_release.py` emitting `K37 RELEASE OK`. `current/frozen.clif` is 1364180 bytes sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`; immediate-parent fixed point from `tiers/talma_k36/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 6 blocks / 120 bytes per cycle (6/120), with site deltas `removed_all` 6/120, `removed_export_names` 0/0, `removed_extern_names` 3/48, and `removed_extern_table` 3/72; the fixed input exercises extern-name and external-table cells and does not exercise export-name cells. Output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, and `OUTCOME T-C3=not met`. Parent k36 cycle 0/6 totals are 27171/242/26929 and 190197/1724/188473; child k37 cycle 0/6 totals are 27171/248/26923 and 190197/1766/188431. The data-bearing k9 arm is 32/840, the inline k11 arm is 31/816, and the stdin control is 0/0; k9 and k11 are single-compile file arms and no multi-module fixed multi-compile claim is made. The pre-cleanup snapshot limitation is that the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`; the release runs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and post-cleanup residual status is not measured and no one-time warm-up cleanup is inferred. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, candidate 2 slice 2 stays explicitly deferred with remaining-debt note, candidate 3 root-drop implementation has not started, and no timing threshold and no CI timing assertion are added.

## talma_k38 loader allocation record release multi-compile baseline

The `talma_k38` tier is the loader allocation record release tier. It rotates `talma_k37` into retained `tiers/talma_k37/` (83 files, copy identity 83/83, 83 pinned sha256 rows; 91 retained tiers), keeps 84 files in `current/`, changes 1 changed compiler-source file `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`), and adds `current/test/loader_alloc_records_release.py` emitting `K38 RELEASE OK`; the parent `tiers/talma_k37/lib/cmp/loader.talma` sha256 is `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`. `current/frozen.clif` is 1366982 bytes sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`; immediate-parent fixed point from `tiers/talma_k37/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 24 blocks / 1984 bytes per cycle (24/1984), with class deltas `removed_all` 24/1984, `removed_modules` 1/120, `removed_entries` 22/1760, and `removed_context` 1/104; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, and `OUTCOME T-C3=not met`. Parent k37 cycle 0/6 totals are 27171/248/26923 and 190197/1766/188431; child k38 cycle 0/6 totals are 27171/272/26899 and 190197/1934/188263. The data-bearing k9 arm is 80/6504, the inline k11 arm is 87/7064, and the stdin control is 1/104; k9 and k11 are single-compile file arms and no multi-module fixed multi-compile claim is made. The pre-cleanup snapshot limitation is that the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`; the loader cleanup runs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, so the pre-cleanup snapshot observes it; no post-cleanup snapshot is added, post-cleanup residual status is not measured, and no one-time warm-up cleanup is inferred. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, candidate 2 slice 2 stays explicitly deferred with remaining-debt note, candidate 3 root-drop implementation has not started, and no timing threshold and no CI timing assertion are added.

## talma_k40 mlLoadProgram return tuple release multi-compile baseline

The `talma_k40` tier is the caller-owned mlLoadProgram return tuple release tier. It rotates `talma_k39` into retained `tiers/talma_k39/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 93 retained tiers), keeps 85 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) adds the raw `free` extern and binds the fresh raw 4-tuple returned by `mlLoadProgram`, copies fields 0 through 3 with `getField`, and frees the cell once with raw `free` after the four reads and before the compile body, with the caller-owns-return contract documented in a comment; `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k39/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) applies the same bind, field-copy, free sequence in `compileOnce` with the same contract comment. The tier adds `current/test/loader_return_tuple_release.py` (emitting `K40 RELEASE OK`) as the capability-named runner carried by `B-LOADER-RETURN-TUPLE` and current-tier certification `K40a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1367066 bytes sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`; the immediate-parent fixed point from `tiers/talma_k39/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1365668 bytes sha256 `14f518ccad80d6a707a72f45493b5894eab2cb8dbfdefcea564b858eb0d9ac13`, `clif_B == clif_C == current/frozen.clif`. Parent k39 self-compile `mlLoadProgram` is 1 block / 32 bytes (1/32); child k40 `mlLoadProgram` is 0/0; the isolated same-input good-versus-fault release is 1/32 with `removed_caller_free`, no other caller row changes, and `mlPair` grows from 8,267/132,272 to 8,269/132,304 (source-level loader env pair growth from the compiler main binding split), while `mlAlloc` and stored rows remain 0/0. Fault compilers `removed_caller_free`, `removed_driver_free`, `double_free`, and `before_read` are rejected as expected; fixed-input multi-compile per-cycle 1/32, the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` 1/32, the inline k11 arm on `current/test/k11_inline_probe.talma` 1/32, and the stdin control 1/32 preserve output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 1/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the caller free runs in compiler main or `compileOnce` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k40 self-compile median 0.190886 s to 0.177739 s (`-6.89%`), peak RSS 120420 KiB to 114528 KiB, malloc 2527391 to 2516509, `self-compile free` 55 to 31876 (`+57856.36%`) under the single `self-compile free` exemption, live 2527336 to 2484633, and requested bytes 90570392 to 90525440, with no non-free metric above 10%; no compiler pass or translation rule changed. The k23 hazard inventory argument for the release is that each `mlLoadProgram` call returns one fresh raw 4-tuple cell, the tuple cell pointer is never stored in the payload, callers copy scalar fields and lists, no tuple field is read after the free, the cell is freed once per call with raw `free`, and the cell is not a header or RC cell. Remaining open debt is `mlPair` 8,269/132,304 with transient env-list aliases, the rest of `raw_buf_list` with stale element pointers under the `raw_buf_list` process-lifetime owner contract, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k39 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k40 occurs, and the k31 workload record preserved values and conditions stay unchanged.
