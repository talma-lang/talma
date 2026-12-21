# talma_x4 freeze-readiness: middle/back-end extraction and third modular seed

Built from `talma_x3/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, x2, and x3 gates, the model corpus, old-root hashes, frozen
records, and fixed point stay green on the x86_64 host. This is the as-built
record for `talma_x4/PROPOSAL.md`, the `talma_x4` row of
`talma_compiler/ARC-PROPOSAL.md` §4.6, and the parent-seed ladder in
`talma_compiler/ARC-AMENDMENT.md`. The tier extracts six middle/back-end
modules verbatim from the x3 modular tree, produces the third modular seed,
adds positive, boundary, fire-on-fault, and before-failing arms, and makes no
performance claim. `STATE.md` is merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `0e764c008b341e38b33ff1f34762fe31645be327` on `main`, clean
  tree; no `talma_x4/` existed.
- Parent tier `talma_x3`: root `talma_x3/src/compiler.talma`, 7533 lines,
  353326 bytes, sha256
  `3360a5480c77f232f0b0c5a77d9728860ef12725b7f26bf401d616d88dc87118`; eleven
  modules under `talma_x3/lib/cmp/`; seed `talma_x3/frozen.clif` 1227801 bytes,
  sha256
  `560f8f9f7198386026c533723d471fad0c9fa8598c8613d00650af118f38b9da`, 1133
  `^function %` declarations; gate `talma_x3/check-step.sh`, 19598 lines,
  1202478 bytes, sha256
  `6f27490deddbab53f45b116a8b841e1d60faf6c77ae49009e0d3c197b36bf410`.
- Single-file parent source: `talma_l1/src/compiler.talma`, 12282 lines, 632261
  bytes, sha256
  `4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`.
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
- Gate artifacts: `talma_x4/check-step.sh`, mode 755, `bash -n` exit 0;
  `talma_x4/test/x4_check.py` and `talma_x4/test/ci_policy.py` executable.
- CI budget note: x3 post-merge `check` runs measured 11m34s-12m29s on the
  verified commits against the 15-minute timeout. The x4 gate applies the
  bounded reuse/caching plan below and records local and CI durations.

## Frozen file hashes

`talma_x4/X4_HASHES` has 28 rows (`X4_HASHES rows=28`) and pins
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
`talma_x4/PROPOSAL.md`, `talma_x4/FREEZE_READINESS.md`,
`talma_x4/check-step.sh`, `talma_x4/src/compiler.talma`, the seventeen
`talma_x4/lib/cmp/*.talma` modules, `talma_x4/frozen.clif`,
`talma_x4/test/x4_check.py`, `talma_x4/test/ci_policy.py`,
`talma_x4/test/module_manifest.tsv`, and
`talma_x4/test/expected_module_forms.tsv`. `talma_x4/X4_HASHES` is
self-pinning-exempt: its own sha256 row is absent.
`talma_x4/FREEZE_READINESS.md` is pinned by `X4_HASHES` (`pinned by
\`X4_HASHES\``); its own hash row lives in `X4_HASHES` because a file cannot
contain its own sha256 row, and this table records exact rows for every other
pinned file. X4a checks the row count and X4f checks every `X4_HASHES` row
against the tree and requires the exact row in this table for every pinned file
except `FREEZE_READINESS.md`.

<!--X4_PIN_TABLE_START-->
| `talma_compiler/ARC-AMENDMENT.md` | `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16` |
| `talma_compiler/ARC-PROPOSAL.md` | `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` |
| `talma_x4/PROPOSAL.md` | `d875d63858f17fae7a6d3ab02eb077cf7b0c783f29f1d55ec8e93ae7c970e380` |
| `talma_x4/check-step.sh` | `f54184796ad2dcb256c969b0f966d5324c6867b470a033e031dd02003e738cd8` |
| `talma_x4/frozen.clif` | `60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d` |
| `talma_x4/lib/cmp/base.talma` | `0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f` |
| `talma_x4/lib/cmp/borrow.talma` | `4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90` |
| `talma_x4/lib/cmp/bytes.talma` | `0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610` |
| `talma_x4/lib/cmp/data.talma` | `a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2` |
| `talma_x4/lib/cmp/diag.talma` | `b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f` |
| `talma_x4/lib/cmp/elab.talma` | `fd3f1ea6daa117bea765365c17dbb26451aa701e6c49c58b2d9ec1fc8ae80bac` |
| `talma_x4/lib/cmp/emit.talma` | `04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99` |
| `talma_x4/lib/cmp/lexer.talma` | `df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1` |
| `talma_x4/lib/cmp/mono.talma` | `3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072` |
| `talma_x4/lib/cmp/names.talma` | `7b0195a4ad328a34bee7cb628b0c220ac72639452cf79e3df62476ed20336dcd` |
| `talma_x4/lib/cmp/parser.talma` | `e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a` |
| `talma_x4/lib/cmp/prelude.talma` | `27debf7f9a037d5e902c6c036f1a9364ba286df8639f0cfb2be3e592cf947351` |
| `talma_x4/lib/cmp/rc.talma` | `2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a` |
| `talma_x4/lib/cmp/reuse.talma` | `76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96` |
| `talma_x4/lib/cmp/typecheck.talma` | `255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39` |
| `talma_x4/lib/cmp/types.talma` | `2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f` |
| `talma_x4/lib/cmp/unroll.talma` | `4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986` |
| `talma_x4/src/compiler.talma` | `1a58497597bb974ae8911a660f5f1ca8d64af34b1fdff06153d7d29edf7e25ad` |
| `talma_x4/test/ci_policy.py` | `47b9021b70885b44419d47dd2122f66656403e5d997b5ff0a51afaa8db8fa09a` |
| `talma_x4/test/expected_module_forms.tsv` | `c04b20ab91e70daebf0e6a21061dd47ec877a7a03589fbc64cb720c652c29bed` |
| `talma_x4/test/module_manifest.tsv` | `f7f28ba95d0db6c4540f1791e03c0ef84f9f1992312133e8a2359cd490b1cd9d` |
| `talma_x4/test/x4_check.py` | `230a3793926f43bbd66b0fa7c6739517deec02a82670d39f4c503122a44fbd89` |
<!--X4_PIN_TABLE_END-->

## Partition and source evidence

`(measured)` `wc -l -c` and `sha256sum` on the eighteen source files:

| file | lines | bytes | sha256 |
|---|---:|---:|---|
| `talma_x4/src/compiler.talma` | 1974 | 84432 | `1a58497597bb974ae8911a660f5f1ca8d64af34b1fdff06153d7d29edf7e25ad` |
| `talma_x4/lib/cmp/base.talma` | 240 | 8604 | `0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f` |
| `talma_x4/lib/cmp/bytes.talma` | 988 | 51368 | `0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610` |
| `talma_x4/lib/cmp/types.talma` | 927 | 43016 | `2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f` |
| `talma_x4/lib/cmp/diag.talma` | 75 | 2802 | `b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f` |
| `talma_x4/lib/cmp/names.talma` | 197 | 9350 | `7b0195a4ad328a34bee7cb628b0c220ac72639452cf79e3df62476ed20336dcd` |
| `talma_x4/lib/cmp/lexer.talma` | 310 | 10706 | `df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1` |
| `talma_x4/lib/cmp/unroll.talma` | 232 | 11174 | `4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986` |
| `talma_x4/lib/cmp/borrow.talma` | 460 | 24238 | `4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90` |
| `talma_x4/lib/cmp/emit.talma` | 2531 | 110458 | `04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99` |
| `talma_x4/lib/cmp/parser.talma` | 145 | 7219 | `e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a` |
| `talma_x4/lib/cmp/data.talma` | 633 | 32356 | `a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2` |
| `talma_x4/lib/cmp/prelude.talma` | 413 | 16031 | `27debf7f9a037d5e902c6c036f1a9364ba286df8639f0cfb2be3e592cf947351` |
| `talma_x4/lib/cmp/mono.talma` | 952 | 47154 | `3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072` |
| `talma_x4/lib/cmp/reuse.talma` | 474 | 23866 | `76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96` |
| `talma_x4/lib/cmp/typecheck.talma` | 533 | 27287 | `255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39` |
| `talma_x4/lib/cmp/elab.talma` | 1040 | 50465 | `fd3f1ea6daa117bea765365c17dbb26451aa701e6c49c58b2d9ec1fc8ae80bac` |
| `talma_x4/lib/cmp/rc.talma` | 1352 | 71972 | `2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a` |

`(measured)` `python3 talma_x4/test/x4_check.py --root .` reports:

```
X4 CHECK OK: <repo>/talma_x4/test/module_manifest.tsv (17 cmp modules + root, ranks 0:2,1:2,2:5,3:6,4:2,root:5, 0 cycles, parent forms=1244 verbatim=1234 externs=10, module forms=93, exports exact, no std imports)
```

Form counts per file (inventory parent non-extern forms): `cmp/base` 26,
`cmp/bytes` 340, `cmp/types` 71, `cmp/diag` 7, `cmp/names` 21, `cmp/lexer` 37,
`cmp/unroll` 16, `cmp/borrow` 29, `cmp/emit` 172, `cmp/parser` 11, `cmp/data`
35, `cmp/prelude` 42, `cmp/mono` 95, `cmp/reuse` 35, `cmp/typecheck` 18,
`cmp/elab` 63, `cmp/rc` 51, root 165; sum 1234. Verbatim reassignments and
dependency deviations are recorded in `PROPOSAL.md`: `mlDiagState` stays in
`cmp/diag`, `expectIdent` in `cmp/names`, `typeToEmitTag` in `cmp/types`, the
five prelude injectors stay in root, `prependClosureParam` and
`prependClosureParamGo` move verbatim to `cmp/types` (adding `cmp/bytes` to
`cmp/types`), and `cmp/rc` adds `cmp/typecheck` for `tEnvFromParams`.

## Seed, symbols, and old-tier reproduction

- `(measured)` New seed: 1230571 bytes, sha256
  `60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d`; delta
  from x3 seed 1227801 bytes is `+2770` bytes.
- `(measured)` File-root chain `P -> clif_A -> A -> clif_B -> B -> clif_C`
  (P from `talma_x3/frozen.clif`, `-I talma_x4/lib`) gives `clif_A == clif_B`
  (gate (5) signal) and `clif_B == clif_C` (gate (8) hard fixed point);
  `B -I talma_x4/lib talma_x4/src/compiler.talma` equals
  `talma_x4/frozen.clif` (self-reproduction).
- `(measured)` Emitted declarations: 1133 `^function %` lines and 1134
  `function %` occurrences; one `%main(`; zero `^;@target ` lines; zero
  checked prelude/marker functions; 881 `^function %D$$` source-defn
  declarations (`cmp/base` 26, `cmp/bytes` 0, `cmp/types` 60, `cmp/diag` 6,
  `cmp/names` 21, `cmp/lexer` 37, `cmp/unroll` 16, `cmp/borrow` 29,
  `cmp/emit` 172, `cmp/parser` 11, `cmp/data` 35, `cmp/prelude` 42,
  `cmp/mono` 95, `cmp/reuse` 35, `cmp/typecheck` 18, `cmp/elab` 63,
  `cmp/rc` 51, root 164). `D$$compiler$$main` is absent; representative
  mangled symbols for all new modules and carried symbols are checked by X4a;
  the 882 source defn names in the inventory have no unmangled non-main
  declaration.
- `(measured)` 15/15 old-tier reproductions reproduce their seeds: the 12
  adjacent old single-file tiers (o5, o6, r1-r8, r10, x1), l1, the x2 modular
  tree via `B -I talma_x2/lib talma_x2/src/compiler.talma == talma_x2/frozen.clif`,
  and the x3 modular tree via `B -I talma_x3/lib talma_x3/src/compiler.talma ==
  talma_x3/frozen.clif`.

## Gate adaptation

Compared with `talma_x3/check-step.sh` (19598 lines, 1202478 bytes, sha256
`6f27490deddbab53f45b116a8b841e1d60faf6c77ae49009e0d3c197b36bf410`),
`talma_x4/check-step.sh` keeps all inherited assertions, old-root lists,
model-corpus call, fixtures, and fixed-point checks; gate (5) reports `same`
and gate (8) is the hard `clif_B == clif_C` fixed point. Changes:

1. Header/chain: `SRC` and `LIB` point at `talma_x4`, `PARENT_FROZEN` points
   at `talma_x3/frozen.clif`; frozen `X2*`/`X3*` variables stay pointed at
   `talma_x2` and `talma_x3`; `X4*` variables name the root, 17 modules, seed,
   test dir, and CI; guard loop includes all 17 modules; the gate header
   banner names `talma_x4` middle/back-end extraction with bootstrap from
   `talma_x3/frozen.clif`; step (1) builds P (x3) from `talma_x3/frozen.clif`;
   steps (2), (4), (7) emit the x4 modular root with P (x3), A (x4), and B
   (x4) using `-I "$LIB"`.
2. Seed comparisons and shared emits: all current-seed `cmp -s` lines use
   `$ROOT/talma_x4/frozen.clif`; L1a uses `$X4SEED`; the 18 inherited
   current-source self-emits compare the shared `$SCRATCH/x4_self.clif`; the
   4 inherited fault-compiler compiles of current source (`F1C`, `FU10C`,
   `FW7C`, `M1FC`) use `-I "$ROOT/talma_x4/lib"`; the 12 old-tier single-file
   self-emits reuse one shared emit for the byte-identical x1 source hash and
   compile separately if a source hash differs; the l1 self-emit remains;
   x2 tree reproduction is cached once and reused in X2a/X3a/X4a; x3 tree
   reproduction is added at X4a; 15/15 old-tier reproductions.
3. Module forms: 19 current-tree scan sites call memoized
   `x4_module_forms_ok` over root plus 17 modules against
   `talma_x4/test/expected_module_forms.tsv`; 56 `top-level use/export` token
   lines remain; M1i's injected-use arm targets a scratch x4 module copy; X4a
   adds injected-use, missing-export, missing-use, and extra-form negative arms.
4. Text scans: `$X4ALL` concatenates root plus 17 modules in manifest order
   for U10/W7 token scans, exact indented-line greps, inherited sed-target
   presence loops, and M3c's superseded literal-min scan.
5. Sed fault arms and helpers: the complete 42-arm current-source mapping is
   below; `x4_tree_with_mutated`/`s1faultcomp`/`m1_fault_comp` copy the full
   18-file tree to scratch, assert match-nonempty, build from parent P in
   file-root mode with `-I <scratch>/lib`, and require compile/assemble/link
   success before the existing assertion; `s1faultcomp` memoizes identical
   builds keyed by builder binary hash, target path, original content hash,
   and mutated content hash; 23 frozen-source sed lines and 67 helper
   invocations remain; X3a's frozen source mutation arms target frozen x3.
6. Inherited blocks: X2, L1, X1, R10 and older checks stay green against
   frozen artifacts; X3a-X3e use frozen x3 root/lib/tree/modules and x3
   validator; X3a's self-compile is the cached x3 tree reproduction; X3f
   retargets current docs/CI/seed/gate tokens to x4 while retaining frozen x3
   pins and adding the stale-x3-gate arm; X2f/L1f/X1f and O5d/O6a/R1e-R10e
   retarget current docs/CI tokens to x4 while retaining retained records;
   16 stale-gate sed arms mutate x4 to x3; O6 fixture hash list gains the x4
   ci_policy row after the retained x3 row; ledger-rule scans point at
   `$ROOT/talma_x4/check-step.sh`.
7. Appended X4a-X4f block: file list/pins/fixed point/self-reproduction,
   15/15 reproductions, source/seed mutations, module-form helper arms;
   parent file-root compile and behavior fixtures; 20 validator mutation arms;
   compiler-module and module-boundary fire-on-fault arms; before-failing
   parent and pre-split arms; docs/CI/pins/frozen-record/old-root/gate-fact/
   non-claim checks.

Falsifier for the gate adaptation: an inherited assertion is weakened,
skipped, or deleted; a mutation matches nothing; a fault compiler build or
link failure is accepted as the runtime/fixture fault; an injected module form
passes; a pinned hash differs; or the gate carries a wall-clock timing
assertion or a non-comment `STATE.md` assertion.

## Complete 42-arm current-source sed retarget table

<!--X4_SED_TABLE_START-->
| x4 line | x3 line | label | var | target |
|---:|---:|---|---|---|
| 1471 | 1377 | G1 | `X4SRC_PRELUDE` | `talma_x4/lib/cmp/prelude.talma` |
| 1491 | 1397 | G2 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1514 | 1420 | G3 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1541 | 1447 | G4 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1571 | 1477 | G5 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1600 | 1506 | G7 | `X4SRC_BORROW` | `talma_x4/lib/cmp/borrow.talma` |
| 1621 | 1527 | G8 | `SRC` | `talma_x4/src/compiler.talma` |
| 1642 | 1548 | G9 | `X4SRC_REUSE` | `talma_x4/lib/cmp/reuse.talma` |
| 1674 | 1580 | G10 | `X4SRC_NAMES` | `talma_x4/lib/cmp/names.talma` |
| 1726 | 1632 | V1 | `SRC` | `talma_x4/src/compiler.talma` |
| 1745 | 1651 | V2 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1781 | 1687 | V3 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1801 | 1707 | V4 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1808 | 1714 | V4 | `X4SRC_EMIT` | `talma_x4/lib/cmp/emit.talma` |
| 1828 | 1734 | V5 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1849 | 1755 | V6 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1883 | 1789 | V7 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1891 | 1797 | V7 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1899 | 1805 | V7 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1919 | 1825 | V8 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 1946 | 1852 | V9 | `X4SRC_NAMES` | `talma_x4/lib/cmp/names.talma` |
| 1961 | 1867 | V10 | `X4SRC_RC` | `talma_x4/lib/cmp/rc.talma` |
| 1993 | 1899 | V11 | `SRC` | `talma_x4/src/compiler.talma` |
| 2019 | 1925 | V12 | `X4SRC_REUSE` | `talma_x4/lib/cmp/reuse.talma` |
| 2058 | 1964 | V13 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2125 | 2031 | U1 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2143 | 2049 | U2 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2177 | 2083 | U3 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2204 | 2110 | U5 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2218 | 2124 | U6 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2283 | 2189 | U9 | `SRC` | `talma_x4/src/compiler.talma` |
| 2357 | 2263 | U10 | `SRC` | `talma_x4/src/compiler.talma` |
| 2385 | 2291 | U11 | `X4SRC_RC` | `talma_x4/lib/cmp/rc.talma` |
| 2419 | 2325 | U12 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2498 | 2404 | W1 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2512 | 2418 | W2 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2532 | 2438 | W3 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2604 | 2510 | W5 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2652 | 2558 | W6 | `SRC` | `talma_x4/src/compiler.talma` |
| 2730 | 2636 | W7 | `SRC` | `talma_x4/src/compiler.talma` |
| 2786 | 2692 | W8 | `X4SRC_BYTES` | `talma_x4/lib/cmp/bytes.talma` |
| 2954 | 2860 | m1_fault_comp | `SRC` | `talma_x4/src/compiler.talma` |
<!--X4_SED_TABLE_END-->

## CI-budget measurement and optimization

<!--X4_BUDGET_START-->
`(measured)` The x3 baseline phase table was produced from an uncommitted
scratch copy of `talma_x3/check-step.sh` with monotonic timestamps wrapped
around the existing `step`/`ok` functions (no timing assertion committed).
Host conditions: `Linux 7.3.8-378.current x86_64`, Python 3.14.11, cc 15.2.1,
`ulimit -c 0; ulimit -v 4000000; timeout 60` on compile commands. The
instrumented run exited 0; 295 phases; phase sum 230.82s; `/usr/bin/time -p`
reported `real 231.52`, `user 297.88`, `sys 18.95` seconds. The committed x3
record measured 227.71s; an independent rerun measured 231.96s. Top-N phases
by elapsed time:

| phase | seconds |
|---|---:|
| (O5b) assembler target selection, parent before-failing, default preservation, fault | 33.369 |
| (R7c) caged deep-stack matrix, instruments, Valgrind, nested ADT observation | 18.418 |
| (W5) build_fmt_s4/format_ops equality, raw control, interposer; i64-min branch fault fails | 15.504 |
| (R5c) prototypes, preflight, proxy equality, interposer/Valgrind, T18 control | 4.647 |
| (O4b) matrices, forced dir errors, heap, Stat drop, Valgrind, fire-on-fault arms | 4.328 |
| (X2c) validator positive and manifest/tree fire-on-fault mutation arms | 3.476 |
| (R6c) view/boundary fixtures, traps, interposer, Valgrind, pre_root | 3.228 |
| (R4c) failure-channel probes, traps, interposer, Valgrind, symbols | 2.990 |
| (L1d) fire-on-fault loader-bound arms | 2.987 |
| (M1c) data/bytes export units: data, re-export, generic, bytes | 2.960 |
| (X3c) validator positive and manifest/tree fire-on-fault mutation arms | 2.878 |
| (W8) allocation/drop/RC and valgrind; malloc-injection fault fails | 2.767 |
| (X3a) identity, file list, fixed point, self-reproduction, hashes, symbols, helper arms | 2.740 |
| (C7b) interposer, Valgrind, forced libc errors, fire-on-fault arms | 2.426 |
| (R8e) T18 reuse re-probe, conservative gate, soundness | 2.395 |

`(measured)` Baseline gate-source counts on `talma_x3/check-step.sh`:
108 `$ASM` invocation lines, 136 `cc` invocation lines, 122 scripted
`python3` validator/checker invocation lines, 67 fault-helper invocation
lines (44 `s1faultcomp` lines including the helper line plus 23
`m1_fault_comp` calls), 18 current-source self-emit compiles, 12 adjacent
old-tier single-file self-emit compiles, 2 x2 tree reproductions, 1 x3 tree
reproduction, 1 l1 self-emit, 19 current-tree module-form validator scan
sites, 56 `top-level use/export` token lines, 42 mapped current-source sed
arms (41 direct plus the helper line), 23 frozen-source sed lines, 49 literal
current-seed `cmp -s` comparison lines plus the variable-form L1a/X2a/X3a
comparisons, 15 stale-gate sed arms, and 14 doc/CI seed grep lines.

`(measured)` The x4 gate applies these assertion-preserving changes:

- Shared current-source self-emit: one `B -I "$LIB" "$SRC"` compile into
  `$SCRATCH/x4_self.clif`; all 18 inherited self-emit comparison sites compare
  the shared file and keep their `cmp -s` lines and failure labels.
- Shared old-tier single-file emit: one cached emit for the byte-identical x1
  source hash; each of the 12 old-tier blocks verifies its own source hash and
  reuses the shared emit (a differing hash compiles separately); all 12
  comparisons and the l1 self-emit remain.
- Cached frozen-tree emits: the x2 tree reproduction is computed once and
  reused in X2a/X3a/X4a; the x3 tree reproduction is computed once and reused
  in X3a/X4a.
- Memoized module-form helper: current-tree `module-forms-only` validation is
  cached once across 19 current scan sites; scratch-tree calls always run
  fresh; all 19 sites and failure messages remain.
- Content-keyed fault-compiler memoization in `s1faultcomp`/`m1_fault_comp`:
  key is builder binary hash, target path, original content hash, and mutated
  content hash; reuse only on exact key match with an existing executable
  cache binary. Measured on the retargeted x4 gate (P = `talma_x3/frozen.clif`):
  66 actual helper calls, 63 misses and 3 exact-key hits (`v12mut`, `v6mut`,
  `m1mut_m2_selfreject`); every invocation still runs its match-nonempty check
  and its arm assertion.
- Bounded X4 arms reuse P/A/B and the shared self-emit; X4e is
  presence/validator/pre-split only and X4f is validator/docs/pins only.
- No inherited assertion, fixture, threshold, or count was deleted, skipped,
  or weakened; no timing assertion was added.

`(measured)` Optimized x4 phase table from a trace-instrumented run (`PS4`
`EPOCHREALTIME` timestamps, no timing code committed) of `talma_x4/check-step.sh`
retargeted to P = `talma_x3/frozen.clif`: exit 0; 301 phases; phase sum
211.874s; trace span 212.95s. The uninstrumented retargeted gate measured with
`/usr/bin/time -p` `real 212.58`, `user 276.02`, `sys 19.01` seconds (exit 0,
final line `all checks passed (.clif size: 1230571 bytes)`). Top-N phases:

| phase | seconds |
|---|---:|
| (O5b) assembler target selection, parent before-failing, default preservation, fault | 33.508 |
| (R7c) caged deep-stack matrix, instruments, Valgrind, nested ADT observation | 18.488 |
| (W5) build_fmt_s4/format_ops equality, raw control, interposer; i64-min branch fault fails | 15.313 |
| (R5c) prototypes, preflight, proxy equality, interposer/Valgrind, T18 control | 4.663 |
| (O4b) matrices, forced dir errors, heap, Stat drop, Valgrind, fire-on-fault arms | 4.201 |
| (X2c) validator positive and manifest/tree fire-on-fault mutation arms | 3.384 |
| (R6c) view/boundary fixtures, traps, interposer, Valgrind, pre_root | 3.233 |
| (R4c) failure-channel probes, traps, interposer, Valgrind, symbols | 2.962 |
| (L1d) fire-on-fault loader-bound arms | 2.944 |
| (M1c) data/bytes export units: data, re-export, generic, bytes | 2.902 |
| (X3c) validator positive and manifest/tree fire-on-fault mutation arms | 2.818 |
| (W8) allocation/drop/RC and valgrind; malloc-injection fault fails | 2.721 |
| (X4c) validator positive and manifest/tree fire-on-fault mutation arms | 2.414 |
| (R8e) T18 reuse re-probe, conservative gate, soundness | 2.405 |
| (C7b) interposer, Valgrind, forced libc errors, fire-on-fault arms | 2.372 |

`(measured)` Optimized x4 gate-source counts: 115 `$ASM` invocation lines,
143 `cc` invocation lines, 136 scripted `python3` validator/checker lines,
67 fault-helper lines (44 `s1faultcomp` lines plus 23 `m1_fault_comp` calls;
66 actual helper calls with 3 cache hits and 63 builds), 1 shared
current-source self-emit, 1 shared old-tier single-file self-emit (12 helper
calls), 1 cached x2 tree emit, 1 cached x3 tree emit, 1 l1 self-emit, 19
current-tree module-form scan sites behind the memoized helper, 56
`top-level use/export` token lines, 42 mapped current-source sed arms, 23
frozen-source sed lines, 49 literal current-seed `cmp -s` comparison lines
plus L1a/X2a/X3a/X4a variable-form comparisons, 16 stale-gate sed arms, and
14 doc/CI seed grep lines. Compiler-source self-emit/frozen-tree builds drop
from 34 to 5 (29 fewer builds); module-form current-tree validator runs drop
from 19 to 1; fault-compiler builds drop from 66 to 63 on exact-key hits.
The before/after local duration measured in this environment is 231.52s to
212.95s (instrumented runs) and 227.71s (recorded x3) to 212.58s
(uninstrumented retargeted x4); the variance is recorded with the instruments
and conditions above.
Falsifier for the optimization: a changed input hits a cache (the key covers
builder, target, original, and mutated content), a match-empty mutation or
build failure is accepted as a fault, or any preserved count drops.

<!--X4_BUDGET_END-->

## Loader/test arm tables

<!--X4_ARMS_START-->
| arm | mechanism | required failure | observed |
|---|---|---|---|
| X4a module-forms positive | `x4_check.py --module-forms-only` on current tree | exit 0 | `X4 CHECK OK: module forms (18 files, 93 use/export forms exact)` |
| X4a injected use | scratch base copy gets `(use "x")` | helper fails | `X4 CHECK FAIL` |
| X4a missing export | scratch diag copy removes `(export ...)` | helper fails | `X4 CHECK FAIL` |
| X4a missing use | scratch types copy removes `(use "cmp/base")` | helper fails | `X4 CHECK FAIL` |
| X4a extra form | scratch names copy appends `(export extraName)` | helper fails | `X4 CHECK FAIL` |
| X4a source/module/seed mutations | root main, typecheck defn, seed `%main` sed mutations | nonempty mutation detected | observed |
| X4b parent bootstrap | P (x3 seed) compiles x4 root with `-I talma_x4/lib`; assemble/link; stdin and file-root fixtures run `ok` | exit 0, `%main`, expected output | observed |
| X4b x4 loader positives | B compiles l1 modsame single/tree/reexport and x1 modsupport with `-I` roots | link and run exit 0, `ok` for modsame | observed |
| X4b stdin identity | P and B compile `talma_m1/test/stdin_repr.talma` through stdin | emitted CLIF byte-identical | `cmp -s` exit 0 |
| X4b stdin use | B compiles stdin `(use ...)` fixture | nonzero; `use requires a file root` | observed |
| X4c validator positive | `x4_check.py --root .` | `X4 CHECK OK` | observed |
| X4c manifest faults | 12 manifest mutations (removed row, duplicate row, reverse/equal rank, missing/extra dep, wrong tier, invalid id, export mismatch, root exports main, cycle, wrong root path) | `X4 CHECK FAIL` each | observed |
| X4c tree faults | 8 tree mutations (missing/duplicated form, changed-byte definition, added definition, unauthorized form, `std/map`, `std/pre/hash`, missing main) | `X4 CHECK FAIL` each | observed |
| X4d compiler-logic fault | scratch `cmp/emit` `cwiIconst` adds 1 to literals; fault compiler built from P (x3 seed) file-root with scratch lib | fault compiler compile/assemble/link ok; fixture compile/assemble/link ok; fixture run exit=2 empty output (unfaulted x4 `ok` exit=0) | observed |
| X4d module boundary: no export | scratch base removes `bufNew` export | parent seed fails `private or unimported name: bufNew` (`cmp/diag.talma:45:12`) | observed |
| X4d module boundary: cycle | scratch base adds `(use "cmp/names")` | parent seed fails `import cycle: cmp/base` | observed |
| X4d unauthorized use | scratch data adds `(use "cmp/rc")` | module-form helper fails | `X4 CHECK FAIL` |
| X4d duplicate local name | scratch base appends duplicate `bufNew` | parent seed fails `duplicate local name: bufNew` | observed |
| X4e parent absence | x3 lacks talma_x4 path, six new modules, x4_check, x4 manifest root files, X4_HASHES, X4 block | presence check fails on parent-like set | `X4 PRESENCE FAIL` |
| X4e parent validator | `x4_check.py --root <parent-like>` | missing manifest diagnostic | `X4 CHECK FAIL: missing manifest` |
| X4e pre-split boundary | scratch tree with x3 11-module set and no six new module files | validator and module-form helper fail | `X4 CHECK FAIL` |
| X4f docs/CI/pins | docs tokens, positive x4 CI policy, stale-x3 fault, 33 old-root hashes, 11 frozen records, closure/pre-root/gate facts, pin table, non-claims | all checks pass | observed |

`(measured)` Local gate duration on the x86_64 host under
`/usr/bin/time -p bash talma_x4/check-step.sh` (uninstrumented, P =
`talma_x3/frozen.clif`): `real 212.58`, `user 276.02`, `sys 19.01` seconds,
exit 0, final line `all checks passed (.clif size: 1230571 bytes)`. The final
record-state acceptance run reported `real 211.99`, `user 275.47`, `sys 18.71`
seconds, exit 0. The gate is correctness-only; this is not a performance
claim. CI on PR head commit
`d1db4b8101a9280018406b16b9bf26dcd6033fb2`: run `50687811941`, job `check`
success `2026-12-20T22:20:40Z`-`2026-12-20T22:33:21Z` (`12m41s`), job
`platform-arm64` success `2026-12-20T22:20:36Z`-`2026-12-20T22:22:21Z`
(`1m45s`). Both are within the 15-minute timeout; the check job stays below
the 14m00s budget stop threshold. This record-only update commit changes only
the CI record and pin hashes; its CI run is reported in the tier report.

<!--X4_ARMS_END-->

## Carried notes and tracked findings

- Approved `talma_compiler/ARC-PROPOSAL.md` stays read-only; the ladder
  amendment in `talma_compiler/ARC-AMENDMENT.md` and the tier table set the x4
  parent seed to `talma_x3/frozen.clif`. `talma_x5` through `talma_x7` are not
  created. Remaining ladder: x5 extracts `cmp/loader` (rank 4) leaving root
  with `main` only; x6 is the loader-discriminating self-host fixed-point tier
  with four loader/mangling fire-on-fault arms (`loader_mapping`,
  `loader_mangle`, `loader_search`, `loader_cycle`); x7 is the closure-record
  tier (`talma_compiler/ARC-CLOSURE.md` plus the X7 closure validator).
- Carried open findings from `talma_prereqs/ARC-CLOSURE.md` and earlier tier
  records are not deleted or changed; `talma_r9` remains skipped; no new
  `.talma` is added under `talma_prereqs/lib/`.
- No performance claim is made; the tier adds no runtime benchmark row and
  the gate carries no quiet-machine timing assertion.
- `talma_x3/test/` retains its own module manifest and expected forms; the x4
  manifest and expected forms live under `talma_x4/test/`.
- `talma_x4/check-step.sh` stays within the 15-minute CI timeout with the
  measured local/CI durations recorded above; no assertion was deleted,
  skipped, or weakened.
