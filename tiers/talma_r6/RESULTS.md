# talma_r6 results: StringView, slice, and boundary-aware view semantics

Probe and fixture record for `talma_r6/PROPOSAL.md`, `talma_r6/FREEZE_READINESS.md`, and `talma_prereqs/VIEW-SEMANTICS.md`. Claims are `(measured)` where a command, instrument, conditions, and output are recorded, `(derived)` where premises and step are recorded, and `(hypothesis)` where an observation would settle them; each load-bearing claim carries a falsifier. Compiler source and frozen seed are byte-identical to `talma_r5`; no compiler pass changed. This is a correctness-only probe tier: no runtime benchmark, no timing, no compile-time scaling set, and no performance claim are recorded. The view/slice probes are not phase-2 tool benchmarks.

## At a glance

- Source and seed: `talma_r6/src/compiler.talma` 12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`; `talma_r6/frozen.clif` 1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`; both `cmp -s` equal to `talma_r5`.
- Twelve positive fixtures exit 0 under the seed-built compiler with interposer `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0` and Valgrind memcheck `ERROR SUMMARY: 0 errors from 0 contexts`, no `Invalid read`/`Invalid write`, and no `definitely lost`.
- Thirty-four trap fixtures exit with their recorded code: thirty exit 136 and four exit 137; trap fixtures are exit-code arms and are not treated as interposer- or memcheck-clean because process exit bypasses cleanup.
- Boundary/no-copy evidence: `boundary_noalloc_small` and `boundary_noalloc_large` both measure `MFL 3 3 0` (constant allocation count across 16 and 4096 scalars); `view_no_copy_small` and `view_no_copy_large` both measure `MFL 3 3 0` with 96 and 576 requested bytes (constant 40-byte view cell, byte delta 480 = `2 * (256 - 16)`, no payload copy or second String allocation).
- Deep probe: depth-4096 nested `viewSlice` chain (`view_deep_nested.talma`) exits 0 with `MFL 4098 4098 0` and Valgrind `ERROR SUMMARY: 0 errors`; compile cap 4 GB vmem/60 s and run cap 32 GB vmem/60 s.
- `bash talma_r6/check-step.sh` exits 0 with final line `all checks passed (.clif size: 1111902 bytes)`; `bash assembler/check-step.sh` exits 0 with `assembler checks passed`; `bash talma_o6/check-platform.sh` exits 0.
- Decision record validation: `python3 talma_r6/test/decision_check.py talma_prereqs/VIEW-SEMANTICS.md` prints `DECISION CHECK OK`; `python3 talma_r5/test/pre_root_check.py --root .` prints `PRE ROOT CHECK OK`; `python3 talma_r6/test/ci_policy.py .github/workflows/ci.yml` prints `CI POLICY OK`.

## Host conditions, flags, commands, and caps

```
host: Linux 7.3.8-378.current x86_64
distro: Solus 4.9 Serenity
cores: 32
cc: cc (Solus) 15.2.1 20260604
rustc: rustc 1.99.1 (58cf8f9c3 2026-10-13)
ldd: ldd (Solus) 2.44
valgrind: valgrind-3.28.1 (/usr/bin/valgrind)
perf: perf version 7.3.9 (/usr/bin/perf)
heaptrack: absent
python3: Python 3.14.11
seed: talma_r6/frozen.clif size=1111902 sha256=2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b
compiler_source: talma_r6/src/compiler.talma size=629075 sha256=f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77
parent_seed: talma_r5/frozen.clif size=1111902 sha256=2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b
compile_caps: ulimit -c 0; ulimit -v 4000000 (4 GB vmem); timeout 60
run_caps: ulimit -c 0; ulimit -v 32000000 (32 GB vmem); timeout 60
```

Exact build/link commands for the probe compiler and a fixture:

```
assembler/target/release/talma_assembler talma_r5/frozen.clif /tmp/r6work/P.o
cc -o /tmp/r6work/P /tmp/r6work/P.o
( ulimit -c 0; ulimit -v 4000000; timeout 60 /tmp/r6work/P \
    -I talma_r6/test/lib -I talma_prereqs/lib \
    -I talma_collections/lib -I talma_stdlib/lib \
    talma_r6/test/<fixture>.talma > /tmp/r6work/<fixture>.clif )
assembler/target/release/talma_assembler /tmp/r6work/<fixture>.clif /tmp/r6work/<fixture>.o
cc -o /tmp/r6work/<fixture> /tmp/r6work/<fixture>.o
( ulimit -c 0; ulimit -v 32000000; timeout 60 /tmp/r6work/<fixture> )
LD_PRELOAD=/tmp/r6work/mc.so timeout 60 /tmp/r6work/<fixture>
timeout 60 valgrind --leak-check=full --error-exitcode=99 /tmp/r6work/<fixture>
```

The gate compiles the fixture set with the gate-built child B (identical emission to the seed-derived compiler; gate (5) reports `same` and gate (8) passes the fixed point) using the same include roots and caps. The interposer is a scratch C `LD_PRELOAD` library counting libc `malloc`, `free`, live blocks, and requested bytes (`MFL <malloc> <free> <live> <bytes>`).

## Positive fixture interposer and Valgrind results (copy-versus-view and lifetime probes)

Measured with the commands above on the recorded host. All twelve positives reported `ERROR SUMMARY: 0 errors from 0 contexts`, no `Invalid read`/`Invalid write`, and no `definitely lost` line with a nonzero count.

| fixture | interposer line | exit | Valgrind summary |
|---|---|---:|---|
| `boundary_noalloc_small` | `MFL 3 3 0 144` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `boundary_noalloc_large` | `MFL 3 3 0 20544` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `boundary_scalar_valid` | `MFL 26 26 0 864` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `byte_view_probe` | `MFL 20 20 0 646` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `copy_view_contract` | `MFL 15 15 0 353` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `view_alias_overlap` | `MFL 5 5 0 178` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `view_deep_nested` | `MFL 4098 4098 0 163908` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `view_lifetime_owner` | `MFL 2 2 0 70` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `view_lifetime_owner_first` | `MFL 2 2 0 70` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `view_lifetime_parent` | `MFL 3 3 0 109` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `view_no_copy_small` | `MFL 3 3 0 96` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |
| `view_no_copy_large` | `MFL 3 3 0 576` | 0 | `ERROR SUMMARY: 0 errors from 0 contexts` |

Interpretation of the measured lines:

- `boundary_noalloc_small` scans 16 scalars (owner bytes 40) and `boundary_noalloc_large` scans 4096 scalars (owner bytes 10240); both allocate exactly 3 blocks (raw buffer, String cell, view cell), so boundary helpers perform no per-scalar allocation (measured allocation count constant; requested bytes differ only by the constructed owner and buffer sizes).
- `view_no_copy_small` (n=16) requests 96 bytes = raw 16 + String `24+16` + view 40; `view_no_copy_large` (n=256) requests 576 bytes = raw 256 + String `24+256` + view 40. The allocation count is constant 3 and the requested-byte delta is `2 * 240 = 480`, the two owner-sized data allocations; the view contribution is the fixed 40-byte cell with no payload copy or String allocation.
- `view_deep_nested` allocates one String cell, one initial view, and 4096 nested views (4098 allocations) and frees 4098 blocks with `LIVE == 0`; depth 4096 is within the 32 GB/60 s run cap.

## Trap fixture exit codes

Trap fixtures were compiled and linked with the same commands and run with `ulimit -c 0; timeout 10`; only the exit code is checked. Process `exit` bypasses drop cleanup, so trap fixtures are not expected to be interposer-clean or Valgrind-clean; they are recorded as exit-code arms.

| expected | fixtures |
|---:|---|
| 136 | `trap_slice_off_neg`, `trap_slice_len_neg`, `trap_slice_off_gt`, `trap_slice_len_past`, `trap_slice_off_i64max`, `trap_slice_off_i64min`, `trap_slice_len_i64max`, `trap_slice_len_i64min`, `trap_slice_overflow_pair`, `trap_view_slice_off_neg`, `trap_view_slice_len_neg`, `trap_view_slice_off_gt`, `trap_view_slice_len_past`, `trap_view_slice_off_i64max`, `trap_view_slice_off_i64min`, `trap_view_slice_len_i64max`, `trap_view_slice_len_i64min`, `trap_view_slice_overflow_pair`, `trap_boundary_off_neg`, `trap_boundary_len_neg`, `trap_boundary_off_gt`, `trap_boundary_len_past`, `trap_boundary_off_i64max`, `trap_boundary_off_i64min`, `trap_boundary_len_i64max`, `trap_boundary_overflow_pair`, `trap_boundary_continuation_off`, `trap_boundary_end_nonboundary`, `trap_copyvalid_neg`, `trap_copyvalid_too_long` |
| 137 | `trap_boundary_invalid_utf8`, `trap_boundary_continuation_start`, `trap_boundary_truncated_tail`, `trap_copyvalid_invalid` |

Observed exit codes matched every row (30 fixtures at `exit 136` and 4 fixtures at `exit 137`; the trap table has 34 fixtures total). The boundary invalid/continuation-start/truncated-tail traps use `exit 137` for invalid UTF-8; `trap_copyvalid_invalid` uses the inherited `stringCopyValid` `exit 137`; all other trap fixtures use `exit 136`.

## Derived bounds

These are derived bounds, not measured timings. `(derived)` Premises: owner/view length `n`, view cell fixed at 40 bytes, inherited bounds checks are four comparisons and one allocation/owner increment independent of `n`; a boundary scan visits each scalar once advancing 1 to 4 bytes; `viewValid` validates each byte once. Step: slice construction performs a constant number of operations and one 40-byte allocation, so `stringSlice`/`viewSlice` is O(1) time and O(1) space per view; `viewBoundaryScan` is O(n) time and O(1) auxiliary space; `viewBoundaryAt` and `viewBoundarySlice` validate through `viewValid` (O(n)) and then do constant boundary/index checks and O(1) slicing; `d` nested views allocate `d` 40-byte cells with no payload copy. falsifier: slice cost grows with `n`, scan cost exceeds linear growth across sizes, requested view bytes grow with owner length, or a view stores a parent pointer and drop recurses per level.

## Instrument availability, results, and limits (instrument limits)

```
instrument limits: interposer interposer counts libc malloc/free and requested bytes only and cannot attribute a missing free to a field; Valgrind memcheck cannot see RC imbalance that nets to zero and does not cover raw libc backing stores through Talma poison; poison extent 40 and dec-below-zero/header-guard arms run unchanged in the inherited gate; perf was not used because r6 records no timing claim; heaptrack is absent; the fixed point measures self-hosting correctness only.
interposer: all 12 positives show MALLOC == FREE, LIVE == 0, MALLOC > 0 (exact lines above).
valgrind: valgrind-3.28.1 clean on all 12 positives (ERROR SUMMARY: 0 errors from 0 contexts; no Invalid read/write; no definitely lost).
trap_arms: exit-code only; not interposer- or memcheck-clean (recorded explicitly above).
inherited_poison_dec: inherited s2/s3 V and U arms and poison/dec-below-zero/header-guard fixtures remain green in the inherited gate blocks; r6 adds no compiler or runtime change.
```

No timing, quiet-machine measurement, or performance claim is recorded in r6. The gate is correctness-only with no wall-clock timing assertion.

## Non-claims

No item 5 library, no JSON parser or serializer, no float type or operation, no regex or glob library, no item 6 performance primitive, no phase-2 tool benchmark, no performance claim or timing, no quiet-machine gate timing assertion, no new shared module under `talma_prereqs/lib/std/pre/`, no new `CoreType`/`Type` cell, no `StringView` representation/tag change, no view reuse/transmute, and no inline `viewByte` change.
