# talma_m1 freeze-readiness: modules and compiler file input

Built, self-hosting, gates green from the `talma_s4` seed, with all inherited
gates green. This is the as-built record for the cleared shape in
`talma_m1/PROPOSAL.md` and the m1 row of `talma_stdlib/ARC-PROPOSAL.md` §7.

- Source: `talma_m1/src/compiler.talma` (12089 lines; copy of
  `talma_s4/src/compiler.talma` with the module loader and CLI added).
- Parent seed: `talma_s4/frozen.clif`, 916453 bytes, sha256
  `bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b`.
- Frozen seed: `talma_m1/frozen.clif`, 1097412 bytes, sha256
  `e1139b35c85a4b39b4d56406c3a14077b12ec125afd062a225da23cc8094f8f1`.
- Bootstrap: `talma_s4/frozen.clif` -> P emits the m1 source -> `clif_A`
  (1097412 bytes); A emits it -> `clif_B` (1097412 bytes); B emits it ->
  `clif_C` (1097412 bytes). Gate (5) reports `same`; gate (8) requires
  `clif_B == clif_C`. `talma_m1/frozen.clif` is the converged B emit; gate
  `M1i` requires `cmp -s talma_m1/frozen.clif clif_B`.
- Gate command: `bash talma_m1/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1097412 bytes)`.
- Fixtures: 107 files under `talma_m1/test/`. Scaling script:
  `talma_m1/measure-scaling.py` (123 lines).

## What landed

- **File/module CLI.** `mlParseCliArgs :10687`, `mlFinishRoot :10714`,
  `mlParseCli :10735`, and `mlLoadProgram :11990` add file root handling,
  repeatable `-I <dir>`, root identity, and no-argument stdin fallback. `main`
  now has the measured two-argument shape `(argc i32) (argv ptr) i32`; the s4
  parent compiles and runs it (measured in the arc and re-verified by the
  fixed-point chain). Stdin mode reads fd 0 and rejects `(use ...)` with
  `use requires a file root`.
- **Loader pass.** `mlBuildPath :10797`, `mlSearchModuleFile :10842`,
  `mlLoadModule :10940`, `mlScanModuleForms :10918`, `mlBuildMappings
  :11247`, `mlCollectExternsAll :11935`, and `mlRewriteAllModules :11974`
  read/parse modules with existing `readAll`/`tokenize`/`parseUnit`, check
  paths/cycles/duplicates/visibility/collisions/extern conflicts, rewrite
  Surface forms scope-aware, drop `use`/`export`, and return one flat list
  before `monoForms`/`expandDataDecls`. No later pass reads files.
- **Mangling and export units.** `mlEncodeId :10605`, `mlMangleName :10613`,
  and categories `mlMangleDefn/Bytes/Type/Variant` build
  `<Cat>$$<encodedId>$$<name>`. Data entries include variants, synthesized
  constructors (`synthCtorName :1589`), tags (`synthTagName :1571`), and
  accessors (`synthAccessorName :1614`); `mlExportDataUnit :11205` publishes
  the unit. `bytes` entries rewrite `addrOf`; externs stay private and
  deduplicate by C name and type signature, rejecting conflicts.
- **Diagnostic file labels and limit.** `mlDiagState` (writable bytes beside
  `errPrefix`), `mlDiagClear :1197`, `mlDiagSet :1201`, `mlDiagSetMod :1205`,
  and `mlDiagAppend :1208` are read by `lexDie :1216` and `mlDie :10495`.
  Loader-stage file-mode errors print
  `tier11: <module-file>:<line>:<col>: <message>` where the root label is the
  root path as given and an imported module label is `<identity>.talma`;
  stdin and pre-file CLI errors retain the inherited `tier11: <line>:<col>:`
  format. `mlLoadProgram :11990` clears the label (`mlDiagSet 0 0`) before
  returning the merged forms, so later-pass errors (mono, expand, literal
  lowering, elaboration, typecheck, emit) print line/column only with no file
  label.
- **Name precedence and privacy exemption.** `mlIsCoreTypeName :11260`,
  `mlIsPreludeExternName :11269`, `mlIsReservedLookupName :11275`, and
  `mlIsFnTypeList :11280` preserve the single-file precedence: call-head
  builtins resolve before module names in `mlRewriteGenericList :11425`,
  core type names and the `FnType` surface head resolve before module type
  names in `mlRewriteTypeExpr :11340`, and cross-module private checks in
  `mlOtherExternHas :11288`/`mlOtherLocalHas :11305` exempt builtin names,
  core type names, and prelude externs `exit`, `free`, `malloc`, `memcpy`.
- **Out of scope: `externData`.** The loader leaves `(externData ...)` forms
  unchanged; type annotations are not module-rewritten, cross-module
  duplicate/conflicting declarations reach inherited duplicate-data errors
  rather than loader diagnostics, and module-private access is not enforced
  for `externData` symbols. No m1 fixture or workload uses `externData`.
- **Unchanged sites.** No edit to the tokenizer/token tags, `parseUnit`,
  `collectHeaderGo`, `monoForms`, `expandDataDeclsGo`, `lowerStringLitsGo`,
  prelude definitions/scans, drop walkers, `CoreType`/`Type`, `collectRefs`,
  `emitProgram`, `emitDataDirectives`, `emitExtfnDirectives`, the assembler,
  or any runtime helper. The compiler source has no top-level `use`/`export`
  form.

## Proposal re-verification and reader enumeration

Baseline verified at `a8a80af`: clean working tree; `talma_s4/frozen.clif`
916453 bytes with sha256
`bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b`;
`.github/workflows/ci.yml:17` ran `bash talma_s4/check-step.sh`;
`talma_m1/` did not exist.

Every §4.2 baseline reader site and the additional sites listed in
`talma_m1/PROPOSAL.md` §4.2 were checked against
`talma_s4/src/compiler.talma` at `a8a80af`: `parseUnit :1517`,
`synthTagName :1571`, `synthDropName :1582`, `synthCtorName :1589`,
`synthAccessorName :1614`, `synthDefnForm :1732`, `synthTagDefn :1743`,
`synthCtorDefn :1763`, `synthFieldAccessor :1781`, `isPascal :1845`,
`expandDataDeclsGo :1989`, `externDeclared :2257`, `injectRcPrelude :2271`,
`mergePreludeForms :2275`, `appendDropWalkers :2288`, `lowerStringLitsGo
:2481`, `buildMatchBinds :3397`, `collectRefs :7530`, `emitProgram :9481`,
`emitDataDirectives :9496`, `emitExtfnDirectives :9515`, `monoForms :10382`,
and the header/elaboration sites cited in §4.2. The inherited `check-step.sh`
body runs unchanged except header path/label changes and the W6 grandparent
adaptation below; all inherited sed-target literals still match in the m1
source (gate `U10` and `W7` pass).

## Asymptotic analysis (as built)

The loader uses linear list scans for module lookup, namespace lookup, and
collision/export checks; derived bounds and falsifiers are in
`talma_m1/PROPOSAL.md` §6.1. Module graph find/cycle work is O(M^2) worst
case across M modules; namespace lookup and rewrite are O(N) per global name
with N entries; memory is O(S + A + M + exports) for source, AST, module
records, and entries. No throughput claim is made for the loader: the
compile-time instrument times the whole compiler process and cannot separate
loader time from the existing pipeline.

## Fixed-point evidence

- **Declared blind.** The compiler source has no top-level `use`/`export`
  forms (gate `M1i` scan; also
  `grep -nE '^\((use|export)([[:space:]]|\()' talma_m1/src/compiler.talma`
  returns no matches). Token scan of the source with comments and string
  literals stripped (`mlKwUse`/`mlKwExport` are byte-constant names) gives 0
  standalone `use` and 0 standalone `export` tokens; no lexer/token-table
  keyword was added. Multi-file resolution is therefore blind in the self
  compile and is carried by external fixtures `M1a`-`M1h`, `M1j`, and `M1k`.
- Gate (5) `clif_A == clif_B`: `same` (both 1097412 bytes).
- Gate (8) `clif_B == clif_C`: hard gate passed; final line `all checks passed
  (.clif size: 1097412 bytes)`.
- Own CLIF has zero `talmaFormatInt` and zero `talmaFormatScalar` prelude
  functions (`M1i`).
- Frozen seed reproducer: assemble `talma_m1/frozen.clif`, link `M1`, run
  `M1 < talma_m1/src/compiler.talma`; output is byte-identical to
  `talma_m1/frozen.clif` (1097412 bytes, sha256 above).
- Stdin identity: `M1a` compares parent s4 and child m1 emit on
  `talma_m1/test/stdin_repr.talma` (`data`, `bytes`, string literal, externs,
  `main`) and requires byte equality.

## Gate results

Command `bash talma_m1/check-step.sh` exits 0 with final line `all checks
passed (.clif size: 1097412 bytes)`. Inherited gates (model corpus, s1 G1-G10,
s2 V1-V14, s3-model, U1-U13, W1-W9, bootstrap/fixed-point gates) all pass.
Adaptation: W6's pre-format before-failing premise builds the s3 grandparent
compiler from `talma_s3/frozen.clif` as `$SCRATCH/w6_P0` because m1 parent P
is s4; its full W6 positive, identity, and injection-fault arms are unchanged.
Observed W6 evidence: `s3 grandparent rejects w6_format_only: exit 1
(tier11: 5:24: unknown function)`.

New gates:

- **(M1a)** file root `basic_root.talma` outputs `ok` and emits `%main(`;
  stdin representative fixture equals parent s4 emit; before-failing parent s4
  rejects stdin `(use ...)` with `unknown top-level form`; m1 rejects stdin
  `use` with `use requires a file root`; parent s4 invoked with a root path
  and empty stdin does not emit `%main`. Fault `stdin_mode` (flip root guard)
  breaks stdin identity; fault `file_read` (`open` O_WRONLY) breaks basic root.
- **(M1b)** positive chain, diamond/duplicate import, lexical shadowing,
  re-export, root-dir priority over `-I`, first `-I` wins, `-I` after root,
  `a-b`/`a_b` encoded private-helper identities present as
  `%D$$a_2db$$helper` and `%D$$a_5fb$$helper`, extern dedup, empty module.
  Faults: `search_order` reverses root order (`mod_prio` fails); `dup_import`
  disables loaded-module reuse (`mod_diamond` fails); `enc_collide` truncates
  encoded id (`mod_enc` fails).
- **(M1c)** data export unit (`mod_data`), re-export data (`mod_redata`),
  generic `Lst`/`lenL` and mono composition (`mod_gen`), bytes `addrOf`
  (`mod_bytes`, outputs `ok`). Faults: `data_variant` corrupts variant
  declaration rename; `pattern_ctor` corrupts pattern constructor resolution;
  `defn_form` corrupts defn parameter rewrite; `bytes_rename` corrupts bytes
  declaration rename. Each positive fixture fails under its fault.
- **(M1d)** private defn/bytes/data rejection with file-label checks, local vs
  import collision, two-import collision, duplicate defn/data/bytes. Faults:
  `private` disables private check; `collision` disables
  `mlMergeEntryList` collision check (matched inside the function range).
- **(M1e)** extern dedup with differing parameter names, conflicting extern
  signature with `b.talma:` label, private extern rejection. Fault
  `ext_conflict` accepts conflict as duplicate.
- **(M1f)** root `(export main)` positive; root without `main` compiles and
  emits no `%main`; non-root define/export main and duplicate root main
  rejected. Fault `main_rule` misroutes non-root main check.
- **(M1g)** self/direct/indirect cycle rejection (with importing file label),
  malformed use/export matrix. Faults: `cycle` disables cycle check;
  `use_strip` stops stripping `(use ...)`.
- **(M1h)** eleven bad module paths `invalid module path`; missing module plus
  searched-root detail and root label; imported parse error with `a.talma:`
  label; CLI errors for missing root, non-suffix root, unknown option, missing
  `-I` value, `-I` without root, multiple roots, empty `-I`; unreadable root
  (`chmod 000`) with explicit skip when running as root. Fault `cli_i` breaks
  `-I` recognition so `mod_prio` fails.
- **(M1i)** fixed point `clif_B == clif_C`; `talma_m1/frozen.clif` equals
  converged B emit; own CLIF has no format prelude functions; source has no
  top-level `use`/`export`; scanner fault injects `(use "x")` into a scratch
  source copy and requires detection.
- **(M1j)** precedence positives: `mod_prec_exit` (cross-module prelude
  `exit`), `mod_prec_builtin` (cross-module private `formatInt`), `mod_prec_export`
  (imported exported `formatInt`), `mod_prec_type` (cross-module and
  within-module `String` annotation with private `data String`),
  `mod_prec_local` (within-module defn named `formatInt`); all exit 0.
  Parent s4 and child m1 stdin on `prec_single_exit` and
  `prec_single_builtin` emit byte-identical CLIF and exit 0; before-failing
  parent s4 rejects `mod_prec_exit/main.talma` stdin with `unknown top-level
  form`. Faults: `prec_extern` removes the prelude-extern exemption and breaks
  `mod_prec_exit`; `prec_builtin` disables call-head builtin precedence and
  breaks `mod_prec_local` and `mod_prec_export`; `prec_core` disables
  core-type precedence and breaks `mod_prec_type`. Parent s4 rejects the
  single-file combined `data String` form with duplicate function (inherited
  `talmaDropString` collision), so `mod_prec_type` has no parent stdin
  baseline and is covered by its file-mode positive and core fault.
- **(M1k)** later-pass diagnostic: `err_late_arity` exits 1 with
  `tier11: 3:26: arity mismatch`, no root path and no `a.talma` label; parent
  s4 stdin on the same module with the export line blanked produces the
  byte-identical diagnostic. Fault `diag_stale` skips `(mlDiagSet 0 0)` after
  load and fails the label-free assertion.

## Compile-time scaling (executed)

Command: `python3 talma_m1/measure-scaling.py` run from the repository root.
The script builds the frozen m1 seed compiler from `talma_m1/frozen.clif` with
`assembler/target/release/talma_assembler` and `cc`, generates fixture sources
in a temporary directory, performs one warm-up compile per fixture, then times
`N = 9` compiles of each root.

Host and conditions (measured 2026-12-19 on this host):

- `uname -a`: `Linux hakim-linux 7.3.8-378.current #1 SMP PREEMPT_DYNAMIC
  2026-12-06 x86_64 GNU/Linux`; 32 logical CPUs; processor model `AMD Ryzen 9
  9950X3D 16-Core Processor`; `Python 3.14.10`; `gcc` and `cc` are the host
  toolchain used to link the seed compiler.
- Compile cap: each compiler process runs under `ulimit -v 4000000` (4 GB
  vmem) with `timeout 60` s. CLIF output is captured through a pipe.
- Fixture shapes: `single M=250/500/1000` is a single root file with `M`
  chained defns and a `main` calling the last; `modules K=10/20/40 per=25` is
  a root importing `K` modules, each with 25 chained defns and one exported
  last function (total 250/500/1000 defns).
- Statistics: `min`, `median`, `max`, sample `variance`, `stdev`, CLIF byte
  length, and CLIF sha256. Wall clock is `time.perf_counter()` around a `bash`
  exec of the compiler.

| fixture | total defns | min (s) | median (s) | max (s) | variance (s^2) | stdev (s) | CLIF bytes | CLIF sha256 (prefix) |
|---|--:|--:|--:|--:|--:|--:|--:|---|
| single M=250 | 250 | 0.011686 | 0.012183 | 0.012542 | 0.000000078304 | 0.000280 | 55464 | `c51a9e85d80c` |
| single M=500 | 500 | 0.032512 | 0.033494 | 0.034236 | 0.000000315041 | 0.000561 | 106714 | `f853d5035307` |
| single M=1000 | 1000 | 0.106458 | 0.106742 | 0.107188 | 0.000000054121 | 0.000233 | 211214 | `02855487eece` |
| modules K=10 per=25 | 250 | 0.011290 | 0.011885 | 0.012076 | 0.000000078059 | 0.000279 | 52037 | `b14e30381849` |
| modules K=20 per=25 | 500 | 0.031613 | 0.031828 | 0.032400 | 0.000000090374 | 0.000301 | 100757 | `13ea45e89e32` |
| modules K=40 per=25 | 1000 | 0.102305 | 0.103135 | 0.104073 | 0.000000405818 | 0.000637 | 198250 | `ef9c6a113b80` |

Observed wall time grows about 2.7x-2.8x from 250 to 500 defns and about
3.2x-3.2x from 500 to 1000 defns for both shapes. The measurement times the whole
compiler process, not the loader alone; it cannot separate loader work from
the inherited parse/elaboration/typecheck/emit passes, which dominate the
superlinear trend. It records a compile-time observation only; no throughput
claim is made. Instrument limits: process startup and Python/bash spawn are
included; there is no empty-process floor measurement; source files are warm
on one host; CPU instructions and cycles are not measured; the three sizes
support only the recorded observation, not a loader-only scaling bound.

## Deviations from the proposal or charter

1. Module-file diagnostics use a small writable 16-byte static state
   (`mlDiagState`) written by the loader at module boundaries so `lexDie` and
   `mlDie` can prefix file labels while the loader runs; stdin and
   CLI-before-file formats are unchanged. The module record was extended from
   13 to 15 words with `pathP/pathL` labels. The loader clears the label before
   returning forms, so later-pass errors carry line/column only; `M1k` records
   that limit and compares the child diagnostic to parent s4.
2. Imported module labels use the canonical identity plus `.talma` (for
   example `a.talma`), not the full search-root path; the root label is the
   root path as given. Line and column are included for loader-stage errors.
3. Generic `defn`/`data` exports use the base identifier (`(export Lst lenL)`
   for `(data (Lst A) ...)` and `(defn (lenL A) ...)`); parenthesized generic
   export names are rejected as malformed export forms.
4. The inherited W6 before-failing premise is adapted to build the s3
   grandparent compiler from `talma_s3/frozen.clif`, since m1's parent seed is
   s4; no W6 positive/identity/fault check is removed or weakened.
5. The m1 compiler changes its own `main` to `(argc i32) (argv ptr) i32` as
   specified by the arc and left root signature validation to m2. All m1 test
   fixtures containing `(data ...)` or lambdas declare `extern "malloc"` as the
   inherited F3 constraint requires.
6. `talma_m1/measure-scaling.py` is outside the charter's original allowed
   file list. It is retained because the README, PROPOSAL, and this record
   reference it for a reproducible compile-time scaling measurement; it adds
   no compiler/gate/runtime behavior.
7. `externData` is outside m1's loader scope (pass-through, no type rewrite,
   no cross-module signature/privacy checks); recorded in
   `talma_m1/PROPOSAL.md` §3.2 and §8.
8. Single-file name precedence is implemented by context checks and a
   cross-module privacy exemption; a module can still declare a top-level
   `defn`/`data` whose mangled name is emitted, but calls/types resolve to the
   builtin/core name exactly as single-file input does.

## Tracked findings

Carried from the strings arc without change or new ownership:
`bufPushDec` signed i64-min literal defect and F1 `errNonAscii` (next
lexer/literal tier; reproducers in `talma_strings/ARC-CLOSURE.md`); the
out-of-scope ledger findings in `assembler/README.md`, `BASELINE.md`, and
`talma_tier23/BENCHMARK_MATRIX.md`; the prior `talma_strings/ARC-CLOSURE.md`
merge-date wording and `docs/PERFORMANCE_DISCIPLINE.md` P1b-gate wording.
This tier adds no compiler cell/type/drop, assembler change, or runtime
finding. The F3 data-without-malloc constraint remains inherited and is not
changed here.

m1-scoped limitations recorded for later work: identity comparison is the
normalized path string only, with no realpath/inode/device canonicalization
and root identity equal to its basename, so two aliases of one physical file
load as two modules; `externData` is pass-through outside the loader's
rewrite/dedup/privacy rules; and later-pass diagnostics carry line/column only
because the loader clears its file label before returning forms.
