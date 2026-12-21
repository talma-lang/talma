# talma_x5 freeze-readiness: loader extraction and complete module DAG

Built from `talma_x4/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, x2, x3, and x4 gates, the model corpus, old-root hashes,
frozen records, and fixed points stay green on the x86_64 host. This is the
as-built record for `talma_x5/PROPOSAL.md`, the `talma_x5` row of
`talma_compiler/ARC-PROPOSAL.md` §4.6, and the parent-seed ladder in
`talma_compiler/ARC-AMENDMENT.md`. The tier extracts `cmp/loader` verbatim
from the x4 modular tree, leaves the root with only `main`, completes the
18-module DAG, produces the complete-DAG seed, adds positive, boundary,
fire-on-fault, and before-failing arms, and makes no performance claim.
`STATE.md` is merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `2736dd2d4d847d9a35914485e9315de5df2468ee` on `main`, clean
  tree; no `talma_x5/` existed.
- Parent tier `talma_x4`: root `talma_x4/src/compiler.talma`, 1974 lines,
  84432 bytes, sha256
  `1a58497597bb974ae8911a660f5f1ca8d64af34b1fdff06153d7d29edf7e25ad`; seventeen
  modules under `talma_x4/lib/cmp/`; seed `talma_x4/frozen.clif` 1230571 bytes,
  sha256
  `60d8ce6eac070c5a3e7ab43c3148c2c4c12343026918b1759bf7ec3ab9f8659d`, 1133
  `^function %` declarations; gate `talma_x4/check-step.sh`, 20345 lines,
  1256048 bytes, sha256
  `f54184796ad2dcb256c969b0f966d5324c6867b470a033e031dd02003e738cd8`.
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
- Gate artifacts: `talma_x5/check-step.sh`, mode 755, `bash -n` exit 0;
  `talma_x5/test/x5_check.py` and `talma_x5/test/ci_policy.py` executable.
- CI budget note: x4 post-merge `check` runs measured 12m24s and 12m58s on the
  verified commits against the 15-minute timeout. The x5 gate applies the same
  bounded reuse/caching plan and records local and CI durations.

## Frozen file hashes

`talma_x5/X5_HASHES` has 29 rows (`X5_HASHES rows=29`) and pins
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
`talma_x5/PROPOSAL.md`, `talma_x5/FREEZE_READINESS.md`,
`talma_x5/check-step.sh`, `talma_x5/src/compiler.talma`, the eighteen
`talma_x5/lib/cmp/*.talma` modules, `talma_x5/frozen.clif`,
`talma_x5/test/x5_check.py`, `talma_x5/test/ci_policy.py`,
`talma_x5/test/module_manifest.tsv`, and
`talma_x5/test/expected_module_forms.tsv`. `talma_x5/X5_HASHES` is
self-pinning-exempt: its own sha256 row is absent.
`talma_x5/FREEZE_READINESS.md` is pinned by `X5_HASHES` (`pinned by \`X5_HASHES\``); its own hash row lives in `X5_HASHES` because a file cannot
contain its own sha256 row, and this table records exact rows for every other
pinned file. X5a checks the row count and X5f checks every `X5_HASHES` row
against the tree and requires the exact row in this table for every pinned file
except `FREEZE_READINESS.md`.

<!--X5_PIN_TABLE_START-->
| `talma_compiler/ARC-AMENDMENT.md` | `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16` |
| `talma_compiler/ARC-PROPOSAL.md` | `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` |
| `talma_x5/PROPOSAL.md` | `82d52de0dc5ea6f2d05a1020e3ca7fd2a27772ba0b8abe7c4cf0dc36447a4ec1` |
| `talma_x5/check-step.sh` | `64479376ebaf37e5b1d1fb3c76177a4e7b40904ded155d7f745d7037359e6e3e` |
| `talma_x5/frozen.clif` | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` |
| `talma_x5/lib/cmp/base.talma` | `0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f` |
| `talma_x5/lib/cmp/borrow.talma` | `4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90` |
| `talma_x5/lib/cmp/bytes.talma` | `0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610` |
| `talma_x5/lib/cmp/data.talma` | `a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2` |
| `talma_x5/lib/cmp/diag.talma` | `b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f` |
| `talma_x5/lib/cmp/elab.talma` | `87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb` |
| `talma_x5/lib/cmp/emit.talma` | `04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99` |
| `talma_x5/lib/cmp/lexer.talma` | `df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1` |
| `talma_x5/lib/cmp/loader.talma` | `eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71` |
| `talma_x5/lib/cmp/mono.talma` | `3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072` |
| `talma_x5/lib/cmp/names.talma` | `67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6` |
| `talma_x5/lib/cmp/parser.talma` | `e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a` |
| `talma_x5/lib/cmp/prelude.talma` | `5ea7604eed1437ce28c45c849a014df4bb4a882433f37b745c0ae149edee25ba` |
| `talma_x5/lib/cmp/rc.talma` | `2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a` |
| `talma_x5/lib/cmp/reuse.talma` | `76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96` |
| `talma_x5/lib/cmp/typecheck.talma` | `255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39` |
| `talma_x5/lib/cmp/types.talma` | `2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f` |
| `talma_x5/lib/cmp/unroll.talma` | `4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986` |
| `talma_x5/src/compiler.talma` | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| `talma_x5/test/ci_policy.py` | `2e41870cce6c3e02ba044608ffbd4131eb1ecdce38672cdb5cb5e7869996e488` |
| `talma_x5/test/expected_module_forms.tsv` | `92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8` |
| `talma_x5/test/module_manifest.tsv` | `e6fdf8f2d6be240e42f082a3ebdbe0c593ab3bf2dc37909f81c38a000aeb160f` |
| `talma_x5/test/x5_check.py` | `3272e36b8d43428987930f97ddffd0060b9f263ebef182b3c265304feb28dcbc` |
<!--X5_PIN_TABLE_END-->

## Partition and source evidence

`(measured)` `wc -l -c` and `sha256sum` on the nineteen source files:

| file | lines | bytes | sha256 |
|---|---:|---:|---|
| `talma_x5/src/compiler.talma` | 96 | 5164 | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| `talma_x5/lib/cmp/base.talma` | 240 | 8604 | `0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f` |
| `talma_x5/lib/cmp/bytes.talma` | 988 | 51368 | `0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610` |
| `talma_x5/lib/cmp/types.talma` | 927 | 43016 | `2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f` |
| `talma_x5/lib/cmp/diag.talma` | 75 | 2802 | `b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f` |
| `talma_x5/lib/cmp/names.talma` | 204 | 9573 | `67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6` |
| `talma_x5/lib/cmp/lexer.talma` | 310 | 10706 | `df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1` |
| `talma_x5/lib/cmp/unroll.talma` | 232 | 11174 | `4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986` |
| `talma_x5/lib/cmp/borrow.talma` | 460 | 24238 | `4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90` |
| `talma_x5/lib/cmp/emit.talma` | 2531 | 110458 | `04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99` |
| `talma_x5/lib/cmp/parser.talma` | 145 | 7219 | `e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a` |
| `talma_x5/lib/cmp/data.talma` | 633 | 32356 | `a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2` |
| `talma_x5/lib/cmp/prelude.talma` | 444 | 17316 | `5ea7604eed1437ce28c45c849a014df4bb4a882433f37b745c0ae149edee25ba` |
| `talma_x5/lib/cmp/mono.talma` | 952 | 47154 | `3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072` |
| `talma_x5/lib/cmp/reuse.talma` | 474 | 23866 | `76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96` |
| `talma_x5/lib/cmp/typecheck.talma` | 533 | 27287 | `255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39` |
| `talma_x5/lib/cmp/elab.talma` | 1034 | 50243 | `87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb` |
| `talma_x5/lib/cmp/rc.talma` | 1352 | 71972 | `2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a` |
| `talma_x5/lib/cmp/loader.talma` | 1847 | 77912 | `eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71` |

`(measured)` `python3 talma_x5/test/x5_check.py --root .` reports:

```
X5 CHECK OK: <repo>/talma_x5/test/module_manifest.tsv (18 cmp modules + root, ranks 0:2,1:2,2:5,3:5,4:4,root:5, 0 cycles, parent forms=1244 verbatim=1234 externs=10, module forms=99, exports exact, no std imports)
```

Form counts per file (inventory parent non-extern forms): `cmp/base` 26,
`cmp/bytes` 340, `cmp/types` 71, `cmp/diag` 7, `cmp/names` 22, `cmp/lexer` 37,
`cmp/unroll` 16, `cmp/borrow` 29, `cmp/emit` 172, `cmp/parser` 11, `cmp/data`
35, `cmp/prelude` 47, `cmp/mono` 95, `cmp/reuse` 35, `cmp/typecheck` 18,
`cmp/elab` 62, `cmp/rc` 51, `cmp/loader` 159, root 1; sum 1234. The module
form count is 99 (root 11 uses; 88 module use/export forms); expected forms
file has 1344 lines = 1 header + 99 `module_form` + 10 `extern` + 1234 `form`.
Verbatim reassignments and dependency deviations are recorded in
`PROPOSAL.md`: `isUnderscore` moves to `cmp/names`, the five prelude injectors
move to `cmp/prelude` (rank 4, adding lexer/parser edges), `cmp/loader` owns
all 159 `ml*` forms at rank 4 with seven deps, root keeps only `main` with 11
uses and the `write` extern, and `cmp/bytes` is not imported by root.

## Extern copies

`(measured)` Parent extern copies are byte-identical. Target sets and copy
counts: `malloc` in `cmp/base`, `cmp/types`, `cmp/unroll`, `cmp/borrow`,
`cmp/emit`, `cmp/data`, `cmp/reuse`, `cmp/elab`, `cmp/rc`, `cmp/loader` (10);
`free` none (0); `memcpy` in `cmp/base` (1); `memcmp` in `cmp/base` and
`cmp/loader` (2); `read` in `cmp/base` (1); `write` in `cmp/diag` and root
`compiler` (2); `open` and `close` in `cmp/loader` (1 each); `exit` in
`cmp/diag` (1); `fputs` none (0). Total 19 copies; no new extern signature.

## Seed, symbols, and old-tier reproduction

- `(measured)` New seed: 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; delta
  from x4 seed 1230571 bytes is `+1877` bytes.
- `(measured)` File-root chain `P -> clif_A -> A -> clif_B -> B -> clif_C`
  (P from `talma_x4/frozen.clif`, `-I talma_x5/lib`) gives `clif_A == clif_B`
  (gate (5) signal) and `clif_B == clif_C` (gate (8) hard fixed point);
  `B -I talma_x5/lib talma_x5/src/compiler.talma` equals
  `talma_x5/frozen.clif` (self-reproduction).
- `(measured)` Emitted declarations: 1133 `^function %` lines and 1134
  `function %` occurrences; one `%main(`; zero `^;@target ` lines; zero
  checked prelude/marker functions; 881 `^function %D$$` source-defn
  declarations (`cmp/base` 26, `cmp/bytes` 0, `cmp/types` 60, `cmp/diag` 6,
  `cmp/names` 22, `cmp/lexer` 37, `cmp/unroll` 16, `cmp/borrow` 29,
  `cmp/emit` 172, `cmp/parser` 11, `cmp/data` 35, `cmp/prelude` 47,
  `cmp/mono` 95, `cmp/reuse` 35, `cmp/typecheck` 18, `cmp/elab` 62,
  `cmp/rc` 51, `cmp/loader` 159, root 0). `D$$compiler$$main` is absent;
  `D$$cmp_2floader$$` is present; root-mangled `D$$compiler$$` declarations are
  absent.
- `(measured)` 16/16 old-tier reproductions reproduce their seeds: the 12
  adjacent old single-file tiers (o5, o6, r1-r8, r10, x1), l1, the x2 modular
  tree, the x3 modular tree, and the x4 modular tree.

## Gate adaptation

Compared with `talma_x4/check-step.sh` (20345 lines, 1256048 bytes, sha256
`f54184796ad2dcb256c969b0f966d5324c6867b470a033e031dd02003e738cd8`),
`talma_x5/check-step.sh` keeps all inherited assertions, old-root lists,
model-corpus call, fixtures, and fixed-point checks; gate (5) reports `same`
and gate (8) is the hard `clif_B == clif_C` fixed point. Changes:

1. Header/chain: `SRC` and `LIB` point at `talma_x5`, `PARENT_FROZEN` points
   at `talma_x4/frozen.clif`; frozen `X2*`/`X3*`/`X4*` variables stay pointed
   at `talma_x2`/`talma_x3`/`talma_x4`; `X5*` variables name the root, 18
   modules, seed, test dir, and CI; guard loop includes all 18 modules; the
   banner is
   `echo "talma_x5 step check (loader extraction: cmp/loader; bootstrap from talma_x4/frozen.clif)"`;
   labeled steps are `(1) build P (x4) from talma_x4/frozen.clif` with failure
   `assembler on talma_x4/frozen.clif`,
   `(2) P (x4) emits x5 modular root -> clif_A`,
   `(3) build A (x5) from clif_A`,
   `(4) A (x5) emits x5 modular root -> clif_B`,
   `(5) clif_A == clif_B (signal, not a gate)` reporting
   `same (EXPECTED for x5 — the loader extraction keeps the parent x4 emit path unchanged; parent x4 and child x5 emit the same clif)`
   or `changed x4 emit path`,
   `(6) build B (x5) from clif_B`,
   `(7) B (x5) emits x5 modular root -> clif_C`, and
   `(8) clif_B == clif_C (fixed-point — hard gate)`; X5f asserts the banner
   and step tokens and rejects stale `talma_x3`/`P (x3)`/`middle/back-end`
   bootstrap tokens.
2. Seed comparisons and shared emits: all 49 literal current-seed `cmp -s`
   lines (31 `clif_B` plus 18 shared self-emits) use `talma_x5/frozen.clif`;
   L1a/X2a/X3a/X4a/X5a use variable comparisons; the 18 inherited
   current-source self-emits compare the shared `$SCRATCH/x5_self.clif`; the
   current-source fault compiles use `-I talma_x5/lib`; the 12 old-tier
   single-file self-emits reuse one shared emit for the byte-identical x1
   source hash; x2/x3/x4 tree reproductions are cached once each and reused;
   x5 self-reproduction is added in X5a; 16/16 reproductions.
3. Module forms: 56 `top-level use/export` token lines remain; 19
   inherited current-tree module-form scan sites (plus X5a) call the cached `x5_module_forms_ok`
   over root plus 18 modules against `talma_x5/test/expected_module_forms.tsv`;
   scratch-tree calls run fresh; `$X5ALL` concatenates root plus 18 modules in
   manifest order; M1i injected-use arm targets a scratch x5 module.
4. Sed fault arms and helpers: the 42 current-source sed arms map as in the
   table below; the 7 direct root arms (`G8`, `V1`, `V11`, `U9`, `U10`, `W6`,
   `W7`) mutate literals in `main` on `$SRC`; the `m1_fault_comp` helper's
   default target changes to `$X5SRC_LOADER` so all 23 M1 loader fault arms
   target `talma_x5/lib/cmp/loader.talma`; the other 34 module arms keep their
   targets. 23 frozen-source sed lines, 67 fault-helper lines (44
   `s1faultcomp` + 23 `m1_fault_comp`), 16 inherited stale-gate sed arms, and
   14 doc/CI seed grep lines remain. `x5_tree_with_mutated`/`s1faultcomp`/
   `m1_fault_comp` copy the full 19-file tree to scratch, assert
   match-nonempty, build the fault compiler from P (x4 seed) in file-root mode
   with `-I <scratch>/lib`, and require compile/assemble/link success before
   runtime/fixture assertions; the fault-compiler cache key includes builder/P
   binary hash, target path, original content hash, and mutated content hash;
   hits occur only on exact key match and never skip runtime/fault outcomes.
5. Inherited blocks: X2, L1, X1, R10 and older checks stay green against
   frozen artifacts; X3a-X3e use frozen x3 root/lib/tree/modules and x3
   validator; X4a-X4e use frozen x4 root/lib/tree/modules and x4 validator;
   each f block retargets current docs/CI/seed/gate tokens to x5 while
   retaining its own pins; stale-gate sed arms mutate x5 to x4.
6. Appended X5a-X5f block: file list/pins/fixed point/self-reproduction,
   16/16 reproductions, source/module/seed mutations, module-form helper arms;
   parent file-root compile and behavior fixtures; validator positive and 27
   manifest/tree fire-on-fault mutation arms; loader compiler fault and
   module-boundary arms including root-only-`main` and non-root `main`;
   before-failing parent x4 arms and pre-split/root-only boundary arms;
   docs/CI/pins/frozen records/old-root/gate facts/gate header-step
   labels/closure/non-claims.

Falsifier for the gate adaptation: an inherited assertion is weakened,
skipped, or deleted; a mutation matches nothing; a fault compiler build or
link failure is accepted as the fixture fault; an injected module form passes;
a pinned hash differs; or the gate carries a wall-clock timing assertion or a
non-comment `STATE.md` assertion.

## Complete 42-arm current-source sed retarget table

<!--X5_SED_TABLE_START-->
| 1497 | G1 | `X5SRC_PRELUDE` | `talma_x5/lib/cmp/prelude.talma` |
| 1517 | G2 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1540 | G3 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1567 | G4 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1597 | G5 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1626 | G7 | `X5SRC_BORROW` | `talma_x5/lib/cmp/borrow.talma` |
| 1647 | G8 | `SRC` | `talma_x5/src/compiler.talma` |
| 1668 | G9 | `X5SRC_REUSE` | `talma_x5/lib/cmp/reuse.talma` |
| 1700 | G10 | `X5SRC_NAMES` | `talma_x5/lib/cmp/names.talma` |
| 1752 | V1 | `SRC` | `talma_x5/src/compiler.talma` |
| 1771 | V2 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1807 | V3 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1827 | V4 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1834 | V4 | `X5SRC_EMIT` | `talma_x5/lib/cmp/emit.talma` |
| 1854 | V5 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1875 | V6 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1909 | V7 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1917 | V7 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1925 | V7 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1945 | V8 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 1972 | V9 | `X5SRC_NAMES` | `talma_x5/lib/cmp/names.talma` |
| 1987 | V10 | `X5SRC_RC` | `talma_x5/lib/cmp/rc.talma` |
| 2019 | V11 | `SRC` | `talma_x5/src/compiler.talma` |
| 2045 | V12 | `X5SRC_REUSE` | `talma_x5/lib/cmp/reuse.talma` |
| 2084 | V13 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2151 | U1 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2169 | U2 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2203 | U3 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2230 | U5 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2244 | U6 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2309 | U9 | `SRC` | `talma_x5/src/compiler.talma` |
| 2383 | U10 | `SRC` | `talma_x5/src/compiler.talma` |
| 2411 | U11 | `X5SRC_RC` | `talma_x5/lib/cmp/rc.talma` |
| 2445 | U12 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2524 | W1 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2538 | W2 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2558 | W3 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2630 | W5 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2678 | W6 | `SRC` | `talma_x5/src/compiler.talma` |
| 2756 | W7 | `SRC` | `talma_x5/src/compiler.talma` |
| 2812 | W8 | `X5SRC_BYTES` | `talma_x5/lib/cmp/bytes.talma` |
| 2980 | m1_fault_comp | `X5SRC_LOADER` | `talma_x5/lib/cmp/loader.talma` |
<!--X5_SED_TABLE_END-->

## CI-budget measurement and optimization

<!--X5_BUDGET_START-->
`(measured)` Host conditions for the local runs: `Linux 7.3.8-378.current x86_64`,
Python 3.14.11, cc 15.2.1, with `ulimit -c 0; ulimit -v 4000000; timeout 60`
on compile commands. The committed x5 gate is correctness-only and carries no
timing assertion. The earlier acceptance run of
`/usr/bin/time -p bash talma_x5/check-step.sh` exited 0 with final line
`all checks passed (.clif size: 1232448 bytes)` and reported `real 240.82`,
`user 301.55`, `sys 22.56` seconds. The final pre-fix head `ce9ada2`
acceptance run exited 0 with the same final line and reported `real 233.21`,
`user 295.92`, `sys 20.61` seconds. The corrected-gate acceptance run on the
fixed head exited 0 with the same final line and reported `real 254.69`,
`user 320.46`, `sys 25.54` seconds; the confirmation run after the hash refresh
reported `real 249.32`, `user 316.05`, `sys 24.86` seconds. The corresponding
x4 local baseline was
`real 212.58` seconds on this host; the x4 post-merge CI runs measured 12m24s
and 12m58s against the 15-minute timeout. CI on PR #58 head
`0f770a3c9aa0091a72f5f0ee19e3b6dbc396cfa0`: run `50696438165`, job `check`
success `2026-12-20T23:44:42Z`-`2026-12-20T23:54:16Z` (`9m34s`, below the
14m00s budget threshold and the 15-minute timeout), job `platform-arm64`
success `2026-12-20T23:44:40Z`-`2026-12-20T23:46:24Z` (`1m44s`). CI on PR #58
head `ce9ada2b061a5f49e839640827439caf747b1142`: run `50697803364`, job
`check` success `2026-12-20T23:58:56Z`-`2026-12-21T00:11:24Z` (`12m28s`, below
the 14m00s budget threshold and the 15-minute timeout), job `platform-arm64`
success `2026-12-20T23:58:54Z`-`2026-12-21T00:00:38Z` (`1m44s`). CI on PR #58
head `e507de130b356e640d3e3f74a473b6d3f21c0c0e`: run `50700538243`, job
`check` success `2026-12-21T00:23:48Z`-`2026-12-21T00:38:08Z` (`14m20s`, above
the 14m00s budget threshold and within the 15-minute timeout), job
`platform-arm64` success `2026-12-21T00:23:45Z`-`2026-12-21T00:26:21Z`
(`2m36s`).

`(measured)` Trace-instrumented scratch run (monotonic timestamps wrapped around
the existing `step`/`ok` functions in a scratch copy; no timing code committed):
exit 0; 298 phases; phase sum 263.114s; `/usr/bin/time -p` reported
`real 264.97`, `user 332.04`, `sys 28.59` seconds. Top phases by elapsed time:

| phase | seconds |
|---|---:|
| (O5b) assembler target selection, parent before-failing, default preservation, fault | 43.850 |
| (R7c) caged deep-stack matrix, instruments, Valgrind, nested ADT observation | 20.974 |
| (W5) build_fmt_s4/format_ops equality, raw control, interposer; i64-min branch fault fails | 16.038 |
| (R5c) prototypes, preflight, proxy equality, interposer/Valgrind, T18 control | 5.562 |
| (X5c) validator positive and manifest/tree fire-on-fault mutation arms | 4.705 |
| (X5d) fire-on-fault: extracted-module compiler fault and module-boundary loader arms | 4.511 |
| (O4b) matrices, forced dir errors, heap, Stat drop, Valgrind, fire-on-fault arms | 4.462 |
| (C7b) interposer, Valgrind, forced libc errors, fire-on-fault arms | 4.191 |
| (R6c) view/boundary fixtures, traps, interposer, Valgrind, pre_root | 3.829 |
| (X2c) validator positive and manifest/tree fire-on-fault mutation arms | 3.806 |
| (L1d) fire-on-fault loader-bound arms | 3.614 |
| (R4c) failure-channel probes, traps, interposer, Valgrind, symbols | 3.402 |
| (M1c) data/bytes export units: data, re-export, generic, bytes | 3.281 |
| (X3c) validator positive and manifest/tree fire-on-fault mutation arms | 3.135 |
| (W8) allocation/drop/RC and valgrind; malloc-injection fault fails | 2.826 |

`(measured)` x5 gate-source counts and preservation: 56 `top-level use/export`
token lines; 19 inherited current-tree module-form scan sites (plus X5a's
positive site) behind the memoized `x5_module_forms_ok`; 42 mapped
current-source sed arms (7 direct root arms on `$SRC`, the `m1_fault_comp`
helper on `$X5SRC_LOADER`, and 34 module arms); 67 fault-helper lines (44
`s1faultcomp` plus 23 `m1_fault_comp`); 49 literal current-seed `cmp -s`
operands (31 `clif_B` plus 18 shared self-emits) plus the variable-form
L1a/X2a/X3a/X4a/X5a comparisons; 12 old-tier single-file self-emits; 1 l1
self-emit; cached x2/x3/x4 tree reproductions; 1 x5 self-reproduction; 16
inherited stale-gate sed arms plus the X5f stale-x4 arm (17 total); 14 doc/CI
seed grep lines; 23 frozen prerequisite record hashes. Assertion-preserving
reuse: one shared `$SCRATCH/x5_self.clif` for 18 inherited self-emit sites and
X5a; one shared old-tier single-file emit keyed by the x1 source hash; x2/x3/x4
tree reproductions cached once each and reused; current-tree module-form
helper memoized once across 19 inherited sites (scratch trees always fresh);
content-keyed fault-compiler cache keyed by builder/P binary hash, target path,
original content hash, and mutated content hash. Measured fault-helper counts
on the trace run: 66 actual `s1faultcomp` calls, 63 builds and 3 exact-key
cache hits; every call still runs its match-nonempty check and its arm
assertion. No inherited assertion, fixture, threshold, or count was deleted,
skipped, or weakened; no timing assertion was added.

Falsifier for the optimization: a changed input hits a fault-compiler cache
(the key covers builder, target, original, and mutated content), a match-empty
mutation or build failure is accepted as a fault, or any preserved count drops.
<!--X5_BUDGET_END-->

## Loader/test arm tables

<!--X5_ARMS_START-->
| arm | mechanism | required failure | observed |
|---|---|---|---|
| X5a module-forms positive | `x5_check.py --module-forms-only` on current tree | exit 0 | `X5 CHECK OK: module forms (19 files, 99 use/export forms exact)` |
| X5a injected use | scratch base copy gets `(use "x")` | helper fails | `X5 CHECK FAIL` |
| X5a missing export | scratch diag copy removes `(export ...)` | helper fails | `X5 CHECK FAIL` |
| X5a missing use | scratch types copy removes `(use "cmp/base")` | helper fails | `X5 CHECK FAIL` |
| X5a extra form | scratch names copy appends `(export extraName)` | helper fails | `X5 CHECK FAIL` |
| X5a source/module/seed mutations | root main, typecheck defn, seed `%main` sed mutations | nonempty mutation detected | observed |
| X5b parent bootstrap | P (x4 seed) compiles x5 root with `-I talma_x5/lib`; assemble/link; stdin and file-root fixtures run `ok` | exit 0, `%main`, expected output | observed |
| X5b x5 loader positives | B compiles l1 modsame single/tree/reexport and x1 modsupport with `-I` roots | link and run exit 0, `ok` for modsame | observed |
| X5b stdin identity | P and B compile `talma_m1/test/stdin_repr.talma` through stdin | emitted CLIF byte-identical | `cmp -s` exit 0 |
| X5b stdin use | B compiles stdin `(use ...)` fixture | nonzero; `use requires a file root` | observed |
| X5c validator positive | `x5_check.py --root .` | `X5 CHECK OK` | observed |
| X5c manifest faults | 12 manifest mutations (removed loader row, duplicate row, reverse/equal rank, missing/extra dep, wrong tier, invalid id, export mismatch, root exports main, cycle, wrong root path) | `X5 CHECK FAIL` each | observed |
| X5c tree faults | 15 tree mutations (missing/duplicated form, changed-byte definition, added definition, unauthorized form, `std/map`, `std/pre/hash`, missing main, missing module file, root export, root extra injector, non-root main, missing/extra/changed extern copy) | `X5 CHECK FAIL` each | observed |
| X5d compiler-logic fault | scratch `cmp/loader` `mlHexChar` adds 1 to hex digit offset; fault compiler built from P (x4 seed) file-root with scratch lib | fault compiler compile/assemble/link ok; fault self-emit differs from x5 seed; unfaulted x5 self-emit equals seed and box fixture exits 0 `ok` | observed |
| X5d module boundary: no export | scratch loader export changes `mlLoadProgram` to `mlZero` | parent seed fails `private or unimported name: mlLoadProgram` | observed |
| X5d module boundary: cycle | scratch base adds `(use "cmp/names")` | parent seed fails `import cycle: cmp/base` | observed |
| X5d unauthorized use | scratch data adds `(use "cmp/rc")` | module-form helper fails | `X5 CHECK FAIL` |
| X5d duplicate local name | scratch base appends duplicate `bufNew` | parent seed fails `duplicate local name: bufNew` | observed |
| X5d root-only-main faults | scratch root adds extra defn or injector; validator fails; scratch loader adds `main`; validator and parent seed reject | `X5 CHECK FAIL` / `non-root module may not define or export main: main` | observed |
| X5e parent absence | x4 lacks talma_x5 path, cmp/loader, x5_check, x5 manifest/expected root files, X5_HASHES, X5 block | presence check fails on parent-like set | `X5 PRESENCE FAIL` |
| X5e parent validator | `x5_check.py --root <parent-like>` | missing manifest diagnostic | `X5 CHECK FAIL: missing manifest` |
| X5e pre-split boundary | scratch trees with x4 17-module set and x4 root (with and without x5 loader) | validator and module-form helper fail | `X5 CHECK FAIL` |
| X5f docs/CI/pins | docs tokens x5 plus retained x4/x3/x2/l1/x1, positive x5 CI policy, stale-x4 fault, 33 old-root hashes, 11 frozen records, closure/pre-root/gate facts (x4 fact included), x5 gate banner/step loader-parent tokens with stale x3/bootstrap token rejection, pin table, non-claims | all checks pass | observed |

`(measured)` Local acceptance runs of the committed gate:
the earlier head reported `real 240.82`, `user 301.55`, `sys 22.56` seconds;
the final pre-fix head `ce9ada2` reported `real 233.21`, `user 295.92`,
`sys 20.61` seconds, both with final line
`all checks passed (.clif size: 1232448 bytes)`. The corrected-gate acceptance
run on the fixed head exited 0 with the same final line and reported
`real 254.69`, `user 320.46`, `sys 25.54` seconds; the confirmation run after
the hash refresh reported `real 249.32`, `user 316.05`, `sys 24.86` seconds.
The gate is correctness-only;
this is not a performance claim. CI on PR #58 head
`0f770a3c9aa0091a72f5f0ee19e3b6dbc396cfa0`: run `50696438165`, `check` success
`2026-12-20T23:44:42Z`-`2026-12-20T23:54:16Z` (`9m34s`), `platform-arm64`
success `2026-12-20T23:44:40Z`-`2026-12-20T23:46:24Z` (`1m44s`). CI on PR #58
head `ce9ada2b061a5f49e839640827439caf747b1142`: run `50697803364`, `check`
success `2026-12-20T23:58:56Z`-`2026-12-21T00:11:24Z` (`12m28s`),
`platform-arm64` success `2026-12-20T23:58:54Z`-`2026-12-21T00:00:38Z`
(`1m44s`). CI on PR #58 head `e507de130b356e640d3e3f74a473b6d3f21c0c0e`: run
`50700538243`, `check` success `2026-12-21T00:23:48Z`-`2026-12-21T00:38:08Z`
(`14m20s`, above the 14m00s budget threshold and within the 15-minute
timeout), `platform-arm64` success `2026-12-21T00:23:45Z`-`2026-12-21T00:26:21Z`
(`2m36s`). The 0f770a3 and ce9ada2 runs are within the 15-minute timeout and
their `check` jobs are below the 14m00s budget threshold; the e507de1 check is
within the 15-minute timeout.
<!--X5_ARMS_END-->

## Carried notes and tracked findings

- Approved `talma_compiler/ARC-PROPOSAL.md` stays read-only; the ladder
  amendment in `talma_compiler/ARC-AMENDMENT.md` and the tier table set the x5
  parent seed to `talma_x4/frozen.clif`. `talma_x6` and `talma_x7` are not
  created. Remaining ladder: x6 is the loader-discriminating self-host
  fixed-point tier with four loader/mangling fire-on-fault arms
  (`loader_mapping`, `loader_mangle`, `loader_search`, `loader_cycle`); x7 is
  the closure-record tier (`talma_compiler/ARC-CLOSURE.md` plus the X7 closure
  validator).
- Carried open findings from `talma_prereqs/ARC-CLOSURE.md` and earlier tier
  records are not deleted or changed; `talma_r9` remains skipped; no new
  `.talma` is added under `talma_prereqs/lib/`.
- No performance claim is made; the tier adds no runtime benchmark row and
  the gate carries no quiet-machine timing assertion.
- `talma_x4/test/` retains its own module manifest and expected forms; the x5
  manifest and expected forms live under `talma_x5/test/`.
- `talma_x5/check-step.sh` stays within the 15-minute CI timeout with the
  measured local/CI durations recorded above; no assertion was deleted,
  skipped, or weakened.
