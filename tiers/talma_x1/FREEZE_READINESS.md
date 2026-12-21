# talma_x1 freeze-readiness: parent-support and gate-adaptation verification

Built from `talma_r10/frozen.clif` byte-identically; inherited s1-s4, m1-m8, c1-c7, o1-o4, o5-o6, r1-r10 gates, the model corpus, old-root hashes, frozen records, platform gate, and fixed point remain green on the x86_64 host. This is the as-built record for `talma_x1/PROPOSAL.md` and the `talma_x1` row of `talma_compiler/ARC-PROPOSAL.md` §4.6. The tier verifies the parent seed's file-root `cmp/*` module support and the gate adaptations, adds no compiler source or behavior change, copies the r10 source and seed byte-identically, and makes no performance claim. `STATE.md` is merge-maintained and is not edited.

**Evidence labels.** A claim is `(measured)` when it names the command, instrument, conditions, and output; `(derived)` when it names premises and the step; `(hypothesis)` when it names the observation that would settle it. Load-bearing claims carry a falsifier.

## Baseline facts

- Baseline commit: `13c8c48a8669deaa62707cc1f0098704f1314d4f` on `main`, clean tree; `git diff --stat 4a06caf..13c8c48` is `STATE.md` only. `talma_x1/` did not exist.
- Parent source: `talma_r10/src/compiler.talma`, 12208 lines, 629075 bytes, sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`.
- Parent seed: `talma_r10/frozen.clif`, 1111902 bytes, sha256 `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`.
- Source and seed copy: `talma_x1/src/compiler.talma` is byte-identical to `talma_r10/src/compiler.talma` (`cmp -s` exit 0, 12208 lines, 629075 bytes, sha256 `f6f836b8...`); `talma_x1/frozen.clif` is byte-identical to `talma_r10/frozen.clif` (`cmp -s` exit 0, 1111902 bytes, sha256 `2ac2c6d1...`).
- Approved arc proposal: `talma_compiler/ARC-PROPOSAL.md`, 351 lines, sha256 `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8`; read-only in this tier.
- Parent gate facts pinned: `talma_r10/check-step.sh` is 17384 lines, 1034262 bytes, sha256 `c2122d6d97ea03de52972cfca7d0ef9e31e58938600c5dcb089866050e79c2bb`; `talma_r8/check-step.sh` is 16959 lines, 1004978 bytes, sha256 `cc011c21964a6fd5831b99d8f955df58091fba911b19f3d006ceb56bef3e2989`; `talma_r7/check-step.sh` is 16459 lines, 964521 bytes, sha256 `a013581acaf638906f3458176e23182d20086b7f9407123a2952af9bc68f5067`; all three are unchanged.
- Old-root manifest: `talma_r1/test/old_roots_manifest.tsv`, 33 entries, hashes unchanged. Frozen prerequisite records: 11 hashes unchanged. Model corpus: `bash talma_strings/model/run.sh` exits 0 with 6 `PASS` lines and 3 rule-dropped faults. Pinned prerequisite root: 5 prototype modules plus `README.md` under `talma_prereqs/lib/std/pre/`.
- CI file `.github/workflows/ci.yml` has two jobs with 15-minute timeouts: `check` on `ubuntu-latest` runs `bash talma_x1/check-step.sh`, `platform-arm64` on `ubuntu-24.04-arm` runs `bash talma_o6/check-platform.sh`. Recent main `check` runs before this tier measured 8m52s on the PR #52 merge commit and 11m49s on the post-merge ledger commit (`gh api` check-runs).
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; 32 logical CPUs; `Python 3.14.11`; `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `valgrind-3.28.1`. Compile commands use `ulimit -c 0; ulimit -v 4000000; timeout 60`.
- Gate artifacts: `talma_x1/check-step.sh`, 17804 lines, 1065738 bytes, mode 755, `bash -n` exit 0, sha256 `4bc55f038b81ddb242eaf5833482479f85ac358b4c43b1ce45fe9649cad947c4`; `talma_x1/test/x1_check.py` and `talma_x1/test/ci_policy.py`, executable.

## Frozen file hashes

`talma_x1/X1_HASHES` has 20 rows (X1_HASHES rows=20) and pins `talma_x1/PROPOSAL.md`, `talma_x1/FREEZE_READINESS.md`, `talma_x1/check-step.sh`, `talma_x1/src/compiler.talma`, `talma_x1/frozen.clif`, `talma_x1/test/x1_check.py`, `talma_x1/test/ci_policy.py`, `talma_x1/test/module_manifest.tsv`, every committed `talma_x1/test/modsupport/**` fixture file, and `talma_compiler/ARC-PROPOSAL.md` (20 rows). `talma_x1/X1_HASHES` is self-pinning-exempt: its own sha256 row is absent. `talma_x1/FREEZE_READINESS.md` is pinned by `X1_HASHES` (`pinned by \`X1_HASHES\``); its own hash row lives in `X1_HASHES` because a file cannot contain its own sha256 row, and this table records exact rows for every other pinned file. X1a checks the row count and X1f checks every `X1_HASHES` row against the tree and requires the exact row in this table for every pinned file except `FREEZE_READINESS.md`.

| file | sha256 |
|---|---|
| `talma_compiler/ARC-PROPOSAL.md` | `b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8` |
| `talma_x1/PROPOSAL.md` | `29a2acfafe46c24bd686b0c760919ba8cfc9bd789c59cff2fd5755506bb5170c` |
| `talma_x1/check-step.sh` | `4bc55f038b81ddb242eaf5833482479f85ac358b4c43b1ce45fe9649cad947c4` |
| `talma_x1/src/compiler.talma` | `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77` |
| `talma_x1/frozen.clif` | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_x1/test/x1_check.py` | `13cc899cb99191c71093129ef8387718e59aea060e002dd0937fd4c5fcd93dea` |
| `talma_x1/test/ci_policy.py` | `7f3f63c05429100ba0d751590483a7ba59144b403f83a1229b6799f20b2c7cf3` |
| `talma_x1/test/module_manifest.tsv` | `17ec21d495d0c3e4b4cfc49147615bb1253e6df47461dc13ae1be26349d6a16b` |
| `talma_x1/test/modsupport/faults/cycle/lib/cmp/a.talma` | `dd184d7ee1981e8800281127ba89eb8ab48b4ffd9b24bbdaa602d567f000084c` |
| `talma_x1/test/modsupport/faults/cycle/lib/cmp/b.talma` | `c907fd370a2c9b5d7262fe8bca5526763a09db2ac8728e591af7aecbb0eaff98` |
| `talma_x1/test/modsupport/faults/cycle/src/main.talma` | `4696d74a9f897426e83355b3c69e76cbc451226952ca1828d48e9dd4c4e9e3d2` |
| `talma_x1/test/modsupport/faults/invalid/src/main.talma` | `6a4f541b28412d052a2a5dcfc52920e8473ffc9951f7d90903393f2b5ddb92b7` |
| `talma_x1/test/modsupport/faults/missing/src/main.talma` | `ad330735cfaa7d4d0dfc5dfa39d2e0e12f2b15b390438b61c32fa98e923291fb` |
| `talma_x1/test/modsupport/faults/private/lib/cmp/hidden.talma` | `7bd505cd6536e4f9b13800ad28bca03fbdfe47be69c5d9726c53818d5426f970` |
| `talma_x1/test/modsupport/faults/private/src/main.talma` | `524558f3925f5915482c6a0ccd54d8f02ca101175d488300fe016860ae4520cf` |
| `talma_x1/test/modsupport/faults/stdin_use.talma` | `889474d2c017766a7a2879d6a1df9c9e00e18c848165a344d31a45d52c078d01` |
| `talma_x1/test/modsupport/lib/cmp/shape.talma` | `1d1c780f8737b4c22fa5e59a62685910562257133dd48b10d910635ead79c609` |
| `talma_x1/test/modsupport/lib/cmp/util.talma` | `d3760e15e07236d1aff65a105c4f2e464014ea7de478718318fb1cd67ae17c5d` |
| `talma_x1/test/modsupport/src/main.talma` | `ac0f095c741f32c9528583912d7ea137fff83dc44fa7bf359debd3a597d50091` |

## Exact inherited gate adaptations in `talma_x1/check-step.sh`

Compared with `talma_r10/check-step.sh` (17384 lines, 1034262 bytes, sha256 `c2122d6d97ea03de52972cfca7d0ef9e31e58938600c5dcb089866050e79c2bb`), the inherited blocks have these documented changes; `diff -u talma_r10/check-step.sh talma_x1/check-step.sh` reports 169 deleted lines and 589 inserted lines, including the appended X1a-X1f block. The new gate is 17804 lines and 1065738 bytes, sha256 `4bc55f038b81ddb242eaf5833482479f85ac358b4c43b1ce45fe9649cad947c4`. All other inherited assertions, old-root lists, model-corpus call, fixtures, and fixed-point checks are unchanged; gate (5) reports `same` and gate (8) is the hard `clif_B == clif_C` fixed point.

1. Header/chain: `SRC="$ROOT/talma_x1/src/compiler.talma"`, `PARENT_FROZEN="$ROOT/talma_r10/frozen.clif"`, banner `talma_x1 step check (bridge tier: parent-support and gate-adaptation verification; bootstrap from talma_r10/frozen.clif)`, step (1) `build P (r10) from talma_r10/frozen.clif` with failure message naming `talma_r10/frozen.clif`, steps (2)-(7) x1 child/r10 parent labels, gate (5) `same` expectation names x1 unchanged from r10, and the gate (5) else message names the r10 emit path.
2. 37 current-seed comparison lines in inherited M1-M8, C1-C7, and O1-O4 blocks retargeted from `$ROOT/talma_r10/frozen.clif` to `$ROOT/talma_x1/frozen.clif`; `R10SEED`, `R8SEED`, `R7SEED`, `R6SEED`, `R5SEED`, `R4SEED`, `R3SEED`, `R2SEED`, `R1SEED`, `O6SEED`, `O5SEED`, and each tier block's identity checks keep their tier paths pinned.
3. Current-doc/CI retargets in inherited O5d, R1e, R2f, R3f, R4f, R5f, R6f, R7f, R8h, and R10e: README current gate/seed, BENCHMARKS current gate, PERFORMANCE_DISCIPLINE gate, BACKEND_ASSEMBLER_NOTE gate/seed, TOOL_LANGUAGE_PLAN status, archive README gate/root, and CI positive gate retargeted to x1 (14 doc/CI seed-token `grep` lines, 48 single-quoted gate-token references, 10 `bash` gate references, 9 bare status/root references). 10 negative-check lines reject `bash talma_r10/check-step.sh` in those blocks while keeping existing rejections of r8 and older gates. Retained r5-r10 record tokens stay unchanged; R10e keeps the retained `talma_r10` archive root check.
4. 24 inherited `ci_policy.py` invocations retargeted to `$ROOT/talma_x1/test/ci_policy.py` (O6d 5, R2f/R3f/R4f 2 each, R5e 1, R5f 1, R6e 1, R6f 2, R7e 1, R7f 2, R8g 1, R8h 2, R10e 2). One x1 validator hash row added to `O6_FIXTURE_HASHES` after the unchanged r10 row (`7f3f63c05429100ba0d751590483a7ba59144b403f83a1229b6799f20b2c7cf3 talma_x1/test/ci_policy.py`). 11 stale-gate mutation arms retargeted to replace `bash talma_x1/check-step.sh` with `bash talma_r10/check-step.sh` in R2f/R3f/R4f/R5e/R6e/R6f/R7e/R7f/R8g/R8h/R10e.
5. R7f, R8h, and R10f gate ledger-rule lines scan `$ROOT/talma_x1/check-step.sh`; the non-comment `STATE''.md` rule and self-exclusion stay unchanged. R10f repeats the ledger rule on the whole x1 gate.
6. Appended X1a-X1f block: identity/file list/fixed point/self-reproduction/mutations, parent-support compile/link/run and fault diagnostics with scratch mutation arms, manifest/DAG validator positive and 15 fire-on-fault mutations, gate-adaptation baseline counts and ledger rule, before-failing parent and boundary arms, docs/CI/pins/frozen-record/old-root/gate-fact checks. The gate has no wall-clock timing assertion.

## Gate-adaptation baseline count table and x2-x5 plan

Measured on `talma_x1/check-step.sh` by X1d and re-measured with the commands shown:

| baseline item | recorded count | measured check |
|---|---:|---|
| top-level `use`/`export` token lines | 56 | `grep -c 'top-level use/export'` |
| `grep -qE` `$SRC` scan sites | 19 | `grep -nF 'grep -qE' ... \| grep -cF '$SRC'` |
| compiler-source sed lines | 59 | `grep -cE 'sed .*\$R?[A-Z0-9]*SRC\|sed .*src/compiler\.talma'` |
| current-source `$SRC` sed lines | 42 | 41 direct arms plus the `m1_fault_comp` helper |
| historical sed lines unchanged from r10 | 17 | lines without `$SRC`, compared against r10 gate |
| fault-helper invocations | 67 | `44` `s1faultcomp` plus `23` `m1_fault_comp` |
| current-seed comparison lines targeting `talma_x1/frozen.clif` | 37 | `cmp -s` lines |
| doc/CI seed-token `grep` lines | 14 | README/BACKEND seed-token checks |
| seed variable/list lines | 8 | 5 README token-list lines plus 3 X1 variable/list lines |
| x1 seed token lines total | 59 | 37 + 14 + 8 |
| inherited `ci_policy.py` invocations retargeted | 24 | `python3 "$ROOT/talma_x1/test/ci_policy.py"` |
| stale-gate mutation arms retargeted | 11 | replace x1 gate with r10 gate |
| negative r10 CI rejection lines added | 10 | O5d/R1e/R2f/R3f/R4f/R5f/R6f/R7f/R8h/R10e |

The x2-x5 adaptation plan, recorded from `talma_compiler/ARC-PROPOSAL.md` §4.6 for the later source-changing tiers, preserves these same counts and retargets only the documented path/doc-token and sed-target surfaces:

| tier | extraction modules | count | planned adaptations |
|---|---|---:|---|
| `talma_x2` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | 5 | update `SRC`/`PARENT_FROZEN`/`-I` root; retarget 37 current-seed lines to x2 seed; adapt 56 token lines and 19 current-source scan sites to the exact module-form manifest; retarget 42 current `$SRC` sed lines and 67 helper invocations to module files/scratch module tree; add X2 manifest/DAG/export/fixed-point/self-reproduction arms |
| `talma_x3` | `cmp/lexer`, `cmp/parser`, `cmp/data`, `cmp/prelude`, `cmp/mono`, `cmp/elab` | 6 | retarget 37 current-seed lines to x3 seed; retarget moved sed arms; add X3 manifest/DAG checks; keep inherited checks green |
| `talma_x4` | `cmp/unroll`, `cmp/borrow`, `cmp/reuse`, `cmp/rc`, `cmp/typecheck`, `cmp/emit` | 6 | retarget 37 current-seed lines to x4 seed; retarget moved sed arms; add X4 manifest/DAG/export checks; keep carried findings green |
| `talma_x5` | `cmp/loader` | 1 | retarget 37 current-seed lines to x5 seed; add X5 exact 18-module manifest, root-only-`main`, cycle rejection, DAG edge, stdin identity, and self-reproduction checks |

The ledger-rule retarget scans non-comment `talma_x1/check-step.sh` lines with the `STATE''.md` self-exclusion token; no non-comment gate line asserts on the merge-maintained ledger file.

## Fire-on-fault and before-failing table

| arm | mechanism | required failure | observed |
|---|---|---|---|
| X1a source/seed mutations | `sed` mutates scratch x1 source and scratch seed (match-nonempty) | match nonempty; detection | recorded in X1a info line and gate log |
| X1b positive parent-support | assemble x1 seed to P; compile `modsupport/src/main.talma` with `-I modsupport/lib`; assemble/link/run | exit 0, non-empty CLIF, `%main`, run exit 0 | compile exit 0, 7695 bytes CLIF, run exit 0 |
| X1b fault `cycle` | parent P compiles `faults/cycle/src/main.talma` | nonzero; `import cycle:` | exit 1; `tier11: cmp/b.talma:1:1: import cycle: cmp/a` |
| X1b fault `invalid` | parent P compiles `faults/invalid/src/main.talma` | nonzero; `invalid module path` | exit 1; `invalid module path` |
| X1b fault `missing` | parent P compiles `faults/missing/src/main.talma` | nonzero; `module not found: module search: cmp/absent` | exit 1; `module not found: module search: cmp/absent` |
| X1b fault `private` | parent P compiles `faults/private/src/main.talma` | nonzero; `private or unimported name` | exit 1; `private or unimported name: secret` |
| X1b fault `stdin_use` | parent P compiles `faults/stdin_use.talma` through stdin | nonzero; `use requires a file root` | exit 1; `tier11: 1:1: use requires a file root` |
| X1b mutation `value` | scratch copy changes `utilAnswer` to 41; compile/link must succeed | run exit nonzero | compile/assemble/link ok; run exit 1 |
| X1b mutation `cycle` | scratch copy appends `(use "main")` to `cmp/util`; compile with P | nonzero; `import cycle:` | exit 1; `import cycle: main` |
| X1c validator positive | `python3 talma_x1/test/x1_check.py --root .` | `X1 CHECK OK` | `X1 CHECK OK: ... 18 cmp modules + root, ranks 0:2,1:2,2:5,3:6,4:3, 0 cycles, tiers x2=5 x3=6 x4=6 x5=1, fixtures=11, proposal tokens=27` |
| X1c 15 manifest mutations | scratch copies mutate removed row, duplicate, reverse/equal rank, invalid ids, std collisions, missing dep, root row/entry, wrong tier, removed/blank field | `X1 CHECK FAIL` for each | recorded in X1c fault info lines and gate log |
| X1e before-failing | parent-like path set; missing manifest; missing positive/fault fixture | `X1 PRESENCE FAIL`; `X1 CHECK FAIL: missing manifest`; `X1 CHECK FAIL: missing fixture` | recorded in X1e info lines and gate log |

## Observed X1a-X1f output

From the `bash talma_x1/check-step.sh` run on the recorded host (color stripped):

- `(X1a)` x1/r10 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b, source 12208 lines 629075 bytes sha256 f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77, self-reproduction, zero prelude/marker, no top-level module form, exact file list, source/seed mutations detected, X1_HASHES rows=20 ok
- `(X1b)` positive cmp/* fixture compiled exit=0 clif=7695 bytes, assembler/cc ok, run exit=0
- `(X1b fault cycle)` exit=1 diag=`tier11: cmp/b.talma:1:1: import cycle: cmp/a`
- `(X1b fault invalid)` exit=1 diag=`tier11: <root>/talma_x1/test/modsupport/faults/invalid/src/main.talma:1:6: invalid module path`
- `(X1b fault missing)` exit=1 diag=`tier11: <root>/talma_x1/test/modsupport/faults/missing/src/main.talma:1:1: module not found: module search: cmp/absent searched: <root>/talma_x1/test/modsupport/faults/missing/src/ <root>/talma_x1/test/modsupport/faults/missing/lib`
- `(X1b fault private)` exit=1 diag=`tier11: <root>/talma_x1/test/modsupport/faults/private/src/main.talma:2:32: private or unimported name: secret`
- `(X1b fault stdin_use)` exit=1 diag=`tier11: 1:1: use requires a file root`
- `(X1b mutation value)` compile/assemble/link ok; run exit=1 nonzero under broken imported value
- `(X1b mutation cycle)` exit=1 diag=`tier11: cmp/util.talma:3:1: import cycle: main`
- `(X1c)` X1 CHECK OK: `<root>/talma_x1/test/module_manifest.tsv` (18 cmp modules + root, ranks 0:2,1:2,2:5,3:6,4:3, 0 cycles, tiers x2=5 x3=6 x4=6 x5=1, fixtures=11, proposal tokens=27)
- `(X1c fault removed_module_row)` `X1 CHECK FAIL: expected 18 cmp modules, got 17`
- `(X1c fault duplicate_row)` `X1 CHECK FAIL: duplicate module id: cmp/base`
- `(X1c fault reverse_rank_edge)` `X1 CHECK FAIL: dependency rank not strictly lower: cmp/base(0) -> cmp/loader(4)`
- `(X1c fault equal_rank_edge)` `X1 CHECK FAIL: dependency rank not strictly lower: cmp/types(1) -> cmp/diag(1)`
- `(X1c fault invalid_dotdot)` `X1 CHECK FAIL: invalid module path at row 2: cmp/../x`
- `(X1c fault invalid_suffix)` `X1 CHECK FAIL: invalid module path at row 2: cmp/x.talma`
- `(X1c fault invalid_dslash)` `X1 CHECK FAIL: invalid module path at row 2: cmp//x`
- `(X1c fault std_map_collision)` `X1 CHECK FAIL: module id collides with pinned std module: std/map`
- `(X1c fault std_pre_hash_collision)` `X1 CHECK FAIL: module id collides with pinned std/pre module: std/pre/hash`
- `(X1c fault missing_dependency)` `X1 CHECK FAIL: missing dependency cmp/nope for cmp/types`
- `(X1c fault removed_root_row)` `X1 CHECK FAIL: missing root row: compiler`
- `(X1c fault root_entry_other)` `X1 CHECK FAIL: root entry must be main only: main extra`
- `(X1c fault wrong_tier)` `X1 CHECK FAIL: extraction tier talma_x4 differs: got ['cmp/borrow', 'cmp/emit', 'cmp/loader', 'cmp/rc', 'cmp/reuse', 'cmp/typecheck', 'cmp/unroll'] expected ['cmp/borrow', 'cmp/emit', 'cmp/rc', 'cmp/reuse', 'cmp/typecheck', 'cmp/unroll']`
- `(X1c fault removed_field)` `X1 CHECK FAIL: row 2 has 5 fields expected 6`
- `(X1c fault blanked_field)` `X1 CHECK FAIL: row 2 has blank field exports`
- `(X1d)` baseline counts preserved: top-level-use/export=56 grep-qE-SRC=19 sed=59 (17 historical unchanged, 42 current $SRC) fault-helpers=67 (44 s1faultcomp, 23 m1_fault_comp) seed-cmp=37 seed-grep=14 seed-var-list=8; FREEZE adaptation tokens and ledger rule ok
- `(X1e before-failing)` X1 PRESENCE FAIL: missing `<scratch>/talma_x1/check-step.sh`; X1 CHECK FAIL: missing manifest: `<scratch>/talma_x1/test/module_manifest.tsv`
- `(X1e boundary)` X1 CHECK FAIL: missing fixture: `<scratch>/talma_x1/test/modsupport/src/main.talma`; X1 CHECK FAIL: missing fixture: `<scratch>/talma_x1/test/modsupport/faults/missing/src/main.talma`
- `(X1f)` CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm; PRE ROOT CHECK OK; arc proposal sha256=b5b7aa19a5b8f32d005ed76e41dd4e365e3d620f3fb561c786e8246a4454b5e8; CI POLICY FAIL: job check steps differ: got [..., 'run: bash talma_r10/check-step.sh']; X1 CHECK FAIL: missing fixture: `<scratch>/talma_x1/test/modsupport/src/main.talma`
- `(X1f)` 33 old-root hashes unchanged, 11 frozen record hashes unchanged, X1_HASHES rows=20 freeze_pinned_rows=19 freeze_self_pin=pinned-by-X1_HASHES, r10 gate 17384/1034262/c2122d6d97ea03de52972cfca7d0ef9e31e58938600c5dcb089866050e79c2bb, r8 gate 16959/1004978/cc011c21964a6fd5831b99d8f955df58091fba911b19f3d006ceb56bef3e2989, r7 gate 16459/964521/a013581acaf638906f3458176e23182d20086b7f9407123a2952af9bc68f5067, no new .talma, x1 source/seed equal r10, no performance claim ok

## Carried notes

- `talma_r10` records, `talma_prereqs/` frozen records, old-root manifest, and older tier gates stay unchanged; no finding is deleted.
- `talma_r9` skip remains carried from `talma_prereqs/OWNERSHIP-MODEL.md` §8 and `talma_r10/FREEZE_READINESS.md`; no `talma_r9/` directory exists.
- The approved `talma_compiler/ARC-PROPOSAL.md` is read-only; `talma_x2` through `talma_x7` are not created in this tier.
- Carried open findings remain recorded in `talma_prereqs/ARC-CLOSURE.md` §7 and the frozen tier records; `talma_x1` changes no compiler source or behavior.
- No performance claim is made; the gate has no quiet-machine timing assertion and the x1 fixtures are correctness-only.

## Gate and CI evidence

- `bash talma_x1/check-step.sh`: exit 0, final line `all checks passed (.clif size: 1111902 bytes)`; `/usr/bin/time -p` observed `real 203.33s`, `user 267.42s`, `sys 17.17s` on the recorded x86_64 host.
- `bash -n talma_x1/check-step.sh`: exit 0.
- `python3 talma_x1/test/x1_check.py --root .`: `X1 CHECK OK: ... (18 cmp modules + root, ranks 0:2,1:2,2:5,3:6,4:3, 0 cycles, tiers x2=5 x3=6 x4=6 x5=1, fixtures=11, proposal tokens=27)`.
- `python3 talma_x1/test/ci_policy.py .github/workflows/ci.yml`: `CI POLICY OK: jobs=check,platform-arm64 runners=ubuntu-latest,ubuntu-24.04-arm`.
- `python3 talma_r10/test/closure_check.py --root . --record talma_prereqs/ARC-CLOSURE.md`: `CLOSURE CHECK OK: talma_prereqs/ARC-CLOSURE.md (113558 bytes; 35 registry rows, 29 base rows, 7 policy rules, 10 ownership rules, 9 decisions, 51 findings, 33 old-root hashes, 11 frozen records)`.
- `python3 talma_r5/test/pre_root_check.py --root .`: `PRE ROOT CHECK OK`.
- `bash assembler/check-step.sh`: exit 0, `assembler checks passed`. `bash talma_o6/check-platform.sh`: exit 0, `check-platform: all checks passed host=linux-glibc-x86_64`.
- CI two jobs: `check` on `ubuntu-latest` runs Rust 1.99.1, assembler build/check, `bash talma_x1/check-step.sh`; `platform-arm64` on `ubuntu-24.04-arm` runs Rust 1.99.1, assembler build/check, `bash talma_o6/check-platform.sh`; both 15-minute timeouts, correctness only, no quiet-machine timing assertion. PR head check-run conclusions are recorded in the implementer report.
- No compiler source, seed, pinned-root, runtime, assembler, driver, old-tier, archived-path, or `talma_prereqs/` change; no new `.talma` under `talma_prereqs/lib/`; no performance claim and no phase-2 tool benchmark. `STATE.md` is not edited.
