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
reports positive and fault arms separately and fails if one is accepted.

## Layout policy

`tests/layout_policy.json` is the machine-readable rules schema for the reset.
It selects `copy-identity` and records the mechanism order: padding-function
insertion, function-order permutation, then link or alignment variation. A
later mechanism is considered only after the previous mechanism fails in
scratch. The validator checks structured data only; it does not parse
documentation phrases.

For a numeric layout study, use scratch copies only. Insert a syntactically
inert padding function into a scratch CLIF seed for the compiler binary, and
an unused function into a scratch workload source. Calibrate `.text` size and
symbol addresses with `size` and `nm -n` or `objdump -t`, and record controlled
symbol-address shifts. Before timing, use `cmp` to require byte-identical
self-compile CLIF against `current/frozen.clif` and byte-identical scratch
workload output at the official tested sizes. Official sources, seeds,
workloads, peers, records, protocol, and assembler remain protected; scratch
copies are the only inputs that may change.

The reset does not run this study and needs no live evidence file. A future
`numeric` record requires `tests/layout_evidence.json` with exactly the ten
fields validated by `tests/structural.py`, alongside the policy in
`tests/layout_policy.json`.

The layout measurements are limited to a single host and session.
Process-start timing includes startup and cannot separate compile phases.
Perf excludes kernel time and has no line-level cost. An address shift alone
does not prove a microarchitectural cause; padding may shift multiple symbols
and data addresses.

The falsifier is: no tested mechanism produces a controlled shift of at least
64 bytes in a hot function with byte-identical output, or wall spread is within
repeat noise with constant instruction counts and no reproducible direction.
That falsifier bars any waiver, normalization, or timing-threshold policy.
Waiver, normalization, a timing threshold, and a CI timing assertion are
disabled in the policy.

## Restored memcheck limits

V13 and U12 use `tests/legacy.py::valgrind_clean`, which runs the executed
fixture under Valgrind with `--leak-check=full --error-exitcode=99`. The arm
requires return code 0, `ERROR SUMMARY: 0 errors`, no invalid read or write
report, and zero definite leaks. Memcheck checks the executed fixture for
invalid accesses, reported errors, and definite leaks. It cannot see RC
imbalance. Its slowdown bars timing claims from those runs. The result does
not establish general memory safety or leak cleanliness beyond the instrument
and fixture conditions. If Valgrind is absent, the arm fails closed; it does
not skip the retained check.

The four required properties are memory safety, bounded memory, clean public
ownership, and reusable-process cleanup. Process exit cannot hide retained
state. Open debt and its falsifiers are recorded in `docs/FINDINGS.md`.
