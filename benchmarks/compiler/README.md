# Compiler benchmarks

The compiler benchmark corpus measures self-compilation and generated scaling
fixtures. The runner is `benchmarks/compiler/run.sh`; it is not a downstream
tool benchmark and makes no performance claim beyond its recorded conditions.

## Commands and flags

Check self-compile equality and fixture determinism without timing or writing
a record:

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
  check mode also builds the parent compiler with `--parent-asm`. It performs
  no timing, has no quiet-machine requirement, writes no record, and exits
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
`cmp`. Use one warm-up and N=9 timed runs with `python3 time.perf_counter`
around one process lifecycle and a 60 s `SIGALRM` watchdog. Report every trial,
minimum, median, maximum, and population variance. An empty C process built
with `gcc -O2` supplies the empty-process floor under the same instrument.

A separate `os.fork`/`os.wait4` pass records `ru_maxrss` in KiB. A separate
`LD_PRELOAD` malloc/free interposer pass records malloc count, free count,
live count, and requested bytes. The record includes host, kernel, CPU, cores,
distro, Python, compiler toolchain, seed path/size/sha256,
source path/hash, library path, child and parent assembler paths, flags, caps,
N, warm-up, quiet-check result, host load average, CPU frequency, empty-process
floor, and instrument limits.
The runner writes host load and frequency rows from the run that writes the
record; it does not require a manual post-edit.

Scaling fixtures are single-file M=250, 500, and 1000 chained definitions and
module roots K=10, 20, and 40 modules with `per=25` definitions each. Each
fixture is compiled twice and the two CLIF outputs are compared before timing.
The record includes per-fixture wall statistics, CLIF bytes and sha256, and
per-step median ratios. Fixture CLIF is assembled with the selected child or
parent assembler before timing. When the compiler sources, assembler sources,
or seed change, the immediate-parent gate requires strict child-below-parent
self-compile median wall time; there is no regression margin, waiver, timing
threshold, or CI timing assertion.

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
- CLIF equality checks determinism and self-reproduction only, not runtime
  correctness. Three sizes per shape support a scaling observation, not an
  isolated loader bound.

Older compiler result records and earlier design paths are historical and are
referenced only with the `pre-cleanup:` prefix. They are not current benchmark
inputs.
