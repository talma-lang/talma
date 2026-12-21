# talma_x3 proposal: front-end extraction and second modular seed

As-built proposal for the `talma_x3` row of `talma_compiler/ARC-PROPOSAL.md`
§4.1, §4.2, §4.3, §4.5, §4.6, §4.7, and §4.8, with the parent seed set by
`talma_compiler/ARC-AMENDMENT.md` (the tier ladder uses the previous tier seed,
so the `talma_x3` parent is `talma_x2/frozen.clif`). The baseline is `main` at
`0230a790af71505d50c1c408575a7fccf4de8ca5`, clean tree, with `talma_x2` as the
parent tier.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier. Tier evidence is recorded in
`talma_x3/FREEZE_READINESS.md`.

## Scope and baseline

`(measured)` The parent source `talma_x2/src/compiler.talma` is 11037 lines,
519166 bytes, sha256
`a0948206a25dfad616ca5c42d70ea582dfcf75444f7ebcb0507d25eee54d932e`; the five
parent modules are `talma_x2/lib/cmp/{base,bytes,types,diag,names}.talma` with
the recorded `talma_x2/X2_HASHES` hashes. The parent seed
`talma_x2/frozen.clif` is 1225483 bytes, sha256
`54bdc3d13d2b331d1128d48c690146ef574a5ce431fb1cfbab49c44d88a793ae`, with 1133
`^function %` declarations. The single-file parent source remains
`talma_l1/src/compiler.talma`, 12282 lines, 632261 bytes, sha256
`4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`.

`(measured)` Scope as built: `talma_x3/` contains 21 files: the modular root
`src/compiler.talma`, eleven modules under `lib/cmp/`, `frozen.clif`,
`PROPOSAL.md`, `FREEZE_READINESS.md`, `X3_HASHES`, `check-step.sh`,
`test/x3_check.py`, `test/ci_policy.py`, `test/module_manifest.tsv`, and
`test/expected_module_forms.tsv`. No `.talma` fixture is committed under
`talma_x3/test/`. `talma_x2/`, `talma_l1/`, `talma_x1/`, older tiers,
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
`STATE.md`, `docs/history/`, archive contents other than `archive/README.md`,
`assembler/`, `talma_build.sh`, and `talma_benchmarks/` are unchanged. The
edited paths are `.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`,
`archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`docs/BACKEND_ASSEMBLER_NOTE.md`, and `docs/TOOL_LANGUAGE_PLAN.md`.

## Module partition

`(measured)` The twelve files hold 1244 parent top-level forms: 1234 non-extern
forms appear byte-identically once, and the 10 parent `(extern ...)` forms
appear in root and are duplicated byte-identically only in modules that
reference them. All 881 non-main source defns carry their
`D$$<encoded module>$$` prefix. No definition is rewritten, added, or removed.

| module id / file | rank | direct deps | parent forms | extents (lines / bytes / sha256) |
|---|---:|---|---:|---|
| `cmp/base` / `lib/cmp/base.talma` | 0 | none | 26 | 240 / 8604 / `0d7735f2...` |
| `cmp/bytes` / `lib/cmp/bytes.talma` | 0 | none | 340 | 988 / 51368 / `0d89f499...` |
| `cmp/types` / `lib/cmp/types.talma` | 1 | `cmp/base` | 69 | 903 / 41985 / `d42b7623...` |
| `cmp/diag` / `lib/cmp/diag.talma` | 1 | `cmp/base`, `cmp/bytes` | 7 | 75 / 2802 / `b8e9ee9f...` |
| `cmp/names` / `lib/cmp/names.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 21 | 197 / 9350 / `7b0195a4...` |
| `cmp/lexer` / `lib/cmp/lexer.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 37 | 310 / 10706 / `df766556...` |
| `cmp/parser` / `lib/cmp/parser.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 11 | 145 / 7219 / `e8282866...` |
| `cmp/data` / `lib/cmp/data.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 35 | 633 / 32356 / `a9155a38...` |
| `cmp/prelude` / `lib/cmp/prelude.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 42 | 413 / 16031 / `27debf7f...` |
| `cmp/mono` / `lib/cmp/mono.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 95 | 952 / 47154 / `3fb7311e...` |
| `cmp/elab` / `lib/cmp/elab.talma` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names`, `cmp/data` | 63 | 1040 / 50465 / `fd3f1ea6...` |
| root `compiler` / `src/compiler.talma` | 5 | all 11 `cmp/*` modules | 488 | 7533 / 353326 / `3360a548...` |

`(derived)` Every actual `(use ...)` edge points to a strictly lower rank, so
the module DAG is acyclic; `x3_check.py --root .` verifies the manifest order,
exact expected module-form lines, export lists, ranks, deps, and verbatim form
inventory. Falsifier: a cycle, an edge that does not decrease rank, an export
name missing from its module, a non-root `main`, a `std/*` or `std/pre/*`
import, or a parent form that is changed, added, removed, or duplicated.

### Verbatim reassignments and dependency deviations

`(derived)` The following verbatim moves/deviations keep the planned ranks
without rewriting a definition, changing a rank, or changing the loader:

| item | planned range/deps | assigned file/deps | reason |
|---|---|---|---|
| `expectIdent` | x2 root (x2 reassignment from `cmp/types` range `:2808-2855`), proposal elab range `:2820` | moved verbatim to `cmp/names`; `cmp/names` adds `cmp/diag` | `data` (rank 3) and `mono` (rank 3) call `expectIdent`; `elab` (rank 4) also calls it. Keeping it in root or elab would require a higher-rank edge. `expectIdent` calls `lexDie` in `cmp/diag`, so rank-2 `cmp/names` gains `cmp/diag` (rank 1), a strict rank decrease. This supersedes the x2 root reassignment. |
| `typeToEmitTag` | x2 root, outside the six extraction ranges | moved verbatim to `cmp/types` | `elab` calls `typeToEmitTag`; `cmp/elab` rank 4 cannot import root rank 5. The body uses only `cmp/types` definitions (`Type`, `tagOf`, `primKind`, tag selectors), so `cmp/types` keeps its `cmp/base` dependency. |
| `injectRcPrelude`, `injectStrPrelude`, `injectViewPrelude`, `injectUtf8Prelude`, `injectFmtPrelude` | proposal prelude range `:2272-2668` | stay in root `src/compiler.talma` | The five injectors call `tokenize` and `parseUnit`. `cmp/prelude` rank 3 would need `cmp/parser` rank 3 (equal rank, rejected). Root rank 5 already imports `cmp/lexer` and `cmp/parser` for loader code and `main`; keeping the injectors there adds no dependency. `cmp/prelude` keeps the scans, lowering, and merge helpers. |
| `cmp/parser` dependency | planned deps include `cmp/lexer` | actual deps `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`; `cmp/lexer` omitted | `parser` consumes a token list and references no `cmp/lexer` name; the strict-rank omission is recorded. |
| `cmp/prelude` dependency | planned deps `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names` | adds `cmp/diag` (rank 1 < rank 3) | `lowerStrNode` calls `lexDie`; the injectors that called lexer/parser stay in root. |
| `cmp/mono` dependency | planned deps `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names` | adds `cmp/diag` (rank 1 < rank 3) | `recordInst`, `rwBareIdent`, `rwTypeArg`, `rwCtorCall`, and `collectTemplates` call `lexDie`. |
| x2 module forms inside new ranges | proposal ranges | stay in their x2 module | `cmp/diag` keeps `mlDiag*` and `lexDie` (`:1197-1228`); `cmp/types` keeps `sTag`/`sLine`/`sCol`, `param`/`case*`, `vtFind*`/`fnFind*`/`dataFind*`; `cmp/names` keeps `isPascal`, `sidentEqCstr`, `isBuiltin`, `isFormNamed`, `formItem`, `defnConv`; no move needed and ranks remain strictly decreasing. |
| `mlDiagState` | x2 reassignment | stays verbatim in `cmp/diag` | Mutable diagnostic state read/written only by `cmp/diag`; x2 reassignment retained. |

Falsifier: a byte difference in any moved form, a rank/DAG mismatch, or an
unrecorded dependency edge.

### Export surface

`(measured)` Each module has one sorted `(export ...)` form:
`cmp/base` 17 names, `cmp/bytes` 318 names, `cmp/types` 51 names (11 data type
names plus 40 defn names, adding `typeToEmitTag`), `cmp/diag` 5 names,
`cmp/names` 16 names (adding `expectIdent`), `cmp/lexer` 1 name (`tokenize`),
`cmp/parser` 1 name (`parseUnit`), `cmp/data` 4 names, `cmp/prelude` 6 names,
`cmp/mono` 1 name (`monoForms`), and `cmp/elab` 2 names (`elaborate`,
`isUnderscore`). Root has no `(export ...)` and keeps `main`. Exporting a data
type publishes its whole unit; every exported name exists as a top-level name
in its module. Falsifier: an importer references a non-exported name without
the m1 diagnostic, an exported name is absent from the module, root has an
export form, or a module imports `std/*` or `std/pre/*`.

### Externs

`(measured)` Parent extern declarations are copied byte-identically:
`cmp/base` declares `malloc`, `memcpy`, `memcmp`, `read`; `cmp/types` declares
`malloc`; `cmp/diag` declares `write`, `exit`; `cmp/data` and `cmp/elab` declare
`malloc`; root retains all 10 parent extern forms in parent order. No new extern
is introduced.

## Seed and bootstrap evidence

`(measured)` The file-root bootstrap chain uses parent P assembled from
`talma_x2/frozen.clif` and explicit `-I talma_x3/lib`:
`P -> clif_A -> A -> clif_B -> B -> clif_C`. `cmp -s clif_A clif_B` and
`cmp -s clif_B clif_C` exit 0. `talma_x3/frozen.clif` equals `clif_B`
(1227801 bytes, sha256
`560f8f9f7198386026c533723d471fad0c9fa8598c8613d00650af118f38b9da`), a delta of
`+2318` bytes over the x2 seed. The new seed has 1133 `^function %`
declarations and 1134 `function %` tokens, one `%main(`, zero `^;@target `
lines, and zero checked prelude/marker functions. All 881 non-main source defns
carry their `D$$<encoded module>$$` prefix (per-module counts are in
`FREEZE_READINESS.md`); `%main` is unmangled; data-unit symbols carry
`T$$cmp_2ftypes$$`, `V$$cmp_2ftypes$$`, `v$$cmp_2ftypes$$`, and
`B$$cmp_2fbytes$$` prefixes. Falsifier: `clif_B != clif_C`, self-reproduction
to `talma_x3/frozen.clif` differs, a non-main source defn lacks its mangling
prefix, an unmangled non-main source defn declaration appears, or the seed is
not recorded.

## Gate adaptation

`(measured)` `talma_x3/check-step.sh` is copied from `talma_x2/check-step.sh`
with these documented changes; all other inherited assertions, fixtures,
old-root lists, model-corpus call, and fixed-point checks stay in force. Gate
(5) remains a signal expected `same`; gate (8) remains the hard
`clif_B == clif_C` fixed point.

1. Header and chain: `SRC` is the modular x3 root, `LIB` is `talma_x3/lib`,
   `PARENT_FROZEN` is `talma_x2/frozen.clif`, `X3SRC_*` and `X3SEED` name the
   eleven modules and the x3 seed; frozen `X2T`/`X2SEED`/`X2SRC_*` remain
   pointed at `talma_x2/...`. The guard loop includes all eleven modules.
   Steps (2), (4), (7) compile the x3 root in file-root mode with `-I "$LIB"`.
   Step (1) builds P from `talma_x2/frozen.clif`.
2. Current-seed comparisons: the 49 literal `cmp -s` current-seed lines inherited
   in O5d/O6a/R1-R10/X1/M1-M8/C1-C7/O1-O4 are retargeted to
   `talma_x3/frozen.clif`; L1a's `clif_B` comparison uses `$X3SEED`. The 18
   current-source self-emits compile the x3 root with `-I "$LIB"`; the 4
   inherited fault-compiler compiles of current source (`F1C`, `FU10C`, `FW7C`,
   `M1FC`) use `-I "$ROOT/talma_x3/lib"`. The 12 adjacent old-tier single-file
   self-emit lines and L1a's l1 self-emit stay byte-identical to their seeds
   (13/13); X3a adds the x2 tree reproduction (14/14). Frozen x2 seed
   size/hash/pin checks stay against `talma_x2`.
3. Module forms: the 19 current-tree scan sites call the shared
   `x3_module_forms_ok` helper, which runs `x3_check.py --module-forms-only`
   over the root and eleven modules in manifest order against
   `expected_module_forms.tsv`. All 56 `top-level use/export` token lines and
   messages remain. The M1i injected `(use "x")` arm targets a scratch module
   copy; X3a adds injected-use, missing-export, missing-use, and extra-form
   negative arms.
4. Text scans: `$X3ALL` concatenates the root plus eleven modules in manifest
   order for U10/W7 token scans, exact indented-line greps, inherited
   sed-target presence loops, and the M3c literal-min scan; the M3c
   current-source `(use ...)` absence check stays superseded by the
   module-form helper at the same block.
5. Sed fault arms: 42 current-source sed arms map to root or a named module;
   G1's `utf8Valid` literal moved to `cmp/prelude` so that arm targets
   `X3SRC_PRELUDE`; the other 41 keep their target variable (root, bytes, or
   names). The complete mapping table is in `FREEZE_READINESS.md`.
   `s1faultcomp` and `m1_fault_comp` are generalized for the 12-file tree to
   copy the full root and `lib/` tree to scratch, reject match-empty mutations,
   build the fault compiler from parent P in file-root mode with
   `-I <scratch>/lib`, and require compile/assemble/link success before the
   existing assertion. The 42 current arms, 23 frozen-source sed lines (17
   inherited historical + 6 L1d), and 67 fault-helper invocations (44
   `s1faultcomp`, 23 `m1_fault_comp`) remain.
6. Inherited X2 block audit: X2a-X2e stay green against frozen x2 artifacts:
   X2a's self-compile becomes the old-tier x2 tree reproduction
   (`B -I talma_x2/lib talma_x2/src/compiler.talma == talma_x2/frozen.clif`)
   with the frozen x2 pins, file list, seed hash, and x2 validator arms;
   X2b compiles the frozen x2 root with parent P; X2c/X2d/X2e run the frozen
   x2 validator, faults, and pre-split presence checks. X2f retargets current
   docs/CI/seed/gate tokens to x3 while retaining frozen x2 pins and adds the
   stale-x2-gate arm. L1a/L1e/X1/R10 and older checks stay with their frozen
   artifacts. L1e builds `$SCRATCH/PX1` from `talma_x1/frozen.clif` as before.
7. Doc/CI token checks in O5d, O6a, R1e-R10e, X1f, L1f, X2f retarget current
   gate, seed, size, and sha256 tokens to x3 while keeping x1/l1/x2 frozen
   artifact checks and retained record tokens. CI carries
   `bash talma_x3/check-step.sh` and no l1/x1/x2 gate line; 15 stale-gate sed
   arms mutate x3 to x2 (12 inherited R2f-R10e + L1f + X1f + X2f). O6d gains
   the `talma_x2/test/ci_policy.py` hash row after the unchanged l1 row.
   Ledger-rule scans point at `$ROOT/talma_x3/check-step.sh`; no non-comment
   gate line carries a `STATE.md` assertion and no timing assertion exists.
8. Appended X3a-X3f block before the final size line: file list and pins,
   fixed point and self-reproduction, symbol checks, module-form helper arms,
   parent file-root compile and behavior fixtures, validator manifest/tree
   mutation arms, compiler-module and module-boundary fire-on-fault arms,
   before-failing parent/pre-split arms, and docs/CI/pins/frozen-record/
   old-root/gate-fact/non-claim checks.

Falsifier for the gate adaptation: an inherited assertion is weakened,
skipped, or deleted; a mutation matches nothing; a fault compiler build or
link failure is accepted as the runtime/fixture fault; an injected module form
passes; a pinned hash differs; or the gate carries a wall-clock timing
assertion or a non-comment `STATE.md` assertion.

## Validators

`(measured)` `talma_x3/test/x3_check.py --root .` prints `X3 CHECK OK` and
checks the pinned `talma_l1` parent source hash and 1244 forms, the verbatim
inventory across the twelve files, duplicated parent-identical externs, the
five same-name data forms in `cmp/types`, both x2 reassignments and the x3
reassignments (`mlDiagState` in `cmp/diag`, `expectIdent` in `cmp/names`,
`typeToEmitTag` in `cmp/types`, five root-kept prelude injectors), exact
`(use ...)`/`(export ...)` lines and order, valid module paths, no `std/*` or
`std/pre/*` imports, export existence and root no-export, root `main` presence
and no non-root `main`, acyclic strict-rank DAG, manifest/DAG consistency, and
per-module form counts. It accepts `--root`, `--manifest`, `--tree`,
`--expected`, and `--module-forms-only` for scratch mutation arms.

`(measured)` `talma_x3/test/ci_policy.py` expects the two CI jobs `check`
(`ubuntu-latest`, `bash talma_x3/check-step.sh`) and `platform-arm64`
(`ubuntu-24.04-arm`, `bash talma_o6/check-platform.sh`) with 15-minute
timeouts and no forbidden timing/conditional tokens. Its positive arm prints
`CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`;
a scratch mutation replacing the x3 gate line with the x2 gate line fails with
`CI POLICY FAIL`.

## Non-claims

`talma_x3` makes no language feature change, no definition rewrite, no loader
change, no performance claim, and no runtime benchmark row. The gate is
correctness-only with no quiet-machine timing assertion. No item 4, item 5,
item 6, phase-2 tool implementation, or phase-2 tool benchmark is included.
The `externData` pass-through scope, post-loader diagnostic limit, builtin/
core/prelude precedence exemptions, and carried findings remain unchanged.
No new `.talma` module is added under `talma_prereqs/lib/`. `STATE.md` is
merge-maintained and not edited.
