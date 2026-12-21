# talma_d1 freeze-readiness: phase-1 item-4 surface decision tier

Built from `talma_x7/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, and x2-x7 gates, the model corpus, old-root hashes, frozen
records, and fixed points stay green on the x86_64 host. This is the as-built
record for `talma_d1/PROPOSAL.md`, the decision record
`talma_surface/SURFACE-DECISION.md`, and the D1a-D1f gate arms. The tier
copies all nineteen x7 source files and `talma_x7/frozen.clif` byte-identically,
changes no compiler source or seed, adds the decision record, the d1 validator,
four representative shape fixtures, and the D1 gate arms, and makes no
performance claim. `STATE.md` is merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `6c2e8ce54efb02b7804507d31ea247e57336beb9` on `main`, clean
  tree; no `talma_d1/` and no `talma_surface/` existed.
- Parent tier `talma_x7`: root `talma_x7/src/compiler.talma`, 96 lines, 5164
  bytes, sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; eighteen
  modules under `talma_x7/lib/cmp/`; seed `talma_x7/frozen.clif` 1232448
  bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; gate
  `talma_x7/check-step.sh`, 22850 lines, 1443773 bytes, sha256
  `bd42e4252ec8237459bae869398b68b33d7e61fcc9eb1406d70d7eb029cdee97`.
- Frozen compiler records (read-only): `talma_compiler/ARC-PROPOSAL.md`, sha256
  `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`;
  `talma_compiler/ARC-AMENDMENT.md`, sha256
  `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16`;
  `talma_compiler/ARC-CLOSURE.md`, sha256
  `9d5b4475d956219fdaf7bceba1b1d17bc79683366066a37436d42594353fe015`.
- Old-root manifest: `talma_r1/test/old_roots_manifest.tsv`, 33 entries;
  frozen prerequisite records: 11 hashes; model corpus:
  `bash talma_strings/model/run.sh` exits 0 with 6 `PASS` lines and 3
  rule-dropped faults. Pinned prerequisite root: five prototype modules plus
  `README.md` under `talma_prereqs/lib/std/pre/`.
- Baseline `.talma` counts at `6c2e8ce`: 1280 `.talma` files, 856579 lines,
  42637105 bytes, 94667 top-level forms (`git ls-tree -r --name-only 6c2e8ce`
  plus per-file `git show 6c2e8ce:<path>` counts and the top-level form scan);
  compiler tree 19 files, 1234 parent forms, 99 module forms, 10 extern copies.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `Python 3.14.11`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`. Compile
  commands use `ulimit -c 0; ulimit -v 4000000; timeout 60`.
- Gate artifacts: `talma_d1/check-step.sh`, mode 755, `bash -n` exit 0;
  `talma_d1/test/d1_check.py` and `talma_d1/test/ci_policy.py` executable.

## Frozen file hashes

`talma_d1/D1_HASHES` has 35 rows (`D1_HASHES rows=35`) and pins
`talma_compiler/ARC-AMENDMENT.md`, `talma_compiler/ARC-PROPOSAL.md`,
`talma_compiler/ARC-CLOSURE.md`, `talma_surface/SURFACE-DECISION.md`,
`talma_d1/PROPOSAL.md`, `talma_d1/FREEZE_READINESS.md`,
`talma_d1/check-step.sh`, `talma_d1/src/compiler.talma`, the eighteen
`talma_d1/lib/cmp/*.talma` modules, `talma_d1/frozen.clif`,
`talma_d1/test/d1_check.py`, `talma_d1/test/ci_policy.py`,
`talma_d1/test/module_manifest.tsv`,
`talma_d1/test/expected_module_forms.tsv`, and the four
`talma_d1/test/shapes/*_shape.talma` fixtures. `talma_d1/D1_HASHES` is
self-pinning-exempt: its own sha256 row is absent.
`talma_d1/FREEZE_READINESS.md` is pinned by `D1_HASHES` (`pinned by \`D1_HASHES\``);
its own hash row lives in `D1_HASHES` because a file cannot contain its own
sha256 row, and this table records exact rows for every other pinned file.
D1a checks the row count and D1f checks every `D1_HASHES` row against the tree
and requires the exact row in this table for every pinned file except
`FREEZE_READINESS.md`.

<!--D1_PIN_TABLE_START-->
| `talma_compiler/ARC-AMENDMENT.md` | `e34ad7bf9ff378019beef3a7519857dbfc050b7b4d6411b627c6ff337d15de16` |
| `talma_compiler/ARC-CLOSURE.md` | `9d5b4475d956219fdaf7bceba1b1d17bc79683366066a37436d42594353fe015` |
| `talma_compiler/ARC-PROPOSAL.md` | `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` |
| `talma_d1/PROPOSAL.md` | `1ee5d9bfed815a149d540afc8ac4cf7282c8c2a85c8ae98fee182a7ab4ca6c1b` |
| `talma_d1/check-step.sh` | `89cd86bb5f4dd08688be27db1750943c08f355116b991f555bafb41a09bf72d5` |
| `talma_d1/frozen.clif` | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` |
| `talma_d1/lib/cmp/base.talma` | `0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f` |
| `talma_d1/lib/cmp/borrow.talma` | `4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90` |
| `talma_d1/lib/cmp/bytes.talma` | `0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610` |
| `talma_d1/lib/cmp/data.talma` | `a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2` |
| `talma_d1/lib/cmp/diag.talma` | `b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f` |
| `talma_d1/lib/cmp/elab.talma` | `87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb` |
| `talma_d1/lib/cmp/emit.talma` | `04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99` |
| `talma_d1/lib/cmp/lexer.talma` | `df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1` |
| `talma_d1/lib/cmp/loader.talma` | `eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71` |
| `talma_d1/lib/cmp/mono.talma` | `3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072` |
| `talma_d1/lib/cmp/names.talma` | `67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6` |
| `talma_d1/lib/cmp/parser.talma` | `e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a` |
| `talma_d1/lib/cmp/prelude.talma` | `5ea7604eed1437ce28c45c849a014df4bb4a882433f37b745c0ae149edee25ba` |
| `talma_d1/lib/cmp/rc.talma` | `2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a` |
| `talma_d1/lib/cmp/reuse.talma` | `76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96` |
| `talma_d1/lib/cmp/typecheck.talma` | `255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39` |
| `talma_d1/lib/cmp/types.talma` | `2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f` |
| `talma_d1/lib/cmp/unroll.talma` | `4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986` |
| `talma_d1/src/compiler.talma` | `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` |
| `talma_d1/test/ci_policy.py` | `139814e403e88ed761d2e89a1313db7f6aaba8b59ee8d06462562bf5b089120d` |
| `talma_d1/test/d1_check.py` | `d1becd348d8c568bc58490208833101433e947fc129afe0061dfd8fb2ad6fcdf` |
| `talma_d1/test/expected_module_forms.tsv` | `92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8` |
| `talma_d1/test/module_manifest.tsv` | `418af69f585280ac651ae63ad07456742ca0988382da59cdc3ab95c23e6c2f52` |
| `talma_d1/test/shapes/bdu_shape.talma` | `dc0a190e964b2c94cf6746c95b727ed451cae851ac92be8b99495e0c0086c7bd` |
| `talma_d1/test/shapes/bfd_shape.talma` | `2ecfc59457c32f64706b6ae218ab5cadb9b28d38ec18d09b14d3ff4f20c4ff73` |
| `talma_d1/test/shapes/bgrep_shape.talma` | `240e07c506bb5044c6bb2ffca6cdaf06412937745b1715091ca181643b86b90a` |
| `talma_d1/test/shapes/bjq_shape.talma` | `28a8235ad6a541d12d4cf81685b6bc51555dcf5d61f15bdd5a9058eb315338f9` |
| `talma_surface/SURFACE-DECISION.md` | `2b90936eafc0870589c274293d94d493432205b8d1c811b80db6f90f01954993` |
<!--D1_PIN_TABLE_END-->

## Copy identity, decision, and partition evidence

`(measured)` `cmp -s` exits 0 for all nineteen source files and `frozen.clif`
against their `talma_x7` counterparts; the sha256 values equal x7. The nineteen
files hold 1234 parent non-extern forms verbatim once and 10 parent externs as
19 byte-identical copies; the manifest has 19 rows (18 `cmp/*` rows with tier
`talma_d1`, root tier `root`), ranks `0:2,1:2,2:5,3:5,4:4,root:5`;
`expected_module_forms.tsv` is byte-identical to x7 (1344 lines = 1 header +
99 `module_form` + 10 `extern` + 1234 `form`, sha256
`92e61129cdf105c5300f859686dc5a938324dff93117607fd3d2a795250da8b8`).

`(measured)` `python3 talma_d1/test/d1_check.py --root .` reports:

```
D1 COPY IDENTITY OK: 19 source files + frozen.clif byte-identical to talma_x7 (20/20)
D1 DECISION CHECK OK: <root>/talma_surface/SURFACE-DECISION.md (7 sections, 4 shapes, 7 tradeoffs)
D1 CHECK OK: <root>/talma_d1/test/module_manifest.tsv (18 cmp modules + root, ranks 0:2,1:2,2:5,3:5,4:4,root:5, 0 cycles, parent forms=1244 verbatim=1234 externs=10, module forms=99, exports exact, no std imports)
```

`(measured)` The decision record `talma_surface/SURFACE-DECISION.md` has the
seven required sections, the explicit decision `**Decision:** keep
s-expressions for the first tools`, the four tool shapes (`bdu`, `bjq`, `bfd`,
`bgrep`) with committed fixtures and exact outputs, illustrative
non-compiling brace sketches, the seven tradeoff dimensions with falsifiers,
the baseline migration counts and command, the conditional implementation
path, revisit triggers, and the plan pointer and non-claims.

## Representative shape fixtures

`(measured)` Four committed s-expression fixtures compile with the d1 B
compiler under `ulimit -c 0; ulimit -v 4000000; timeout 60`, assemble, link,
and run exit 0 with exact outputs:

| tool | fixture | exact output | lines | bytes | forms | `(` | `)` | tokens |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `bdu` | `talma_d1/test/shapes/bdu_shape.talma` | `BDU_SHAPE entries=3 total=22 max=12` | 88 | 2860 | 19 | 177 | 177 | 716 |
| `bjq` | `talma_d1/test/shapes/bjq_shape.talma` | `BJQ_SHAPE ints=2 sum=12 strs=1 chars=2` | 112 | 3926 | 20 | 244 | 244 | 980 |
| `bfd` | `talma_d1/test/shapes/bfd_shape.talma` | `BFD_SHAPE ok=1 errs=1 total=7 code=6` | 87 | 3184 | 19 | 193 | 193 | 789 |
| `bgrep` | `talma_d1/test/shapes/bgrep_shape.talma` | `BGREP_SHAPE lines=2 hits=5 bytes=15 sum=1477` | 93 | 3796 | 18 | 202 | 202 | 850 |

The fixtures use existing compiler/stdlib/platform capabilities only, declare
`(extern "malloc" ((size i64)) ptr)` in each data root, keep roots separate,
and implement no item 5 library, filesystem traversal, JSON parser/serializer,
regex, glob, or phase-2 tool. The decision record carries the measured counts
and D1b/D1d verify the outputs and counts.

## Seed, symbols, and old-tier reproduction

- `(measured)` Seed: 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`;
  delta from x7 seed 1232448 bytes is 0.
- `(measured)` File-root chain `P -> clif_A -> A -> clif_B -> B -> clif_C` (P
  from `talma_x7/frozen.clif`, `-I talma_d1/lib`) gives `clif_A == clif_B`
  (gate (5) signal expected `same` for the byte-identical copy) and
  `clif_B == clif_C` (gate (8) hard fixed point); `B -I talma_d1/lib
  talma_d1/src/compiler.talma` equals `talma_d1/frozen.clif` and
  `talma_x7/frozen.clif` (self-reproduction).
- `(measured)` Emitted declarations: 1133 `^function %` lines and 1134
  `function %` occurrences; one `%main(`; zero `^;@target ` lines; zero
  checked prelude/marker functions; 881 `^function %D$$` source-defn
  declarations with the recorded per-module distribution, `D$$cmp_2floader$$`
  present, and root-mangled absent.
- `(measured)` 19/19 old-tier reproductions reproduce their seeds: the 12
  adjacent old single-file tiers (o5, o6, r1-r8, r10, x1), l1, and the x2, x3,
  x4, x5, x6, and x7 modular frozen trees.

## Gate adaptation

Compared with `talma_x7/check-step.sh` (22850 lines, 1443773 bytes, sha256
`bd42e4252ec8237459bae869398b68b33d7e61fcc9eb1406d70d7eb029cdee97`),
`talma_d1/check-step.sh` keeps all inherited assertions, old-root lists,
model-corpus call, fixtures, and fixed-point checks; gate (5) reports `same`
for the byte-identical copy and gate (8) is the hard `clif_B == clif_C` fixed
point. Changes:

1. Header/chain: `SRC` and `LIB` point at `talma_d1`, `PARENT_FROZEN` points
   at `talma_x7/frozen.clif`; frozen `X2*`-`X7*` variables stay pointed at
   x2-x7; `D1*` variables name the root, 18 modules, seed, test dir, and CI;
   the banner is `talma_d1 step check (surface decision tier byte-identical
   copy: bootstrap from talma_x7/frozen.clif)`; labeled steps name P (x7) from
   `talma_x7/frozen.clif`, d1 root emit, A/B (d1), and `same (EXPECTED for d1
   — the byte-identical copy keeps the parent x7 emit path unchanged; parent
   x7 and child d1 emit the same clif)` or `changed x7 emit path`.
2. Seed comparisons and shared emits: all 49 literal current-seed `cmp -s`
   lines retarget to `talma_d1/frozen.clif`; the 18 inherited current-source
   self-emits compare the shared `$SCRATCH/d1_self.clif`; current-source fault
   compiles use `-I talma_d1/lib`; x2/x3/x4/x5/x6/x7 tree reproductions are
   cached once each; d1 self-reproduction is added in D1a; 19/19 reproductions.
3. Module forms: 56 `top-level use/export` token lines remain; 19 inherited
   current-tree module-form scan sites plus D1a call the cached
   `d1_module_forms_ok` over root plus 18 modules against
   `talma_d1/test/expected_module_forms.tsv`; scratch-tree calls run fresh;
   `$D1ALL` concatenates root plus 18 modules in manifest order; M1i
   injected-use arm targets a scratch d1 module.
4. Sed fault arms and helpers: the 42 current-source sed arms map as in the
   x7 table (7 root arms, 34 module arms, `m1_fault_comp` on
   `$D1SRC_LOADER`); 23 frozen-source sed lines, 67 fault-helper lines (44
   `s1faultcomp` + 23 `m1_fault_comp`), 14 inherited doc/CI seed grep lines
   remain; stale-gate sed arms are 20 (16 inherited plus X5f, X6f, X7f, D1f).
   `d1_tree_with_mutated`/`s1faultcomp`/`m1_fault_comp` copy the 19-file tree,
   assert match-nonempty, build the fault compiler from P (x7 seed) in
   file-root mode with `-I <scratch>/lib`, and require compile/assemble/link
   success; the content-keyed fault-compiler cache key includes builder/P
   binary hash, target path, original content hash, and mutated content hash;
   exact-key hits only; runtime and fault outcomes are never cached.
5. Inherited blocks: X2, L1, X1, R10, and older checks stay green against
   frozen artifacts; X3a-X3e use frozen x3 artifacts; X4a-X4e use frozen x4
   artifacts; X5a-X5e use frozen x5 artifacts; X6a-X6f use frozen x6
   artifacts, the x6 validator, and the four X6d loader arms; X7a-X7e use
   frozen x7 artifacts, the x7 validator, and the x7 closure record; each
   block's docs/CI checks are retargeted to current d1 docs while retaining
   its own pins.
6. Appended D1a-D1f block: file list and decision presence, copy identity
   20/20, seed/source/module checks, fixed point, self-reproduction, 19/19
   reproductions, module-form helper faults, `D1_HASHES rows=35`; parent x7
   file-root bootstrap, d1 behavior fixtures, four shape fixture outputs and
   counts; validator positive and 34 manifest/tree/copy mutation arms;
   decision validator positive and 45 decision-record fire-on-fault mutations;
   before-failing x7 arms; docs including the README structure guard (one
   `## Build and run` heading and one x7 records fragment) with a positive
   control and duplicated-heading/duplicated-fragment fire-on-fault arms, CI
   policy, old-root hashes, frozen records, gate facts r10-x7, header/step
   assertions with x7-header negative, decision non-claims, and
   forbidden-token checks.

Falsifier for the gate adaptation: an inherited assertion is weakened,
skipped, or deleted; a mutation matches nothing; a fault compiler build or
link failure is accepted as the fixture fault; a shape output/count differs
from the decision record; a decision mutation passes; a pinned hash differs;
or the gate carries a wall-clock timing assertion or a non-comment `STATE.md`
assertion.

## CI timeout decision and measurement

`(derived)` The `.github/workflows/ci.yml` `check` `timeout-minutes` stays
`from 15 to 20`; `platform-arm64` stays at 15, with the measured spread
`9m20s`-`14m20s` plus x6 `9m20s`, `9m52s`, `13m24s`, post-merge `12m44s`,
`13m31s`, and x7 `12m15s`; `platform-arm64` measured `1m44s`-`2m49s`. The
`14m00s` warning reference stays a warning/reporting threshold, not a reason
to weaken assertions. The gate remains correctness-only with no wall-clock
timing assertion. Falsifier: `check` exceeds 20 minutes, any assertion is
dropped/skipped/weakened to fit, or `timeout-minutes` changes beyond 20 for
`check` or 15 for `platform-arm64`.

`(measured)` Local gate evidence: `bash talma_d1/check-step.sh` exited 0 with
final line `all checks passed (.clif size: 1232448 bytes)` and reported
`real 259.48`, `user 318.96`, `sys 23.27` seconds (`/usr/bin/time -p`). A
trace-instrumented scratch run (timestamps wrapped around the existing
`step`/`ok` functions and fault-helper calls in a scratch copy; no timing code
committed) exited 0 with the same final line and reported `real 264.19`,
`user 322.80`, `sys 24.08` seconds, with 325 recorded phase entries and phase
sum 261.645s.

Top phases by elapsed time (unique labels, summed across repeated arm calls):

| phase | seconds | calls |
|---|---:|---:|
| (O5b) assembler target selection, parent before-failing, default preservation, fault | 32.070 | 1 |
| (R7c) caged deep-stack matrix, instruments, Valgrind, nested ADT observation | 18.451 | 1 |
| (W5) build_fmt_s4/format_ops equality, raw control, interposer; i64-min branch fault fails | 15.348 | 1 |
| (D1c) validator positive and manifest/tree/copy fire-on-fault mutation arms | 5.166 | 1 |
| (X6d) loader-discriminating self-host fixed-point arms with positive controls | 4.895 | 1 |
| (X7c) validator positive and manifest/tree/copy fire-on-fault mutation arms | 4.773 | 1 |
| (R5c) prototypes, preflight, proxy equality, interposer/Valgrind, T18 control | 4.642 | 1 |
| (X6c) validator positive and manifest/tree/copy fire-on-fault mutation arms | 4.642 | 1 |
| (O4b) matrices, forced dir errors, heap, Stat drop, Valgrind, fire-on-fault arms | 4.215 | 1 |
| (X5c) validator positive and manifest/tree fire-on-fault mutation arms | 4.009 | 1 |
| (X5d) fire-on-fault: extracted-module compiler fault and module-boundary loader arms | 3.757 | 1 |
| (X2c) validator positive and manifest/tree fire-on-fault mutation arms | 3.409 | 1 |

`(measured)` Fault-helper counts on the trace run: 66 `s1faultcomp` calls, 63
builds and 3 exact-key cache hits; 23 `m1_fault_comp` invocations (all build
through `s1faultcomp`). Every call still runs its match-nonempty check and its
arm assertion. The inherited 66/63/3 helper behavior and the X6/X7 fault arms
are preserved; no inherited assertion, fixture, threshold, or count was
deleted, skipped, or weakened; no timing assertion was added. The gate is
correctness-only; these local durations are not a performance claim. CI on PR #61 head
`e1ec473b62e25f82e844f92ebb0ad82d04c86e70`: `check` success
`2026-12-21T04:36:18Z`-`2026-12-21T04:50:57Z` (`14m39s`, within the
20-minute timeout); `platform-arm64` success
`2026-12-21T04:36:15Z`-`2026-12-21T04:38:58Z` (`2m43s`, within the
15-minute timeout).

## Carried notes and tracked findings

- Approved `talma_compiler/ARC-PROPOSAL.md`, `talma_compiler/ARC-AMENDMENT.md`,
  and `talma_compiler/ARC-CLOSURE.md` stay read-only and byte-identical.
- Carried open findings from `talma_prereqs/ARC-CLOSURE.md` and earlier tier
  records are not deleted or changed; `talma_r9` remains skipped; no new
  `.talma` is added under `talma_prereqs/lib/`.
- No performance claim is made; the tier adds no runtime benchmark row and
  the gate carries no timing assertion.
- `talma_d1` is a byte-identical source and seed copy tier; the discriminator
  is the decision record `talma_surface/SURFACE-DECISION.md`, the d1 validator
  and records and gate, the four shape fixtures, and the manifest tier
  `talma_d1`, not source bytes.
- `talma_d1/check-step.sh` stays within the 20-minute CI timeout with the
  measured local/CI durations recorded above; no assertion was deleted,
  skipped, or weakened.
