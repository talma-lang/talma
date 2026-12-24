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
