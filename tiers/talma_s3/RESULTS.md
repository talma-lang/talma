# talma_s3 results

## Summary

Measured with the `talma_s3` compiler built from `talma_s3/frozen.clif`
(`904689` bytes, sha256
`00211c3af652f23d378b2db038266f6bc5f05babeb428888b5478be184394f60`):
`utf8_ops` at 200000, 2000000, and 20000000 input bytes and
`json_escape_ops` at 200000, 2000000, and 20000000 escapes, with the
`utf8_ops_raw` control, allocation observables, M9b drop observations, and
Valgrind memcheck; peer implementations are C (`-O0`, `-O2`) and Rust (`-O`).
Full tables and conditions are below.

| workload | size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| utf8_ops | 20000000 | 0.064218 | 0.064124 | 0.032077 | 0.032092 | 1.00x | 2.00x | 2.00x |
| json_escape_ops | 20000000 | 0.264468 | 0.364616 | 0.114318 | 0.164337 | 0.73x | 2.31x | 1.61x |

At 20000000 `utf8_ops` is 1.00x C-O0, 2.00x C-O2, and 2.00x Rust, and
`json_escape_ops` is 0.73x C-O0, 2.31x C-O2, and 1.61x Rust. The raw-decode
control records a constant 53.750 retired instructions per scalar delta and
a 1.00x raw/helper wall ratio at 20000000; the 20000000 peak RSS is 40356 KiB
for `utf8_ops` (peers 40416, 40420, 41164) and 118620 KiB for
`json_escape_ops` (peers 119192, 118940, 119508).

Caveats: the smallest rows can be floor-influenced; compare them with the
0.001585 s empty-process instrument floor before reading ratios. Timing
includes process start; the table is best-of-9 on one machine in one session;
ratios use medians; peak RSS, interposer, perf, and control passes are
separate from timing; and Valgrind cannot see RC imbalance.

Measured with the `talma_s3` compiler built from `<repo>/talma_s3/frozen.clif`
(`904689` bytes, sha256 `00211c3af652f23d378b2db038266f6bc5f05babeb428888b5478be184394f60`). `talma_s1/RESULTS.md`,
`talma_s2/RESULTS.md`, and `talma_benchmarks/strings/RESULTS.md` are unchanged.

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
| seed | `<repo>/talma_s3/frozen.clif` (904689 bytes, sha256 `00211c3af652f23d378b2db038266f6bc5f05babeb428888b5478be184394f60`) |
| compiler build | `talma_assembler <repo>/talma_s3/frozen.clif S3.o; cc -o S3 S3.o` |
| best-of | 9 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32000000000 bytes vmem (`RLIMIT_AS`, 32 GB) |
| compile cap | 4000000000 bytes vmem (`ulimit -v`, 4 GB) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one exec, best of 9 |
| quiet check | `machine quiet at start (no process above 5% CPU)` |
| instrument floor | 0.001585 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |

The timing instrument sees process start plus run and cannot separate user
from system time. Peak RSS is the kernel's maximum resident set including
loader/runtime and does not attribute RSS to a phase. The interposer counts
malloc/free calls and requested bytes; it cannot attribute a missing free to
a site or see an overread inside an allocation. Valgrind cannot see RC
imbalance; its slowdown bars timing claims. perf stat counts retired user
instructions; perf record samples hot sites and misses short phases.

Smallest-size rows can be floor-influenced: compare each median with the
reported instrument floor (0.001585 s) before reading ratios.

## Results (utf8_ops)

Sizes are input bytes; Talma source constant `n` substituted from 200000
to each size. Times in seconds; min, median, population variance over 9
runs; ratios use medians.

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.001512 | 0.001570 | 1.053e-09 | 0.001569 | 0.001582 | 1.044e-09 | 0.001565 | 0.001572 | 7.007e-10 | 0.001596 | 0.001623 | 3.540e-10 | 0.99x | 1.00x | 0.97x |
| 2000000 | 0.007698 | 0.007756 | 1.109e-09 | 0.007708 | 0.007770 | 2.634e-09 | 0.003662 | 0.003700 | 3.004e-09 | 0.003603 | 0.003687 | 2.954e-06 | 1.00x | 2.10x | 2.10x |
| 20000000 | 0.063903 | 0.064218 | 1.630e-08 | 0.063960 | 0.064124 | 7.838e-09 | 0.032027 | 0.032077 | 8.307e-10 | 0.031970 | 0.032092 | 3.572e-09 | 1.00x | 2.00x | 2.00x |

## Results (json_escape_ops)

Sizes are escape counts; each 5-escape pattern is 30 bytes (6 bytes/escape).
Times in seconds; min, median, population variance over 9 runs; ratios use medians.

| escapes | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.003631 | 0.003668 | 1.554e-09 | 0.007737 | 0.007833 | 3.562e-09 | 0.003686 | 0.003778 | 2.127e-09 | 0.003614 | 0.003656 | 1.363e-09 | 0.47x | 0.97x | 1.00x |
| 2000000 | 0.031890 | 0.031966 | 1.245e-09 | 0.064028 | 0.064072 | 1.597e-09 | 0.015757 | 0.015850 | 4.211e-09 | 0.015720 | 0.015808 | 6.881e-09 | 0.50x | 2.02x | 2.02x |
| 20000000 | 0.264337 | 0.264468 | 3.029e-09 | 0.364512 | 0.364616 | 2.517e-09 | 0.114162 | 0.114318 | 1.018e-08 | 0.164177 | 0.164337 | 6.025e-09 | 0.73x | 2.31x | 1.61x |

## Scaling

utf8_ops Talma median ratio per size step: 200000->2000000: 4.94x; 2000000->20000000: 8.28x
json_escape_ops Talma median ratio per size step: 200000->2000000: 8.71x; 2000000->20000000: 8.27x

## Raw decode control vs helper decode (A6/A7-style)

Both `utf8_ops` and `utf8_ops_raw` perform the same validation and
construction: `bytesValid` on the raw base buffer, then `stringCopyValid`
to build the String and free base. `utf8_ops` decodes with `utf8DecodeAt`
(direct `talmaUtf8DecodeAt` helper call per scalar); `utf8_ops_raw` decodes
with raw `loadI8` arithmetic on the String bytes and no s3 decode helper.
Validation and construction are therefore held fixed; the instruction delta
and wall ratio measure `utf8DecodeAt` helper-call emission against raw decode.
`perf stat -e instructions:u` is min of 3; wall is best-of-9. Output equality
checked with `cmp`. Falsifier: delta/scalar varying with input length.
Instrument limits: perf stat counts the full process including loader startup;
wall time includes process start and all work; neither isolates microarchitecture
effects.

The corpus pattern is 10 bytes / 4 scalars, so delta/scalar = delta/(n/10*4).

| size bytes | utf8_ops instr | raw instr | delta instr | delta/byte | delta/scalar | utf8_ops wall med (s) | raw wall med (s) | raw/helper wall |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 14634961 | 10334943 | 4300018 | 21.500 | 53.750 | 0.001601 | 0.001601 | 1.00x |
| 2000000 | 145130230 | 102130209 | 43000021 | 21.500 | 53.750 | 0.007758 | 0.007700 | 0.99x |
| 20000000 | 1450073676 | 1020073636 | 430000040 | 21.500 | 53.750 | 0.064131 | 0.064221 | 1.00x |

perf stat at largest utf8_ops size: `perf stat -e cycles,instructions,cache-misses,branch-misses -x, -o out -- utf8_ops` succeeded:

- cycles:u 265288719
- instructions:u 1450073692
- cache-misses:u 82737
- branch-misses:u 3918

perf record at largest size: unavailable on this host (Failure to open event 'cpu/cycles/Pu' on PMU 'cpu' which will be removed.)
Limits: perf stat counts the full process including loader startup; neither
perf instrument sees RC or heap correctness. perf record samples hot sites
and misses short phases.

## Peak RSS (KiB)

| workload | size | talma | c0 | c2 | rust |
|---|--:|--:|--:|--:|--:|
| utf8_ops | 200000 | 5528 | 5508 | 5512 | 5500 |
| utf8_ops | 2000000 | 5516 | 5500 | 5520 | 6028 |
| utf8_ops | 20000000 | 40356 | 40416 | 40420 | 41164 |
| json_escape_ops | 200000 | 5516 | 5508 | 5492 | 5516 |
| json_escape_ops | 2000000 | 13224 | 13480 | 13480 | 14036 |
| json_escape_ops | 20000000 | 118620 | 119192 | 118940 | 119508 |

## Allocation observables (interposer)

`LD_PRELOAD` interposer reports `M F LIVE BYTES` (malloc count, free count,
live count, requested bytes). Expected: u11_pure 0 0 0 0 (validation/
scalarLen/encode against static data); json_parse_only 0 0 0 0 (parse/
join library); u11_decode_pure 1 1 0 27 (literal String cell only, decode
adds none); u3_copy_ok 1 1 0 26 (one 24+2 String cell); utf8_ops and
utf8_ops_raw 3 3 0 400088 at n=200000 (base + String cell + 64-byte
output); json_escape_ops 3 3 0 1200068 at n=200000 escapes (base 1200000
+ out 4 + 64 output buffer).

| fixture | M F LIVE BYTES |
|---|---|
| u11_pure | 0 0 0 0 |
| u11_decode_pure | 1 1 0 27 |
| u3_copy_ok | 1 1 0 26 |
| json_parse_only | 0 0 0 0 |
| utf8_ops_200000 | 3 3 0 400088 |
| utf8_ops_raw_200000 | 3 3 0 400088 |
| json_escape_ops_200000 | 3 3 0 1200068 |

## M9b drop observations

Talma fixed-k loops at owner lengths 16/256/4096 (best-of-9 wall medians):
`view_drop_live` keeps the owner live while constructing/dropping views
(view own drop O(1)); `view_drop_last` drops the last owner reference each
iteration (includes O(n) stringCopy plus the shipped O(24+n) poison free,
so it does not isolate poison from copy). At n=16 and n=256 drop_last
medians are at or near the 0.001585 s instrument floor; n=4096 is above floor.

| n | drop_live min | drop_live med | drop_live var | drop_last min | drop_last med | drop_last var |
|--:|--:|--:|--:|--:|--:|--:|
| 16 | 0.003618 | 0.003695 | 1.428166e-09 | 0.001559 | 0.001597 | 1.207137e-09 |
| 256 | 0.003642 | 0.003673 | 7.379192e-09 | 0.001580 | 0.001588 | 5.465542e-10 |
| 4096 | 0.003647 | 0.003675 | 2.525834e-09 | 0.007711 | 0.007779 | 3.051355e-09 |

## Valgrind memcheck

Command: `valgrind --leak-check=full --error-exitcode=99 <fixture>`.
Version: `valgrind-3.25.0`. Fixture set: u1_valid, u12_trunc, u11_decode_pure,
u12_iter, u3_copy_ok, json_escape_s3 (spliced).

- u1_valid: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- u12_trunc: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- u11_decode_pure: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- u12_iter: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- u3_copy_ok: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
- json_escape_s3: ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)

Valgrind cannot see RC imbalance (the interposer and dec-below-zero traps
cover that) and its slowdown bars timing claims.

## Output equality

Every utf8_ops and json_escape_ops size was checked before timing: raw
stdout of Talma, C -O0, C -O2, and Rust compared byte-for-byte with `cmp`.
The raw control output matched utf8_ops at each size before timing.
