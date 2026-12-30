# Performance discipline

This document is authoritative for compiler and runtime performance work. It
restores the measurement rules recorded at `pre-cleanup` and applies the
current runner and ledger paths. A performance claim must name its input,
output, command, host, compiler seed, peer build, N, and instrument. A claim
without that record is a hypothesis, not a result.

Correctness, asymptotic analysis, memory safety, and non-leakage are separate
obligations. One instrument does not discharge another obligation. A timing
improvement does not waive a correctness or memory check, and a memory result
does not establish a timing result.

## Change classes and required evidence

| change | analysis | required evidence |
|---|---|---|
| source and seed identical | state the byte identity | run the gate; no benchmark is required |
| source changes, seed parent unchanged | record the changed modules and parent | run the affected correctness and memory gates; run benchmarks when a performance claim is made |
| seed or parent changes | name the immediate parent and seed path, size, and sha256 | run the fixed-point, output-parity, correctness, and memory gates before the benchmark claim |
| interface, data layout, or algorithm change | state the contract and asymptotic effect | run the boundary and failure arms; run benchmarks with the recorded peer and input |
| documentation-only change | state the documentation scope | run the relevant documentation and gate checks; no new measurement |

No source-and-seed-identical change may claim a performance effect. If the
compiler source and `current/frozen.clif` are byte-identical to the immediate
parent, the benchmark outcome is recorded as identity and no benchmark is run.
A tier that adds a ledger row records that outcome in `TIERS.md`. A
documentation-only increment records identity without a new row or tag.

The fixed-point rule is unchanged: when the source or seed changes, the parent
compiler is built from the parent seed and the child compiler is built from
`clif_A`. The comparison is `clif_A == clif_B == clif_C == current/frozen.clif`.
A emits the child source with the parent compiler and child include roots, B
emits the child source with the child compiler and child include roots, and C
repeats B. `tests/parent.py` performs these emissions and requires all three
outputs to equal the new frozen seed.
The parent is named by `tier/<parent>` at the merge commit. Earlier design
records are at `pre-cleanup:tiers/` and `pre-cleanup:archive/`.

The compiler-performance gate uses deterministic Callgrind guest instruction
counts (`Ir`):

- The hard engine gate compares the parent compiler (built from the parent
  seed) and the child compiler (built from the child seed) on seven rows:
  controlled-input self-compile and the six fixed scaling fixtures. Each
  compiler is copied one at a time to one normalized compiler pathname, and
  both use identical source, include-root, and fixture path strings. The gate
  records parent total `Ir`, child total `Ir`, absolute delta, relative percent,
  and parent/child output sha256. The pass rule is exact integer arithmetic,
  `delta * 1000 <= parent` (equivalently `child * 1000 <= parent * 1001`), a
  +0.10% per-row allowance. Negative delta and equality pass.
- Wall medians, own-source self-compile median wall time, compiler `.text`
  bytes, compiler source bytes, CLIF bytes, and peak RSS are recorded as cost.
  Adding compiler code is not by itself a rejection; no absolute own-source
  rejection and no normalized compile-rate gate is applied.

Workload immediate-parent ordering is unchanged. There is no wall-time
threshold, no CI timing assertion, and no waiver. Compiler `.text` is the
compiler object `.text` section size from `size -A` and excludes data, loader,
and runtime. Own-source compiler source bytes count the selected root source
file plus all `.talma` files recursively under the selected include root.

## Maintenance record class

An approved toolchain update can use the maintenance record class only when the
last `TIERS.md` outcome cell starts with the exact prefix `maintenance;`. The
prefix is the only selector. A maintenance section or a performance outcome
without that prefix does not select the maintenance path.

For a maintenance row, `tests/parent.py` still runs the ledger changed-source
validation, the fixed-point check, and the output-parity gates. It requires one
marked `BENCHMARKS.md` section with the `maintenance` schema, bound to the last
ledger row. The schema records the seed and assembler identities, five-way
output parity, Callgrind total `Ir`, and the two `sort_map` sift measurements.
It does not require the deterministic Callgrind `Ir` engine gate or workload
strict ordering. The recorded `Ir` values are measurements, not acceptance
thresholds; child `Ir` may exceed parent `Ir`.

A performance row without the prefix continues through the deterministic
Callgrind `Ir` engine gate, recorded wall and own-source cost validation, and
workload strict ordering validation even when a maintenance section is present.
All ledger, schema, seed, chain, fixed-point, and parity checks remain in force.
The bounded runner is `benchmarks/maintenance/run.sh`; its protocol and flags
are in `benchmarks/maintenance/README.md`. It is not invoked by CI and adds no
timing threshold or quiet-host requirement.

There is no timing threshold, CI timing assertion, or waiver of a failing
correctness or memory arm. The maintenance record class records measurements
without making them performance acceptance criteria. A benchmark may be used
as evidence for a recorded goal, but its result does not change a gate into a
timing gate.

## Layout policy

`tests/layout_policy.json` is the machine-readable layout policy. Its current
mode is `copy-identity`; it selects padding-function insertion and records the
ordered alternatives: function-order permutation, then link or alignment
variation. A later mechanism is considered only after the previous mechanism
fails in scratch. The validator checks structured data, not documentation
phrases.

For a numeric layout study, use scratch copies only. Insert a syntactically
inert padding function into a scratch CLIF seed for the compiler binary and an
unused function into a scratch workload source. Calibrate `.text` size and
symbol addresses with `size` and `nm -n` or `objdump -t`, and record controlled
symbol-address shifts. Before timing, use `cmp` to require byte-identical
self-compile CLIF against `current/frozen.clif` and byte-identical scratch
workload output at the official tested sizes. Official sources, seeds,
workloads, peers, records, protocol, and assembler remain protected; scratch
copies are the only inputs that may change.

The reset does not run this study and needs no live evidence file. A future
`numeric` record requires `tests/layout_evidence.json` with the fields
validated by `tests/structural.py`, alongside the policy in
`tests/layout_policy.json`. The policy disables waiver, normalization, a timing
threshold, and a CI timing assertion.

The layout measurements are limited to a single host and session. Process-start
timing includes startup and cannot separate compile phases. The profile's
`:u` events exclude kernel time; perf does not provide line-level cost by
itself. An address shift alone does not prove a
microarchitectural cause; padding may shift multiple symbols and data addresses.
The falsifier is that no tested mechanism produces a controlled shift of at
least 64 bytes in a hot function with byte-identical output, or that wall spread
is within repeat noise with constant instruction counts and no reproducible
direction. That falsifier bars any waiver, normalization, or timing-threshold
policy.

## Restored memcheck limits

The retained Valgrind arm in `tests/legacy.py::valgrind_clean` runs the executed
fixture with `--leak-check=full --error-exitcode=99`. It requires return code 0,
`ERROR SUMMARY: 0 errors`, no invalid read or write report, and zero definite
leaks. Memcheck checks the executed fixture for invalid accesses, reported
errors, and definite leaks. It cannot see every reference-count imbalance. Its
slowdown bars timing claims from those runs. The result does not establish
general memory safety or leak cleanliness beyond the instrument and fixture
conditions. If Valgrind is absent, the arm fails closed; it does not skip the
retained check.

The four required properties are memory safety, bounded memory, clean public
ownership, and reusable-process cleanup. Process exit cannot hide retained
state. Open debt and its falsifiers are recorded in `docs/FINDINGS.md`.

## Asymptotic analysis

Every algorithmic or representation change records its operation counts and
memory behavior before measurement. Each proposal and readiness record states
the time and space complexity of each new or changed compiler pass and each new
or changed runtime feature. Use three or more input sizes for a scaling claim;
two points show a ratio, not a scaling bound. Keep derived complexity and
measured runtime separate: a derived bound is not replaced by a timing number,
and a timing number does not replace a missing derivation.

- name the input size and the operations counted;
- state the old and new asymptotic bounds and their premises;
- identify the expected constant-factor or allocation effect;
- name the workload or boundary case that can falsify the analysis;
- state whether the effect is expected to be within measurement noise.

A claim of linear, logarithmic, constant, or bounded behavior needs the input
definition and the operation being counted. A claim about peak memory needs the
allocation accounting and the instrument limit. A claim about tail-call or
stack behavior needs the recursion shape and the emitted control-flow path.

## Instruments

Use the instrument that can distinguish the claim:

| claim | instrument | limit |
|---|---|---|
| elapsed time | `/usr/bin/time`, `time.perf_counter`, or the runner's wall timer | includes host scheduling and I/O; one run is not a distribution |
| peak RSS | `/usr/bin/time -v` or the runner's resource record | peak resident memory is not total allocation and does not prove leak freedom |
| allocations and frees | `LD_PRELOAD` malloc/free interposer | the interposer sees the instrumented process; it does not see every allocator path |
| reference-count transitions | compiler poison and dec-below-zero traps | traps detect selected bugs, not every over-release or use-after-free |
| stack use | emitted call/return code, recursion depth, or a platform stack measurement | emitted code inspection does not measure every recursive input |
| instruction and cache behavior | Valgrind Callgrind or cachegrind | instrumentation changes the execution environment and cannot establish a wall-time result |

`docs/PROFILE_JSON_FILTER.md` preserves the json-filter Callgrind record and
its limits. The profile is evidence about instruction and cache events. It is
not a wall-time or RSS measurement.

## Benchmark corpus against C and Rust

The live corpus contains small, meaningful programs with sources committed in
the repository and idiomatic C and Rust peers. The five workload programs are:

| workload | source and input |
|---|---|
| `literal_search` | `benchmarks/workloads/literal_search/`; a large byte buffer |
| `dir_walk` | `benchmarks/workloads/dir_walk/`; a deterministic generated tree |
| `json_filter` | `benchmarks/workloads/json_filter/`; JSON parse and filter records |
| `expr_interp` | `benchmarks/workloads/expr_interp/`; an expression interpreter loop |
| `sort_map` | `benchmarks/workloads/sort_map/`; sort and map churn on `i64` elements |

The strings corpus under `benchmarks/strings/` covers byte counting, string
building, formatting, escaping, and UTF-8 operations. It is not duplicated in
the five-workload summary. The workload runner builds raw Talma with
`-I stdlib/lib`, safe Talma with `-I stdlib/lib -I collections/lib`, C with
`gcc -O0` and `gcc -O2`, C with `clang -O2` from the same C source, and raw and
safe Rust with `rustc -O`. Record any different peer flag rather than silently
substituting it. The raw profile is the compiler diagnostic; the safe profile
(safe idiomatic Talma using public stdlib/collections APIs and safe idiomatic
Rust with `#![forbid(unsafe_code)]`, C peers unchanged) is the product target.
Safety tax is recorded as safe/raw median ratios. The safe peer contract is
falsified by a recorded source audit finding an `unsafe`/raw-pointer/allocator
kernel, a hidden slice-compare shortcut, or an algorithm/output difference, or
by a safe parity mismatch before timing.

Before timing, raw stdout from Talma, C-O0, C-O2 gcc, C-O2 clang, and Rust must
match byte-for-byte for every selected workload and size (plus parent Talma in
parent mode). Under the safe profile, safe stdout from safe Talma, safe Rust,
raw Talma (and raw Talma-parent in parent mode), C-O0, C-O2 gcc, C-O2 clang, and
raw Rust must also match byte-for-byte before timing. A mismatch aborts the run
before timing and before writing a record. Safe timings are child-only in parent
mode and safe source identity, trials, peak RSS, safety-tax ratios, and safe
recognizer fires are recorded in the bounded `## Safe peers` area. The
full-time protocol also checks a quiet host, applies memory and CPU caps, uses
one warm-up and N=9 timed runs, records every trial and population variance,
and makes a separate peak-RSS pass. The empty-process floor is an empty C
process built with `gcc -O2` under the same instrument and conditions.

## Benchmark protocol

The current protocol uses the runners in `benchmarks/workloads/run.sh` and
`benchmarks/compiler/run.sh`. Both accept `--seed` and `--out`. The compiler
runner also accepts `--src`, `--lib`, `--parent-seed`, `--parent-src`, and
`--parent-lib`. Resolve the immediate parent through its `tier/<parent>` tag.
Use the child seed at `current/frozen.clif`, recorded by size and sha256; when
materializing a tier, use that tag commit's `current/frozen.clif`.

Workload example:

```sh
SEED=/path/to/materialized/seed
bash benchmarks/workloads/run.sh \
  --seed "$SEED/current/frozen.clif" \
  --out /tmp/talma-workloads.md
```

The workload runner accepts `--profile {all,raw}` (default `all`),
`--stdlib-root` (default `stdlib/lib`), `--collections-root` (default
`collections/lib`), and in parent mode `--parent-collections-root` (default is
the parent materialization's `collections/lib` when present). `--profile raw`
preserves raw-only records and outputs; parent-mode records require `all`.
Safe Talma include roots, collections tree sha256, safe Rust flags, and the
seven/eight-way safe output-equality statement are recorded in `Safe peer
conditions`.

Compiler example:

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

The default output path is the root `BENCHMARKS.md`. Use `--out /tmp/...` for
a scratch record; do not overwrite the preserved record while investigating a
candidate. Check the mode with:

```sh
bash benchmarks/workloads/run.sh --check
bash benchmarks/compiler/run.sh --check
```

The compiler runner records controlled-input self-compile (the parent and
child compilers compiling the selected child source and include root), the six
fixed scaling fixtures with the same fixture path and include root for both
compilers, and own-source cost fields: wall medians, compiler `.text` bytes,
own-source compiler source bytes, own-source CLIF bytes, and peak RSS. With
`--parent-seed` it also records `## Engine instruction counts` for the seven
engine rows: parent total `Ir`, child total `Ir`, signed delta `Ir`, relative
percent, and parent/child output sha256. Each compiler is copied one at a time
to one normalized pathname under the scratch directory and run with
`valgrind --tool=callgrind --callgrind-out-file=<path> --quiet <compiler>`
under a 32,000,000,000-byte `RLIMIT_AS` cap, a 120 s wall timeout, and no 60 s
`RLIMIT_CPU` cap. Callgrind stdout must match that compiler's native output
byte-for-byte (the child seed for controlled-input self-compile), and the
total comes from `callgrind_annotate --threshold=100` `PROGRAM TOTALS`.
Check mode verifies self-compile CLIF equals the seed and fixture two-run CLIF
equality. It also runs bounded Callgrind on the smallest fixture `single
M=250` using one normalized compiler pathname: the child compiler twice with
identical positive `Ir` totals and native stdout equality, and with
`--parent-seed` the parent compiler once on the same fixture path with its
total and the parent/child delta printed. Check mode has no allowance failure
assertion, performs no wall timing, and writes no record.

A benchmark run records:

- the compiler source and seed path, size, and sha256, or the explicit
  source-and-seed identity;
- the workload source, input corpus, command line, peer executable, and flags;
- the host architecture, kernel, CPU, and compiler versions;
- output equality before timing;
- N, wall time, peak RSS where available, and binary size;
- any timeout, resource cap, missing peer, or incomplete sample.

The workload corpus is under `benchmarks/workloads/`; the compiler corpus is
under `benchmarks/compiler/`. The strings corpus is under
`benchmarks/strings/`. Current workload peers are C `-O0`, C `-O2` (`gcc`),
C `-O2` (`clang`), and Rust `-O`; the exact commands are in each runner and in
`BENCHMARKS.md`.

The preserved root record is `BENCHMARKS.md`. Its k39 numbers are historical
measurements under the recorded conditions, not new measurements for a
documentation-only change. `docs/PERFORMANCE_MILESTONE.md` states the current
outcome labels: T-W1 is `not met`, T-W2 and T-W4 are `beat both`, T-W3 and
T-W5 are `semi-met`. No target is marked met.

## Benchmark summaries and regression criteria

The root `README.md` is the front door. `BENCHMARKS.md` holds the current
compiler and workload summary; benchmark README files hold the protocol and
pointers to the preserved records. Update the root summary when the current
gate, build command, or headline record changes. Do not hand-append a repeated
summary: regenerate the marked benchmark sections with the existing runner.

A benchmark summary distinguishes correctness, wall time, memory, and size.
Output equality is a precondition for a timing comparison. A timeout or a
missing peer is a result limitation, not a zero and not a passing comparison.

A regression criterion names its direction and scope before the run:

- state whether the claim concerns one workload, a workload family, or the
  compiler corpus;
- state the baseline and candidate tags or source identities;
- state the host and peer flags;
- state N and the variability rule;
- state whether the criterion is a recorded goal or a gate. There is no
  automatic timing gate in the current checks.

A candidate is not accepted on the basis of one favorable run. If the effect is
within run-to-run noise, repeat the measurement under the recorded protocol or
report the result as inconclusive. Do not select a favorable subset after the
run.

## Memory and leak closure

Memory safety and leak freedom use separate checks:

- run poison and dec-below-zero traps for compiler and runtime changes that
  affect ownership;
- use the malloc/free interposer to compare allocation and free counts;
- use Valgrind for a bounded reproduction when the interposer or trap record is
  insufficient;
- keep the positive arm and the induced-fault arm;
- record the exact command, input, expected result, and observed result.

A clean run under one instrument does not prove that every allocation path is
balanced. A leak record must name the allocation site, the instrument, the
input, and the reproduction command. The current behavior fixtures are under
`tests/`; the historical leak-closure measurements are at
`pre-cleanup:tiers/talma_r8/RESULTS.md`; older archive records are at
`pre-cleanup:archive/`.

## Findings register

Record a finding with its symptom, mechanism, evidence, affected paths, owner,
reproducer or pointer, trigger, status, closure criterion, and source key.
`docs/FINDINGS.md` contains the restored 79-row register and the current
summary. The register retains the historical source mapping so a row can be
checked against `pre-cleanup:docs/FINDINGS.md`; historical evidence is labeled
and is not a current gate input.

A finding is closed only when the named check passes on the named source and
seed, with the before-failing reproducer, after-passing result, instrument
limits, and fire-on-fault arm recorded where applicable. A finding whose
evidence is only a historical record remains explicitly historical. F049 and
F070 are carried open debt; F079 is resolved in the register; T-C3 is not met;
T-C4 is dropped; candidate 2 slice 2 is deferred; candidate 3 is not started.

## Leak-closure evidence

Every leak or bottleneck closure carries a register row, a before-failing
reproducer, an after-passing fix or documented retirement/re-justification,
interposer and Valgrind evidence where available, and a fire-on-fault arm. A
missing leak in one instrument does not clear a leak observed by another.
State the exact command, input, expected result, observed result, and what the
instrument cannot see.

The current behavioral fixtures are under `tests/`. Historical leak-closure
measurements are at `pre-cleanup:tiers/talma_r8/RESULTS.md`; older records are
at `pre-cleanup:archive/`. The F079 row points to its preserved reproducer and
closure records and to the current regression fixtures; it does not infer
closure from process exit or from an instrument that cannot detect retained
state.

## Working principles and regression tests

Correctness, performance, memory safety, and non-leakage are separate
obligations. A one-off proof in one instrument does not discharge the others.
Every behavior change needs a regression test that fails on the previous
compiler or source state and passes after the change. Every new gate or test
keeps a positive arm and a fire-on-fault arm; a fault arm that accepts the
induced fault must be fixed. Cover empty, minimum, maximum, malformed, overflow,
out-of-bounds, leak, use-after-free, and poison cases where applicable. Do not
delete, skip, weaken, or loosen an existing behavioral or fault arm.

## Regression-test acceptance

Every behavior change, bug fix, or new feature carries a before-failing test
arm and an after-passing arm, plus fire-on-fault arms for new gates and tests.
Correctness tests stay separate from performance evidence: passing a
correctness test does not substitute for a measurement, and a measurement does
not replace a correctness test. Before landing a compiler or runtime change,
run the affected positive and fault arms, the fixed-point and output-parity
checks, and the memory checks for changed ownership paths. Run the benchmark
checks when the change is accompanied by a performance claim. Report the
command and observed result.

## README and root hygiene

Update the root `README.md` and `BENCHMARKS.md` when the current build command,
gate, or headline record changes. Keep `docs/INDEX.md` and
`docs/PROVENANCE.md` aligned with the live files. Historical documents remain
at `pre-cleanup` and are linked as history, not used as current evidence. The
root layout lists every active source, test, benchmark, assembler, library,
and documentation root; no temporary or log file belongs in the root.

## Gates

The current correctness entry points are `bash tests/check.sh`,
`bash assembler/check-step.sh`, and `bash platform/check-platform.sh`.
The benchmark check modes are `bash benchmarks/workloads/run.sh --check` and
`bash benchmarks/compiler/run.sh --check`. The workload check mode honors
`--profile` and defaults to `all`, checking both raw and safe output parity at
all three sizes and failing closed on a missing safe Talma or safe Rust source. The compiler check mode checks
output equality, self-compile determinism, controlled-input CLIF equality, and
bounded Callgrind two-run child `Ir` equality on `single M=250` with its total
printed, without wall timing or writing a result record. These are correctness
and reproducibility checks, not performance gates.

CI runs the correctness and platform jobs with their existing commands and
timeouts. No CI job adds a quiet-machine timing assertion, a timing threshold,
or a waiver of a behavioral or memory arm. A performance record is evidence
for a named goal, not a replacement for a gate. A change with no applicable
measurement states that reason and the checks that were run.

## Compiler-performance baseline

The baseline for a new compiler or runtime measurement is the immediate parent
named in `TIERS.md`, materialized through its `tier/<parent>` tag. When the
compiler source and `current/frozen.clif` are byte-identical to that parent,
record the identity and run no benchmark. A documentation-only change records
that identity and does not require a new ledger row or tag.

When source or seed changes, build the parent and child in the same host and
session. Use the current runner with `--parent-seed`, `--parent-src`, and
`--parent-lib` as needed, and record every trial, minimum, median, maximum,
population variance, peak RSS, allocation counts, controlled-input and
own-source self-compile measurements, compiler `.text` bytes, own-source
compiler source bytes, own-source CLIF bytes, scaling outputs, the seven engine
`Ir` rows, caps, and instrument limits. Check emitted CLIF against the seed and
check scaling outputs before timing. The hard gate is the deterministic
Callgrind `Ir` allowance on the seven rows of `## Engine instruction counts`:
each row requires `delta * 1000 <= parent` (+0.10% allowance) with exact
integer arithmetic using the normalized compiler pathname, parent/child output
sha256 equality, and for controlled-input self-compile output sha256 equal to
the child seed sha256; equality and negative delta pass. Wall medians,
own-source self-compile median wall time, compiler `.text` bytes, source bytes,
CLIF bytes, and peak RSS are recorded as cost with no absolute rejection for
added compiler code; no normalized compile-rate gate is applied. Callgrind
guest `Ir` includes process startup, Valgrind changes the execution
environment, the result is not a wall-time, cache, or RSS measurement, and one
Callgrind pass per input is deterministic at the same normalized pathname.
There is no wall-time threshold, waiver, or CI timing assertion.

The preserved k39 workload values are in `BENCHMARKS.md`; older compiler
baseline documents and records are at `pre-cleanup:benchmarks/compiler/RESULTS.md`
and `pre-cleanup:docs/PERFORMANCE_BASELINE.md`. They are historical evidence,
not a substitute for a new immediate-parent measurement. The current runner
and protocol are in `benchmarks/compiler/README.md` and
`benchmarks/workloads/README.md`.
