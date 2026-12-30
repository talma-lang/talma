# Workload benchmarks

This directory holds the five tool-shaped workloads with Talma, C, and Rust
sources. They are benchmark inputs, not downstream `tadu`, `tafind`, `tajq`, or
`tagrep` implementations. The runner is `benchmarks/workloads/run.sh`.

## Peer contract

- The five workloads are raw unchecked kernels; all three languages bypass
  bounds checks; generation is included in timing.
- C peers use `gcc -O2` and `clang -O2` on the same C source; Rust uses
  `rustc -O` (opt-level 3); Talma uses raw pointers. The runner also keeps
  `gcc -O0` as the C-O0 peer.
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

## Workload coverage

| workload | source and largest input |
|---|---|
| `literal_search` | `benchmarks/workloads/literal_search/`; 256000000 buffer bytes |
| `dir_walk` | `benchmarks/workloads/dir_walk/`; 16384 generated files |
| `json_filter` | `benchmarks/workloads/json_filter/`; 1600000 JSON records |
| `expr_interp` | `benchmarks/workloads/expr_interp/`; 8000000 groups of 8 instructions |
| `sort_map` | `benchmarks/workloads/sort_map/`; 3200000 `i64` elements |

The strings corpus under `benchmarks/strings/` covers byte counting, string
building and formatting, escaping, and UTF-8 operations. It is not duplicated
in the five-workload summary. `sort_map` is a raw-array sort workload, not the
map/set data-structure comparison.

## Commands and flags

Check output equality without timing or writing a record:

```sh
bash benchmarks/workloads/run.sh --check
```

Run the full measurement protocol with a materialized seed and a scratch
output path:

```sh
SEED=/path/to/materialized/seed
bash benchmarks/workloads/run.sh \
  --seed "$SEED/current/frozen.clif" \
  --out /tmp/talma-workloads.md
```

Materialize the selected seed from `current/frozen.clif`, recorded by size and
sha256, or from a tier tag commit's `current/frozen.clif`. The immediate parent,
when needed by a parent/child protocol, is resolved through `tier/<parent>`.
The flags are:

- `--seed <path>`: seed CLIF; default `current/frozen.clif`.
- `--asm <path>`: child assembler used for the child compiler-from-seed build
  and child workload CLIF assembly; default
  `assembler/target/release/talma_assembler`.
- `--stdlib-root <path>`: child stdlib root passed as the only Talma `-I`
  root; default `stdlib/lib`.
- `--out <path>`: record path; default root `BENCHMARKS.md`. Use `/tmp/...` for
  a scratch record instead of overwriting the preserved summary.
- `--workloads-root <path>`: child workload source root; default
  `benchmarks/workloads`. A scratch copy supports bounded fault checks without
  modifying the working tree.
- `--parent-seed <path>`: enable parent/child mode and build the parent
  compiler from this seed.
- `--parent-asm <path>`: parent assembler; default is the child `--asm` path.
- `--parent-stdlib-root <path>`: parent stdlib root; default is the child
  `--stdlib-root` path.
- `--parent-workloads-root <path>`: parent workload source root; default is
  the child `--workloads-root` path.
- `--workload <name>`: select one or more workloads, repeated or
  comma-separated; the default is all five. A full parent/child record requires
  all five.
- `--check`: build the selected compilers, compile each selected workload for
  Talma, C `gcc -O0`, C `gcc -O2`, C `clang -O2`, and Rust `-O`, and compare
  raw stdout with `cmp` at all three sizes. Parent mode compares parent Talma,
  child Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust. It performs no timing, has
  no quiet-machine requirement, and writes no record.

Parent mode compiles the parent Talma source with the parent compiler and only
the parent stdlib root. It compiles the child source with the child compiler
and only the child stdlib root. C and Rust peers come from the child workload
root. Missing parent seeds, assemblers, stdlib roots, workload roots, or
Talma sources fail closed.

## Deterministic inputs

Each workload takes its size through `argv[1]`; `dir_walk` takes the generated
tree root. No large input corpus is committed. The three sizes and generators
are:

| workload | sizes | deterministic input and output |
|---|---|---|
| `literal_search` | 16000000, 64000000, 256000000 bytes | byte `i` is `((i*37)+11)&255`; the six-byte `needle` occurs at recorded offsets; output is match count and positions |
| `dir_walk` | 1024, 4096, 16384 files | fixed `a0..a2/b0..b3/c0..c1` tree, file sizes `1+((i*37+11)%97)`, generated outside timing; output is files, directories, and bytes |
| `json_filter` | 100000, 400000, 1600000 records | deterministic score, tag, and nested fields; fixture-local parser selects `score % 11 == 3` and folds fields |
| `expr_interp` | 500000, 2000000, 8000000 groups | one prefix `PUSH 0` plus eight generated words per group with 16-bit immediates and masked arithmetic |
| `sort_map` | 200000, 800000, 3200000 elements | element `i` is `((i*1103515245+12345)>>8)&65535`; heapsort, map, sum, and rolling-hash fold |

The JSON parser in `json_filter` is fixture-local and does not claim a general
JSON library.

## Measurement protocol

A full run checks for any process above 5% CPU before timing or writing and
exits nonzero when the machine is busy. Resource caps apply to every process:
32 GB virtual memory for benchmark runs (`RLIMIT_AS` 32000000000 bytes), 4 GB
for compiles (`RLIMIT_AS` 4000000000 bytes), and a 60 s per-process cap
(`RLIMIT_CPU` and a one-shot wall watchdog). The timed path uses a blocking
`Popen.wait` or `Popen.communicate` with no timeout polling.

In child-only mode, Talma is compiled from the selected seed with `-I
stdlib/lib`. In parent mode, each Talma compilation uses only its selected
stdlib root. The selected child and parent `--asm` paths are used for their
respective compiler-from-seed builds and workload CLIF assemblies, and are
recorded in Conditions. Peers use C `gcc -O0`, `gcc -O2`, and `clang -O2` on the
same C source, and Rust `rustc -O`; record any different flag. Raw stdout from
Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust is compared byte-for-byte with
`cmp` for every workload and size before timing. Parent mode also requires
parent Talma stdout to equal child Talma stdout. A mismatch aborts the run
before timing.

Use one warm-up and N=9 timed runs with `python3 time.perf_counter` around one
process lifecycle and a 60 s `SIGALRM` watchdog. Report every trial, minimum,
median, maximum, and population variance (`statistics.pvariance`); ratios use
medians. A separate `os.fork`/`os.wait4` pass records `ru_maxrss` in KiB at the
largest size. The record also includes the empty-process floor from an empty C
process built with `gcc -O2`, host and toolchain metadata (including `clang`
version, host loadavg from `/proc/loadavg`, and CPU frequency from sysfs or
`/proc/cpuinfo`), seed and source identity, flags (`C flags` and `clang flags`),
caps, quiet-check result, and output-equality result.

The record includes a `## Recognizer fires` table with one row per workload and
columns `workload | tw3-static-app | tw3-static-expect | store.i8x16 |
vconst.i8x16 | splat.i8x16 | iadd.i8x16`. Counts are textual occurrences in the
emitted child CLIF; the same CLIF serves all three sizes. These are
emitted-CLIF marker and op counts only; zero does not establish zero fires for
recognizers without dedicated CLIF markers. The uncounted recognizer set is K44
scalar fallback, K46, K47, K49a/K49n shape specialization, range-check/ule
lowering, digit-fuse, wordlit, and onepass shapes; owner is `next compiler
architecture/waist tier or benchmark runner tier` and trigger is `a
recognizer-removal inventory or a named need for per-recognizer fire counts`.

A parent/child full record adds child and parent stdlib roots and tree
sha256 values, parent seed and assembler identities, and parent workload root
to Conditions. `Source identity` records both Talma source paths and hashes for
all five workloads. `Parent-versus-child` records medians, delta, relative
change, and equal output hashes for every workload and size. Timed trials
include `talma-parent` alongside `talma`, `c0`, `c2`, `clang`, and `rust`, with nine
trials and recomputed statistics for every row. Peak RSS includes a parent
Talma column and separate C-O2 gcc and C-O2 clang columns. The gate validates
these records without running timing in CI.

The preserved k39 measurements are in `BENCHMARKS.md`. The measurement rules
and instrument limits are in `docs/PERFORMANCE_DISCIPLINE.md`; target
definitions and outcome labels are in `docs/PERFORMANCE_MILESTONE.md`.

## Instrument limits and non-claims

- Timing includes process start and cannot separate generation, parsing,
  scanning, transformation, or user from system time.
- The empty-process floor can influence small medians. Peak RSS includes the
  loader and runtime and has no phase attribution.
- `dir_walk` is filesystem and page-cache sensitive. Timed runs are warm after
  the warm-up and include directory and stat calls.
- The in-process generators are linear in input size and their time is included
  in the measured process. Measurements are single-host and single-session.
- `perf` and Valgrind are not used for the baseline timing claim unless they
  are explicitly run and recorded.

No phase-2 tool claim or performance claim beyond the recorded conditions is
made. No finding is closed by this corpus; see `docs/FINDINGS.md` for status
and evidence. Older benchmark records and earlier design paths are historical
and are referenced only with the `pre-cleanup:` prefix.
