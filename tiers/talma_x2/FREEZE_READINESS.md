# talma_x2 freeze-readiness: leaf extraction and first modular seed

Built from `talma_l1/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, and l1 gates, the model corpus, old-root hashes, frozen records,
and fixed point stay green on the x86_64 host. This is the as-built record for
`talma_x2/PROPOSAL.md`, the `talma_x2` row of `talma_compiler/ARC-PROPOSAL.md`
§4.6, and the parent-seed change recorded in
`talma_compiler/ARC-AMENDMENT.md`. The tier extracts five leaf modules verbatim,
produces the first modular seed, adds positive, boundary, fire-on-fault, and
before-failing arms, and makes no performance claim. `STATE.md` is
merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `ea1f9b2c1331912f2ab82aa5d00f805a45115fab` on `main`, clean
  tree; no `talma_x2/` existed.
- Parent source: `talma_l1/src/compiler.talma`, 12282 lines, 632261 bytes,
  sha256 `4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`.
- Parent seed: `talma_l1/frozen.clif`, 1120553 bytes, sha256
  `b5ee717ca4faef4ebc0cb1f616c709446e05f053aaf975413bfaacc07399c024`, 1133
  `^function %` declarations.
- Parent gate: `talma_l1/check-step.sh`, 18259 lines, 1104677 bytes, sha256
  `876b04497a40737f824ec13dc3eb3c48e7e3222af800ad61965d5bf496cc4aee`.
- Approved arc proposal: `talma_compiler/ARC-PROPOSAL.md`, 351 lines, sha256
  `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`;
  read-only. Ladder amendment: `talma_compiler/ARC-AMENDMENT.md`, sha256
  `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16`.
- Old-root manifest: `talma_r1/test/old_roots_manifest.tsv`, 33 entries;
  frozen prerequisite records: 11 hashes; model corpus:
  `bash talma_strings/model/run.sh` exits 0 with 6 `PASS` lines and 3
  rule-dropped faults. Pinned prerequisite root: five prototype modules plus
  `README.md` under `talma_prereqs/lib/std/pre/`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `Python 3.14.11`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`. Compile
  commands use `ulimit -c 0; ulimit -v 4000000; timeout 60`.
- Gate artifacts: `talma_x2/check-step.sh`, 18920 lines, 1152116 bytes, mode
  755, `bash -n` exit 0, sha256
  `01af6de9845f24c26e3bedd765b0a397ca4e8b507595d357b9023672305f1f73`;
  `talma_x2/test/x2_check.py` and `talma_x2/test/ci_policy.py` executable.

## Frozen file hashes

`talma_x2/X2_HASHES` has 16 rows (`X2_HASHES rows=16`) and pins
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
`talma_x2/PROPOSAL.md`, `talma_x2/FREEZE_READINESS.md`,
`talma_x2/check-step.sh`, `talma_x2/src/compiler.talma`, the five
`talma_x2/lib/cmp/*.talma` modules, `talma_x2/frozen.clif`,
`talma_x2/test/x2_check.py`, `talma_x2/test/ci_policy.py`,
`talma_x2/test/module_manifest.tsv`, and
`talma_x2/test/expected_module_forms.tsv`. `talma_x2/X2_HASHES` is
self-pinning-exempt: its own sha256 row is absent.
`talma_x2/FREEZE_READINESS.md` is pinned by `X2_HASHES` (`pinned by
\`X2_HASHES\``); its own hash row lives in `X2_HASHES` because a file cannot
contain its own sha256 row, and this table records exact rows for every other
pinned file. X2a checks the row count and X2f checks every `X2_HASHES` row
against the tree and requires the exact row in this table for every pinned
file except `FREEZE_READINESS.md`.

| file | sha256 |
|---|---|
| `talma_compiler/ARC-AMENDMENT.md` | `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16` |
| `talma_compiler/ARC-PROPOSAL.md` | `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` |
| `talma_x2/PROPOSAL.md` | `a309a8f66e5839b0f478787694b3c842fd034f76bb4c905842e2c9db6a3af264` |
| `talma_x2/check-step.sh` | `01af6de9845f24c26e3bedd765b0a397ca4e8b507595d357b9023672305f1f73` |
| `talma_x2/frozen.clif` | `54bdc3d13d2b331d1128d48c690146ef574a5ce431fb1cfbab49c44d88a793ae` |
| `talma_x2/src/compiler.talma` | `a0948206a25dfad616ca5c42d70ea582dfcf75444f7ebcb0507d25eee54d932e` |
| `talma_x2/lib/cmp/base.talma` | `131b10c20d784b6c4af3c7c4a8fda0f2d8ee37da9426188b352e7804ced53d0a` |
| `talma_x2/lib/cmp/bytes.talma` | `b010418f35d897732340fa5840fcd01b8250a4338b8ce7e734001cccbaf03ca7` |
| `talma_x2/lib/cmp/types.talma` | `d43b95cb9ada3cd0bd0cb131d135cd2928cdcaf769643099e775ab9d873df38d` |
| `talma_x2/lib/cmp/diag.talma` | `478258e7102769ea4dcbfa9c84430cd89bfccf70c789d8ef5652606f685995eb` |
| `talma_x2/lib/cmp/names.talma` | `7751a770eb5937cd2dfc37b447070ddf7c9894b058795fe23f9f36fa3057c66a` |
| `talma_x2/test/x2_check.py` | `c9d12bc675ef43de05f12bfd380fd2de0a3fb25a4a98865acdc1c28a15d8cc7c` |
| `talma_x2/test/ci_policy.py` | `0cbe0d34dd73618432281a3f30de4d3f5ef361d2d83877a20eedad57ee91780b` |
| `talma_x2/test/module_manifest.tsv` | `ec133fe786d1be5286693bf363804bac74a51a4cfe83c8adf24f9a409a235a3f` |
| `talma_x2/test/expected_module_forms.tsv` | `105bab8f4ac1396ac37f87172f94f131f08c1f0c903b406b2ec89d131dabe886` |

## Partition and source evidence

`(measured)` `wc -l -c` and `sha256sum` on the six source files:

| file | lines | bytes | sha256 |
|---|---:|---:|---|
| `talma_x2/src/compiler.talma` | 11037 | 519166 | `a0948206a25dfad616ca5c42d70ea582dfcf75444f7ebcb0507d25eee54d932e` |
| `talma_x2/lib/cmp/base.talma` | 239 | 8603 | `131b10c20d784b6c4af3c7c4a8fda0f2d8ee37da9426188b352e7804ced53d0a` |
| `talma_x2/lib/cmp/bytes.talma` | 987 | 51367 | `b010418f35d897732340fa5840fcd01b8250a4338b8ce7e734001cccbaf03ca7` |
| `talma_x2/lib/cmp/types.talma` | 848 | 39275 | `d43b95cb9ada3cd0bd0cb131d135cd2928cdcaf769643099e775ab9d873df38d` |
| `talma_x2/lib/cmp/diag.talma` | 74 | 2801 | `478258e7102769ea4dcbfa9c84430cd89bfccf70c789d8ef5652606f685995eb` |
| `talma_x2/lib/cmp/names.talma` | 188 | 9118 | `7751a770eb5937cd2dfc37b447070ddf7c9894b058795fe23f9f36fa3057c66a` |

`(measured)` `python3 talma_x2/test/x2_check.py --root .` reports:

```
X2 CHECK OK: <repo>/talma_x2/test/module_manifest.tsv (5 cmp modules + root, ranks 0:2,1:2,2:1,root:3, 0 cycles, parent forms=1244 verbatim=1234 externs=10, module forms=16, exports exact, no std imports)
```

`(measured)` Two verbatim reassignments keep the planned ranks: `mlDiagState`
moves from the static bytes range to `cmp/diag` (mutable diagnostic state), and
`expectIdent` moves from the `cmp/types` range to root because it calls
`lexDie` in `cmp/diag`; the forms and their bytes are unchanged.

## Seed, symbols, and old-tier reproduction

- `(measured)` New seed: 1225483 bytes, sha256
  `54bdc3d13d2b331d1128d48c690146ef574a5ce431fb1cfbab49c44d88a793ae`; delta
  from l1 seed 1120553 bytes is `+104930` bytes, above the required 11336-byte
  lower bound (872 non-main source defns times 13 bytes).
- `(measured)` File-root chain `P -> clif_A -> A -> clif_B -> B -> clif_C`
  gives `clif_A == clif_B` (gate (5) signal) and `clif_B == clif_C` (gate (8)
  hard fixed point); `B -I talma_x2/lib talma_x2/src/compiler.talma` equals
  `talma_x2/frozen.clif` (self-reproduction).
- `(measured)` Emitted declarations: 1133 `^function %` lines and 1134
  `function %` occurrences; one `%main(`; zero `^;@target ` lines; zero
  checked prelude/marker functions; 881 `^function %D$$` source-defn
  declarations (`cmp/base` 26, `cmp/types` 57, `cmp/diag` 6, `cmp/names` 20,
  root 772). `D$$compiler$$main` is absent; `D$$compiler$$elaborate`,
  `D$$cmp_2fbase$$bufNew`, `D$$cmp_2ftypes$$tEq`, `D$$cmp_2fdiag$$mlDiagSet`,
  `D$$cmp_2fnames$$isBuiltin`, `T$$cmp_2ftypes$$FnSig`,
  `V$$cmp_2ftypes$$FnSig`, `function %v$$cmp_2ftypes$$FnSig(`, and
  `function %v$$cmp_2ftypes$$FnSigParams(` are present; the 882 source defn
  names from the inventory have no unmangled non-main declaration.
- `(measured)` 13/13 old single-file self-emits reproduce their old seeds:
  the 12 inherited O5/O6/R1-R8/R10/X1 source self-emits plus L1a's l1 source
  self-emit.

## Exact inherited gate adaptations

Compared with `talma_l1/check-step.sh` (18259 lines, 1104677 bytes, sha256
`876b04497a40737f824ec13dc3eb3c48e7e3222af800ad61965d5bf496cc4aee`),
`talma_x2/check-step.sh` is 18920 lines, 1152116 bytes, sha256
`01af6de9845f24c26e3bedd765b0a397ca4e8b507595d357b9023672305f1f73`. All
inherited assertions, old-root lists, model-corpus call, fixtures, and
fixed-point checks remain; gate (5) reports `same` and gate (8) is the hard
`clif_B == clif_C` fixed point. Changes:

1. Header/chain: `SRC="$ROOT/talma_x2/src/compiler.talma"`,
   `LIB="$ROOT/talma_x2/lib"`, `PARENT_FROZEN="$ROOT/talma_l1/frozen.clif"`,
   `X2T`, `X2SEED`, and `X2SRC_BASE/BYTES/TYPES/DIAG/NAMES`; banner names
   `talma_x2` leaf extraction; step (1) builds P from
   `talma_l1/frozen.clif`; steps (2), (4), (7) compile the modular root in
   file-root mode with `-I "$LIB"`; gate (5) else message names the changed l1
   emit path.
2. Current-seed comparisons: 49 literal `cmp -s` lines retargeted to
   `$ROOT/talma_x2/frozen.clif` (19 inherited clif_B, 18 current-source
   self-emits, 12 old-tier clif_B); L1a `clif_B` comparison uses `$X2SEED`;
   L1a `l1_self.clif == $L1SEED` self-reproduction stays. The 18 current-source
   self-emits compile with `-I "$ROOT/talma_x2/lib" "$SRC"`. The 4 inherited
   fault-compiler compiles of current source (`F1C`, `FU10C`, `FW7C`, `M1FC`)
   use file-root mode with `-I "$ROOT/talma_x2/lib"`.
3. Module-form helper: 19 scan sites call `x2_module_forms_ok
   "$ROOT/talma_x2"`; 56 `top-level use/export` token lines preserved; M1i
   injected `(use "x")` arm mutates a scratch module copy; X2a adds missing
   export, missing use, and extra form negative arms.
4. Text scans: `$X2ALL` concatenates root plus five modules in manifest order
   for U10/W7 scans, exact indented-line greps, and inherited sed-target
   presence loops; M3c current-source no-use loop is superseded by the
   module-form helper at the same block. Early arms 19d, 20c, 21d, and the leak
   backstops copy the tree to scratch and compile the mutated scratch root in
   file-root mode with B.
5. Sed fault arms: complete mapping table below; `s1faultcomp` and
   `m1_fault_comp` copy the full root/lib tree, reject match-empty mutations,
   build the fault compiler from P in file-root mode with `-I <scratch>/lib`,
   and require compile/assemble/link success before the assertion. Counts:
   42 current-source sed arms (15 root + 27 module), 23 frozen-source sed
   lines unchanged, 67 fault-helper invocations (44 `s1faultcomp`, 23
   `m1_fault_comp`), 49 literal seed `cmp -s` lines, 14 doc/CI seed grep lines,
   56 top-level use/export token lines, 19 module-form helper sites.
6. L1 block audit: L1e builds `$SCRATCH/PX1` from `talma_x1/frozen.clif` for
   the Box/FnSig duplicate-name rejections; L1a/L1b/L1c/L1d stay with B and
   parent P. L1f CI checks use `talma_x2/test/ci_policy.py`, expect
   `bash talma_x2/check-step.sh`, and mutate to `bash talma_l1/check-step.sh`
   for the stale-l1-gate fault. X1f and inherited O5d-O6a/R1a-R10e doc checks
   retarget current gate/seed/size/sha tokens to x2; retained x1/l1 records
   and hashes stay.
7. O6d fixture hash table gains the `talma_x2/test/ci_policy.py` row after the
   unchanged l1 row; 12 inherited stale-gate sed arms and L1f/X1f stale arms
   mutate x2 to l1.
8. Appended X2a-X2f block before the final size line: see
   `talma_x2/PROPOSAL.md` and the arm tables below.

## Complete 42-arm current-source sed retarget table

The columns are current gate line, parent gate line, gate label, target
variable, and target file. The `m1_fault_comp` helper takes `$expr` and
mutates the root; every direct arm targets the file holding its literal. U1's
literal appears in both root `utf8SecondOk4` and the bytes `utf8Prelude`
string; the arm targets the bytes prelude, which is the runtime copy the
fixture exercises.

| x2 line | l1 line | label | var | target |
|---:|---:|---|---|---|
| 1346 | 1305 | G1 | `SRC` | `talma_x2/src/compiler.talma` |
| 1366 | 1325 | G2 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1389 | 1348 | G3 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1416 | 1375 | G4 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1446 | 1405 | G5 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1475 | 1434 | G7 | `SRC` | `talma_x2/src/compiler.talma` |
| 1496 | 1455 | G8 | `SRC` | `talma_x2/src/compiler.talma` |
| 1517 | 1476 | G9 | `SRC` | `talma_x2/src/compiler.talma` |
| 1549 | 1508 | G10 | `X2SRC_NAMES` | `talma_x2/lib/cmp/names.talma` |
| 1601 | 1560 | V1 | `SRC` | `talma_x2/src/compiler.talma` |
| 1620 | 1579 | V2 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1656 | 1615 | V3 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1676 | 1635 | V4 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1683 | 1642 | V4 | `SRC` | `talma_x2/src/compiler.talma` |
| 1703 | 1662 | V5 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1724 | 1683 | V6 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1758 | 1717 | V7 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1766 | 1725 | V7 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1774 | 1733 | V7 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1794 | 1753 | V8 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 1821 | 1780 | V9 | `X2SRC_NAMES` | `talma_x2/lib/cmp/names.talma` |
| 1836 | 1795 | V10 | `SRC` | `talma_x2/src/compiler.talma` |
| 1868 | 1827 | V11 | `SRC` | `talma_x2/src/compiler.talma` |
| 1894 | 1853 | V12 | `SRC` | `talma_x2/src/compiler.talma` |
| 1933 | 1892 | V13 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2000 | 1959 | U1 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2018 | 1977 | U2 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2052 | 2011 | U3 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2079 | 2038 | U5 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2093 | 2052 | U6 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2158 | 2117 | U9 | `SRC` | `talma_x2/src/compiler.talma` |
| 2232 | 2191 | U10 | `SRC` | `talma_x2/src/compiler.talma` |
| 2260 | 2219 | U11 | `SRC` | `talma_x2/src/compiler.talma` |
| 2294 | 2253 | U12 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2373 | 2332 | W1 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2387 | 2346 | W2 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2407 | 2366 | W3 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2479 | 2438 | W5 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2527 | 2486 | W6 | `SRC` | `talma_x2/src/compiler.talma` |
| 2605 | 2564 | W7 | `SRC` | `talma_x2/src/compiler.talma` |
| 2661 | 2620 | W8 | `X2SRC_BYTES` | `talma_x2/lib/cmp/bytes.talma` |
| 2829 | 2788 | m1_fault_comp | `SRC` | `talma_x2/src/compiler.talma` |

## Loader/test arm tables

| arm | mechanism | required failure | observed |
|---|---|---|---|
| X2a module-forms positive | `x2_check.py --module-forms-only` on current tree | exit 0 | `X2 CHECK OK: module forms (6 files, 16 use/export forms exact)` |
| X2a injected use | scratch base copy gets `(use "x")` | helper fails | `X2 CHECK FAIL` |
| X2a missing export | scratch diag copy removes `(export ...)` | helper fails | `X2 CHECK FAIL` |
| X2a missing use | scratch types copy removes `(use "cmp/base")` | helper fails | `X2 CHECK FAIL` |
| X2a extra form | scratch names copy appends `(export extraName)` | helper fails | `X2 CHECK FAIL` |
| X2b parent bootstrap | P compiles modular root with `-I talma_x2/lib`; assemble/link; fixtures through stdin/file-root run `ok` | exit 0, `%main`, expected output | observed |
| X2b x2 loader positives | B compiles l1 modsame single/tree/reexport and x1 modsupport with `-I` roots | link and run exit 0, `ok` for modsame | observed |
| X2b stdin identity | P and B compile `talma_m1/test/stdin_repr.talma` through stdin | emitted CLIF byte-identical | `cmp -s` exit 0 |
| X2b stdin use | B compiles stdin `(use ...)` fixture | nonzero; `use requires a file root` | observed |
| X2c validator positive | `x2_check.py --root .` | `X2 CHECK OK` | observed |
| X2c manifest faults | 12 manifest mutations (removed row, duplicate row, reverse/equal rank, missing/extra dep, wrong tier, invalid id, export mismatch, root exports main, cycle, wrong root path) | `X2 CHECK FAIL` each | observed |
| X2c tree faults | 8 tree mutations (missing form, duplicated form, changed-byte definition, added definition, unauthorized form, `std/map`, `std/pre/hash`, missing main) | `X2 CHECK FAIL` each | observed |
| X2d compiler-logic fault | scratch `cmp/types` `emitFieldBase` returns 1; fault compiler built from P file-root with scratch lib | fault compiler compile/assemble/link ok; fixture build/link ok; fixture run exit nonzero or wrong output | observed (fixture run exit 1; unfaulted x2 produces `ok`, exit 0) |
| X2d module boundary: no export | scratch base removes `bufNew` export | parent seed fails `private or unimported name: bufNew` | observed |
| X2d module boundary: cycle | scratch base adds `(use "cmp/names")` | parent seed fails `import cycle: cmp/base` | observed |
| X2d unauthorized use | scratch types adds `(use "cmp/diag")` | module-form helper fails | `X2 CHECK FAIL` |
| X2d duplicate local name | scratch base appends duplicate `bufNew` | parent seed fails `duplicate local name: bufNew` | observed |
| X2e parent absence | l1 lacks talma_x2 path, lib/cmp, x2_check, manifest, X2_HASHES, X2 block | presence check fails on parent-like set | `X2 PRESENCE FAIL` |
| X2e parent validator | `x2_check.py --root <parent-like>` | missing manifest diagnostic | `X2 CHECK FAIL: missing manifest` |
| X2e pre-split boundary | scratch tree with l1 single-file source and no module files | validator and module-form helper fail | `X2 CHECK FAIL` |
| X2f docs/CI/pins | docs tokens, positive x2 CI policy, stale-l1 fault, 33 old-root hashes, 11 frozen records, closure/pre-root/gate facts, pin table, non-claims | all checks pass | observed |

## Carried notes and tracked findings

- `(measured)` U1's literal `(icmpLe b1 143)` occurs in root `utf8SecondOk4`
  and inside the `utf8Prelude` bytes string. The U1 fire arm targets the bytes
  prelude because the runtime fixture uses the injected prelude; the root
  helper remains unchanged. This is recorded so a later tier that moves the
  prelude literal again keeps the arm live.
- `(measured)` The baseline `talma_l1/check-step.sh` contains the future-tier
  token `'talma_x2'` in its X1d token list (line 17650), so X2e's l1-gate
  absence check tests for the path `talma_x2/` and the `X2a` block reference,
  both absent. The bare token is retained by the frozen l1 gate.
- `(measured)` `talma_x2/test/x2_check.py` and `ci_policy.py` are
  correctness-only; no wall-clock timing assertion is present in
  `talma_x2/check-step.sh`.
- Approved `talma_compiler/ARC-PROPOSAL.md` stays read-only; the ladder
  amendment in `talma_compiler/ARC-AMENDMENT.md` sets the parent seed to
  `talma_l1/frozen.clif`. `talma_x3` through `talma_x7` are not created.
- Carried open findings from `talma_prereqs/ARC-CLOSURE.md` and earlier tier
  records are not deleted or changed; `talma_r9` remains skipped; no new
  `.talma` is added under `talma_prereqs/lib/`.
- No performance claim is made; the tier adds no runtime benchmark row and
  the gate carries no quiet-machine timing assertion.

## Gate and CI evidence

- `(measured)` `python3 talma_x2/test/x2_check.py --root .`: `X2 CHECK OK`
  (1 positive arm; 20 mutation arms require `X2 CHECK FAIL`).
- `(measured)` `python3 talma_x2/test/ci_policy.py .github/workflows/ci.yml`:
  `CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`;
  stale l1 gate line -> `CI POLICY FAIL`.
- `(measured)` `python3 talma_r10/test/closure_check.py --root . --record
  talma_prereqs/ARC-CLOSURE.md`: `CLOSURE CHECK OK: ... (113558 bytes; 35
  registry rows, 29 base rows, 7 policy rules, 10 ownership rules, 9 decisions,
  51 findings, 33 old-root hashes, 11 frozen records)`.
- `(measured)` `python3 talma_r5/test/pre_root_check.py --root .`:
  `PRE ROOT CHECK OK`.
- `(measured)` `bash -n talma_x2/check-step.sh`: exit 0.
- `(measured)` `bash assembler/check-step.sh`: `assembler checks passed`;
  `bash talma_o6/check-platform.sh`: `check-platform: all checks passed
  host=linux-glibc-x86_64`.
- `(measured)` CI two jobs: `check` on `ubuntu-latest` runs Rust 1.99.1,
  assembler build/check, and `bash talma_x2/check-step.sh`;
  `platform-arm64` on `ubuntu-24.04-arm` runs Rust 1.99.1, assembler
  build/check, and `bash talma_o6/check-platform.sh`; both have 15-minute
  timeouts, correctness only, and no quiet-machine timing assertion.
- `(measured)` `bash talma_x2/check-step.sh`: exit 0, final line
  `all checks passed (.clif size: 1225483 bytes)`; gate duration recorded in
  the tier report. The gate is correctness-only. No performance claim and no
  phase-2 tool benchmark; `STATE.md` is not edited.
