# Maintenance benchmarks

This directory contains the bounded parent/child Callgrind runner for an
approved toolchain maintenance tier. The runner is `benchmarks/maintenance/run.sh`.
It is not invoked by CI and does not add a timing threshold or a quiet-host check.

## Commands and flags

Materialize the immediate parent and use a scratch output path for a trial run:

```sh
PARENT=/path/to/materialized/parent
bash benchmarks/maintenance/run.sh \
  --seed current/frozen.clif \
  --parent-seed "$PARENT/current/frozen.clif" \
  --stdlib-root stdlib/lib \
  --parent-stdlib-root "$PARENT/stdlib/lib" \
  --workloads-root benchmarks/workloads \
  --parent-workloads-root "$PARENT/benchmarks/workloads" \
  --asm assembler/target/release/talma_assembler \
  --parent-asm "$PARENT/assembler/target/release/talma_assembler" \
  --out /tmp/talma-maintenance.md
```

The flags are:

- `--seed <path>`: child seed CLIF; default `current/frozen.clif`.
- `--parent-seed <path>`: parent seed CLIF. If omitted, the child seed is used.
- `--parent-root <path>` (alias `--parent`): parent tier root. It supplies
  `current/frozen.clif`, `stdlib/lib`, `benchmarks/workloads`, and
  `assembler/target/release/talma_assembler` when the corresponding explicit
  parent flag is absent.
- `--stdlib-root <path>` (alias `--stdlib`): child stdlib root passed as the
  only Talma `-I` root; default `stdlib/lib`.
- `--parent-stdlib-root <path>` (alias `--parent-stdlib`): parent stdlib root;
  default is the child root unless `--parent-root` is supplied.
- `--workloads-root <path>` (alias `--workloads`): child workload source root;
  default `benchmarks/workloads`.
- `--parent-workloads-root <path>` (alias `--parent-workloads`): parent workload
  source root; default is the child root unless `--parent-root` is supplied.
- `--asm <path>`: child assembler used for the child compiler and child Talma
  workload builds; default `assembler/target/release/talma_assembler`.
- `--parent-asm <path>`: parent assembler used for the corresponding parent
  builds; default is the child assembler unless `--parent-root` is supplied.
- `--src <path>` and `--lib <path>`: child compiler source and include root used
  for the A/B/C fixed-point check; defaults are `current/src/compiler.talma` and
  `current/lib`.
- `--host-limitation <text>`: nonempty limitation recorded when wall time is not
  measured. The default states the Callgrind instrumentation limitation.
- `--out <path>`: record path; default `BENCHMARKS.md`. Use `/tmp/...` for a
  scratch record.

The parent and child compilers are built from their respective seeds and
assemblers. Each Talma workload is built with its respective compiler, stdlib
root, workload root, and assembler. C `-O0`, C `-O2`, and Rust `-O` peers are
built from the child workload sources. The runner checks A/B/C emission against
the child seed and compares raw stdout from parent Talma, child Talma, C-O0,
C-O2, and Rust with `cmp` at every recorded Callgrind row. A mismatch stops the
run before a record is written.

## Callgrind protocol

Each recorded row runs parent and child Talma under:

```sh
valgrind --tool=callgrind \
  --callgrind-out-file=<scratch>/<run>.callgrind --quiet \
  <talma-binary> <workload-arguments>
callgrind_annotate --threshold=100 <scratch>/<run>.callgrind
```

Callgrind runs inherit `RLIMIT_AS=32000000000` bytes and a 120 s wall cap. They
do not inherit a CPU cap. Compilation uses a 4000000000-byte `RLIMIT_AS` and a
60 s wall cap. The runner checks Callgrind stdout against the normal five-way
reference output. It reads `PROGRAM TOTALS` and the `sort_map` `sift` function
row from the threshold-100 annotation. Missing, unreadable, nonpositive, or
ambiguous counts stop the run.

The total-`Ir` table contains the five workloads at their largest sizes and
`sort_map` at `800000`. The sift table contains `sort_map` at `800000` and
`3200000`. Delta is child minus parent. The ratio is child divided by parent.
The `sort_map/sift regression` condition is `absent` only when child sift `Ir`
is at most parent sift `Ir` at both sizes; otherwise it is `present`. These are
recorded measurements, not row-order or performance acceptance rules. Child
`Ir` may exceed parent `Ir`.

The runner writes the marked `maintenance` section through
`benchmark_summary.write_section`. It does not hand-edit measured values. The
section records the ledger tier and parent, seed path/size/sha256, both assembler
paths, the fixed-point sha256, five-way output parity, the Callgrind tables, and
the sift consistency state.

This runner records Callgrind only. It writes `wall time` as
`not measured; host limitation stated` and includes a nonempty host limitation.
A record with `wall time` equal to `measured in Workloads section` is accepted
only when the existing Workloads section passes `validate_workload_record()` and
the host limitation contains an explicit quiet-host statement. Callgrind wall
time is instrumentation overhead and cannot support a production wall-time
claim.

## Instrument limits

Dynamic `Ir` includes process startup and reflects the Valgrind execution
environment. It is not production hardware instruction count, cycle count, RSS,
or wall time. Function attribution uses binary symbols; inlining and
compiler-generated boundaries can merge or shift attribution. Callgrind does
not model the full cache hierarchy or branch prediction by default. Output
parity establishes byte equality for the recorded inputs, not memory safety or
a performance result.
