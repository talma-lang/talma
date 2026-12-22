# talma_h3 freeze-readiness: compiler-performance baseline tier

Built from `tiers/talma_h2/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6,
r1-r10, x1, l1, x2-x7, d1, and h2 gates, the model corpus, old-root hashes,
frozen records, `D1_HASHES rows=35`, and fixed points stay green on the x86_64
host. This is the as-built record for `current/PROPOSAL.md` and
`current/FREEZE_READINESS.md`, the compiler-performance baseline at
`benchmarks/compiler/`, `current/test/compiler_benchmark_policy.py`, the
updated docs policies, and the H3a-H3g gate arms. The tier copies all nineteen
`tiers/talma_h2/` source files and `tiers/talma_h2/frozen.clif`
byte-identically, changes no compiler source or seed, and makes no performance
claim beyond the recorded compiler baseline measurements. The ledger is not
edited and no gate assertion reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `ccb793e16f2528ea49ad328b2164d68681ffc8c5` on `main`, clean
  tree; `tiers/talma_h2/` and `benchmarks/compiler/` did not exist.
- Parent tier `talma_h2`, retained copy at `tiers/talma_h2/` (28 files):
  parent seed `tiers/talma_h2/frozen.clif` 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`,
  byte-identical to `tiers/talma_h1/frozen.clif`; parent source root sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`.
- Current tier `talma_h3` at `current/` has 29 files; copy identity against
  `tiers/talma_h2/` is 20/20 and seed delta is 0.
- Baseline CI on `ccb793e`: `check` 9m42s (20-minute timeout, 16-minute 80%
  ceiling), `platform-arm64` 1m10s (15-minute timeout, 12-minute 80% ceiling).
- Frozen closures: `talma_prereqs/ARC-CLOSURE.md` §7 has 51 data rows;
  `talma_compiler/ARC-CLOSURE.md` §7 has 25 data rows; both stay unchanged.
- Gate artifacts: `current/check-step.sh` and `current/check-docs.sh` mode 755,
  `bash -n` exit 0; `current/test/{change_policy.py,ci_policy.py,compiler_benchmark_policy.py,docs_policy.py,findings_policy.py}`
  and `tools/root_hygiene.py` mode 755 and syntax checked.
- `arcs/` is unchanged and `STATE.md` is unchanged.

## Copy identity and pinned talma_h2 files

`(measured)` `cmp -s` exits 0 for all nineteen source files and `frozen.clif`
against `tiers/talma_h2/` (copy identity 20/20), and every sha256 equals its
`tiers/talma_h2/` counterpart. `current/frozen.clif` is 1232448 bytes with
sha256 `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`; the
seed delta from `tiers/talma_h2/frozen.clif` is 0. The tier file list is 29
expected files with no stray or temporary files. All 27 `tiers/talma_h1/` files
match their pinned baseline hashes (pinned h1, 27/27 unchanged), and all 28
`tiers/talma_h2/` files match their pinned baseline hashes (pinned h2, 28/28
unchanged); `tiers/talma_h2` has 28 files and `tiers/talma_d1` has 32 files
with `D1_HASHES rows=35`. Falsifier: any copy byte or hash differs, the seed
size or hash changes, any pinned `talma_h1` or `talma_h2` hash differs, or an
unexpected file appears.

Pinned `tiers/talma_h2/` hashes from baseline `ccb793e`:

```text
fc27745e3e93bac052f5255f15f474366bdd4237181483cd0b55dfb7a9f5c4b1  tiers/talma_h2/FREEZE_READINESS.md
0bd19932720ab8ff7ae3eff09792c61c14604a7ce9655e9e453077e27bf1a4e3  tiers/talma_h2/PROPOSAL.md
7c4d659393d2d8e07ae997a98496973c86d38d97a71f3c6253b65a31228bbac3  tiers/talma_h2/check-docs.sh
fe46095b8aac5f7ea99184e69c9300cb255c3eaa5ad15b17997477ba036e89c7  tiers/talma_h2/check-step.sh
85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4  tiers/talma_h2/frozen.clif
0d7735f21697f3cc9a6519cb5cb89b75c1ffdb84eebc3b8043777dd9f924d43f  tiers/talma_h2/lib/cmp/base.talma
4131ca308600646ab8963695f5a6989659793235704c774f598142801fa55e90  tiers/talma_h2/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_h2/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_h2/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_h2/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_h2/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_h2/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_h2/lib/cmp/lexer.talma
eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71  tiers/talma_h2/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_h2/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_h2/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_h2/lib/cmp/parser.talma
5ea7604eed1437ce28c45c849a014df4bb4a882433f37b745c0ae149edee25ba  tiers/talma_h2/lib/cmp/prelude.talma
2459a0e62c09a9e794a42103ba5a4e61bf69b3a950fc4eb9e1b42aea2013735a  tiers/talma_h2/lib/cmp/rc.talma
76438d196a6365dc1a9428270cdcfcdea53edc6abe35393304f134106609cb96  tiers/talma_h2/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_h2/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_h2/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_h2/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_h2/src/compiler.talma
7e8af088c689b46bc2b6e331583be5924fe19add4d1fe1832e080f43defd20fb  tiers/talma_h2/test/change_policy.py
6f5add23d6ae579771859fc308aa7440ce4d4e350b919b00644a0ecdf2780607  tiers/talma_h2/test/ci_policy.py
bc20b2ad54bff2ff843f0102b7fcdb711d72915618f81865fa807bf8526eed41  tiers/talma_h2/test/docs_policy.py
162ca98658a886405408c33f21ace8152480d0923bafd6c8ee21ff02c5321897  tiers/talma_h2/test/findings_policy.py
```

## Compiler benchmark evidence

`(measured)` Command `bash benchmarks/compiler/run.sh` on host `hakim-linux`
(`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores,
Solus 4.9 Serenity, Python 3.14.11, cc/gcc (Solus) 15.2.1 20260604, assembler
`assembler/target/release/talma_assembler`). Seed `current/frozen.clif`
(1232448 bytes, sha256
`85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`), source
`current/src/compiler.talma` sha256
`e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`, `-I current/lib`,
N=9, warm-up 1, 4 GB vmem and 60 s per-process caps. Quiet-check output:
`machine quiet at start (no process above 5% CPU)`. Empty-process instrument
floor 0.001799 s. Wall time of the full run: 12.919 s. Output record
`benchmarks/compiler/RESULTS.md`; protocol `benchmarks/compiler/README.md`;
static checker `current/test/compiler_benchmark_policy.py`. No timing
pass/fail threshold is asserted and no performance claim is made beyond the
recorded measurements.

Self-compile:

| field | value |
|---|---:|
| min (s) | 0.665189 |
| median (s) | 0.665344 |
| max (s) | 0.665487 |
| population variance (s^2) | 1.071e-08 |
| CLIF bytes | 1232448 |
| CLIF sha256 | `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4` |
| seed equality | equal (`cmp` exit 0) |
| peak RSS (KiB) | 151192 |
| interposer malloc | 3668348 |
| interposer free | 55 |
| interposer live | 3668293 |
| interposer requested bytes | 114703032 |

Scaling fixtures for `benchmarks/compiler/run.sh`:

| fixture | total definitions | min (s) | median (s) | max (s) | variance (s^2) | clif bytes | step median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| single M=250 | 250 | 0.016028 | 0.016103 | 0.016262 | 4.958e-09 | 55464 | base |
| single M=500 | 500 | 0.031995 | 0.064434 | 0.065732 | 1.825e-04 | 106714 | 4.00x |
| single M=1000 | 1000 | 0.114385 | 0.114498 | 0.114558 | 2.690e-09 | 211214 | 1.78x |
| modules K=10 per=25 | 250 | 0.016031 | 0.016136 | 0.016186 | 2.802e-09 | 52037 | base |
| modules K=20 per=25 | 500 | 0.032013 | 0.032238 | 0.064269 | 1.012e-04 | 100757 | 2.00x |
| modules K=40 per=25 | 1000 | 0.114358 | 0.114507 | 0.114685 | 7.867e-09 | 198250 | 3.55x |

Parent-versus-child delta: 0 (derived) by byte-identical source and seed
(20/20 copy identity, seed delta 0). Falsifier: any source or seed byte
difference or any parent-versus-child emitted CLIF sha difference. Measured run
variance is recorded in the scaling tables and is not a byte-identity falsifier. The pre-stated
margin is 10% for self-compile median wall time, self-compile peak RSS, any
interposer count (malloc, free, live, requested bytes), and each matched
scaling fixture median; a regression above 10% is fixed or recorded as an
accepted measured tradeoff with both measured values, reason, owner, and
closure criterion.

Instrument limits: timing includes process start and cannot separate read,
load, parse, typecheck, or emit phases, nor user from system time; peak RSS
includes the loader and runtime and has no phase attribution; the interposer
sees libc `malloc`/`free` calls and requested bytes and cannot attribute
allocation sites, see overreads, or detect reference-count imbalance; CLIF
equality checks determinism and self-reproduction only, not runtime
correctness; three sizes per shape support an observation of scaling, not an
isolated loader bound.

`(measured)` `bash benchmarks/compiler/run.sh --check` exited 0 in 0.82 s and
printed self-compile seed equality and fixture two-run CLIF equality, with no
timing and no output write. Falsifier: a mutated source whose emitted CLIF
differs from the seed exits 0 or lacks the mismatch diagnostic.

## Policy, docs, and gate arms

`(measured)` `bash current/check-docs.sh` exits 0 and prints
`DOCS POLICY OK: ...`, `COMPILER BENCHMARK POLICY OK: ...`,
`FINDINGS POLICY OK: rows=76 ...`, and `ROOT HYGIENE OK: ...` with
`tiers=54`. `python3 -B current/test/compiler_benchmark_policy.py --root .`
checks run.sh executable and `bash -n`, README tokens, RESULTS sections,
fields, six fixture rows, actual seed/source facts, and no numeric timing
threshold or wall-clock pass/fail rule. `python3 -B current/test/findings_policy.py --root .`
keeps all 76 carried closure §7 rows mapped exactly once with the field and
enum checks; no new finding is recorded. `python3 -B tools/root_hygiene.py --root .`
checks the 54 retained tiers including `tiers/talma_h2/`, live root
`benchmarks/compiler/`, README layout, archive mapping, and stray files.

`(measured)` `python3 -B current/test/ci_policy.py .github/workflows/ci.yml`
exits 0 and prints
`CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`;
the workflow is unchanged and still passes its timing-token prohibition.
`python3 -B current/test/change_policy.py --files benchmarks/compiler/README.md,benchmarks/compiler/RESULTS.md`
prints `heavy=false`, and
`python3 -B current/test/change_policy.py --files benchmarks/compiler/run.sh`
prints `heavy=true`. The classifier selftest covers both new docs as
`heavy=false` and the script as `heavy=true` while retaining every inherited
case.

`(measured)` H3a-H3g positive and fire-on-fault arms in
`current/check-step.sh` ran in the local gate with 94 fire-on-fault arms
rejected: H3a 3 (extra-file copy, changed-seed copy, and h1 pin mutation), H3b
47 (11 compiler benchmark policy and 36 CI workflow), H3c 1 plus the classifier
selftest, H3d 23 (22 docs-policy and 1 wrapper propagation), H3e 2 README
structure, H3f 8 findings, and H3g 10 root hygiene. They cover copy identity,
the 27/27 `talma_h1` pins, and the 28/28 `talma_h2` pins,
compiler benchmark policy faults, `--check` equality and source-mutation
mismatch, docs wrapper and docs-policy faults including stale deferred phrases
and removed tokens, PROPOSAL/FREEZE/README/archive tokens and no timing/ledger
scans, findings policy inherited faults with 76 rows, and root-hygiene faults
including missing `benchmarks/compiler/` and its README layout omission.
Falsifier: any listed fault mutation exits 0 or any positive arm fails.

## Local gate timing and CI projection

`(measured)` On this host `/usr/bin/time -p bash current/check-step.sh` exited
0 with final line `all checks passed (.clif size: 1232448 bytes)` and reported
`real 266.61`, `user 324.69`, `sys 24.65` seconds. `bash current/check-docs.sh`
reported `real 0.11` seconds (three runs: 0.11, 0.11, 0.11). The isolated
H3a-H3g tail harness reported `real 6.06` seconds. `bash benchmarks/compiler/run.sh`
full baseline reported `real 12.919` seconds (`user 11.270`, `sys 0.579`), and
`bash benchmarks/compiler/run.sh --check` reported `real 0.82` seconds.

`(hypothesis)` The new static additions add under 60 s to local `check` and
under 5 s to `platform-arm64`; with the 9m42s (582s) `check` baseline and 1m10s
(70s) `platform-arm64` baseline, projected `check` is about 9m48s to 9m54s,
below 11 minutes and the 16-minute 80% ceiling, and projected `platform-arm64`
stays about 1m10s, well under the 12-minute 80% ceiling. Falsifier: measured
`check` reaches 11 minutes, `platform-arm64` gains more than 5 s from the static
additions, or a wall-clock pass/fail assertion is introduced.

Local gate timing table:

| phase | seconds |
|---|---:|
| full local gate `/usr/bin/time -p bash current/check-step.sh` | 266.61 |
| `bash current/check-docs.sh` | 0.11 |
| H3a-H3g arms (isolated tail harness with same setup) | 6.06 |
| `bash benchmarks/compiler/run.sh` (full baseline) | 12.919 |
| `bash benchmarks/compiler/run.sh --check` | 0.82 |

`(derived)` No full N=9 baseline run or quiet-machine check runs in CI; CI runs
`current/check-docs.sh` (which includes the static compiler benchmark record
check) and `current/check-step.sh` (which includes the `--check` equality arm
and the static policy arms) with no wall-clock assertion.

## Carried notes and tracked findings

- Copy identity is 20/20 and the seed is unchanged; no compiler source or seed
  delta exists.
- All 28 `tiers/talma_h2/` files, all 32 `tiers/talma_d1` files,
  `D1_HASHES rows=35`, the frozen closure records, old roots, frozen records,
  and history stay unchanged.
- `docs/FINDINGS.md` carries all 76 carried §7 rows with the required columns
  and source mapping; the two frozen closure records are not edited; no new
  finding is recorded.
- `arcs/` and `STATE.md` are unchanged.
- `talma_h3` changes no compiler source or seed and adds no runtime benchmark row;
  it makes no performance claim beyond the recorded compiler baseline
  measurements. These records are not phase-2 tool benchmarks.
