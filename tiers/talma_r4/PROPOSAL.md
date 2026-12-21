# talma_r4 proposal: collection failure channel

As-built record for the fourth tier of the representation and sequencing
prerequisite arc (`talma_prereqs/ARC-PROPOSAL.md` §8.2, `talma_r4` entry).
Baseline `main`: `17286308fab403465135a167e8a78cf282c25490`, working tree
clean. Parent seed: `talma_r3/frozen.clif`, 1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`. Parent
compiler source: `talma_r3/src/compiler.talma`, 12208 lines, 629075 bytes,
sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`.
Parent gate facts: `talma_r3/check-step.sh`, 14624 lines, 826984 bytes, sha256
`bcb69b641101f68744b13af418f8cbb4acfc3ada26783218574b2ea6167dea1d`.

**Evidence labels.** A claim is measured when it names the command, instrument,
conditions, and output; derived when it names premises and the step;
hypothesis when it names the observation that would settle it; provisional when
a later tier owns the observation. Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, and decision

`talma_r4` probes `Option`/`Result` accessors against trapping collection APIs,
the existing `Error` variants, `std/fallible` precondition order and
sentinel-to-error mapping, and no-partial-write behavior, and freezes
`talma_prereqs/FAILURE-CHANNEL.md`. It is a decision and probe tier. It copies
`talma_r3/src/compiler.talma` and `talma_r3/frozen.clif` byte-identically, adds
no `.talma` module under `talma_prereqs/lib/`, changes no compiler, library,
runtime, assembler, driver, or platform behavior, and makes no performance
claim and no compile-time scaling claim. It adds no item 5 library, no JSON
parser or serializer, and no float type or operation.

The decision record selects option (a): retain trapping accessors with `exit
136` for bounds and capacity, and keep recoverable `Option`/`Result` values
where recovery matters. Under option (a), existing `Map`/`Set` `Option` returns
and `std/fallible` wrappers cover the recovery paths for the named tools; a
future `std/pre/` module or later API tier would need additional accessors only
on a named tool trigger and with a registry row in `talma_r10`, and no such
module is implemented here. Option (b) is rejected because wholesale switching
changes pinned signatures and requires a later bounded migration tier and gate
plan. Option (c) is rejected because the existing eight `Error` variants and
wrapper mappings cover the measured collection channel; malformed JSON and
schema mismatch error variant gaps belong to item 5 with a proposed owner and
trigger. The selected option comes from the measured probe matrix, not from a
pre-written conclusion.

Scope as built: `talma_r4/{src/compiler.talma,frozen.clif,PROPOSAL.md,
RESULTS.md,FREEZE_READINESS.md,check-step.sh,test/}`,
`talma_prereqs/FAILURE-CHANNEL.md`, `.github/workflows/ci.yml`, `README.md`,
`BENCHMARKS.md`, `archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, and `STATE.md`
Open findings only. `talma_r1/*`, `talma_r2/*`, `talma_r3/*`,
`talma_prereqs/ARC-PROPOSAL.md`, `talma_prereqs/POLICY.md`,
`talma_prereqs/STRUCTURE-REGISTRY.md`, `talma_prereqs/NUMERIC-COMPARATOR.md`,
`talma_prereqs/OWNED-STORAGE.md`, `talma_prereqs/lib/std/pre/README.md`, the
three pinned old roots, `talma_o6/*`, older tier directories, `talma_build.sh`,
`assembler/`, `docs/history/`, and `archive/` are unchanged.

## 2. Failure channel contract and decision record

`talma_prereqs/FAILURE-CHANNEL.md` §4 records the failure channel contract:

- trapping accessors (`exit 136`) for `Array` and `Buffer` bounds and capacity
  failures, plus the pinned `String` accessor and `cmpBytes` preconditions;
- recoverable `Option`/`Result` values for `Map` missing keys, `Set`
  membership and absent updates, `std/fallible` wrappers, and `Buffer`
  conversion operations;
- caller contract errors for comparator total-order inconsistency;
- absent channels: no catchable trap channel, no collection bounds `Result`
  channel, no partial-write count, and no new `Error` variant.

The accessor surface is pattern matching over `Some`/`None` and `Ok`/`Err`; the
direct generic field accessor surface is not part of the public contract, and
`talma_r4` introduces no new accessor name. The record keeps the 21
`std/fallible` wrappers' argument order, precondition order, sentinel-to-error
mapping, errno capture through `IoError`, and the rule that a precondition
failure returns `Err` without calling the old function or libc. It records the
combined precondition cases, the no-partial-write contract for buffer and path
wrappers, the `writeAllR` full-write and zero-progress limit, and the trigger
for revisiting the missing partial-write count.

## 3. Fixtures and probe results

`talma_r4/test/` holds twenty-two fixture files plus the decision validator and
CI policy:

- `option_result_accessors.talma`: `some`/`none`, `ok`/`err`, nested
  `Option (Option i64)`, `Result (Option i64) Error`, `Option String`,
  `Result String Error`, pattern match consumption and drop, and `argCountR`
  `Ok`/`Err` arms.
- `map_channels.talma`: empty `Map i64 i64`, `mapLookup` miss `None`,
  `mapRemove` absent unchanged, `mapInsert` equal key keeps one entry, remove
  and lookup over persistent bindings.
- `set_channels.talma`: empty `Set i64`, `setContains` miss 0, `setRemove`
  absent unchanged, duplicate `setInsert` keeps one entry, remove and membership.
- `error_variants.talma`: construct and match all eight `Error` variants with
  payloads, `Result` and `Option` wrappers, and drops.
- `fallible_args_bytes.talma`, `fallible_io.talma`, `fallible_env.talma`,
  `fallible_path.talma`, `fallible_stat.talma`, `fallible_dir.talma`: all 21
  `std/fallible` wrappers over success, precondition failure, sentinel mapping,
  errno mapping, controlled scratch-cwd paths, and output-buffer checks.
- `no_partial_write.talma`: snapshots output buffers across `stringToBytesR`,
  all five path wrappers, and `writeAllR` error arms including a closed-fd
  `Err IoError` arm with `EBADF`.
- eleven `trap_*.talma` fixtures: `Array` `arrGet` and `arrSet` out-of-range,
  `arrNew` negative and above-maximum capacity; `Buffer` `bufByte` and
  `bufSetByte` out-of-range, `bufNew` negative capacity, `bufPushByte` at the
  `4294967287` length limit with a fabricated `MkBuffer` cell, `bufAppendBytes`
  negative length, null source pointer, and length overflow past
  `4294967287`.
- `decision_check.py` validates `talma_prereqs/FAILURE-CHANNEL.md`.
- `ci_policy.py` checks the two-job CI matrix and the `talma_r4` gate line.

Every positive fixture exits 0 under the seed-built compiler with
`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, and a clean Valgrind memcheck
summary. Every trap fixture exits `136` with `ulimit -c 0` and is not
presented as a Valgrind-clean arm. `talma_r4/RESULTS.md` records exact `MFL`
lines, Valgrind summaries, host conditions, commands, emitted symbols, and
instrument limits. Derived cell allocation and complexity bounds with premises,
step, and falsifier are in `FAILURE-CHANNEL.md` §8 and are kept separate from
the measured fixture results.

## 4. Gate plan and inherited adaptations

`talma_r4/check-step.sh` copies the `talma_r3/check-step.sh` body with the
exact inherited adaptations listed in `talma_r4/FREEZE_READINESS.md` and
appends the R4 block before the final size line. The standard chain builds
parent `P` from `talma_r3/frozen.clif`, `P` emits `talma_r4` source to
`clif_A`, `A` emits to `clif_B`, and `B` emits to `clif_C`; gate (5) reports
`same` because compiler source and no-flag emission are unchanged, and gate (8)
requires the fixed point `clif_B == clif_C`.

The appended R4 block checks source and seed identity, fixed-point and
self-reproduction equality, zero marker and prelude, no top-level `use` or
`export`, decision-record validation and validator fire-on-fault mutations,
fixture presence, roots, and semantic anchors, positive compile/run,
interposer `MALLOC == FREE` and `LIVE == 0`, Valgrind positives with explicit
host skip, emitted symbols, trap exit 136, before-failing parent absence,
fire-on-fault arms, pins, docs, CI policy, executable checks, old-root manifest
hashes, and non-claims. The fire-on-fault arms mutate a scratch copy of a
`std/fallible` mapping branch, a fixture sentinel assertion, an `Array` guard,
a `Buffer` guard, and the no-partial-write wrapper error path, and require the
corresponding fixture or trap expectation to fail.

## 5. Carried r3 notes and findings

No finding is deleted. The three carried r3 notes are recorded here and in
`talma_r4/FREEZE_READINESS.md` for `talma_r10` consolidation without editing
frozen r3 files or `talma_prereqs/OWNED-STORAGE.md`:

1. `talma_prereqs/OWNED-STORAGE.md` §4 wording about empty `Array`/`Buffer`
   explicit free conflicts with pinned `arrFree`/`bufFree` behavior.
2. `talma_r3/RESULTS.md` overstates the `raw_array_buffer.talma` growth pointer
   assertion; the fixture asserts shared backing pointers while capacity
   remains and does not assert a growth pointer change after reallocation.
3. `talma_r3/check-step.sh` size and line count and sha256 are recorded and
   pinned when copying the gate: 14624 lines, 826984 bytes, sha256
   `bcb69b641101f68744b13af418f8cbb4acfc3ada26783218574b2ea6167dea1d`.

Carried findings remain in `STATE.md` Open findings and
`talma_prereqs/ARC-PROPOSAL.md` §10 with their owners and triggers: c1/c2
heap-data helper parameter and drop-placement behavior, `vtFindByTag`
cross-type tag collision with map/set root separation, `Map String (Result
String Error)` monomorphization depth, the `writeAllR` zero-progress and
missing partial-write count limit, `envGetR` pointer lifetime, closed-handle
behavior, the c7 `envGetIntoR` empty-value mapping, c7 `exit`/`free` extern
shapes, G5 Valgrind host condition, the lexer/poison/fault-algebra findings,
`Stat` allocation cost, T18 reuse non-fire, and the map/set algorithm verdicts
pending `talma_r5`.

## 6. Measurement and non-claims

`talma_r4` is a probe and decision tier. Compiler source and seed are
byte-identical to `talma_r3`, so no runtime or compiler-pass complexity
changes, no compile-time scaling set applies, and no runtime benchmark row is
added to `BENCHMARKS.md`. It makes no performance claim and no quiet-machine
timing claim. Instrument results are correctness, allocation balance, and trap
behavior evidence, not timing claims. Any future timing claim must follow
`docs/PERFORMANCE_DISCIPLINE.md` with commands, machine, caps, `N`, variance,
and instrument limits.

Falsifier for the scope claim: any diff to `talma_r1/*`, `talma_r2/*`,
`talma_r3/*`, `talma_prereqs/ARC-PROPOSAL.md`, `POLICY.md`,
`STRUCTURE-REGISTRY.md`, `NUMERIC-COMPARATOR.md`, `OWNED-STORAGE.md`,
`lib/std/pre/README.md`, `talma_o6/*`, a pinned old root, an older tier gate
or fixture, `talma_build.sh`, the assembler, compiler behavior, or the seed
hash. Falsifier for the failure channel decision: a wrapper loses a sentinel
distinction or changes a pinned old signature; a trap returns a recoverable
value without an error channel; a recoverable operation allocates or reports
failure outside the recorded contract; an existing `std/fallible` mapping
fixture fails; a precondition order changes; an error-path output buffer is
modified; or a decision-record validator mutation passes. Falsifier for the
decision-record claim: a mutation of the selected option statement,
trap/recoverable clause, precondition-order clause, sentinel mapping clause,
no-partial-write clause, error-variant relation, falsifier token, named tool
requirement, `talma_r10` registry amendment, or `talma_r9` trigger still passes
`decision_check.py`.

The `talma_r9` compiler-change trigger is not fired: a compiler change would be
required only if a named tool fixture cannot express its failure contract with
the pinned `Option`, `Result`, `Error`, and `std/fallible` surfaces or requires
a compiler-provided recovery channel, new accessor form, or new tagged type.

## 7. Non-claims

`talma_r4` makes no item 5 library claim, no JSON parser or serializer claim,
no float type or operation claim, no phase-2 tool benchmark or performance
claim, no compiler or pinned-root change claim, no new `.talma` module under `talma_prereqs/lib/` claim, no quiet-machine timing claim, no compile-time
scaling claim, and no new `Error` variant implementation claim. It does not
settle map and set algorithm verdicts, view or slice semantics, deep-stack
strategy, single-sourced compiler ownership, phase 2 tools, item 6 primitives,
concurrency, regions, or compiler self-modularization.
