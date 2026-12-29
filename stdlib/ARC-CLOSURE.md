# Phase 1 item 2 closure: modules and standard library

**Status:** phase 1 item 2 is closed at `talma_m8`. The shape decision
remains in `talma_stdlib/ARC-PROPOSAL.md`; this record states the delivered
tiers, seeds, gates, evidence, findings disposition, and the plan pointer.
Item 2 delivers the whole-program module system, root entry
contract, and the small standard library needed by later tools.

## Delivered tiers

The arc proposal was staged in PR #13 (merge
`736a452240fd33bc16beb7daae11243c719fa797`) as a note.

| tier | PR / merge commit | frozen seed | bytes | sha256 |
|---|---|---|---:|---|
| `talma_m1` | PR #14, merge `1550b675c003794d0dcefc7e8732ad3eaa6cb919` | `talma_m1/frozen.clif` | 1097412 | `e1139b35c85a4b39b4d56406c3a14077b12ec125afd062a225da23cc8094f8f1` |
| `talma_m2` | PR #15, merge `707454c7c6af8a9771176b337f801a229f60f07a` | `talma_m2/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_m3` | PR #17, merge `6f86ee69aa0549eca666659cc4d4cfb5680d9fb5` | `talma_m3/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_m4` | PR #18, merge `0d3e891d028fc094b9d24a197d403ea35ac9884c` | `talma_m4/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_m5` | PR #19, merge `8dadbba491107f6ac6811dc5b09a9207ce70e1a6` | `talma_m5/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_m6` | PR #20, merge `b4eb9f1fef9001234b7bccc8db14b10ab4c4f5e7` | `talma_m6/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_m7` | PR #21, merge `a9fb54883f293c453eaf20348d559e52e4d2778b` | `talma_m7/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_m8` | PR #22, merge `15b41bed0f0ff9dc0329e6d57ba38f0b31f35c94` | `talma_m8/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |

`talma_m2` through `talma_m8` seeds are byte-identical, and
`talma_m8/src/compiler.talma` is byte-identical to
`talma_m7/src/compiler.talma` (12153 lines, sha256
`f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`).

## What each tier delivered

- **`talma_m1`:** whole-program source modules and compiler file/module CLI:
  file root plus repeatable `-I`, stdin compatibility, `(use ...)`/
  `(export ...)`, deterministic mangling, visibility, data/bytes export
  units, cycle/duplicate/missing-module errors; gates M1a-M1k; compile-time
  scaling in `talma_m1/FREEZE_READINESS.md`.
- **`talma_m2`:** root `main` entry contract (`() i32` and
  `(argc i32) (argv ptr) i32`, other signatures rejected) and `std/args`
  (`argCount`, `argInto`); gates M2a-M2c.
- **`talma_m3`:** library-only bytes/path tier: `std/bytes.stringToBytes` and
  `std/path` (`pathJoin`, `pathNormalize`, `pathBase`, `pathDir`,
  `pathToCString`); gates M3a-M3c.
- **`talma_m4`:** library-only I/O tier: `std/sys` host constants/errno and
  `std/io` (`fdStdin`/`fdStdout`/`fdStderr`, `readOnce`, `writeAll`,
  `openRead`/`openCreate`/`openAppend`, `closeFd`) with fd interposer; gates
  M4a-M4e.
- **`talma_m5`:** library-only environment tier: `std/env` (`envGet`,
  `envGetInto`) over `getenv` with clean-env helper; gates M5a-M5c.
- **`talma_m6`:** library-only stat tier: `std/stat` (`Stat` ADT,
  `statPath`/`lstatPath`, predicates, field mapping, ABI probe, drop-flat
  fixtures); gates M6a-M6c.
- **`talma_m7`:** library-only directory tier: `std/dir`
  (`dirOpen`/`dirNextInto`/`dirClose`, packed `(len << 8) | d_type`,
  dirent ABI probe, dir-handle and readdir interposers); gates M7a-M7c.
- **`talma_m8`:** POSIX shell build driver `talma_build.sh` integrating the
  compiler file/module CLI, assembler, and `cc` with atomic install and
  cleanup, fixtures, driver acceptance/failure/fault gates M8a-M8c, and this
  closure record.

## Gate, model corpus, and fixed-point coverage

- Each tier's `check-step.sh` passes its inherited gates unmodified plus its
  own positive, fire-on-fault, before-failing, boundary, and failure checks.
- `talma_strings/model/run.sh` stays unchanged and is run by every gate as
  `(s1-model)`; six model cases pass and all three rule-drop faults are caught.
- The fixed-point chain is P -> A -> B -> C; gate (5) reports `same` and gate
  (8) proves `clif_B == clif_C`; 24c/24d/24e byte identity holds; own CLIF has
  zero format/string prelude functions; compiler source has no top-level
  `use`/`export`.
- Source and seed identity holds across `talma_m2` through `talma_m8`.
  Module resolution is invisible to self-compile because the compiler source
  has no `use`/`export`; external fixtures cover modules, export units,
  visibility, and error paths. M1/M2 changed the compiler's reader/CLI and
  entry contract; m3-m8 are library/driver-only with byte-identical source and
  seed to their parents.
- Evidence is in each tier's `PROPOSAL.md`, `FREEZE_READINESS.md`, and
  `check-step.sh`; m8 closure evidence is in `talma_m8/FREEZE_READINESS.md`.

## Measurement pointers

- `talma_m1/FREEZE_READINESS.md` records compile-time scaling commands, caps,
  and variance.
- `talma_m2` through `talma_m8` record derived complexity and functional
  instruments in their `FREEZE_READINESS.md`; none makes a performance claim.
- No `RESULTS.md` exists for `talma_m1` through `talma_m8`.
- `tadu` baseline measurement and comparison against GNU `du`/Rust `du` are
  deferred to the phase 2 `tadu` tier; m8 adds shell-level driver acceptance
  only.

## `tadu` readiness

Item 2 supplies argv, byte paths, file/stream I/O, environment access,
metadata, directory traversal, and the status/sentinel error channel. `tadu`
still requires item 3 arrays/collections/sorting and `Result`/`Option` error
wrappers (and item 5 JSON/regex only if the tool needs them); item 2 does not
deliver those, so `tadu` cannot complete on item 2 alone. Phase 2 owns the GNU
`du`/Rust `du` baseline and comparison.

## Findings disposition

For each row: resolved in m8, carried with an owner, or deferred/out of arc.
Unfixed defects carry their reproducer or record pointer.

| finding | source record | disposition | evidence, reproducer, or owner |
|---|---|---|---|
| Stale `assembler/README.md:11,33` (`talma_tier0`/Dart claims) | m1-m7 records | Carried | Docs outside arc; owner documentation cleanup. |
| `BASELINE.md:35,49` ratio/baseline discrepancies | m1-m7 records | Carried | Outside arc; owner baseline documentation cleanup. |
| `talma_tier23/BENCHMARK_MATRIX.md:36,43` churn prose vs table | m1-m7 records | Carried | Table Talma 3.12s / Rust 2.36s (1.3×); owner benchmark record cleanup. |
| `talma_strings/ARC-CLOSURE.md:16,76` stale PR #12/pending and "Predictors" typo | m4-m7 records | Carried | Strings closure not edited in item 2; owner strings record cleanup. |
| `docs/PERFORMANCE_DISCIPLINE.md:133` P1b wording | m4-m7 records | Carried | Line 132 current-gate path updated each tier; line 133 unchanged; owner performance-policy cleanup. |
| `talma_m1/FREEZE_READINESS.md:243` "3.2x-3.2x" wording | m1-m7 records | Carried | Prior tier record not edited; owner m1 record cleanup. |
| `build_fmt_s4` helper-liveness correction | m4-m7 records | Carried (corrected) | At baseline 85f5924 `main` calls `outGo` (`appNum` -> `digGo`/`revRange`) and `recGo`/`ckGo` (`appCstr`); all seven helpers live; handover dead-helper claim stale; no benchmark edit. Owner benchmark/handover cleanup. |
| `bufPushDec` i64-min literal defect | `talma_s3/src/compiler.talma:962-967,969-975` | Carried | Reproducer in m3 records; owner next lexer/literal tier. |
| F1 `errNonAscii` unreachable | `talma_m2/src/compiler.talma:212,1357` | Carried | Reproducer in ARC-PROPOSAL §2.1; owner next lexer/literal tier. |
| m1 path identity/root basename | `talma_m1/PROPOSAL.md:114`, `FREEZE_READINESS.md:298` | Carried limitation | Identity is path string, root basename; owner later module identity tier. |
| m1 `externData` outside loader rules | `talma_m1/PROPOSAL.md:156-160` | Carried limitation | Pass-through outside loader; owner compiler/loader tier. |
| m1 post-loader diagnostics line/column only | `talma_m1/PROPOSAL.md:324` | Carried limitation | Module labels only loader-stage; owner diagnostic tier. |
| ARC PR #13 low note: §5.1/§11 cross-use wording | ARC-PROPOSAL PR #13 note | Carried | Deliberate i64/String/ptr bridge; no stdlib reliance in m3-m7; owner proposal text cleanup. |
| ARC PR #13 low note: `argc` listed among libc extern widths | ARC-PROPOSAL PR #13 note | Carried | `argc` is formal entry parameter; owner proposal text cleanup. |
| ARC PR #13 low note: `dirNextInto` non-positive handle | ARC-PROPOSAL PR #13 note | Resolved in m7 | m7 contract: all `d <= 0` -> `-4`; `dirClose` -> `-1`; ARC file unchanged. |
| Deliberate i64/ptr handle bridge | m7 records | Documented condition | `std/dir` passes i64 handles to ptr externs via inherited bridge; owner compiler/FFI docs. |
| m2 review low notes: M1i seed path per tier; M2b empty `-I`; `argCount(-n) = -2` | m2-m7 records | Carried/documented | M1i path points current frozen seed; empty `-I` demonstrates absent module file; argCount sentinel documented. Owner m2 record/API docs. |
| m3 tuple/destructuring no-malloc segfault | `talma_m2/src/compiler.talma:7895` | Carried | Reproducer `(extern "exit" ...)(defn f ((x i64)) i64 (let (a b) (tuple x 2) (iadd a b)))(defn main () i32 0)` -> exit 139 without malloc extern; owner compiler/tuple lowering tier. |
| m4 conditions: `closeFd` no EINTR retry; single-threaded scratch; `/dev/full` not separately exercised | m4-m7 records | Carried/documented | API constraints in `talma_m4/FREEZE_READINESS.md`; owner item 6/runtime API later. |
| m5 conditions: empty name invalid; libc-owned pointer; single-threaded scratch; aliasing not relied on; fixture name lengths | m5-m7 records | Carried/documented | API constraints in `talma_m5/FREEZE_READINESS.md`; owner item 3/API later. |
| m6 conditions: two scratches; one `Stat` cell per call; non-tail let-value drop pattern; ABI/tmpfs/st_blocks/root skip; PR #20 umask 0022 assumption | m6-m7 records | Carried/documented | API/drop constraints in `talma_m6/FREEZE_READINESS.md`; m6 record not edited; owner nullability/arena or runtime tier for drop conservatism. |
| m7 conditions: single-threaded scratch; deduped `__errno_location`; non-positive handles; closed-handle UB; `-3` consumes entry; heap sees libc DIR; d_type/NAME_MAX/root skip | m7 records | Carried/documented | API constraints in `talma_m7/FREEZE_READINESS.md`; owner item 6/API later. |
| m7 low note: `talma_m7/check-step.sh:4881-4882` conditional dot/dotdot d_type assertions | m7 record | Carried | Not fixed in m7 or m8; owner later gate cleanup (assertion stays unchanged in inherited M7a). |
| Strings-arc M9a poison byte-tail fix; M9b poison cost | `talma_strings/ARC-CLOSURE.md` | Carried | Owner runtime/perf tier; see strings closure. |
| Strings-arc F2 UTF-8-only byte transport; F3 data-without-malloc latent crash | strings archive/m2-m7 | Carried | Fixtures build non-UTF8 bytes with runtime stores; data fixtures declare `malloc`; owner compiler/assembler/F3 tier. |
| Long-as-universal bridge | strings archive; ARC PR #13 | Carried | Inherited `tEq` admits i64/String/StringView; m3-m7 avoid reliance; owner type-checker tier. |
| G5 valgrind host condition; perf record host limit | strings archive/m2-m7 | Carried host conditions | Gates run memcheck when present and print explicit skip; perf record PMU limit recorded in m4/m5; owner CI/host. |
| Direct String-literal temporary definite-lost | strings archive/m4-m7 | Carried | Fixtures bind string temporaries; owner compiler/literal temporary tier. |
| View `type_tag` unread; boundary-aware views; view reuse/transmute; inline `viewByte`; graph/other strings items | `talma_strings/ARC-CLOSURE.md`, ARC-PROPOSAL §11 | Carried/deferred | Owner future dispatcher/reuse/perf or `tajq` tier. |
| Validator/JSON error channel and `Result` interaction; JSON escape error reporting; noncharacters/normalization/collation; grapheme segmentation; `stringCopy` API reconciliation; scan conservatism; G10; A7 | strings closure/ARC-PROPOSAL §11 | Carried/deferred | Owner item 3 or later library/Unicode tier; details in strings closure and ARC-PROPOSAL §11. |
| m8 POSIX shell driver only; prebuilt `M8`/`TALMA_COMPILER`; no auto-build; atomic install temp in output directory; output stage rejects directory/missing parent; no parent creation; newline paths untested; shell-level instruments only; no performance claim | m8 records | Documented conditions | `talma_build.sh`, `talma_m8/PROPOSAL.md`, `talma_m8/FREEZE_READINESS.md`; owner build-driver/tooling later. |
| m8 compiler unknown-function diagnostic omits identifier | m8 observation | Carried | `talma_m8/test/fail_undefined.talma` produces `tier11: 2:4: unknown function`; driver gate checks compile stage and `unknown function`; owner compiler diagnostic tier. |

## Closure falsifier

Closure is refuted if any tier `talma_m1` through `talma_m8` lacks a gate
record, any inherited gate or the model corpus fails at m8, m8 source/seed
differs from m7, any M8 acceptance, failure, or fault arm fails to fire, or
any carried finding lacks a disposition.

## Plan pointer

Phase 1 item 2 closes at `talma_m8/frozen.clif`. The remaining objectives and
phase order are recorded in `docs/TOOL_LANGUAGE_PLAN.md`.
