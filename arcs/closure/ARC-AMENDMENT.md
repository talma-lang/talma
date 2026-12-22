# Closure arc amendment: talma_k5 compiler RC/drop-placement closure

## Stage split

This amendment splits the closure arc's fifth stage into two tiers without
dropping or reclassifying any carried row. `talma_k5` lands the compiler
RC/drop-placement closure for the new tracked finding `F078` (`source`
`closure:2`, `kind` `leak`). `talma_k6` resumes the original bottleneck
measurement and closure record stage over `F004`, `F008`, `F011`, `F029`,
`F035`, `F072`, and `F074`, including `current/BOTTLENECK_RESULTS.md` and
`arcs/closure/ARC-CLOSURE.md`.

`F008` and `F029` stay `documented` in `docs/FINDINGS.md`. Their one-cell
`Stat` measurement and re-justification move to `talma_k6`; neither row is
closed in `talma_k5`. `F078` is a new leak row tied to the `F008`/`F029`
measurement: each `statPath` call returns one 48-byte `Stat` cell, and the
parent compiler left one original binding cell live per call while dropping
only the incremented alias.

## Verified stop facts and mechanism

The proposal's earlier premise for the bottleneck stage stated that the
`dir_walk` workload was not a leak and expected `MALLOC == FREE`, `LIVE == 0`,
and `MALLOC > 0` on the current seed. That premise is false on the baseline
seed `tiers/talma_k4/frozen.clif` (1275431 bytes, sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`).

`(measured)` The parent compiler `P` was built from
`tiers/talma_k4/frozen.clif` with `assembler/target/release/talma_assembler`
and `cc`, then compiled the minimal reproducer
`current/test/f078_stat_binding_drop.talma` and
`benchmarks/workloads/dir_walk/dir_walk.talma` with `-I stdlib/lib`. Runs used
the inline libc `malloc`/`free` interposer (`LD_PRELOAD`) with 32 GB vmem and
60 s CPU caps on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9
9950X3D 16-Core Processor, 32 cores). Results:

- Minimal fixture: exit 0, `MFL 1 0 1`; Valgrind 3.28.1 reports
  `definitely lost: 48 bytes in 1 blocks` and `ERROR SUMMARY: 1 errors from 1
  contexts`.
- Nested-let control `current/test/f078_nested_let_control.talma`: exit 0,
  `MFL 1 1 0`; Valgrind `ERROR SUMMARY: 0 errors from 0 contexts`.
- `dir_walk` at 1024 files: output `1024 40 50200`, exit 0,
  `MFL 1108 45 1063`; Valgrind reports
  `definitely lost: 51,024 bytes in 1,063 blocks` and
  `ERROR SUMMARY: 146 errors from 146 contexts`.

`(derived)` The emitted CLIF for the minimal fixture shows
`v2 = call %D$$std_2fstat$$statPath(v0, v1)`, `v3 = call %talmaIncRc(v2)`,
field reads and `call %talmaDropT$$std_2fstat$$Stat(v3)` using `v3` only, and
no drop of `v2`. The reference count goes `1 -> 2 -> 1`, leaving the original
binding cell live. The match lowering binds a synthetic temporary to `s`; the
rewritten body wraps that alias in `talmaIncRc(tVar s)`, and
`paramEscapesFix` counted the direct `(talmaIncRc s)` let value as an escape of
`s` through its general `TLet`/`TCall` escape rule, so `placeDeadDropPT` stopped
before dropping the original binding; the child change adds `incAliasOfVar` and
a `TLet` arm that does not count the direct incremented alias as an escape of
`s`.

`(measured)` After the child compiler change in `current/lib/cmp/borrow.talma`,
the minimal fixture records `MFL 1 1 0` (`MALLOC == FREE`, `LIVE == 0`,
`MALLOC > 0`) and Valgrind `ERROR SUMMARY: 0 errors from 0 contexts`; the
nested-let control stays `MFL 1 1 0`; and `dir_walk` records
`MFL 1108 1108 0` at 1024 files, `MFL 4180 4180 0` at 4096 files, and
`MFL 16468 16468 0` at 16384 files with outputs `1024 40 50200`,
`4096 40 200677`, and `16384 40 802777`, with Valgrind clean at 1024 files.
The new seed `current/frozen.clif` is 1277522 bytes with sha256
`4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`. The
compiler benchmark parent-versus-child delta stays within the pre-stated 10%
margin with no timing threshold in CI.

## Frozen record preservation

`arcs/closure/ARC-PROPOSAL.md` stays unchanged, including all 22 inventory
rows and the staged plan text. This amendment is additive and does not edit
the proposal or any other existing file under `arcs/`.

`benchmarks/workloads/RESULTS.md`, `benchmarks/workloads/dir_walk/dir_walk.talma`,
and `benchmarks/compiler/RESULTS.md` stay unchanged. The workload timings and
byte-equal outputs in `benchmarks/workloads/RESULTS.md` are unaffected by the
leak and the record made no leak claim; the workload source stays unchanged.
The static checker `current/test/closure_policy.py` pins those frozen records
by sha256 and the closure policy arms reject mutations to them.

## talma_k6 resumed scope

`talma_k6` resumes the bottleneck measurement and closure record stage:
`F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074`;
`current/BOTTLENECK_RESULTS.md`; and `arcs/closure/ARC-CLOSURE.md`. Its
evidence rules stay those of `arcs/closure/ARC-PROPOSAL.md`: before-failing and
after-passing evidence where applicable, interposer and Valgrind evidence with
host skips named and instrument limits stated, fire-on-fault arms for gate
changes, and no timing threshold in CI.

## Non-claims and falsifiers

`(derived)` `talma_k5` makes no performance claim beyond the recorded
compiler benchmark delta and the functional leak evidence above. The
interposer counts libc `malloc`/`free` calls only and cannot attribute
allocation sites, see overreads, or observe non-libc storage. Valgrind sees
definite leaks and invalid accesses under its runtime, not live compiler
refcount internals. The compiler-change scope is one source file,
`current/lib/cmp/borrow.talma`, plus the regenerated seed.

Falsifiers: a missing carried row in `docs/FINDINGS.md`, a changed frozen
record sha256, a `F078` measurement that still shows `LIVE > 0` on the child
compiler, a nested-let control that leaves `MALLOC == FREE` or reports an
invalid access, a `dir_walk` output mismatch, or a compiler benchmark metric
increase above the 10% margin.
