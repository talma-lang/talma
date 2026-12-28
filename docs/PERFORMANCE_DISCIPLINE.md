# Performance discipline

## Measurement rules

A compiler or runtime change is measured against the immediate parent commit
named in `TIERS.md`, on the same host and in the same session. The parent state
is materialized from that commit's `current/` tree. The child must be strictly
below the parent on the self-compile median wall-time measurement when source
or seed changes. A source-and-seed-identical change records that identity and
runs no benchmark.

Use one warm-up and N timed runs, and report every trial, the minimum, median,
maximum, and population variance. Record host, compiler, seed, source, flags,
resource caps, and the instrument. Wall time includes process startup. Peak RSS
uses a separate `os.fork`/`os.wait4` pass with `ru_maxrss`; it has no phase
attribution. Malloc/free interposition and Valgrind report their own limits and
do not imply leak cleanliness when the instrument is not leak-check enabled.

Output parity is checked byte-for-byte on the fixed probe and all five workloads
at all three sizes before any timing. A mismatch is a failure, not a variance
result. The parent gate also executes an output-mutation fault arm.

## Claims and gates

No CI timing assertion is added. The immediate-parent gate retains its strict
child-below-parent self-compile median assertion when source or seed changes;
there is no regression margin or waiver. No unproven performance, memory-safety,
bounded-memory, ownership, or reusable-process cleanup claim is made. Every
retained behavioral check has a positive arm and a fire-on-fault arm. The gate
reports the number of fault arms and fails if one is accepted.

The four required properties are memory safety, bounded memory, clean public
ownership, and reusable-process cleanup. Process exit cannot hide retained
state. Open debt and its falsifiers are recorded in `docs/FINDINGS.md`.
