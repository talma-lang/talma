# talma_x7 freeze-readiness: compiler self-modularization closure record tier

Built from `talma_x6/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, and x2-x6 gates, the model corpus, old-root hashes, frozen
records, and fixed points stay green on the x86_64 host. This is the as-built
record for `talma_x7/PROPOSAL.md`, the `talma_x7` row of
`talma_compiler/ARC-PROPOSAL.md` §4.6 and §4.9, the parent-seed ladder in
`talma_compiler/ARC-AMENDMENT.md`, and the closure record
`talma_compiler/ARC-CLOSURE.md`. The tier copies all nineteen x6 source files
and `talma_x6/frozen.clif` byte-identically, changes no compiler source or
seed, adds the X7 closure validator and X7a-X7f gate arms, and makes no
performance claim. `STATE.md` is merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `98569f3888b0643a238e04b4e40e918334a3f2bb` on `main`, clean
  tree; no `talma_x7/` and no `talma_compiler/ARC-CLOSURE.md` existed.
- Parent tier `talma_x6`: root `talma_x6/src/compiler.talma`, 96 lines, 5164
  bytes, sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; eighteen
  modules under `talma_x6/lib/cmp/`; seed `talma_x6/frozen.clif` 1232448
  bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; gate
  `talma_x6/check-step.sh`, 21968 lines, 1378467 bytes, sha256
  `a43dc9d673e3814ab3105b8a52708bc8969273bf09066a6f3147d5d91fb45923`.
- Single-file parent source: `talma_l1/src/compiler.talma`, 12282 lines, 632261
  bytes, sha256
  `4d121a765538c69120980e16842d1b6b9c44c8811eff9f70e9a830d47bb0ef7b`.
- Approved arc proposal: `talma_compiler/ARC-PROPOSAL.md`, sha256
  `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`;
  read-only. Ladder amendment: `talma_compiler/ARC-AMENDMENT.md`, sha256
  `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16`.
  Closure record: `talma_compiler/ARC-CLOSURE.md`.
- Old-root manifest: `talma_r1/test/old_roots_manifest.tsv`, 33 entries;
  frozen prerequisite records: 11 hashes; model corpus:
  `bash talma_strings/model/run.sh` exits 0 with 6 `PASS` lines and 3
  rule-dropped faults. Pinned prerequisite root: five prototype modules plus
  `README.md` under `talma_prereqs/lib/std/pre/`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `Python 3.14.11`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`. Compile
  commands use `ulimit -c 0; ulimit -v 4000000; timeout 60`.
- Gate artifacts: `talma_x7/check-step.sh`, mode 755, `bash -n` exit 0;
  `talma_x7/test/x7_check.py` and `talma_x7/test/ci_policy.py` executable.

## Frozen file hashes

`talma_x7/X7_HASHES` has 30 rows (`X7_HASHES rows=30`) and pins
`talma_compiler/ARC-AMENDMENT.md`, `talma_compiler/ARC-PROPOSAL.md`,
`talma_compiler/ARC-CLOSURE.md`, `talma_x7/PROPOSAL.md`,
`talma_x7/FREEZE_READINESS.md`, `talma_x7/check-step.sh`,
`talma_x7/src/compiler.talma`, the eighteen `talma_x7/lib/cmp/*.talma`
modules, `talma_x7/frozen.clif`, `talma_x7/test/x7_check.py`,
`talma_x7/test/ci_policy.py`, `talma_x7/test/module_manifest.tsv`, and
`talma_x7/test/expected_module_forms.tsv`. `talma_x7/X7_HASHES` is
self-pinning-exempt: its own sha256 row is absent.
`talma_x7/FREEZE_READINESS.md` is pinned by `X7_HASHES` (`pinned by \`X7_HASHES\``);
its own hash row lives in `X7_HASHES` because a file cannot contain its own
sha256 row, and this table records exact rows for every other pinned file.
X7a checks the row count and X7f checks every `X7_HASHES` row against the tree
and requires the exact row in this table for every pinned file except
`FREEZE_READINESS.md`.

<!--X7_PIN_TABLE_START-->
| `talma_compiler/ARC-AMENDMENT.md` | `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16` |
| `talma_compiler/ARC-CLOSURE.md` | `9d5b4475d956219fdaf7bceba1b1d17bc79683366066a37436d42594353fe015` |
| `talma_compiler/ARC-PROPOSAL.md` | `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` |
| `talma_x7/PROPOSAL.md` | `f8ca5e8f26d6a3439eadbd1efdf304282efdeefd6a5835989d4cf126b6c78130` |
| `talma_x7/check-step.sh` | `bd42e4252ec8237459bae869398b68b33d7e61fcc9eb1406d70d7eb029cdee97` |
| `talma_x7/frozen.clif` | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` |
| `talma_x7/lib/cmp/base.talma` | `0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f` |
| `talma_x7/lib/cmp/borrow.talma` | `4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90` |
| `talma_x7/lib/cmp/bytes.talma` | `0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610` |
| `talma_x7/lib/cmp/data.talma` | `a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2` |
| `talma_x7/lib/cmp/diag.talma` | `b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f` |
| `talma_x7/lib/cmp/elab.talma` | `87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb` |
| `talma_x7/lib/cmp/emit.talma` | `04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99` |
| `talma_x7/lib/cmp/lexer.talma` | `df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1` |
| `talma_x7/lib/cmp/loader.talma` | `eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71` |
| `talma_x7/lib/cmp/mono.talma` | `3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072` |
| `talma_x7/lib/cmp/names.talma` | `67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6` |
| `talma_x7/lib/cmp/parser.talma` | `e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a` |
| `talma_x7/lib/cmp/prelude.talma` | `5ea7604eed1437ce28c45c849a014df4bb4a882433f37b745c0ae149edee25ba` |
| `talma_x7/lib/cmp/rc.talma` | `2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a` |
| `talma_x7/lib/cmp/reuse.talma` | `76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96` |
| `talma_x7/lib/cmp/typecheck.talma` | `255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39` |
| `talma_x7/lib/cmp/types.talma` | `2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f` |
| `talma_x7/lib/cmp/unroll.talma` | `4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986` |
| `talma_x7/src/compiler.talma` | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| `talma_x7/test/ci_policy.py` | `622647f8a70926d81d77c4477ce68bbccdd1714532a006c3f9b67fda97226ef7` |
| `talma_x7/test/expected_module_forms.tsv` | `92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8` |
| `talma_x7/test/module_manifest.tsv` | `864b009e7a297a264a9e913aea83cd9d1f3ee3d0ac37004ed13ba7dd12f7a8d8` |
| `talma_x7/test/x7_check.py` | `7adf809d347537bf226dc2fda09da9cdd664bbd48b0c6e5a99055f41805a7f35` |
<!--X7_PIN_TABLE_END-->

## Copy identity and partition evidence

`(measured)` `cmp -s` exits 0 for all nineteen source files and `frozen.clif`
against their `talma_x6` counterparts; the sha256 values equal x6. The
nineteen files hold 1234 parent non-extern forms verbatim once and 10 parent
externs as 19 byte-identical copies; the manifest has 19 rows (18 `cmp/*` rows
with tier `talma_x7`, root tier `root`), ranks `0:2,1:2,2:5,3:5,4:4,root:5`;
`expected_module_forms.tsv` is byte-identical to x6 (1344 lines = 1 header +
99 `module_form` + 10 `extern` + 1234 `form`, sha256
`92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8`).
Form counts per file are unchanged from x6: `cmp/base` 26, `cmp/bytes` 340,
`cmp/types` 71, `cmp/diag` 7, `cmp/names` 22, `cmp/lexer` 37, `cmp/unroll` 16,
`cmp/borrow` 29, `cmp/emit` 172, `cmp/parser` 11, `cmp/data` 35, `cmp/prelude`
47, `cmp/mono` 95, `cmp/reuse` 35, `cmp/typecheck` 18, `cmp/elab` 62, `cmp/rc`
51, `cmp/loader` 159, root 1.

`(measured)` `python3 talma_x7/test/x7_check.py --root .` reports:

```
X7 COPY IDENTITY OK: 19 source files + frozen.clif byte-identical to talma_x6 (20/20)
X7 CHECK OK: <root>/talma_x7/test/module_manifest.tsv (18 cmp modules + root, ranks 0:2,1:2,2:5,3:5,4:4,root:5, 0 cycles, parent forms=1244 verbatim=1234 externs=10, module forms=99, exports exact, no std imports)
X7 CLOSURE CHECK OK: <root>/talma_compiler/ARC-CLOSURE.md (9 sections, 8 tiers, 19 modules, 25 findings, 8 closure criteria)
```

## Seed, symbols, and old-tier reproduction

- `(measured)` Seed: 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`;
  delta from x6 seed 1232448 bytes is 0.
- `(measured)` File-root chain `P -> clif_A -> A -> clif_B -> B -> clif_C` (P
  from `talma_x6/frozen.clif`, `-I talma_x7/lib`) gives `clif_A == clif_B`
  (gate (5) signal expected `same` for the byte-identical copy) and
  `clif_B == clif_C` (gate (8) hard fixed point); `B -I talma_x7/lib
  talma_x7/src/compiler.talma` equals `talma_x7/frozen.clif`,
  `talma_x6/frozen.clif`, and `talma_x5/frozen.clif` (self-reproduction).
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
- `(measured)` 18/18 old-tier reproductions reproduce their seeds: the 12
  adjacent old single-file tiers (o5, o6, r1-r8, r10, x1), l1, and the x2, x3,
  x4, x5, and x6 modular frozen trees.

## Gate adaptation

Compared with `talma_x6/check-step.sh` (21968 lines, 1378467 bytes, sha256
`a43dc9d673e3814ab3105b8a52708bc8969273bf09066a6f3147d5d91fb45923`),
`talma_x7/check-step.sh` keeps all inherited assertions, old-root lists,
model-corpus call, fixtures, and fixed-point checks; gate (5) reports `same`
for the byte-identical copy and gate (8) is the hard `clif_B == clif_C` fixed
point. Changes:

1. Header/chain: `SRC` and `LIB` point at `talma_x7`, `PARENT_FROZEN` points
   at `talma_x6/frozen.clif`; frozen `X2*`-`X6*` variables stay pointed at
   x2-x6; `X7*` variables name the root, 18 modules, seed, test dir, and CI;
   the banner is
   `talma_x7 step check (closure record tier byte-identical copy: bootstrap from talma_x6/frozen.clif)`;
   labeled steps name P (x6) from `talma_x6/frozen.clif`, x7 root emit, A/B
   (x7), and `same (EXPECTED for x7 — the byte-identical copy keeps the parent
   x6 emit path unchanged; parent x6 and child x7 emit the same clif)` or
   `changed x6 emit path`.
2. Seed comparisons and shared emits: all 49 literal current-seed `cmp -s`
   lines retarget to `talma_x7/frozen.clif`; the 18 inherited current-source
   self-emits compare the shared `$SCRATCH/x7_self.clif`; current-source fault
   compiles use `-I talma_x7/lib`; x2/x3/x4/x5/x6 tree reproductions are cached
   once each; x7 self-reproduction is added in X7a; 18/18 reproductions.
3. Module forms: 56 `top-level use/export` token lines remain; 19 inherited
   current-tree module-form scan sites (plus X7a) call the cached
   `x7_module_forms_ok` over root plus 18 modules against
   `talma_x7/test/expected_module_forms.tsv`; scratch-tree calls run fresh;
   `$X7ALL` concatenates root plus 18 modules in manifest order; M1i
   injected-use arm targets a scratch x7 module.
4. Sed fault arms and helpers: the 42 current-source sed arms map as in the
   x6 table (7 root arms, 34 module arms, `m1_fault_comp` on
   `$X7SRC_LOADER`); 23 frozen-source sed lines, 67 fault-helper lines (44
   `s1faultcomp` + 23 `m1_fault_comp`), 14 inherited doc/CI seed grep lines
   remain; stale-gate sed arms are 19 (16 inherited plus X5f, X6f, X7f).
   `x7_tree_with_mutated`/`s1faultcomp`/`m1_fault_comp` copy the 19-file tree,
   assert match-nonempty, build the fault compiler from P (x6 seed) in
   file-root mode with `-I <scratch>/lib`, and require compile/assemble/link
   success; the content-keyed fault-compiler cache key includes builder/P
   binary hash, target path, original content hash, and mutated content hash;
   exact-key hits only; runtime and fault outcomes are never cached.
5. Inherited blocks: X2, L1, X1, R10, and older checks stay green against
   frozen artifacts; X3a-X3e use frozen x3 artifacts; X4a-X4e use frozen x4
   artifacts; X5a-X5e use frozen x5 artifacts; X6a-X6f use frozen x6
   artifacts, the x6 validator, and the four X6d loader arms; each block's
   docs/CI checks are retargeted to current x7 docs while retaining its own
   pins.
6. Appended X7a-X7f block: file list and closure presence, copy identity
   20/20, seed/source/module checks, fixed point, self-reproduction, 18/18
   reproductions, module-form helper faults, X7_HASHES rows=30; parent x6
   file-root bootstrap and behavior fixtures; validator positive and 31
   manifest/tree/copy mutation arms; closure validator positive and 32
   closure-record fire-on-fault mutations; before-failing x6 arms; docs, CI
   policy, old-root hashes, frozen records, gate facts r10-x6, header/step
   assertions with x6-header negative, closure and forbidden-token checks.

Falsifier for the gate adaptation: an inherited assertion is weakened,
skipped, or deleted; a mutation matches nothing; a fault compiler build or
link failure is accepted as the fixture fault; an injected module form or
closure mutation passes; a pinned hash differs; or the gate carries a
wall-clock timing assertion or a non-comment `STATE.md` assertion.

## CI timeout decision and measurement

`(derived)` The `.github/workflows/ci.yml` `check` `timeout-minutes` stays
`from 15 to 20`; `platform-arm64` stays at 15, with the measured spread
`9m20s`-`14m20s` plus x6 `9m20s`, `9m52s`, `13m24s` and post-merge `12m44s`,
`13m31s`; `platform-arm64` measured `1m44s`-`2m49s`. The `14m00s` warning
reference stays a warning/reporting threshold, not a reason to weaken
assertions. The gate remains correctness-only with no wall-clock timing
assertion. Falsifier: `check` exceeds 20 minutes, any assertion is
dropped/skipped/weakened to fit, or `timeout-minutes` changes beyond 20 for
`check` or 15 for `platform-arm64`.

`(measured)` Local gate evidence: the x6 recorded confirmation run in
`talma_x6/FREEZE_READINESS.md` reports `real 260.93`, `user 323.13`,
`sys 25.14` seconds. The x7 confirmation run exited 0 with final line
`all checks passed (.clif size: 1232448 bytes)` and reported `real 249.55`,
`user 309.75`, `sys 22.23` seconds, a -11.38s real difference from the x6
recorded confirmation run. The x7 trace-instrumented scratch run (timestamps
wrapped around the existing `step`/`ok` functions and fault-helper calls in a
scratch copy; no timing code committed) exited 0 with the same final line and
reported `real 250.84`, `user 310.86`, `sys 22.23` seconds, with 313 recorded
phase entries and phase sum 258.136s.

Top phases by elapsed time (unique labels, summed across repeated arm calls):

| phase | seconds | calls |
|---|---:|---:|
| (O5b) assembler target selection, parent before-failing, default preservation, fault | 32.042 | 1 |
| (R7c) caged deep-stack matrix, instruments, Valgrind, nested ADT observation | 18.455 | 1 |
| (W5) build_fmt_s4/format_ops equality, raw control, interposer; i64-min branch fault fails | 15.410 | 1 |
| (X6d) loader-discriminating self-host fixed-point arms with positive controls | 13.898 | 4 |
| (X7c) validator positive and manifest/tree/copy fire-on-fault mutation arms | 4.761 | 1 |
| (R5c) prototypes, preflight, proxy equality, interposer/Valgrind, T18 control | 4.723 | 1 |
| (X6c) validator positive and manifest/tree/copy fire-on-fault mutation arms | 4.649 | 1 |
| (O4b) matrices, forced dir errors, heap, Stat drop, Valgrind, fire-on-fault arms | 4.212 | 1 |
| (X5c) validator positive and manifest/tree fire-on-fault mutation arms | 4.016 | 1 |
| (X5d) fire-on-fault: extracted-module compiler fault and module-boundary loader arms | 3.798 | 1 |
| (X2c) validator positive and manifest/tree fire-on-fault mutation arms | 3.454 | 1 |
| (R6c) view/boundary fixtures, traps, interposer, Valgrind, pre_root | 3.312 | 1 |

`(measured)` Fault-helper counts on the trace run: 66 actual `s1faultcomp`
calls, 63 builds and 3 exact-key cache hits; 23 `m1_fault_comp` invocations
(all build through `s1faultcomp`). Every call still runs its match-nonempty
check and its arm assertion. The X6d loader arm fault compilers are fresh
separate builds (not cached across distinct mutations). This preserves the
inherited 66/63/3 helper behavior plus the x6 arm builds. No inherited
assertion, fixture, threshold, or count was deleted, skipped, or weakened;
no timing assertion was added. The gate is correctness-only; these local
durations are not a performance claim. CI on PR #60 head `5826138327df58360f83ca131ea55b599b94d698`:
`check` success `2026-12-21T03:17:18Z`-`2026-12-21T03:29:33Z` (`12m15s`,
within the 20-minute timeout); `platform-arm64` success
`2026-12-21T03:17:16Z`-`2026-12-21T03:20:00Z` (`2m44s`, within the 15-minute
timeout).

## Carried notes and tracked findings

- Approved `talma_compiler/ARC-PROPOSAL.md` and the ladder amendment
  `talma_compiler/ARC-AMENDMENT.md` stay read-only and byte-identical.
- Carried open findings from `talma_prereqs/ARC-CLOSURE.md` and earlier tier
  records are not deleted or changed; `talma_r9` remains skipped; no new
  `.talma` is added under `talma_prereqs/lib/`. The closure record section 7
  carries every finding, including CI duration variance, the proposed DAG
  guard, loader scaling, the post-merge ledger status of x7, and closure
  consistency.
- No performance claim is made; the tier adds no runtime benchmark row and
  the gate carries no timing assertion.
- `talma_x7` is a byte-identical source and seed copy tier; the discriminator
  is the closure record, the x7 validator and records and gate, the four x6
  loader arms, and the manifest tier `talma_x7`, not source bytes.
- `talma_x7/check-step.sh` stays within the 20-minute CI timeout with the
  measured local/CI durations recorded above; no assertion was deleted,
  skipped, or weakened.
