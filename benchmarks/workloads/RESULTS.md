# Tool-shaped benchmark workloads (fresh talma_k31 tree rerun)

## At a glance

Fresh `talma_k31` tree rerun: these values were measured on the merged `talma_k31` tree with seed `tiers/talma_k31/frozen.clif` (1360293 bytes, sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`), not on the `talma_k39` or `talma_k38` seed. No later workload rerun through `talma_k39` exists; `talma_k38` and `talma_k39` changed loader cleanup only and no translation rule. The preserved `talma_k4` pre-tool baseline is recorded below under `## Historical talma_k4 pre-tool baseline` as historical evidence and is not current.

Single-host, single-session measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians; output equality was checked byte-for-byte with `cmp` before timing. No timing threshold is asserted and no phase-2 tool claim is made.

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.163000 | 0.230706 | 0.091872 | 0.199014 | 0.71x | 1.77x | 0.82x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.011635 | 0.009574 | 0.009519 | 0.011217 | 1.22x | 1.22x | 1.04x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.140291 | 0.243468 | 0.070694 | 0.049986 | 0.58x | 1.98x | 2.81x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.087715 | 0.167210 | 0.090939 | 0.098550 | 0.52x | 0.96x | 0.89x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.192703 | 0.399987 | 0.258271 | 0.261001 | 0.48x | 0.75x | 0.74x | byte-equal (`cmp` exit 0) |

## Conditions

| item | value |
|---|---|
| host | hakim-linux |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| gcc | gcc (Solus) 15.2.1 20260604 |
| rustc | rustc 1.99.1 (58cf8f9c3 2026-10-13) |
| python | 3.14.11 |
| seed | `tiers/talma_k31/frozen.clif` (1360293 bytes, sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`) |
| measured tree | merged `talma_k31` tree; fresh k31 rerun recorded in `talma_k39` with no compiler source or seed change |
| compiler build | `talma_assembler <seed> child.o; cc -o child_compiler child.o` |
| best-of | N=9 |
| warm-up | 1 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32 GB vmem (`RLIMIT_AS`, 32000000000 bytes) |
| compile cap | 4 GB vmem (`RLIMIT_AS`, 4000000000 bytes) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one process lifecycle with a blocking `Popen` wait and 60 s watchdog kill, no timeout polling; one warm-up and N=9 timed runs |
| quiet check | machine quiet at start (no process above 5% CPU) |
| instrument floor | 0.000823 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |

Workload sizes:

| workload | sizes | unit |
|---|---|---|
| literal_search | 16000000, 64000000, 256000000 | buffer bytes |
| dir_walk | 1024, 4096, 16384 | generated files |
| json_filter | 100000, 400000, 1600000 | JSON records |
| expr_interp | 500000, 2000000, 8000000 | 8-instruction groups |
| sort_map | 200000, 800000, 3200000 | i64 elements |

Source paths:

| workload | Talma | C | Rust |
|---|---|---|---|
| literal_search | `benchmarks/workloads/literal_search/literal_search.talma` | `benchmarks/workloads/literal_search/literal_search.c` | `benchmarks/workloads/literal_search/literal_search.rs` |
| dir_walk | `benchmarks/workloads/dir_walk/dir_walk.talma` | `benchmarks/workloads/dir_walk/dir_walk.c` | `benchmarks/workloads/dir_walk/dir_walk.rs` |
| json_filter | `benchmarks/workloads/json_filter/json_filter.talma` | `benchmarks/workloads/json_filter/json_filter.c` | `benchmarks/workloads/json_filter/json_filter.rs` |
| expr_interp | `benchmarks/workloads/expr_interp/expr_interp.talma` | `benchmarks/workloads/expr_interp/expr_interp.c` | `benchmarks/workloads/expr_interp/expr_interp.rs` |
| sort_map | `benchmarks/workloads/sort_map/sort_map.talma` | `benchmarks/workloads/sort_map/sort_map.c` | `benchmarks/workloads/sort_map/sort_map.rs` |

## Results per workload

Times are in seconds. Each cell reports the minimum, median, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

### literal_search

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.011076 | 0.011782 | 1.275e-07 | 0.014795 | 0.015263 | 1.207e-07 | 0.006391 | 0.006832 | 7.270e-08 | 0.013252 | 0.013578 | 2.929e-08 | 0.77x | 1.72x | 0.87x |
| 64000000 | 0.041259 | 0.042790 | 1.637e-06 | 0.056766 | 0.057873 | 1.120e-06 | 0.022719 | 0.023839 | 3.460e-07 | 0.049334 | 0.050760 | 4.230e-07 | 0.74x | 1.79x | 0.84x |
| 256000000 | 0.159809 | 0.163000 | 4.065e-06 | 0.221643 | 0.230706 | 1.959e-05 | 0.091669 | 0.091872 | 1.303e-06 | 0.197671 | 0.199014 | 6.944e-07 | 0.71x | 1.77x | 0.82x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

### dir_walk

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.001549 | 0.001616 | 8.776e-09 | 0.001478 | 0.001527 | 2.523e-09 | 0.001405 | 0.001476 | 8.420e-09 | 0.001563 | 0.001643 | 3.628e-09 | 1.06x | 1.09x | 0.98x |
| 4096 | 0.003487 | 0.003508 | 3.265e-09 | 0.002971 | 0.003064 | 4.602e-09 | 0.003035 | 0.003082 | 9.511e-09 | 0.003466 | 0.003515 | 3.208e-08 | 1.14x | 1.14x | 1.00x |
| 16384 | 0.011274 | 0.011635 | 3.483e-07 | 0.009458 | 0.009574 | 6.058e-08 | 0.009345 | 0.009519 | 4.337e-08 | 0.010949 | 0.011217 | 4.894e-08 | 1.22x | 1.22x | 1.04x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

### json_filter

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.009046 | 0.009240 | 3.300e-08 | 0.015513 | 0.015657 | 4.955e-08 | 0.004941 | 0.005004 | 1.211e-08 | 0.003776 | 0.003806 | 3.328e-09 | 0.59x | 1.85x | 2.43x |
| 400000 | 0.034404 | 0.035134 | 2.726e-07 | 0.061068 | 0.061834 | 2.162e-07 | 0.017589 | 0.018357 | 1.669e-07 | 0.012763 | 0.013134 | 1.160e-07 | 0.57x | 1.91x | 2.68x |
| 1600000 | 0.137852 | 0.140291 | 2.478e-06 | 0.242257 | 0.243468 | 1.895e-06 | 0.070097 | 0.070694 | 2.024e-07 | 0.049711 | 0.049986 | 8.097e-08 | 0.58x | 1.98x | 2.81x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

### expr_interp

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.005703 | 0.006025 | 1.279e-07 | 0.010903 | 0.011183 | 1.434e-07 | 0.005775 | 0.006081 | 6.652e-08 | 0.006397 | 0.006562 | 2.835e-08 | 0.54x | 0.99x | 0.92x |
| 2000000 | 0.021310 | 0.022199 | 8.153e-07 | 0.041050 | 0.042341 | 4.423e-07 | 0.021166 | 0.022709 | 4.635e-07 | 0.023321 | 0.024729 | 6.778e-07 | 0.52x | 0.98x | 0.90x |
| 8000000 | 0.086597 | 0.087715 | 4.790e-07 | 0.166123 | 0.167210 | 5.291e-07 | 0.088429 | 0.090939 | 1.073e-06 | 0.097898 | 0.098550 | 1.272e-06 | 0.52x | 0.96x | 0.89x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

### sort_map

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.008088 | 0.008549 | 1.660e-07 | 0.020415 | 0.020669 | 5.953e-08 | 0.013052 | 0.013463 | 4.459e-08 | 0.012847 | 0.013329 | 7.081e-08 | 0.41x | 0.63x | 0.64x |
| 800000 | 0.036653 | 0.039636 | 1.680e-06 | 0.086730 | 0.087046 | 1.644e-06 | 0.055684 | 0.056208 | 6.129e-07 | 0.055574 | 0.056385 | 2.774e-07 | 0.46x | 0.71x | 0.70x |
| 3200000 | 0.180745 | 0.192703 | 2.474e-05 | 0.397180 | 0.399987 | 2.082e-05 | 0.253338 | 0.258271 | 1.111e-05 | 0.256430 | 0.261001 | 5.191e-06 | 0.48x | 0.75x | 0.74x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

## Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.63x; 64000000->256000000: 3.81x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.17x; 4096->16384: 3.32x. Linear in visited directory entries and files: one opendir/readdir/stat pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 3.80x; 400000->1600000: 3.99x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.68x; 2000000->8000000: 3.95x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.64x; 800000->3200000: 4.86x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

## Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 252056 | 252060 | 252064 |
| dir_walk | 16384 | 16492 | 16492 | 16492 | 16492 |
| json_filter | 1600000 | 107300 | 107792 | 107796 | 108104 |
| expr_interp | 8000000 | 501500 | 502000 | 502000 | 502372 |
| sort_map | 3200000 | 26508 | 27000 | 27056 | 27300 |

## Output equality

Every workload and size was checked before timing: raw stdout of Talma, C-O0, C-O2, and Rust was captured into files and compared byte-for-byte with `cmp` (Talma vs each of the three peers). A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

## Coverage and no-trigger decisions

| tool-shaped workload | coverage decision |
|---|---|
| Byte or word count over a buffer | Covered by existing `benchmarks/strings/wc_bytes/` (`wc.talma`, `wc.talma` String path `wc_str.talma`); no duplicate created. |
| String building and formatting | Covered by existing `benchmarks/strings/build_fmt/` (baseline and s4) and `benchmarks/strings/format_ops/`; `str_ops/`, `json_escape_ops/`, and `utf8_ops/` provide existing string coverage. No duplicate created. |
| Literal search over a large buffer | New `benchmarks/workloads/literal_search/`. |
| Directory walk with size sum | New `benchmarks/workloads/dir_walk/`. |
| JSON parse and filter | New `benchmarks/workloads/json_filter/`; `benchmarks/strings/json_escape_ops/` covers escape parsing/joining and is not duplicated. |
| Expression interpreter loop | New `benchmarks/workloads/expr_interp/`. |
| Sort and map churn | New `benchmarks/workloads/sort_map/`; raw-array sort workload, not the `F004` map/set comparison (`F004` remains `talma_k5` scope). |

The five historical workloads named in `docs/PERFORMANCE_DISCIPLINE.md` (`list churn`, `fib`, `scalar loop`, `build+fold`, `large live set`) are not recreated in this tier; their measurements and sources remain in retained tier records (`tiers/talma_tier17`, `tiers/talma_tier21`, `tiers/talma_tier22`, `tiers/talma_tier23`, and `archive/arcs/talma_probe_churn/`).

No phase-2 tool (`bdu`, `bfd`, `bjq`, `bgrep`) is implemented. These are pre-tool candidate benchmark workloads under the named-tool-need rule, not phase-2 comparison results and not claims of completed tools.

`F037` and `F051` closure evidence: this corpus, `benchmarks/workloads/README.md`, `benchmarks/workloads/RESULTS.md`, `benchmarks/workloads/run.sh`, the five workload source directories, the gate arms `K4b` and `K4c`, and `current/FREEZE_READINESS.md`. `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074` remain `talma_k5` scope and are not closed here.

## Instrument limits

- Timing includes process start and cannot separate generation, parsing, scanning, or transformation phases, nor user from system time.
- The empty-process floor is an empty C process under the same timing instrument; smallest rows can be floor-influenced.
- Peak RSS includes loader/runtime and has no phase attribution.
- Directory walk is filesystem and page-cache sensitive; repeated timed runs absorb tree metadata in cache after the warm-up, and the measurement includes opendir/readdir/stat calls. Each `statPath` call returns a one-cell `Stat` value (recorded `F008`/`F029` observation); this workload does not close `F008` or `F029`.
- `perf` and Valgrind are not used for the baseline timing claim in this record; the measurement uses `python3 time.perf_counter` and `os.fork`/`os.wait4` `ru_maxrss` only.
- The JSON, bytecode, and buffer generators run in the measured process and are linear in the input size; the measurement includes generation time.
- Single-host, single-session, one warm-up and N=9 timed runs; ratios use medians and are rounded to two decimals.

## Non-claims

- No timing threshold or pass/fail timing rule is asserted in this record, the runner, or CI.
- No performance claim is made beyond the recorded measurements and their conditions.
- No phase-2 tool, general JSON library, or new language/library feature is implemented or claimed.
- No closure is claimed for `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, or `F074`; those remain `talma_k5` scope.
- This is a pre-tool candidate corpus under the named-tool-need rule, not a phase-2 tool comparison result.

## Extended dir_walk N=21

Extended `dir_walk` measurement on the merged `talma_k31` tree with seed `tiers/talma_k31/frozen.clif` (1360293 bytes, sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`). Conditions: host `hakim-linux`, kernel `Linux 7.3.8-378.current`, cpu `AMD Ryzen 9 9950X3D 16-Core Processor`, cores 32, distro `Solus 4.9 Serenity`; python `3.14.11`, gcc `gcc (Solus) 15.2.1 20260604`, rustc `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; workload source `benchmarks/workloads/dir_walk/dir_walk.talma`, compiled CLIF 65593 bytes sha256 `0cc99241f5ba5f60640d0b6a19e7d24f233594763df613e4bf585c656af30b27`; files 16384, N=21, warm-up 1, quiet host check, caps 4 GB compile vmem and 32 GB run vmem with 60 s per process, and output `16384 40 802777` byte-equal with `cmp` exit 0 before timing.

| impl | min (s) | median (s) | max (s) | variance (s^2) | peak RSS (KiB) |
|---|---:|---:|---:|---:|---:|
| talma | 0.011099 | 0.011309 | 0.012926 | 2.067e-07 | 15764 |
| c0 | 0.009310 | 0.009567 | 0.010255 | 7.060e-08 | 15764 |
| c2 | 0.009241 | 0.009406 | 0.011529 | 2.627e-07 | 15764 |
| rust | 0.010784 | 0.010974 | 0.011645 | 3.845e-08 | 15764 |

Ratios: T/C-O0 1.18x, T/C-O2 1.20x, T/Rust 1.03x. Empty-process floor: min 0.000814 s, median 0.000827 s, max 0.000915 s, variance 5.478e-10 s^2. Floor separation: Talma median divided by floor median is 13.67x and divided by floor min is 13.90x. `T-D1`, `T-D2`, and `T-D3` remain met under the recorded targets; no target is altered and no timing threshold is asserted.

## Target outcomes under the unchanged protocol

`T-W1` met at 0.163000 s with T/C-O2 1.77x and T/Rust 0.82x; `T-W2` met at 0.011635 s with T/C-O2 1.22x and T/Rust 1.04x; `T-W3` not met at 0.140291 s with ratios 1.98x/2.81x; `T-W4` met at 0.087715 s with T/C-O2 0.96x and T/Rust 0.89x; `T-W5` met at 0.192703 s with T/C-O2 0.75x and T/Rust 0.74x; `T-D1` met at N=21 median 0.011309 s; `T-D2` met at T/C-O2 1.20x and T/Rust 1.03x; `T-D3` met at 13.67x floor median and 13.90x floor min; `T-C3` not met; `T-C4` stays dropped. `T-W1` and `T-W2` remain met under their recorded thresholds while trailing C-O2 at 1.77x and 1.22x; `T-W4` and `T-W5` beat C-O2 at 0.96x and 0.75x. No new target is marked met, no target is changed, no timing threshold is added, and no CI timing assertion is added. `OUTCOME T-C3=not met`.

## Historical talma_k4 pre-tool baseline

Historical record, not current. These are the talma_k4 pre-tool baseline values measured with seed `current/frozen.clif` (1275431 bytes, sha256 `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`); they are preserved as historical evidence, including `F037` and `F051` closure evidence, and are not current.


### Historical k4 At a glance

Single-host, single-session measurements with one warm-up and N=9 timed runs per workload, size, and implementation. Ratios use medians; output equality was checked byte-for-byte with `cmp` before timing. No timing threshold is asserted and no phase-2 tool claim is made.

| workload | largest size | Talma med (s) | C-O0 med (s) | C-O2 med (s) | Rust med (s) | T/C-O0 | T/C-O2 | T/Rust | output equality |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| literal_search | 256000000 (buffer bytes) | 0.415021 | 0.264815 | 0.114751 | 0.214980 | 1.57x | 3.62x | 1.93x | byte-equal (`cmp` exit 0) |
| dir_walk | 16384 (generated files) | 0.032148 | 0.016122 | 0.016053 | 0.016100 | 1.99x | 2.00x | 2.00x | byte-equal (`cmp` exit 0) |
| json_filter | 1600000 (JSON records) | 0.264744 | 0.264793 | 0.114508 | 0.064543 | 1.00x | 2.31x | 4.10x | byte-equal (`cmp` exit 0) |
| expr_interp | 8000000 (8-instruction groups) | 0.164724 | 0.214912 | 0.114807 | 0.114839 | 0.77x | 1.43x | 1.43x | byte-equal (`cmp` exit 0) |
| sort_map | 3200000 (i64 elements) | 0.314836 | 0.414935 | 0.264699 | 0.264718 | 0.76x | 1.19x | 1.19x | byte-equal (`cmp` exit 0) |

### Historical k4 Conditions

| item | value |
|---|---|
| host | hakim-linux |
| cpu | AMD Ryzen 9 9950X3D 16-Core Processor |
| cores | 32 |
| kernel | Linux 7.3.8-378.current |
| distro | Solus 4.9 Serenity |
| gcc | gcc (Solus) 15.2.1 20260604 |
| rustc | rustc 1.99.1 (58cf8f9c3 2026-10-13) |
| python | 3.14.11 |
| seed | `current/frozen.clif` (1275431 bytes, sha256 `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`) |
| compiler build | `talma_assembler <seed> child.o; cc -o child_compiler child.o` |
| best-of | N=9 |
| warm-up | 1 |
| C flags | `-O0`, `-O2` |
| Rust flags | `-O` |
| benchmark run cap | 32 GB vmem (`RLIMIT_AS`, 32000000000 bytes) |
| compile cap | 4 GB vmem (`RLIMIT_AS`, 4000000000 bytes) |
| benchmark time cap | 60 s per process (`RLIMIT_CPU` and wall timeout) |
| timing instrument | `python3 time.perf_counter` around one exec, one warm-up and N=9 timed runs |
| quiet check | machine quiet at start (no process above 5% CPU) |
| instrument floor | 0.001700 s (empty C process, best of 9) |
| peak RSS instrument | separate `os.fork`/`os.wait4` pass, `ru_maxrss` (KiB) |
| output equality | raw stdout of Talma, C-O0, C-O2, and Rust compared with `cmp` before timing |
| workload root | `benchmarks/workloads` |

Workload sizes:

| workload | sizes | unit |
|---|---|---|
| literal_search | 16000000, 64000000, 256000000 | buffer bytes |
| dir_walk | 1024, 4096, 16384 | generated files |
| json_filter | 100000, 400000, 1600000 | JSON records |
| expr_interp | 500000, 2000000, 8000000 | 8-instruction groups |
| sort_map | 200000, 800000, 3200000 | i64 elements |

Source paths:

| workload | Talma | C | Rust |
|---|---|---|---|
| literal_search | `benchmarks/workloads/literal_search/literal_search.talma` | `benchmarks/workloads/literal_search/literal_search.c` | `benchmarks/workloads/literal_search/literal_search.rs` |
| dir_walk | `benchmarks/workloads/dir_walk/dir_walk.talma` | `benchmarks/workloads/dir_walk/dir_walk.c` | `benchmarks/workloads/dir_walk/dir_walk.rs` |
| json_filter | `benchmarks/workloads/json_filter/json_filter.talma` | `benchmarks/workloads/json_filter/json_filter.c` | `benchmarks/workloads/json_filter/json_filter.rs` |
| expr_interp | `benchmarks/workloads/expr_interp/expr_interp.talma` | `benchmarks/workloads/expr_interp/expr_interp.c` | `benchmarks/workloads/expr_interp/expr_interp.rs` |
| sort_map | `benchmarks/workloads/sort_map/sort_map.talma` | `benchmarks/workloads/sort_map/sort_map.c` | `benchmarks/workloads/sort_map/sort_map.rs` |

### Historical k4 Results per workload

Times are in seconds. Each cell reports the minimum, median, and population variance (`statistics.pvariance`, dividing by 9) over the N=9 timed runs for that workload, size, and implementation. Ratio columns use medians.

#### Historical k4 literal_search

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 16000000 | 0.032100 | 0.032169 | 7.741e-10 | 0.015984 | 0.016013 | 2.638e-09 | 0.007916 | 0.007973 | 4.316e-09 | 0.016018 | 0.016109 | 2.658e-09 | 2.01x | 4.03x | 2.00x |
| 64000000 | 0.114415 | 0.114504 | 4.058e-09 | 0.064340 | 0.064483 | 4.866e-09 | 0.032165 | 0.032250 | 5.776e-09 | 0.064353 | 0.064416 | 4.654e-09 | 1.78x | 3.55x | 1.78x |
| 256000000 | 0.414795 | 0.415021 | 2.057e-08 | 0.264744 | 0.264815 | 1.687e-09 | 0.114548 | 0.114751 | 1.445e-08 | 0.214672 | 0.214980 | 1.760e-08 | 1.57x | 3.62x | 1.93x |

Output at each size: 16000000: `16000000 3907 123 31254480177`; 64000000: `64000000 15625 123 499969921875`; 256000000: `256000000 62500 123 7999879687500`

#### Historical k4 dir_walk

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1024 | 0.003839 | 0.003896 | 4.738e-09 | 0.001818 | 0.001847 | 1.417e-09 | 0.001804 | 0.001842 | 3.439e-09 | 0.001804 | 0.001818 | 1.363e-09 | 2.11x | 2.12x | 2.14x |
| 4096 | 0.007857 | 0.007925 | 1.063e-09 | 0.003844 | 0.003872 | 4.511e-10 | 0.003827 | 0.003868 | 3.764e-09 | 0.003844 | 0.003881 | 1.851e-10 | 2.05x | 2.05x | 2.04x |
| 16384 | 0.016142 | 0.032148 | 4.421e-05 | 0.016094 | 0.016122 | 5.407e-10 | 0.015945 | 0.016053 | 5.682e-09 | 0.015954 | 0.016100 | 3.127e-09 | 1.99x | 2.00x | 2.00x |

Output at each size: 1024: `1024 40 50200`; 4096: `4096 40 200677`; 16384: `16384 40 802777`

#### Historical k4 json_filter

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100000 | 0.015917 | 0.016012 | 6.716e-09 | 0.015945 | 0.016008 | 2.402e-09 | 0.007869 | 0.007936 | 1.707e-09 | 0.003861 | 0.003886 | 1.670e-06 | 1.00x | 2.02x | 4.12x |
| 400000 | 0.064337 | 0.064394 | 1.779e-09 | 0.064369 | 0.064438 | 1.620e-09 | 0.032179 | 0.032215 | 4.021e-09 | 0.015983 | 0.016097 | 6.809e-09 | 1.00x | 2.00x | 4.00x |
| 1600000 | 0.264707 | 0.264744 | 1.066e-08 | 0.264552 | 0.264793 | 1.434e-08 | 0.114446 | 0.114508 | 1.119e-08 | 0.064438 | 0.064543 | 2.593e-09 | 1.00x | 2.31x | 4.10x |

Output at each size: 100000: `9100 8082`; 400000: `36400 16383`; 1600000: `145600 39028`

#### Historical k4 expr_interp

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 500000 | 0.016008 | 0.016143 | 6.847e-09 | 0.016097 | 0.016160 | 2.472e-09 | 0.007919 | 0.007948 | 9.011e-10 | 0.007940 | 0.008038 | 3.173e-09 | 1.00x | 2.03x | 2.01x |
| 2000000 | 0.064346 | 0.064462 | 7.405e-09 | 0.064432 | 0.064517 | 8.159e-09 | 0.032320 | 0.032408 | 2.958e-09 | 0.032335 | 0.032419 | 5.399e-09 | 1.00x | 1.99x | 1.99x |
| 8000000 | 0.164547 | 0.164724 | 2.487e-04 | 0.214619 | 0.214912 | 1.771e-08 | 0.114580 | 0.114807 | 1.338e-08 | 0.114543 | 0.114839 | 1.735e-08 | 0.77x | 1.43x | 1.43x |

Output at each size: 500000: `4000001 53625`; 2000000: `16000001 62425`; 8000000: `64000001 29913`

#### Historical k4 sort_map

| size | Talma min | Talma med | Talma var | C-O0 min | C-O0 med | C-O0 var | C-O2 min | C-O2 med | C-O2 var | Rust min | Rust med | Rust var | T/C-O0 | T/C-O2 | T/Rust |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 200000 | 0.015875 | 0.016047 | 1.214e-08 | 0.032165 | 0.032201 | 9.319e-10 | 0.015962 | 0.016018 | 1.169e-09 | 0.015972 | 0.016096 | 2.880e-09 | 0.50x | 1.00x | 1.00x |
| 800000 | 0.063974 | 0.064344 | 1.871e-08 | 0.114207 | 0.114425 | 9.196e-09 | 0.064224 | 0.064287 | 6.261e-09 | 0.064249 | 0.064328 | 2.580e-09 | 0.56x | 1.00x | 1.00x |
| 3200000 | 0.314755 | 0.314836 | 3.426e-09 | 0.414865 | 0.414935 | 3.215e-09 | 0.264661 | 0.264699 | 5.374e-09 | 0.264668 | 0.264718 | 2.773e-09 | 0.76x | 1.19x | 1.19x |

Output at each size: 200000: `200000 6553549456 54816`; 800000: `800000 26214019037 7213`; 3200000: `3200000 104856099188 14716`

### Historical k4 Scaling

Three sizes per workload. The derived expectation and falsifier are stated per workload; the measured step ratios use Talma medians.

- `literal_search` (16000000, 64000000, 256000000): Talma median step ratios 16000000->64000000: 3.56x; 64000000->256000000: 3.62x. Linear in buffer bytes: generation, overlay, and the single naive scan touch each byte or offset a constant number of times (literal length 6). Falsifier: a measured Talma median step ratio materially above the size ratio within the measured regime.
- `dir_walk` (1024, 4096, 16384): Talma median step ratios 1024->4096: 2.03x; 4096->16384: 4.06x. Linear in visited directory entries and files: one opendir/readdir/stat pass per entry. Filesystem and page-cache sensitive. Falsifier: a measured Talma median step ratio materially above the file-count ratio within the measured regime.
- `json_filter` (100000, 400000, 1600000): Talma median step ratios 100000->400000: 4.02x; 400000->1600000: 4.11x. Linear in record count: generation writes a bounded-size record and the parser consumes each byte and field once. Falsifier: a measured Talma median step ratio materially above the record-count ratio within the measured regime.
- `expr_interp` (500000, 2000000, 8000000): Talma median step ratios 500000->2000000: 3.99x; 2000000->8000000: 2.56x. Linear in instruction count (8 instructions per group): generation writes constant work per word and the interpreter executes one pass with constant stack depth. Falsifier: a measured Talma median step ratio materially above the group-count ratio within the measured regime.
- `sort_map` (200000, 800000, 3200000): Talma median step ratios 200000->800000: 4.01x; 800000->3200000: 4.89x. O(n log n) for in-place heapsort plus O(n) map/fold; a 4x size step is expected to grow modestly above 4x because log n rises. Falsifier: a measured Talma median step ratio materially above the n log n prediction within the measured regime.

### Historical k4 Peak RSS

Separate `os.fork`/`os.wait4` pass recording `ru_maxrss` (KiB) at the largest size for each workload and implementation. Peak RSS includes the loader and runtime and has no phase attribution.

| workload | size | Talma (KiB) | C-O0 (KiB) | C-O2 (KiB) | Rust (KiB) |
|---|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 251508 | 252004 | 251756 | 252352 |
| dir_walk | 16384 | 16680 | 16680 | 16680 | 16680 |
| json_filter | 1600000 | 107300 | 107848 | 107860 | 108168 |
| expr_interp | 8000000 | 501500 | 501764 | 502008 | 502364 |
| sort_map | 3200000 | 26508 | 26760 | 26764 | 27348 |

### Historical k4 Output equality

Every workload and size was checked before timing: raw stdout of Talma, C-O0, C-O2, and Rust was captured into files and compared byte-for-byte with `cmp` (Talma vs each of the three peers). A mismatch fails the run before any timing. Directory-walk output is independent of the temporary tree path; the deterministic tree is generated by `benchmarks/workloads/run.sh`.

### Historical k4 Coverage and no-trigger decisions

| tool-shaped workload | coverage decision |
|---|---|
| Byte or word count over a buffer | Covered by existing `benchmarks/strings/wc_bytes/` (`wc.talma`, `wc.talma` String path `wc_str.talma`); no duplicate created. |
| String building and formatting | Covered by existing `benchmarks/strings/build_fmt/` (baseline and s4) and `benchmarks/strings/format_ops/`; `str_ops/`, `json_escape_ops/`, and `utf8_ops/` provide existing string coverage. No duplicate created. |
| Literal search over a large buffer | New `benchmarks/workloads/literal_search/`. |
| Directory walk with size sum | New `benchmarks/workloads/dir_walk/`. |
| JSON parse and filter | New `benchmarks/workloads/json_filter/`; `benchmarks/strings/json_escape_ops/` covers escape parsing/joining and is not duplicated. |
| Expression interpreter loop | New `benchmarks/workloads/expr_interp/`. |
| Sort and map churn | New `benchmarks/workloads/sort_map/`; raw-array sort workload, not the `F004` map/set comparison (`F004` remains `talma_k5` scope). |

The five historical workloads named in `docs/PERFORMANCE_DISCIPLINE.md` (`list churn`, `fib`, `scalar loop`, `build+fold`, `large live set`) are not recreated in this tier; their measurements and sources remain in retained tier records (`tiers/talma_tier17`, `tiers/talma_tier21`, `tiers/talma_tier22`, `tiers/talma_tier23`, and `archive/arcs/talma_probe_churn/`).

No phase-2 tool (`bdu`, `bfd`, `bjq`, `bgrep`) is implemented. These are pre-tool candidate benchmark workloads under the named-tool-need rule, not phase-2 comparison results and not claims of completed tools.

`F037` and `F051` closure evidence: this corpus, `benchmarks/workloads/README.md`, `benchmarks/workloads/RESULTS.md`, `benchmarks/workloads/run.sh`, the five workload source directories, the gate arms `K4b` and `K4c`, and `current/FREEZE_READINESS.md`. `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074` remain `talma_k5` scope and are not closed here.

### Historical k4 Instrument limits

- Timing includes process start and cannot separate generation, parsing, scanning, or transformation phases, nor user from system time.
- The empty-process floor is an empty C process under the same timing instrument; smallest rows can be floor-influenced.
- Peak RSS includes loader/runtime and has no phase attribution.
- Directory walk is filesystem and page-cache sensitive; repeated timed runs absorb tree metadata in cache after the warm-up, and the measurement includes opendir/readdir/stat calls. Each `statPath` call returns a one-cell `Stat` value (recorded `F008`/`F029` observation); this workload does not close `F008` or `F029`.
- `perf` and Valgrind are not used for the baseline timing claim in this record; the measurement uses `python3 time.perf_counter` and `os.fork`/`os.wait4` `ru_maxrss` only.
- The JSON, bytecode, and buffer generators run in the measured process and are linear in the input size; the measurement includes generation time.
- Single-host, single-session, one warm-up and N=9 timed runs; ratios use medians and are rounded to two decimals.

### Historical k4 Non-claims

- No timing threshold or pass/fail timing rule is asserted in this record, the runner, or CI.
- No performance claim is made beyond the recorded measurements and their conditions.
- No phase-2 tool, general JSON library, or new language/library feature is implemented or claimed.
- No closure is claimed for `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, or `F074`; those remain `talma_k5` scope.
- This is a pre-tool candidate corpus under the named-tool-need rule, not a phase-2 tool comparison result.

