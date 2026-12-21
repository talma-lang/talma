# talma_x2 proposal: leaf extraction and first modular seed

As-built proposal for the `talma_x2` row of `talma_compiler/ARC-PROPOSAL.md`
§4.1, §4.2, §4.3, §4.5, §4.6, §4.7, and §4.8, with the parent seed set by
`talma_compiler/ARC-AMENDMENT.md`. The baseline is `main` at
`ea1f9b2c1331912f2ab82aa5d00f805a45115fab`, clean tree, with `talma_l1` as the
parent tier.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier. Tier evidence is recorded in
`talma_x2/FREEZE_READINESS.md`.

## Scope and baseline

`(measured)` The parent source `talma_l1/src/compiler.talma` is 12282 lines,
632261 bytes, sha256
`4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`. The parent
seed `talma_l1/frozen.clif` is 1120553 bytes, sha256
`b5ee717ca4faef4ebc0cb1f616c709446e05f053aaf975413bfaacc07399c024`, with 1133
`^function %` declarations. The parent gate `talma_l1/check-step.sh` is 18259
lines, 1104677 bytes, sha256
`876b04497a40737f824ec13dc3eb3c48e7e3222af800ad61965d5bf496cc4aee`.

`(measured)` Scope as built: `talma_x2/` contains 15 files: the modular root
`src/compiler.talma`, five modules under `lib/cmp/`, `frozen.clif`, `PROPOSAL.md`,
`FREEZE_READINESS.md`, `X2_HASHES`, `check-step.sh`, `test/x2_check.py`,
`test/ci_policy.py`, `test/module_manifest.tsv`, and
`test/expected_module_forms.tsv`. No `.talma` fixture is committed under
`talma_x2/test/`. `talma_l1/`, `talma_x1/`, older tiers,
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`, `STATE.md`,
`docs/history/`, archive contents other than `archive/README.md`, `assembler/`,
`talma_build.sh`, and `talma_benchmarks/` are unchanged. The edited paths are
`.github/workflows/ci.yml`, `README.md`, `BENCHMARKS.md`, `archive/README.md`,
`docs/PERFORMANCE_DISCIPLINE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, and
`docs/TOOL_LANGUAGE_PLAN.md`.

## Module partition

`(measured)` The six files hold 1244 parent top-level forms: 1234 non-extern
forms appear byte-identically once, and the 10 parent `(extern ...)` forms
appear in root and are duplicated byte-identically only in modules that
reference them. The five same-name `data` forms (`FnSig`, `FnEntry`,
`DataEntry`, `DefnEntry`, `Program`) appear verbatim in `cmp/types`. No
definition is rewritten, added, or removed.

| module id / file | rank | direct deps | parent forms | extents (lines / bytes / sha256) |
|---|---:|---|---:|---|
| `cmp/base` / `lib/cmp/base.talma` | 0 | none | 26 | 239 / 8603 / `131b10c2...` |
| `cmp/bytes` / `lib/cmp/bytes.talma` | 0 | none | 340 | 987 / 51367 / `b010418f...` |
| `cmp/types` / `lib/cmp/types.talma` | 1 | `cmp/base` | 68 | 848 / 39275 / `d43b95cb...` |
| `cmp/diag` / `lib/cmp/diag.talma` | 1 | `cmp/base`, `cmp/bytes` | 7 | 74 / 2801 / `478258e7...` |
| `cmp/names` / `lib/cmp/names.talma` | 2 | `cmp/base`, `cmp/bytes`, `cmp/types` | 20 | 188 / 9118 / `7751a770...` |
| root `compiler` / `src/compiler.talma` | 3 | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 773 | 11037 / 519166 / `a0948206...` |

`(derived)` Every actual `(use ...)` edge points to a strictly lower rank, so
the module DAG is acyclic; `x2_check.py --root .` verifies the manifest order,
exact expected module-form lines, export lists, ranks, deps, and verbatim form
inventory. Falsifier: a cycle, an edge that does not decrease rank, an export
name missing from its module, a non-root `main`, a `std/*` or `std/pre/*`
import, or a parent form that is changed, added, removed, or duplicated.

### Verbatim reassignments

`(derived)` Two parent forms are assigned away from the literal range in
`ARC-PROPOSAL.md` §4.1 to keep the planned ranks without rewriting or changing
the DAG ranks:

| parent form | proposal range | assigned file | reason |
|---|---|---|---|
| `(bytes mlDiagState ...)` | `cmp/bytes` static bytes | `cmp/diag` | mutable diagnostic state is read and written only by `cmp/diag`; the proposal text states it stays in `cmp/diag`, and `cmp/bytes` stays immutable data with rank 0 |
| `(defn expectIdent ...)` | `cmp/types` `:2808-2855` | root `src/compiler.talma` | `expectIdent` calls `lexDie` in `cmp/diag`; keeping it in rank-1 `cmp/types` would add a same-rank edge `cmp/types -> cmp/diag`, so it moves verbatim to rank-3 root |

Falsifier: a byte difference in either form relative to the parent source, or
a rank/DAG mismatch.

### Export surface

`(measured)` Each module has one sorted `(export ...)` form:
`cmp/base` 17 names, `cmp/bytes` 318 names, `cmp/types` 50 names (11 data type
names plus 39 defn names), `cmp/diag` 5 names, `cmp/names` 15 names. Root has no
`(export ...)` and keeps `main`. Exporting a data type publishes its whole
unit; every exported name exists as a top-level name in its module. Falsifier:
an importer references a non-exported name without the m1 diagnostic, an
exported name is absent from the module, root has an export form, or a module
imports `std/*` or `std/pre/*`.

### Externs

`(measured)` Parent extern declarations are copied byte-identically:
`cmp/base` declares `malloc`, `memcpy`, `memcmp`, `read`; `cmp/types` declares
`malloc`; `cmp/diag` declares `write`, `exit`; root retains all 10 parent extern
forms in parent order. No new extern is introduced.

## Seed and bootstrap evidence

`(measured)` The file-root bootstrap chain uses parent P assembled from
`talma_l1/frozen.clif` and explicit `-I talma_x2/lib`:
`P -> clif_A -> A -> clif_B -> B -> clif_C`. `cmp -s clif_A clif_B` and
`cmp -s clif_B clif_C` exit 0. `talma_x2/frozen.clif` equals `clif_B`
(1225483 bytes, sha256
`54bdc3d13d2b331d1128d48c690146ef574a5ce431fb1cfbab49c44d88a793ae`), a delta of
`+104930` bytes over the l1 seed, above the `872 * 13 = 11336` byte lower
bound. The new seed has 1133 `^function %` declarations and 1134
`function %` tokens, one `%main(`, zero `^;@target ` lines, and zero checked
prelude/marker functions. All 881 non-main source defns carry their
`D$$<encoded module>$$` prefix; `%main` is unmangled; data-unit symbols carry
`T$$cmp_2ftypes$$`, `V$$cmp_2ftypes$$`, `v$$cmp_2ftypes$$`, and
`B$$cmp_2fbytes$$` prefixes. Falsifier: `clif_B != clif_C`, self-reproduction
to `talma_x2/frozen.clif` differs, a non-main source defn lacks its mangling
prefix, an unmangled non-main source defn declaration appears, or the seed
delta is below 11336 bytes.

## Gate adaptation

`(measured)` `talma_x2/check-step.sh` is copied from `talma_l1/check-step.sh`
with these documented changes; all other inherited assertions, fixtures,
old-root lists, model-corpus call, and fixed-point checks stay in force. Gate
(5) remains a signal expected `same`; gate (8) remains the hard
`clif_B == clif_C` fixed point.

1. Header and chain: `SRC` is the modular root, `PARENT_FROZEN` is
   `talma_l1/frozen.clif`, module paths `X2SRC_BASE..X2SRC_NAMES` and
   `X2SEED` are defined; steps (2), (4), (7) compile the root in file-root mode
   with `-I "$LIB"`. Step (1) builds P from `talma_l1/frozen.clif`.
2. Current-seed comparisons: 49 literal `cmp -s` lines use
   `$ROOT/talma_x2/frozen.clif`, replacing 19 clif_B, 18 current-source
   self-emits, and 12 old-tier clif_B lines; the L1a `clif_B` comparison uses
   `$X2SEED`. The 18 current-source self-emits compile in file-root mode. The
   12 old-tier source self-emits remain byte-identical and compare to their
   old seeds; together with L1a's l1 source self-emit, 13/13 old single-file
   reproductions match.
3. Module forms: the 19 `grep -qE '^\((use|export)...' "$SRC"` sites call the
   shared `x2_module_forms_ok` helper, which runs `x2_check.py
   --module-forms-only` over the root and five modules in manifest order
   against `expected_module_forms.tsv`. All 56 `top-level use/export` token
   lines and messages remain. The M1i injected `(use "x")` arm targets a
   scratch module copy; X2a adds negative arms for injected use, missing
   export, missing use, and extra form.
4. Text scans: concatenated root plus five modules in manifest order
   (`$X2ALL`) replaces `$SRC` in U10/W7 token scans, exact indented-line
   checks, inherited sed-target presence loops, and the M3c literal-min scan.
   The M3c current-source `(use ...)` absence check is superseded by the exact
   module-form helper at the same block. The two early inherited fault arms
   (19d F2 and 20c GATE-B), the 21d LSB arm, and the leak backstops copy the
   module tree to scratch, mutate the target module, and compile the scratch
   root with B in file-root mode.
5. Sed fault arms: all 42 current-source sed arms map to root or a named
   module (15 root `$SRC`, 27 module `$X2SRC_*`, including the `m1_fault_comp`
   helper); the complete mapping table is in `FREEZE_READINESS.md`.
   `s1faultcomp` and `m1_fault_comp` copy the full root and `lib/` tree to
   scratch, assert the mutated file differs from the original, compile the
   scratch root from parent P in file-root mode with `-I <scratch>/lib`, and
   require compile/assemble/link success before the existing assertion. The
   42 current arms, 23 frozen-source sed lines, and 67 fault-helper invocations
   (44 `s1faultcomp`, 23 `m1_fault_comp`) remain.
6. L1 block audit: L1e builds a separate `$SCRATCH/PX1` from
   `talma_x1/frozen.clif` for the `duplicate local name: Box` and
   `duplicate local name: FnSig` rejection arms; L1a/L1b/L1c/L1d stay with B
   and parent P. L1f CI checks use `talma_x2/test/ci_policy.py`, expect the x2
   gate, and mutate x2 to l1 for the stale-gate fault.
7. Doc/CI token checks in inherited O5d, O6a, R1a-R10e, X1f, and L1f retarget
   current gate, seed, size, and sha256 tokens to x2 while keeping x1 and l1
   frozen artifact checks and retained record tokens. CI carries
   `bash talma_x2/check-step.sh` and no l1 or x1 gate line.
8. Appended X2a-X2f block before the final size line: file list and pins,
   fixed point and self-reproduction, symbol checks, module-form helper arms,
   parent file-root compile and behavior fixtures, validator manifest/tree
   mutation arms, extracted-module and module-boundary fire-on-fault arms,
   before-failing parent/pre-split arms, and docs/CI/pins/frozen-record/
   old-root/gate-fact/non-claim checks.

Falsifier for the gate adaptation: an inherited assertion is weakened,
skipped, or deleted; a mutation matches nothing; a fault compiler build or
link failure is accepted as the runtime/fixture fault; an injected module form
passes; a pinned hash differs; or the gate carries a wall-clock timing
assertion or a non-comment `STATE.md` assertion.

## Validators

`(measured)` `talma_x2/test/x2_check.py --root .` prints `X2 CHECK OK` and
checks the pinned parent source hash, verbatim form inventory across the six
files, duplicated parent-identical externs, five same-name data forms, exact
`(use ...)`/`(export ...)` lines and order, valid module paths, no `std/*` or
`std/pre/*` imports, export existence and root no-export, root `main` presence
and no non-root `main`, acyclic strict-rank DAG, manifest/DAG consistency, and
`X2_HASHES`/inventory structure. It accepts `--root`, `--manifest`, `--tree`,
`--expected`, and `--module-forms-only` for scratch mutation arms.

`(measured)` `talma_x2/test/ci_policy.py` expects the two CI jobs
`check` (`ubuntu-latest`, `bash talma_x2/check-step.sh`) and `platform-arm64`
(`ubuntu-24.04-arm`, `bash talma_o6/check-platform.sh`) with 15-minute
timeouts and no forbidden timing/conditional tokens. Its positive arm prints
`CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`;
a scratch mutation replacing the x2 gate line with the l1 gate line fails with
`CI POLICY FAIL`.

## Non-claims

`talma_x2` makes no language feature change, no definition rewrite, no loader
change, no performance claim, and no runtime benchmark row. The gate is
correctness-only with no quiet-machine timing assertion. No item 4, item 5,
item 6, phase-2 tool implementation, or phase-2 tool benchmark is included.
The `externData` pass-through scope, post-loader diagnostic limit, builtin/
core/prelude precedence exemptions, and carried findings remain unchanged.
No new `.talma` module is added under `talma_prereqs/lib/`. `STATE.md` is
merge-maintained and not edited.
