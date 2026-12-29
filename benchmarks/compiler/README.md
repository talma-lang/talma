# Compiler benchmarks

The compiler benchmark corpus measures self-compilation and generated scaling
fixtures. The runner is `benchmarks/compiler/run.sh`; it is not a downstream
tool benchmark and makes no performance claim beyond its recorded conditions.

## Commands and flags

Check self-compile equality, controlled-input CLIF equality, and fixture
determinism without timing or writing a record:

```sh
bash benchmarks/compiler/run.sh --check
```

Run the full protocol with a materialized immediate parent and a scratch
output path:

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

Materialize the immediate parent through its `tier/<parent>` tag before
setting `PARENT`. The flags are:

- `--seed <path>`: child seed CLIF; default `current/frozen.clif`.
- `--src <path>`: child compiler root source; default
  `current/src/compiler.talma`.
- `--lib <path>`: child module root passed with `-I`; default `current/lib`.
- `--out <path>`: record path; default root `BENCHMARKS.md`. Use `/tmp/...` for
  a scratch record.
- `--parent-seed <path>`: build a parent compiler from the parent seed and run
  the same self-compile and scaling measurements. Parent and child runs use
  the same host and session.
- `--parent-src <path>`: parent compiler root source; default is the child
  `--src` path.
- `--parent-lib <path>`: parent module root; default is the child `--lib`
  path.
- `--asm <path>`: child assembler used for the child compiler build; default
  `assembler/target/release/talma_assembler`.
- `--parent-asm <path>`: parent assembler used for the parent compiler build;
  default is the child `--asm` path for ordinary tiers.
- `--check`: build the compiler from the seed with the selected child
  assembler, compile the selected source,
  compare emitted CLIF byte-for-byte with the seed, and compile the smallest
  generated fixture (single M=250) twice. When `--parent-seed` is supplied,
  check mode also builds the parent compiler with `--parent-asm` and verifies
  that the parent compiler compiling the selected child `--src`/`--lib` emits
  controlled-input self-compile CLIF byte-identical to the seed, printing a
  `controlled-input self-compile CLIF equals seed` check line. It performs no
  timing, has no quiet-machine requirement, writes no record, and exits
  nonzero on a mismatch or a missing selected assembler.

The current compiler source is `current/src/compiler.talma`; the current seed
is `current/frozen.clif`. The immediate parent is resolved through
`tier/<parent>` in `TIERS.md`. The seed is recorded by size and sha256; when
materializing a tier, use that tag commit's `current/frozen.clif`.

## Measurement protocol

A full run checks for any process above 5% CPU and exits nonzero before timing
or writing when the machine is busy. The compiler is built from the seed with
the locked assembler and `cc` under a 4 GB virtual-memory cap (`RLIMIT_AS`
4000000000 bytes) and a 60 s per-process cap (`RLIMIT_CPU` and a one-shot wall
watchdog). The timed path uses a blocking `Popen.wait` or
`Popen.communicate` with no timeout polling.

Self-compile compiles the selected source with `-I` the selected library root.
Before timing, emitted CLIF is compared byte-for-byte with the seed using
`cmp`. Controlled-input self-compile compiles the selected child `--src` with
`-I` the selected child `--lib` using both the parent and child compilers;
both emitted CLIF outputs are compared byte-for-byte with the child seed before
timing. The child controlled-input command equals the child own-source
self-compile command, so the child statistics are reused. Use one warm-up and
N=9 timed runs with `python3 time.perf_counter` around one process lifecycle
and a 60 s `SIGALRM` watchdog. Report every trial, minimum, median, maximum,
and population variance. An empty C process built with `gcc -O2` supplies the
empty-process floor under the same instrument.

A separate `os.fork`/`os.wait4` pass records `ru_maxrss` in KiB. A separate
`LD_PRELOAD` malloc/free interposer pass records malloc count, free count,
live count, and requested bytes. The record includes host, kernel, CPU, cores,
distro, Python, compiler toolchain, seed path/size/sha256,
source path/hash, library path, child and parent assembler paths, flags, caps,
N, warm-up, quiet-check result, host load average, CPU frequency, empty-process
floor, controlled-input identity, compiler `.text` instrument, controlled-input
and own-source self-compile trials, self-compile peak RSS, own-source compiler
source bytes, own-source CLIF bytes, compiler `.text` bytes, and instrument
limits.
The runner writes host load and frequency rows from the run that writes the
record; it does not require a manual post-edit.

Scaling fixtures are single-file M=250, 500, and 1000 chained definitions and
module roots K=10, 20, and 40 modules with `per=25` definitions each. Each
fixture uses the same fixture path and the same child include root for both the
parent and child compilers, and each compiler compiles each fixture twice with
the two CLIF outputs compared before timing. The record includes per-fixture
wall statistics, CLIF bytes and sha256, and per-step median ratios. Fixture
CLIF is assembled with the selected child or parent assembler before timing.

When the compiler sources, assembler sources, or seed change, the record
separates two views. The hard controlled-input engine check compares parent
and child compilers on the same fixed input: controlled-input self-compile and
the six fixed scaling fixtures require the child median at or below the parent
median, equality is accepted, and no margin or threshold is applied. Own-source
self-compile median wall time, compiler `.text` bytes, own-source compiler
source bytes, own-source CLIF bytes, and peak RSS are recorded as cost; adding
compiler code is not by itself a rejection, and no normalized compile-rate gate
is applied. Workload immediate-parent ordering and maintenance behavior are
unchanged. There is no timing threshold or CI timing assertion. Compiler
`.text` is the compiler object `.text` section size from `size -A` and excludes
data, loader, and runtime. Own-source compiler source bytes count the selected
root source file plus all `.talma` files recursively under the selected include
root.

If compiler sources, assembler sources, and the seed are byte-identical to the
immediate parent, the existing compiler section is historical and no new
compiler run or self-compile validation is required. Stdlib or workload source
changes select a workload record even when compiler identity holds. Combined
changes require both records. A documentation-only change records the same
identity and requires no new ledger row or tag. An assembler-only change
selects the immediate-parent benchmark path and requires a record naming both
assembler paths.

The measurement rules and instrument limits are in
`docs/PERFORMANCE_DISCIPLINE.md`; the preserved milestone record is in
`docs/PERFORMANCE_MILESTONE.md`.

## Instrument limits

- Timing includes process start and cannot separate read, load, parse,
  typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot
  attribute allocation sites, see non-libc storage or overreads, or detect
  every reference-count imbalance.
- Compiler `.text` is the compiler object `.text` section size from `size -A`;
  it excludes data, loader, and runtime.
- Own-source compiler source bytes count the selected root source file plus all
  `.talma` files recursively under the selected include root.
- CLIF equality checks determinism and self-reproduction only, not runtime
  correctness. Three sizes per shape support a scaling observation, not an
  isolated loader bound.

Older compiler result records and earlier design paths are historical and are
referenced only with the `pre-cleanup:` prefix. They are not current benchmark
inputs.
