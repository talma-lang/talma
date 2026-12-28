# Compiler benchmark protocol

The compiler benchmark builds the current compiler from its seed and measures the same compiler on a quiet machine. A full run writes `benchmarks/compiler/RESULTS.md`; a check-only run does not write a timing record.

For the clean-break reset, the compiler source and seed are byte-identical to the ledger parent. The reset therefore records identity and runs the behavioral fixed-point gate, not a new timing benchmark. Use the parent ledger row and the measured reset evidence for provenance.
