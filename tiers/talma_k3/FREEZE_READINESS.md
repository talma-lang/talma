# talma_k3 freeze-readiness: literal, tuple, and F3 defect closure

Built from `tiers/talma_k2/frozen.clif`; inherited s1-s4, m1-m8, c1-c7,
o1-o6, r1-r10, x1, l1, x2-x7, d1, h1, h2, h3, k1, and k2 gates, the model
corpus, old-root hashes, frozen records, `D1_HASHES rows=35`, pins, and fixed
points stay green on the x86_64 host. This is the as-built record for
`current/PROPOSAL.md` and `current/FREEZE_READINESS.md`. The tier rotates
`talma_k2` to retained `tiers/talma_k2/`, changes the compiler sources
`current/lib/cmp/base.talma` and `current/lib/cmp/prelude.talma`, freezes the
new child seed, closes `F069`, `F077`, `F013`, and `F061`, and records the
parent-versus-child compiler benchmark delta in
`current/COMPILER_BENCHMARK.md`. Retained `talma_k1` and `talma_k2` gates and
the inherited `K1a`-`K1f` and `K2a`-`K2f` arms remain green; `STATE.md` is not
edited and no gate assertion reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit `8ed55ee3099a86f07c658baf4448fed63ee1d59c` on `main`, clean
  tree; `tiers/talma_k2/` did not exist; local `current/` was `talma_k2` with
  35 files; parent merge CI run `51156176570` was green (`check` 11m41s or
  701 s, `platform-arm64` 1m53s or 113 s) and ledger run `51156192005` was
  green on the docs-only fast path (6 s and 6 s). CI timeouts are 20 minutes
  for `check` with a 16-minute 80% ceiling and 15 minutes for
  `platform-arm64` with a 12-minute 80% ceiling.
- Parent tier `talma_k2`, retained copy at `tiers/talma_k2/` (35 files): parent
  seed `tiers/talma_k2/frozen.clif` 1266105 bytes, sha256
  `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`;
  parent source root sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`, 5164
  bytes; the nineteen compiler source files total 632428 bytes. Retained
  `tiers/talma_k1/` was a byte-identical copy of `tiers/talma_h3/` (copy
  identity 20/20, seed delta 0, 30 files, seed 1232448 bytes sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`), and
  retained `tiers/talma_h3/` has 29 files; retained `tiers/talma_h2/` has 28
  files and `tiers/talma_h1/` has 27 files.
- Current tier `talma_k3` at `current/` has 39 files. The two changed compiler
  sources are `current/lib/cmp/base.talma` (sha256
  `939ecc67a61d1e698836a9b9e5627572ac76d40962a971c6f5aa2dd27207e12c`) and
  `current/lib/cmp/prelude.talma` (sha256
  `756f1bc2e19041878bf24954e7a6ccf1d477f2cc2ca58706b2384e9a0195cbf0`);
  the other seventeen compiler source files, including
  `current/src/compiler.talma` (sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`), match
  retained `tiers/talma_k2/`.
- Child seed `current/frozen.clif`: 1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; delta
  +9326 bytes against the parent seed. Build chain: `clif_A` and `clif_B` are
  byte-identical (1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`), and
  `clif_C` equals `clif_B` (`cmp` exit 0). The child self-emit equals
  `current/frozen.clif` byte-for-byte. The retained `tiers/talma_k1/` baseline
  copy identity remains 20/20 against `tiers/talma_h3/` with seed delta 0.
- Committed baseline `benchmarks/compiler/RESULTS.md` is unchanged: self-compile
  median 0.665344 s, peak RSS 151192 KiB, interposer
  `malloc=3668348 free=55 live=3668293 requested_bytes=114703032`, seed
  equality `cmp` exit 0. Its provenance is verified against retained
  `tiers/talma_k1/frozen.clif` (1232448 bytes, sha256 85ee...) and
  `tiers/talma_k1/src/compiler.talma` (sha256 e357...), not mutable `current/`.
- Frozen closures `arcs/prereqs/ARC-CLOSURE.md` §7 (51 rows) and
  `arcs/compiler/ARC-CLOSURE.md` §7 (25 rows) stay unchanged;
  `docs/FINDINGS.md` has `rows=77` and `closure=1`.

## Rotation, copy identity, pins, and file list

`(measured)` `tiers/talma_k2/` is a byte-identical copy of baseline `current/`
(35 files, modes preserved): `cmp -s` exits 0 for all 35 files and every sha256
matches its pinned row below (copy identity 35/35). All 27 `tiers/talma_h1/`
files match pinned h1 (27/27), all 28 `tiers/talma_h2/` files match pinned h2
(28/28), all 29 `tiers/talma_h3/` files match pinned h3 (29/29), all 30
`tiers/talma_k1/` files match pinned k1 (30/30), and all 35 `tiers/talma_k2/`
files match pinned k2 (35/35); `D1_HASHES rows=35` and 32 `talma_d1` files stay
unchanged, the model corpus stays green, and old-root hashes stay unchanged.
The current file list is 39 files: the 35 carried files plus
`current/test/{f069_i64min,f077_tuple_no_malloc,f013_data_no_malloc,f061_raw_ptr_field}.talma`.
The historical 56 previous retained tiers count remains in retained records,
the retained `talma_k1` freeze had 30 files, and the retained `talma_k2`
freeze had 35 files. Falsifier: any extra or missing file, any pinned hash
change, or any seed byte change.

Pinned `tiers/talma_k2/` hashes:

```text
98d9075e7e07e15b6c2d4da5e7d17ec38e5d724ce3215f05846add5ad5536428  tiers/talma_k2/COMPILER_BENCHMARK.md
5fa568ea06ba1f3f9765dc334346da1f9d17cf7a649e07f3f98c43a88951bfa8  tiers/talma_k2/FREEZE_READINESS.md
1421ed2d723544c552b89a7bfdb972ac79a6bd9bdaf6f0370247dd3ab888d6c5  tiers/talma_k2/PROPOSAL.md
072d19b1f741f77a405d6626eb3e6cdd5fc83683f6bafcebb451af1df04cbc48  tiers/talma_k2/check-docs.sh
495aae16d5b4f232581b6f5fe2f3251ed8234a30010594b2c6acc65aabf293dc  tiers/talma_k2/check-step.sh
38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27  tiers/talma_k2/frozen.clif
0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f  tiers/talma_k2/lib/cmp/base.talma
5213d0ab10b96e4569b1c132713fbde1dca590ad2ea644be3aefe826409b7058  tiers/talma_k2/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k2/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k2/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k2/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k2/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k2/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k2/lib/cmp/lexer.talma
eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71  tiers/talma_k2/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k2/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k2/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k2/lib/cmp/parser.talma
5ea7604eed1437ce28c45c849a014df4bb4a882433f37b745c0ae149edee25ba  tiers/talma_k2/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k2/lib/cmp/rc.talma
0fc739ba14c91bb087d7a041875b512ef57aab7b071d5d30ca4bc1ffb179a538  tiers/talma_k2/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k2/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_k2/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k2/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k2/src/compiler.talma
e76c29087ebef81151c7326a681aff07fa45a450db004359be1a6d3676c3c6da  tiers/talma_k2/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k2/test/ci_policy.py
ed1ad7dc27786460c4d6ceed23a51817d7ea8733c7518d938238e057ef963ea2  tiers/talma_k2/test/closure_policy.py
d3e8b697a8bfa0cc3b42f9ca1978af73b9ad8cccbbefa71f59c5d346abac912e  tiers/talma_k2/test/compiler_benchmark_policy.py
f378a790ff873dc066d0f9dbac8645ad158ac3cb22bc75a026aa0fc284152642  tiers/talma_k2/test/docs_policy.py
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k2/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k2/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k2/test/f045_tail_builder.talma
f12132241708db27aefa671e33dee9f22043c39aa3f2ddca546f29aab68c94b3  tiers/talma_k2/test/findings_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k2/test/owned_diag_helper_param.talma
```

## Before-failing and after-passing evidence

`(measured)` Parent compiler `P` was built from
`tiers/talma_k2/frozen.clif` with `assembler/target/release/talma_assembler`
and `cc` under the 4 GB vmem and 60 s per-process caps. Child compiler `B` was
built from frozen `current/frozen.clif`. Fixtures were compiled with
`-I collections/lib -I stdlib/lib` and run under an `LD_PRELOAD`
malloc/free interposer (`MFL <malloc> <free> <live>`) and under
`valgrind-3.28.1 --leak-check=full --error-exitcode=99` on this x86_64 host.
Valgrind `3.28.1` was present on this host; on hosts without valgrind the K3
arms emit an explicit named `(K3 Valgrind skip)` host skip while interposer and
fire-on-fault checks stay enforced.

- `F069`: `current/test/f069_i64min.talma` (source-level i64 min and boundary
  neighbours i64 min, min+1, -10, -1, 0, 1, 10, i64 max; emitter and compiled
  program). Parent `P` compiles to 6597-byte CLIF whose first min literal is
  `-'..--).0-*(+,))+(0(` and `talma_assembler` exits 1 with `parse: 6:
  expected immediate 64-bit integer operand`. Child `B` emits exact
  `iconst.i64 -9223372036854775808` for the min literal and boundary
  constants, assembles, links, and the program exits 0; interposer `MFL 0 0 0`;
  Valgrind `ERROR SUMMARY: 0 errors from 0 contexts`. The lexer path
  (`lexAfterMinus`, `lexDec`, `lexIntFinish`) was audited and already yields
  i64 min through two's-complement accumulation; no lexer change was needed.
- `F077`: `current/test/f077_tuple_no_malloc.talma` (nested tuple/destructuring
  and `getField` element reads with no `malloc` extern). Parent `P` crashes
  compiling with exit 139 (segfault in `emitFnDecls`/`fnEntrySig` missing
  `malloc` function-table entry). Child `B` compiles, emits one `%malloc`
  declaration and `call fn0` allocation, assembles, and runs with output
  `F077 ok` and exit 0. Interposer `MFL 3 0 3`; Valgrind reports three 16-byte
  raw tuple scratch blocks definitely lost with no invalid read/write
  (`ERROR SUMMARY: 3 errors from 3 contexts`), which is unowned raw tuple
  scratch behavior and not part of the F077 no-malloc emit closure. Positive
  control: the same fixture with `(extern "malloc" ((size i64)) ptr)` prepended
  compiles through child `B` to one `%malloc` declaration and call, runs with
  output `F077 ok` and exit 0, with no duplicate-extern diagnostic. Parent
  control measured on the same explicit-`malloc` control compiled by `P` from
  `tiers/talma_k2/frozen.clif`: output `F077 ok`, interposer `MFL 3 0 3`, and
  Valgrind `definitely lost: 48 bytes in 3 blocks` with `ERROR SUMMARY: 3
  errors from 3 contexts`, the same observation as child `B`; the raw tuple
  scratch behavior is therefore unchanged from parent k2 and pre-exists the k3
  emit fix.
- `F013`: `current/test/f013_data_no_malloc.talma` (`(data Box (MkBox (v
  i64)))` constructor allocation, construction, and match with no `malloc`
  extern). Parent `P` crashes compiling with exit 139. Child `B` compiles,
  assembles, and runs with output `F013 ok` and exit 0; interposer `MFL 1 1 0`
  (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`); Valgrind `ERROR SUMMARY: 0
  errors from 0 contexts`. A no-allocation control compiled by child `B`
  contains zero `malloc` declarations or calls, confirming no unused implicit
  declaration is emitted.
- `F061`: parent `P` crashes compiling the no-`malloc` reproducer
  `current/test/f013_data_no_malloc.talma` with exit 139. Child `B` compiles
  `current/test/f061_raw_ptr_field.talma` (`(data Rec (MkRec (raw ptr) (n
  i64)))` over a caller-owned raw buffer, no `malloc` extern, explicit `free`
  once), emits the implicit `malloc` extern, assembles, and runs with output
  `ABCD` and exit 0; the generated `talmaDropT$$...$$Rec` walker frees only the
  record cell and never loads or frees the raw `ptr` field; interposer `MFL 2 2
  0` (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`); Valgrind `ERROR SUMMARY:
  0 errors from 0 contexts`. Rule clarification: compiler-synthesized
  allocation for tuples/data constructors receives the implicit `malloc`
  declaration; explicit source-level `(malloc ...)` calls still require the
  module's extern declaration; raw `ptr` fields remain unowned under §3 rule
  8. The frozen `arcs/prereqs/OWNERSHIP-MODEL.md` is read-only; this tier
  record and findings row carry the closure wording.

Instrument limits: the interposer counts libc `malloc`/`free` calls only and
cannot attribute allocation sites, see overreads, or observe non-libc storage;
Valgrind cannot see reference-count imbalance that nets to zero and provides
no timing claim; peak RSS includes the loader and runtime; self-compile
equality measures determinism and self-reproduction only.

## Fire-on-fault arms

`(measured)` `current/check-step.sh` retains the inherited h1/h2/h3/k1/k2 pins,
model corpus, old-root and frozen-record checks, and the inherited arms K1a,
K1b, K1c, K1d, K1e, K1f and K2a, K2b, K2c, K2d, K2e, K2f, and adds K3a, K3b,
K3c, K3d, K3e, K3f with before-failing and after-passing evidence, positive
and fire-on-fault arms:

- K3a rotation/copy identity: 35 pinned k2 hashes and 35/35 copy identity,
  current 39-file list, current seed hash, fixed point; faults mutate retained
  k2 pins, add an extra current file, and change a current seed byte.
- K3b `F069`: parent assembler failure and child exact min literal plus exit 0
  and Valgrind clean; the fault mutation restores the old `ineg` path in
  `bufPushDec`, compiles a scratch fault compiler, and reproduces the malformed
  min literal and assembler failure with a diagnostic naming the mismatch.
- K3c `F077`: parent exit 139 and child compile/run plus one `%malloc`
  declaration/call and explicit-malloc positive control; the implicit-malloc
  fault mutation disables the conditional injection in `injectRcPrelude`,
  compiles a scratch fault compiler, and makes the no-malloc fixture fail to
  compile with the parent failure.
- K3d `F013`/`F061`: parent exit 139; child output, interposer
  `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, and Valgrind clean; the same
  implicit-malloc fault mutation is shared by the separate K3c and K3d
  before/after arms because both no-malloc reproducers fail under it.
- K3e compiler benchmark record policy: baseline `RESULTS.md` unchanged and its
  seed/source facts checked against retained `tiers/talma_k1/`;
  `current/COMPILER_BENCHMARK.md` required fields, parent seed
  `tiers/talma_k2/frozen.clif`, child seed and source, six scaling delta rows,
  10% margin, and no timing threshold; faults mutate wrong parent seed,
  parent-equals-child seed, missing delta row, missing margin, and injected
  numeric timing threshold.
- K3f findings/closure/docs/root policy: `rows=77` with `F069`/`F077`/`F013`/
  `F061` resolved only with recorded evidence pointers; positive and fault arms
  mutate each target status and remove each target evidence pointer; docs,
  README, TIERS, archive, and root-hygiene tokens check `talma_k3`,
  `tiers/talma_k2/`, 57 retained tiers, new seed 1275431 bytes, and arcs=5;
  inherited forbidden-role, no-timing, and no-ledger scans remain.

`(derived)` Inherited gate adaptation: the C1b `malloc_option`/`malloc_result`/
`malloc_error` fault arm removed only the module `(extern "malloc")` line; under
the k3 rule clarification a data-only module compiles through the implicit
`malloc` declaration. The arm now requires that removal to compile and then
appends an explicit `(malloc 8)` call without the extern and requires that
compilation to fail, preserving the explicit-source-call requirement.

`(derived)` Retained closure evidence still includes the `CHAMP` shipped
`arcs/prereqs/lib/std/pre/champ_map.talma` fail-closed `exit 136` guard, the
non-shipped `champ_map_draft.talma`, trap fixture
`tiers/talma_r5/test/champ_collision_trap.talma` exit 136 with roots
`-I arcs/prereqs/lib -I collections/lib -I stdlib/lib`, prototype measurement
`MFL 17 14 3`, and the compiler-buffer bound (151192 KiB peak RSS,
114703032 requested bytes, 3668348 malloc, 3668293 live, 632428 source bytes,
1232448 emitted CLIF bytes, `bufGrow`/`listGrow` geometric growth and
process-lifetime buffers) with its reopen trigger. Retained `talma_k2`
closures keep `F020`, `F027`, `F045`, and `F065` resolved with parent `MFL 5 1
4`, `MFL 1 0 1`, `MFL 17 1 16`, child `MFL 5 5 0`, `MFL 1 1 0`, `MFL 17 17 0`,
`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, Valgrind clean, and arms
`K2a`-`K2f`; retained `talma_k1` changed no compiler source and closed the
CHAMP and compiler-buffer rows.

## Compiler benchmark parent-versus-child delta

`(measured)` Command:
`bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k2/frozen.clif --out current/COMPILER_BENCHMARK.md`
on `hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
Processor, 32 cores, Solus 4.9 Serenity, cc/gcc 15.2.1, Python 3.14.11),
quiet-machine check passed, N=9 with one warm-up, 4 GB vmem and 60 s
per-process caps, empty-process floor 0.001742 s. Parent seed
`tiers/talma_k2/frozen.clif` 1266105 bytes sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`; child
seed `current/frozen.clif` 1275431 bytes sha256
`b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; child
source sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`. Self-compile
deltas (child minus parent): median wall time 0.665419 vs 0.665328 s (+0.01%),
peak RSS 157564 vs 157820 KiB (-0.16%), malloc 3843474 vs 3843474 (0.00%),
free 55 vs 55 (0.00%), live 3843419 vs 3843419 (0.00%), requested bytes
119813624 vs 119813624 (0.00%). Six scaling medians child/parent: single
M=250 0.016186/0.016105 (+0.50%), single M=500 0.032282/0.032329 (-0.14%),
single M=1000 0.114504/0.114513 (-0.01%), modules K=10 0.016209/0.016217
(-0.05%), modules K=20 0.032243/0.032273 (-0.09%), modules K=40
0.114545/0.114575 (-0.03%). No matched metric increases above the 10%
regression margin; the small negative rows are within run variance and no
speedup is claimed. The full record is `current/COMPILER_BENCHMARK.md`, and
`benchmarks/compiler/RESULTS.md` stays unchanged. `(derived)` compile-time
complexity is documented in `current/PROPOSAL.md` with premises, step, and
falsifier.

## Policies, docs, local gate timing, and CI projection

`(measured)` `bash current/check-docs.sh` exits 0 and prints
`DOCS POLICY OK`, `COMPILER BENCHMARK POLICY OK`,
`FINDINGS POLICY OK: rows=77 sources=prereqs=51,compiler=25,closure=1`,
`CLOSURE POLICY OK`, and `ROOT HYGIENE OK: ... tiers=57 arcs=5 ...`.
The checker set is `current/test/findings_policy.py`,
`tools/root_hygiene.py`, `current/test/compiler_benchmark_policy.py`,
`current/test/closure_policy.py`, and `current/test/docs_policy.py`; no runtime
benchmark row is added. `(measured)` Local gate timings on this host:
`/usr/bin/time -p bash current/check-step.sh` exits 0 with final line `all
checks passed (.clif size: 1275431 bytes)` and reports `real 276.87` seconds;
`bash current/check-docs.sh` reports `real 0.16` seconds; the full same-host
compiler benchmark run reports `real 24.83` seconds. The recorded `talma_k2`
baseline local gate was `real 276.03` seconds, so the local full-gate addition
is +0.84 seconds, under the 30-second local-addition bound. K3 arm counts: K3a
has 4 fire-on-fault arms (k2 pin, k2 copy identity, current extra file, current
changed seed), K3b has 1 `bufPushDec` mutation, K3c has 1 implicit-malloc
mutation on F077, K3d shares that mutation on F013/F061, K3e has 5 record
faults, and K3f has 8 target status/evidence faults plus 2 docs token faults
and 2 root token faults. `(hypothesis)` With the baseline 11m41s (701 s) `check` and 1m53s
(113 s) `platform-arm64` and the measured local gate delta, projected `check`
is below 13 minutes and the 16-minute 80% ceiling (960 s), and projected
`platform-arm64` stays near 1m53s under the 12-minute ceiling (720 s) with
under 5 s static addition; no CI job runs N=9 timing, asserts a wall-clock
value, or asserts a timing pass/fail threshold.

## Carried notes and tracked findings

`(measured)` Instrument references are `benchmarks/compiler/README.md` and
`benchmarks/compiler/RESULTS.md`; the retained `talma_k2` fixtures keep
`MFL 5 1 4`, `MFL 1 0 1`, `MFL 17 1 16`, and `MFL 17 17 0` parent evidence,
and the current `talma_k3` fixtures record `MFL 1 1 0`, `MFL 2 2 0`, and
`MFL 3 0 3`; these records are not phase-2 tool benchmarks.

`(derived)` This tier adds no runtime benchmark row and its records are not
phase-2 tool benchmarks; the recorded compiler baseline and delta measurements
make no performance claim beyond their measured conditions.

- `F069`, `F077`, `F013`, and `F061` are `resolved` in `docs/FINDINGS.md` with
  evidence pointers to this record, `current/COMPILER_BENCHMARK.md`, and the
  committed fixtures; all 76 carried rows remain mapped exactly once and
  `F077` stays on source `closure:1`.
- `arcs/closure/ARC-PROPOSAL.md`, existing `arcs/**`, `archive/**`,
  `STATE.md`, `.github/workflows/ci.yml`, `benchmarks/compiler/RESULTS.md`,
  and frozen tiers other than the new `tiers/talma_k2/` copy are unchanged; no
  `ARC-AMENDMENT.md` is created.
- No runtime benchmark row is added; no performance claim is made beyond the
  recorded compiler baseline and delta measurements; these records are not
  phase-2 tool benchmarks.
