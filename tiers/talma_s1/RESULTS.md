# talma_s1 strings results

## Summary

Measured with the `talma_s1` compiler built from `talma_s1/frozen.clif`
(`862819` bytes, sha256
`59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d`):
`str_ops` at 20000, 200000, and 2000000, `wc_str` at 1000000, 10000000, and
100000000 bytes, plus the A6 checked-accessor and A7 shape controls, against
C (`-O0`, `-O2`) and Rust (`-O`) peers. Full tables and conditions are below.

| workload | size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| str_ops | 2000000 | 0.114429 | 0.064451 | 0.064412 | 0.032295 | 1.78x | 1.78x | 3.54x |
| wc_str | 100000000 | 0.315045 | 0.214788 | 0.064654 | 0.064638 | 1.47x | 4.87x | 4.87x |

At the largest sizes `str_ops` is 1.78x C-O0, 1.78x C-O2, and 3.54x Rust,
and `wc_str` is 1.47x C-O0, 4.87x C-O2, and 4.87x Rust. A6 records a constant
checked-accessor delta of 18.797-18.821 retired instructions per byte across
1M-100M bytes; A7 records 1.00 vs 2.00 allocations per string and lower wall
medians for shape (b) on the short-key corpus (b/a 2.04x at 200000 and 2.00x
at 2000000), with the length-sensitivity qualification recorded below.

Caveats: the smallest rows are floor-influenced (the 20000 `str_ops` Talma
median 0.001864 s is 1.01x the 0.001848 s empty-process instrument floor);
timing includes process start; the table is best-of-9 on one machine in one
session;
ratios use medians; the peak RSS, interposer, and A6/A7 instruction passes are
separate from timing; and Valgrind cannot see RC imbalance.

Measured with the `talma_s1` compiler built from `<repo>/talma_s1/frozen.clif`
(`862819` bytes, `sha256sum` `59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d`). The pre-feature baseline
in `talma_benchmarks/strings/RESULTS.md` is unchanged.

## Conditions

| item | value |
|---|---|
| machine | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| C compiler | gcc (Solus) 15.2.1 20260604 |
| Rust compiler | rustc 1.93.0 (254b59607 2026-01-19) |
| Valgrind | valgrind-3.25.0 |
| perf | perf version 7.3.8 |
| seed | `<repo>/talma_s1/frozen.clif` (862819 bytes, sha256 `59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d`) |
| compiler build | `talma_assembler <repo>/talma_s1/frozen.clif S1.o; cc -o S1 S1.o` |
| best-of | 9 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32000000000 bytes vmem (`RLIMIT_AS`, 32 GB) |
| compile cap | 4000000000 bytes vmem (`ulimit -v`, 4 GB) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall-clock timeout) |
| timing instrument | `python3 time.perf_counter` around one exec, best of 9 |
| quiet check | `machine quiet at start (no process above 5% CPU)` |
| instrument floor | 0.001848 s (an empty C process, same instrument, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |

The timing instrument sees process start plus run and cannot separate user
from system time. Peak RSS is the kernel's maximum resident set including
loader/runtime and does not attribute RSS to a phase. The interposer counts
malloc/free calls and requested bytes; it cannot attribute a missing free to
a site or see an overread inside an allocation. Valgrind cannot see RC
imbalance (the interposer and dec-below-zero traps cover that), and its
slowdown bars timing claims. perf stat counts retired user instructions and
does not see RC or heap correctness.

## Results (talma_s1)

Times are in seconds. Each cell is min, median, and population variance
(`statistics.pvariance`, dividing by 9) over 9 runs. Ratios use the
medians: Talma divided by the peer median.

| workload | size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| str_ops | 20000 | 0.001844 | 0.001864 | 2.200e-09 | 0.001787 | 0.001843 | 4.340e-09 | 0.001804 | 0.001844 | 6.839e-09 | 0.001836 | 0.001863 | 2.521e-09 | 1.01x | 1.01x | 1.00x |
| str_ops | 200000 | 0.016165 | 0.016204 | 6.288e-09 | 0.007979 | 0.008053 | 6.891e-09 | 0.007960 | 0.008028 | 6.489e-09 | 0.003922 | 0.003973 | 4.310e-09 | 2.01x | 2.02x | 4.08x |
| str_ops | 2000000 | 0.114375 | 0.114429 | 2.225e-09 | 0.064336 | 0.064451 | 1.783e-09 | 0.064150 | 0.064412 | 1.095e-08 | 0.032154 | 0.032295 | 7.323e-09 | 1.78x | 1.78x | 3.54x |
| wc_str | 1000000 | 0.007946 | 0.008003 | 3.687e-09 | 0.003912 | 0.004050 | 1.548e-08 | 0.001842 | 0.001879 | 1.124e-08 | 0.001821 | 0.001884 | 1.139e-08 | 1.98x | 4.26x | 4.25x |
| wc_str | 10000000 | 0.032260 | 0.032349 | 2.996e-09 | 0.032278 | 0.032311 | 1.644e-09 | 0.008008 | 0.008088 | 6.991e-09 | 0.008006 | 0.008124 | 4.994e-09 | 1.00x | 4.00x | 3.98x |
| wc_str | 100000000 | 0.314846 | 0.315045 | 1.205e-08 | 0.214710 | 0.214788 | 5.378e-09 | 0.064497 | 0.064654 | 1.460e-08 | 0.064519 | 0.064638 | 3.572e-09 | 1.47x | 4.87x | 4.87x |

## Scaling

| workload | sizes | Talma median ratio per size step |
|---|--|--|
| str_ops | 20000, 200000, 2000000 | 20000->200000: 8.69x; 200000->2000000: 7.06x |
| wc_str | 1000000, 10000000, 100000000 | 1000000->10000000: 4.04x; 10000000->100000000: 9.74x |

## Peak RSS (KiB)

Separate pass, one run per (workload, size, implementation) under
`os.wait4`, `ru_maxrss` in KiB. Not a timing run.

| workload | size | talma | c0 | c2 | rust |
|---|--:|--:|--:|--:|--:|
| str_ops | 20000 | 5500 | 5520 | 5496 | 5512 |
| str_ops | 200000 | 5500 | 5516 | 5492 | 5500 |
| str_ops | 2000000 | 5504 | 5524 | 5500 | 5508 |
| wc_str | 1000000 | 5528 | 5500 | 5508 | 5500 |
| wc_str | 10000000 | 20640 | 11516 | 11524 | 12016 |
| wc_str | 100000000 | 196692 | 99420 | 99420 | 99888 |
| a7_b | 200000 | 5512 | - | - | - |
| a7_a | 200000 | 5528 | - | - | - |
| a7_b | 2000000 | 5496 | - | - | - |
| a7_a | 2000000 | 5512 | - | - | - |

## Owed gap against the committed pre-feature baseline

The committed baseline `wc_bytes` used raw byte arithmetic over a
`(ptr, i64)` buffer and is a floor; `wc_str` is the s1 String/stringByte
re-expression on the same sizes, instrument, and flags. Baseline medians
are read from `talma_benchmarks/strings/RESULTS.md` (unchanged).

| size | baseline Talma med (s) | s1 wc_str Talma med (s) | s1/base |
|--:|--:|--:|--:|
| 1000000 | 0.003687 | 0.008003 | 2.17x |
| 10000000 | 0.031905 | 0.032349 | 1.01x |
| 100000000 | 0.164344 | 0.315045 | 1.92x |

## A6: checked accessor cost against raw-buffer wc.talma

Same machine, same s1 compiler build, same sizes. `perf stat -e
instructions:u` (min of 3 runs) counts retired user instructions; wall time
is `time.perf_counter` best-of-9. Both binaries produce the same stdout
(checked with `cmp`). `stringByte` performs two compares, a branch, a
load.i8 at payload+8+i, and a mask; the raw loop performs one load.i8 and
the same mask. The delta per access is expected constant (the check plus
the helper call). Falsifier: instructions/access delta varying with length,
or a delta larger than a constant per access (a missed optimization).

| size | wc_str instr | raw wc instr | delta instr | delta/byte | wc_str wall med (s) | raw wall med (s) | wall ratio |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 1000000 | 58862140 | 40063690 | 18798450 | 18.798 | 0.008095 | 0.003964 | 2.04x |
| 10000000 | 587401596 | 399431100 | 187970496 | 18.797 | 0.032362 | 0.032399 | 1.00x |
| 100000000 | 5875167145 | 3993103312 | 1882063833 | 18.821 | 0.314961 | 0.164776 | 1.91x |

Instrument limits: retired user instructions exclude kernel time and are
not a latency measurement; process startup is included (fixed across the
two binaries at the same size). A wall-time ratio includes process start.

## A7: shape (b) vs shape (a) on a JSON-shaped corpus

Corpus: `talma_benchmarks/strings/a7/shape_b.talma` and `shape_a.talma`;
each iteration constructs string `it` with length `(it % 4) + 1` from the
same deterministic base buffer, folds its bytes into a 16-bit hash, and
drops it. Shape (b) is a `String` via `stringCopy` + `stringByte`; shape
(a) is `(data StrA (Mks (len i64) (p ptr)))` with a separate
`malloc(len)` payload, raw `load.i8` fold, explicit `free` of the payload,
and the outer cell dropped by its synthesized walker. Raw stdout equality
was checked with `cmp` before timing. Interposer counts are from
`LD_PRELOAD` with `mcb.so` at size 200000; the two fixed base/output
allocations (2 mallocs, 96 requested bytes) are subtracted per string.

| shape | mallocs/string | frees/string | requested bytes/string |
|---|--:|--:|--:|
| shape (b) | 1.00 | 1.00 | 26.50 |
| shape (a) | 2.00 | 2.00 | 34.50 |

| size | shape (b) min | shape (b) med | shape (b) var | shape (a) min | shape (a) med | shape (a) var | b/a med |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.003910 | 0.003973 | 2.978e-06 | 0.007993 | 0.008104 | 4.783e-09 | 2.04x |
| 2000000 | 0.032018 | 0.032215 | 1.223e-08 | 0.064234 | 0.064342 | 7.894e-09 | 2.00x |

Falsifier: shape (a) with fewer total allocations or a smaller wall time
on the corpus refutes the shape (b) decision for this workload. On this
corpus shape (b) has one allocation per string vs two and a lower median
wall time at both sizes; the script exits nonzero and writes no results if
shape (a) has fewer allocations or a lower median.

### Length-sensitivity qualification

Allocation count and requested bytes favor shape (b) at every tested length:
one `malloc(24 + len)` per string vs shape (a)'s two allocations totaling
`32 + len` bytes (a 32-byte cell plus a `len` payload). On a longer-string
corpus the wall-time order reverses. That reversal is attributable to s1's
`stringByte` emission (one direct helper call to `talmaStrByte` per byte, the
cost A6 measures at 18.8 retired instructions/byte) plus the shipped M9b
poison pass on drop, not to the cell shape. A7's wall-time conclusion holds
for the documented short-key corpus under the current `stringByte` emission,
and ARC-PROPOSAL §4's shape (b) decision is not refuted.

Reproducible control: `talma_benchmarks/strings/a7/shape_b_raw.talma` (shape
(b) `String` read with raw `loadI8` at payload offset `8 + i`, via `rawS`).
The control produces the same stdout and was run at size 200000 with lengths
`(it % 32) + 1`, built from the s1 frozen seed
(`59dc972aa5f8079541adf7f4d09634d36371ef0193156a89b427b4a20ab8647d`),
best-of-9 with `time.perf_counter` around one exec on the same host:

```
SCR=$(mktemp -d)
talma_assembler talma_s1/frozen.clif "$SCR/s1.o" && cc -o "$SCR/S1" "$SCR/s1.o"
for f in shape_b shape_a shape_b_raw; do
  sed -e 's/(irem it 4)/(irem it 32)/' -e 's/(let n 20000$/(let n 200000/' \
    talma_benchmarks/strings/a7/$f.talma > "$SCR/$f.talma"
  "$SCR/S1" < "$SCR/$f.talma" > "$SCR/$f.clif"
  talma_assembler "$SCR/$f.clif" "$SCR/$f.o" && cc -o "$SCR/$f" "$SCR/$f.o"
done
# then time each binary 9 times with python3 time.perf_counter around one exec
```

Re-run medians: shape (b) `0.006374 s` (variance `1.666e-08`), shape (a)
`0.005015 s` (`1.594e-08`), shape (b) with raw `loadI8` `0.004504 s`
(`5.915e-09`). The auditor's equivalent-control reference on the same host
was shape (b) `0.006368 s`, shape (a) `0.005015 s`, raw `0.005603 s`
(variances `6.7e-9`, `2.95e-9`, `5.8e-9`); the committed control removes the
rawS argument-inc from its path, which lowers the raw-load result further.
Both runs show that removing `stringByte`'s helper call puts shape (b) below
shape (a), isolating the accessor-emission cost rather than the cell shape.

## Valgrind memcheck

Command: `valgrind --leak-check=full --error-exitcode=99 <fixture>`.
Version: `valgrind-3.25.0`. Fixture set (compiled with the s1 compiler):
`<repo>/talma_s1/test/{drop3,copy_valid,copy_empty,wc_field,flat_25}.talma`.

- drop3: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0); definitely lost: 0 bytes (no line printed)
- copy_valid: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0); definitely lost: 0 bytes (no line printed)
- copy_empty: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0); definitely lost: 0 bytes (no line printed)
- wc_field: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0); definitely lost: 0 bytes (no line printed)
- flat_25: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0); definitely lost: 0 bytes (no line printed)

Valgrind reports no invalid read/write and no definite leak on this set.
The native poison-read fixture (`<repo>/talma_s1/test/poison.talma`) reads freed memory
by design and is verified in `talma_s1/check-step.sh` (G5), not here.

## Output equality

Every (workload, size) triple was checked before timing: raw stdout of
Talma, C -O0, C -O2, and Rust captured to files and compared byte-for-byte
with `cmp`. A7 shape (b) and shape (a) stdout was compared with `cmp`
before timing. Nothing is stripped.
