# talma_x5 proposal: loader extraction and complete module DAG

As-built proposal for the `talma_x5` row of `talma_compiler/ARC-PROPOSAL.md`
§4.1, §4.2, §4.3, §4.5, §4.6, §4.7, and §4.8, with the parent seed set by the
tier ladder (`talma_x4/frozen.clif`). The baseline is `main` at
`2736dd2d4d847d9a35914485e9315de5df2468ee`, clean tree, with `talma_x4` as the
parent tier.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier. Tier evidence is recorded in
`talma_x5/FREEZE_READINESS.md`.

## Scope and baseline

`(measured)` The parent source `talma_x4/src/compiler.talma` is 1974 lines,
84432 bytes, sha256
`1a58497597bb974ae8911a660f5f1ca8d64af34b1fdff06153d7d29edf7e25ad`; the
seventeen parent modules are `talma_x4/lib/cmp/*.talma` with the recorded
`talma_x4/X4_HASHES` hashes. The parent seed `talma_x4/frozen.clif` is
1230571 bytes, sha256
`60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d`, with 1133
`^function %` declarations, 1134 `function %` tokens, 881 `^function %D$$`
declarations, and one `%main(`. The single-file parent source remains
`talma_l1/src/compiler.talma`, 12282 lines, 632261 bytes, sha256
`4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`.

`(measured)` Scope as built: `talma_x5/` contains 28 files: the modular root
`src/compiler.talma`, eighteen modules under `lib/cmp/`, `frozen.clif`,
`PROPOSAL.md`, `FREEZE_READINESS.md`, `X5_HASHES`, `check-step.sh`,
`test/x5_check.py`, `test/ci_policy.py`, `test/module_manifest.tsv`, and
`test/expected_module_forms.tsv`. No `.talma` fixture is committed under
`talma_x5/test/`. `talma_x4/`, `talma_x3/`, `talma_x2/`, `talma_l1/`,
`talma_x1/`, older tiers, `talma_compiler/ARC-PROPOSAL.md`,
`talma_compiler/ARC-AMENDMENT.md`, `STATE.md`, `docs/history/`, archive
contents other than `archive/README.md`, `assembler/`, `talma_build.sh`, and
`talma_benchmarks/` are unchanged. The edited paths are
`.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`, `archive/README.md`,
`docs/PERFORMANCE_DISCIPLINE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, and
`docs/TOOL_LANGUAGE_PLAN.md`.

## Module partition

`(measured)` The nineteen files hold 1244 parent top-level forms: 1234
non-extern forms appear byte-identically once, and each parent
`(extern ...)` form is copied byte-identically only into modules that
reference it. The root `src/compiler.talma` holds only `main` plus its eleven
`(use ...)` headers and the `write` extern. The 18 modules complete the DAG;
`cmp/loader` owns the 159 `ml*` loader defns, and the five prelude injectors
move verbatim from the old root to `cmp/prelude`.

| module id / file | rank | direct deps | parent forms | extents (lines / bytes / sha256) |
|---|---:|---|---:|---|
| `cmp/base` / `lib/cmp/base.talma` | 0 | none | 26 | 240 / 8604 / `0d7735f2...` |
| `cmp/bytes` / `lib/cmp/bytes.talma` | 0 | none | 340 | 988 / 51368 / `0d89f499...` |
| `cmp/types` / `lib/cmp/types.talma` | 1 | `cmp/base`, `cmp/bytes` | 71 | 927 / 43016 / `2b5f53db...` |
| `cmp/diag` / `lib/cmp/diag.talma` | 1 | `cmp/base`, `cmp/bytes` | 7 | 75 / 2802 / `b8e9ee9f...` |
| `cmp/names` / `lib/cmp/names.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 22 | 204 / 9573 / `67cbd447...` |
| `cmp/lexer` / `lib/cmp/lexer.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 37 | 310 / 10706 / `df766556...` |
| `cmp/unroll` / `lib/cmp/unroll.talma` | 2 | `cmp/base`, `cmp/types` | 16 | 232 / 11174 / `4111d668...` |
| `cmp/borrow` / `lib/cmp/borrow.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types` | 29 | 460 / 24238 / `4131ca30...` |
| `cmp/emit` / `lib/cmp/emit.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types` | 172 | 2531 / 110458 / `04e4d354...` |
| `cmp/parser` / `lib/cmp/parser.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 11 | 145 / 7219 / `e8282866...` |
| `cmp/data` / `lib/cmp/data.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 35 | 633 / 32356 / `a9155a38...` |
| `cmp/prelude` / `lib/cmp/prelude.talma` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names`, `cmp/lexer`, `cmp/parser` | 47 | 444 / 17316 / `5ea7604e...` |
| `cmp/mono` / `lib/cmp/mono.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 95 | 952 / 47154 / `3fb7311e...` |
| `cmp/reuse` / `lib/cmp/reuse.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names`, `cmp/borrow` | 35 | 474 / 23866 / `76438d19...` |
| `cmp/typecheck` / `lib/cmp/typecheck.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 18 | 533 / 27287 / `255bbd33...` |
| `cmp/elab` / `lib/cmp/elab.talma` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names`, `cmp/data` | 62 | 1034 / 50243 / `87687403...` |
| `cmp/rc` / `lib/cmp/rc.talma` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names`, `cmp/borrow`, `cmp/reuse`, `cmp/typecheck` | 51 | 1352 / 71972 / `2459a0e6...` |
| `cmp/loader` / `lib/cmp/loader.talma` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/lexer`, `cmp/parser`, `cmp/names` | 159 | 1847 / 77912 / `eab561bf...` |
| root `compiler` / `src/compiler.talma` | 5 | 11 `cmp/*` modules (`base`, `types`, `unroll`, `emit`, `data`, `prelude`, `mono`, `typecheck`, `elab`, `rc`, `loader`) | 1 | 96 / 5164 / `e357c7f2...` |

`(derived)` Every actual `(use ...)` edge points to a strictly lower rank:
ranks are 0:2, 1:2, 2:5, 3:5, 4:4, root:5, so the module DAG is acyclic.
`x5_check.py --root .` verifies the manifest order, exact expected module-form
lines, export lists, ranks, deps, and verbatim form inventory. Falsifier: a
cycle, an edge that does not decrease rank, an export name missing from its
module, a non-root `main`, root export or non-main root form, a `std/*` or
`std/pre/*` import, a wrong extern copy target set, or a parent form that is
changed, added, removed, or duplicated.

### Verbatim moves and deviations

`(derived)` The following verbatim moves/deviations keep the planned ranks
without rewriting a definition, changing a rank, or changing the loader:

| item | planned range/deps | assigned file/deps | reason |
|---|---|---|---|
| `cmp/loader` | §4.1 rank 4; deps base, bytes, types, diag, lexer, parser, names; exports `mlLoadProgram` | same rank 4 and exact planned seven deps; owns 159 `ml*` parent forms; exports `mlLoadProgram` only | Loader extraction leaves root with only `main`; the loader calls only `malloc`, `memcmp`, `open`, and `close`, and it uses `tokenize`, `parseUnit`, `mlDie`/`mlDiag*`, `readAll`, `buf*`/`list*`, and name helpers from the seven lower-rank deps. |
| five prelude injectors | §4.1 export surface lists injectors in `cmp/prelude` | five `inject*Prelude` forms move verbatim from root to `cmp/prelude`; `cmp/prelude` adds `cmp/lexer` and `cmp/parser` deps and moves rank 3→4 | The injectors call `tokenize` and `parseUnit`; `cmp/parser` is rank 3, so `cmp/prelude` must be rank 4 to keep strictly decreasing edges. The export list gains the five injectors. |
| `isUnderscore` | x4 in `cmp/elab` | moves verbatim from `cmp/elab` to `cmp/names`; `cmp/elab` exports `elaborate` only; `cmp/names` exports `isUnderscore` | `cmp/names` already depends on `base`, `bytes`, `types`, and `diag`; `cmp/elab` already imports `cmp/names`. Keeping `isUnderscore` in `cmp/elab` would require a rank-4 `cmp/loader`→`cmp/elab` edge, but the loader has no reference to it; moving it to `cmp/names` keeps the loader at rank 4 and the planned seven deps. |
| `mlDiagState` | x2 reassignment | stays verbatim in `cmp/diag` | Mutable diagnostic state read and written only by `cmp/diag`. |
| `expectIdent` | x2/x3 reassignment | stays verbatim in `cmp/names` | Carried reassignment; data/mono/elab call it. |
| `typeToEmitTag` | x3 reassignment | stays verbatim in `cmp/types` | Carried reassignment; emit and elab call it. |
| `prependClosureParam`, `prependClosureParamGo` | x4 reassignment | stay verbatim in `cmp/types` | Carried reassignment; emit calls `prependClosureParam`. |
| root imports | §4.1 lists `cmp/bytes` among root imports | root imports the 11 modules its `main` references; `cmp/bytes` is not directly referenced by `main` and is not imported | The x5 tree compiled with parent P in file-root mode; the observed root use edges are exactly `base`, `types`, `unroll`, `emit`, `data`, `prelude`, `mono`, `typecheck`, `elab`, `rc`, `loader`. `cmp/types` is required for the synthesized `ccTail` constructor of `CallConv`. |
| root extern | x4 root carried all 10 parent externs | root retains only parent `write` extern | `main` calls only `write`; the other externs are declared in the modules that call them. |

Falsifier: a byte difference in any moved form, a rank/DAG mismatch, an
unrecorded dependency edge, or a root form other than `main` plus its exact
use/extern forms.

### Export surface

`(measured)` Each non-root module has one sorted `(export ...)` form. The x5
changes to the x4 export surface are: `cmp/prelude` exports `formsUseFmt`,
`formsUseS3`, `formsUseString`, `formsUseView`, `injectFmtPrelude`,
`injectRcPrelude`, `injectStrPrelude`, `injectUtf8Prelude`,
`injectViewPrelude`, `lowerStringLits`, `mergePreludeForms`; `cmp/names` adds
`isUnderscore` after `isPascal`; `cmp/elab` exports `elaborate` only;
`cmp/loader` exports `mlLoadProgram`; root has no `(export ...)`. Every
exported name exists as a top-level name in its module. Falsifier: an importer
references a non-exported name without the m1 diagnostic, an exported name is
absent from the module, root has an export form, or a module imports `std/*`
or `std/pre/*`.

### Externs

`(measured)` Parent extern declarations are copied byte-identically. The
exact target sets and total copy count are:

| extern | target modules | copies |
|---|---|---:|
| `malloc` | `cmp/base`, `cmp/types`, `cmp/unroll`, `cmp/borrow`, `cmp/emit`, `cmp/data`, `cmp/reuse`, `cmp/elab`, `cmp/rc`, `cmp/loader` | 10 |
| `free` | none | 0 |
| `memcpy` | `cmp/base` | 1 |
| `memcmp` | `cmp/base`, `cmp/loader` | 2 |
| `read` | `cmp/base` | 1 |
| `write` | `cmp/diag`, root `compiler` | 2 |
| `open` | `cmp/loader` | 1 |
| `close` | `cmp/loader` | 1 |
| `exit` | `cmp/diag` | 1 |
| `fputs` | none | 0 |

The total is 19 parent-identical extern copies. No new extern signature is
introduced. Falsifier: a copy differs from the parent extern form, a module
uses an extern without declaring it, or the target set differs from the table.

## Seed and bootstrap evidence

`(measured)` The file-root bootstrap chain uses parent P assembled from
`talma_x4/frozen.clif` and explicit `-I talma_x5/lib`:
`P -> clif_A -> A -> clif_B -> B -> clif_C`. `cmp -s clif_A clif_B` and
`cmp -s clif_B clif_C` exit 0. `talma_x5/frozen.clif` equals `clif_B`
(1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`), a delta of
`+1877` bytes over the x4 seed. The new seed has 1133 `^function %`
declarations, 1134 `function %` tokens, one `%main(`, zero `^;@target `
lines, zero checked prelude/marker functions, and 881 `^function %D$$`
declarations with expected per-module distribution: base 26, bytes 0, types
60, diag 6, names 22, lexer 37, unroll 16, borrow 29, emit 172, parser 11,
data 35, prelude 47, mono 95, reuse 35, typecheck 18, elab 62, rc 51, loader
159, root 0. `D$$compiler$$main` is absent; the `D$$cmp_2floader$$` prefix is
present. Falsifier: `clif_B != clif_C`, self-reproduction to
`talma_x5/frozen.clif` differs, a non-main source defn lacks its mangling
prefix, an unmangled non-main source defn declaration appears, or the seed is
not recorded.

## Validators and gate

`(measured)` `talma_x5/test/x5_check.py --root .` prints `X5 CHECK OK` and
checks the pinned `talma_l1` parent source hash and 1244 forms, the verbatim
inventory across the nineteen files, byte-identical parent extern copies with
exact target sets including `none` rows, the five same-name data forms in
`cmp/types`, all recorded reassignments including `isUnderscore` to
`cmp/names` and the five injectors to `cmp/prelude`, exact
`(use ...)`/`(export ...)` lines and order, valid module paths, no `std/*` or
`std/pre/*` imports, export existence and root no-export, root-only-`main`,
no non-root `main`, acyclic strict-rank DAG, manifest/DAG consistency, and
per-module form counts. It accepts `--root`, `--manifest`, `--tree`,
`--expected`, and `--module-forms-only` for scratch mutation arms.

`(measured)` `talma_x5/test/ci_policy.py` expects the two CI jobs `check`
(`ubuntu-latest`, `bash talma_x5/check-step.sh`) and `platform-arm64`
(`ubuntu-24.04-arm`, `bash talma_o6/check-platform.sh`) with 15-minute
timeouts and no forbidden timing/conditional tokens. Its positive arm prints
`CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`;
a scratch mutation replacing the x5 gate line with the x4 gate line fails with
`CI POLICY FAIL`.

`(measured)` `talma_x5/check-step.sh` keeps the inherited assertions and
16/16 old-tier reproductions (12 adjacent single-file tiers, `l1`, and the x2,
x3, and x4 modular frozen trees), adds X5a-X5f positive, fire-on-fault, and
before-failing arms, and retargets current doc/CI/seed tokens to x5 while
retaining x1/l1/x2/x3/x4 records. Gate (5) reports `clif_A == clif_B` as a
signal expected `same` (`EXPECTED for x5 — the loader extraction keeps the
parent x4 emit path unchanged; parent x4 and child x5 emit the same clif`);
gate (8) is the hard `clif_B == clif_C` fixed point. Complete counts, the
42-arm sed table, fault-helper cache counts, and the local/CI timing records
are in `talma_x5/FREEZE_READINESS.md`.

## Non-claims

`talma_x5` makes no language feature change, no definition rewrite beyond the
recorded verbatim moves, no loader semantics change, no performance claim,
and no runtime benchmark row. The gate is correctness-only with no
quiet-machine timing assertion. The `externData` pass-through scope,
post-loader diagnostic limit, builtin/core/prelude precedence exemptions, and
carried findings remain unchanged. No new `.talma` module is added under
`talma_prereqs/lib/`. `STATE.md` is merge-maintained and not edited. The
remaining ladder is x6 (loader-discriminating self-host fixed point with four
loader/mangling fire-on-fault arms) and x7 (closure record tier with the X7
closure validator).
