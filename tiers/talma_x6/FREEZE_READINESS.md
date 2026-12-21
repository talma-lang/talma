# talma_x6 freeze-readiness: loader-discriminating self-host fixed point (byte-identical copy tier)

Built from `talma_x5/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, x2, x3, x4, and x5 gates, the model corpus, old-root hashes,
frozen records, and fixed points stay green on the x86_64 host. This is the
as-built record for `talma_x6/PROPOSAL.md`, the `talma_x6` row of
`talma_compiler/ARC-PROPOSAL.md` §4.6, and the parent-seed ladder in
`talma_compiler/ARC-AMENDMENT.md`. The tier copies all nineteen x5 source
files and `talma_x5/frozen.clif` byte-identically, changes no compiler source
or seed, adds four `cmp/loader` fire-on-fault arms (`loader_mapping`,
`loader_mangle`, `loader_search`, `loader_cycle`) with positive controls and
before-failing x5 arms, and makes no performance claim. `STATE.md` is
merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `1e3d4a52437497587fd0a443f8fe7a5fd4644e29` on `main`, clean
  tree; no `talma_x6/` existed.
- Parent tier `talma_x5`: root `talma_x5/src/compiler.talma`, 96 lines, 5164
  bytes, sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; eighteen
  modules under `talma_x5/lib/cmp/`; seed `talma_x5/frozen.clif` 1232448
  bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; gate
  `talma_x5/check-step.sh`, 21115 lines, 1313212 bytes, sha256
  `64479376ebaf37e5b1d1fb3c76177a4e7b40904ded155d7f745d7037359e6e3e`.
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
- Gate artifacts: `talma_x6/check-step.sh`, mode 755, `bash -n` exit 0;
  `talma_x6/test/x6_check.py` and `talma_x6/test/ci_policy.py` executable.

## Frozen file hashes

`talma_x6/X6_HASHES` has 29 rows (`X6_HASHES rows=29`) and pins
`talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
`talma_x6/PROPOSAL.md`, `talma_x6/FREEZE_READINESS.md`,
`talma_x6/check-step.sh`, `talma_x6/src/compiler.talma`, the eighteen
`talma_x6/lib/cmp/*.talma` modules, `talma_x6/frozen.clif`,
`talma_x6/test/x6_check.py`, `talma_x6/test/ci_policy.py`,
`talma_x6/test/module_manifest.tsv`, and
`talma_x6/test/expected_module_forms.tsv`. `talma_x6/X6_HASHES` is
self-pinning-exempt: its own sha256 row is absent.
`talma_x6/FREEZE_READINESS.md` is pinned by `X6_HASHES` (`pinned by \`X6_HASHES\``); its own hash row lives in `X6_HASHES` because a file cannot
contain its own sha256 row, and this table records exact rows for every other
pinned file. X6a checks the row count and X6f checks every `X6_HASHES` row
against the tree and requires the exact row in this table for every pinned file
except `FREEZE_READINESS.md`.

<!--X6_PIN_TABLE_START-->
| `talma_compiler/ARC-AMENDMENT.md` | `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16` |
| `talma_compiler/ARC-PROPOSAL.md` | `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` |
| `talma_x6/PROPOSAL.md` | `0b561dfbafc33dddf96c9b8eb94d0b9215642b92a3741715f56e4fc0d1ad43e7` |
| `talma_x6/check-step.sh` | `a43dc9d673e3814ab3105b8a52708bc8969273bf09066a6f3147d5d91fb45923` |
| `talma_x6/frozen.clif` | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` |
| `talma_x6/lib/cmp/base.talma` | `0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f` |
| `talma_x6/lib/cmp/borrow.talma` | `4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90` |
| `talma_x6/lib/cmp/bytes.talma` | `0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610` |
| `talma_x6/lib/cmp/data.talma` | `a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2` |
| `talma_x6/lib/cmp/diag.talma` | `b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f` |
| `talma_x6/lib/cmp/elab.talma` | `87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb` |
| `talma_x6/lib/cmp/emit.talma` | `04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99` |
| `talma_x6/lib/cmp/lexer.talma` | `df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1` |
| `talma_x6/lib/cmp/loader.talma` | `eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71` |
| `talma_x6/lib/cmp/mono.talma` | `3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072` |
| `talma_x6/lib/cmp/names.talma` | `67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6` |
| `talma_x6/lib/cmp/parser.talma` | `e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a` |
| `talma_x6/lib/cmp/prelude.talma` | `5ea7604eed1437ce28c45c849a014df4bb4a882433f37b745c0ae149edee25ba` |
| `talma_x6/lib/cmp/rc.talma` | `2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a` |
| `talma_x6/lib/cmp/reuse.talma` | `76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96` |
| `talma_x6/lib/cmp/typecheck.talma` | `255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39` |
| `talma_x6/lib/cmp/types.talma` | `2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f` |
| `talma_x6/lib/cmp/unroll.talma` | `4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986` |
| `talma_x6/src/compiler.talma` | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| `talma_x6/test/ci_policy.py` | `25fefa4f91808c77361fa0a5b71a2b909f27ff9b6372ad12d431cb6e4baab1ec` |
| `talma_x6/test/expected_module_forms.tsv` | `92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8` |
| `talma_x6/test/module_manifest.tsv` | `27399bd68d40eddacd4c56d702aea2e11a1adbdfbc17ccd062d4e9995be8a03a` |
| `talma_x6/test/x6_check.py` | `4b1562bc9969635194d83316d486a3d866682b459ac63505e325a52a33ec4239` |
<!--X6_PIN_TABLE_END-->

## Copy identity and partition evidence

`(measured)` `cmp -s` exits 0 for all nineteen source files and `frozen.clif`
against their `talma_x5` counterparts; the sha256 values equal x5. The
nineteen files hold 1234 parent non-extern forms verbatim once and 10 parent
externs as 19 byte-identical copies; the manifest has 19 rows (18 `cmp/*` rows
with tier `talma_x6`, root tier `root`), ranks `0:2,1:2,2:5,3:5,4:4,root:5`;
`expected_module_forms.tsv` is byte-identical to x5 (1344 lines = 1 header +
99 `module_form` + 10 `extern` + 1234 `form`, sha256
`92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8`).
Form counts per file are unchanged from x5: `cmp/base` 26, `cmp/bytes` 340,
`cmp/types` 71, `cmp/diag` 7, `cmp/names` 22, `cmp/lexer` 37, `cmp/unroll` 16,
`cmp/borrow` 29, `cmp/emit` 172, `cmp/parser` 11, `cmp/data` 35, `cmp/prelude`
47, `cmp/mono` 95, `cmp/reuse` 35, `cmp/typecheck` 18, `cmp/elab` 62, `cmp/rc`
51, `cmp/loader` 159, root 1.

`(measured)` `python3 talma_x6/test/x6_check.py --root .` reports:

```
X6 COPY IDENTITY OK: 19 source files + frozen.clif byte-identical to talma_x5 (20/20)
X6 CHECK OK: <repo>/talma_x6/test/module_manifest.tsv (18 cmp modules + root, ranks 0:2,1:2,2:5,3:5,4:4,root:5, 0 cycles, parent forms=1244 verbatim=1234 externs=10, module forms=99, exports exact, no std imports)
```

## Seed, symbols, and old-tier reproduction

- `(measured)` Seed: 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`;
  delta from x5 seed 1232448 bytes is 0.
- `(measured)` File-root chain `P -> clif_A -> A -> clif_B -> B -> clif_C` (P
  from `talma_x5/frozen.clif`, `-I talma_x6/lib`) gives `clif_A == clif_B`
  (gate (5) signal expected `same` for the byte-identical copy) and
  `clif_B == clif_C` (gate (8) hard fixed point); `B -I talma_x6/lib
  talma_x6/src/compiler.talma` equals `talma_x6/frozen.clif` and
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
- `(measured)` 17/17 old-tier reproductions reproduce their seeds: the 12
  adjacent old single-file tiers (o5, o6, r1-r8, r10, x1), l1, and the x2, x3,
  x4, and x5 modular frozen trees.

## Gate adaptation

Compared with `talma_x5/check-step.sh` (21115 lines, 1313212 bytes, sha256
`64479376ebaf37e5b1d1fb3c76177a4e7b40904ded155d7f745d7037359e6e3e`),
`talma_x6/check-step.sh` keeps all inherited assertions, old-root lists,
model-corpus call, fixtures, and fixed-point checks; gate (5) reports `same`
and gate (8) is the hard `clif_B == clif_C` fixed point. Changes:

1. Header/chain: `SRC` and `LIB` point at `talma_x6`, `PARENT_FROZEN` points
   at `talma_x5/frozen.clif`; frozen `X2*`/`X3*`/`X4*`/`X5*` variables stay
   pointed at `talma_x2`/`talma_x3`/`talma_x4`/`talma_x5`; `X6*` variables
   name the root, 18 modules, seed, test dir, and CI; guard loop includes all
   18 modules; the banner is
   `echo "talma_x6 step check (loader-discriminating self-host fixed-point byte-identical copy: bootstrap from talma_x5/frozen.clif)"`;
   labeled steps are `(1) build P (x5) from talma_x5/frozen.clif` with failure
   `assembler on talma_x5/frozen.clif`,
   `(2) P (x5) emits x6 modular root -> clif_A`,
   `(3) build A (x6) from clif_A`,
   `(4) A (x6) emits x6 modular root -> clif_B`,
   `(5) clif_A == clif_B (signal, not a gate)` reporting
   `same (EXPECTED for x6 — the byte-identical copy keeps the parent x5 emit path unchanged; parent x5 and child x6 emit the same clif)`
   or `changed x5 emit path`,
   `(6) build B (x6) from clif_B`,
   `(7) B (x6) emits x6 modular root -> clif_C`, and
   `(8) clif_B == clif_C (fixed-point — hard gate)`; X6f asserts the banner
   and step tokens, rejects stale x4/bootstrap tokens, and verifies the
   assertion fails against `talma_x5/check-step.sh`'s header.
2. Seed comparisons and shared emits: all inherited 49 literal current-seed
   `cmp -s` lines retarget to `talma_x6/frozen.clif`; L1a/X2a/X3a/X4a/X5a/X6a
   use variable comparisons; the 18 inherited current-source self-emits
   compare the shared `$SCRATCH/x6_self.clif`; current-source fault compiles
   use `-I talma_x6/lib`; the 12 old-tier single-file self-emits reuse one
   shared emit for the byte-identical x1 source hash; x2/x3/x4/x5 tree
   reproductions are cached once each and reused; x6 self-reproduction is
   added in X6a; 17/17 reproductions.
3. Module forms: 56 `top-level use/export` token lines remain; 19 inherited
   current-tree module-form scan sites (plus X6a) call the cached
   `x6_module_forms_ok` over root plus 18 modules against
   `talma_x6/test/expected_module_forms.tsv`; scratch-tree calls run fresh;
   `$X6ALL` concatenates root plus 18 modules in manifest order; M1i
   injected-use arm targets a scratch x6 module.
4. Sed fault arms and helpers: the 42 current-source sed arms map as in the
   table below; the 7 direct root arms (`G8`, `V1`, `V11`, `U9`, `U10`, `W6`,
   `W7`) mutate literals in `main` on `$SRC`; the `m1_fault_comp` helper's
   default target is `$X6SRC_LOADER` so all 23 M1 loader fault arms target
   `talma_x6/lib/cmp/loader.talma`; the other 34 module arms keep their
   targets. 23 frozen-source sed lines, 67 fault-helper lines (44
   `s1faultcomp` + 23 `m1_fault_comp`), 14 doc/CI seed grep lines, and the
   inherited stale-gate sed arms retargeted to mutate current x6 tokens to x5
   remain. `x6_tree_with_mutated`/`s1faultcomp`/`m1_fault_comp` copy the full
   19-file tree to scratch, assert match-nonempty, build the fault compiler
   from P (x5 seed) in file-root mode with `-I <scratch>/lib`, and require
   compile/assemble/link success before runtime/fixture assertions; the
   fault-compiler cache key includes builder/P binary hash, target path,
   original content hash, and mutated content hash; hits occur only on exact
   key match and never skip runtime/fault outcomes.
5. Inherited blocks: X2, L1, X1, R10 and older checks stay green against
   frozen artifacts; X3a-X3e use frozen x3 root/lib/tree/modules and x3
   validator; X4a-X4e use frozen x4 artifacts and x4 validator; X5a-X5e use
   frozen x5 artifacts and x5 validator; each f block retargets current
   docs/CI/seed/gate tokens to x6 while retaining its own pins; stale-gate sed
   arms mutate x6 to x5.
6. Appended X6a-X6f block: file list/pins/fixed point/self-reproduction/copy
   identity/17/17 reproductions/source-module-seed mutations/module-form
   helper arms; parent file-root compile and behavior fixtures; validator
   positive and 30 manifest/tree/copy fire-on-fault mutation arms; four
   loader/mangling fire-on-fault arms with positive controls; before-failing
   parent x5 arms; docs/CI/pins/frozen records/old-root/gate facts/gate
   header-step labels/closure/non-claims.

Falsifier for the gate adaptation: an inherited assertion is weakened,
skipped, or deleted; a mutation matches nothing; a fault compiler build or
link failure is accepted as the fixture fault; an injected module form passes;
a pinned hash differs; or the gate carries a wall-clock timing assertion or a
non-comment `STATE.md` assertion.

## Complete 42-arm current-source sed retarget table

<!--X6_SED_TABLE_START-->
| 1520 | G1 | `X6SRC_PRELUDE` | `talma_x6/lib/cmp/prelude.talma` |
| 1540 | G2 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1563 | G3 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1590 | G4 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1620 | G5 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1649 | G7 | `X6SRC_BORROW` | `talma_x6/lib/cmp/borrow.talma` |
| 1670 | G8 | `SRC` | `talma_x6/src/compiler.talma` |
| 1691 | G9 | `X6SRC_REUSE` | `talma_x6/lib/cmp/reuse.talma` |
| 1723 | G10 | `X6SRC_NAMES` | `talma_x6/lib/cmp/names.talma` |
| 1775 | V1 | `SRC` | `talma_x6/src/compiler.talma` |
| 1794 | V2 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1830 | V3 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1850 | V4 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1857 | V4 | `X6SRC_EMIT` | `talma_x6/lib/cmp/emit.talma` |
| 1877 | V5 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1898 | V6 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1932 | V7 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1940 | V7 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1948 | V7 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1968 | V8 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 1995 | V9 | `X6SRC_NAMES` | `talma_x6/lib/cmp/names.talma` |
| 2010 | V10 | `X6SRC_RC` | `talma_x6/lib/cmp/rc.talma` |
| 2042 | V11 | `SRC` | `talma_x6/src/compiler.talma` |
| 2068 | V12 | `X6SRC_REUSE` | `talma_x6/lib/cmp/reuse.talma` |
| 2107 | V13 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2174 | U1 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2192 | U2 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2226 | U3 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2253 | U5 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2267 | U6 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2332 | U9 | `SRC` | `talma_x6/src/compiler.talma` |
| 2406 | U10 | `SRC` | `talma_x6/src/compiler.talma` |
| 2434 | U11 | `X6SRC_RC` | `talma_x6/lib/cmp/rc.talma` |
| 2468 | U12 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2547 | W1 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2561 | W2 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2581 | W3 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2653 | W5 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 2701 | W6 | `SRC` | `talma_x6/src/compiler.talma` |
| 2779 | W7 | `SRC` | `talma_x6/src/compiler.talma` |
| 2835 | W8 | `X6SRC_BYTES` | `talma_x6/lib/cmp/bytes.talma` |
| 3003 | m1_fault_comp | `X6SRC_LOADER` | `talma_x6/lib/cmp/loader.talma` |
<!--X6_SED_TABLE_END-->

## CI-budget measurement and optimization

<!--X6_BUDGET_START-->
`(derived)` The `.github/workflows/ci.yml` `check` `timeout-minutes` changes
from 15 to 20; `platform-arm64` stays at 15, with the measured x5 `check`
spread as the reason: `9m34s`
(`0f770a3`, run `50696438165`), `12m28s` (`ce9ada2`, run `50697803364`),
`14m20s` (`e507de1`, run `50700538243`), `9m20s` (`464ec3b`, run
`50702193769`), post-merge `11m00s` (`b4ccb52`, run `50703880843`) and
`10m27s` (`1e3d4a5`, run `50703889457`); `platform-arm64` measured
`1m44s`-`2m46s` (`0f770a3` 1m44s, `ce9ada2` 1m44s, `e507de1` 2m36s,
post-merge `b4ccb52` 2m38s, `1e3d4a5` 2m46s). The 14m00s warning note stays a
warning/reporting threshold, not a reason to weaken assertions. The gate is
correctness-only and carries no timing assertion.

`(measured)` Host conditions: `Linux 7.3.8-378.current x86_64`, Python 3.14.11,
cc 15.2.1, with `ulimit -c 0; ulimit -v 4000000; timeout 60` on compile
commands. The x5 local acceptance record in `talma_x5/FREEZE_READINESS.md`
reports `real 249.32`, `user 316.05`, `sys 24.86` seconds for its confirmation
run. The x6 trace-instrumented scratch run (timestamps wrapped around the
existing `step`/`ok` functions and fault-helper calls in a scratch copy; no
timing code committed) exited 0 with final line
`all checks passed (.clif size: 1232448 bytes)` and reported `real 260.93`,
`user 323.13`, `sys 25.14` seconds, a +11.61s real difference from the x5
recorded confirmation run. It recorded 307 phases with phase sum 267.111s.
`(measured)` CI on PR #59 head `c44dbcaa6db8f9603ba3dd8f8a4101122fba0ec1`: run
`50708080340`, job `check` success `2026-12-21T01:31:54Z`-`2026-12-21T01:41:14Z`
(`9m20s`, within the 20-minute timeout), job `platform-arm64` success
`2026-12-21T01:31:54Z`-`2026-12-21T01:34:37Z` (`2m43s`, within the 15-minute
timeout). The hash-refresh head run is recorded in the delivery report.

Top phases by elapsed time:

| phase | seconds |
|---|---:|
| (O5b) assembler target selection, parent before-failing, default preservation, fault | 36.699 |
| (R7c) caged deep-stack matrix, instruments, Valgrind, nested ADT observation | 19.511 |
| (W5) build_fmt_s4/format_ops equality, raw control, interposer; i64-min branch fault fails | 15.938 |
| (X6d) four loader-discriminating arms with positive controls (four arm builds) | 15.335 |
| (R5c) prototypes, preflight, proxy equality, interposer/Valgrind, T18 control | 5.098 |
| (X6c) validator positive and manifest/tree/copy fire-on-fault mutation arms | 4.916 |
| (O4b) matrices, forced dir errors, heap, Stat drop, Valgrind, fire-on-fault arms | 4.578 |
| (X5c) validator positive and manifest/tree fire-on-fault mutation arms | 4.259 |
| (X5d) fire-on-fault: extracted-module compiler fault and module-boundary loader arms | 4.120 |
| (X2c) validator positive and manifest/tree fire-on-fault mutation arms | 3.635 |
| (R6c) view/boundary fixtures, traps, interposer, Valgrind, pre_root | 3.426 |
| (L1d) fire-on-fault loader-bound arms | 3.291 |
| (M1c) data/bytes export units: data, re-export, generic, bytes | 3.242 |
| (R4c) failure-channel probes, traps, interposer, Valgrind, symbols | 3.202 |
| (X3c) validator positive and manifest/tree fire-on-fault mutation arms | 2.993 |
| (W8) allocation/drop/RC and valgrind; malloc-injection fault fails | 2.974 |
| (X5a) identity, file list, fixed point, self-reproduction, hashes, symbols, helper arms | 2.676 |
| (X4c) validator positive and manifest/tree fire-on-fault mutation arms | 2.622 |

`(measured)` Gate-source counts and preservation: 56 `top-level use/export`
token lines; 19 inherited current-tree module-form scan sites plus X6a behind
the memoized `x6_module_forms_ok` (23 call sites including helper definition
and X6a fault arms); 42 mapped current-source sed arms (7 direct root arms on
`$SRC`, the `m1_fault_comp` helper on `$X6SRC_LOADER`, and 34 module arms);
67 fault-helper lines (44 `s1faultcomp` invocation lines plus 23
`m1_fault_comp` invocation lines); 49 inherited literal current-seed `cmp -s`
lines retargeted to `talma_x6/frozen.clif` plus X6a/X6b/X6d additions; the 12
old-tier single-file self-emits per tier block remain; 1 l1 self-emit; cached
x2/x3/x4/x5 tree reproductions; 1 x6 self-reproduction; 18 stale-gate sed arms
(16 inherited + X5f + X6f, each mutating x6 to x5); 14 inherited doc/CI seed
grep lines plus X6f additions; 23 frozen prerequisite record hashes.
Assertion-preserving reuse: one shared `$SCRATCH/x6_self.clif` for 18 inherited
self-emit sites and X6a/X6b; one shared old-tier single-file emit keyed by the
x1 source hash; x2/x3/x4/x5 tree reproductions cached once each and reused;
current-tree module-form helper memoized once across inherited sites (scratch
trees always fresh); content-keyed fault-compiler cache keyed by builder/P
binary hash, target path, original content hash, and mutated content hash.
Measured inherited fault-helper counts on the trace run: 66 actual
`s1faultcomp` calls, 63 builds and 3 exact-key cache hits; every call still
runs its match-nonempty check and its arm assertion. The four X6d arm fault
compilers are fresh separate builds (4 builds, 0 cache hits, no caching across
distinct mutations). No inherited assertion, fixture, threshold, or count was
deleted, skipped, or weakened; no timing assertion was added.

Falsifier for the optimization: a changed input hits a fault-compiler cache
(the key covers builder, target, original, and mutated content), a match-empty
mutation or build failure is accepted as a fault, or any preserved count drops.
<!--X6_BUDGET_END-->

## Loader/test arm tables

<!--X6_ARMS_START-->
| arm | mechanism | required failure | observed |
|---|---|---|---|
| X6a copy identity | 19 source files + `frozen.clif` vs `talma_x5` | `cmp -s` exit 0, sha equal | 20/20 `cmp -s` exit 0; `X6 COPY IDENTITY OK: 19 source files + frozen.clif byte-identical to talma_x5 (20/20)` |
| X6a validator positive | `x6_check.py --root .` | `X6 CHECK OK` + copy identity | `X6 COPY IDENTITY OK` and `X6 CHECK OK` observed |
| X6c manifest faults | 13 manifest mutations (removed/duplicate row, reverse/equal rank, missing/extra dep, wrong tier `talma_x2`, x5 tier `talma_x5`, invalid id, export mismatch, root exports main, cycle, wrong root path) | `X6 CHECK FAIL` each | observed (for example `tier differs for cmp/base: talma_x5`) |
| X6c tree/copy faults | 17 tree mutations (missing/duplicated/changed form, added definition, unauthorized form, `std/map`, `std/pre/hash`, missing main, missing module file, root export, root extra injector, non-root main, missing/extra/changed extern copy, changed source byte copy, changed `frozen.clif` byte copy) | `X6 CHECK FAIL` each | observed (copy faults reported `x6 copy identity differs for ...`) |
| X6d loader_mapping | replace `(mlAddExportEntry mod e line col)` with `0` in scratch `mlBuildExportMap` (1 match) | fault compile fails with loader/private/unimported-name diagnostic or emits CLIF differing from seed; unfaulted control equals seed | fault compiler compile/assemble/link ok; fault exit=1 `tier11: cmp/types.talma:337:25: private or unimported name: listLen`; positive control `B` self-emit equals seed |
| X6d loader_mangle | replace `(mlMangleName 68 ` with `(mlMangleName 69 ` in scratch `mlMangleDefn` (1 match) | fault emit differs from seed with `E$$` symbols and missing `D$$cmp_2floader$$mlLoadProgram`; control equals seed with `D$$` | fault compiler compile/assemble/link ok; fault exit=0 emitted bytes=1232448 differs from seed, `E$$` defn decls=881, `D$$cmp_2floader$$mlLoadProgram` absent; control seed has `D$$` and no `E$$` |
| X6d loader_search | replace `(mlAppendPairs roots1 idirs)` with `(mlAppendPairs idirs roots1)` in scratch `mlFinishRoot` (1 match) | fault binary exit 1, control exit 0 | fault compiler compile/assemble/link ok; fault compile exit=0 bytes=4551, fault binary exit=1; control binary exit=0 |
| X6d loader_cycle | replace `(if (icmpNe cyc 0)` with `(if 0` in scratch `mlLoadModule` (1 match) | fault compile exit 0 nonempty no `import cycle:`; control exit nonzero with `import cycle:` | fault compiler compile/assemble/link ok; fault compile exit=0 bytes=4305 no cycle diagnostic; control exit=1 `tier11: b.talma:1:1: import cycle: a` |
| X6e before-failing x5 | presence over 28-file x6 path set on parent-like x5 path set; x5 gate lacks X6a-X6f and four labels; x6 validator on x5 manifest/tree/path set; x5 source/seed byte-identical | `X6 PRESENCE FAIL` / `X6 CHECK FAIL` / absence observed | `X6 PRESENCE FAIL: missing .../talma_x6/check-step.sh`; `X6 CHECK FAIL: tier differs for cmp/base: talma_x5`; `X6 CHECK FAIL: missing manifest`; x5 gate has `mlHexChar` X5d only; x5/x6 root source and seed `cmp -s` exit 0 |
| X6f docs/CI/pins | docs tokens x6 plus retained x5/x4/x3/x2/l1/x1, README build example requires `talma_x6/frozen.clif M8.o` and rejects `talma_x5/frozen.clif M8.o`, positive x6 CI policy, stale-x5 fault, check timeout 15 fault, 33 old-root hashes, 11 frozen records, closure/pre-root/gate facts r10..x5, x6 gate banner/step header with stale-token rejection and x5-header negative, pin table, non-claims | all checks pass | `CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`; stale-x5 and timeout15 `CI POLICY FAIL`; header/step pass and x5 header negative fail observed |

`(measured)` Local gate evidence: the x5 recorded confirmation run in
`talma_x5/FREEZE_READINESS.md` is `real 249.32`, `user 316.05`, `sys 24.86`
seconds. The x6 trace-instrumented acceptance run exited 0 with final line
`all checks passed (.clif size: 1232448 bytes)` and reported `real 260.93`,
`user 323.13`, `sys 25.14` seconds. The gate is correctness-only; this is not a
performance claim.
<!--X6_ARMS_END-->

## Carried notes and tracked findings

- Approved `talma_compiler/ARC-PROPOSAL.md` stays read-only; the ladder
  amendment in `talma_compiler/ARC-AMENDMENT.md` sets the x6 parent seed to
  `talma_x5/frozen.clif`. `talma_x7` is not created.
- Carried open findings from `talma_prereqs/ARC-CLOSURE.md` and earlier tier
  records are not deleted or changed; `talma_r9` remains skipped; no new
  `.talma` is added under `talma_prereqs/lib/`.
- No performance claim is made; the tier adds no runtime benchmark row and
  the gate carries no timing assertion.
- `talma_x6` is a byte-identical source and seed copy tier; the discriminator
  is its gate/records/four loader arms and the manifest tier, not source bytes.
- `talma_x6/check-step.sh` stays within the 20-minute CI timeout with the
  measured local/CI durations recorded above; no assertion was deleted,
  skipped, or weakened.
