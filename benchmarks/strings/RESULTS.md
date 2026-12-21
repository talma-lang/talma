# Strings benchmark baseline (pre-feature, P1b compiler)

## Summary

Pre-feature baseline measured with the P1b compiler built from
`talma_p1b/frozen.clif` (`822138` bytes, sha256
`81a636103471fb6eb7342b1b4b08e33e9d1f2f66f2bcf0d6933e57d54c888a96`):
`wc_bytes` at 1000000, 10000000, and 100000000 bytes and `build_fmt` at
200000, 2000000, and 20000000 records, against C (`-O0`, `-O2`) and Rust
(`-O`) peers. Full tables, scaling, and limits are below.

| workload | size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| wc_bytes | 100000000 | 0.164344 | 0.214272 | 0.064260 | 0.064242 | 0.77x | 2.56x | 2.56x |
| build_fmt | 20000000 | 0.865435 | 0.965655 | 0.665102 | 0.615104 | 0.90x | 1.30x | 1.41x |

At the largest size the raw-buffer baseline is below C-O0 on both workloads
(0.77x on `wc_bytes`, 0.90x on `build_fmt`) and slower than C-O2 and Rust
on both.

Caveats: the 1000000 `wc_bytes` row is floor-influenced (the 0.001589 s
empty-process instrument floor is above the smallest peer minimum there at
0.9x the floor, and Talma's smallest minimum is 2.3x the floor); timing
includes process start; the table is
best-of-9 on one machine in one session; ratios use medians; this baseline
records no peak RSS or interposer pass (those measurements in later tiers use
separate passes); and Valgrind cannot see RC imbalance.

Two workloads from `docs/PERFORMANCE_DISCIPLINE.md` measured against the
current compiler `talma_p1b` (built from `talma_p1b/frozen.clif`).
No strings feature exists yet: the fixtures are written in P1b's
language using byte arithmetic over a `(ptr, i64)` buffer, which is what a
strings runtime would replace. This is the baseline the first strings tier
is measured against, not a claim about that tier.

## Conditions

| item | value |
|---|---|
| machine | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| C compiler | gcc (Solus) 15.2.1 20260604 |
| Rust compiler | rustc 1.93.0 (254b59607 2026-01-19) |
| best-of | 9 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32000000000 bytes vmem (`RLIMIT_AS`, 32 GB) |
| compile cap | 4000000000 bytes vmem (`ulimit -v`, 4 GB) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall-clock timeout) |
| timing instrument | `python3 time.perf_counter` around one exec, best of 9 |
| quiet check | `machine quiet at start (no process above 5% CPU)` |
| instrument floor | 0.001589 s (an empty C process, same instrument, best of 9) |

The timing instrument sees process start plus run and cannot separate user
from system time. It does not measure peak RSS; neither workload holds a
large live set, and neither allocates per record on the Talma side.

## Results

Times are in seconds. Each cell reports the minimum, median, and population
variance (`statistics.pvariance`, dividing by 9) over the 9 runs for that
(workload, size, implementation). The ratio columns and the scaling table use
the medians, not the minima: the minimum is the fastest observed mode and can
compare different modes at different sizes (the build_fmt 200000 row has a
bimodal distribution, visible in its variance). T/C-O0, T/C-O2, and T/Rust are
Talma's median divided by the peer's median.

| workload | size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| wc_bytes | 1000000 | 0.003582 | 0.003687 | 2.045e-09 | 0.003658 | 0.003699 | 2.098e-09 | 0.001610 | 0.001673 | 3.687e-09 | 0.001479 | 0.001603 | 3.555e-09 | 1.00x | 2.20x | 2.30x |
| wc_bytes | 10000000 | 0.031891 | 0.031905 | 4.577e-09 | 0.031822 | 0.031918 | 4.032e-09 | 0.007721 | 0.007747 | 6.894e-10 | 0.007703 | 0.007834 | 4.636e-09 | 1.00x | 4.12x | 4.07x |
| wc_bytes | 100000000 | 0.164174 | 0.164344 | 4.344e-04 | 0.214160 | 0.214272 | 7.003e-09 | 0.064078 | 0.064260 | 7.180e-09 | 0.064166 | 0.064242 | 1.330e-09 | 0.77x | 2.56x | 2.56x |
| build_fmt | 200000 | 0.007732 | 0.015772 | 1.643e-05 | 0.015828 | 0.015885 | 3.334e-09 | 0.007730 | 0.007786 | 2.717e-09 | 0.007700 | 0.007741 | 2.234e-09 | 0.99x | 2.03x | 2.04x |
| build_fmt | 2000000 | 0.114082 | 0.114241 | 5.360e-09 | 0.114150 | 0.114257 | 3.355e-09 | 0.064083 | 0.064138 | 1.946e-09 | 0.064073 | 0.064168 | 3.668e-09 | 1.00x | 1.78x | 1.78x |
| build_fmt | 20000000 | 0.865217 | 0.865435 | 1.242e-08 | 0.965510 | 0.965655 | 3.838e-09 | 0.665001 | 0.665102 | 9.744e-09 | 0.615056 | 0.615104 | 1.572e-09 | 0.90x | 1.30x | 1.41x |

## Scaling

Three sizes per workload. The derived expectation is linear in the size:
`wc_bytes` reads one byte per iteration and does one constant-time
separator test and counter update per byte; `build_fmt` appends a constant
number of bytes per record (two fixed tags, two decimal conversions bounded
by a small digit count at these sizes, and a newline) and runs one fold pass
over the produced bytes, so its cost is linear in the record count times a
constant. Falsifier: a measured time ratio materially above the size ratio
for a 10x size step (materially superlinear growth) within the measured
regime.

| workload | sizes | Talma median time ratio per size step |
|---|--|--|
| wc_bytes | 1000000, 10000000, 100000000 | 1000000->10000000: 8.65x; 10000000->100000000: 5.15x |
| build_fmt | 200000, 2000000, 20000000 | 200000->2000000: 7.24x; 2000000->20000000: 7.58x |

The instrument floor is 0.001589 s. The smallest measured run minimum across all four implementations is Rust on `wc_bytes` size 1000000 at 0.001479 s, 0.9x the floor; Talma's smallest minimum is `wc_bytes` size 1000000 at 0.003582 s, 2.3x the floor. Its 1000000->10000000 Talma median ratio is 8.65x for a 10x size step. Because process start plus run overhead is a material share of the 1000000 row at those margins (0.9x the floor on the fastest side and 2.3x on Talma's side), the cross-implementation comparison and the linear claim are qualified for that row: the ratio below 10x is consistent with a linear term plus fixed overhead, and the measurement at that size does not separate the two.
For the remaining rows, a measured Talma median ratio materially above the size ratio refutes the linear claim within the measured regime; a ratio below the size ratio is not evidence of superlinear growth, and this measurement does not identify whether it comes from fixed overhead, cache effects, or run-to-run variation without a profile.

## Output equality

Every (workload, size) triple was checked before any timing ran. The
script captures raw stdout of Talma, C -O0, C -O2, and Rust into files and
compares them byte-for-byte with `cmp` (Talma vs each of the three peers).
A mismatch fails the run before timing. Trailing newlines and every byte
are compared; nothing is stripped.

## What this baseline does not cover

- It does not measure a strings type, a bounds check, or a slice view:
  none exists at P1b.
- The Talma fixtures index with raw byte arithmetic and no bounds check,
  so the comparison understates the cost the first strings tier will add.
  The size of that addition is the number the tier owes.
- Allocation strategy is fixed on the Talma side (one `malloc`, fixed
  size). build_fmt's Rust peer grows a `Vec`, so that row compares a fixed
  buffer against a growing one.
