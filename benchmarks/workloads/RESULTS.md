# Workload results

No new timing result is recorded by the clean-break reset. The reset runs `bash benchmarks/workloads/run.sh --check`, which checks byte-for-byte output parity and writes no record. The compiler source and seed are byte-identical to ledger parent `c5f915c81126188a84303373c5c797fa6c8ef648`.

A future timing run must use the full runner protocol on a quiet machine and replace this current-state note with its measured rows and conditions. Output parity alone is not a performance result.
