# Workload benchmarks

This directory holds the five tool-shaped workloads with Talma, C, and Rust
sources. They are benchmark inputs, not downstream `tadu`, `tafind`, `tajq`, or
`tagrep` implementations. The runner is `benchmarks/workloads/run.sh`.

## Peer contract and profiles

- Raw profile: the five workloads are raw unchecked kernels; all three
  languages bypass bounds checks; generation is included in timing. C peers use
  `gcc -O2` and `clang -O2` on the same C source; Rust uses `rustc -O`
  (opt-level 3); Talma uses raw pointers. The runner also keeps `gcc -O0` as the
  C-O0 peer. The raw profile is the compiler diagnostic.
- Safe profile: safe idiomatic Rust (`Vec`, slices, iterators, standard
  collections, and `#![forbid(unsafe_code)]` in every safe Rust file) and safe
  idiomatic Talma using public stdlib/collections APIs (`std/args`, `std/io`,
  `std/buffer`, `std/array`, `std/sort`, `std/dir`, `std/stat`, `std/path`;
  direct `bufPutByte` and `arrPut` borrow-mutator calls in the five safe Talma
  sources). Safe Talma stays on public stdlib/collections APIs only; stdlib
  internals may use `memcpy`/`memcmp` behind the checked `bufSetRangeFrom`/
  `bufRangeEq` bounds guards. Workload sources must not call `memcpy`/`memcmp`
  directly or contain `unsafe`, raw pointer operations, `extern`
  allocation/write declarations, `malloc`/`free`, raw load/store kernels, or
  hidden slice-compare shortcuts.
  C peers are unchanged and shared with the raw profile. The safe profile is
  the product target. Safety tax is recorded as `Safe Talma/raw Talma` and
  `Safe Rust/raw Rust` median ratios.
- Safe sources live at `benchmarks/workloads/<name>/safe/<name>.talma` and
  `benchmarks/workloads/<name>/safe/<name>.rs` for each of the five workloads
  (10 new files). The raw `<name>.talma`, `<name>.c`, and `<name>.rs` files are
  byte-unchanged and serve the raw profile; the C raw source is also the shared
  safe-profile C peer. The safe sources were introduced in tier `safe-peers`;
  their absence from the historical `tier/clang-peer` parent tree is prior
  state, and the runner records current parent-relative source presence and
  changes in the `## Safe source identity` section.
- Inputs, sizes, and outputs are identical between profiles and are compared
  byte-for-byte with `cmp` before timing. Raw parity compares Talma-parent
  (parent mode), Talma, C-O0, C-O2 gcc, C-O2 clang, and raw Rust. Safe parity
  compares safe Talma, safe Rust, raw Talma (and raw Talma-parent in parent
  mode), C-O0, C-O2 gcc, C-O2 clang, and raw Rust (seven-way child-only or
  eight-way parent mode).
- No target is marked `met`. Raw labels `T-W1`..`T-W5` use the three-way rule
  against `gcc -O2`, `clang -O2`, and raw Rust medians: `beat both` when strictly
  below all three, `semi-met` when strictly below both C toolchain medians but
  not below raw Rust, and `not met` otherwise. Safe labels `S-W1`..`S-W5` use
  the same three-way rule against `gcc -O2`, `clang -O2`, and safe Rust medians.
- The raw peer contract is falsified by a recorded peer or source audit finding
  an unrecorded bounds check, library call, or algorithm difference, or by a
  claim without recorded conditions and output equality. The safe peer contract
  is falsified by a recorded audit finding an `unsafe`/raw-pointer/allocator
  kernel, a hidden slice-compare shortcut, or an algorithm/output difference, or
  by a safe output mismatch before timing.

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

## Safe source audit

A bounded audit of the 10 safe source files found no `unsafe` block, `unsafe fn`,
raw pointer operation, `get_unchecked`, `bcmp`, slice-compare shortcut, `extern`
allocation/write declaration, `malloc`/`free` call, raw pointer arithmetic, or
hand-written `loadI8`/`storeI8`/`loadI64`/`storeI64`/`loadI32`/`storeI32`
digit/scan/sort kernel. Safe Rust files begin with `#![forbid(unsafe_code)]`, so
`rustc` rejects injected unsafe code. Safe Talma uses data-type constructors and
accessors (`mkBuffer`/`mkBufferData`, `mkArray`/`mkArrayData`, `mkStat`) together
with exported stdlib Buffer/Array/path/dir/stat/args/io functions; `addrOf` is
used only to pass static or stdlib-owned buffers to public stdlib APIs.

| safe source | APIs and safe constructs (file:line) | why safe |
|---|---|---|
| `literal_search/safe/literal_search.talma` | `argInto` 34; `bufPutByte` 40,42,50,61-66,70,103,106,109,112; `arrPut` 94-96,120-122; `bufAppendBytes` 15,36; `bufByte` 27,77-82; `bufFree` 25,29,68,116,126; `bufNew` 36,74,101,139; `mkBuffer` 74,101; `arrNew` 131; `mkArray` 131; `arrGet` 93,96,124; `bufToBytes` 19; `writeAll` 115 | public stdlib buffer/array/args/io APIs only; scan compares bytes with `bufByte` bounds checks; no raw loads/stores or allocator calls |
| `literal_search/safe/literal_search.rs` | `#![forbid(unsafe_code)]` 1; `Vec<u8>` 19; bounds-checked indexing 25-44 | safe Vec indexing with explicit byte comparisons and no slice-compare shortcut |
| `dir_walk/safe/dir_walk.talma` | `argInto` 143; `dirOpen` 121; `dirNextInto` 88; `dirClose` 126; `pathJoin` 99; `statPath` 102; `statIsDir` 83; `statIsReg` 84; `bufPutByte` 26,28,36,48,51,54; `arrPut` 114,115,124,132-134; `arrGet` 114,115,124,139; `arrFree` 137,140; `arrNew` 146; `mkArray` 146; `bufAppendBytes` 70,108,145; `bufByte` 73,74; `bufFree` 61,75; `bufNew` 46,70,108,145; `writeAll` 57 | std/dir + std/stat/path and std/array state; no raw directory syscalls, pointer arithmetic, or load/store kernels |
| `dir_walk/safe/dir_walk.rs` | `#![forbid(unsafe_code)]` 1; `fs::read_dir` 20; `fs::metadata` 27 | safe std::fs iteration and metadata; no unsafe or raw pointers |
| `json_filter/safe/json_filter.talma` | `argInto` 20; `bufByte` 28,111,120,130,134,203,206; `bufPutByte` 36,38,57,69,72,83,211,213; `arrPut` 193,194,216,217; `bufAppendBytes` 22,233; `bufFree` 26,30,76,224,225; `bufSetRangeFrom` 52; `bufRangeEq` 106; `bufNew` 22,67,232,233; `mkBuffer` 67,232; `arrNew` 215; `mkArray` 215; `arrGet` 190,191,221; `arrFree` 223; `bufToBytes` 15; `writeAll` 75 | generation, fixture-local parser, filter state, and formatting use std/buffer, std/array, std/args, std/io; fragment copies and literal compares use checked `bufSetRangeFrom`/`bufRangeEq` whose stdlib guards precede `memcpy`/`memcmp`, and remaining byte accesses use `bufByte` bounds checks; no raw loads/stores or direct bulk calls |
| `json_filter/safe/json_filter.rs` | `#![forbid(unsafe_code)]` 1; `Vec<u8>` push/extend 16,28,168-187; `expect_lit` explicit indexing 32-41; `parse_num`/`hex4`/`parse_str`/`parse_record` 45-153; output 210 | safe Vec/slice indexing with bounds checks and byte-explicit literal/parsing loops; no `bcmp`/slice-compare shortcut |
| `expr_interp/safe/expr_interp.talma` | `argInto` 29; `bufPutByte` 35,37,45,57,60; `arrPut` 74-81,99,104,108,113,114,120,124,128; `bufAppendBytes` 31; `bufByte` 22; `bufFree` 20,24,64; `bufNew` 31,55; `mkBuffer` 55; `arrNew` 141,142; `mkArray` 141,142; `arrGet` 95,102,103,107,111,112,119,123,131; `arrFree` 133,134; `bufToBytes` 14; `writeAll` 63 | std/array program and stack storage and std/buffer formatting; all accesses go through bounds-checked stdlib APIs |
| `expr_interp/safe/expr_interp.rs` | `#![forbid(unsafe_code)]` 1; `Vec<u64>` 37; bounds-checked `code[...]` 38-48; stack array indexing 51-76; output 84 | safe Vec/array indexing with bounds checks; no unsafe or raw pointer operations |
| `sort_map/safe/sort_map.talma` | `argInto` 30; `bufPutByte` 36,38,46,58,61,64; `arrPut` 82; `bufAppendBytes` 32; `bufByte` 23; `bufFree` 21,25,68; `bufNew` 32,56; `mkBuffer` 56; `arrNew` 95; `mkArray` 95; `arrGet` 74; `arrFree` 89; `sortI64` 84; `bufToBytes` 15; `writeAll` 67 | std/array storage with std/sort `sortI64`, std/args parsing, and std/buffer output; no hand-written sort kernel or raw stores |
| `sort_map/safe/sort_map.rs` | `#![forbid(unsafe_code)]` 1; slice `sift` with bounds-checked indexing and `a.swap` 12-31; `Vec<u64>` 41; safe swaps/loop 50-59; output 63 | safe slice/Vec indexing and `swap`; no unsafe, raw pointers, or unchecked indexing |

Falsifier for the audit claim: a recorded audit finding an `unsafe` block,
`unsafe fn`, raw-pointer operation, `get_unchecked`, `malloc`/`free`/`extern`
call, raw `load*`/`store*` digit/scan/sort kernel, direct `memcpy`/`memcmp`
call in a safe workload, `bcmp`/slice-compare shortcut, or an algorithm/output
difference, or any safe parity mismatch before timing. The audit is a source
review plus the compiler-enforced Rust `#![forbid(unsafe_code)]` rule and the
behavioral parity/fault arms below; it is not a prose-token gate. Guard-before-
bulk ordering is verified by a source read that the guards precede the bulk
calls in `collections/lib/std/buffer.talma`, plus the emitted-CLIF block-graph
check and guard-removal mutation arm in the `checked-bulk` suite.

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
- `--stdlib-root <path>`: child stdlib root passed to raw Talma as its only
  `-I` root; default `stdlib/lib`.
- `--collections-root <path>`: child collections root passed as the second `-I`
  root for safe Talma (`-I <stdlib-root> -I <collections-root>`); default
  `collections/lib`.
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
- `--parent-collections-root <path>`: parent collections root used for parent
  collection tree identity and, in full parent mode, the parent safe Talma
  binary build for the Binary sizes table; default is the parent materialization
  `collections/lib` when present, otherwise the child `--collections-root`.
- `--parent-workloads-root <path>`: parent workload source root; default is
  the child `--workloads-root` path.
- `--profile {all,raw}`: default `all`. `all` builds and runs both raw and safe
  profiles; `raw` preserves the raw-only behavior and record shape. `--check`
  honors the profile and defaults to `all`. A full parent-mode record requires
  `--profile all` or the default.
- `--workload <name>`: select one or more workloads, repeated or
  comma-separated; the default is all five. A full parent/child record requires
  all five.
- `--check`: build the selected compilers, compile each selected raw workload
  for Talma, C `gcc -O0`, C `gcc -O2`, C `clang -O2`, and raw Rust `-O`, and,
  when `--profile all`, compile safe Talma with `-I <stdlib-root> -I
  <collections-root>` and safe Rust with `rustc -O`, then compare raw stdout
  with `cmp` at all three sizes for both profiles. Parent mode compares parent
  Talma, child Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust, and in safe mode
  compares safe Talma, safe Rust, Talma, parent Talma, C-O0, C-O2 gcc, C-O2
  clang, and Rust. It performs no timing, has no quiet-machine requirement, and
  writes no record.

Parent mode compiles the parent raw Talma source with the parent compiler and
only the parent stdlib root. It compiles the child raw source with the child
compiler and only the child stdlib root, and the child safe Talma source with
`-I <child-stdlib-root> -I <child-collections-root>`. Safe peers are new in this
tier and child-only; safe timings are child-only. A full parent-mode record also
builds the parent safe Talma binary from the parent compiler, parent safe source,
parent stdlib, parent collections, and parent assembler for the `## Binary
sizes` table only; that binary is not run in parity or timing. C and raw Rust
peers come from the child workload root. Missing parent seeds, assemblers,
stdlib or collections roots, workload roots, raw Talma sources, safe Talma/Rust
sources, or parent safe Talma sources fail closed (`missing safe Talma source` /
`missing safe Rust source` / `missing parent safe Talma source`).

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

Raw Talma is compiled from the selected seed with `-I stdlib/lib`. Safe Talma
is compiled from the selected seed with `-I stdlib/lib -I collections/lib`.
Parent mode uses each side's selected stdlib root for raw Talma; safe Talma is
child-only and uses the child roots recorded in `Safe peer conditions`. C peers
use `gcc -O0`, `gcc -O2`, and `clang -O2` on the same C source, and Rust uses
`rustc -O`; record any different flag. Raw stdout parity is checked byte-for-byte
with `cmp` for every workload and size before any timing, then safe stdout
parity compares safe Talma, safe Rust, raw Talma, parent raw Talma in parent
mode, C-O0, C-O2 gcc, C-O2 clang, and raw Rust. A mismatch aborts the run before
timing and before writing a record.

Use one warm-up and N=9 timed runs with `python3 time.perf_counter` around one
process lifecycle and a 60 s `SIGALRM` watchdog. Report every trial, minimum,
median, maximum, and population variance (`statistics.pvariance`); ratios use
medians. A separate `os.fork`/`os.wait4` pass records `ru_maxrss` in KiB at the
largest size. The record includes the empty-process floor from an empty C
process built with `gcc -O2`, host and toolchain metadata (including `clang`
version, host loadavg from `/proc/loadavg`, and CPU frequency from sysfs or
`/proc/cpuinfo`), seed, stdlib and collections roots and tree sha256 values,
source identity, flags (`C flags`, `clang flags`, `Rust flags`), caps,
quiet-check result, and output-equality result.

The record includes a raw `## Recognizer fires` table and a `## Safe recognizer
fires` table, each with one row per workload and columns `workload |
tw3-static-app | tw3-static-expect | store.i8x16 | vconst.i8x16 |
splat.i8x16 | iadd.i8x16`. Counts are textual occurrences in the emitted child
CLIF; the same CLIF serves all three sizes. These are emitted-CLIF marker and op
counts only; zero does not establish zero fires for recognizers without
dedicated CLIF markers. The uncounted recognizer set is K44 scalar fallback,
K46, K47, K49a/K49n shape specialization, range-check/ule lowering, digit-fuse,
wordlit, and onepass shapes; owner is `next compiler architecture/waist tier or
benchmark runner tier` and trigger is `a recognizer-removal inventory or a
named need for per-recognizer fire counts`.

An `all` profile record adds a bounded `## Safe peers` area inside the marked
Workloads section with `## Safe peer conditions` (collections root and tree
sha256, safe Talma include roots, safe Rust flags, seven/eight-way safe output
equality, profile contract), `## Safe source identity` (10 safe Talma/Rust rows
and 5 shared raw C rows with paths and sha256), `## Safe at a glance` (safe
medians, C medians, T/gcc, T/clang, T/Safe-Rust, safety-tax ratios, output
equality), `## Safe results per workload` (three-size min/med/max/var and
ratios), `## Safe timed trials` (`talma-safe` and `rust-safe` nine-trial rows and
recomputed statistics), `## Safe peak RSS` (safe Talma/safe Rust, C peers, raw
Talma/raw Rust), and `## Safe recognizer fires`. A parent-mode record also
includes `## Binary sizes` with one row per workload and columns `workload |
raw parent bytes | raw child bytes | raw delta bytes | safe parent bytes | safe
child bytes | safe delta bytes`. Values are executable file bytes from the built
binaries, deltas are child minus parent, and the parent safe binary is built for
this size table only. It is not run in parity or timing, so safe timings remain
child-only. Raw tables and schema remain
intact. A parent/child record also records child and parent stdlib and
collections roots and tree sha256 values, parent seed and assembler identities,
and parent workload root in Conditions; raw `Source identity` records parent and
child raw Talma paths and hashes, and `Parent-versus-child` records raw medians,
delta, relative change, and equal output hashes for every workload and size.
Safe timings are child-only and appear in the safe tables; raw `Parent-versus-
child` is unchanged.

The gate validates these records without running timing in CI. `tests/structural.py`
validates both profiles, source identity paths/hashes, ratios, trials,
statistics, RSS, recognizer tables, the `met` rejection, the parent-mode
`Binary sizes` table integer values and delta arithmetic, and positive/fire-on-
fault schema arms for missing safe conditions, missing/duplicate safe source
rows, malformed safe ratio/trial/recognizer rows, malformed or missing binary
size rows/deltas, and `met` outcomes. `tests/parent.py` validates ledger
changed-source paths, immediate-parent seed and
source hashes, safe source identity hashes, safe conditions/tables, binary-size
table integer values and delta arithmetic, and safe
fault arms. `tests/behavior.py` covers both profiles' `--check` parity, missing
safe Talma/Rust source, safe peer output divergence before timing, injected
`unsafe` Rust rejected by `#![forbid(unsafe_code)]`, and a malformed safe record
rejected by the parent gate.

The preserved measurements are in `BENCHMARKS.md`. The measurement rules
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
- Safe Talma timings include the `std/buffer` and `std/array` call and
  bounds-check overhead; safe Rust timings include safe indexing and standard
  library collection overhead. C peers are shared unchanged with the raw
  profile. The parent safe Talma binary in a parent-mode `Binary sizes` table is
  built for size measurement only and is not run in parity or timing; safe
  timings are child-only.
- `perf` and Valgrind are not used for the baseline timing claim unless they
  are explicitly run and recorded.

No phase-2 tool claim or performance claim beyond the recorded conditions is
made. No finding is closed by this corpus; see `docs/FINDINGS.md` for status
and evidence. Older benchmark records and earlier design paths are historical
and are referenced only with the `pre-cleanup:` prefix.
