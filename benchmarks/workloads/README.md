# Workload benchmark protocol

Run `bash benchmarks/workloads/run.sh --check` for deterministic output parity
across Talma, C `-O0`, C `-O2`, and Rust `-O`. This mode performs no timing and
writes no result record. A full run executes the fixed workload and size matrix,
warms up once, performs nine timed runs, measures peak RSS, and writes the
workloads section of the root `BENCHMARKS.md` only on a quiet machine.

The reset runs the check mode and records no new timing rows. Workload names and
sizes are defined by the runner; do not infer performance from output parity.
The parent gate separately executes parent/child output parity for the fixed
probe and every workload at all three sizes. Full runs report every timed trial
with minimum, median, maximum, and population variance and preserve the compiler
section in the root summary.
