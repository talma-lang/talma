# Performance milestone

## Status and scope

This document restates the pre-application performance milestone from
`pre-cleanup:docs/PERFORMANCE_MILESTONE.md`. It keeps the target definitions,
protocol, instrument limits, and falsifiers. It does not start a downstream
application or add a compiler or runtime feature.

The root `BENCHMARKS.md` carries the current immediate-parent record for tier
`waist-bulk-specialize` (parent `tier/waist-field-hoist`, seed
`current/frozen.clif` 2,535,248 bytes, sha256
`c03eb7b5630392590bceab3236c73030d77e4121c14b89f04c5d5f97af1003b1`). The
quiet-host parent-mode N=9 workload session (quiet check passed, loadavg
1.41 0.86 0.80 1/2043 20849, empty-process floor 0.000974 s, as recorded in
`BENCHMARKS.md` workload Conditions) records raw largest-size medians `literal_search` 0.096936 s,
`dir_walk` 0.011057 s, `json_filter` 0.050904 s, `expr_interp` 0.080840 s,
`sort_map` 0.208649 s and safe medians 0.039166 s, 0.010665 s, 0.116927 s,
0.093719 s, 0.281421 s. The recorded pre-run `cpu0/scaling_cur_freq` snapshot
is 624.194 MHz, an anomalous idle scaling sample rather than a measured timing
frequency; the quiet check passed and the medians are not a peer-wide outlier,
but the S-W4 ahead 0.96x and S-W5 behind 1.07x wall labels remain provisional
pending a repeat on a quiet host at a normal operating frequency (owner: next
quiet-host workload record; trigger: a quiet host with normal CPU frequency).
Safe Talma vs safe Rust product outcomes are S-W1 ahead 0.46x, S-W2 ahead
0.86x, S-W3 behind 2.17x, S-W4 ahead 0.96x (provisional), and S-W5 behind 1.07x
(provisional); the C-reference rule gives T-W1/T-W2/T-W3 not met, T-W4 beat
both, T-W5 semi-met, S-W1 beat both, and S-W2/S-W3/S-W4/S-W5 not met; no target
is marked met. The earlier k39 record and the `checked-bulk-api`,
`borrow-rc-mutators`, and other tier records are retained below and in git
history as historical measurements under their recorded conditions. This
document does not run a benchmark or create a new measurement.

The current workload outcome labels for both profiles are:

| target | outcome | profile | recorded result |
|---|---|---|---|
| T-W1 | not met | raw | `literal_search` trails gcc C-O2, clang C-O2, and raw Rust |
| T-W2 | not met | raw | `dir_walk` trails gcc C-O2 and clang C-O2 |
| T-W3 | not met | raw | `json_filter` trails clang C-O2 and raw Rust while below gcc C-O2 |
| T-W4 | beat both | raw | `expr_interp` is strictly below both C toolchain medians and raw Rust |
| T-W5 | semi-met | raw | `sort_map` is below both C toolchain medians and trails raw Rust |
| S-W1 | beat both | safe | safe `literal_search` is below gcc C-O2, clang C-O2, and safe Rust (product outcome ahead 0.46x) |
| S-W2 | not met | safe | safe `dir_walk` trails gcc C-O2 and clang C-O2 while below safe Rust (product outcome ahead 0.86x) |
| S-W3 | not met | safe | safe `json_filter` trails gcc C-O2, clang C-O2, and safe Rust (product outcome behind 2.17x) |
| S-W4 | not met | safe | safe `expr_interp` trails gcc C-O2 and clang C-O2 while below safe Rust (product outcome ahead 0.96x; provisional pending quiet-host normal-frequency repeat) |
| S-W5 | not met | safe | safe `sort_map` trails safe Rust, gcc C-O2, and clang C-O2 (product outcome behind 1.07x; provisional pending quiet-host normal-frequency repeat) |

The workload peer contracts are:

- Raw profile (compiler diagnostic): the five workloads are raw unchecked
  kernels; all three languages bypass bounds checks; generation is included in
  timing. C peers use `gcc -O2` and `clang -O2` on the same C source; Rust uses
  `rustc -O` (opt-level 3); Talma uses raw pointers. Labels `T-W1`..`T-W5` use
  the three-way rule against `gcc -O2`, `clang -O2`, and raw Rust.
- Safe profile (product target): safe idiomatic Rust uses `Vec`, slices,
  iterators, and standard collections with `#![forbid(unsafe_code)]` in every
  safe Rust file; safe idiomatic Talma uses public stdlib/collections APIs with
  no `extern` allocator/write declarations, no `malloc`/`free`, no raw pointer
  arithmetic, and no hand-written `loadI8`/`storeI8`/`loadI64`/`storeI64`/
  `loadI32`/`storeI32` digit/scan/sort kernels. Stdlib internals may use
  `memcpy`/`memcmp` behind the checked `bufSetRangeFrom`/`bufRangeEq` bounds
  guards; workload sources must not call `memcpy`/`memcmp` directly or contain
  `unsafe`, raw pointer operations, `extern` allocation/write declarations,
  `malloc`/`free`, raw load/store kernels, or hidden slice-compare shortcuts.
  C peers are unchanged and shared with the raw profile. Safety tax is recorded
  as safe/raw median ratios. Labels `S-W1`..`S-W5` use the three-way rule
  against `gcc -O2`, `clang -O2`, and safe Rust.
- Both profiles use the same deterministic inputs, sizes, and byte-identical
  outputs, checked with `cmp` before timing: raw compares Talma-parent (parent
  mode), Talma, C-O0, C-O2 gcc, C-O2 clang, and raw Rust; safe compares safe
  Talma, safe Rust, raw Talma (and raw Talma-parent in parent mode), C-O0, C-O2
  gcc, C-O2 clang, and raw Rust (seven-way child-only or eight-way parent mode).
- No target is marked `met`. `beat both` means the Talma median is strictly
  below both C toolchain medians and the profile's Rust median; `semi-met`
  means strictly below both C toolchain medians but not below that Rust median;
  `not met` otherwise. Product `ahead`/`behind` uses strict safe Talma/safe Rust median ordering; `parity` is allowed only when a `parity band` condition is declared in workload Conditions before measurement.
- The raw contract claim is falsified by a recorded peer or source audit finding
  an unrecorded bounds check, library call, or algorithm difference, or by a
  claim without recorded conditions and output equality. The safe contract claim
  is falsified by a recorded audit finding an `unsafe`/raw-pointer/allocator
  kernel, a direct `memcpy`/`memcmp` call in a safe workload, a hidden
  slice-compare shortcut, or an algorithm/output difference, or by a safe output
  mismatch before timing. Guard-before-bulk ordering is checked by the source
  review of `collections/lib/std/buffer.talma`, the emitted-CLIF block-graph
  check, and the guard-removal mutation arm in the `checked-bulk` suite. The
  bounded file:line audit of all 10 safe sources is in
  `benchmarks/workloads/README.md`.

Current safe product outcomes against safe Rust use strict median ordering
with no declared parity band: S-W1 ahead 0.46x, S-W2 ahead 0.86x, S-W3 behind
2.17x, S-W4 ahead 0.96x (provisional), and S-W5 behind 1.07x (provisional); the
C-reference outcomes are T-W1/T-W2/T-W3 not met, T-W4 beat both, T-W5 semi-met,
S-W1 beat both, and S-W2/S-W3/S-W4/S-W5 not met. No target is marked met. There
is no timing threshold, CI timing assertion, or waiver. The labels describe the
current recorded quiet-host comparison and are not a new gate. The current `checked-bulk-api` record in `BENCHMARKS.md` uses the immediate
parent `tier/borrow-rc-mutators` with the same compiler source and seed, host
load `0.71 0.45 0.59 2/4598 1830`, CPU frequency `5491.025 MHz`, gcc `gcc
(Solus) 15.2.1 20260604`, clang `clang version 22.1.8 (Solus 22.1.8-141)`, and
rustc `rustc 1.99.1 (58cf8f9c3 2026-10-13)`. Raw outcomes: T-W1
`literal_search` child median 0.098314 s against gcc C-O2 0.093091 s (1.06x),
clang C-O2 0.067151 s (1.46x), and raw Rust 0.070176 s (1.40x); T-W2
`dir_walk` child median 0.010092 s against gcc C-O2 0.009895 s (1.02x), clang
C-O2 0.010084 s (1.00x), and raw Rust 0.011236 s (0.90x); T-W3 `json_filter`
child median 0.051180 s against gcc C-O2 0.070336 s (0.73x), clang C-O2
0.045006 s (1.14x), and raw Rust 0.043886 s (1.17x); T-W4 `expr_interp` child
median 0.082166 s against gcc C-O2 0.091586 s (0.90x), clang C-O2 0.090889 s
(0.90x), and raw Rust 0.092097 s (0.89x), beating all three; and T-W5
`sort_map` child median 0.213454 s against gcc C-O2 0.257533 s (0.83x), clang
C-O2 0.242122 s (0.88x), and raw Rust 0.163590 s (1.30x), trailing raw Rust.
Safe outcomes: S-W1 safe Talma median 0.356548 s against gcc C-O2 0.093091 s
(3.83x), clang C-O2 0.067151 s (5.31x), and safe Rust 0.084698 s (4.21x); S-W2
0.010437 s against gcc 0.009895 s (1.05x), clang 0.010084 s (1.04x), and safe
Rust 0.011472 s (0.91x); S-W3 `json_filter` 0.242340 s against gcc 0.070336 s
(3.45x), clang 0.045006 s (5.38x), and safe Rust 0.053947 s (4.49x), improved
from the parent safe median 0.353842 s; S-W4 0.361708 s against gcc 0.091586 s
(3.95x), clang 0.090889 s (3.98x), and safe Rust 0.097907 s (3.69x); and S-W5
0.815948 s against gcc 0.257533 s (3.17x), clang 0.242122 s (3.37x), and safe
Rust 0.261737 s (3.12x). Safety-tax ratios range Safe Talma/raw Talma 3.63x,
1.03x, 4.74x, 4.40x, 3.82x across the five workloads (1.03x to 4.74x) and Safe
Rust/raw Rust 1.21x, 1.02x, 1.23x, 1.06x, 1.60x (1.02x to 1.60x). The recorded
safe `json_filter` 100000 Callgrind preflight child is 494,172,045 Ir against
immediate parent 813,885,618 Ir (-319,713,573, -39.2824%), and is -84.90% from
the 3,271,588,363 experiment baseline (below the 610,909,503 standard value and
above the 350,590,160 with-inliner value); the residual gap is that
`bufSetRangeFrom`/`bufRangeEq` call non-noreturn `memcpy`/`memcmp` and stay
out-of-line under the current assembler inliner. No compiler or inliner change
is made. Open debt `F088` records the pre-existing alias-returning ownership
limitation in `tests/fixtures/borrow-rc/escape_alias.talma`. The historical
`safe-peers` and `borrow-rc-mutators` session paragraphs retained in
`BENCHMARKS.md` and git history are recorded history, not current gate inputs.
The milestone scope remains the five workloads at their largest sizes, the
compiler self-compile metrics, and the extended `dir_walk` measurement. The
workload sizes are 256000000 buffer bytes for `literal_search`, 16384 generated
files for `dir_walk`, 1600000 JSON records for `json_filter`, 8000000
8-instruction groups for `expr_interp`, and 3200000 `i64` elements for
`sort_map`.

Downstream `tadu`, `tafind`, `tajq`, and `tagrep` remain in separate repositories.
They start only after the performance milestone and a recorded external
toolchain contract. No downstream source is added here.

## Scope

In scope are the five workloads at their largest sizes, the compiler
self-compile metrics (median wall time, peak RSS, interposer malloc/free/live
and requested bytes, and the allocation-drop gap), and the extended `dir_walk`
measurement. The target definitions and falsifiers are retained from the
proposal; the preserved k39 values are measurements under their recorded
conditions.

Out of scope are compiler source, loader, seed, workload source, or benchmark
runner changes; new language primitives, libraries, or tools; downstream
application implementation; and any new performance improvement claim. This
documentation restoration changes no benchmark and runs no measurement.

## Non-claims

- No performance improvement is claimed by this document.
- No new primitive, tool, library, compiler feature, or downstream application
  is added.
- No phase-2 tool claim is made; `tadu`, `tafind`, `tajq`, and `tagrep` remain in
  separate repositories and start only after the milestone and a recorded
  toolchain contract.
- No timing value is a CI pass/fail rule, and no CI job gains a timing
  assertion. Target numbers are recorded goals, not gate assertions.
- The extended `dir_walk` measurement does not close F079 or any other finding.

## Pre-application decision gate

The gate has three recorded parts:

1. This proposal records targets, protocol, instrument limits, and falsifiers.
2. A baseline record names the current-condition measurements, output equality,
   caps, N, and instrument limits. The preserved k39 record is in
   `BENCHMARKS.md`; older baseline documents remain at `pre-cleanup`.
3. A later performance increment records each target's command, conditions,
   variance, and falsifier before a goal outcome is claimed.

A result that misses a recorded comparison keeps its owner and trigger. A
partially met milestone needs an explicit recorded decision naming the unmet
targets before downstream work starts. No waiver is recorded in this document.

## Measurement protocol

### Host and caps

- Run a quiet-host check before timing. A process above 5% CPU at start fails
  the run before timing with `ps -eo pid=,ppid=,pcpu=,comm=`.
- Per-compile caps: 4 GB virtual memory (`RLIMIT_AS` 4000000000 bytes) and a
  60 s per-process cap (`RLIMIT_CPU` and wall timeout).
- Per-benchmark-run caps: 32 GB virtual memory (`RLIMIT_AS` 32000000000 bytes)
  and a 60 s per-process cap.
- Use one warm-up run followed by N timed runs. The current runners use a
  blocking process wait and a one-shot watchdog rather than timeout polling.
- Report minimum, median, maximum, and population variance. Ratios use medians.
- Measure the empty-process floor with an empty C process built with `gcc -O2`
  under the same instrument, warm-up, and N.

### Workload protocol

The current command is:

```sh
SEED=/path/to/materialized/seed
bash benchmarks/workloads/run.sh \
  --seed "$SEED/current/frozen.clif" \
  --out /tmp/talma-workloads.md
```

`--profile` defaults to `all` and selects `raw` for raw-only records; parent
mode records require `all`. The runner builds the compiler from the selected
seed with the assembler and `cc`. It compiles each workload for raw Talma with
`-I stdlib/lib`, safe Talma with `-I stdlib/lib -I collections/lib`, C with
`gcc -O0` and `gcc -O2`, C with `clang -O2` from the same C source, and raw and
safe Rust with `rustc -O`. Raw stdout is compared byte-for-byte before any
timing across Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust (plus parent Talma in
parent mode); safe stdout parity compares safe Talma, safe Rust, raw Talma,
parent raw Talma in parent mode, C-O0, C-O2 gcc, C-O2 clang, and raw Rust. A
mismatch aborts the run before timing and before writing a record. Safe timings
are child-only in parent mode, and safe source identity, safety-tax ratios,
safe trials, safe peak RSS, and safe recognizer fires are recorded in the
bounded `## Safe peers` area.

Deterministic inputs are defined in `benchmarks/workloads/README.md`. The
`dir_walk` tree is generated outside timing. One warm-up and N=9 timed runs are
recorded per workload, size, and implementation. A separate process-lifecycle
pass records peak RSS. The preserved root record is not overwritten by a
scratch run. Report every trial, minimum, median, maximum, and population
variance; ratios use medians.

### Compiler self-compile protocol

The current command is:

```sh
PARENT=/path/to/materialized/parent
bash benchmarks/compiler/run.sh \
  --seed current/frozen.clif \
  --src current/src/compiler.talma \
  --lib current/lib \
  --parent-seed "$PARENT/current/frozen.clif" \
  --parent-src "$PARENT/current/src/compiler.talma" \
  --parent-lib "$PARENT/current/lib" \
  --out /tmp/talma-compiler.md
```

The compiler is built from the selected seed. Self-compile compiles
`current/src/compiler.talma` with `-I current/lib`. Emitted CLIF is compared
byte-for-byte with `current/frozen.clif` before timing. Scaling fixtures are
compiled twice and their CLIF outputs are compared.

The compiler protocol uses one warm-up and N=9 timed runs and records wall
time, peak RSS, interposer malloc/free/live counts, requested bytes, and the
allocation-drop gap. Scaling fixtures are single-file M=250, 500, 1000 and
modules K=10, 20, 40 with per=25 definitions; each fixture is compiled twice
and the two CLIF outputs are compared before timing. The interposer and
process-lifetime behavior are recorded with their limits. The parent and child
are measured in the same host and session when source or seed changes.

### Extended dir_walk protocol

The historical extended protocol used 16384 generated files, one warm-up, and
N=21 timed runs per implementation. The deterministic tree path pattern is
`a{i % 3}/b{(i // 3) % 4}/c{(i // 12) % 2}/f{i:05d}.bin` for
`i` in `0..16383`, with size `1 + ((i * 37 + 11) % 97)` bytes and byte `j`
equal to `((j * 37) + 11) & 255`. The tree is generated once outside timing.

Output equality is checked before timing. The expected output is
`16384 40 802777`. The extended protocol records min, median, max, population
variance, the empty-process floor, peer flags, caps, and host metadata. It does
not claim to close F079 or any other finding.

### Conditions and instruments

Each measurement record names host, kernel, CPU, cores, distro, gcc, clang,
rustc, Python version, host loadavg, CPU frequency, seed path, size and sha256,
compiler source path and sha256, flags, caps, N, warm-up, quiet-check result,
empty-process floor, exact commands, and record hashes where available.

The instruments are `python3 time.perf_counter`, process lifecycle and
`os.fork`/`os.wait4` with `ru_maxrss`, and the `LD_PRELOAD` malloc/free
interposer. `perf` and Valgrind are not used for timing in this milestone.

## Workload target definitions (historical)

The reframed end state supersedes the earlier per-target thresholds below:
Talma must beat both production C toolchains (`gcc -O2` and `clang -O2`) and
Rust on all five workloads. No target counts as met while it trails either C
toolchain or Rust. The table retains the earlier threshold definitions for
provenance; they are not current pass conditions or CI assertions.

Common conditions for T-W1 through T-W5 are a single host and session under the
workload protocol, the largest size, one warm-up, the recorded N, the quiet-host
check, the memory and CPU caps, and output equality before timing. The common
falsifier is a measured median ratio or absolute median outside the named
comparison, a `cmp` mismatch, or a missing recorded condition.

These are target definitions retained from the proposal. They are not CI
pass/fail thresholds.

| id | workload and size | comparison and recorded goal | falsifier |
|---|---|---|---|
| T-W1 | `literal_search`, 256000000 buffer bytes | Talma median at or below 0.250 s; T/C-O2 at or below 2.00x; T/Rust at or below 1.25x | median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x under the protocol |
| T-W2 | `dir_walk`, 16384 generated files | Talma median at or below 0.020 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.25x | median above 0.020 s, T/C-O2 above 1.25x, or T/Rust above 1.25x under the protocol |
| T-W3 | `json_filter`, 1600000 JSON records | Talma median at or below 0.080 s; T/C-O2 at or below 1.25x; T/Rust at or below 1.50x | median above 0.080 s, T/C-O2 above 1.25x, or T/Rust above 1.50x under the protocol |
| T-W4 | `expr_interp`, 8000000 8-instruction groups | Talma median at or below 0.130 s; T/C-O2 at or below 1.10x; T/Rust at or below 1.10x | median above 0.130 s, T/C-O2 above 1.10x, or T/Rust above 1.10x under the protocol |
| T-W5 | `sort_map`, 3200000 `i64` elements | Talma median at or below 0.280 s; T/C-O2 at or below 1.05x; T/Rust at or below 1.05x | median above 0.280 s, T/C-O2 above 1.05x, or T/Rust above 1.05x under the protocol |

### Preserved k39 record

The following rows are copied from the preserved `BENCHMARKS.md` record. A
ratio below 1.00x means Talma's median is below the named peer median. The
workload and size columns are unchanged.

| target | workload and size | Talma median (s) | T/C-O2 | T/Rust | outcome |
|---|---|---|---:|---:|---:|
| T-W1 | `literal_search` 256000000 buffer bytes | 0.163000 | 1.77x | 0.82x | semi-met |
| T-W2 | `dir_walk` 16384 generated files | 0.011635 | 1.22x | 1.04x | semi-met |
| T-W3 | `json_filter` 1600000 JSON records | 0.140291 | 1.98x | 2.81x | not met |
| T-W4 | `expr_interp` 8000000 8-instruction groups | 0.087715 | 0.96x | 0.89x | beat both |
| T-W5 | `sort_map` 3200000 i64 elements | 0.192703 | 0.75x | 0.74x | beat both |

The preserved ratios and medians do not change the target definitions. T-W1
trails C-O2; T-W2 trails C-O2 and Rust; T-W3 trails both peers; T-W4 and T-W5
beat both peers in this record.

## Compiler self-compile target definitions

Common conditions for T-C1 through T-C5 are the compiler self-compile protocol,
the selected seed, `current/src/compiler.talma` with `-I current/lib`, one
warm-up, the recorded N, the compile caps, the quiet-host check, emitted CLIF
equality, and byte-identical scaling outputs. The historical baseline reference
is at `pre-cleanup:benchmarks/compiler/RESULTS.md`; the current root summary
does not turn that historical record into a new measurement.

| id | metric | comparison and recorded goal | falsifier |
|---|---|---|---|
| T-C1 | self-compile median wall time | median at or below 0.550 s | measured median above 0.550 s under the protocol |
| T-C2 | self-compile peak RSS | at or below 140000 KiB | measured peak RSS above 140000 KiB under the protocol |
| T-C3 | compile-cycle steady state | see the steady-state definition below | any listed falsifier under the protocol |
| T-C5 | self-compile requested bytes | at or below 100000000 | measured requested bytes above 100000000 under the protocol |

T-C3 is `not met` in the restored record. T-C4 was dropped as a stale absolute
proxy. No historical record is rewritten and no target is marked met.

The current-seed diagnostic profile at `docs/PROFILE_COMPILER_LIFETIME.md`
records one warm-up plus N=6 in-process cycles of
`tests/fixtures/current/k14_select_probe.talma`: positive allocation,
byte-identical CLIF, zero invalid or double free, 0 Valgrind `--leak-check=no`
errors from 0 contexts, and measured live growth of 26,887 blocks and 838,832
requested bytes per cycle. T-C3 remains `not met`; target definitions and
recorded values are unchanged.

### Compile-cycle steady-state definition

After one warm-up compile, every subsequent in-process compile of the fixed
input returns live blocks and live requested bytes to the post-warm-up baseline
with zero per-cycle growth. Peak requested bytes return to the post-warm-up
value and peak RSS does not grow above the recorded same-binary control spread.
Every cycle emits byte-identical CLIF. No invalid free, double-free, or invalid
access occurs in the multi-compile path. Every measured cycle performs positive
allocation: malloc count delta > 0 and requested-byte delta > 0. Persistent
compiler state is enumerated and bounded separately.

The derivation is that, after the warm-up, any live block or requested byte
not in the enumerated persistent set remains carried into the next cycle.
Repeated compiles of the same input must therefore return live blocks and live
requested bytes to the same post-warm-up baseline. Zero per-cycle growth follows
from that definition and does not depend on input size or allocation count.

The historical protocol recorded the fixed input path and sha256, one excluded
warm-up cycle, N=6 measured cycles, 4 GB compile memory and a 60 s compile cap,
32 GB run memory and a 60 s run cap, `LC_ALL=C`, a fixed-length scratch root,
one host and session, host metadata, and two independent driver runs for series
determinism and peak-RSS spread. N=6 is a run count, not a pass/fail threshold.

The historical driver and its interposer are recorded at:

- `pre-cleanup:current/test/multi_compile_driver.talma`
- `pre-cleanup:current/test/multi_compile_mark.c`
- `pre-cleanup:current/test/multi_compile.py`
- `pre-cleanup:current/MULTI_COMPILE_BASELINE.md`

Those paths are historical pointers, not current gate inputs. The historical
instrument sees libc `malloc`/`free` only. It cannot see non-libc storage or
overreads, and Valgrind with `--leak-check=no` cannot assert leak cleanliness.

Falsifiers are measured live-block or live-requested-byte growth on any
post-warm-up cycle, cycle output differing from cycle 1 or from the production
compiler output, peak requested-byte growth or peak RSS growth above the
recorded same-binary control spread, zero allocation on a measured cycle,
free count exceeding malloc count, invalid free/double-free/invalid access,
missing persistent-state enumeration, or a goal claim without the recorded
command and conditions.

## Extended dir_walk target definitions

The extended targets use 16384 generated files, one warm-up, N=21, the quiet
host check, the recorded caps, output equality, and expected output
`16384 40 802777`.

| id | metric | comparison and recorded goal | falsifier |
|---|---|---|---|
| T-D1 | extended Talma median at 16384 files | median at or below 0.020 s at N=21 | measured N=21 median above 0.020 s under the protocol |
| T-D2 | extended T/C-O2 and T/Rust ratios | T/C-O2 at or below 1.25x and T/Rust at or below 1.25x at N=21 | measured ratio above 1.25x for either peer under the protocol |
| T-D3 | floor separation at 16384 files | Talma N=21 median at least 10x the N=21 empty-process floor | measured N=21 median below 10x the N=21 empty-process floor under the protocol |

The historical baseline values are preserved at
`pre-cleanup:docs/PERFORMANCE_MILESTONE.md`; they are not relabeled as current
measurements.

## Instrument limits

- Timing includes process start and cannot separate generation, parsing,
  scanning, transformation, or emission phases, nor user from system time.
- The empty-process floor is one empty C process under the same instrument;
  small medians can be influenced by process start and scheduling.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes. It cannot
  attribute allocation sites, see non-libc storage, see overreads, or detect
  reference-count imbalance. Process-lifetime compiler buffers remain live at
  exit and appear in the live count.
- Workload generators run in the measured process and their time is included.
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after
  the warm-up, and each `statPath` call returns a one-cell `Stat` value. The
  historical `dir_walk` records used `statPath`; the current
  `benchmarks/workloads/dir_walk/dir_walk.talma` source uses `statPathInto`.
- `perf stat` is whole-process and is not used for the baseline timing claim.
  Measurements are single-host, single-session, best-of-N unless a record says
  otherwise.
- CLIF equality checks determinism and self-reproduction only, not runtime
  correctness.

## Falsifiers

- Proposal-level falsifier: a target that names no baseline value, comparison,
  conditions, or falsifier, or a baseline record that omits output-equality
  evidence, caps, N, variance, floor, or instrument limits.
- Measurement-level falsifier: any `cmp` mismatch before timing, nonzero peer
  or Talma exit, self-compile CLIF differing from `current/frozen.clif`, or an
  interposer run with unexpected `MALLOC != FREE` or `LIVE > 0` beyond the
  recorded compiler process-lifetime behavior or a finding whose recorded
  status differs from the register.
- Milestone-level falsifier: a later record claiming a goal without the command,
  host conditions, variance, and output equality, or claiming a downstream start
  before the pre-application decision gate is recorded.

## CI non-assertion

No CI job runs a timing measurement for this milestone. No timing value in this
document is a pass/fail rule. CI checks the static presence and required fields
of the documentation and policy through the existing checks, with no timing
measurement and no wall-clock comparison.

The compiler gate in `docs/PERFORMANCE_DISCIPLINE.md` uses the deterministic
Callgrind `Ir` engine gate: a source or seed change compares the parent and
child compilers on the same fixed input (controlled-input self-compile and the
six fixed scaling fixtures) at one normalized compiler pathname and requires
`delta * 1000 <= parent` (+0.10% allowance) per row with exact integer
arithmetic, while the fixed point still requires all fixed-point outputs to
match the new frozen seed. Wall medians, own-source self-compile time, compiler
`.text`, source bytes, CLIF bytes, and peak RSS are recorded as cost with no
absolute rejection for added compiler code. F049 and F070 remain carried open
findings;
F079 remains resolved in the restored register. See `docs/FINDINGS.md` for the
current summary and historical pointers.
