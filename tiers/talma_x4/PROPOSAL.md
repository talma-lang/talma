# talma_x4 proposal: middle/back-end extraction and third modular seed

As-built proposal for the `talma_x4` row of `talma_compiler/ARC-PROPOSAL.md`
§4.1, §4.2, §4.3, §4.5, §4.6, §4.7, and §4.8, with the parent seed set by
`talma_compiler/ARC-AMENDMENT.md` (the tier ladder uses the previous tier seed,
so the `talma_x4` parent is `talma_x3/frozen.clif`). The baseline is `main` at
`0e764c008b341e38b33ff1f34762fe31645be327`, clean tree, with `talma_x3` as the
parent tier.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier. Tier evidence is recorded in
`talma_x4/FREEZE_READINESS.md`.

## Scope and baseline

`(measured)` The parent source `talma_x3/src/compiler.talma` is 7533 lines,
353326 bytes, sha256
`3360a5480c77f232f0b0c5a77d9728860ef12725b7f26bf401d616d88dc87118`; the eleven
parent modules are `talma_x3/lib/cmp/*.talma` with the recorded `talma_x3/X3_HASHES`
hashes. The parent seed `talma_x3/frozen.clif` is 1227801 bytes, sha256
`560f8f9f7198386026c533723d471fad0c9fa8598c8613d00650af118f38b9da`, with 1133
`^function %` declarations. The single-file parent source remains
`talma_l1/src/compiler.talma`, 12282 lines, 632261 bytes, sha256
`4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`.

`(measured)` Scope as built: `talma_x4/` contains 27 files: the modular root
`src/compiler.talma`, seventeen modules under `lib/cmp/`, `frozen.clif`,
`PROPOSAL.md`, `FREEZE_READINESS.md`, `X4_HASHES`, `check-step.sh`,
`test/x4_check.py`, `test/ci_policy.py`, `test/module_manifest.tsv`, and
`test/expected_module_forms.tsv`. No `.talma` fixture is committed under
`talma_x4/test/`. `talma_x3/`, `talma_x2/`, `talma_l1/`, `talma_x1/`, older
tiers, `talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
`STATE.md`, `docs/history/`, archive contents other than `archive/README.md`,
`assembler/`, `talma_build.sh`, and `talma_benchmarks/` are unchanged. The
edited paths are `.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`,
`archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`docs/BACKEND_ASSEMBLER_NOTE.md`, and `docs/TOOL_LANGUAGE_PLAN.md`.

## Module partition

`(measured)` The eighteen files hold 1244 parent top-level forms: 1234
non-extern forms appear byte-identically once, and the 10 parent
`(extern ...)` forms appear in root and are duplicated byte-identically only in
modules that reference them. All 881 non-main source defns carry their
`D$$<encoded module>$$` prefix; no definition is rewritten, added, or removed.

| module id / file | rank | direct deps | parent forms | extents (lines / bytes / sha256) |
|---|---:|---|---:|---|
| `cmp/base` / `lib/cmp/base.talma` | 0 | none | 26 | 240 / 8604 / `0d7735f2...` |
| `cmp/bytes` / `lib/cmp/bytes.talma` | 0 | none | 340 | 988 / 51368 / `0d89f499...` |
| `cmp/types` / `lib/cmp/types.talma` | 1 | `cmp/base`, `cmp/bytes` | 71 | 927 / 43016 / `2b5f53db...` |
| `cmp/diag` / `lib/cmp/diag.talma` | 1 | `cmp/base`, `cmp/bytes` | 7 | 75 / 2802 / `b8e9ee9f...` |
| `cmp/names` / `lib/cmp/names.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 21 | 197 / 9350 / `7b0195a4...` |
| `cmp/lexer` / `lib/cmp/lexer.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 37 | 310 / 10706 / `df766556...` |
| `cmp/unroll` / `lib/cmp/unroll.talma` | 2 | `cmp/base`, `cmp/types` | 16 | 232 / 11174 / `4111d668...` |
| `cmp/borrow` / `lib/cmp/borrow.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types` | 29 | 460 / 24238 / `4131ca30...` |
| `cmp/emit` / `lib/cmp/emit.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types` | 172 | 2531 / 110458 / `04e4d354...` |
| `cmp/parser` / `lib/cmp/parser.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 11 | 145 / 7219 / `e8282866...` |
| `cmp/data` / `lib/cmp/data.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 35 | 633 / 32356 / `a9155a38...` |
| `cmp/prelude` / `lib/cmp/prelude.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 42 | 413 / 16031 / `27debf7f...` |
| `cmp/mono` / `lib/cmp/mono.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 95 | 952 / 47154 / `3fb7311e...` |
| `cmp/reuse` / `lib/cmp/reuse.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names`, `cmp/borrow` | 35 | 474 / 23866 / `76438d19...` |
| `cmp/typecheck` / `lib/cmp/typecheck.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | 18 | 533 / 27287 / `255bbd33...` |
| `cmp/elab` / `lib/cmp/elab.talma` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names`, `cmp/data` | 63 | 1040 / 50465 / `fd3f1ea6...` |
| `cmp/rc` / `lib/cmp/rc.talma` | 4 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names`, `cmp/borrow`, `cmp/reuse`, `cmp/typecheck` | 51 | 1352 / 71972 / `2459a0e6...` |
| root `compiler` / `src/compiler.talma` | 5 | 15 `cmp/*` modules | 165 | 1974 / 84432 / `1a584975...` |

`(derived)` Every actual `(use ...)` edge points to a strictly lower rank, so
the module DAG is acyclic; `x4_check.py --root .` verifies the manifest order,
exact expected module-form lines, export lists, ranks, deps, and verbatim form
inventory. Falsifier: a cycle, an edge that does not decrease rank, an export
name missing from its module, a non-root `main`, a `std/*` or `std/pre/*`
import, or a parent form that is changed, added, removed, or duplicated.

### Verbatim reassignments and dependency deviations

`(derived)` The following verbatim moves/deviations keep the planned ranks
without rewriting a definition, changing a rank, or changing the loader:

| item | planned range/deps | assigned file/deps | reason |
|---|---|---|---|
| `prependClosureParam`, `prependClosureParamGo` | x4 `cmp/rc` range (`:6537-6548`) | moved verbatim to `cmp/types`; `cmp/types` adds `cmp/bytes` | `cmp/emit` (rank 2) calls `prependClosureParam`; `cmp/rc` (rank 4) also owns the defn. Keeping it in rank-4 `cmp/rc` would require a rank-2 -> rank-4 edge. `cmp/types` (rank 1) uses only `param`, `prim`, `ptr`, `closureParamName` (`cmp/bytes`, rank 0), and the `list*` helpers (`cmp/base`, rank 0); both edges strictly decrease rank. |
| `cmp/rc` dependency | planned deps omit `cmp/typecheck` | adds `cmp/typecheck` (rank 3 < rank 4) | `crwDefns` and `crwTerm` call `tEnvFromParams`, which lives in `cmp/typecheck`; `tEnvFromParams` is exported from `cmp/typecheck` and the edge is a strict rank decrease. |
| `expectIdent` | x3 reassignment from x2 root | stays verbatim in `cmp/names`; x3 `cmp/names` deps retained | Carried x3 reassignment; `data`/`mono`/`elab` call it and `cmp/names` keeps `cmp/diag`. |
| `typeToEmitTag` | x3 reassignment | stays verbatim in `cmp/types` | Carried x3 reassignment; `emit` and `elab` call it. |
| `mlDiagState` | x2 reassignment | stays verbatim in `cmp/diag` | Mutable diagnostic state read/written only by `cmp/diag`. |
| five prelude injectors | x3 root-kept | stay in root `src/compiler.talma` | They call `tokenize`/`parseUnit`; root rank 5 already imports lexer and parser. |

Falsifier: a byte difference in any moved form, a rank/DAG mismatch, or an
unrecorded dependency edge.

### Export surface

`(measured)` Each non-root module has one sorted `(export ...)` form. The x4
modules export: `cmp/unroll` `unrollDefns`; `cmp/borrow` `borrowMaskFor`,
`buildBorrowSigsFix`, `calleeParamEscapes`, `paramEscapesFix`,
`scrIsTagReadOnly`; `cmp/reuse` `buildTransmuteSet`, `consumedByTransmute`,
`transmuteBody`, `transmuteSetHas`; `cmp/rc` `captureRewriteDefns`,
`liftLambdas`; `cmp/typecheck` `tEnvFromParams`, `typeCheck`; `cmp/emit`
`cwBuf`, `cwMake`, `emitProgram`, `emitTargetMarker`. `cmp/types` retains its
51 x3 exports and adds `prependClosureParam`; root has no `(export ...)` and
keeps `main`. Every exported name exists as a top-level name in its module.
Falsifier: an importer references a non-exported name without the m1
diagnostic, an exported name is absent from the module, root has an export
form, or a module imports `std/*` or `std/pre/*`.

### Externs

`(measured)` Parent extern declarations are copied byte-identically:
`cmp/base` declares `malloc`, `memcpy`, `memcmp`, `read`; `cmp/types` declares
`malloc`; `cmp/diag` declares `write`, `exit`; `cmp/data` and `cmp/elab` declare
`malloc`; the five new modules that call `malloc` (`cmp/unroll`, `cmp/borrow`,
`cmp/reuse`, `cmp/rc`, `cmp/emit`) declare the identical parent `malloc` form;
root retains all 10 parent extern forms in parent order. No new extern is
introduced.

## Seed and bootstrap evidence

`(measured)` The file-root bootstrap chain uses parent P assembled from
`talma_x3/frozen.clif` and explicit `-I talma_x4/lib`:
`P -> clif_A -> A -> clif_B -> B -> clif_C`. `cmp -s clif_A clif_B` and
`cmp -s clif_B clif_C` exit 0. `talma_x4/frozen.clif` equals `clif_B`
(1230571 bytes, sha256
`60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d`), a delta of
`+2770` bytes over the x3 seed. The new seed has 1133 `^function %`
declarations and 1134 `function %` tokens, one `%main(`, zero `^;@target `
lines, and zero checked prelude/marker functions. All 881 non-main source defns
carry their `D$$<encoded module>$$` prefix; `%main` is unmangled; data-unit
symbols carry `T$$cmp_2ftypes$$`, `V$$cmp_2ftypes$$`, `v$$cmp_2ftypes$$`, and
`B$$cmp_2fbytes$$` prefixes. Falsifier: `clif_B != clif_C`, self-reproduction
to `talma_x4/frozen.clif` differs, a non-main source defn lacks its mangling
prefix, an unmangled non-main source defn declaration appears, or the seed is
not recorded.

## Gate adaptation

`(measured)` `talma_x4/check-step.sh` is copied from `talma_x3/check-step.sh`
with documented changes; all inherited assertions, fixtures, old-root lists,
model-corpus call, and fixed-point checks stay in force. Gate (5) remains a
signal expected `same`; gate (8) remains the hard `clif_B == clif_C` fixed
point. The adaptation includes: header/chain naming x4 root/lib/seed and
parent x3 seed while keeping frozen x2/x3 variables; retargeting current-seed
comparisons to x4 seed and shared current-source self-emit; mapping every
current-source sed arm to the x4 file holding its literal; generalizing
`x4_tree_with_mutated`/`s1faultcomp`/`m1_fault_comp` to the 18-file tree; exact
module-form helper over the 17-module-plus-root tree; doc/CI/seed/gate tokens
retargeted to x4 with 16 stale-gate arms; and the bounded CI-budget reuse plan
recorded in `FREEZE_READINESS.md`. Complete counts, mapping table, and
before/after phase measurements are in `FREEZE_READINESS.md`.

## Validators

`(measured)` `talma_x4/test/x4_check.py --root .` prints `X4 CHECK OK` and
checks the pinned `talma_l1` parent source hash and 1244 forms, the verbatim
inventory across the eighteen files, duplicated parent-identical externs, the
five same-name data forms in `cmp/types`, all recorded reassignments, exact
`(use ...)`/`(export ...)` lines and order, valid module paths, no `std/*` or
`std/pre/*` imports, export existence and root no-export, root `main` presence
and no non-root `main`, acyclic strict-rank DAG, manifest/DAG consistency, and
per-module form counts. It accepts `--root`, `--manifest`, `--tree`,
`--expected`, and `--module-forms-only` for scratch mutation arms.

`(measured)` `talma_x4/test/ci_policy.py` expects the two CI jobs `check`
(`ubuntu-latest`, `bash talma_x4/check-step.sh`) and `platform-arm64`
(`ubuntu-24.04-arm`, `bash talma_o6/check-platform.sh`) with 15-minute
timeouts and no forbidden timing/conditional tokens. Its positive arm prints
`CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`;
a scratch mutation replacing the x4 gate line with the x3 gate line fails with
`CI POLICY FAIL`.

## Non-claims

`talma_x4` makes no language feature change, no definition rewrite beyond the
recorded verbatim reassignments, no loader change, no performance claim, and
no runtime benchmark row. The gate is correctness-only with no quiet-machine
timing assertion. No item 4, item 5, item 6, phase-2 tool implementation, or
phase-2 tool benchmark is included. The `externData` pass-through scope,
post-loader diagnostic limit, builtin/core/prelude precedence exemptions, and
carried findings remain unchanged. No new `.talma` module is added under
`talma_prereqs/lib/`. `STATE.md` is merge-maintained and not edited. The
remaining ladder is x5 (`cmp/loader` extraction), x6 (loader-discriminating
self-host fixed point with four loader/mangling fire-on-fault arms), and x7
(closure record tier with the X7 closure validator).
