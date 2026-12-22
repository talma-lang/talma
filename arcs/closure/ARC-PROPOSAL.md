# Closure arc proposal: leak and bottleneck closures

## Objective and authority

This arc closes or re-justifies every carried leak and performance bottleneck in
`docs/FINDINGS.md` and adds the missing tuple/destructuring correctness row
`F077`. The arc is bounded by the baseline below, the staged split, and the
closure evidence rules in this record. Each tier keeps the inherited gate,
pins, closure records, and tracked-register coverage green.

Authority for a closure is the recorded evidence in the tracked register row,
the tier record (`current/FREEZE_READINESS.md` and retained `tiers/<tier>/`
records), and the cited reproducers or measurements. A closure is complete only
when the evidence rules in this record are met. No carried row is deleted.

## Current-baseline facts

`(measured)` Baseline `main` is clean at
`cc9257ac45f14d550dbc40e5b763b1d3138b5405` (`docs: update development
ledger`), after merge commit `dd2898cd7751df2e2d5a38b68c5ee6ccd0acc09b`
(`talma_h3`) and ledger commit `cc9257a`. Merge CI run `51112893212` is green:
`check` success in 11m58s (718 s) and `platform-arm64` success in 1m5s (65 s).
Ledger CI run `51112912044` is green and took the docs-only fast path (`check`
5 s, `platform-arm64` 5 s). CI timeouts are 20 minutes for `check` with a
16-minute 80% ceiling and 15 minutes for `platform-arm64` with a 12-minute 80%
ceiling.

`(measured)` Baseline `current/` is `talma_h3` with 29 files; `tiers/` has 54
retained tiers and no `tiers/talma_h3/`; `arcs/` has `compiler`, `prereqs`,
`strings`, and `surface`, and no `arcs/closure/`. The baseline seed
`current/frozen.clif` is 1232448 bytes with sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; the source
root `current/src/compiler.talma` sha256 is
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; the
nineteen compiler source files total 632428 bytes. `docs/FINDINGS.md` has 76
carried rows (`prereqs:7:1..51`, `compiler:7:1..25`) validated by
`current/test/findings_policy.py`.

`(measured)` Committed compiler baseline `benchmarks/compiler/RESULTS.md`
records a self-compile median of 0.665344 s, peak RSS 151192 KiB, interposer
`malloc=3668348 free=55 live=3668293 requested_bytes=114703032`, and self-compile
seed equality `cmp` exit 0 on host `hakim-linux` (`Linux 7.3.8-378.current`,
AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores), seed and source above, `-I
current/lib`, N=9 best-of-9 with one warm-up, 4 GB vmem and 60 s per-process
caps. These are single-host single-session measurements and are not a phase-2
tool benchmark.

`(derived)` `talma_k1` rotates the baseline `current/` to `tiers/talma_h3/`
(29 files, same modes) and keeps the nineteen compiler source files and
`frozen.clif` byte-identical in `current/` (copy identity 20/20 against
`tiers/talma_h3/`, seed delta 0). `talma_k1` changes no compiler source or seed
byte; the parent-versus-child compiler benchmark delta is 0 (derived) by copy
identity. Falsifier: any compiler source or seed byte difference between
`current/` and `tiers/talma_h3/`, or any parent-versus-child emitted CLIF sha
difference.

## Stage plan

The arc lands in five stages. A stage may be split further by an amendment;
this proposal does not drop a carried row.

### talma_k1: closure arc intake, register grammar, and first closures

`talma_k1` creates `arcs/closure/ARC-PROPOSAL.md`, retires the non-shipped
CHAMP collision prototype findings, closes the compiler process-lifetime buffer
findings by a measured bound and recorded rationale, extends the findings
register grammar with `closure:<n>` source keys, adds correctness row `F077`
for the tuple/destructuring no-malloc segfault, rotates `talma_h3` to
`tiers/talma_h3/`, and changes no compiler source or seed. Closure evidence is
recorded in `current/FREEZE_READINESS.md`, `docs/FINDINGS.md`, and this record.

### talma_k2: compiler RC and drop placement

`talma_k2` closes `F027`/`F065` (`MFL 5 1 4`), `F020` (direct String-literal
temporary), and `F045` (`MFL 17 1 16`) with a compiler source change, a new
seed, before-failing and after-passing reproducers, interposer and Valgrind
evidence with host skips named, fire-on-fault arms, and a compiler benchmark
parent-versus-child delta under the pre-stated 10% margin.

### talma_k3: literal, tuple, and F3 defects

`talma_k3` closes `F069` (`bufPushDec` i64-min), `F077` (tuple/destructuring
no-malloc segfault), and the related F3 `malloc` requirement `F013`/`F061`,
with a compiler source change, a new seed, before-failing and after-passing
reproducers, interposer and Valgrind evidence where available with host skips
named, fire-on-fault arms, and a compiler benchmark delta.

### talma_k4: tool-shaped benchmark workloads

`talma_k4` adds the missing tool-shaped benchmark workloads named in
`docs/PERFORMANCE_DISCIPLINE.md` and closes or re-justifies `F037`/`F051` with
committed benchmark scripts, peer sources, README protocol, and RESULTS records.
It asserts no timing threshold.

### talma_k5: bottleneck measurement and closure record

`talma_k5` measures and closes or re-justifies `F008`/`F029` (`Stat`
allocation), `F035` (A6/A7 helper overhead), `F004` (map/set comparison), `F011`
(reuse non-fire), `F072` (CI duration), and `F074` (loader scaling), and writes
`arcs/closure/ARC-CLOSURE.md` with every carried leak and performance row
resolved or re-justified with recorded evidence.

## Carried row inventory

Leak and performance rows carried from the frozen closure records:

| id | kind | owner | reproducer or pointer | trigger | planned tier | closure criterion |
|---|---|---|---|---|---|---|
| F020 | leak | compiler/literal temporary tier | pointer strings closure and `tiers/talma_c7/FREEZE_READINESS.md`; direct String-literal temporary | compiler/literal temporary tier; recorded fixture discipline | talma_k2 | Before-failing direct String-literal temporary reproducer, after-passing fix, interposer and Valgrind evidence with host skips named, fire-on-fault arm, register row updated. |
| F027 | leak | compiler/RC ownership tier | `errCode` helper in c1 records and `tiers/talma_r3/test/owned_diag_helper_param.talma` `MFL 5 1 4` | compiler/RC ownership tier; recorded open | talma_k2 | Before-failing `MFL 5 1 4` reproducer, after-passing `MALLOC == FREE` and `LIVE == 0` interposer result, Valgrind evidence with host skips named, fire-on-fault arm, benchmark delta, register row updated. |
| F043 | diagnostic | r5 diagnostics maintainer | `tiers/talma_r5/test/diagnostics/champ_collision_leak/README.md` | recorded compile-procedure note; non-shipped prototype | talma_k1 | Retired in `talma_k1`: shipped `arcs/prereqs/lib/std/pre/champ_map.talma` has fail-closed `exit 136`, the draft is non-shipped and not imported by live roots, and the trap fixture exits 136; evidence in `current/FREEZE_READINESS.md` and `arcs/closure/ARC-PROPOSAL.md`. |
| F045 | leak | compiler/RC ownership tier | pointer `tiers/talma_r7/FREEZE_READINESS.md` carried notes; tail-recursive ADT builder `MFL 17 1 16` | compiler/RC ownership tier; recorded observation | talma_k2 | Before-failing `MFL 17 1 16` reproducer, after-passing `MALLOC == FREE` and `LIVE == 0` interposer result, Valgrind evidence with host skips named, fire-on-fault arm, benchmark delta, register row updated. |
| F046 | leak | compiler/RC ownership tier | `tiers/talma_r5/test/diagnostics/champ_collision_leak/` and `tiers/talma_r5/FREEZE_READINESS.md` | conditional `talma_r9` when compiler work required; recorded open | talma_k1 | Retired in `talma_k1`: CHAMP arbitrary collision buckets are deferred and not shipped; shipped fail-closed `exit 136` guard and trap fixture exit 136 recorded with the earlier prototype measurement `MFL 17 14 3`; evidence in `current/FREEZE_READINESS.md` and `arcs/closure/ARC-PROPOSAL.md`. |
| F049 | leak | later compiler-buffer release tier | pointer `tiers/talma_r8/COMPILER-INVENTORY.md` and `tiers/talma_r7/src/compiler.talma:779,1055`; `bufGrow`/`listGrow` | named tool compile-memory bound or later compiler-buffer release tier | talma_k1 | Closed in `talma_k1` by measured memory bound and derived geometric-growth rationale from `benchmarks/compiler/RESULTS.md`: 151192 KiB peak RSS and 114703032 requested bytes for 632428 source bytes; reopen if a later named tool compile-memory bound or a measured self-compile peak RSS/live-bytes increase beyond a recorded bound fires. |
| F065 | leak | compiler or RC ownership tier | `tiers/talma_r3/test/owned_diag_helper_param.talma` | named tool or ownership tier | talma_k2 | Before-failing `MFL 5 1 4` reproducer, after-passing fix, interposer and Valgrind evidence with host skips named, fire-on-fault arm, benchmark delta, register row updated. |
| F066 | leak | compiler or RC ownership tier | `tiers/talma_r5/test/diagnostics/champ_collision_leak/` | conditional compiler tier when a named tool needs it | talma_k1 | Retired in `talma_k1`: the shipped module fails closed with `exit 136` on distinct full-hash collisions, the draft prototype is non-shipped and not imported by live roots, and arbitrary collision buckets remain deferred; evidence in `current/FREEZE_READINESS.md` and `arcs/closure/ARC-PROPOSAL.md`. |
| F070 | leak | later compiler-buffer release tier | `arcs/prereqs/ARC-CLOSURE.md`; `tiers/talma_r8/COMPILER-INVENTORY.md`; `arcs/prereqs/OWNERSHIP-MODEL.md` §3 rule 10 | named tool compile-memory bound or later compiler-buffer release tier | talma_k1 | Closed in `talma_k1` by the same measured memory bound and derived geometric-growth rationale as `F049`, with source and emitted-CLIF sizes recorded in `current/FREEZE_READINESS.md`; reopen if a later named tool compile-memory bound or a measured self-compile peak RSS/live-bytes increase beyond a recorded bound fires. |
| F004 | performance | talma_r5 | pointer `arcs/prereqs/MAP-SET-VERDICT.md` §8 and `tiers/talma_r5/RESULTS.md` | recorded verdict; trigger named tool workload measurement | talma_k5 | Named tool workload measurement comparing map/set shapes under recorded conditions, or recorded re-justification with measured values, instrument limits, owner, and closure criterion; register row updated. |
| F008 | performance | phase 2 bdu measurement or item 6 | pointer platform closure and `arcs/prereqs/FAILURE-CHANNEL.md` §8; one 48-byte `Stat` cell per call | measured phase-2 bdu workload or item 6 | talma_k5 | Measured phase-2 workload or closed-form bound with evidence rules, or recorded re-justification of the one-cell `Stat` allocation with owner and trigger; register row updated. |
| F011 | performance | compiler/reuse tier; talma_r5/talma_r8 | `tiers/talma_c3/test/arr_rebuild.talma` and `tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma` | named tool requirement needing reuse on Array/Buffer or deferred shape; recorded non-fire | talma_k5 | Measured fire or recorded re-justification of the non-fire mechanism with evidence rules and instrument limits; register row updated. |
| F029 | performance | phase-2 bdu/item 6/API later tier | pointer platform closure and `arcs/prereqs/STRUCTURE-REGISTRY.md` `Stat` and platform rows | item 6 threads or phase-2 bdu measurement | talma_k5 | Measured phase-2 workload or recorded re-justification of the one-cell `Stat` and single-threaded scratch constraints; register row updated. |
| F035 | performance | later library/API or performance tier | pointer strings closure and `tiers/talma_s4/RESULTS.md`; helper-call emission/A7 overhead | later library/API or performance tier | talma_k5 | Measured helper overhead with evidence rules and instrument limits, or recorded re-justification with owner and trigger; register row updated. |
| F037 | performance | phase 2 bdu/bfd/bjq/bgrep | pointer `docs/TOOL_LANGUAGE_PLAN.md` Phase 2 competitor and §10 | phase 2 tool benchmark definition; no performance claim in this arc | talma_k4 | Tool-shaped benchmark scripts, peer sources, README protocol, and RESULTS record with output equality and no timing threshold, or recorded re-justification; register row updated. |
| F051 | performance | phase 2 bdu/bfd/bjq/bgrep | pointer `docs/TOOL_LANGUAGE_PLAN.md` Phase 2 competitor | phase 2 tool benchmark definition; no performance claim | talma_k4 | Same closure evidence as `F037`: committed tool-shaped workloads, peers, output equality, and RESULTS record without a timing threshold, or recorded re-justification; register row updated. |
| F072 | performance | gate maintainer | section 6; `.github/workflows/ci.yml` | `check` exceeds 20 minutes or an assertion would be dropped or weakened to fit | talma_k5 | Recorded CI duration measurements and projection against the 20-minute and 15-minute timeouts with the 80% ceilings, or recorded re-justification; no timing pass/fail assertion in CI; register row updated. |
| F074 | performance | loader tier or measurement owner | `arcs/compiler/ARC-PROPOSAL.md` §4.4; `tiers/talma_x7/test/module_manifest.tsv` | any performance claim or measured superlinear bound violation | talma_k5 | Recorded loader scaling measurement at three or more sizes or recorded re-justification of the derived `O(M^2)` graph and `O(N)` lookup/rewrite bounds; register row updated. |

Correctness dependency rows:

| id | kind | owner | reproducer or pointer | trigger | planned tier | closure criterion |
|---|---|---|---|---|---|---|
| F013 | correctness | compiler/F3 tier | pointer strings/collections proposals and `arcs/prereqs/OWNERSHIP-MODEL.md` §3 rule 8 | compiler/F3 tier; recorded constraint | talma_k3 | Before-failing data-without-malloc reproducer, after-passing fix or recorded rule update, fire-on-fault arm, register row updated. |
| F061 | correctness | compiler or F3 tier | `arcs/prereqs/OWNERSHIP-MODEL.md` §3 rule 8; module manifest externs | compiler or F3 tier | talma_k3 | Before-failing data-without-malloc reproducer, after-passing fix, fire-on-fault arm, register row updated. |
| F069 | correctness | next lexer or literal tier | `bufPushDec` in `cmp/base`; baseline line record | next lexer or literal tier | talma_k3 | Before-failing i64-min `bufPushDec` reproducer, after-passing fix, fire-on-fault arm, register row updated. |
| F077 | correctness | compiler/tuple lowering tier | minimal tuple/destructuring reproducer in `tiers/talma_m3/FREEZE_READINESS.md`: `(extern "exit" ((code i32)) noreturn) (defn f ((x i64)) i64 (let (a b) (tuple x 2) (iadd a b))) (defn main () i32 0)` exits 139 without `extern "malloc"` and compiles with `(extern "malloc" ((size i64)) ptr)` | compiler/tuple lowering tier | talma_k3 | Before-failing minimal tuple/destructuring reproducer, after-passing fix or explicit diagnostic, fire-on-fault arm, and recorded relation to `F013`/`F061` without merging or dropping those rows; register row added in `talma_k1` and closed in `talma_k3`. |

## Closure evidence rules

Every closure under this arc follows these rules:

- A tracked register row in `docs/FINDINGS.md` records the finding, owner,
  reproducer or pointer, trigger, status, closure criterion, source key, and the
  unchanged carried disposition. No carried row is deleted; the 76 carried rows
  stay mapped exactly once and new rows use `closure:<n>` source keys.
- A leak or correctness closure carries a before-failing reproducer and an
  after-passing fix, diagnostic, or documented retirement or re-justification.
- A leak closure carries interposer and Valgrind evidence where available, with
  host skips named explicitly; a missing observation in one instrument does not
  clear an observation in another, and instrument limits are stated with the
  evidence.
- A behavior or gate change carries a fire-on-fault arm that mutates the
  guarded property and requires the check to fail with a diagnostic.
- A performance or bottleneck closure carries a recorded measurement or
  re-justification with instrument, command, conditions, caps, run variance, and
  instrument limits; no performance claim is made without the command and the
  conditions.
- A retired prototype finding records the shipped guard, the non-shipped
  prototype path `tiers/talma_r5/test/diagnostics/champ_collision_leak/champ_map_draft.talma`,
  the absence of imports from live roots, the trap fixture result, and the
  recorded prototype measurement.

## Compiler benchmark margin and CI timing rule

`(derived)` The pre-stated regression margin for compiler-changing tiers is 10%
for parent-to-child relative increase in self-compile median wall time,
self-compile peak RSS, any interposer count (`malloc`, `free`, `live`, requested
bytes), or any matched scaling fixture median, measured on the same host and
session with N=9. A regression beyond 10% is fixed or recorded as an accepted
measured tradeoff with both measured values, reason, owner, and closure
criterion.

`(measured)` With 11m58s (718 s) local CI `check` baseline and 1m5s (65 s)
`platform-arm64` baseline, the `talma_k1` static and functional additions stay
within the 16-minute `check` 80% ceiling and the 12-minute `platform-arm64` 80%
ceiling under the recorded projection. No CI job asserts a timing pass/fail
threshold or a wall-clock pass/fail value. Full N=9 benchmark timing runs and
quiet-host checks do not run in CI; CI checks script presence and syntax, output
equality, and static record fields.

## Non-claims

`(derived)` `talma_k1` changes no compiler source, seed, loader, parser, lexer,
runtime, assembler, or build-driver behavior. It adds no runtime benchmark row
and makes no performance claim beyond the recorded compiler baseline
measurements in `benchmarks/compiler/RESULTS.md`. The recorded baseline is not a
phase-2 tool benchmark. `talma_k1` adds no timing assertion to CI and does not
re-run the full N=9 baseline. The parent-versus-child compiler benchmark delta
for `talma_k1` is 0 (derived) by copy identity (20/20, seed delta 0); falsifier:
any compiler source or seed byte difference or any parent-versus-child emitted
CLIF sha difference.

## Falsifiers

- A carried row from the inventory above is missing from `docs/FINDINGS.md`, or
  the 76 carried rows are not mapped exactly once.
- A stage drops a carried row, closes a row without the evidence rules, or
  records a retirement without the shipped guard, non-shipped draft check,
  trap result, and prototype measurement.
- `tiers/talma_h3/` or `current/` differs from its recorded copy identity, the
  seed delta is nonzero, or any pinned tier hash changes.
- The CHAMP shipped module lacks the fail-closed `exit 136` guard, the trap
  fixture does not exit 136, or a live root imports the prototype draft.
- The compiler-buffer bound cannot be backed by the committed
  `benchmarks/compiler/RESULTS.md` values or the geometric `bufGrow`/`listGrow`
  rationale.
- A closure-policy or findings-policy fault mutation passes, or a required
  evidence pointer, bound value, rationale, or status loses its check.
- A CI job carries a timing pass/fail threshold or the projected `check` time
  exceeds the 16-minute 80% ceiling.
