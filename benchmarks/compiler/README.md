# Compiler benchmark protocol

The compiler benchmark builds the current compiler from its seed and measures
the same compiler on a quiet machine. A full run writes the compiler section of
the root `BENCHMARKS.md`; a check-only run does not write a timing record.

For the clean-break reset, the compiler source and seed are byte-identical to the
ledger parent. The reset therefore records identity and runs the behavioral
fixed-point gate, not a new timing benchmark. Use the parent ledger row and the
measured reset evidence for provenance.

For a non-identity child, pass the materialized parent's source and library as
well as its seed:

```sh
bash benchmarks/compiler/run.sh \
  --seed current/frozen.clif \
  --src current/src/compiler.talma --lib current/lib \
  --parent-seed <parent>/current/frozen.clif \
  --parent-src <parent>/current/src/compiler.talma \
  --parent-lib <parent>/current/lib
```

The parent compiler uses `--parent-src` and `--parent-lib`; the child compiler
uses `--src` and `--lib`. The immediate-parent gate requires the child
self-compile median to be strictly below the parent when source or seed changes;
there is no regression margin or waiver. Each timed measurement records every
trial after one warm-up, with minimum, median, maximum, and population variance.
The root summary preserves the workload section when a compiler run completes.
