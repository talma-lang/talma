# talma_x3 freeze-readiness: front-end extraction and second modular seed

Built from `talma_x2/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, and x2 gates, the model corpus, old-root hashes, frozen records,
and fixed point stay green on the x86_64 host. This is the as-built record for
`talma_x3/PROPOSAL.md`, the `talma_x3` row of `talma_compiler/ARC-PROPOSAL.md`
§4.6, and the parent-seed ladder in `talma_compiler/ARC-AMENDMENT.md`. The
tier extracts six front-end modules verbatim from the x2 modular tree,
produces the front-end seed, adds positive, boundary, fire-on-fault, and
before-failing arms, and makes no performance claim. `STATE.md` is
merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `0230a790af71505d50c1c408575a7fccf4de8ca5` on `main`, clean
  tree; no `talma_x3/` existed.
- Parent tier `talma_x2`: root `talma_x2/src/compiler.talma`, 11037 lines,
  519166 bytes, sha256
  `a0948206a25dfad616ca5c42d70ea582dfcf75444f7ebcb0507d25eee54d932e`; five
  modules `cmp/base` 239/8603/`131b10c2...`, `cmp/bytes`
  987/51367/`b010418f...`, `cmp/types` 848/39275/`d43b95cb...`, `cmp/diag`
  74/2801/`478258e7...`, `cmp/names` 188/9118/`7751a770...`; seed
  `talma_x2/frozen.clif` 1225483 bytes, sha256
  `54bdc3d13d2b331d1128d48c690146ef574a5ce431fb1cfbab49c44d88a793ae`, 1133
  `^function %` declarations; gate `talma_x2/check-step.sh`, 18920 lines,
  1152116 bytes, sha256
  `01af6de9845f24c26e3bedd765b0a397ca4e8b507595d357b9023672305f1f73`.
- Single-file parent source: `talma_l1/src/compiler.talma`, 12282 lines, 632261
  bytes, sha256
  `4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`; parent
  gate `talma_l1/check-step.sh`, 18259 lines, 1104677 bytes, sha256
  `876b04497a40737f824ec13dc3eb3c48e7e3222af800ad61965d5bf496cc4aee`; seed
  `talma_l1/frozen.clif` 1120553 bytes, sha256
  `b5ee717ca4faef4ebc0cb1f616c709446e05f053aaf975413bfaacc07399c024`.
- Approved arc proposal: `talma_compiler/ARC-PROPOSAL.md`, sha256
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
- Gate artifacts: `talma_x3/check-step.sh`, mode 755, `bash -n` exit 0;
  `talma_x3/test/x3_check.py` and `talma_x3/test/ci_policy.py` executable.
- CI budget note: post-merge `check` runs measured 12m31s-13m23s against the
  15-minute timeout. The x3 gate keeps new arms bounded; measured local and CI
  durations are recorded below and in the tier report.

## Frozen file hashes

`talma_x3/X3_HASHES` has 22 rows (`X3_HASHES rows=22`) and pins
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
`talma_x3/PROPOSAL.md`, `talma_x3/FREEZE_READINESS.md`,
`talma_x3/check-step.sh`, `talma_x3/src/compiler.talma`, the eleven
`talma_x3/lib/cmp/*.talma` modules, `talma_x3/frozen.clif`,
`talma_x3/test/x3_check.py`, `talma_x3/test/ci_policy.py`,
`talma_x3/test/module_manifest.tsv`, and
`talma_x3/test/expected_module_forms.tsv`. `talma_x3/X3_HASHES` is
self-pinning-exempt: its own sha256 row is absent.
`talma_x3/FREEZE_READINESS.md` is pinned by `X3_HASHES` (`pinned by
`X3_HASHES``); its own hash row lives in `X3_HASHES` because a file cannot
contain its own sha256 row, and this table records exact rows for every other
pinned file. X3a checks the row count and X3f checks every `X3_HASHES` row
against the tree and requires the exact row in this table for every pinned file
except `FREEZE_READINESS.md`.

<!--X3_PIN_TABLE_START-->
| `talma_compiler/ARC-AMENDMENT.md` | `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16` |
| `talma_compiler/ARC-PROPOSAL.md` | `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` |
| `talma_x3/PROPOSAL.md` | `06320ea1d95657be23df089dda0612d53aa1acb512b935fdb03d8bf41707221f` |
| `talma_x3/check-step.sh` | `6f27490deddbab53f45b116a8b841e1d60faf6c77ae49009e0d3c197b36bf410` |
| `talma_x3/frozen.clif` | `560f8f9f7198386026c533723d471fad0c9fa8598c8613d00650af118f38b9da` |
| `talma_x3/lib/cmp/base.talma` | `0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f` |
| `talma_x3/lib/cmp/bytes.talma` | `0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610` |
| `talma_x3/lib/cmp/data.talma` | `a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2` |
| `talma_x3/lib/cmp/diag.talma` | `b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f` |
| `talma_x3/lib/cmp/elab.talma` | `fd3f1ea6daa117bea765365c17dbb26451aa701e6c49c58b2d9ec1fc8ae80bac` |
| `talma_x3/lib/cmp/lexer.talma` | `df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1` |
| `talma_x3/lib/cmp/mono.talma` | `3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072` |
| `talma_x3/lib/cmp/names.talma` | `7b0195a4ad328a34bee7cb628b0c220ac72639452cf79e3df62476ed20336dcd` |
| `talma_x3/lib/cmp/parser.talma` | `e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a` |
| `talma_x3/lib/cmp/prelude.talma` | `27debf7f9a037d5e902c6c036f1a9364ba286df8639f0cfb2be3e592cf947351` |
| `talma_x3/lib/cmp/types.talma` | `d42b76238a27d3cc19ff041320fc62724c76e1e278a78e6357683ff3bff3b369` |
| `talma_x3/src/compiler.talma` | `3360a5480c77f232f0b0c5a77d9728860ef12725b7f26bf401d616d88dc87118` |
| `talma_x3/test/ci_policy.py` | `906a674828ad2d6f61be381770eb590b6f4afe5ba126d7df715bde142e6a06d0` |
| `talma_x3/test/expected_module_forms.tsv` | `55b669347ff9d5628ac7e370dc99f07907cad8e6148f28a2a1b5d89b8693759d` |
| `talma_x3/test/module_manifest.tsv` | `f858f81e541f89f21628037988f446c70885205a3219fb7ea05ac1593ebdbe48` |
| `talma_x3/test/x3_check.py` | `9afe9c44d1f7754f12c3559aac3375eef65bd5bcf9106d7ec68a95750ca4d937` |
<!--X3_PIN_TABLE_END-->

## Partition and source evidence

`(measured)` `wc -l -c` and `sha256sum` on the twelve source files:

| file | lines | bytes | sha256 |
|---|---:|---:|---|
| `talma_x3/src/compiler.talma` | 7533 | 353326 | `3360a5480c77f232f0b0c5a77d9728860ef12725b7f26bf401d616d88dc87118` |
| `talma_x3/lib/cmp/base.talma` | 240 | 8604 | `0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f` |
| `talma_x3/lib/cmp/bytes.talma` | 988 | 51368 | `0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610` |
| `talma_x3/lib/cmp/types.talma` | 903 | 41985 | `d42b76238a27d3cc19ff041320fc62724c76e1e278a78e6357683ff3bff3b369` |
| `talma_x3/lib/cmp/diag.talma` | 75 | 2802 | `b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f` |
| `talma_x3/lib/cmp/names.talma` | 197 | 9350 | `7b0195a4ad328a34bee7cb628b0c220ac72639452cf79e3df62476ed20336dcd` |
| `talma_x3/lib/cmp/lexer.talma` | 310 | 10706 | `df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1` |
| `talma_x3/lib/cmp/parser.talma` | 145 | 7219 | `e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a` |
| `talma_x3/lib/cmp/data.talma` | 633 | 32356 | `a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2` |
| `talma_x3/lib/cmp/prelude.talma` | 413 | 16031 | `27debf7f9a037d5e902c6c036f1a9364ba286df8639f0cfb2be3e592cf947351` |
| `talma_x3/lib/cmp/mono.talma` | 952 | 47154 | `3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072` |
| `talma_x3/lib/cmp/elab.talma` | 1040 | 50465 | `fd3f1ea6daa117bea765365c17dbb26451aa701e6c49c58b2d9ec1fc8ae80bac` |

`(measured)` `python3 talma_x3/test/x3_check.py --root .` reports:

```
X3 CHECK OK: <repo>/talma_x3/test/module_manifest.tsv (11 cmp modules + root, ranks 0:2,1:2,2:2,3:4,4:1,root:5, 0 cycles, parent forms=1244 verbatim=1234 externs=10, module forms=58, exports exact, no std imports)
```

`(measured)` `(derived)` Form counts per file (inventory parent non-extern
forms): `cmp/base` 26, `cmp/bytes` 340, `cmp/types` 69, `cmp/diag` 7,
`cmp/names` 21, `cmp/lexer` 37, `cmp/parser` 11, `cmp/data` 35, `cmp/prelude`
42, `cmp/mono` 95, `cmp/elab` 63, root 488; sum 1234. Reassignments and
deviations are recorded in `PROPOSAL.md`; `mlDiagState` stays in `cmp/diag`,
`expectIdent` moves verbatim to `cmp/names`, `typeToEmitTag` moves verbatim to
`cmp/types`, and the five prelude injectors stay in root.

## Seed, symbols, and old-tier reproduction

- `(measured)` New seed: 1227801 bytes, sha256
  `560f8f9f7198386026c533723d471fad0c9fa8598c8613d00650af118f38b9da`; delta
  from x2 seed 1225483 bytes is `+2318` bytes.
- `(measured)` File-root chain `P -> clif_A -> A -> clif_B -> B -> clif_C`
  (P from `talma_x2/frozen.clif`, `-I talma_x3/lib`) gives `clif_A == clif_B`
  (gate (5) signal) and `clif_B == clif_C` (gate (8) hard fixed point);
  `B -I talma_x3/lib talma_x3/src/compiler.talma` equals
  `talma_x3/frozen.clif` (self-reproduction).
- `(measured)` Emitted declarations: 1133 `^function %` lines and 1134
  `function %` occurrences; one `%main(`; zero `^;@target ` lines; zero
  checked prelude/marker functions; 881 `^function %D$$` source-defn
  declarations (`cmp/base` 26, `cmp/bytes` 0, `cmp/types` 58, `cmp/diag` 6,
  `cmp/names` 21, `cmp/lexer` 37, `cmp/parser` 11, `cmp/data` 35,
  `cmp/prelude` 42, `cmp/mono` 95, `cmp/elab` 63, root 487). `D$$compiler$$main`
  is absent; `D$$cmp_2felab$$elaborate`, `D$$cmp_2flexer$$tokenize`,
  `D$$cmp_2fprelude$$lowerStringLits`, `D$$cmp_2fmono$$monoForms`,
  `D$$cmp_2fnames$$expectIdent`, `D$$cmp_2ftypes$$typeToEmitTag`,
  `T$$cmp_2ftypes$$FnSig`, `V$$cmp_2ftypes$$FnSig`,
  `function %v$$cmp_2ftypes$$FnSig(`, and
  `function %v$$cmp_2ftypes$$FnSigParams(` are present; the 882 source defn
  names in the inventory have no unmangled non-main declaration.
- `(measured)` 14/14 old-tier reproductions reproduce their seeds: the 12
  adjacent old single-file tiers (o5, o6, r1-r8, r10, x1) plus l1 (13/13
  single-file), and the x2 modular tree via
  `B -I talma_x2/lib talma_x2/src/compiler.talma == talma_x2/frozen.clif`.

## Exact inherited gate adaptations

Compared with `talma_x2/check-step.sh` (18920 lines, 1152116 bytes, sha256
`01af6de9845f24c26e3bedd765b0a397ca4e8b507595d357b9023672305f1f73`),
`talma_x3/check-step.sh` keeps all inherited assertions, old-root lists,
model-corpus call, fixtures, and fixed-point checks; gate (5) reports `same`
and gate (8) is the hard `clif_B == clif_C` fixed point. Changes:

1. Header/chain: `SRC="$ROOT/talma_x3/src/compiler.talma"`,
   `LIB="$ROOT/talma_x3/lib"`, `PARENT_FROZEN="$ROOT/talma_x2/frozen.clif"`,
   `X3T`, `X3SEED`, `X3CI`, and `X3SRC_*` for all eleven modules; frozen
   `X2T`/`X2SEED`/`X2SRC_*` stay pointed at `talma_x2/...`; guard loop includes
   all eleven modules; banner names `talma_x3` front-end extraction; step (1)
   builds P (x2) from `talma_x2/frozen.clif`; steps (2), (4), (7) compile the
   x3 root in file-root mode with `-I "$LIB"`; gate (5) message names the
   changed x2 emit path.
2. Current-seed comparisons: 49 literal inherited `cmp -s` lines use
   `$ROOT/talma_x3/frozen.clif` (31 clif_B lines in M1i-O4d plus 18
   current-source self-emits); L1a's `clif_B` comparison uses `$X3SEED`; the
   18 current-source self-emits compile with `-I "$ROOT/talma_x3/lib"`; the 4
   inherited fault-compiler compiles of current source (`F1C`, `FU10C`, `FW7C`,
   `M1FC`) use `-I "$ROOT/talma_x3/lib"`. The 12 adjacent old-tier self-emits
   stay byte-identical to their seeds; X3a adds the x2 tree reproduction.
3. Module forms: 19 current-tree scan sites plus the M1i injected-use fault
   call (20 call sites total) call `x3_module_forms_ok "$ROOT/talma_x3"`,
   which runs `x3_check.py --module-forms-only` over root plus 11 modules in
   manifest order against `expected_module_forms.tsv`; 56
   `top-level use/export` token lines are preserved. M1i mutates a scratch
   module copy; X3a adds injected-use, missing-export, missing-use, and
   extra-form negative arms.
4. Text scans: `$X3ALL` concatenates root plus 11 modules in manifest order for
   U10/W7 token scans, exact indented-line greps, and inherited sed-target
   presence loops; M3c current-source no-use check stays superseded by the
   module-form helper.
5. Sed fault arms: complete mapping table below; `s1faultcomp` and
   `m1_fault_comp` copy the full 12-file root/lib tree to scratch, reject
   match-empty mutations, build the fault compiler from parent P in file-root
   mode with `-I <scratch>/lib`, and require compile/assemble/link success
   before the existing assertion. Counts: 42 current-source sed arms (15 root
   including `m1_fault_comp`, 27 module; G1 targets `X3SRC_PRELUDE`, 14 other
   root arms target `SRC`, 27 target `X3SRC_BYTES`/`X3SRC_NAMES`), 23
   frozen-source sed lines unchanged (17 inherited historical + 6 L1d), 67
   fault-helper invocations (44 `s1faultcomp`, 23 `m1_fault_comp`), 49
   literal inherited seed `cmp -s` lines retargeted, 56 top-level use/export
   token lines, 19 current-tree module-form scan sites.
6. Inherited X2 block audit: X2a-A2e use frozen x2 paths (`X2SRC`, `X2LIB`,
   `X2T`, `X2SEED`, `X2SRC_*`); X2a's self-compile is the old-tier x2 tree
   reproduction with frozen x2 pins and symbol checks; X2b compiles the frozen
   x2 root with parent P; X2c/X2d/X2e keep frozen x2 validator, fault, and
   pre-split checks green. X2f retargets current docs/CI/seed/gate tokens to
   x3 while retaining frozen x2 pins and adds the stale-x2-gate arm. L1e
   keeps `$SCRATCH/PX1` from `talma_x1/frozen.clif`; X1/L1 stay with frozen
   artifacts.
7. Doc/CI retargets: O5d, O6a, R1e-R10e, X1f, L1f, X2f current gate/seed/size/
   sha tokens point at x3 while retained x1/l1/x2 records and pins remain;
   O6d `O6_FIXTURE_HASHES` gains the `talma_x2/test/ci_policy.py` row after
   the unchanged l1 row; CI carries `bash talma_x3/check-step.sh` and rejects
   stale l1/x1/x2 gate lines; 15 stale-gate sed arms (12 inherited R2f-R10e +
   L1f + X1f + X2f) mutate x3 to x2; ledger-rule scans point at
   `$ROOT/talma_x3/check-step.sh`; no non-comment `STATE.md` assertion and no
   timing assertion.
8. Appended X3a-X3f block before the final size line: file list and pins,
   fixed point and self-reproduction, symbol checks, module-form helper arms,
   parent file-root compile and behavior fixtures, validator manifest/tree
   mutation arms, compiler-module and module-boundary fire-on-fault arms,
   before-failing parent/pre-split arms, and docs/CI/pins/frozen-record/
   old-root/gate-fact/non-claim checks.

## Complete 42-arm current-source sed retarget table

The columns are x3 gate line, x2 gate line, gate label, target variable, and
target file. The `m1_fault_comp` helper takes `$expr` and mutates the root;
every direct arm targets the file holding its literal. G1's literal moved to
`cmp/prelude`; the other root arms stay in root; bytes and names arms keep
their module targets. U1's literal also appears in `cmp/prelude`; the arm
targets `cmp/bytes`, which holds the runtime `utf8Prelude` copy the fixture
exercises.

| x3 line | x2 line | label | var | target |
|---:|---:|---|---|---|
| 1377 | 1346 | G1 | `X3SRC_PRELUDE` | `talma_x3/lib/cmp/prelude.talma` |
| 1397 | 1366 | G2 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1420 | 1389 | G3 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1447 | 1416 | G4 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1477 | 1446 | G5 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1506 | 1475 | G7 | `SRC` | `talma_x3/src/compiler.talma` |
| 1527 | 1496 | G8 | `SRC` | `talma_x3/src/compiler.talma` |
| 1548 | 1517 | G9 | `SRC` | `talma_x3/src/compiler.talma` |
| 1580 | 1549 | G10 | `X3SRC_NAMES` | `talma_x3/lib/cmp/names.talma` |
| 1632 | 1601 | V1 | `SRC` | `talma_x3/src/compiler.talma` |
| 1651 | 1620 | V2 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1687 | 1656 | V3 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1707 | 1676 | V4 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1714 | 1683 | V4 | `SRC` | `talma_x3/src/compiler.talma` |
| 1734 | 1703 | V5 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1755 | 1724 | V6 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1789 | 1758 | V7 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1797 | 1766 | V7 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1805 | 1774 | V7 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1825 | 1794 | V8 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 1852 | 1821 | V9 | `X3SRC_NAMES` | `talma_x3/lib/cmp/names.talma` |
| 1867 | 1836 | V10 | `SRC` | `talma_x3/src/compiler.talma` |
| 1899 | 1868 | V11 | `SRC` | `talma_x3/src/compiler.talma` |
| 1925 | 1894 | V12 | `SRC` | `talma_x3/src/compiler.talma` |
| 1964 | 1933 | V13 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2031 | 2000 | U1 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2049 | 2018 | U2 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2083 | 2052 | U3 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2110 | 2079 | U5 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2124 | 2093 | U6 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2189 | 2158 | U9 | `SRC` | `talma_x3/src/compiler.talma` |
| 2263 | 2232 | U10 | `SRC` | `talma_x3/src/compiler.talma` |
| 2291 | 2260 | U11 | `SRC` | `talma_x3/src/compiler.talma` |
| 2325 | 2294 | U12 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2404 | 2373 | W1 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2418 | 2387 | W2 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2438 | 2407 | W3 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2510 | 2479 | W5 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2558 | 2527 | W6 | `SRC` | `talma_x3/src/compiler.talma` |
| 2636 | 2605 | W7 | `SRC` | `talma_x3/src/compiler.talma` |
| 2692 | 2661 | W8 | `X3SRC_BYTES` | `talma_x3/lib/cmp/bytes.talma` |
| 2860 | 2829 | m1_fault_comp | `SRC` | `talma_x3/src/compiler.talma` |

## Loader/test arm tables

| arm | mechanism | required failure | observed |
|---|---|---|---|
| X3a module-forms positive | `x3_check.py --module-forms-only` on current tree | exit 0 | `X3 CHECK OK: module forms (12 files, 58 use/export forms exact)` |
| X3a injected use | scratch base copy gets `(use "x")` | helper fails | `X3 CHECK FAIL` |
| X3a missing export | scratch diag copy removes `(export ...)` | helper fails | `X3 CHECK FAIL` |
| X3a missing use | scratch types copy removes `(use "cmp/base")` | helper fails | `X3 CHECK FAIL` |
| X3a extra form | scratch names copy appends `(export extraName)` | helper fails | `X3 CHECK FAIL` |
| X3b parent bootstrap | P (x2 seed) compiles x3 root with `-I talma_x3/lib`; assemble/link; fixtures through stdin/file-root run `ok` | exit 0, `%main`, expected output | observed |
| X3b x3 loader positives | B compiles l1 modsame single/tree/reexport and x1 modsupport with `-I` roots | link and run exit 0, `ok` for modsame | observed |
| X3b stdin identity | P and B compile `talma_m1/test/stdin_repr.talma` through stdin | emitted CLIF byte-identical | `cmp -s` exit 0 |
| X3b stdin use | B compiles stdin `(use ...)` fixture | nonzero; `use requires a file root` | observed |
| X3c validator positive | `x3_check.py --root .` | `X3 CHECK OK` | observed |
| X3c manifest faults | 12 manifest mutations (removed row, duplicate row, reverse/equal rank, missing/extra dep, wrong tier, invalid id, export mismatch, root exports main, cycle, wrong root path) | `X3 CHECK FAIL` each | observed |
| X3c tree faults | 8 tree mutations (missing/duplicated form, changed-byte definition, added definition, unauthorized form, `std/map`, `std/pre/hash`, missing main) | `X3 CHECK FAIL` each | observed |
| X3d compiler-logic fault | scratch `cmp/elab` `elabIf` swaps then/else; fault compiler built from P (x2 seed) file-root with scratch lib | fault compiler compile/assemble/link ok; fixture build/link ok; fixture run exit 1 (unfaulted x3 produces `ok`, exit 0) | observed |
| X3d module boundary: no export | scratch base removes `bufNew` export | parent seed fails `private or unimported name: bufNew` | observed |
| X3d module boundary: cycle | scratch base adds `(use "cmp/names")` | parent seed fails `import cycle: cmp/base` | observed |
| X3d unauthorized use | scratch data adds `(use "cmp/elab")` | module-form helper fails | `X3 CHECK FAIL` |
| X3d duplicate local name | scratch base appends duplicate `bufNew` | parent seed fails `duplicate local name: bufNew` | observed |
| X3e parent absence | x2 lacks talma_x3 path, six new modules, x3_check, manifest, expected forms, X3_HASHES, X3 block | presence check fails on parent-like set | `X3 PRESENCE FAIL` |
| X3e parent validator | `x3_check.py --root <parent-like>` | missing manifest diagnostic | `X3 CHECK FAIL: missing manifest` |
| X3e pre-split boundary | scratch tree with x2 single-file/module set and no six new module files | validator and module-form helper fail | `X3 CHECK FAIL` |
| X3f docs/CI/pins | docs tokens, positive x3 CI policy, stale-x2 fault, 33 old-root hashes, 11 frozen records, closure/pre-root/gate facts, pin table, non-claims | all checks pass | observed |

## Carried notes and tracked findings

- `(measured)` U1's literal `(icmpLe b1 143)` occurs in `cmp/prelude` `utf8SecondOk4`
  and inside the `utf8Prelude` bytes string in `cmp/bytes`. The U1 fire arm
  targets `cmp/bytes`, which holds the runtime copy the fixture exercises; the
  prelude helper remains unchanged.
- `(measured)` The frozen `talma_x2/check-step.sh` contains the future-tier
  token `'talma_x3'` in X1d's token list and X2c's `wrong_tier` mutation, so
  X3e checks for the path `talma_x3/` and the `X3a` block reference, both absent.
- `(measured)` `talma_x3/test/x3_check.py` and `ci_policy.py` are
  correctness-only; no wall-clock timing assertion is present in
  `talma_x3/check-step.sh`.
- Approved `talma_compiler/ARC-PROPOSAL.md` stays read-only; the ladder
  amendment in `talma_compiler/ARC-AMENDMENT.md` and the tier table set the x3
  parent seed to `talma_x2/frozen.clif`. `talma_x4` through `talma_x7` are not
  created.
- Carried open findings from `talma_prereqs/ARC-CLOSURE.md` and earlier tier
  records are not deleted or changed; `talma_r9` remains skipped; no new
  `.talma` is added under `talma_prereqs/lib/`.
- No performance claim is made; the tier adds no runtime benchmark row and
  the gate carries no quiet-machine timing assertion.
- `(measured)` Local gate duration on the x86_64 host under
  `/usr/bin/time -p bash talma_x3/check-step.sh`: `real 227.71`, `user 290.02`,
  `sys 19.17` seconds, exit 0. The gate is correctness-only; this is not a
  performance claim. CI run `50672146779` on commit `0e6382b`: `check`
  success 9m45s (19:52:29-20:02:14 UTC) and `platform-arm64` success 1m49s
  (19:52:27-19:54:16 UTC), both inside the 15-minute timeout.

## Gate and CI evidence

- `(measured)` `python3 talma_x3/test/x3_check.py --root .`: `X3 CHECK OK`
  (1 positive arm; 20 mutation arms require `X3 CHECK FAIL`).
- `(measured)` `python3 talma_x2/test/x2_check.py --root .`: `X2 CHECK OK`.
- `(measured)` `python3 talma_x3/test/ci_policy.py .github/workflows/ci.yml`:
  `CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`;
  stale x2 gate line -> `CI POLICY FAIL`.
- `(measured)` `python3 talma_r10/test/closure_check.py --root . --record
  talma_prereqs/ARC-CLOSURE.md`: `CLOSURE CHECK OK: ... (113558 bytes; 35
  registry rows, 29 base rows, 7 policy rules, 10 ownership rules, 9 decisions,
  51 findings, 33 old-root hashes, 11 frozen records)`.
- `(measured)` `python3 talma_r5/test/pre_root_check.py --root .`:
  `PRE ROOT CHECK OK`.
- `(measured)` `bash -n talma_x3/check-step.sh`: exit 0.
- `(measured)` `bash assembler/check-step.sh`: `assembler checks passed`;
  `bash talma_o6/check-platform.sh`: `check-platform: all checks passed
  host=linux-glibc-x86_64`.
- `(measured)` CI two jobs: `check` on `ubuntu-latest` runs Rust 1.99.1,
  assembler build/check, and `bash talma_x3/check-step.sh`;
  `platform-arm64` on `ubuntu-24.04-arm` runs Rust 1.99.1, assembler
  build/check, and `bash talma_o6/check-platform.sh`; both have 15-minute
  timeouts, correctness only, and no quiet-machine timing assertion.
- `(measured)` `bash talma_x3/check-step.sh`: exit 0, final line
  `all checks passed (.clif size: 1227801 bytes)`; `/usr/bin/time -p` local
  `real 227.71`, `user 290.02`, `sys 19.17`. The gate is correctness-only.
  No performance claim and no phase-2 tool benchmark; `STATE.md` is not
  edited. CI run `50672146779` (commit `0e6382b`): `check` success
  2026-12-20T19:52:29Z-2026-12-20T20:02:14Z (9m45s); `platform-arm64`
  success 2026-12-20T19:52:27Z-2026-12-20T19:54:16Z (1m49s).
