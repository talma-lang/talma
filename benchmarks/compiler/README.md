# Compiler-performance baseline

`benchmarks/compiler/run.sh` measures compiler compile-time performance and
writes `benchmarks/compiler/RESULTS.md`. The committed record is the baseline
for the `talma_h3` tier. The `talma_h3` tier copies the nineteen compiler
source files and `frozen.clif` from `tiers/talma_h2/` byte-identically (copy
identity 20/20, seed delta 0); the baseline tier changes no compiler source and
no loader pass. This is not a phase-2 tool benchmark and makes no performance
claim beyond the recorded measurements.

## Commands

Default run (writes `benchmarks/compiler/RESULTS.md`):

```sh
bash benchmarks/compiler/run.sh
```

Flags:

- `--seed <path>`: seed CLIF, default `current/frozen.clif`.
- `--src <path>`: tier compiler root source, default
  `current/src/compiler.talma`.
- `--lib <path>`: module root passed with `-I`, default `current/lib`.
- `--out <path>`: record path, default `benchmarks/compiler/RESULTS.md`.
- `--parent-seed <path>`: build a parent compiler from the parent seed, run the
  same measurements, and emit the parent-versus-child delta for self-compile
  wall time, peak RSS, allocation counts, and each scaling fixture median.
  Parent and child runs must use the same host and session.
- `--check`: no quiet-machine requirement, no timing, and no output write.
  Build the compiler from the seed, compile the tier source and compare the
  emitted CLIF byte-for-byte with the seed, then compile one smallest generated
  fixture twice and compare the two CLIF outputs; exit nonzero with a
  diagnostic on any mismatch.

Example check:

```sh
bash benchmarks/compiler/run.sh --check
```

## Protocol

- A full run checks for any process above 5% CPU and exits nonzero before
  timing or writing when the machine is busy.
- The compiler is built from the seed with `talma_assembler` and `cc` under a
  4 GB vmem cap (`ulimit -v 4000000` / `RLIMIT_AS`), with a 60 s per-process
  cap (`RLIMIT_CPU` and a one-shot 60 s wall watchdog that kills the child on
  expiry). The timed path blocks in `Popen.wait`/`Popen.communicate` with no
  timeout argument and no sleep polling.
- The self-compile workload compiles `current/src/compiler.talma` with
  `-I current/lib`. Before timing, the emitted CLIF is compared byte-for-byte
  with the seed using `cmp`. One warm-up and N=9 timed runs use
  `python3 time.perf_counter` around one process lifecycle with a blocking
  `Popen` wait and a 60 s `SIGALRM` watchdog kill (no timeout polling); the
  record reports min, median, max, and population variance, and an
  empty-process instrument floor from an empty C process under the same
  instrument.
- A separate peak-RSS pass runs the compile under `os.fork`/`os.wait4` and
  records `ru_maxrss` (KiB). A separate `LD_PRELOAD` malloc/free interposer
  pass records malloc count, free count, live count, and requested bytes.
- Scaling workloads generate single-file sources with 250, 500, and 1000
  chained definitions, and module roots importing K=10, 20, and 40 modules of
  25 definitions each (total 250, 500, and 1000 definitions). Each fixture is
  compiled twice with byte-identical CLIF checked before timing, then measured
  with one warm-up and N=9 timed compiles and reported with min/median/max/
  variance, CLIF bytes, CLIF sha256, and per-step median ratios.
- The record conditions include host, kernel, CPU, cores, distro, Python,
  compiler toolchain, assembler path, seed path/size/sha256, source path/hash,
  caps, N=9, warm-up 1, quiet-machine result, host loadavg, cpu frequency,
  empty-process floor, and the timing, peak-RSS, and interposer instruments.
- The runner measures and emits the `host loadavg` row from `/proc/loadavg`
  and the `cpu frequency` row from
  `/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq` in kHz divided by
  1000 with three decimals, with a documented fallback to `/proc/cpuinfo`
  `cpu MHz` when the sysfs file is absent. Both rows are written by the run
  that writes the record; no manual post-edit insertion is used.

## Pre-stated regression margin

For this tier and later tiers, a regression is a parent-to-child relative
increase above 10% in self-compile median wall time, self-compile peak RSS,
any interposer count (malloc, free, live, requested bytes), or any matched
scaling fixture median, measured on the same host and session with N=9. A
regression beyond 10% is either fixed or recorded as an accepted measured
tradeoff in the tier's `FREEZE_READINESS.md` with both measured values, the
reason, the owner, and the closure criterion. No timing threshold is a
pass/fail rule, no CI job asserts a wall-clock value, and `--check` performs no
timing.

## Fixture shapes

- Single-file: `M=250`, `M=500`, and `M=1000` chained definitions in one root
  file, following the retained `tiers/talma_m1/measure-scaling.py` shape.
- Modules: `K=10`, `K=20`, and `K=40` modules of `per=25` definitions each,
  following the retained `tiers/talma_o5/measure-scaling.py` shape.

## Instrument limits

- Timing includes process start and cannot separate read, load, parse,
  typecheck, or emit phases, nor user from system time.
- Peak RSS includes the loader and runtime and has no phase attribution.
- The interposer sees libc `malloc`/`free` calls and requested bytes; it cannot
  attribute allocation sites, see overreads, or detect reference-count
  imbalance.
- CLIF equality checks determinism and self-reproduction only, not runtime
  correctness.
- Three sizes per shape support an observation of scaling, not an isolated
  loader bound.
