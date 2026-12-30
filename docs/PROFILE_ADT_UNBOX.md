# ADT unboxing follow-up

This record covers the scratch-only follow-up to the archived non-escaping ADT unboxing experiment. It records baseline compiler segfault finding `F080`, restores lambda-capture and indirect-call control coverage, and measures whether candidate 1 fires on stdlib, collections, compiler, or workload code. No production compiler source, seed, workload, test, gate, CI file, `TIERS.md`, or `BENCHMARKS.md` change is made in this increment.

## Decision

Candidate 1 remains a fixture-only optimization-layer result. On the `adt_unbox` target at M=100000 it reduces Callgrind `Ir` from `71,646,960` to `2,146,674` and the interposer `malloc`/`free` count from `200,001` to `1`, with byte-identical output and clean memcheck.

It fires zero times across 42 real-code files in the four real-code categories, so no exact firing sites exist. All 19 real-code `(data ...)` declarations inspected fail at least one candidate 1 eligibility condition: single variant, arity 1 to 2, fields limited to `i8`/`i32`/`i64`/`ptr`, and no immediate variant; the table below gives the failed condition per location.

Finding `F080` reproduced on both the baseline compiler and the scratch candidate compiler and stayed open at the time of this scratch record. It is resolved in tier `f080-lambda-call` (see `TIERS.md` and `docs/FINDINGS.md`). No production tier is recommended by this scratch record, and the deterministic compiler-engine gate for a later production tier was not run in this increment.

The repository change is a docs-only PR that adds this record, links it from `docs/INDEX.md`, and adds the `F080` current-finding row and summary bullet to `docs/FINDINGS.md`. The 79 restored register rows stay unchanged.

## Baseline and scratch identities

Baseline verification used `origin/main` `4b7dd3012eadfeead03bbdb8a3bafd2e0151c654` and tag `tier/literal-vector-fill`, whose annotated tag object is `19f5f063f813288eb8802d6835ebb5c146852129` and whose peeled commit is `4b7dd3012eadfeead03bbdb8a3bafd2e0151c654`. The working tree was clean before the docs edits. `TIERS.md` last row is `literal-vector-fill` with parent `assembler-inline-candidate2`.

| item | value |
|---|---|
| baseline commit | `4b7dd3012eadfeead03bbdb8a3bafd2e0151c654` |
| baseline tag peel | `4b7dd3012eadfeead03bbdb8a3bafd2e0151c654` |
| seed | `current/frozen.clif`, 1,594,736 bytes, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192` |
| compiler source | `current/src/compiler.talma`, sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f` |
| emitter source | `current/lib/cmp/emit.talma`, sha256 `025a7cbbf09719fa0c9e63550a8a9cfce4c75c8ca8a1edb7b2d0fb4b2192342f` |
| official assembler | 7,356,584 bytes, sha256 `b1e629e07f8da1f05b2df9bba91164e9ff08cb9aca9447f63ace9d3bad1eb3a8` |
| baseline compiler | 470,064 bytes, sha256 `68ca4701a05a52dac79bc1f5489c32879ea5b9aa45da8af0d2a8a54de12054c3` |
| baseline self-compile | byte-identical to `current/frozen.clif`, sha256 `39c6d4502ccb9c4b53fbad49319ed8a4d05da2c886bc7bd1c89f9ec9f4aba192` |
| scratch tree | `/tmp/adt-unbox-followup-nqLOh1`, extracted from `git archive origin/main` |
| candidate patch | archived `adt-escape/patches/candidate1.patch`, sha256 `3d2313eb1e3fe80b855dfafc557a2b1a5548432a9af877ef3ead47c4aa7cdaf7` |
| patch application | `git apply -p0` clean, no production repository file changed |
| scratch compiler source | `current/src/compiler.talma`, sha256 `de04ed77a3b093abe06f58dda8ab92428f54229d7825a88eb62f7155d7d11cfd` |
| scratch pass source | new `current/lib/cmp/unbox.talma`, sha256 `03bc11dcb72bfc59a40c2741b675a0a990c07096587d6d97f4d82d201d3f0998` |
| scratch fixed point | `clif_A == clif_B == clif_C`, each 1,699,784 bytes, sha256 `64873d3fd462f2336cb8eb0bf59b334ec8d7c6ba443adda3995540f1de885890` |
| candidate compiler | 497,064 bytes, sha256 `2e920213f7496d09215dca93385a4896753beb8fa19b8d832cdccb7f28c23071` |

The baseline compiler built from `current/frozen.clif` emitted the baseline seed byte-for-byte from `current/src/compiler.talma` with `current/lib`, `stdlib/lib`, `collections/lib`, and `arcs/prereqs/lib` include roots. The scratch tree applied `candidate1.patch` to `current/src/compiler.talma` and added `current/lib/cmp/unbox.talma`. The baseline compiler compiled the scratch source to `clif_A`; the compiler built from `clif_A` emitted `clif_B` and `clif_C`.

All three scratch files are byte-identical and 1,699,784 bytes, so the scratch fixed point passes with the new seed. The archived patch hash matched the recorded hash before application.

## F080 baseline compiler segfault

The baseline compiler exits with status 139 (`SIGSEGV`) on the minimal capture plus FnType indirect-call source below. The compiler built from the scratch candidate patch exits with the same status 139 (`SIGSEGV`). Both compilers produce empty stdout and empty stderr.

```text
(defn wrap ((f (FnType (i64) i64))) i64
  (let g (fn ((x i64)) i64 (f x)) 0))
```

The source is 78 bytes with sha256 `52e159c15ede1432bde48df3c7b8bec6f00612827a7812b2d017543b493a3514`. The exact baseline compile command from the scratch tree is:

```sh
bin/compiler-baseline -I baseline-tree/current/lib -I baseline-tree/stdlib/lib -I baseline-tree/collections/lib -I baseline-tree/arcs/prereqs/lib evidence/f080/min_repro.talma
```

Baseline compiler identity for this reproducer is the baseline compiler built from `current/frozen.clif`, 470,064 bytes, sha256 `68ca4701a05a52dac79bc1f5489c32879ea5b9aa45da8af0d2a8a54de12054c3`. The scratch compiler identity is the compiler built from `clif_A`, 497,064 bytes, sha256 `2e920213f7496d09215dca93385a4896753beb8fa19b8d832cdccb7f28c23071`. The scratch pass did not introduce the segfault; it is present in the baseline compiler.

### Reproducer boundary

The minimal trigger is a lambda whose body makes an indirect call through an `FnType`-typed binding captured from the enclosing scope. The lambda is lifted and lowered even when it is never called, so no call site, `match`, ADT, or execution is required. Adding `main` does not change the result, and zero-argument lambdas and lambdas containing `match` still exit 139 when they capture an `FnType` binding and call it indirectly.

| reduction | baseline compile result | boundary note |
|---|---|---|
| 78-byte `wrap` with captured FnType parameter call | exit 139, empty stdout/stderr | minimal capture plus FnType indirect-call form |
| 120-byte form with `main` added | exit 139, empty stdout/stderr | `main` is not required |
| zero-arg lambda capturing FnType parameter and calling it | exit 139, empty stdout/stderr | zero-arg lambda does not avoid the failure |
| lambda containing ADT `match` with captured FnType call | exit 139, empty stdout/stderr | `match` does not avoid the failure |
| lambda capturing a let-bound closure and calling it | exit 139, empty stdout/stderr | FnType parameter is not required for this path |
| direct call to a let-bound lambda, no capture or FnType parameter | exit 139, empty stdout/stderr | adjacent baseline segfault path |
| lambda with its own FnType parameter calling that parameter | exit 0 | no capture; compiles |
| lambda capturing FnType binding but not calling it | exit 0 | capture alone; compiles |
| lambda calling a top-level direct function | exit 0 | direct call inside lambda; compiles |
| top-level FnType parameter called directly outside a lambda | exit 0 | compiles |
| lambda capturing an ADT with `match`/`getField` and passed through FnType parameter | exit 0 | not called through an indirect call inside the lambda; compiles |
| `match`-only lambda using a local ADT | exit 0 | compiles |
| non-capturing lambda passed through FnType parameter and called indirectly | exit 0 | k11 `checkClosure` shape; compiles |

The adjacent direct-call path is a second pre-existing baseline segfault shape: `(defn main ((argc i32) (argv ptr)) i32 (let g (fn ((x i64)) i64 (iadd x 1)) (exit (g 10))))` exits 139 with empty stdout/stderr. The boundary reduction forms listed in the table above and the matrix are under `/tmp/adt-unbox-followup-nqLOh1/repro/matrix/` (206 files), and it was not fixed in this scratch increment. Both `F080` paths were open at the time of this scratch record; both are resolved in tier `f080-lambda-call`.

## Fixture controls and parity

New scratch fixtures restore control coverage with separate safe forms. `adt_lambda_capture_control.talma` constructs a local `Pair`, captures it in a lambda, passes the lambda through an `FnType` parameter, and calls it indirectly; a second `match` on the local `Pair` keeps reference-counted lifetime balanced.

`adt_indirect_call_control.talma` constructs a local `Pair` inside a function with an `FnType` parameter and passes the `Pair` through that parameter in an indirect call; the closure's callee frees the escaping `Pair` explicitly so allocations and memcheck stay balanced. The archived target `adt_unbox.talma`, archived escaping control `adt_escape_control.talma`, and archived trap-order probe `adt_trap_order.talma` are reused unchanged.

| fixture | CLIF baseline sha256 / bytes | CLIF candidate sha256 / bytes | CLIF result | stdout parity M=0,1,10,1000,100000 |
|---|---|---|---|---|
| `adt_unbox` | `7fd1fa15321a611116c07c63cc6207fef790184940862476e74e2b925f6626d3` / 22,044 | `d92e2af06276dfb4205d4fceab7685049a7c23f2dc5ddfecdc2a95f34ae5c879` / 20,505 | changed, 111 diff lines | byte-identical all sizes |
| `adt_escape_control` | `5c80ad14c07fe9905b2b3051b2c9c15f2652b6e45bc3d1d333182d5bdc0a8d81` / 23,944 | same | byte-identical | byte-identical all sizes |
| `adt_lambda_capture_control` | `cad0ad6d93bb8ecd6e559fe260e50be7d7e0962395a19b3ad7b15312daaafe05` / 21,928 | same | byte-identical | byte-identical all sizes |
| `adt_indirect_call_control` | `dc33d161c63709c30ac3916618e1d1d4d11d2342ca44e190a90af033844bf036` / 20,384 | same | byte-identical | byte-identical all sizes |
| `adt_trap_order` | `94c0bdca5683adc3c74605ea168d358bb81540471c30110be54e9e47f7e151c5` / 9,850 | `4bf872bc95c353bf6e02a753804fcd586dd553665535a3540c24f3009aba6643` / 8,601 | changed, 140 diff lines | order and exit preserved |

Target `stepGo` shrinks from 99 CLIF lines to 38 lines. Baseline `stepGo` contains `MkPair`, `MkBox`, `talmaDropT`, and `talmaIncRc` calls; candidate `stepGo` contains none of those calls. Trap-order CLIF changed because both `orderCase` branches unbox the local `Pair`; ordered constructor side effects still emit `ABC` with exit 0, and early exit in the first constructor argument still emits `X` with exit 7.

Parity stdout values match baseline and candidate at every tested size. The values are `0 0`, `1 31`, `10 625`, `1000 54092`, and `100000 37936` for `adt_unbox`; `0 0`, `1 2`, `10 245`, `1000 9132`, and `100000 30384` for `adt_escape_control`; `0 0`, `1 3`, `10 210`, `1000 41576`, and `100000 17056` for `adt_lambda_capture_control`; and `0 0`, `1 1`, `10 100`, `1000 53056`, and `100000 56832` for `adt_indirect_call_control`. The trap-order runs are `ABC` with exit 0 for the ordered case and `X` with exit 7 for the early-exit case on both sides.

## Deterministic Callgrind Ir and allocations

Callgrind runs used one normalized executable path per fixture, `/tmp/adt-unbox-followup-nqLOh1/norm/<fixture>`, copied from each side before the two repeated runs. `callgrind` ran with `--tool=callgrind --callgrind-out-file=<path> --quiet <normalized> 100000`, `RLIMIT_AS=32000000000`, and a 120 s wall cap with no CPU cap. Totals came from `callgrind_annotate --threshold=100` `PROGRAM TOTALS`. Callgrind stdout matched native stdout byte-for-byte on every row and side.

| fixture | M | baseline Ir run 1 | baseline Ir run 2 | candidate Ir run 1 | candidate Ir run 2 | delta Ir | relative |
|---|---:|---:|---:|---:|---:|---:|---:|
| `adt_unbox` | 100000 | 71,646,960 | 71,646,960 | 2,146,674 | 2,146,674 | -69,500,286 | -97.00% |
| `adt_escape_control` | 100000 | 104,546,970 | 104,546,970 | 104,546,970 | 104,546,970 | 0 | 0.000% |
| `adt_lambda_capture_control` | 100000 | 65,846,978 | 65,846,978 | 65,846,978 | 65,846,978 | 0 | 0.000% |
| `adt_indirect_call_control` | 100000 | 16,947,158 | 16,947,158 | 16,947,158 | 16,947,158 | 0 | 0.000% |

Each fixture's repeat totals are identical on both sides. The target reduction reproduces the archived target reduction `71,646,960 -> 2,146,674` under the current seed. Escaping controls have unchanged `Ir` and byte-identical CLIF, so no escaping allocation was unboxed.

The interposer is an `LD_PRELOAD` libc `malloc`/`free` counter run twice at M=100000 for each side at the same normalized path; both runs gave identical counts and byte-identical stdout. `LIVE` is `malloc - free`.

| fixture | baseline malloc / free / live / requested bytes | candidate malloc / free / live / requested bytes | allocation result |
|---|---|---|---|
| `adt_unbox` | `200,001 / 200,001 / 0 / 5,600,128` | `1 / 1 / 0 / 128` | -200,000 pairs, -5,600,000 bytes |
| `adt_escape_control` | `400,001 / 400,001 / 0 / 9,600,128` | same | unchanged |
| `adt_lambda_capture_control` | `200,001 / 200,001 / 0 / 6,400,128` | same | unchanged |
| `adt_indirect_call_control` | `100,002 / 100,002 / 0 / 3,200,152` | same | unchanged |

Valgrind memcheck at M=1000 with `--tool=memcheck --leak-check=full --error-exitcode=99` returned exit 0 on both baseline and candidate for all four fixtures. Every log reports `ERROR SUMMARY: 0 errors from 0 contexts`, zero definite or indirect loss, and no invalid read, write, or free. Trap-order memcheck returned exit 0 for the ordered case and exit 7 for the early-exit case on both sides, with `ERROR SUMMARY: 0 errors` and matching stdout.

## Real-code firing measurement

Real-code measurement compiled every `.talma` file under `stdlib/lib` and `collections/lib`, the compiler tree root `current/src/compiler.talma` with `current/lib` modules, every compiler module file individually, and all five `benchmarks/workloads/*/*.talma` files with the baseline and candidate compilers. An instrumented copy of the scratch pass counted eligible declarations in the variant table and transformation fires on stderr; the instrumented compiler produced candidate-identical CLIF on all 42 real-code files and on the scratch fixtures, so the counts are attributable to the pass.

The instrumented compiler is scratch-only and is not part of the fixed-point record.

| category | files | both compile | baseline/candidate CLIF diffs | eligible ADT declarations inspected | transformation fires | exact sites |
|---|---:|---:|---:|---:|---:|---|
| `stdlib/lib` | 8 | 8 | 0 | 0 | 0 | none |
| `collections/lib` | 10 | 10 | 0 | 0 | 0 | none |
| compiler tree (root plus 18 modules) | 19 | 19 | 0 | 0 | 0 | none |
| `benchmarks/workloads` | 5 | 5 | 0 | 0 | 0 | none |
| total | 42 | 42 | 0 | 0 | 0 | none |

The five workloads contain zero `(data ...)` declarations, confirmed by source scan and by the per-file pass counters. Static inspection found 19 `(data ...)` declarations in the real-code files, and all 19 fail at least one candidate 1 eligibility condition: single variant, arity 1 to 2, fields limited to `i8`/`i32`/`i64`/`ptr`, and no immediate variant.

The table below gives the failed condition for each location: `Stat` has arity 4, `Error` has 8 variants, `Map`/`Option`/`Result`/`Set` have 2 variants, compiler types `Token`/`Surface`/`Term`/`Type`/`CoreType`/`CallConv` are multi-variant, and the remaining single-variant compiler types exceed arity 1 to 2 or include non-scalar fields.

| location | declarations | ineligibility reason |
|---|---|---|
| `stdlib/lib/std/stat.talma` | `Stat` | single variant, arity 4 |
| `collections/lib/std/array.talma` | `Array` | single variant, arity 3 |
| `collections/lib/std/buffer.talma` | `Buffer` | single variant, arity 3 |
| `collections/lib/std/error.talma` | `Error` | 8 variants |
| `collections/lib/std/map.talma` | `Map` | 2 variants |
| `collections/lib/std/option.talma` | `Option` | 2 variants |
| `collections/lib/std/result.talma` | `Result` | 2 variants |
| `collections/lib/std/set.talma` | `Set` | 2 variants |
| `current/lib/cmp/types.talma` | `Token`, `Surface`, `Term`, `Type`, `CoreType`, `CallConv` | multi-variant |
| `current/lib/cmp/types.talma` | `FnSig` | single variant, arity 3 with `Type` and `CallConv` fields |
| `current/lib/cmp/types.talma` | `FnEntry`, `DataEntry`, `DefnEntry`, `Program` | single variant, arity 4, 5, 9, 3 |

Existing current probes also stayed identical: `k14_select_probe.talma`, `f013_data_no_malloc.talma`, `f045_tail_builder.talma`, `f061_raw_ptr_field.talma`, and `f078_stat_binding_drop.talma` had byte-identical baseline/candidate CLIF, exit 0, and identical stdout hashes `350b5452...`, `231f646d...`, `e3b0c442...`, `e12e115a...`, and `e3b0c442...`.

## Host, conditions, and instrument limits

Measurements ran on `hakim-linux`, Linux `7.3.8-378.current`, x86_64, AMD Ryzen 9 9950X3D 16-Core Processor, 32 logical CPUs (16 cores per socket, 2 threads per core), with `gcc 15.2.1`, `rustc 1.99.1`, Python `3.14.11`, and Valgrind `3.28.1`. Load average was `0.35 0.94 1.37` at measurement start and `0.45 0.94 1.37` at measurement end. Compiles used `RLIMIT_AS=4000000000` bytes and 60 s CPU/wall caps; native runs used 32 GB `RLIMIT_AS` and 120 s wall caps; Callgrind used 32 GB `RLIMIT_AS` and a 120 s wall cap with no CPU cap.

Callgrind reports dynamic guest instruction counts under Valgrind. It includes process startup and does not measure wall time, cycles, cache behavior, or peak RSS. The interposer sees libc `malloc`/`free` only and cannot see every allocator path or overreads by itself.

Memcheck covers only the executed inputs and does not prove absence of bugs on unexecuted paths. The real-code measurement used the candidate compiler on unchanged origin/main source files; it does not test future code or other shapes. The instrumented compiler is a scratch-only measurement artifact.

The scratch root `/tmp/adt-unbox-followup-nqLOh1/` holds compiler binaries under `bin/` (`compiler-baseline`, `compiler-child`, `compiler-instr`), fixtures, CLIF pairs, Callgrind annotations, interposer runs, memcheck logs, firing JSON, and host records under `evidence/`, F080 boundary reduction forms and matrix under `repro/matrix/` (206 files), and build and self-compile logs under `logs/`.

`evidence/f080/` holds only `min_repro.talma` and the empty stdout/stderr files. `/home/hakim/Projects/talma-public-artifacts-2026-12-29/` was mounted read-only in this session, so no new artifact directory was created and the archived `adt-escape/` directory was not modified. This record stands on the recorded numbers, commands, and conditions.

## Falsifier and limits

The fixture-only optimization claim is falsified by any missing target Callgrind `Ir` or allocation-count reduction, any output-parity mismatch, any scratch fixed-point failure, any escaping-control CLIF or allocation change, any trap-order failure, or any memcheck error; none occurred in the recorded rows. The real-code non-fire result is falsified by any baseline/candidate CLIF difference on one of the 42 files, any eligible declaration in that set, or any nonzero instrumented fire count; none occurred in the recorded session.

The `F080` finding is falsified if the 78-byte minimal reproducer compiles or exits 0 on the stated baseline seed, or if a listed boundary reduction is misclassified. The `F080` closure criterion requires an after-passing compiler that compiles and runs the capture-plus-FnType indirect-call fixture and the adjacent let-bound direct-call lambda fixture with expected output, plus a fire-on-fault arm that rejects the unfixed compiler; tier `f080-lambda-call` meets this criterion with `tests/fixtures/f080/` and the `f080` restored suite.
