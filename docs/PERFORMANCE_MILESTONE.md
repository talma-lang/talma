# Performance milestone

## Status and scope

This document restates the pre-application performance milestone from
`pre-cleanup:docs/PERFORMANCE_MILESTONE.md`. It keeps the target definitions,
protocol, instrument limits, and falsifiers. It does not start a downstream
application or add a compiler or runtime feature.

The preserved workload record is the k39 record in the root `BENCHMARKS.md`.
Those numbers are preserved measurements under their recorded conditions. This
document does not run a benchmark or create a new measurement.

The current workload outcome labels are:

| target | outcome | recorded result |
|---|---|---|
| T-W1 | not met | `literal_search` trails gcc C-O2, clang C-O2, and Rust |
| T-W2 | not met | `dir_walk` trails gcc C-O2, clang C-O2, and Rust |
| T-W3 | not met | `json_filter` trails clang C-O2 and Rust while below gcc C-O2 |
| T-W4 | beat both | `expr_interp` is strictly below both C toolchain medians and Rust |
| T-W5 | semi-met | `sort_map` is below both C toolchain medians and trails Rust |

The workload peer contract is:

- The five workloads are raw unchecked kernels; all three languages bypass
  bounds checks; generation is included in timing.
- C peers use `gcc -O2` and `clang -O2` on the same C source; Rust uses
  `rustc -O` (opt-level 3); Talma uses raw pointers.
- The C target is beating both production C toolchains (`gcc -O2` and
  `clang -O2`) and Rust on all five workloads.
- The raw five-workload profile is the compiler diagnostic; the production
  safe-peer profile (safe Rust, safe Talma stdlib) is the product target and is
  a separate later tier.
- No target is marked `met`. Labels follow the three-way comparison: `beat
  both` when the Talma median is strictly below both C toolchain medians and
  the Rust median; `semi-met` when it is strictly below both C toolchain
  medians but not below Rust; `not met` otherwise.
- The contract claim is falsified by a recorded peer or source audit finding an
  unrecorded bounds check, library call, or algorithm difference, or by a claim
  without recorded conditions and output equality.

No target is marked met. There is no timing threshold, CI timing assertion, or
waiver. The labels describe the current recorded quiet-host comparison and are
not a new gate. The fresh `clang-peer` session in `BENCHMARKS.md` records the
seed `current/frozen.clif` (1752724 bytes, sha256
`ba3a4a55036ab026d341a06e2c09de6700432c004f2f9ade720d29af1572660f`), the
`tier/nsfind-index` parent with the same seed and compiler source, host load
`0.79 0.69 0.47 4/4763 590`, CPU frequency `5364.908 MHz`, gcc
`gcc (Solus) 15.2.1 20260604`, clang `clang version 22.1.8 (Solus
22.1.8-141)`, and rustc `rustc 1.99.1 (58cf8f9c3 2026-10-13)`. T-W1
`literal_search` child median 0.099103 s against gcc C-O2 0.092861 s (1.07x),
clang C-O2 0.066676 s (1.49x), and Rust 0.069490 s (1.43x), trailing all three;
T-W2 `dir_walk` child median 0.014012 s against gcc C-O2 0.012154 s (1.15x),
clang C-O2 0.010615 s (1.32x), and Rust 0.012570 s (1.11x), trailing all
three, with gcc C-O2 trials 0.010259-0.014414 s (population variance
1.900e-06) and clang C-O2 trials 0.010270-0.011913 s (population variance
2.219e-07); T-W3 `json_filter` child median 0.051379 s against gcc C-O2
0.071615 s (0.72x), clang C-O2 0.045479 s (1.13x), and Rust 0.044582 s
(1.15x), trailing clang and Rust; T-W4 `expr_interp` child median 0.089812 s
against gcc C-O2 0.091892 s (0.98x), clang C-O2 0.093187 s (0.96x), and Rust
0.093727 s (0.96x), beating all three; and T-W5 `sort_map` child median
0.231211 s against gcc C-O2 0.281053 s (0.82x), clang C-O2 0.264505 s (0.87x),
and Rust 0.188283 s (1.23x), trailing Rust. The T-W2 `not met` label supersedes
the provisional `peer-fairness` `beat both` label, which rested on noisy gcc
C-O2 trials and is superseded by this clean re-measure. For T-W5, Talma trials
at 3200000 elements span 0.201353-0.542286 s (population variance 1.638e-02),
so the `semi-met` label rests on the recorded median comparison below both C
toolchains and above Rust, not on a stable C-O2 or Rust margin. The
`clang-peer` tier changes the workload runner and record; compiler source and
seed are byte-identical to `tier/nsfind-index`.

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

The runner builds the compiler from the selected seed with the assembler and
`cc`. It compiles each workload for Talma with `-I stdlib/lib`, C with
`gcc -O0` and `gcc -O2`, C with `clang -O2` from the same C source, and Rust
with `rustc -O`. Raw stdout is compared byte-for-byte before any timing across
Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust (plus parent Talma in parent mode).
A mismatch aborts the run before timing.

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
