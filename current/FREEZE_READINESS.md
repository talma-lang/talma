# talma_k18 freeze-readiness: compiler-buffer exit-heap measurement and release proposal

## Baseline and intake facts

Intake `main` is clean at commit `55220dd45031a83b44040edc906047a0f37dd511`;
the merged `talma_k17` squash commit is
`aa394b0ee19df65989fde7d9d0525dce1bc8c07f`; `current/` baseline is `talma_k17`
with 59 files and `tiers/` holds 70 retained tiers. Post-merge main CI at
intake: ledger commit `55220dd` run `51483637296` succeeded with `check` 8 s
and `platform-arm64` 7 s; merge commit `aa394b0` run `51483626040`
`platform-arm64` succeeded in 67 s and `check` was pending/in-progress at
intake with no completed duration; the k17 merge-head CI reference is `check`
793 s (13m13s) and `platform-arm64` 109 s (1m49s). Baseline seed
`current/frozen.clif` is 1351823 bytes sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`;
`current/src/compiler.talma` sha256 is
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`;
`current/lib/cmp/rc.talma` sha256 is
`32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`;
`current/lib/cmp/borrow.talma` sha256 is
`f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`.

The `talma_k18` tier with gate arms `K18a`, `K18b`, `K18c`, and `K18d` rotates
`talma_k17` into retained `tiers/talma_k17/` (59 files, copy identity 59/59, 59
pinned sha256 rows; 71 previous retained tiers in the current map), keeps 62
files in `current/`, leaves `current/src/compiler.talma`, `current/lib/cmp/*.talma`,
and `current/frozen.clif` byte-identical to `tiers/talma_k17/` (copy identity
20/20, seed delta 0), and adds `current/BUFFER_RELEASE_PROPOSAL.md`,
`current/test/heap_attribution.py`, and `current/test/buffer_release_policy.py`
emitting `BUFFER RELEASE POLICY OK`. Fixed point stays `clif_A != clif_B` with
`clif_A` 1350425 bytes sha256
`e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and
`clif_B == clif_C == current/frozen.clif`; parent `tiers/talma_k14/frozen.clif`
is 1338739 bytes sha256
`032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`. All eight
stdlib hashes are unchanged; `F079` stays resolved with `closure:3`;
`docs/FINDINGS.md` keeps `rows=79` and `closure=3`; `F049` and `F070` carry the
proposal pointer, measured baseline, instrument limits, falsifier, and
decision request; `LICENSE POLICY OK` remains enforced.

## Exit-heap baseline, attribution, and ownership

`(measured)` `python3 -B current/test/heap_attribution.py --root "$PWD"` exits
0 with `malloc=2468649 free=56 live=2468593 requested_bytes=88864584
freed_requested_bytes=2240 live_requested_bytes=88862344`. The exact
requested-size-class partition has 72 classes summing to 2468593 blocks and
88862344 bytes; the caller-symbol partition has 169 rows including explicit
`<unknown>` at 0 blocks and 0 bytes and sums to 2468593 blocks and 88862344
bytes. Top 30 caller symbols cover 2246898 blocks (91.02%) and 73323424 bytes
(82.51%); top classes are 32, 40, and 16 bytes. Complete tables and structural
mapping are in `current/BUFFER_RELEASE_PROPOSAL.md`; two consecutive runs are
byte-identical. The ownership constraints follow `arcs/prereqs/OWNERSHIP-MODEL.md`
§3 rule 10 with raw process-lifetime `buf*`/`list*`/source/output storage, RC
cells with generated drop walkers but no current root drop path, raw tuple
scratch without drop walkers, borrow masks/entries, reuse/transmute tables
through base list helpers, and no runtime String/StringView allocation in the
compiler self-compile.

Release candidate ladder: five bounded candidates are recorded in
`current/BUFFER_RELEASE_PROPOSAL.md` (old `bufGrow`/`listGrow` backing free;
source/output buffers and transient builders; root drop walkers; exit
allocation registry/arena; raw tuple scratch tracking). Each records expected
blocks and bytes, ownership change, use-after-free/double-free risk,
self-compile fixed-point risk, T-C3/T-C4 feasibility, falsifier, and bounded
tier fit.

## Feasibility, instrument limits, falsifier, and decision

`(derived)` T-C3 requires freeing at least 2467593 live blocks and leaving
1..1000 live blocks (total free count at least 2467649). T-C4 free count at or
above 3600000 cannot hold because `free` count cannot exceed `malloc` count and
3600000 exceeds measured malloc 2468649. Neither target is marked met; the
target table and goal text stay unchanged. Instrument limits: libc
`malloc`/`free` requested bytes only; return-address caller resolution by
ELFsymbol can merge inlined or tail-called sites with no call stack or DWARF;
unknown or external sites go to `<unknown>`; peak RSS includes loader/runtime
with no phase attribution; Valgrind compiler-binary runs use
`--leak-check=no` with host-skip pin `21 errors from 5 contexts` on the k14
probe when host skip occurs and 30729 errors from 52 contexts on self-compile;
compiled probe is Valgrind clean; heaptrack is absent; no Valgrind in the
helper; single-host single-session. Falsifier: sound run with free count
exceeding malloc count, malloc at or above 3600000, partition mismatch,
nondeterministic report, release candidate use-after-free/double-free, or
fixed-point mismatch. An explicit human decision request is recorded below.
Decision request: the human is asked to choose either to revise `T-C4` to a bound consistent with the measured
malloc count (for example free count at or above 2467649 aligned with T-C3, or
another recorded value at or below 2468649) and authorize a bounded release
tier or release tiers, or to record a different explicit resolution. The
tradeoff is not accepted or waived.

## Gate evidence, timing, and CI projection

`(measured)` Baseline local k17 gate on the same host and session exits 0 with
final line `all checks passed (.clif size: 1351823 bytes)` in real 321.61 s.
Full k18 local gate `/usr/bin/time -p bash current/check-step.sh` exits 0 with
final line `all checks passed (.clif size: 1351823 bytes)` in real 341.73 s:
measured local addition +20.12 s, below the 30 s local addition target and the
60 s cap. Fast static `bash current/check-docs.sh` exits 0 in real 0.99 s;
`bash assembler/check-step.sh` exits 0 in real 33.93 s; `bash
benchmarks/compiler/run.sh --check` exits 0 in real 0.40 s with self-compile
CLIF equal to the seed and fixture two-run equality; `bash
benchmarks/workloads/run.sh --check` exits 0 in real 5.32 s with byte-equal
output at three sizes and no record write. Observed intake main CI: ledger
commit `55220dd` run `51483637296` succeeded with `check` 8 s and
`platform-arm64` 7 s; merge commit `aa394b0` run `51483626040` succeeded with
`check` 588 s (9m48s) and `platform-arm64` 67 s (1m07s); k17 merge-head
reference is `check` 793 s (13m13s) and `platform-arm64` 109 s (1m49s). Projection baseline uses the
larger observed values: `check` 793 s and `platform-arm64` 109 s. Projected
`check` is 793 + 20.12 = 813.12 s, below the 960 s 80% ceiling and the 1200 s
timeout; projected `platform-arm64` is 109 + 0.99 = 109.99 s, below the 720 s
80% ceiling and the 900 s timeout; static addition 0.99 s is below 5 s. No
timing run or timing pass/fail threshold is added to CI. K18a checks rotation, retained
`tiers/talma_k17/` copy identity 59/59 and 59 pinned hashes, pin counts h1 27 /
h2 28 / h3 29 / k1 30 / k2 35 / k3 39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47 /
k9 48 / k10 49 / k11 50 / k12 51 / k13 52 / k14 54 / k16 56 / k17 59, exact
62-file current list, seed check, compiler copy identity 20/20 with
`tiers/talma_k17/`, eight stdlib hashes unchanged, compiler and workload
`--check`, fixed point unchanged, and faults for extra and missing current
files, changed seed byte, changed compiler module, mutated retained k17 pin,
and changed current file list. K18b checks the buffer-release policy positive
and faults for missing proposal, dropped attribution class, altered baseline
number, missing candidate, missing falsifier, false T-C3/T-C4 met claim,
changed target table, and missing decision request, plus before-failing state
showing retained `tiers/talma_k17/` has no proposal record and k17-style
F049/F070 rows lack the proposal pointer. K18c runs the helper, checks measured
totals and partition sums, preserves Valgrind host-skip pins and compiled-probe
clean checks with named skips when Valgrind is absent, and rejects mutated
attribution output for dropped class, wrong live count, wrong requested-byte
sum, and false T-C4 feasibility. K18d checks findings, docs, root, milestone,
progress, workload, license, instruction-cost, and buffer-release policies
positive with `rows=79`, `closure=3`, F049/F070 owner, reproducer pointer,
trigger, closure criterion, instrument limits, falsifier, and proposal pointer,
and faults for wrong F049/F070 evidence, dropped row, stale `talma_k17`
current-tier phrase in `README.md` and `BENCHMARKS.md`, changed frozen pin,
changed license/frozen-tree hash, and root layout token; no timing threshold
and no CI timing assertion are asserted.

## Pinned `tiers/talma_k17/` hashes

89c905759889ee5ae598318a56404255c38ed57c83e9eb9e6f396a7ed478d032  tiers/talma_k17/BOTTLENECK_RESULTS.md
3bc7005c616a9c26fe7bb7ffcd1c1ba1fce6c352f467a0f4638ac62ad9c8b6d0  tiers/talma_k17/COMPILER_BENCHMARK.md
a4ac6a3d7a5c2f7bdf92635519885e1187bcf44ce2a4ef8b23632b86c0258c50  tiers/talma_k17/FREEZE_READINESS.md
3cd84fa9fe7e09054431463c148bcc4a74db1e1a375eeaddca0240d7f4c01492  tiers/talma_k17/INSTRUCTION_COST.md
06ed65444ea5a5ec3818720a51e007b379a0cf58380bcc9c6e715dffecfea79a  tiers/talma_k17/PROPOSAL.md
0efa4d38987ef7b0693d95e2e266e23f94a1c489ad934c4d8f8d2e762e04e3a5  tiers/talma_k17/check-docs.sh
ed79daff369a410f5f0d2c2577e06a91f11b292697608a04009d4da1be390c8a  tiers/talma_k17/check-step.sh
9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc  tiers/talma_k17/frozen.clif
d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6  tiers/talma_k17/lib/cmp/base.talma
f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3  tiers/talma_k17/lib/cmp/borrow.talma
468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d  tiers/talma_k17/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k17/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k17/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k17/lib/cmp/elab.talma
3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495  tiers/talma_k17/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k17/lib/cmp/lexer.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k17/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k17/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k17/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k17/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k17/lib/cmp/prelude.talma
32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca  tiers/talma_k17/lib/cmp/rc.talma
daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711  tiers/talma_k17/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k17/lib/cmp/typecheck.talma
26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb  tiers/talma_k17/lib/cmp/types.talma
ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5  tiers/talma_k17/lib/cmp/unroll.talma
04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212  tiers/talma_k17/src/compiler.talma
d65d8d8c15b9f43ab612848ebd35273924baf98fc91db595912530fd97319657  tiers/talma_k17/test/bottleneck_policy.py
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k17/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k17/test/ci_policy.py
887c940544d964d54b6f2681ed5b81a43cd9c0a16615ab498ebaa2bdb7ccfbc9  tiers/talma_k17/test/closure_policy.py
14002f417f832f8512d62f38f6ff61f171bb16d6c6e577fb4d4fdbe500befa39  tiers/talma_k17/test/compiler_benchmark_policy.py
14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c  tiers/talma_k17/test/dir_walk_extended.py
2717198695a58ba7cbcb01adcd1911e652133762c9322a80a74a37e3235beb30  tiers/talma_k17/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k17/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k17/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k17/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k17/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k17/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k17/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k17/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k17/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k17/test/f078_stat_binding_drop.talma
db9215b9ae0c6c445a22b8d90fe46609b64f58dfbea9f8c7d91fadf0a739cc39  tiers/talma_k17/test/f079_buffer_rebuild_control.talma
26c47fbd7dc27faea69afb2fddc5cb51c5ad7fd4278af2c68ada749481286c1d  tiers/talma_k17/test/f079_buffer_rebuild_drop.talma
c32e6858755e51a247c21e0b0d6f5d58759ff48a67b85d17e0fb344435aafd41  tiers/talma_k17/test/findings_policy.py
9f86455bcebbff2ce70be940b89234b8083df8cbd818a4bfa150b47e94985ab2  tiers/talma_k17/test/instruction_cost_policy.py
9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82  tiers/talma_k17/test/k10_dir_walk_probe.talma
6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382  tiers/talma_k17/test/k11_inline_probe.talma
cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542  tiers/talma_k17/test/k12_inline_probe.talma
5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b  tiers/talma_k17/test/k13_byte_mask_probe.talma
c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2  tiers/talma_k17/test/k14_select_probe.talma
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k17/test/k8_compiler_probe.talma
175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0  tiers/talma_k17/test/k9_compiler_probe.talma
f027dc06985e8c513d871e00084442363bc11b77a54ca216237b9e51e7f4e9e0  tiers/talma_k17/test/license_policy.py
58b52596c8e43465e3d5bcc4d74f559b1c62e4baa1beb8c330270f4df5484075  tiers/talma_k17/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k17/test/owned_diag_helper_param.talma
d99e7dec8300091d3e31f8b50628093043430e2558c4007c182711ede4d4185f  tiers/talma_k17/test/perf_instructions.py
c07afbe94171061a25b3bbbd905c44036eff68aebf680de86d2b7ed6352d9a7e  tiers/talma_k17/test/workload_benchmark_policy.py

# talma_k17 freeze-readiness: record-only fixed-input instruction cost instrument

## Baseline and current facts

Intake baseline `main` is clean at `b9754fe0ce909dc3ceef423b0a2ce1d3fabddd46`
with `current/` at `talma_k16` (56 files), `tiers/` holding 69 retained tiers,
`current/frozen.clif` 1351823 bytes sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`,
`current/src/compiler.talma` sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`,
`current/lib/cmp/rc.talma` sha256
`32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`, and
`current/lib/cmp/borrow.talma` sha256
`f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`. The
`talma_k17` tier with gate arms `K17a`, `K17b`, `K17c`, and `K17d` rotates
`talma_k16` into retained `tiers/talma_k16/` (56 files, copy identity 56/56, 56
pinned sha256 rows; 70 previous retained tiers in the current map), keeps 59
files in `current/`, and adds `current/INSTRUCTION_COST.md`,
`current/test/perf_instructions.py`, and `current/test/instruction_cost_policy.py`
(emitting `INSTRUCTION COST POLICY OK`). All 20 compiler source files,
`current/src/compiler.talma` plus the 19 `current/lib/cmp/*.talma` modules, and
`current/frozen.clif` are byte-identical to `tiers/talma_k16/` (copy identity
20/20); the fixed point is unchanged at `clif_B == clif_C == current/frozen.clif`
with `clif_A` 1350425 bytes sha256
`e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and
`clif_A != clif_B` against parent `tiers/talma_k14/frozen.clif` (1338739 bytes
sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`).
All eight stdlib hashes are unchanged; `LICENSE POLICY OK` remains enforced;
`F079` remains resolved with `closure:3`; `docs/FINDINGS.md` stays at `rows=79` and `closure=3`; the
`F049`/`F070` process-lifetime tradeoff and `T-C3`/`T-C4` outcomes are
unchanged; no timing threshold is asserted and no CI timing assertion is added.

## Protocol and first-record evidence

`(measured)` Protocol: fixed input `current/src/compiler.talma` with
`-I current/lib`; parent `tiers/talma_k14/frozen.clif` and child
`current/frozen.clif`; `LC_ALL=C`; single event `perf stat -e instructions:u`;
parser rejects missing count, non-single-event line, scaling percentage, and
unsupported marker; probe `perf stat -e instructions:u -- true` before build or
measurement with `perf instructions:u unavailable` skip line and no wall
substitution; 4 GB compile and 32 GB run vmem with 60 s per process and
`ulimit -c 0`; one warm-up per compiler; default 3 runs per side minimum 2;
interleaved old,new,control_a,control_b; `taskset -c 0` pin; determinism and
CLIF equality checks; same-binary control spread; emitted CLIF bytes, peak RSS,
and wall/user/sys time as environment context only; stub-perf `--self-test`.
Host `hakim-linux`, kernel `7.3.8-378.current`, perf version `7.3.9`,
`perf_event_paranoid=2`, probe `161482 instructions:u`. Exact command:
`python3 -B current/test/perf_instructions.py --old-seed tiers/talma_k14/frozen.clif --new-seed current/frozen.clif --input current/src/compiler.talma --include current/lib --runs 3 --cpu 0`.
Warm-ups old `3646226151` and new `2913376606`; old runs `3646226148`,
`3646226133`, `3646226141`; new runs `2913376594`, `2913376615`, `2913376611`;
control_a runs `2913376596`, `2913376611`, `2913376610`; control_b runs
`2913376626`, `2913376618`, `2913376626`. Old median `3646226141`
instructions:u, new median `2913376611`, delta `-732849530` (`-20.0989%`), old
spread `0.000000%`, new spread `0.000001%`, same-binary control spread
`0.000001%`. Emitted CLIF old `1350425` bytes sha256
`e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and new
`1351823` bytes sha256
`9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`; `clif_A != clif_B`
and the delta is not emission-neutral. Context medians wall `0.190000` s old and
`0.170000` s new, user `0.170000` s old and `0.150000` s new, sys `0.020000` s
old and `0.010000` s new, peak RSS `118928` KiB old and `118744` KiB new; the
k16 wall delta from `current/COMPILER_BENCHMARK.md` is `0.193249` s to
`0.177639` s (`-8.08%`). Wall is not the cost metric.

## Instrument limits, falsifier, and non-claims

`instructions:u` counts user-space retired instructions only; it excludes
kernel and syscall work, does not see memory footprint, emitted-code size,
processor frequency, or cache state, includes process loader startup, has no
phase attribution, cannot attribute work to compiler phases or source
functions, and does not measure wall time. Peak RSS includes the loader and
runtime. Measurements are single-host single-session; a skip condition is a
missing perf binary or failed probe. Falsifier: a probe failure, a missing
`instructions:u` parse, a nondeterministic repeat CLIF, a failed single-event
parse, a CLIF mismatch hidden behind a claimed emission-neutral delta, a
wall-as-cost substitution, or a claimed threshold that CI enforces. Repeated
same-binary runs whose control spread exceeds the recorded reading band or a
per-run CLIF difference would refute the instrument's determinism claim.
Non-claims: record-only instrument, not a gate, no threshold, no CI timing
assertion, `LICENSE POLICY OK` remains enforced, no performance improvement claim, no compiler source or seed change,
no `T-C3`/`T-C4` or `F049`/`F070` change, no phase-2 tool claim.

## Gate evidence and inherited adaptations

`(measured)` Local final gate: `/usr/bin/time -p bash current/check-step.sh`
exits 0 with final line `all checks passed (.clif size: 1351823 bytes)` in
real 328.32 s against the same-host same-session baseline worktree run
`/usr/bin/time -p bash current/check-step.sh` at
`b9754fe0ce909dc3ceef423b0a2ce1d3fabddd46` in real 311.51 s (addition +16.81 s,
below the 30 s local addition target); `bash -n current/check-step.sh` exits 0;
`bash current/check-docs.sh` exits 0 in real 0.89 s with `DOCS POLICY OK`,
`COMPILER BENCHMARK POLICY OK`, `WORKLOAD BENCHMARK POLICY OK`,
`FINDINGS POLICY OK: rows=79 ... closure=3`, `CLOSURE POLICY OK`,
`BOTTLENECK POLICY OK`, `MILESTONE POLICY OK`, `LICENSE POLICY OK`,
`INSTRUCTION COST POLICY OK`, and `ROOT HYGIENE OK` with `tiers=70 arcs=5`;
`bash assembler/check-step.sh` exits 0 in real 37.59 s;
`bash benchmarks/compiler/run.sh --check` exits 0 in real 0.36 s with
self-compile CLIF equals seed and fixture two-run equality;
`bash benchmarks/workloads/run.sh --check` exits 0 in real 5.49 s with
`workloads=5 sizes=3 output=byte-equal no timing performed no record written`;
`python3 -B current/test/perf_instructions.py --help` exits 0; and the
unavailable-perf invocation exits 0 with
`[skip] perf instructions:u unavailable: perf binary not found: /tmp/no-such-perf (perf_event_paranoid=2)`.
Projected CI `check` from the observed PR-head merge CI 536 s (8m56s) plus the
measured local addition 16.81 s is 552.81 s, below the 566 s target and the
960 s 80% ceiling; static docs addition 0.89 s is below 5 s and projects
`platform-arm64` at or below 120 s from 115 s against the 720 s ceiling; no
timing run or timing pass/fail threshold is added to CI. Observed arms: K17a
checks rotation, retained `tiers/talma_k16/` copy identity 56/56 and
56 pinned hashes, pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 / k3 39 /
k4 40 / k5 42 / k6 44 / k7 45 / k8 47 / k9 48 / k10 49 / k11 50 / k12 51 /
k13 52 / k14 54 / k16 56, exact 59-file current list, seed check, compiler copy
identity 20/20 with `tiers/talma_k16/`, eight stdlib hashes unchanged, compiler
and workload `--check`, fixed point, and fault arms for extra and missing
current files, changed seed byte, changed compiler module, mutated retained k16
pin, and changed current file list. K17b checks the instruction-cost policy
positive, script syntax and help, stub-perf self-test, and fire-on-fault arms
for missing warm-up, non-interleaved order, accepted multi-event or scaled
output, wall used as instruction count, missing CLIF equality/determinism check,
missing same-binary control, a numeric timing threshold in the record, and a
claim that a timing rule is enforced by CI. K17c checks the unavailable-perf skip path
and local parent/child seed measurement when the probe succeeds, byte-identical
repeat CLIF, recorded old/new CLIF equality or difference, and preserved
Valgrind host-skip pins and compiled-probe clean checks without asserting an
instruction range or timing threshold. K17d checks findings, docs, root,
milestone, progress, workload, license, and instruction-cost policies positive
with `rows=79`, `closure=3`, `F079` resolved, `F049`/`F070` and all carried rows
unchanged, and fire-on-fault arms for missing record tokens, mutated protocol
field, mutated first-record seed or input hash, stale `talma_k16` current-tier
phrase in `README.md` and `BENCHMARKS.md`, dropped row, changed frozen pin,
changed license/frozen-tree hash, and root layout token. No timing threshold is asserted and no CI timing assertion
is added.

## Pinned `tiers/talma_k16/` hashes

4c397ebc6338117b92910a1913982826086dffa92744dba28bcfc6321bf75c75  tiers/talma_k16/BOTTLENECK_RESULTS.md
3bc7005c616a9c26fe7bb7ffcd1c1ba1fce6c352f467a0f4638ac62ad9c8b6d0  tiers/talma_k16/COMPILER_BENCHMARK.md
df87b6247337592b432b6da3975c111c65d7431c9f4d264bbdaed9e0eb434399  tiers/talma_k16/FREEZE_READINESS.md
4ce8c50e59bf9c527d83622c784b3f65f940d27b42956ab94822f38c98372bfc  tiers/talma_k16/PROPOSAL.md
de114c0295eadf7ebba58c3de08d1dcd205d8c13be09d0d7585d1a040864aa95  tiers/talma_k16/check-docs.sh
081726903ce8dc78afae055a47f753f8b5e27ece3ae95cdda53750c432785d83  tiers/talma_k16/check-step.sh
9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc  tiers/talma_k16/frozen.clif
d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6  tiers/talma_k16/lib/cmp/base.talma
f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3  tiers/talma_k16/lib/cmp/borrow.talma
468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d  tiers/talma_k16/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k16/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k16/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k16/lib/cmp/elab.talma
3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495  tiers/talma_k16/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k16/lib/cmp/lexer.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k16/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k16/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k16/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k16/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k16/lib/cmp/prelude.talma
32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca  tiers/talma_k16/lib/cmp/rc.talma
daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711  tiers/talma_k16/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k16/lib/cmp/typecheck.talma
26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb  tiers/talma_k16/lib/cmp/types.talma
ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5  tiers/talma_k16/lib/cmp/unroll.talma
04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212  tiers/talma_k16/src/compiler.talma
d65d8d8c15b9f43ab612848ebd35273924baf98fc91db595912530fd97319657  tiers/talma_k16/test/bottleneck_policy.py
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k16/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k16/test/ci_policy.py
887c940544d964d54b6f2681ed5b81a43cd9c0a16615ab498ebaa2bdb7ccfbc9  tiers/talma_k16/test/closure_policy.py
14002f417f832f8512d62f38f6ff61f171bb16d6c6e577fb4d4fdbe500befa39  tiers/talma_k16/test/compiler_benchmark_policy.py
14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c  tiers/talma_k16/test/dir_walk_extended.py
4b95c1ee07187042e8516ae057803ce70fcf8858786d69bb7b313db0141ae4e8  tiers/talma_k16/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k16/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k16/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k16/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k16/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k16/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k16/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k16/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k16/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k16/test/f078_stat_binding_drop.talma
db9215b9ae0c6c445a22b8d90fe46609b64f58dfbea9f8c7d91fadf0a739cc39  tiers/talma_k16/test/f079_buffer_rebuild_control.talma
26c47fbd7dc27faea69afb2fddc5cb51c5ad7fd4278af2c68ada749481286c1d  tiers/talma_k16/test/f079_buffer_rebuild_drop.talma
c32e6858755e51a247c21e0b0d6f5d58759ff48a67b85d17e0fb344435aafd41  tiers/talma_k16/test/findings_policy.py
9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82  tiers/talma_k16/test/k10_dir_walk_probe.talma
6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382  tiers/talma_k16/test/k11_inline_probe.talma
cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542  tiers/talma_k16/test/k12_inline_probe.talma
5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b  tiers/talma_k16/test/k13_byte_mask_probe.talma
c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2  tiers/talma_k16/test/k14_select_probe.talma
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k16/test/k8_compiler_probe.talma
175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0  tiers/talma_k16/test/k9_compiler_probe.talma
709906cc937938e1a1c27b92a06573fe0b095989cc25bbb089538a421b7060ef  tiers/talma_k16/test/license_policy.py
b0aab457d744dfad9905377422d36fd0c3263503061f7db5e81ff0ff6caaa835  tiers/talma_k16/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k16/test/owned_diag_helper_param.talma
c07afbe94171061a25b3bbbd905c44036eff68aebf680de86d2b7ed6352d9a7e  tiers/talma_k16/test/workload_benchmark_policy.py

# talma_k16 retained freeze-readiness: compiler RC ownership closure for F079

## Baseline and current facts

Baseline `main` `3759281033d6fb1fc071036cac7466a8da37f462`; baseline `current/` is `talma_k14` with 54 files and `tiers/` holds 68 retained tiers. The `talma_k16` tier with gate arms `K16a`, `K16b`, `K16c`, and `K16d` is the compiler RC ownership closure for unbound owned drop-tracked argument temporaries passed to borrow-classified parameters. It resolves `F079` (`closure:3`) by changing only `current/lib/cmp/rc.talma` (sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca`) and `current/lib/cmp/borrow.talma` (sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3`) and keeping `current/src/compiler.talma` at sha256 `04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; the other 16 `current/lib/cmp/*.talma` modules are byte-identical to retained `tiers/talma_k14/` (54 files, copy identity 54/54), `current/` has 56 files, and `tiers/` holds 69 previous retained tiers. It adds `current/test/f079_buffer_rebuild_drop.talma` and `current/test/f079_buffer_rebuild_control.talma`, regenerates `current/frozen.clif` to 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc` from parent seed `tiers/talma_k14/frozen.clif` (1338739 bytes, sha256 `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`), and records fixed point `clif_A != clif_B` with `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e` and `clif_B == clif_C == current/frozen.clif`. The `compiler/RC ownership tier` closure evidence: before-failing parent k14 `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1 blocks`; after-passing child k16 `MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`, `MFL 3 3 0`, Valgrind clean, byte-identical output, and fire-on-fault `K16b`; bound-let control `current/test/f079_buffer_rebuild_control.talma` stays balanced on both; `tiers/talma_c3/test/arr_rebuild.talma` records `MFL 4 4 0 136` on both; `LICENSE POLICY OK` remains enforced. Compiler benchmark medians: self-compile 0.177639 s, peak RSS 117884 KiB, interposer malloc/free/live/requested 2468649/56/2468593/88864584, scaling medians single M=250 0.005291 s, M=500 0.012302 s, M=1000 0.034138 s, modules K=10 0.005216 s, K=20 0.010158 s, K=40 0.025041 s. The `docs/PERFORMANCE_PROGRESS.md` record carries the corrected target outcomes; no timing threshold is asserted and no CI timing assertion is added.

## Changed files and seed chain

Changed compiler files: `current/lib/cmp/rc.talma` sha256 `32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca` and `current/lib/cmp/borrow.talma` sha256 `f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3` (2 changed modules). Second-module justification: `borrow.talma` sorts the converged borrow-signature table by name once and binary-searches lookups instead of scanning the table; lookup semantics are unchanged, and the second module offsets the runtime cost of the caller-side temporary drops so compiler self-compile stays below the parent and inside the 10% margin. New fixtures: `current/test/f079_buffer_rebuild_drop.talma` sha256 `26c47fbd7dc27faea69afb2fddc5cb51c5ad7fd4278af2c68ada749481286c1d` and `current/test/f079_buffer_rebuild_control.talma` sha256 `db9215b9ae0c6c445a22b8d90fe46609b64f58dfbea9f8c7d91fadf0a739cc39`. Seed chain from parent `tiers/talma_k14/frozen.clif`: `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e`; `clif_B` 1351823 bytes sha256 `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`; `clif_B == clif_C`; A and B self-emit equal `current/frozen.clif`; `clif_A != clif_B` shows the active ownership pass.

## F079 before/after evidence and fault compilers

`(measured)` Parent k14 on the retained reproducer and `current/test/f079_buffer_rebuild_drop.talma`: exit 0, empty stdout, interposer `MFL 3 2 1 82`, Valgrind `definitely lost: 40 bytes in 1 blocks` with no invalid access. Child k16: exit 0, byte-identical output, interposer `MFL 3 3 0 82` (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`), Valgrind `ERROR SUMMARY: 0 errors from 0 contexts` with no invalid access. Bound-let control `current/test/f079_buffer_rebuild_control.talma`: `MFL 3 3 0 82` and Valgrind clean on both parent and child. Emitted-CLIF structural guard positive and fault compilers (fix disabled restores `MFL 3 2 1`; corrupted drop target rejected by guard and output/interposer/Valgrind; overbroad bare-TVar drop rejected by control, interposer, Valgrind, or inherited dec guard) each compile, assemble, link, run, and are rejected. Inherited probes and five workloads keep parent/child parity, compiled-probe Valgrind clean, interposer counts recorded; `tiers/talma_c3/test/arr_rebuild.talma` records `MFL 4 4 0 136` before and after without claiming `F011` or `arr_rebuild` closed.

## Compiler benchmark, instrument limits, falsifier, non-claims

Compiler benchmark parent-versus-child deltas are within the 10% margin: self-compile median 0.193249 to 0.177639 s (-8.08%), peak RSS 118140 to 117884 KiB (-0.22%), malloc 2479408 to 2468649 (-0.43%), free 55 to 56 (+1.82%), live 2479353 to 2468593 (-0.43%), requested bytes 88909720 to 88864584 (-0.05%), scaling medians within -2.07% to -3.16%. Instruments: interposer sees libc `malloc`/`free` and requested bytes only and cannot see invalid accesses or attribution; Valgrind sees definite leaks and invalid accesses under its runtime and cannot see refcount imbalance that nets to zero; static CLIF guard distinguishes caller-side temporary drop only for the measured shapes. Falsifier: any leak, invalid access, double drop, dec below zero, guard miss, parity mismatch, or metric above the 10% margin. Non-claims: no timing threshold, no CI timing assertion, no new module or pass, no stdlib or workload-source change, no phase-2 tool claim, `F049`/`F070` and `T-C3`/`T-C4` unchanged, `F011` unchanged.

## Gate evidence and inherited adaptations

`(measured)` Local final gate: `/usr/bin/time -p bash current/check-step.sh`
exits 0 with final line `all checks passed (.clif size: 1351823 bytes)` in
real 310.35 s against the recorded k14 local 293.55 s (delta +16.80 s, below
the 30 s local addition target); `bash -n current/check-step.sh` exits 0;
`bash current/check-docs.sh` exits 0 with `DOCS POLICY OK`, `COMPILER
BENCHMARK POLICY OK`, `WORKLOAD BENCHMARK POLICY OK`, `FINDINGS POLICY OK`,
`CLOSURE POLICY OK`, `BOTTLENECK POLICY OK`, `MILESTONE POLICY OK`,
`LICENSE POLICY OK`, and `ROOT HYGIENE OK`; `bash assembler/check-step.sh`
exits 0 in real 33.61 s; and `bash benchmarks/workloads/run.sh --check` exits 0
in real 4.85 s with `workloads=5 sizes=3 output=byte-equal no timing performed
no record written`. Projected CI `check` from the observed k14 substantive-head
CI run `51388853187` (`check` 732 s this host, `platform-arm64` 113 s) plus the
measured local addition is 748.80 s, below the 780 s projected target and the
960 s 80% ceiling; `platform-arm64` stays near 115 s against the 720 s
ceiling; no timing run or timing pass/fail threshold is added to CI. Observed
arms: K16a checks rotation, retained k14 copy identity 54/54 and 54 pins, pin
counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 / k3 39 / k4 40 / k5 42 / k6 44 /
k7 45 / k8 47 / k9 48 / k10 49 / k11 50 / k12 51 / k13 52 / k14 54, the exact
56-file current list, new seed, two-module compiler allowlist (`rc.talma`,
`borrow.talma`) plus 16 unchanged `lib/cmp` modules (17 unchanged compiler
source files including `src/compiler.talma`), all eight stdlib hashes
unchanged, the fixed point, and workload/compiler `--check`, with eight
fire-on-fault arms; K16b checks the structural F079 guard positive, parent-k14
before-failing `MFL 3 2 1 82` and Valgrind definitely lost 40 bytes in 1
blocks, child-k16 after-passing `MFL 3 3 0 82` with Valgrind clean, bound-let
control clean on both, and three fault compilers (fix disabled, corrupted drop
target, overbroad bare-TVar drop) compiled, linked, run, and rejected; when
Valgrind is absent, `K16b` follows the inherited host-skip behavior with a
`K16b Valgrind skip` message and keeps the structural CLIF guard, interposer
`MFL` assertions, parent/child parity, and all three fault-compiler rejection
checks active without reading missing `.vg` logs, while hosts with Valgrind
keep every parent leak/child clean/control clean assertion; K16c
checks parent/child parity for the k14/k13/k12/k11/k10/k9/k8 probes and five
workloads, compiled-probe Valgrind cleanliness, interposer counts parent
27369/0/27369/990144 child 27171/0/27171/987712, `arr_rebuild` `MFL 4 4 0
136` on both, exact/block/semantic parity guards, pinned compiler-binary host
skip `21 errors from 5 contexts` on the k14 probe with +1 error/+1 context
fault rejection, and benchmark policy within the 10% margin; K16d checks
findings/docs/root/milestone/progress/workload/license policies positive
(`rows=79`, `closure=3`, `F079` resolved, `tiers=69`, `k14_pins=54`, 56
current files, new seed, `LICENSE POLICY OK`, K16 arms) and 21 fire-on-fault
arms: wrong F079 status, missing closure token, dropped carried row, stale
k15 current phrase, stale k14 current phrase and lowercase k14 current phrase,
live open F079 tracking paragraph, stale F079 stays-open phrase, stale k14
status phrase, stale k14 current-tier count phrase, stale current-map 68 tier
count, changed F011 carried disposition, mutated frozen-pin record rejected by
closure, bottleneck, and milestone policies, changed license hash, changed
frozen-tree hash, plan missing K16 token, plan stale k14 phrase, progress
one-module allowlist phrase, and mutated root layout token.

`(derived)` Inherited gate adaptations recorded in `current/check-step.sh` and
the policies, with preserved assertions and thresholds:

- Current file count 54 -> 56 (the two new fixtures
  `current/test/f079_buffer_rebuild_drop.talma` and
  `current/test/f079_buffer_rebuild_control.talma`), retained tiers 68 -> 69,
  parent seed `tiers/talma_k14/frozen.clif`, current seed 1351823 bytes sha256
  `9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc`,
  `clif_A` 1350425 bytes sha256 `e1a20dc4c9798f8532af59ed2d8692cdc3573b611096585ddef829d54a973d1e`,
  current allowlist hashes for `rc.talma` `32a9fce1...` and `borrow.talma`
  `f7b21a76...`, and current-tier alias `talma_k14` -> `talma_k16`.
- Retained `tiers/talma_k14/` 54/54 copy identity and 54 pin rows added to
  inherited pin checks while retained k13/k12/k11/k10/k9/k8/k7/k6/k5/k4/k3/k2
  pins stay.
- K9c, K12a, K13a, and K14a revert arms restore `rc.talma` and `borrow.talma`
  from the retained target tier along with each tier's other changed compiler
  files so reverted-source compiles emit the retained parent seed.
- Compiler-benchmark policy parent seed moves to `tiers/talma_k14/`, changed
  sources are `lib/cmp/rc.talma` and `lib/cmp/borrow.talma`, and the K9b
  mutation fixtures and margin/ordering fault rows use the k16 record values;
  fault-fixture count stays 12.
- X7a and D1a current self-emit declaration counts adapt for ten new compiler
  helper functions in `rc.talma` and `borrow.talma`: function declarations
  1207 -> 1217, function-token occurrences 1208 -> 1218, mangled source defn
  declarations 955 -> 965; preserved X7a/D1a checks still assert exact counts
  and reject drift.
- Policies/docs/root adaptations: `findings_policy.py`, `closure_policy.py`,
  `bottleneck_policy.py`, `compiler_benchmark_policy.py`, `license_policy.py`,
  `docs_policy.py`, `milestone_policy.py`, and `tools/root_hygiene.py` carry
  k16 records, tokens, two-module allowlists, resolved `F079`, stale k15/k14
  current-phrase checks, `k14_pins=54`, and `tiers=69`; every inherited
  assertion, threshold, parity check, and hash remains active.
- Stale current-tier claims reconciled: README, `BENCHMARKS.md`, archive and
  tier indices, architecture, start-here, performance records, bottleneck
  results, `current/PROPOSAL.md`, and this file name `talma_k16`, 56 files, 69
  retained tiers, seed 1351823/`9f7e7d74...`, parent retained k14
  1338739/`032c45b8...`, `rc.talma` plus `borrow.talma` changes, and F079
  closure evidence; historical k14 and earlier tier records remain pinned in
  `tiers/` unchanged.

## Pinned `tiers/talma_k14/` hashes

5a8cb249e0e374b46188e9bd676dccf1d3ae0861bfa08cfb80a9910ced7ecc18  tiers/talma_k14/BOTTLENECK_RESULTS.md
37b01306ea3c23584b4fbcc504f34d7b12bdc4a27984ae07b9005c7b93e9221c  tiers/talma_k14/COMPILER_BENCHMARK.md
7c795f843bef8ab86bae683908f01d21556dfb63bfe066171ea2e2f9c1e4a7e6  tiers/talma_k14/FREEZE_READINESS.md
43ca99f2cbbfa878a114007354e950fc8b43c5a5729d8fa14d43f4ac3ce5da87  tiers/talma_k14/PROPOSAL.md
de114c0295eadf7ebba58c3de08d1dcd205d8c13be09d0d7585d1a040864aa95  tiers/talma_k14/check-docs.sh
f1d627251af715ff680746ba6d996cf3bb4094fa15a657f002fce282eeeecc38  tiers/talma_k14/check-step.sh
032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337  tiers/talma_k14/frozen.clif
d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6  tiers/talma_k14/lib/cmp/base.talma
afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79  tiers/talma_k14/lib/cmp/borrow.talma
468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d  tiers/talma_k14/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k14/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k14/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k14/lib/cmp/elab.talma
3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495  tiers/talma_k14/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k14/lib/cmp/lexer.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k14/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k14/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k14/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k14/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k14/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k14/lib/cmp/rc.talma
daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711  tiers/talma_k14/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k14/lib/cmp/typecheck.talma
26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb  tiers/talma_k14/lib/cmp/types.talma
ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5  tiers/talma_k14/lib/cmp/unroll.talma
04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212  tiers/talma_k14/src/compiler.talma
285cdbf1797f4e4ae4b609403a7e8013816e71156077272171b2866d3071484d  tiers/talma_k14/test/bottleneck_policy.py
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k14/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k14/test/ci_policy.py
58a9c2a8387fc8345a18f8324e0d4c33ea8c5f9c0a9376fee92e1a222c397d0c  tiers/talma_k14/test/closure_policy.py
2d9ccc7e58fe00bb9afacc676ffcbd459c0f5766b50af5b33b4a98fde6f9e7b4  tiers/talma_k14/test/compiler_benchmark_policy.py
14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c  tiers/talma_k14/test/dir_walk_extended.py
a39157c4426ae32eeddcf3e4e341829eea17fbfaf060da6462f73907f7ebbcf9  tiers/talma_k14/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k14/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k14/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k14/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k14/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k14/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k14/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k14/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k14/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k14/test/f078_stat_binding_drop.talma
5780b28445aa48d5710cf2d8ea42bcc84893f96da752f29722bceff8a7ed308d  tiers/talma_k14/test/findings_policy.py
9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82  tiers/talma_k14/test/k10_dir_walk_probe.talma
6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382  tiers/talma_k14/test/k11_inline_probe.talma
cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542  tiers/talma_k14/test/k12_inline_probe.talma
5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b  tiers/talma_k14/test/k13_byte_mask_probe.talma
c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2  tiers/talma_k14/test/k14_select_probe.talma
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k14/test/k8_compiler_probe.talma
175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0  tiers/talma_k14/test/k9_compiler_probe.talma
2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a  tiers/talma_k14/test/license_policy.py
d425976c3e061d3d69dd1206915bb9a772ee7d854e83aa43e46b794b8da6ceea  tiers/talma_k14/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k14/test/owned_diag_helper_param.talma
c07afbe94171061a25b3bbbd905c44036eff68aebf680de86d2b7ed6352d9a7e  tiers/talma_k14/test/workload_benchmark_policy.py

# talma_k14 freeze-readiness: compiler branchless select lowering for pure scalar value-position conditionals in the sort_map T-W5 ratio gap

Built from `tiers/talma_k13/frozen.clif` (1327650 bytes, sha256
`ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`). The tier
rotates `talma_k13` into retained `tiers/talma_k13/` with 52 files and copy
identity 52/52 (52 pinned sha256 rows), keeps 54 files in `current/`, and adds
gate arms `K14a`, `K14b`, `K14c`, and `K14d`. Baseline commit on `main` is
`f25418a9b84b75246e45baef16e42c952beddbc8` (squash merge
`f25418a9b84b75246e45baef16e42c952beddbc8`, PR #15
`Add AGPL-3.0-only license and project intent statement`, parent
`029bf9d0d8164e77f051d6447f34ba0392481deb`); `tiers/` holds 68 previous
retained tiers. The tier preserves the #15 `AGPL-3.0-only` license statement
verbatim (`LICENSE` 34562 bytes sha256
`26c19cfed9a4bf777a4cc61e2b6f2eeed68ca58a4ab65fed300fe40f3e5a3321`, README
license blockquote, `docs/TOOL_LANGUAGE_PLAN.md` `License (2026-12-23)`
decision, `License evolution` watch item, and `Host measurement tooling`
hyperfart paragraph, `tools/root_hygiene.py` `LICENSE` allowlist, and
`assembler/Cargo.toml` unchanged at sha256
`20730ec11f107813a7aec64f7639df09ab77a3c31d1dbed38983db68f87e1ec9` with no
license field). The compiler source, seed, probe, and recorded measurements
are unchanged from the earlier `talma_k14` branch head
`7bd8885e94fa6da219506120473cdc637c6648e9`. The two changed compiler files are
`current/lib/cmp/emit.talma` (sha256
`3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`) and
`current/lib/cmp/bytes.talma` (sha256
`468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`);
`current/src/compiler.talma` keeps sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; the other 16
`current/lib/cmp/*.talma` modules stay byte-identical to `tiers/talma_k13/` (17
unchanged compiler source files including `current/src/compiler.talma`); all
eight stdlib modules keep their recorded k13 hashes. The new probe is `current/test/k14_select_probe.talma`
(sha256 `c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2`)
and the license policy checker `current/test/license_policy.py` (sha256
`2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`);
its expected stdout is the 10-byte stream `K14 PROBE\n` and exit 0.

`current/frozen.clif` is 1338739 bytes sha256
`032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`. Fixed point:
`clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif`, A/B
self-emit equal the seed, and `clif_A` is 1339587 bytes sha256
`398a1d83be77710ac8d7bf36a88a33456a711cd7af12e8af70d0344d525da031`; the k2
precedent values are clif_A 1273026 sha256
`be682dc626301271a9dd1724b6b2cf3b4260abd3237f9f4bbfd96b81bde76937`, clif_B
1266105 sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`.

The branchless select lowering is local to value-position `TIf` emission in
`current/lib/cmp/emit.talma`: it emits one CLIF `select` instruction when the
condition Term is emitted normally once and both arm Terms are select-safe
scalar expressions (literals, variables, total pure integer builtins with
matching arity, and nested select-safe conditionals) bounded to at most 16
Term nodes per arm, and keeps the existing branch/block lowering for any other
value conditional and for tail-position conditionals. There is no new pass,
module, primitive, assembler change, or workload-source change; both arms are
total, pure, and effect-free so eager evaluation leaves evaluation order,
reference counts, and memory state unchanged.

Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, `T-D3`,
`T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-C3`, and `T-C4` not met):
`T-W5` is met with `sort_map` same-session before median 0.274415 s and
T/C-O2 1.06x to after median 0.183057 s, C-O2 0.257602 s, Rust 0.259745 s,
T/C-O2 0.71x, T/Rust 0.70x, and output equality; `T-W1` is met at 0.162792 s,
T/C-O2 1.78x, T/Rust 0.82x; `T-W2` is met at 0.011482 s, T/C-O2 1.20x,
T/Rust 1.01x; `T-W3` remains not met at 0.141501 s with ratios 1.99x and
2.81x; `T-W4` is met at 0.087818 s, T/C-O2 0.96x, T/Rust 0.89x; extended
`dir_walk` N=21 after median is 0.011575 s with ratios T/C-O2 1.22x and
T/Rust 1.03x and floor separation 14.30x; `T-C3`/`T-C4` remain not met under
the unchanged `F049`/`F070` process-lifetime tradeoff. Every compiler
benchmark matched delta is within the pre-stated 10% margin and child
self-compile median 0.185602 s is below parent 0.186240 s. `F079` stays open
with `rows=79` and `closure=3`; no timing threshold is asserted and no CI
timing assertion is added.

## Gate evidence and inherited adaptations

`(measured)` Local final gate: `/usr/bin/time -p bash current/check-step.sh`
exits 0 with final line `all checks passed (.clif size: 1338739 bytes)` in
real 293.55 s against the recorded k13 local 282.91 s (delta +10.64 s, below
the 30 s local addition target; -10.44 s against the earlier k14 local
303.99 s); `bash -n current/check-step.sh` exits 0 and
`bash current/check-docs.sh` exits 0 with `DOCS POLICY OK`, `MILESTONE POLICY OK`,
`LICENSE POLICY OK`, and `ROOT HYGIENE OK`. Projected CI `check` from the
verified #15 merge baseline 710 s with the measured local addition is at or
below 740 s against the 960 s 80% ceiling, and `platform-arm64` stays near
115 s against the 720 s ceiling; no timing run or timing pass/fail threshold
is added to CI. `(measured)` CI run `51388853187` for substantive PR head
`b581bc7d719872bbfbce864c7d577502c65521b5` is green: `check` job
17:01:25Z-17:13:37Z (732 s) and `platform-arm64` job 17:01:23Z-17:03:16Z
(113 s), both below the 960 s and 720 s ceilings. Observed arms: K14a checks rotation, retained k13 copy identity 52/52 and
52 pins, pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 / k3 39 / k4 40 /
k5 42 / k6 44 / k7 45 / k8 47 / k9 48 / k10 49 / k11 50 / k12 51 / k13 52,
the exact 54-file current list, new seed, two-module compiler allowlist plus 17
unchanged compiler files, all eight stdlib hashes unchanged, the fixed point,
and workload/compiler `--check`, with fire-on-fault arms; K14b checks the
structural `select` guard positive on the probe and `sort_map`, a parent-k13
before-failing arm, and three fault compilers (select lowering disabled, select
operands swapped, overbroad select including a load/effecting arm) compiled,
linked, run, and rejected; K14c checks probe parent/child compile/run parity,
k13/k12/k11/k10/k9/k8 probes and five workload output parity, compiled-probe
Valgrind cleanliness, interposer counts, exact/block/semantic parity, K9c 1%
interposer bound preservation, pinned compiler-binary Valgrind host skips
(`21 errors from 5 contexts` on the k14 probe for parent and child; inherited
`33 errors from 8 contexts` on k13, `70 errors from 14 contexts` on k12,
`74 errors from 14 contexts` on k11, and `133 errors from 17 contexts` on k9)
with fault arms rejecting +1 error and +1 context, and corrupted/permissive
fault compilers; K14d checks findings/docs/root/milestone/progress/workload/license policies
positive (`rows=79`, `closure=3`, `F079` open, `tiers=68`, `k13_pins=52`, 54
current files, new seed, `LICENSE POLICY OK`, K14 arms) and 22 fire-on-fault
arms including the eight inherited, two K14d outcome arms on scratch copies of
`README.md`, and twelve license-policy arms on scratch copies covering missing
`LICENSE`, MIT `LICENSE`, MIT README statement, conflicting `Cargo.toml`
license, removed `License (2026-12-23)` decision, removed `MITNC-1.0` rejection,
removed `License evolution` watch item, removed hyperfart wording, root
`LICENSE-MIT` and `COPYING` variants, removed root-hygiene `LICENSE` allowlist
entry, and removed README `LICENSE` layout wording.

`(derived)` Inherited gate adaptations recorded in `current/check-step.sh` and
the policies, with preserved assertions and thresholds:

- Current file count 52 -> 53 -> 54 (the additional file
  `current/test/license_policy.py` hash
  `2b2806c6b7a5a08a7afc5c5baff815b7b8d74148c054722af2b3ac98ca6dda6a`), retained
  tiers 67 -> 68, parent seed
  `tiers/talma_k13/frozen.clif`, current seed 1338739 bytes sha256
  `032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`, current
  allowlist hashes for `emit.talma` `3617223f...` and `bytes.talma` `468b19bd...`,
  current-tier alias `talma_k13` -> `talma_k14`, `clif_A` size/hash
  1339587/`398a1d83...`, K3a seed delta vs retained k2 61545 -> 72634, and exact
  current lists add `test/k14_select_probe.talma`.
- Retained `tiers/talma_k13/` 52/52 copy identity and 52 pin rows added to the
  inherited pin checks while retained `tiers/talma_k12/` 51/51 pins stay.
- K9c and K12a revert arms restore files from retained `tiers/talma_k11/` as
  before; K13a retains its revert-to-k12 arm; K14a adds the analogous
  revert-to-k13 arm.
- Compiler-benchmark policy parent seed moves to `tiers/talma_k13/`, changed
  sources remain `lib/cmp/emit.talma` and `lib/cmp/bytes.talma`, and the K9b
  mutation fixtures and margin/ordering fault rows use the k14 record values;
  fault-fixture count stays 12.
- X7a and D1a current self-emit declaration counts adapt for the five new
  compiler helper functions in `emit.talma`: function declarations 1202 -> 1207,
  function-token occurrences 1203 -> 1208, mangled source defn declarations
  950 -> 955, and `cmp_2femit` declarations 175 -> 180; the preserved X7a/D1a
  checks still assert exact counts and reject drift.
- Policies/docs/root adaptations: `milestone_policy.py` adds k14 sections and
  tokens, updates `PROGRESS_OUTCOMES` for `T-W5` met, and adds `k13_pins=52`;
  `docs_policy.py` adds `K14_DOC_TOKENS` and `K14_CORRECTED_OUTCOME_TOKENS`,
  updates k14 tokens for the 54-file tree, baseline `f25418a9...`, license
  policy checker hash, and stale-phrase negation for the nine current-facing
  docs; `current/test/license_policy.py` is wired into `check-docs.sh`
  (`LICENSE POLICY OK`) and the K14d positive and 12 fire-on-fault arms;
  `tools/root_hygiene.py` adds active `talma_k14` (68 tiers), `LICENSE` layout
  and README tokens, and k14 README/archive tokens; every inherited assertion,
  threshold, parity check, and hash remains active.
- Stale current-tier claims reconciled: README seed/parent/layout/supporting
  paths now name current seed 1338739/`032c45b8...`, parent retained k13
  1327650/`ec894457...`, `talma_k14` 54 files including the k14 probe and
  license checker, and `LICENSE`; the remaining current-facing docs name
  `talma_k14` 54 files, K14 gate arms, and 68 previous retained tiers.
- The corrected blocking-wait/SIGALRM-watchdog timing instrument in
  `benchmarks/compiler/run.sh`, `benchmarks/workloads/run.sh`, and
  `current/test/dir_walk_extended.py` is unchanged, and the static
  polling-timeout guards stay active.

## Fixed point and source allowlist

`(measured)` Final fixed point from parent `tiers/talma_k13/frozen.clif`
(1327650 bytes, sha256
`ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`): `P` emits
`clif_A` 1339587 bytes sha256
`398a1d83be77710ac8d7bf36a88a33456a711cd7af12e8af70d0344d525da031`; `A` built
from `clif_A` emits `clif_B` 1338739 bytes sha256
`032c45b862de2a29ee787edf7975baf0cf133d81f6267cbdb6aa03d2556c3337`; `B` built
from `clif_B` emits `clif_C` equal to `clif_B` (`cmp` exit 0); `clif_B ==
current/frozen.clif` (`cmp` exit 0); `cmp clif_A clif_B` exits 1; `A` and `B`
self-emit equal the seed. `current/lib/cmp/emit.talma` sha256 is
`3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`;
`current/lib/cmp/bytes.talma` sha256 is
`468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d`;
`current/src/compiler.talma` keeps
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; the other 16
`current/lib/cmp/*.talma` modules are byte-identical to `tiers/talma_k13/` (17
unchanged compiler source files including `current/src/compiler.talma`); all
eight stdlib modules keep their recorded k13 hashes.

## Compiler benchmark and T-C outcomes

`(measured)` `current/COMPILER_BENCHMARK.md` was regenerated under the corrected
instrument with `bash benchmarks/compiler/run.sh --parent-seed
tiers/talma_k13/frozen.clif --out current/COMPILER_BENCHMARK.md` (quiet host,
N=9, one warm-up, 4 GB vmem and 60 s watchdog caps, output equality before
timing). Parent self-compile median 0.186240 s, child 0.185602 s, delta
-0.000638 s (-0.34%), strict child-below-parent check passes; child min
0.183621 s, max 0.187140 s, variance 1.406e-06 s^2; empty-process floor 0.000846 s.
Peak RSS parent 117348 KiB, child 116836 KiB (-0.44%); malloc 2456524 to
2456084 (-0.02%); free 55 to 55 (0.00%); live 2456469 to 2456029 (-0.02%);
requested bytes 88200784 to 88187232 (-0.02%). Scaling fixture medians parent
-> child: single M=250 0.005346 -> 0.005318 s (-0.52%), single M=500 0.012638
-> 0.012532 s (-0.84%), single M=1000 0.036246 -> 0.036772 s (+1.45%), modules
K=10 0.005400 -> 0.005260 s (-2.60%), modules K=20 0.010094 -> 0.010383 s
(+2.86%), modules K=40 0.026410 -> 0.027041 s (+2.39%); every matched delta is
within the pre-stated 10% margin. Corrected T-C outcomes: `T-C1` met (0.185602 s
at or below 0.550 s), `T-C2` met (116836 KiB at or below 140000 KiB), `T-C3`
not met (live 2456029 above 1000), `T-C4` not met (free 55 below 3600000),
`T-C5` met (88187232 bytes at or below 100000000). `F049`/`F070`
process-lifetime buffers keep `T-C3`/`T-C4` not met; owner later
compiler-buffer release tier, trigger that tier's buffer ownership/free work,
closure criterion live at or below 1000 and free at or above 3600000 under the
protocol, falsifier measured live above 1000 or free below 3600000 under the
protocol.

## Workload and extended dir_walk outcomes

`(measured)` Same-session before (`tiers/talma_k13/frozen.clif`) and after
(`current/frozen.clif`) runs under the corrected instrument at the largest size
per workload, N=9, one warm-up, quiet host, output equality `cmp` exit 0 at all
three sizes before timing. Talma before -> after (min, median, variance in s^2):
`literal_search` 256000000 bytes 0.159720, 0.163309, 6.723e-06 -> 0.158826,
0.162792, 3.875e-06 (C-O0 0.231713, C-O2 0.091465, Rust 0.199033; T/C-O2 1.78x,
T/Rust 0.82x, peak RSS 251436 KiB); `dir_walk` 16384 files 0.011192, 0.011735,
8.150e-08 -> 0.011250, 0.011482, 3.977e-08 (C-O0 0.009604, C-O2 0.009590,
Rust 0.011386; T/C-O2 1.20x, T/Rust 1.01x, peak RSS 16596 KiB); `json_filter`
1600000 records 0.138241, 0.141368, 3.612e-06 -> 0.135595, 0.141501, 4.980e-06
(C-O0 0.242665, C-O2 0.070996, Rust 0.050435; T/C-O2 1.99x, T/Rust 2.81x, peak
RSS 107300 KiB); `expr_interp` 8000000 groups 0.082942, 0.084636, 9.862e-07 ->
0.086587, 0.087818, 6.345e-07 (C-O0 0.167098, C-O2 0.091440, Rust 0.098498;
T/C-O2 0.96x, T/Rust 0.89x, peak RSS 501504 KiB); `sort_map` 3200000 elements
0.270728, 0.274415, 2.084e-05 -> 0.179504, 0.183057, 7.019e-05 (C-O0 0.415751,
C-O2 0.257602, Rust 0.259745; T/C-O2 0.71x, T/Rust 0.70x, peak RSS 26504 KiB).
Outputs matched the committed records and `cmp` exited 0 at all three sizes.
`T-W5` is met (median 0.183057 s at or below 0.280 s, T/C-O2 0.71x and T/Rust
0.70x at or below 1.05x); `T-W1`, `T-W2`, and `T-W4` remain met; `T-W3` remains
not met at 0.141501 s with ratios 1.99x and 2.81x.

`(measured)` Corrected N=21 extended `dir_walk` at 16384 files, output `16384 40
802777` and `cmp` exit 0 before timing. Before (`tiers/talma_k13/frozen.clif`):
Talma min 0.011118, median 0.011605, max 0.013579, variance 3.542e-07 s^2, peak
RSS 15860 KiB; C-O0 median 0.009685, C-O2 0.009551, Rust 0.011054; ratios
T/C-O0 1.20x, T/C-O2 1.22x, T/Rust 1.05x; floor min 0.000638, median 0.000832,
max 0.001047, variance 8.047e-09 s^2; floor separation 13.95x median, 18.19x
min. After (`current/frozen.clif`): Talma min 0.011195, median 0.011575, max
0.012583, variance 1.509e-07 s^2, peak RSS 15852 KiB; C-O0 median 0.009809,
C-O2 0.009507, Rust 0.011270; ratios T/C-O0 1.18x, T/C-O2 1.22x, T/Rust 1.03x;
floor min 0.000709, median 0.000810, max 0.000937, variance 3.937e-09 s^2;
floor separation 14.30x median, 16.33x min. `T-D1`, `T-D2`, and `T-D3` remain
met; no regression.

## Probe and instrument evidence

`(measured)` `current/test/k14_select_probe.talma` expected stdout is the
10-byte stream `K14 PROBE\n` and exit 0; parent k13 CLIF is 16861 bytes sha256
`54afc0ebcef271c06f5479afc5398c806a12be06160807ead00104464a164c7e`; child k14
CLIF is 16491 bytes sha256
`3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790`; both
binaries emit the 10-byte stream and exit 0. Structural evidence: pure `TVar`
arm, arithmetic arm, nested select-safe conditional, and side-effecting
condition (evaluated once) lower to `select`; the guarded load arm with a null
pointer in the untaken arm, the call arm, the `idiv` arm, the `TLet` arm, and
the over-16-node pure arm stay branch/block lowered; `sort_map` `sift` lowers its
inner value conditional to one `select`. Compiled-probe Valgrind reports
`ERROR SUMMARY: 0 errors from 0 contexts`; interposer compile counts are parent
`27568/0/27568/996288` child `27368/0/27368/990128`; compiler-binary Valgrind
host skip reports `21 errors from 5 contexts` for both parent and child on the
k14 probe with inherited k13/k12/k11/k9 pins preserved. Fault compilers for
disabled lowering, swapped operands, overbroad load/effecting inclusion,
corrupted lowering, and permissive arm-safety matching compile, link, run, and
are rejected by structural or probe output/exit diagnostics.

## Pinned `tiers/talma_k13/` hashes

5a8cb249e0e374b46188e9bd676dccf1d3ae0861bfa08cfb80a9910ced7ecc18  tiers/talma_k13/BOTTLENECK_RESULTS.md
3d5f4f1ba4d774c6fc134c3ade4abd8897e3ee6e2f495162839311460dc753c2  tiers/talma_k13/check-docs.sh
b334798a78726bb3f1b93748a400a4fbe87a264b00f67d9d85f2e5ee4aa1caee  tiers/talma_k13/check-step.sh
cc1e341af4588abe939b58423363085b577b0a63c9d01e16bcf6b6486ec62810  tiers/talma_k13/COMPILER_BENCHMARK.md
f93350dea66e656210665ffca422099f00fbead9cf1c7c9a492557caf776a359  tiers/talma_k13/FREEZE_READINESS.md
ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a  tiers/talma_k13/frozen.clif
d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6  tiers/talma_k13/lib/cmp/base.talma
afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79  tiers/talma_k13/lib/cmp/borrow.talma
6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517  tiers/talma_k13/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k13/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k13/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k13/lib/cmp/elab.talma
59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b  tiers/talma_k13/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k13/lib/cmp/lexer.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k13/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k13/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k13/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k13/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k13/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k13/lib/cmp/rc.talma
daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711  tiers/talma_k13/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k13/lib/cmp/typecheck.talma
26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb  tiers/talma_k13/lib/cmp/types.talma
ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5  tiers/talma_k13/lib/cmp/unroll.talma
d4618101e9ad5795b813c0f09b8b873d391ef9796c7dbcc5ce3b4d8dd0652e13  tiers/talma_k13/PROPOSAL.md
04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212  tiers/talma_k13/src/compiler.talma
285cdbf1797f4e4ae4b609403a7e8013816e71156077272171b2866d3071484d  tiers/talma_k13/test/bottleneck_policy.py
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k13/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k13/test/ci_policy.py
58a9c2a8387fc8345a18f8324e0d4c33ea8c5f9c0a9376fee92e1a222c397d0c  tiers/talma_k13/test/closure_policy.py
5a7681efd076e61583fc291391d62c28fd19bdee740959980516ac01ff65e294  tiers/talma_k13/test/compiler_benchmark_policy.py
14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c  tiers/talma_k13/test/dir_walk_extended.py
8cf588db69728912176bf288712b55e7d8a5bc1afa2f620721807344681d418d  tiers/talma_k13/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k13/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k13/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k13/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k13/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k13/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k13/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k13/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k13/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k13/test/f078_stat_binding_drop.talma
5780b28445aa48d5710cf2d8ea42bcc84893f96da752f29722bceff8a7ed308d  tiers/talma_k13/test/findings_policy.py
9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82  tiers/talma_k13/test/k10_dir_walk_probe.talma
6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382  tiers/talma_k13/test/k11_inline_probe.talma
cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542  tiers/talma_k13/test/k12_inline_probe.talma
5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b  tiers/talma_k13/test/k13_byte_mask_probe.talma
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k13/test/k8_compiler_probe.talma
175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0  tiers/talma_k13/test/k9_compiler_probe.talma
c4afc8f7b8cd4b6c7d09da86614c6ea93a9a2210a199a46d8ce3161f48bbfbea  tiers/talma_k13/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k13/test/owned_diag_helper_param.talma
ed68d888f1ae889959d5954dd5f77f82099ab89c4aebb408fcfe378ff000a076  tiers/talma_k13/test/workload_benchmark_policy.py

# talma_k13 freeze-readiness: compiler masked byte-load peephole for the literal_search T-W1 ratio gap

Built from `tiers/talma_k12/frozen.clif` (1324308 bytes, sha256
`4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`). The tier
rotates `talma_k12` into retained `tiers/talma_k12/` with 51 files and copy
identity 51/51 (51 pinned sha256 rows), keeps 52 files in `current/`, and adds
gate arms `K13a`, `K13b`, `K13c`, and `K13d`. Baseline commit on `main` is
`e351501538f23155b84202b3fb65e4f940d20a43` (squash merge
`d093dca4d4a7044b65276f8d8f1e7e92094c422f`, PR #14 `talma_k12`); `tiers/`
holds 67 previous retained tiers. The two changed compiler files are
`current/lib/cmp/emit.talma` (sha256
`59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`) and
`current/lib/cmp/bytes.talma` (sha256
`6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`);
`current/src/compiler.talma` keeps sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; the other 16
`current/lib/cmp/*.talma` modules stay byte-identical to `tiers/talma_k12/` (17
unchanged compiler source files including `current/src/compiler.talma`); all
eight stdlib modules keep their recorded k12 hashes. The new probe is `current/test/k13_byte_mask_probe.talma`
(sha256 `5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b`);
its expected stdout is the 10-byte stream `K13 PROBE\n` and exit 0.

`current/frozen.clif` is 1327650 bytes sha256
`ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`. Fixed point:
`clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif`, A/B
self-emit equal the seed, and `clif_A` is 1328552 bytes sha256
`1d890abe0107e87c009614a247730d5d1a133cfafc8ef433bc8d7078480594fd`; the k2
precedent values are clif_A 1273026 sha256
`be682dc626301271a9dd1724b6b2cf3b4260abd3237f9f4bbfd96b81bde76937`, clif_B
1266105 sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`.

The bounded peephole is local to one builtin emission site in
`current/lib/cmp/emit.talma`: it matches the Term shape `(TBuiltin iand ...)`
where one argument is the literal `255` and the other is
`(TBuiltin loadI8 ... (p))`, in both operand orders, and emits the address
term `p` then one `uload8.i64 base` instruction instead of `load.i8 base` +
`sextend.i64` + `band`. There is no new pass, module, primitive, assembler
change, or workload-source change; unmasked `loadI8` sign behavior and
non-load `(iand x 255)` remain unchanged.

Corrected-instrument outcomes (`T-W1`, `T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`,
`T-C1`, `T-C2`, and `T-C5` met; `T-W3`, `T-W5`, `T-C3`, and `T-C4` not met):
`T-W1` is met with `literal_search` same-session before median 0.185830 s and
T/C-O2 2.02x to after median 0.160059 s, C-O2 0.091052 s, Rust 0.198807 s,
T/C-O2 1.76x, T/Rust 0.81x, and output equality; `T-W3` remains not met at
0.140290 s with ratios 2.00x and 2.79x; `T-W5` remains not met at 0.277455 s
with ratios 1.08x and 1.06x; `T-C3`/`T-C4` remain not met under the unchanged
`F049`/`F070` process-lifetime tradeoff. Every compiler benchmark matched delta
is within the pre-stated 10% margin and child self-compile median 0.182140 s is
below parent 0.184092 s. `F079` stays open with `rows=79` and `closure=3`; no
timing threshold is asserted and no CI timing assertion is added.

## Gate evidence and inherited adaptations

`(measured)` Local final gate: `/usr/bin/time -p bash current/check-step.sh`
exits 0 with final line `all checks passed (.clif size: 1327650 bytes)` and
real 282.91 s against the recorded k12 local 284.00 s (delta -1.09 s, below the
30 s local addition target); `bash -n current/check-step.sh` exits 0 and
`bash current/check-docs.sh` exits 0 with `DOCS POLICY OK`, `MILESTONE POLICY OK`,
and `ROOT HYGIENE OK`. Projected CI `check` from the verified merge baseline
720 s with at most a 30 s gate addition is at or below 750 s against the 960 s
80% ceiling, and `platform-arm64` stays near 111 s against the 720 s ceiling;
no timing run or timing pass/fail threshold is added to CI. `(measured)` CI run
`51358569181` for head `53e59d9e9d961930bbfe073ea902c43c3f240a3e` is green:
`check` job 14:39:54Z-14:52:21Z (747 s) and `platform-arm64` job
14:39:52Z-14:41:02Z (70 s), both below the 960 s and 720 s ceilings. Observed arms: K13a checks rotation, retained k12 copy
identity 51/51 and 51 pins, pin counts h1 27 / h2 28 / h3 29 / k1 30 / k2 35 /
k3 39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47 / k9 48 / k10 49 / k11 50 /
k12 51, the exact 52-file current list, new seed, two-module compiler allowlist
plus 17 unchanged compiler files, all eight stdlib hashes unchanged, the fixed
point, and workload/compiler `--check`, with fire-on-fault arms; K13b checks
the structural `uload8.i64` guard positive on the probe, `literal_search`, and
`json_filter`, a parent-k12 before-failing arm on all three, and three fault
compilers (peephole disabled, mask dropped with signed `load.i8`, overbroad
non-load mask removal) compiled, linked, run, and rejected; K13c checks probe
parent/child compile/run parity, k12/k11/k10/k9/k8 probes and five workload
output parity, compiled-probe Valgrind cleanliness, interposer counts, exact/
block/semantic parity, K9c 1% interposer bound preservation, pinned
compiler-binary Valgrind host skips (`33 errors from 8 contexts` on the k13
probe for parent and child; inherited `70 errors from 14 contexts` on k12,
`74 errors from 14 contexts` on k11, and `133 errors from 17 contexts` on k9)
with fault arms rejecting +1 error and +1 context, and corrupted-peephole and
permissive-mask fault compilers; K13d checks findings/docs/root/milestone/
progress/workload policies positive (`rows=79`, `closure=3`, `F079` open,
`tiers=67`, `k12_pins=51`, 52 current files, new seed, K13 arms) and ten
fire-on-fault arms including the two K13d outcome arms on scratch copies of
`README.md`.

`(derived)` Inherited gate adaptations recorded in `current/check-step.sh` and
the policies, with preserved assertions and thresholds:

- Current file count 51 -> 52, retained tiers 66 -> 67, parent seed
  `tiers/talma_k12/frozen.clif`, current seed 1327650 bytes sha256
  `ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`, current
  allowlist hashes for `emit.talma` `59d30f80...` and `bytes.talma` `6d31bdb9...`,
  current-tier alias `talma_k12` -> `talma_k13`, `clif_A` size/hash
  1328552/`1d890abe...`, K3a seed delta vs retained k2 58203 -> 61545, and exact
  current lists add `test/k13_byte_mask_probe.talma`.
- Retained `tiers/talma_k12/` 51/51 copy identity and 51 pin rows added to the
  inherited pin checks while retained `tiers/talma_k11/` 50/50 pins stay.
- K9c and K12a revert arms restore `emit.talma` and `bytes.talma` from retained
  `tiers/talma_k11/` together with the earlier changed sources so the reverted
  tree emits the k11 seed; K13a adds the analogous revert-to-k12 arm.
- Compiler-benchmark policy parent seed moves to `tiers/talma_k12/`, changed
  sources become `lib/cmp/emit.talma` and `lib/cmp/bytes.talma`, and the K9b
  mutation fixtures and margin/ordering fault rows use the k13 record values;
  fault-fixture count stays 12.
- X7a and D1a current self-emit declaration counts adapt for the three new
  compiler helper functions in `emit.talma`: function declarations 1199 -> 1202,
  function-token occurrences 1200 -> 1203, mangled source defn declarations
  947 -> 950, and `cmp_2femit` declarations 172 -> 175; the preserved X7a/D1a
  checks still assert exact counts and reject drift.
- Policies/docs/root adaptations: `milestone_policy.py` adds k13 sections and
  tokens, updates `PROGRESS_OUTCOMES` for `T-W1` met and `T-W3`/`T-W5` not met,
  and adds `k12_pins=51`; `docs_policy.py` adds `K13_DOC_TOKENS` and
  `K13_CORRECTED_OUTCOME_TOKENS` plus stale-phrase negation for the nine
  current-facing docs; `tools/root_hygiene.py` adds active `talma_k12`
  (67 tiers) and k13 README/archive tokens; every inherited assertion,
  threshold, parity check, and hash remains active.
- The corrected blocking-wait/SIGALRM-watchdog timing instrument in
  `benchmarks/compiler/run.sh`, `benchmarks/workloads/run.sh`, and
  `current/test/dir_walk_extended.py` is unchanged, and the static
  polling-timeout guards stay active.

## Fixed point and source allowlist

`(measured)` Final fixed point from parent `tiers/talma_k12/frozen.clif`
(1324308 bytes, sha256
`4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`): `P` emits
`clif_A` 1328552 bytes sha256
`1d890abe0107e87c009614a247730d5d1a133cfafc8ef433bc8d7078480594fd`; `A` built
from `clif_A` emits `clif_B` 1327650 bytes sha256
`ec894457bc163fe4ddce2c03522811efccd86041337d063914a3496106c4639a`; `B` built
from `clif_B` emits `clif_C` equal to `clif_B` (`cmp` exit 0); `clif_B ==
current/frozen.clif` (`cmp` exit 0); `cmp clif_A clif_B` exits 1; `A` and `B`
self-emit equal the seed. `current/lib/cmp/emit.talma` sha256 is
`59d30f806cd7efb8748cee8d89481d6f746e1ebcf7cef53a7181b73d4cb8886b`;
`current/lib/cmp/bytes.talma` sha256 is
`6d31bdb9dfe12a7efa375b0d31031361dc52856f58126c1754f19fac735b0517`;
`current/src/compiler.talma` keeps
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; the other 16
`current/lib/cmp/*.talma` modules are byte-identical to `tiers/talma_k12/` (17
unchanged compiler source files including `current/src/compiler.talma`); all
eight stdlib modules keep their recorded k12 hashes.

## Compiler benchmark and T-C outcomes

`(measured)` `current/COMPILER_BENCHMARK.md` was regenerated under the corrected
instrument with `bash benchmarks/compiler/run.sh --parent-seed
tiers/talma_k12/frozen.clif --out current/COMPILER_BENCHMARK.md` (quiet host,
N=9, one warm-up, 4 GB vmem and 60 s watchdog caps, output equality before
timing). Parent self-compile median 0.184092 s, child 0.182140 s, delta
-0.001952 s (-1.06%), strict child-below-parent check passes; child min
0.181745 s, max 0.184482 s, variance 7.758e-07 s^2; empty-process floor
0.000832 s. Peak RSS parent 116092 KiB, child 116092 KiB (0.00%); malloc
2436673 to 2436253 (-0.02%); free 55 to 55 (0.00%); live 2436618 to 2436198
(-0.02%); requested bytes 87588984 to 87576696 (-0.01%). Scaling fixture
medians parent -> child: single M=250 0.005464 -> 0.005220 s (-2.70%), single
M=500 0.012520 -> 0.012085 s (-3.47%), single M=1000 0.036861 -> 0.036010 s
(-2.31%), modules K=10 0.005304 -> 0.005194 s (-2.07%), modules K=20 0.010463
-> 0.010256 s (-1.98%), modules K=40 0.026750 -> 0.026532 s (-0.81%); every
matched delta is within the pre-stated 10% margin. Corrected T-C outcomes:
`T-C1` met (0.182140 s at or below 0.550 s), `T-C2` met (116092 KiB at or
below 140000 KiB), `T-C3` not met (live 2436198 above 1000), `T-C4` not met
(free 55 below 3600000), `T-C5` met (87576696 bytes at or below 100000000).
`F049`/`F070` process-lifetime buffers keep `T-C3`/`T-C4` not met; owner
later compiler-buffer release tier, trigger that tier's buffer ownership/free
work, closure criterion live at or below 1000 and free at or above 3600000
under the protocol, falsifier measured live above 1000 or free below 3600000
under the protocol.

## Workload and extended dir_walk outcomes

`(measured)` Same-session before (`tiers/talma_k12/frozen.clif`) and after
(`current/frozen.clif`) runs under the corrected instrument at the largest
size per workload, N=9, one warm-up, quiet host, output equality `cmp` exit 0
at all three sizes before timing. Talma before -> after (min, median, variance
in s^2): `literal_search` 256000000 bytes 0.184522, 0.185830, 9.514e-07 ->
0.159139, 0.160059, 1.910e-05 (C-O0 0.226363, C-O2 0.091052, Rust 0.198807;
T/C-O2 1.76x, T/Rust 0.81x, peak RSS 251508 KiB); `dir_walk` 16384 files
0.011266, 0.011409, 2.128e-07 -> 0.011162, 0.011388, 6.259e-08 (C-O0 0.009526,
C-O2 0.009594, Rust 0.011159; T/C-O2 1.19x, T/Rust 1.02x, peak RSS 16588 KiB);
`json_filter` 1600000 records 0.133745, 0.138335, 2.262e-06 -> 0.138715,
0.140290, 1.467e-06 (C-O0 0.242304, C-O2 0.070159, Rust 0.050302; T/C-O2 2.00x,
T/Rust 2.79x, peak RSS 107236 KiB); `expr_interp` 8000000 groups 0.083588,
0.084622, 4.074e-07 -> 0.084138, 0.085236, 1.657e-06 (C-O0 0.167657, C-O2
0.091533, Rust 0.098968; T/C-O2 0.93x, T/Rust 0.86x, peak RSS 501508 KiB);
`sort_map` 3200000 elements 0.269732, 0.271351, 1.369e-05 -> 0.270466, 0.277455,
1.425e-05 (C-O0 0.400202, C-O2 0.256875, Rust 0.261348; T/C-O2 1.08x, T/Rust
1.06x, peak RSS 26508 KiB). Outputs matched the committed records and `cmp`
exited 0 at all three sizes. `T-W1` is met; `T-W2` and `T-W4` are met; `T-W3`
and `T-W5` remain not met with the gaps recorded in
`docs/PERFORMANCE_PROGRESS.md`.

`(measured)` Corrected N=21 extended `dir_walk` at 16384 files, output `16384 40
802777` and `cmp` exit 0 before timing. Before (`tiers/talma_k12/frozen.clif`):
Talma min 0.011282, median 0.011626, max 0.013051, variance 2.036e-07 s^2, peak
RSS 15844 KiB; C-O0 median 0.009658, C-O2 0.009690, Rust 0.011188; ratios
T/C-O0 1.20x, T/C-O2 1.20x, T/Rust 1.04x; floor min 0.000746, median 0.000811,
max 0.001005, variance 3.804e-09 s^2; floor separation 14.34x median / 15.59x
min. After (`current/frozen.clif`): Talma min 0.011218, median 0.011706, max
0.016598, variance 2.576e-06 s^2, peak RSS 15860 KiB; C-O0 median 0.009741,
C-O2 0.009492, Rust 0.011132; ratios T/C-O0 1.20x, T/C-O2 1.23x, T/Rust 1.05x;
floor min 0.000712, median 0.000853, max 0.001092, variance 7.273e-09 s^2;
floor separation 13.73x median / 16.43x min. `T-D1`, `T-D2`, and `T-D3` met.

## Probe, structural, interposer, and Valgrind evidence

`(measured)` Probe parent k12 CLIF 11360 bytes sha256
`69b2477a19a236ab71c318439ca75dfead46b29e937d9f43f0bef356ebebff99`, child
k13 CLIF 10358 bytes sha256
`21aead14aaafe14ad6bc2cc404463e00777e8673be4ddcde40e665707b2c1076`; both
exit 0 with the 10-byte `K13 PROBE\n` output. Compiled-probe Valgrind reports
`ERROR SUMMARY: 0 errors from 0 contexts`. Compiler-binary Valgrind host skip
reports `33 errors from 8 contexts` for both parent and child on the k13 probe
with inherited k12/k11/k9 probe pins preserved and +1 error/+1 context fault
arms rejected. Interposer compile counts parent
`16297/0/16297/601032` and child `15842/0/15842/587720`. Structural checks:
`literal_search` `matchAt` and `scanGo` each use 6 `uload8.i64` with no
`load.i8` or `band`; `fillGo` keeps non-load `band`; `revRange` keeps 2
unmasked `load.i8` plus `sextend.i64`; `json_filter` `jb`/`jExpect` use
`uload8.i64`, `appStr` keeps unmasked `load.i8` plus `sextend.i64`, and `jHex4`
keeps non-load bands; the k13 probe keeps both operand orders on `uload8.i64`,
non-load `(iand x 255)` on `band`, and unmasked `load.i8` on
`load.i8`+`sextend.i64`. Fault compilers for peephole disabled, signed mask
drop, overbroad non-load mask removal, corrupted peephole output, and
permissive mask-constant matching compiled, assembled, linked, ran, and were
rejected; the inherited K12c corrupted-substitution and permissive-simple-
argument fault compilers remain rejected.

Pinned `tiers/talma_k12/` hashes:

```text
5a8cb249e0e374b46188e9bd676dccf1d3ae0861bfa08cfb80a9910ced7ecc18  tiers/talma_k12/BOTTLENECK_RESULTS.md
c953f8ac2496704732db92777b0e6ee365b931bcf65988e1c181d36124685009  tiers/talma_k12/COMPILER_BENCHMARK.md
d6e52c55fa7ae7e65e49c219919ca7b4b63f52b13caaa19abff2f40fb51415e5  tiers/talma_k12/FREEZE_READINESS.md
5cc0d60034e1d4f3a85d47572ffa5c740b44720fc34607e55c9b3e5810ba3bd3  tiers/talma_k12/PROPOSAL.md
3d5f4f1ba4d774c6fc134c3ade4abd8897e3ee6e2f495162839311460dc753c2  tiers/talma_k12/check-docs.sh
43e8435dbf8cf93d277c340e93cd77d42243a18d5977dc41fa3a982b3e9dd466  tiers/talma_k12/check-step.sh
4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3  tiers/talma_k12/frozen.clif
d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6  tiers/talma_k12/lib/cmp/base.talma
afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79  tiers/talma_k12/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k12/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k12/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k12/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k12/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k12/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k12/lib/cmp/lexer.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k12/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k12/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k12/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k12/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k12/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k12/lib/cmp/rc.talma
daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711  tiers/talma_k12/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k12/lib/cmp/typecheck.talma
26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb  tiers/talma_k12/lib/cmp/types.talma
ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5  tiers/talma_k12/lib/cmp/unroll.talma
04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212  tiers/talma_k12/src/compiler.talma
285cdbf1797f4e4ae4b609403a7e8013816e71156077272171b2866d3071484d  tiers/talma_k12/test/bottleneck_policy.py
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k12/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k12/test/ci_policy.py
58a9c2a8387fc8345a18f8324e0d4c33ea8c5f9c0a9376fee92e1a222c397d0c  tiers/talma_k12/test/closure_policy.py
7506de2494c37b19b60aef306ec963e73c8239271561eaa8b69294404e4604c6  tiers/talma_k12/test/compiler_benchmark_policy.py
14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c  tiers/talma_k12/test/dir_walk_extended.py
3060aa33e3899caee5132ed37152e8c22020d792d83b2379ad76219d9b3c194c  tiers/talma_k12/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k12/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k12/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k12/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k12/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k12/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k12/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k12/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k12/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k12/test/f078_stat_binding_drop.talma
5780b28445aa48d5710cf2d8ea42bcc84893f96da752f29722bceff8a7ed308d  tiers/talma_k12/test/findings_policy.py
9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82  tiers/talma_k12/test/k10_dir_walk_probe.talma
6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382  tiers/talma_k12/test/k11_inline_probe.talma
cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542  tiers/talma_k12/test/k12_inline_probe.talma
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k12/test/k8_compiler_probe.talma
175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0  tiers/talma_k12/test/k9_compiler_probe.talma
c913414cfdb9b1328c59ba788fe6483745f004459846eab384ea52c5a9e23518  tiers/talma_k12/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k12/test/owned_diag_helper_param.talma
e71a7ad9640f1690fe4f9f000a70f4a51d2841dffa58b93a641ab9058e52be08  tiers/talma_k12/test/workload_benchmark_policy.py
```

---

# talma_k12 freeze-readiness: bounded single-use pure-argument extension of leaf-call inlining

Built from `tiers/talma_k11/frozen.clif` (1312916 bytes, sha256
`17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`). The tier
rotates `talma_k11` into retained `tiers/talma_k11/` with 50 files and copy
identity 50/50 (50 pinned sha256 rows), keeps 51 files in `current/`, and adds
gate arms `K12a`, `K12b`, `K12c`, and `K12d`. Baseline commit on `main` is
`d388143b599c0ef8922b3378672e9abf3438f56e` (merge
`65f21db3cff8b746ebf4bd40870e0dd54461cc9b`, PR #13); `tiers/` holds 66 previous
retained tiers. The one changed compiler file is `current/lib/cmp/unroll.talma`
(sha256 `ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5`);
`current/src/compiler.talma` keeps sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212` and the other
18 compiler modules and all eight stdlib modules stay byte-identical to
`tiers/talma_k11/`. The new probe is `current/test/k12_inline_probe.talma`;
its expected stdout is the 10-byte stream `K12 PROBE\n` (write length 10; the
bytes literal's trailing NUL is not written) and exit 0.

`current/frozen.clif` is 1324308 bytes sha256
`4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`. Fixed point:
`clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif`, A/B
self-emit equal the seed, and `clif_A` is 1323178 bytes sha256
`4fa70ef5f03c4cf43d1d486a2cca0dc90c28fd7f2d210034a0851a3405166975`; the k2
precedent values are clif_A 1273026 sha256
`be682dc626301271a9dd1724b6b2cf3b4260abd3237f9f4bbfd96b81bde76937`, clif_B
1266105 sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`.

The bounded rule extends the k11 post-RC leaf-call inliner: simple `TVar`
and `TLitInt` arguments keep the k11 rule; a non-simple argument is accepted
only when it is a pure scalar arithmetic/comparison expression using only
`TLitInt`, `TVar`, and `TBuiltin` ops `iadd`, `isub`, `imul`, `iand`, `ior`,
`ixor`, `ineg`, `icmpEq`, `icmpNe`, `icmpLt`, `icmpLe`, `icmpGt`, `icmpGe` with
at most 16 Term nodes and the corresponding callee parameter occurs exactly
once as a `TVar` in the eligible callee body. Accepted arguments have no loads,
stores, calls, or trapping division/shift operations and are total; exact-once
substitution neither duplicates nor reorders evaluation; substitution uses
the existing `substTerm`/`substLookup` path; post-RC placement preserves RC and
`talmaIncRc`-wrapped drop-tracked arguments remain excluded. Complexity: one
structural pass over definitions and Terms, with bounded argument subtrees (at
most 16 nodes) and bounded callee bodies (at most 96 nodes) per parameter, so
total work is linear in program Term count with fixed bounds and no superlinear
loop.

Pre-correction outcomes (recorded with the polling-quantized runners and
preserved as historical): `T-W4` met (`expr_interp` median 0.164866 s before
to 0.114805 s after, T/C-O2 and T/Rust 1.00x, output `64000001 29913`);
`T-W1`, `T-W2`, `T-D1`, and `T-D2` met; `T-W3` improved to 0.164616 s and
remained not met with gap 0.084616 s and ratios 1.44x/2.55x; `T-W5` and `T-D3`
remained not met; `T-C1`, `T-C2`, and `T-C5` met; `T-C3`/`T-C4` not met under
the unchanged `F049`/`F070` process-lifetime tradeoff.

Corrected-instrument outcomes (blocking wait/watchdog runners; details and
evidence in the sections below and in `docs/PERFORMANCE_PROGRESS.md`):
`T-W2`, `T-W4`, `T-D1`, `T-D2`, `T-D3`, `T-C1`, `T-C2`, and `T-C5` met;
`T-W1` not met because `literal_search` T/C-O2 is 2.04x against the 2.00x goal
(median 0.186682 s meets the 0.250 s goal and T/Rust 0.93x meets 1.25x);
`T-W3` not met (median 0.138698 s, T/C-O2 1.95x, T/Rust 2.76x); `T-W5` not met
(median 0.273971 s meets the 0.280 s goal, T/C-O2 1.07x and T/Rust 1.05x
exceed the 1.05x goal); `T-C3`/`T-C4` not met under the unchanged
`F049`/`F070` process-lifetime tradeoff. Every compiler benchmark matched
delta is within the pre-stated 10% margin and the child self-compile median
0.185182 s is below the parent 0.188528 s. `F079` stays open with `rows=79`
and `closure=3`; no timing threshold is asserted and no CI timing assertion is
added.

## Gate evidence and inherited adaptations

`(measured)` Local final gate: `/usr/bin/time -p bash current/check-step.sh`
exits 0 with final line `all checks passed (.clif size: 1324308 bytes)` and
`real 284.00` s against the recorded k11 local 269.11 s (+14.89 s, at or below
the 30 s local addition target); `bash -n current/check-step.sh` exits 0 and
`bash current/check-docs.sh` exits 0. `(measured)` CI run `51328567312` for
head `23c6689766a6aea3dd31dafbeb75fdcb09bd732f` is green: `check` job
12:09:14Z-12:20:51Z (697 s) and `platform-arm64` job 12:09:12Z-12:11:11Z
(119 s). Projection uses both bases named by the charter: 586 s merge base
plus the 14.89 s local gate addition is 600.89 s, and 688 s conservative base
plus 14.89 s is 702.89 s (observed `check` 697 s), both below the 16-minute
(960 s) 80% ceiling; observed `platform-arm64` 119 s is below the 12-minute
(720 s) ceiling. Final closeout head `bb42c4c80468cd50edbff36f32b72c237feeb53e`
(run `51330950321`) is also green: `check` job 12:21:38Z-12:33:18Z (700 s) and
`platform-arm64` job 12:21:36Z-12:23:25Z (109 s), both below the same 960 s
and 720 s ceilings. The subsequent docs-only outcome-clarification head
`eb34dcfeb1e5abc9a6f8ff6c90d68b4a6969a816` (run `51335769805`) is also green:
`check` job 12:46:48Z-12:55:45Z (537 s) and `platform-arm64` job
12:46:47Z-12:48:29Z (102 s), both below the 960 s and 720 s ceilings. The
follow-up K12d fire-on-fault head `1cd9b5a22afe52e742dbf5f59c362ccf4d97a49e`
(run `51340976766`) is green: `check` job 13:13:47Z-13:22:48Z (541 s) and
`platform-arm64` job 13:13:40Z-13:15:31Z (111 s), both below the 960 s and
720 s ceilings. Observed arms: K12a checks rotation,
retained k11 copy identity 50/50 and 50 pins, pin counts h1 27 / h2 28 / h3 29 /
k1 30 / k2 35 / k3 39 / k4 40 / k5 42 / k6 44 / k7 45 / k8 47 / k9 48 /
k10 49 / k11 50, the exact 51-file current list, new seed, one-file compiler
allowlist plus 18 unchanged module pins, all eight stdlib hashes unchanged,
the fixed point, and workload/compiler `--check`, with fire-on-fault arms
including the three polling-timeout guard arms on scratch copies of
`benchmarks/compiler/run.sh`, `benchmarks/workloads/run.sh`, and
`current/test/dir_walk_extended.py`; K12b checks the
structural guard positive on `expr_interp` (`genGroup` 2 calls to `mkWord` from
the two `irem` arguments), `json_filter` (`jExpect`/`jHex4` no `jb` calls,
`jStrGo` only its `jHex4` call, `jb` defn remains), and the k12 probe, a
parent-k11 before-failing arm, three fault compilers (new rule disabled,
purity bypassed, exactly-once bypassed), and compiler benchmark policy; K12c
checks probe parent/child compile/run parity, k11/k10/k9/k8 probe and five
workload output parity, compiled-probe Valgrind cleanliness, interposer
counts, exact/block/semantic parity, K9c 1% interposer bound, pinned
compiler-binary Valgrind host skips (`70 errors from 14 contexts` on the k12
probe for parent and child; inherited `74 errors from 14 contexts` on the k11
probe and `133 errors from 17 contexts` on the k9 probe) with fault arms
rejecting +1 error and +1 context, and corrupted/permissive fault compilers;
K12d checks findings/docs/root/milestone/progress/workload policies positive
(`rows=79`, `closure=3`, `F079` open, `tiers=66`, `k11_pins=50`, 51 current
files, new seed, K12 arms) and ten fire-on-fault arms: the eight inherited
fault arms plus two K12d outcome arms on scratch copies of `README.md` that
reintroduce a `K12_STALE_OUTCOME_PHRASES` string (rejected with `carries stale
pre-correction k12 outcome phrase:`) and remove the `K12_CORRECTED_OUTCOME_TOKENS`
phrase (rejected with the missing-token diagnostic).

`(derived)` Inherited gate adaptations recorded in `current/check-step.sh` and
the policies, with preserved assertions and thresholds:

- Current file count 50 -> 51, retained tiers 65 -> 66, parent seed
  `tiers/talma_k11/frozen.clif`, current seed 1324308 bytes sha256
  `4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`, current
  unroll hash `ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5`,
  current-tier alias `talma_k11` -> `talma_k12`, `clif_A` size/hash
  1323178/`4fa70ef5...`, K3a seed delta vs retained k2 46811 -> 58203, and exact
  current lists add `test/k12_inline_probe.talma`.
- Retained `tiers/talma_k11/` 50/50 copy identity and 50 pin rows added to the
  inherited pin checks while retained `tiers/talma_k10/` 49/49 pins stay.
- K11b before-failing call-emitting compiler arm uses retained
  `tiers/talma_k10/frozen.clif` (no inliner), because parent
  `tiers/talma_k11/frozen.clif` already satisfies the k11 simple-argument
  guard; parent k11 before-failing is exercised on the k12 probe in K12b. The
  disabled-inlining fault patch now patches `inlineArgsAllowed`.
- K9c revert-sources arm reverts `current/lib/cmp/unroll.talma` to retained
  `tiers/talma_k11/`, emits `tiers/talma_k11/frozen.clif`, and compares the
  reverted k11 compiler probe output to the parent k11 compiler output instead
  of the k8 parent output, because the k11 parent is an active inliner.
- Compiler-benchmark policy restores the strict child-below-parent self-compile
  ordering check (diagnostic `child self-compile median is not below the
  same-session parent`); the `ordering_regression` fault arm swaps the record
  row to child 0.188528 s above parent 0.185182 s (+1.81%, within the 10%
  margin) and is rejected by that diagnostic, while the separate
  `margin_regression` fault arm sets child 0.250000 s (+32.61%) and is
  rejected by the per-row 10% margin check; fault-fixture count is 12.
  Fault-fixture trees use retained `tiers/talma_k11/`.
- X7a and D1a current self-emit declaration counts adapt for the five new
  compiler helper functions in `unroll.talma`: function declarations 1194 ->
  1199, function-token occurrences 1195 -> 1200, mangled source defn
  declarations 942 -> 947, and `cmp_2funroll` declarations 45 -> 50; the
  preserved X7a/D1a checks still assert exact counts and reject drift.
- K12c corrupted-substitution fault compiler corrupts `substTerm`'s matched
  substitution result to `(tLitInt 0)` (a valid Term) so the k12 probe's
  single-parameter pure-argument sites change output/exit and the fault
  compiler is rejected; the earlier `(loadI64 argv)` multi-parameter corruption
  did not alter a single-parameter probe. K12c interposer counts are parent
  `57883/1/57882/2089656` and child `57877/1/57876/2089352`.
- Timing-instrument adaptation: `benchmarks/compiler/run.sh`,
  `benchmarks/workloads/run.sh`, and `current/test/dir_walk_extended.py`
  replace the timed-path polling timeout with a blocking `Popen` wait and a
  one-shot 60 s `SIGALRM` watchdog; their protocol READMEs describe the
  blocking wait. Static AST guards in `compiler_benchmark_policy.py` and
  `workload_benchmark_policy.py` require the blocking instrument and reject
  polling `timeout=`/sleep constructs, with positive and fire-on-fault arms;
  `K4d` frozen pins update for the new compiler runner/README hashes;
  `workload_benchmark_policy.py` updates the `benchmarks/compiler` baseline
  tree digest to the new runner/README files; `K9b`/`K12b` fault counts update
  from 11 to 12 for the restored ordering fault arm and 10% margin fault.
- Policies/docs/root adaptations: `milestone_policy.py` adds k12 sections,
  corrected tokens, and `k11_pins=50`, with `PROGRESS_OUTCOMES` updated for
  corrected `T-W1` not met and `T-D3` met; `docs_policy.py` adds
  `K12_DOC_TOKENS` for the nine current-facing docs; `tools/root_hygiene.py`
  adds active `talma_k11` (66 tiers) and k12 README tokens; every inherited
  assertion, threshold, parity check, and hash remains active.

## Instrument correction and timing-instrument fix evidence

`(measured)` The committed pre-correction runners used `subprocess.run(...,
timeout=TIME_CAP)` on the timed path; CPython 3.14.11 `Popen._wait(timeout=...)`
polls with `time.sleep(delay)` up to 50 ms. Sleep-control measurements with that
old instrument on `hakim-linux` were: nominal 0.160 s -> 0.2140, 0.2139,
0.2139 s; 0.165 s -> 0.2139, 0.2139, 0.2138 s; 0.180 s -> 0.2138, 0.2140,
0.2139 s; 0.195 s -> 0.2138, 0.2138, 0.2137 s (three runs each), showing the
~50 ms grid. The corrected instrument replaces the timed path with a blocking `Popen`
wait (`subprocess.Popen`; `proc.wait()` when no pipe is requested,
`proc.communicate()` with no timeout argument when a pipe is requested) and a
one-shot 60 s `SIGALRM` watchdog via `signal.setitimer(ITIMER_REAL, 60)` that
kills the child and raises the timeout diagnostic on expiry, with no timeout
polling; `RLIMIT_AS` and `RLIMIT_CPU`
caps, nonzero-exit diagnostics, `--check` no-timing/no-write behavior, output
equality before timing, peak-RSS `os.fork`/`os.wait4` passes, interposer
passes, quiet checks, and record formats are preserved. Sleep controls with the
corrected instrument in the same session: 0.160 s -> 0.1667, 0.1663, 0.1669 s;
0.165 s -> 0.1722, 0.1717, 0.1721 s; 0.180 s -> 0.1869, 0.1866, 0.1870 s;
0.195 s -> 0.2027, 0.2020, 0.2022 s, with the grid absent and the ~6-7 ms
offset from Python process start. Corrected empty-process floors: compiler
benchmark 0.000862 s, workload before 0.000818 s and after 0.000820 s, extended
`dir_walk` before 0.000822 s median / 0.000694 s min and after 0.000813 s
median / 0.000759 s min. Repeated same-binary compiler benchmark sessions gave
child self-compile medians 0.185182, 0.185279, and 0.184384 s (parent 0.188528,
0.189208, 0.189532 s); the committed record run variance is 4.002e-06 s^2 over
N=9 (min 0.182352 s, max 0.188989 s). Falsifier: a control measured at the same
nominal sleep as another but outside the process-start offset, or any
reintroduced polling `timeout=` wait.

`(measured)` Deterministic static guards in
`current/test/compiler_benchmark_policy.py` and
`current/test/workload_benchmark_policy.py` parse the embedded Python of the
runners and the full `current/test/dir_walk_extended.py`, reject
`subprocess.run(..., timeout=...)`, `.wait(...)`/`.communicate(...)` with
arguments or timeout keywords, and `sleep` calls, and require `Popen`,
`signal.setitimer`, `signal.signal`, `_alarm_handler` with `kill`, a blocking
`wait`/`communicate`, `run_capped`, and `time.perf_counter` with `TIME_CAP =
60`. Gate arm K12a runs positive checks with `polling_guard=ok` on scratch
baselines and three fire-on-fault arms that reintroduce the polling
`subprocess.run(..., timeout=TIME_CAP)` wait in scratch copies of
`benchmarks/compiler/run.sh`, `benchmarks/workloads/run.sh`, and
`current/test/dir_walk_extended.py`; all three are rejected with the
`polling-timeout guard failed: subprocess.run with timeout=` diagnostic. No
wall-clock value becomes a CI assertion and no timing run is added to CI.
Protocol wording in `benchmarks/compiler/README.md` and
`benchmarks/workloads/README.md` describes the blocking wait and one-shot
watchdog.

## Retained optimization preservation and final fixed point

`(measured)` The 935b5c4 bounded short-circuit change in
`current/lib/cmp/unroll.talma` was checked against a scratch compiler built from
the pre-optimization k12 seed `git show
46c58096ca0186e8934c205e3350804dfe49bae9:current/frozen.clif` (1323570 bytes,
sha256 `9c46936c544417d410b58702b48b2e33cd92b09f802cc46f0b224b6f6b613de5`,
recorded as the pre-optimization reference at that commit). Emitted CLIF from
that pre-optimization compiler and from the final child compiler built from
`current/frozen.clif` was byte-identical (`cmp` exit 0) for
`current/test/k12_inline_probe.talma` (`8b4fe1842a8dd036...`),
`k11_inline_probe.talma`, `k10_dir_walk_probe.talma`, `k9_compiler_probe.talma`,
`k8_compiler_probe.talma`, and all five workload sources (`literal_search`,
`dir_walk`, `json_filter`, `expr_interp`, `sort_map`); the k12 and k11 probes
also matched in stdout and exit 0. The optimization is retained; it changes
only evaluation order of eligibility predicates in `unroll.talma` and does not
add helper definitions.

`(measured)` Final fixed point from parent `tiers/talma_k11/frozen.clif`
(1312916 bytes, sha256
`17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`): `P` emits
`clif_A` 1323178 bytes sha256
`4fa70ef5f03c4cf43d1d486a2cca0dc90c28fd7f2d210034a0851a3405166975`; `A` built
from `clif_A` emits `clif_B` 1324308 bytes sha256
`4f2627594a065aac2ab6b291010e1685a3a6627168ebf11b65034e6f585810f3`; `B` built
from `clif_B` emits `clif_C` equal to `clif_B` (`cmp` exit 0); `clif_B ==
current/frozen.clif` (`cmp` exit 0); `cmp clif_A clif_B` exits 1; `A` and `B`
self-emit equal the seed. `current/lib/cmp/unroll.talma` sha256 is
`ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5`;
`current/src/compiler.talma` keeps
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`; the other 18
compiler modules and all eight stdlib modules are byte-identical to
`tiers/talma_k11/`. The optimized source adds no helper definitions, so the
X7a/D1a self-emit declaration counts stay at the recorded k12 values
(declarations 1199, function-token occurrences 1200, mangled source defn
declarations 947, `cmp_2funroll` declarations 50). Falsifier: any `cmp`
difference in `clif_B == clif_C == current/frozen.clif`, any self-emit
difference, or any emitted probe/workload CLIF difference from the
pre-optimization reference.

## Corrected compiler benchmark and T-C outcomes

`(measured)` `current/COMPILER_BENCHMARK.md` was regenerated under the corrected
instrument with `bash benchmarks/compiler/run.sh --parent-seed
tiers/talma_k11/frozen.clif --out current/COMPILER_BENCHMARK.md` (quiet host,
N=9, one warm-up, 4 GB vmem and 60 s watchdog caps, output equality before
timing). Parent self-compile median 0.188528 s, child 0.185182 s, delta
-0.003347 s (-1.78%), strict child-below-parent check passes; child min
0.182352 s, max 0.188989 s, variance 4.002e-06 s^2; empty-process floor
0.000862 s. Peak RSS parent 115324 KiB, child 115580 KiB (+0.22%); malloc
2428778 to 2429868 (-0.05%); free 55 to 55 (0.00%); live 2428723 to 2429813
(-0.05%); requested bytes 87087712 to 87115656 (+0.03%). Scaling fixture
medians parent -> child: single M=250 0.005323 -> 0.005251 s (-1.37%), single
M=500 0.012693 -> 0.012742 s (+0.38%), single M=1000 0.036170 -> 0.035504 s
(-1.84%), modules K=10 0.005283 -> 0.005366 s (+1.56%), modules K=20 0.010579
-> 0.010114 s (-4.39%), modules K=40 0.026815 -> 0.026784 s (-0.12%); every
matched delta is within the pre-stated 10% margin. Corrected T-C outcomes:
`T-C1` met (0.185182 s at or below 0.550 s), `T-C2` met (115580 KiB at or
below 140000 KiB), `T-C3` not met (live 2429813 above 1000), `T-C4` not met
(free 55 below 3600000), `T-C5` met (87115656 bytes at or below 100000000).
`F049`/`F070` process-lifetime buffers keep `T-C3`/`T-C4` not met; owner
later compiler-buffer release tier, trigger that tier's buffer ownership/free
work, closure criterion live at or below 1000 and free at or above 3600000
under the protocol, falsifier measured live above 1000 or free below 3600000
under the protocol.

## Corrected workload measurements and T-W outcomes

`(measured)` Same-session before (`tiers/talma_k11/frozen.clif`) and after
(`current/frozen.clif`) runs under the corrected instrument at the largest
size per workload, N=9, one warm-up, quiet host, output equality `cmp` exit 0
at all three sizes before timing, caps 4 GB compile / 32 GB run vmem and 60 s
watchdog; floor before 0.000818 s, after 0.000820 s. Talma before -> after
(min, median, variance in s^2): `literal_search` 256000000 bytes 0.184582,
0.185711, 3.050e-07 -> 0.184867, 0.186682, 7.357e-07 (C-O0 0.229221, C-O2
0.091662, Rust 0.199965; T/C-O2 2.04x, T/Rust 0.93x, peak RSS 251436 KiB);
`dir_walk` 16384 files 0.011121, 0.011345, 5.490e-08 -> 0.011236, 0.011662,
2.955e-07 (C-O0 0.009671, C-O2 0.009539, Rust 0.011252; T/C-O2 1.22x, T/Rust
1.04x, peak RSS 16448 KiB); `json_filter` 1600000 records 0.196160, 0.201112,
5.711e-06 -> 0.135105, 0.138698, 2.829e-06 (C-O0 0.243927, C-O2 0.071047,
Rust 0.050185; T/C-O2 1.95x, T/Rust 2.76x, peak RSS 107232 KiB);
`expr_interp` 8000000 groups 0.132563, 0.133734, 3.175e-07 -> 0.084116,
0.085256, 2.615e-07 (C-O0 0.167516, C-O2 0.091642, Rust 0.099192; T/C-O2
0.93x, T/Rust 0.86x, peak RSS 501508 KiB); `sort_map` 3200000 elements
0.270628, 0.272898, 5.765e-06 -> 0.271442, 0.273971, 2.011e-05 (C-O0 0.410283,
C-O2 0.256466, Rust 0.259778; T/C-O2 1.07x, T/Rust 1.05x, peak RSS 26432 KiB).
Outputs at all sizes matched the previous records: `literal_search` `16000000
3907 123 31254480177`, `64000000 15625 123 499969921875`, `256000000 62500 123
7999879687500`; `dir_walk` `1024 40 50200`, `4096 40 200677`, `16384 40
802777`; `json_filter` `9100 8082`, `36400 16383`, `145600 39028`;
`expr_interp` `4000001 53625`, `16000001 62425`, `64000001 29913`; `sort_map`
`200000 6553549456 54816`, `800000 26214019037 7213`, `3200000 104856099188
14716`. Corrected T-W outcomes (all use the committed pre-stated goals):
`T-W1` not met (median 0.186682 s at or below 0.250 s and T/Rust 0.93x at or
below 1.25x, but T/C-O2 2.04x above 2.00x by 0.04x; owner later stdlib/compiler
literal-scan optimization tier, trigger named consumer need for faster literal
search, closure criterion T/C-O2 at or below 2.00x with median at or below
0.250 s, T/Rust at or below 1.25x, output equality, falsifier measured T/C-O2
above 2.00x under the protocol); `T-W2` met (median 0.011662 s at or below
0.020 s, T/C-O2 1.22x and T/Rust 1.04x at or below 1.25x); `T-W3` not met
(median 0.138698 s above 0.080 s by 0.058698 s, T/C-O2 1.95x above 1.25x by
0.70x, T/Rust 2.76x above 1.50x by 1.26x; owner later workload/stdlib or JSON
data-structure tier, trigger named consumer need for JSON parsing throughput,
closure criterion measured median at or below 0.080 s with both ratios at or
below goals and output equality, falsifier measured median above 0.080 s or
either ratio above goal under the protocol); `T-W4` met (median 0.085256 s at
or below 0.130 s, T/C-O2 0.93x and T/Rust 0.86x at or below 1.10x);
`T-W5` not met (median 0.273971 s at or below 0.280 s, but T/C-O2 1.07x above
1.05x by 0.02x and T/Rust 1.05x (1.0546x) above 1.05x by 0.0046x; owner later
array/sort or allocation tier, trigger named array/allocation optimization
scope, closure criterion measured median at or below 0.280 s with both ratios
at or below 1.05x and output equality, falsifier measured median above 0.280 s
or either ratio above 1.05x under the protocol).

## Corrected extended dir_walk and T-D outcomes

`(measured)` Corrected N=21 extended `dir_walk` at 16384 files, output `16384
40 802777` and `cmp` exit 0 before timing. Before (`tiers/talma_k11/frozen.clif`):
Talma min 0.011075, median 0.011506, max 0.012027, variance 6.905e-08 s^2, peak
RSS 15600 KiB; C-O0 median 0.009655, C-O2 0.009600, Rust 0.011273; ratios
T/C-O0 1.19x, T/C-O2 1.20x, T/Rust 1.02x; floor min 0.000694, median 0.000822,
max 0.001097, variance 5.831e-09 s^2; floor separation 13.99x median / 16.58x
min. After (`current/frozen.clif`): Talma min 0.010965, median 0.011416, max
0.013136, variance 2.046e-07 s^2, peak RSS 15708 KiB; C-O0 median 0.009640,
C-O2 0.009694, Rust 0.011098; ratios T/C-O0 1.18x, T/C-O2 1.18x, T/Rust
1.03x; floor min 0.000759, median 0.000813, max 0.001003, variance 3.459e-09
s^2; floor separation 14.04x median / 15.04x min. Corrected T-D outcomes:
`T-D1` met (median 0.011416 s at or below 0.020 s), `T-D2` met (T/C-O2 1.18x
and T/Rust 1.03x at or below 1.25x), `T-D3` met (14.04x floor median at or
above 10x; no remaining gap). Falsifier for all three: measured N=21 median
above 0.020 s, either ratio above 1.25x, or median below 10x the N=21
empty-process floor under the protocol.

Pinned `tiers/talma_k11/` hashes:

```text
5a8cb249e0e374b46188e9bd676dccf1d3ae0861bfa08cfb80a9910ced7ecc18  tiers/talma_k11/BOTTLENECK_RESULTS.md
0daaccc744c15f391e734a7a13f94ca37a19ed0f9ea4e354b35b0a9e50eb701c  tiers/talma_k11/COMPILER_BENCHMARK.md
dd5f47251385a2cad32a3a405d012726cccb73864dd5d99c424dd2a3d7b2a469  tiers/talma_k11/FREEZE_READINESS.md
b3b1fb01f7707c07bd34c9abb545ffade631bc653b14462791e6eb084c825f0f  tiers/talma_k11/PROPOSAL.md
3d5f4f1ba4d774c6fc134c3ade4abd8897e3ee6e2f495162839311460dc753c2  tiers/talma_k11/check-docs.sh
6a429eace46a4d0a7c347e058d29e74d8cc4095198972519dd43ee048aac04b8  tiers/talma_k11/check-step.sh
17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894  tiers/talma_k11/frozen.clif
d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6  tiers/talma_k11/lib/cmp/base.talma
afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79  tiers/talma_k11/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k11/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k11/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k11/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k11/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k11/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k11/lib/cmp/lexer.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k11/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k11/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k11/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k11/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k11/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k11/lib/cmp/rc.talma
daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711  tiers/talma_k11/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k11/lib/cmp/typecheck.talma
26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb  tiers/talma_k11/lib/cmp/types.talma
6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9  tiers/talma_k11/lib/cmp/unroll.talma
04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212  tiers/talma_k11/src/compiler.talma
285cdbf1797f4e4ae4b609403a7e8013816e71156077272171b2866d3071484d  tiers/talma_k11/test/bottleneck_policy.py
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k11/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k11/test/ci_policy.py
58a9c2a8387fc8345a18f8324e0d4c33ea8c5f9c0a9376fee92e1a222c397d0c  tiers/talma_k11/test/closure_policy.py
35161e96a581f3a0ef471ec54451dcf4f665d7d81036089916de34ee3aa7ae7f  tiers/talma_k11/test/compiler_benchmark_policy.py
bbc12fe4fc957181fd84aaab38efa7fd4b0cce5b68eb7cce7fda75a522765167  tiers/talma_k11/test/dir_walk_extended.py
813e8c6b5fc76272c1d14d7ba4ab3ca4d954414d723b04783cee20b453a9df2e  tiers/talma_k11/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k11/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k11/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k11/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k11/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k11/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k11/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k11/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k11/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k11/test/f078_stat_binding_drop.talma
5780b28445aa48d5710cf2d8ea42bcc84893f96da752f29722bceff8a7ed308d  tiers/talma_k11/test/findings_policy.py
9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82  tiers/talma_k11/test/k10_dir_walk_probe.talma
6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382  tiers/talma_k11/test/k11_inline_probe.talma
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k11/test/k8_compiler_probe.talma
175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0  tiers/talma_k11/test/k9_compiler_probe.talma
f6b91ae2312b36d6133929192aced85c68105acb40f523b41e0dc65a0da1696b  tiers/talma_k11/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k11/test/owned_diag_helper_param.talma
3340680a0848fc178cf36542ce62b77b034f5a77c03dcbe5fd6e436130ee7b45  tiers/talma_k11/test/workload_benchmark_policy.py
```

---

# talma_k11 freeze-readiness: bounded compiler post-RC leaf-call inlining

Built from `tiers/talma_k10/frozen.clif` (1281727 bytes, sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`). The
tier rotates `talma_k10` into retained `tiers/talma_k10/` with 49 files and
copy identity 49/49, keeps 50 files in `current/`, and adds gate arms `K11a`,
`K11b`, `K11c`, and `K11d`. Baseline commit on `main` is
`7b427439cc472341db1d8dc7f2539a58822cee54`; `tiers/` holds 65 previous
retained tiers. The two changed compiler files are
`current/src/compiler.talma` (sha256
`04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212`, 5271
bytes) and `current/lib/cmp/unroll.talma` (sha256
`6e82ec9c22092e514704e68fa6609c5ecb4e59930f859dbd4a06f45ede7065a9`, 27819
bytes); the other 17 compiler modules and all eight stdlib modules stay
byte-identical to `tiers/talma_k10/`. The new probe is
`current/test/k11_inline_probe.talma` (sha256
`6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382`);
its expected stdout is the 11-byte stream `K11 PROBE\n\0` with trailing NUL
and exit 0.
`current/frozen.clif` is 1312916 bytes sha256
`17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`; fixed
point: `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif`, A/B
self-emit equal the seed, and `clif_A` is 1330267 bytes sha256
`5453c9124c2ea55886fc985d6b701f2f46ced27be0841c6565dbe9f5d54da8a8`; the
k2 precedent values are clif_A 1273026 sha256
`be682dc626301271a9dd1724b6b2cf3b4260abd3237f9f4bbfd96b81bde76937`, clif_B
1266105 sha256
`38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`. Target
`T-W1` is met; `T-W3`, `T-W4`, `T-W5`, and `T-D3` remain not met with gaps,
owners, triggers, and falsifiers in `docs/PERFORMANCE_PROGRESS.md`; `F079`
stays open with `rows=79` and `closure=3`; `F049`/`F070` process-lifetime
tradeoff keeps `T-C3`/`T-C4` not met. No timing threshold is asserted and no
CI timing assertion is added. Rejected pre-RC design: pre-RC inlining ran before captureRewriteDefns and
removed the call boundary before crwTermArgs inserted talmaIncRc; the compiler
bridges drop-tracked Type/Term/Surface values through scalar i64 parameters,
so the removed call exposed an early drop via placeDeadDrop -> paramDropOwned
-> crwDefns. The minimal applyI64Fn/FnType closure-call reproducer compiled
with parent A exit 0; child B exited 1 with `tier11: 1:1: callee expression is
not a function type`, and Valgrind on B added `Invalid read of size 4` in
tcCallIndirect (11 errors/5 contexts versus 10/4 on A). Post-RC placement
avoids the defect because a drop-tracked argument needing talmaIncRc wrapping
is a call term excluded by the simple-argument rule, and simple arguments lose
no call-boundary RC increment. Rejected-design owner: `compiler/RC ownership
tier`; trigger: any future pre-RC call-site inliner or any change removing
call-boundary RC increment for drop-tracked arguments; falsifier: a compiler
build that inlines a call whose drop-tracked argument needs talmaIncRc
wrapping or loses that wrapper, failing the minimal applyI64Fn/FnType
reproducer with exit 1 `callee expression is not a function type` and
Valgrind invalid read in tcCallIndirect. Fixed-point adaptation follows the
k2 precedent: clif_A != clif_B and clif_B == clif_C == current/frozen.clif.

## Gate evidence and inherited adaptations

`(measured)` Final-head local gate: `/usr/bin/time -p bash current/check-step.sh`
exits 0 with final line `all checks passed (.clif size: 1312916 bytes)` and
`real 269.11` s against the recorded k10 local 264.49 s (+4.62 s, at or below
the 30 s local addition target); `bash current/check-docs.sh` exits 0. CI run
`51302497115` for head `c4f6efd78ef1d8de2c6c094bb389ded5e92beab1` passed
`check` 674 s (09:52:00Z–10:03:14Z) and `platform-arm64` 104 s
(09:51:58Z–09:53:42Z), both below the 960 s and 720 s 80% ceilings.

`(derived)` Inherited gate adaptations recorded in `current/check-step.sh`:

- Nonempty-only parent/child CLIF pair checks were removed; inherited exact
  identity uses `k11_exact_clif_check` (`cmp -s`), T23/K9 target-function
  identity uses `k11_block_equal` for `mapInc`, `boxlen`, `depth`, `fib`,
  `sumTo`, `boxVal`, and `pairSum`, and fixtures whose full CLIF changes under
  active inlining use compile/assemble/link/run exit-and-stdout parity via
  `k11_semantic_parity_clif` (M1a, M1j, and K9a divergent cases). K9a uses
  exact `cmp -s` when parent k8 and child k11 CLIF match and compiled run
  parity otherwise; 25/25 parity cases pass.
- Fire-on-fault arms reject mutated exact identity, target-block equality,
  semantic parity, K9 probe block equality, and K8 probe exact identity, each
  with its diagnostic.
- K9c tightens the child interposer bound to 1% over parent for malloc count
  and requested bytes, with two fire-on-fault arms rejecting +1.1%; compiler
  binary Valgrind host skip is pinned to `ERROR SUMMARY: 133 errors from 17
  contexts` for both parent and child (or exact `0 errors from 0 contexts`
  for both), with fault arms rejecting 134 errors and 18 contexts.
- K9c revert-sources compiles reverted k11 changed sources
  (`current/src/compiler.talma` and `current/lib/cmp/unroll.talma` replaced
  from `tiers/talma_k10/`) with the retained k10 parent compiler, asserts
  byte-identical `tiers/talma_k10/frozen.clif`, inequality with
  `current/frozen.clif`, probe parity, and rejection by allowlist and exact
  seed guards.
- Policy/count/token adaptations: current exact 50-file list; retained
  `tiers/talma_k10/` 49/49 copy identity and 49 pins; 65 previous retained
  tiers; seed 1312916 bytes sha256
  `17b9308d046d9a8c7c3185132c7e1c1a2ec1f92bfc52068a49e7053976874894`; k11
  two-file compiler allowlist (`current/src/compiler.talma`, `current/lib/cmp/unroll.talma`)
  plus 17 unchanged module hashes; all eight stdlib hashes unchanged;
  `clif_A != clif_B` with `clif_B == clif_C == current/frozen.clif` and A/B
  self-emit equal to seed; `k10_pins=49`; `tiers=65`; and K8a/K10a log
  messages updated to the actual k11 seed, allowlist, and fixed-point
  properties.

Pinned `tiers/talma_k10/` hashes:

```text
5a8cb249e0e374b46188e9bd676dccf1d3ae0861bfa08cfb80a9910ced7ecc18  tiers/talma_k10/BOTTLENECK_RESULTS.md
2a45160aa8c4d75b0c8a5ca8513f7ace9e1f22a94b03791285f6a6cea62031e7  tiers/talma_k10/COMPILER_BENCHMARK.md
44c6584c721b1f1cacd06e3cfe72dbf08715aa4b937e640887a95be166f63df4  tiers/talma_k10/FREEZE_READINESS.md
d81327c11d4ba6ff59ea82a394601eeaa6e4e76691aa9ff1a259f0c902b77d5a  tiers/talma_k10/PROPOSAL.md
3d5f4f1ba4d774c6fc134c3ade4abd8897e3ee6e2f495162839311460dc753c2  tiers/talma_k10/check-docs.sh
21445efcbc7219e5a0b0c78d31e9679a1c238d8ab06f5bfe43e9dd235532f63b  tiers/talma_k10/check-step.sh
41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e  tiers/talma_k10/frozen.clif
d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6  tiers/talma_k10/lib/cmp/base.talma
afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79  tiers/talma_k10/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k10/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k10/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k10/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k10/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k10/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k10/lib/cmp/lexer.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k10/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k10/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k10/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k10/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k10/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k10/lib/cmp/rc.talma
daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711  tiers/talma_k10/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k10/lib/cmp/typecheck.talma
26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb  tiers/talma_k10/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k10/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k10/src/compiler.talma
285cdbf1797f4e4ae4b609403a7e8013816e71156077272171b2866d3071484d  tiers/talma_k10/test/bottleneck_policy.py
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k10/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k10/test/ci_policy.py
58a9c2a8387fc8345a18f8324e0d4c33ea8c5f9c0a9376fee92e1a222c397d0c  tiers/talma_k10/test/closure_policy.py
567eb16547e3ba49266c7b1dfee2f19818cec9619115f56e635cfdf73adb0aad  tiers/talma_k10/test/compiler_benchmark_policy.py
bbc12fe4fc957181fd84aaab38efa7fd4b0cce5b68eb7cce7fda75a522765167  tiers/talma_k10/test/dir_walk_extended.py
bc4951ea4b3f4e741c6d9c5e7c9d50f4b7d1e288a747fac336157eb5b5e2e46b  tiers/talma_k10/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k10/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k10/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k10/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k10/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k10/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k10/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k10/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k10/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k10/test/f078_stat_binding_drop.talma
5780b28445aa48d5710cf2d8ea42bcc84893f96da752f29722bceff8a7ed308d  tiers/talma_k10/test/findings_policy.py
9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82  tiers/talma_k10/test/k10_dir_walk_probe.talma
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k10/test/k8_compiler_probe.talma
175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0  tiers/talma_k10/test/k9_compiler_probe.talma
924d6f735cdefce3c92bcb5810fdca4844e3a8696eae8f7f67c8dbd6ffd2fe77  tiers/talma_k10/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k10/test/owned_diag_helper_param.talma
3340680a0848fc178cf36542ce62b77b034f5a77c03dcbe5fd6e436130ee7b45  tiers/talma_k10/test/workload_benchmark_policy.py
```

# talma_k10 freeze-readiness: bounded stdlib dir_walk direct-load/store optimization

Built from retained `tiers/talma_k9/frozen.clif`; inherited s1-s4, m1-m8,
c1-c7, o1-o6, r1-r10, x1, l1, x2-x7, d1, h1-k9 gates, model corpus, old-root
hashes, frozen records, `D1_HASHES rows=35`, pins, and fixed points stay green
on the x86_64 host. This is the as-built record for `current/PROPOSAL.md` and
`current/FREEZE_READINESS.md`. The tier rotates `talma_k9` to retained
`tiers/talma_k9/` (48 files, copy identity 48/48; 64 previous retained tiers in
the current map), optimizes only `stdlib/lib/std/dir.talma`,
`stdlib/lib/std/path.talma`, and `stdlib/lib/std/stat.talma` by removing
per-byte helper calls in copy and NUL-scan loops, keeps compiler source and
`current/frozen.clif` byte-identical to `tiers/talma_k9/` (20/20 identity,
seed delta 0; current tree 49 files), adds
`current/test/k10_dir_walk_probe.talma`, updates
`docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and
`docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K10a`, `K10b`, `K10c`,
and `K10d`. The current tree has 49 files; `tiers/` holds 64 previous retained
tiers. Retained `talma_k1` through `talma_k9` gates and inherited `K1a`-`K1f`,
`K2a`-`K2f`, `K3a`-`K3f`, `K4a`-`K4d`, `K5a`-`K5c`, `K6a`-`K6d`, `K7a`-`K7d`,
`K8a`-`K8d`, and `K9a`-`K9d` arms stay green; `STATE.md` is not edited and no
gate assertion reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline, rotation, and current facts

`(measured)` Baseline on `main` `459a619c32fdbaac05dbba304fa39a6b7ac9065e`:
`current/` is `talma_k9` with 48 files, `current/frozen.clif` is 1281727 bytes
with sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`,
`tiers/` has 63 retained tiers and no `tiers/talma_k9/`, and
`docs/FINDINGS.md` has `rows=79` and `closure=3` with open `F079`.

`(derived)` The new retained tier is `tiers/talma_k9/`, a byte-identical copy
of baseline `current/` (48 files, same modes, copy identity 48/48, 48 pinned
sha256 rows). The new current tier is `talma_k10` at `current/` with 49 files:
the 48 copied files with updated records, policies, and gates plus
`current/test/k10_dir_walk_probe.talma`. `tiers/` holds 64 previous retained
tiers. Falsifier: any copy byte, pin hash, file count, or seed byte differs.

`(measured)` The bounded stdlib change edits only `stdlib/lib/std/dir.talma`
sha256 `c0391d27423ec75d7e235f346303511fd18047086b711c152a998494aaaaa4d0`,
`stdlib/lib/std/path.talma` sha256
`2007323d4bc18c6aec56c7e3f786303596642c450d8d4455ca928f3f2d60c50e`, and
`stdlib/lib/std/stat.talma` sha256
`aedc47aab6c1919917de112a0a6bb94f9ff372e2c630cb3c142985c46df0c5cd`; the
other five stdlib modules keep baseline hashes
`fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8` (`args`),
`23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d` (`bytes`),
`3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b` (`env`),
`fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499` (`io`),
and `1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7` (`sys`).
Exports, signatures, error codes, scratch buffer sizes (`dirPathScratch` 4096,
`statPathScratch` 4096, `statStructScratch` 144), the one-cell 48-byte `Stat`
carrier, and allocation behavior are unchanged. Falsifier: any other stdlib
module changes, any contract check fails, or `K10b` finds a per-byte helper
call in the hot loops.

`(measured)` Compiler source and seed are byte-identical to `tiers/talma_k9/`:
nineteen compiler sources plus `current/frozen.clif` match 20/20, seed delta 0,
`current/frozen.clif` 1281727 bytes sha256
`41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, and
`clif_A == clif_B == clif_C == current/frozen.clif` (`cmp` exit 0).
`(derived)` Parent-versus-child compiler benchmark delta is 0 by copy identity;
falsifier: any compiler source or seed byte difference, any emitted CLIF sha
difference, or any measured matched-metric delta above 0. No compiler
benchmark timing rerun is needed.

`(measured)` Before and after `dir_walk` N=9 at 16384 files: Talma median
0.032215 s before and 0.016018 s after (`-50.28%`), C-O0 0.016092 s to
0.016098 s, C-O2 0.016098 s to 0.016028 s, Rust 0.016100 s to 0.016090 s;
T/C-O2 2.00x to 1.00x, T/Rust 2.00x to 1.00x; output equality
`16384 40 802777`; peak RSS 16304 to 16456 KiB; floor 0.001811 s to
0.001783 s. Extended N=21 at 16384 files: Talma median 0.032218 s before and
0.016682 s after (`-48.22%`), C-O0 0.016084 s to 0.016363 s, C-O2 0.016052 s
to 0.015843 s, Rust 0.016086 s to 0.015900 s; T/C-O2 2.01x to 1.05x, T/Rust
2.00x to 1.05x; output equality `cmp` exit 0; floor median 0.001805 s to
0.001851 s. Target outcomes: `T-W2` met, `T-D1` met (N=21 median 0.016682 s at
or below 0.020 s), `T-D2` met (1.02x and 1.05x at or below 1.25x), `T-D3` not
met because 0.016682 s is 9.01x floor median, below the 10x goal; remaining
gap 0.001828 s to 0.018510 s, owner later workload/instrument tier, trigger
floor-separation re-evaluation or larger-size protocol, falsifier measured
N=21 median below 10x the N=21 empty-process floor.

Pinned `tiers/talma_k9/` hashes:

```text
5a8cb249e0e374b46188e9bd676dccf1d3ae0861bfa08cfb80a9910ced7ecc18  tiers/talma_k9/BOTTLENECK_RESULTS.md
2a45160aa8c4d75b0c8a5ca8513f7ace9e1f22a94b03791285f6a6cea62031e7  tiers/talma_k9/COMPILER_BENCHMARK.md
79e054f8df10db6ae82432e2ec8c341d1819039ff057248e5c5dda231067582f  tiers/talma_k9/FREEZE_READINESS.md
05779b084767721a71680eb0e602c91d85ba4abac1be509d1bf448b5f1944e44  tiers/talma_k9/PROPOSAL.md
3d5f4f1ba4d774c6fc134c3ade4abd8897e3ee6e2f495162839311460dc753c2  tiers/talma_k9/check-docs.sh
932e584fa8451e8819365902ecff21ba941789150375668c2d0e57ee5321c6ec  tiers/talma_k9/check-step.sh
41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e  tiers/talma_k9/frozen.clif
d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6  tiers/talma_k9/lib/cmp/base.talma
afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79  tiers/talma_k9/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k9/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k9/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k9/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k9/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k9/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k9/lib/cmp/lexer.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k9/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k9/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k9/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k9/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k9/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k9/lib/cmp/rc.talma
daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711  tiers/talma_k9/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k9/lib/cmp/typecheck.talma
26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb  tiers/talma_k9/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k9/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k9/src/compiler.talma
285cdbf1797f4e4ae4b609403a7e8013816e71156077272171b2866d3071484d  tiers/talma_k9/test/bottleneck_policy.py
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k9/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k9/test/ci_policy.py
58a9c2a8387fc8345a18f8324e0d4c33ea8c5f9c0a9376fee92e1a222c397d0c  tiers/talma_k9/test/closure_policy.py
567eb16547e3ba49266c7b1dfee2f19818cec9619115f56e635cfdf73adb0aad  tiers/talma_k9/test/compiler_benchmark_policy.py
bbc12fe4fc957181fd84aaab38efa7fd4b0cce5b68eb7cce7fda75a522765167  tiers/talma_k9/test/dir_walk_extended.py
3d93566d2e9fb5ed16763fc0fbe62dae7c03105c1ce0f3653dfff8062b5883b9  tiers/talma_k9/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k9/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k9/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k9/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k9/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k9/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k9/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k9/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k9/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k9/test/f078_stat_binding_drop.talma
5780b28445aa48d5710cf2d8ea42bcc84893f96da752f29722bceff8a7ed308d  tiers/talma_k9/test/findings_policy.py
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k9/test/k8_compiler_probe.talma
175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0  tiers/talma_k9/test/k9_compiler_probe.talma
7b823f84d019b3887729cd0fd914cbf9e569092e32efcfed76e9430d2916bc32  tiers/talma_k9/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k9/test/owned_diag_helper_param.talma
3340680a0848fc178cf36542ce62b77b034f5a77c03dcbe5fd6e436130ee7b45  tiers/talma_k9/test/workload_benchmark_policy.py
```

## Probe, helper, and gate evidence

`(measured)` `current/test/k10_dir_walk_probe.talma` (sha256
`9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82`) has
expected stdout `K10 PROBE\n` (10 bytes) and exit 0; compiled CLIF is 97489
bytes sha256
`8f7987af13e5593f3a10a447931e9dd87a3c138b366b2e1eaeab34354ae1c417`; compiled
probe Valgrind reports `ERROR SUMMARY: 0 errors from 0 contexts` with 4 allocs
and 4 frees (192 bytes); interposer compile counts are
162802/1/162801/5800152; the compiler-binary Valgrind host skip names the
unchanged pre-existing compiler field-read pattern and `F049`/`F070`
process-lifetime buffers while the compiled probe arm stays clean. Two fault
stdlibs (corrupted `pathCopyRange` destination offset and dropped `dirOpen`
NUL check) compile, link, and run, and each fails the probe's expected
output/exit. The structural guard `K10b` checks 13 hot functions for direct
`load.i8`/`store.i8` and no per-byte calls; the baseline-style helper-call
stdlib and a single reverted loop both compile and are rejected.

## Fire-on-fault and gate evidence

Gate arms `K10a`, `K10b`, `K10c`, and `K10d` land in `current/check-step.sh`
with inherited assertions kept and expected-count/header/stdlib-hash
adaptations recorded: current file count 48 -> 49 in K2a through K10a and exact
lists in K7a/K8a/K9a/K10a add `test/k10_dir_walk_probe.talma`, root-hygiene
tier count 63 -> 64 in K2f/K3f/K4d/K5c/K6d/K7d/K8d/K9d/K10d, current-tier
aliases `talma_k9` -> `talma_k10`, parent seed `tiers/talma_k9/frozen.clif`,
old-stdlib hash checks in 24 inherited blocks plus the O3A old-root block
updated to the three new pinned hashes while the five unchanged module hashes
stay baseline, and `M3b` path fault seds adapted to the direct-load expressions
with the same assertions. K10a has six fire-on-fault arms (extra current file,
missing current file, changed compiler source, changed seed, unexpected stdlib
change including `env.talma` and extra module, retained k9 pin drift). K10b has
positive dir_walk/probe structural checks, before-failing baseline-style
helper-call stdlib compiled and rejected, and fire-on-fault single reverted
loop compiled and rejected. K10c has probe compile/run/Valgrind/interposer,
dir_walk outputs `1024 40 50200` and `16384 40 802777`, and two fault stdlibs
compiled, linked, run, and rejected. K10d has findings/docs/root/milestone/
progress/workload positive and eight fire-on-fault arms (wrong `F079` status,
mutated progress value, mutated target outcome, mutated baseline value,
forbidden role token, stale token, mutated frozen record pin, root layout
token). R1/R2/R10 old-root manifest checks and R10/X/L/D closure validator
invocations use scratch copies of the frozen R1 manifest and R10 closure record
with only the three updated stdlib hashes substituted; the frozen manifest,
closure record, and R10_HASHES pins stay byte-identical. `(measured)` Local
final gate: `/usr/bin/time -p bash current/check-step.sh` exits 0 with final
line `all checks passed (.clif size: 1281727 bytes)` and `real 264.49` s
against the recorded k9 local `260.01` s (+4.48 s, at or below the 30 s local
addition target); `bash current/check-docs.sh` exits 0 and reports
`real 0.32` s. `bash benchmarks/compiler/run.sh --check` exits 0 with
self-compile CLIF equal to seed and fixture two-run equality; `bash
benchmarks/workloads/run.sh --check` exits 0 with `workloads=5 sizes=3
output=byte-equal no timing performed no record written`. `(derived)`
Projection from observed post-merge main merge `check` 485 s
(05:35:27Z–05:43:32Z) plus 4.48 s is 489.48 s, below the 13-minute (780 s)
projected target and the 16-minute (960 s) 80% ceiling; `platform-arm64`
107 s (05:35:26Z–05:37:13Z) plus under one second of static docs work stays
far below the 12-minute (720 s) ceiling; the docs-only ledger fast path stays
at 7 s check and 6 s platform-arm64. No timing run occurs in CI and no timing
threshold is asserted.

# Historical talma_k9 snapshot

# talma_k9 freeze-readiness: bounded compiler hot-accessor and call-overhead reduction

Built from retained `tiers/talma_k8/frozen.clif`; inherited s1-s4, m1-m8, c1-c7, o1-o6, r1-r10, x1, l1, x2-x7, d1, h1-k8 gates, model corpus, old-root hashes, frozen records, `D1_HASHES rows=35`, pins, and fixed points stay green on the x86_64 host. This is the as-built record for `current/PROPOSAL.md` and `current/FREEZE_READINESS.md`. The tier rotates `talma_k8` to retained `tiers/talma_k8/` (47 files, copy identity 47/47; 63 previous retained tiers in the current map), changes the four allowed compiler modules `current/lib/cmp/base.talma`, `current/lib/cmp/borrow.talma`, `current/lib/cmp/reuse.talma`, and `current/lib/cmp/types.talma`, regenerates `current/frozen.clif` to 1281727 bytes with sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`, adds `current/test/k9_compiler_probe.talma`, updates `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K9a`, `K9b`, `K9c`, and `K9d`. The current tree has 48 files; `tiers/` holds 63 previous retained tiers. Retained `talma_k1` through `talma_k8` gates and inherited `K1a`-`K1f`, `K2a`-`K2f`, `K3a`-`K3f`, `K4a`-`K4d`, `K5a`-`K5c`, `K6a`-`K6d`, `K7a`-`K7d`, and `K8a`-`K8d` arms stay green; `STATE.md` is not edited and no gate assertion reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command, instrument, conditions, and output; `(derived)` when it names premises and the step; `(hypothesis)` when it names the observation that would settle it. Load-bearing claims carry a falsifier.

## Baseline, rotation, and current facts

`(measured)` Baseline on `main` `f18a2f7d55120df8db69815e7fc100cdcaa9dfee`: `current/` is `talma_k8` with 47 files, `current/frozen.clif` is 1278610 bytes with sha256 `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`, `tiers/` has 62 retained tiers and no `tiers/talma_k8/`, and `docs/FINDINGS.md` has `rows=79` and `closure=3` with open `F079`.

`(derived)` The new retained tier is `tiers/talma_k8/`, a byte-identical copy of baseline `current/` (47 files, same modes, copy identity 47/47, 47 pinned sha256 rows). The new current tier is `talma_k9` at `current/` with 48 files: the 47 copied files with updated records, policies, gates, changed compiler source, and new seed, plus `current/test/k9_compiler_probe.talma`. `tiers/` holds 63 previous retained tiers. Falsifier: any copy byte, pin hash, file count, or seed byte differs.

`(measured)` The bounded compiler change edits only the four allowed modules: `current/lib/cmp/base.talma` sha256 `d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6` (direct `listGet`, first-byte `sliceEq`, length-checked first-byte `sliceEqCstr`, and updated section 6 three-word raw list state-cell comment), `current/lib/cmp/borrow.talma` sha256 `afb0b2e268fffa715656e14a9bdaec0c3a886cbea73cea6437b88a86b4b48b79` (direct borrow-signature fields in hot lookup and fixpoint paths), `current/lib/cmp/reuse.talma` sha256 `daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711` (short-circuit GATE-B and direct `DefnEntry` reads), and `current/lib/cmp/types.talma` sha256 `26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb` (direct A4 `tagOf`/field reads and hot table lookups). `current/src/compiler.talma` keeps sha256 `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`; the other fourteen compiler modules stay byte-identical to `tiers/talma_k8/`. The K9a gate asserts the stage-3 final A4 layout (`layoutA4` 1, `readLayout` and `emitLayout` `layoutA4`) and the three-word raw list cell offsets. Emitted codegen rules and user-program codegen are unchanged; parent and child compilers emit byte-identical CLIF for both probes, the five workload sources, and the 18 fixture compiles. Falsifier: any other compiler source changes, a layout assertion fails, or any parent/child emitted CLIF differs.

`(measured)` The fixed-point chain `P -> clif_A -> A -> clif_B -> B -> clif_C` from parent seed `tiers/talma_k8/frozen.clif` gives `clif_A == clif_B == clif_C == current/frozen.clif` (`cmp` exit 0); the new seed is 1281727 bytes with sha256 `41c3cec4652cf83d01cf26f906dce8e16581f4464d56a40dadf31601578fea6e`. Parent and child self-compile benchmark:
`bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k8/frozen.clif --out current/COMPILER_BENCHMARK.md` on the same host/session with N=9, one warm-up, 4 GB vmem and 60 s compile caps, quiet host check, and 0.001781 s empty-process floor. Parent median 0.615349 s, child median 0.214759 s (min 0.214512 s, max 0.214906 s, variance 1.127e-08 s^2), -65.10%; peak RSS 110696 KiB (-0.02%); interposer malloc/free/live/requested bytes 2320927/55/2320872/83488752 (+0.00% each); six scaling medians within -71.77% to -43.72%. Target outcomes: `T-C1` met (0.214759 s at or below 0.550 s), `T-C2` met (110696 KiB at or below 140000 KiB), `T-C5` met (83488752 bytes at or below 100000000 bytes), `T-C3` and `T-C4` not met under the unchanged process-lifetime `F049`/`F070` tradeoff; the bounded target at or below 0.620 s is met. No timing value is a threshold and no CI timing assertion is added. Evidence is in `current/COMPILER_BENCHMARK.md`, `current/FREEZE_READINESS.md`, and `docs/PERFORMANCE_PROGRESS.md`.

`(derived)` The probe `current/test/k9_compiler_probe.talma` has expected stdout `K9 PROBE\n` (9 bytes) and exit 0, parent/child CLIF equality, interposer compile counts child not above parent (equal 55314/2/55312/1988912 recorded), compiled-probe Valgrind clean, and a named compiler-binary host skip with identical parent/child `133 errors from 17 contexts`. Gate arms `K9a`, `K9b`, `K9c`, and `K9d` cover rotation/pins/layout/parity, compiler benchmark policy and 10% margin, probe/interposer/Valgrind/fault compilers, and findings/docs/root/milestone/progress with fire-on-fault arms. No new primitive, compiler pass, workload source, or CI timing assertion is added; `docs/FINDINGS.md` stays unchanged at `rows=79` and `closure=3` with open `F079` and seven resolved `talma_k6` rows.

Pinned `tiers/talma_k8/` hashes:

```text
5a8cb249e0e374b46188e9bd676dccf1d3ae0861bfa08cfb80a9910ced7ecc18  tiers/talma_k8/BOTTLENECK_RESULTS.md
4c3adf0265c7679583e6d4adfcd91b6862f413808f7327449255eed7cee1ea90  tiers/talma_k8/COMPILER_BENCHMARK.md
7d660f2a929a910dd710d4220765c0e02c9db9a3ae752d5e0c80b953be0cd850  tiers/talma_k8/FREEZE_READINESS.md
76be275508d9ba3ffb0881a252242d285bfc153a7046ff9a02568ffe6639ad5e  tiers/talma_k8/PROPOSAL.md
3d5f4f1ba4d774c6fc134c3ade4abd8897e3ee6e2f495162839311460dc753c2  tiers/talma_k8/check-docs.sh
6df6872187659d15403b1adbd63285ba672dd0155925498dd39c946dba1cf8c1  tiers/talma_k8/check-step.sh
fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c  tiers/talma_k8/frozen.clif
5599a4d0bde97f0157f7ff36d24e835d59726f0ed282d10320f2de54f39fcda4  tiers/talma_k8/lib/cmp/base.talma
6b3b2b4ef126b2ad2cbc16fbe32cdabdae0f101adc254931b9bcb6dd4b41a5b6  tiers/talma_k8/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k8/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k8/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k8/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k8/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k8/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k8/lib/cmp/lexer.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k8/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k8/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k8/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k8/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k8/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k8/lib/cmp/rc.talma
0fc739ba14c91bb087d7a041875b512ef57aab7b071d5d30ca4bc1ffb179a538  tiers/talma_k8/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k8/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_k8/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k8/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k8/src/compiler.talma
285cdbf1797f4e4ae4b609403a7e8013816e71156077272171b2866d3071484d  tiers/talma_k8/test/bottleneck_policy.py
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k8/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k8/test/ci_policy.py
58a9c2a8387fc8345a18f8324e0d4c33ea8c5f9c0a9376fee92e1a222c397d0c  tiers/talma_k8/test/closure_policy.py
2e725d9f3b843bc210e46e2fdfacf6656cae46ca60f7f34e372953a92642bdc7  tiers/talma_k8/test/compiler_benchmark_policy.py
bbc12fe4fc957181fd84aaab38efa7fd4b0cce5b68eb7cce7fda75a522765167  tiers/talma_k8/test/dir_walk_extended.py
a0314c4da1e1c1321676a97b3ab91a6ab9e64ad3c89acd74336b5f2eb99fe7fe  tiers/talma_k8/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k8/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k8/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k8/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k8/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k8/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k8/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k8/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k8/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k8/test/f078_stat_binding_drop.talma
5780b28445aa48d5710cf2d8ea42bcc84893f96da752f29722bceff8a7ed308d  tiers/talma_k8/test/findings_policy.py
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k8/test/k8_compiler_probe.talma
0e3e9b7a3df02bca62fb03aa49f7c838894a37cba34bd83962f997dfd24c8143  tiers/talma_k8/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k8/test/owned_diag_helper_param.talma
3340680a0848fc178cf36542ce62b77b034f5a77c03dcbe5fd6e436130ee7b45  tiers/talma_k8/test/workload_benchmark_policy.py
```

## Probe, helper, and gate evidence

`(measured)` `current/test/k9_compiler_probe.talma` (sha256 `175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0`) has expected stdout `K9 PROBE\n` (9 bytes) and exit 0; parent and child CLIF are equal (29096 bytes, sha256 `d0f9cb1a0bb5f0e5119a42525ebcd66475178d74887f15f79af021d77bf0519b`); compiled binaries exit 0 and print the expected 10 bytes; interposer compile counts are equal parent/child 55314/2/55312/1988912 (child not above parent, equality recorded); Valgrind on the compiled probe reports `ERROR SUMMARY: 0 errors` with 5 allocs and 5 frees; compiler-binary Valgrind host skip names identical parent/child `133 errors from 17 contexts` in pre-existing field reads plus process-lifetime buffers `F049`/`F070`. `current/test/dir_walk_extended.py` remains syntax-checked without a timing run in CI; `bash benchmarks/workloads/run.sh --check` exits 0 with five workloads at three sizes byte-equal. Policy and gate evidence: `docs_policy.py` live-doc scan includes `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, and `docs/PERFORMANCE_PROGRESS.md`; `milestone_policy.py` checks the progress record, target outcomes, post-change baseline, tradeoff, and frozen records; `compiler_benchmark_policy.py` checks parent/child seeds, changed source allowlist, record rows, delta rows, the 10% margin, and child median below parent; root hygiene reports `tiers=63 arcs=5`.

## Policies, fire-on-fault arms, and CI projection

Gate arms `K9a`, `K9b`, `K9c`, and `K9d` land in `current/check-step.sh` with inherited assertions kept and expected-count/header adaptations recorded: current file count 47 -> 48 in K1a through K9a, root-hygiene tier count 62 -> 63 in K2f, K3f, K4d, K5c, K6d, K7d, K8d, and K9d, current-tier symlink and variables retargeted to `talma_k9`, parent seed retargeted to `tiers/talma_k8/frozen.clif`, and 47 retained k8 pins added. K9a has 5 fire-on-fault arms (extra current file, missing current file, changed seed byte, unexpected changed compiler source, retained k8 pin drift). K9b has a before-failing k8-like baseline tree, 10% margin enforcement, and fire-on-fault arms (parent seed file, parent hash in record, record row, delta row, source hash in record, changed source outside allowlist, unchanged allowed source, frozen baseline, timing threshold injection, parent-equals-child). K9c has probe parent/child CLIF equality, probe output, interposer counts child not above parent with equality recorded, before-failing parent-as-child assertion, Valgrind clean compiled probe, compiler-binary host skip, and two fault-compiler arms that compile, assemble, link, and run: a corrupted inlined accessor offset fails probe CLIF/output correctness, and a tree reverting the four sources to `tiers/talma_k8/` emits the parent seed and is rejected by the seed/fixed-point/allowlist assertion. K9d has findings/docs/root/milestone positive and fire-on-fault arms (wrong `F079` status, mutated progress value, mutated target outcome, mutated after-baseline value, forbidden role token, stale token, root layout token, mutated frozen record pin). No timing run occurs in CI and no timing threshold is asserted. `(measured)` Local final gate: `/usr/bin/time -p bash current/check-step.sh` exits 0 with final line `all checks passed (.clif size: 1281727 bytes)` and `real 260.01` s against recorded k8 local `292.26` s (-32.25 s); `bash current/check-docs.sh` reports `real 0.31` s. `bash benchmarks/compiler/run.sh --check` exits 0 with self-compile CLIF equal to seed and fixture two-run equality; `bash benchmarks/workloads/run.sh --check` exits 0 with `workloads=5 sizes=3 output=byte-equal no timing performed no record written`. `(derived)` Projection from observed post-merge `check` 719 s plus the bounded static addition stays below the 13-minute (780 s) projected target and the 16-minute (960 s) 80% ceiling; `platform-arm64` 71 s plus under two seconds of static work stays below the 12-minute (720 s) 80% ceiling. No new primitive, compiler pass, workload source, or CI timing assertion is added; `docs/FINDINGS.md` stays unchanged at `rows=79` and `closure=3` with open `F079` and seven resolved `talma_k6` rows; the frozen records stay unchanged at their recorded sha256 values.

## Historical talma_k8 snapshot

# talma_k8 freeze-readiness: bounded compiler buffer/list allocation reduction

Built from retained `tiers/talma_k7/frozen.clif`; inherited s1-s4, m1-m8,
c1-c7, o1-o6, r1-r10, x1, l1, x2-x7, d1, h1-k8 gates, model corpus, old-root
hashes, frozen records, `D1_HASHES rows=35`, pins, and fixed points stay green
on the x86_64 host. This is the as-built record for `current/PROPOSAL.md` and
`current/FREEZE_READINESS.md`. The tier rotates `talma_k7` to retained
`tiers/talma_k7/` (45 files, copy identity 45/45; 62 previous retained tiers in
the current map), changes only the bounded compiler buffer/list helper source
`current/lib/cmp/base.talma` with minimal call-site adjustments in
`current/lib/cmp/loader.talma` and `current/lib/cmp/prelude.talma`, regenerates
`current/frozen.clif` to 1278610 bytes with sha256
`fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`, adds
`current/test/k8_compiler_probe.talma` and `current/test/dir_walk_extended.py`,
adds `docs/PERFORMANCE_PROGRESS.md`, updates `docs/PERFORMANCE_BASELINE.md` and
`docs/PERFORMANCE_MILESTONE.md`, and adds gate arms `K8a`, `K8b`, `K8c`, and
`K8d`. The current tree has 47 files; `tiers/` holds 62 previous retained tiers.
Retained `talma_k1` through `talma_k7` gates and inherited `K1a`-`K1f`,
`K2a`-`K2f`, `K3a`-`K3f`, `K4a`-`K4d`, `K5a`-`K5c`, `K6a`-`K6d`, and
`K7a`-`K7d` arms stay green; `STATE.md` is not edited and no gate assertion
reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline and current facts

- Baseline commit `0cb5ed7fc8173d9a7a61b6e67e2e12114481416e` on `main`, clean
  tree; `tiers/talma_k7/` did not exist; `tiers/` had 61 retained tiers;
  `current/` held `talma_k7` with 45 files; `current/frozen.clif` was 1277522
  bytes with sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`;
  `docs/FINDINGS.md` has `rows=79` and `closure=3` with open `F079`. CI runs
  from `gh run view`: merge run `51228161772` for `2ed1267` was green with
  `check` 526 s (8m46s) and `platform-arm64` 112 s (1m52s); ledger run
  `51228173538` for `0cb5ed7` took the docs-only fast path (6 s and 7 s).
- Retained `tiers/talma_k7/` has 45 files: `tiers/talma_k7/frozen.clif` is
  1277522 bytes, sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`; its
  file list is the baseline `current/` tree with copy identity 45/45. Retained
  `tiers/talma_k6/` has 44 files, `tiers/talma_k5/` has 42 files,
  `tiers/talma_k4/` has 40 files, `tiers/talma_k3/` has 39 files,
  `tiers/talma_k2/` has 35 files, `tiers/talma_k1/` has 30 files,
  `tiers/talma_h1/` has 27 files, `tiers/talma_h2/` has 28 files, and
  `tiers/talma_h3/` has 29 files.
- Current tier `talma_k8` at `current/` has 47 files: the 45 files of retained
  `tiers/talma_k7/` with updated records, policies, gates, new seed, and changed
  compiler source, plus `current/test/k8_compiler_probe.talma` and
  `current/test/dir_walk_extended.py`. Changed compiler source allowlist:
  `current/lib/cmp/base.talma` sha256
  `5599a4d0bde97f0157f7ff36d24e835d59726f0ed282d10320f2de54f39fcda4`,
  `current/lib/cmp/loader.talma` sha256
  `2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381`,
  and `current/lib/cmp/prelude.talma` sha256
  `ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160`;
  `current/src/compiler.talma` keeps sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`.
  Fixed-point chain `P -> clif_A -> A -> clif_B -> B -> clif_C` gives
  `clif_B == clif_C` (`cmp` exit 0) and `A`/`B` self-emit equals
  `current/frozen.clif` byte-for-byte (1278610 bytes, sha256
  `fb24d0a4da7a8a83f25b14f9c065e76aae29bf3bcf4091a0a7910c55c3c2279c`).
- Frozen closures `arcs/prereqs/ARC-CLOSURE.md` §7 (51 rows) and
  `arcs/compiler/ARC-CLOSURE.md` §7 (25 rows) stay unchanged;
  `docs/FINDINGS.md` stays at `rows=79` and `closure=3` with open row `F079`
  (`closure:3`), seven resolved `talma_k6` rows, and carried dispositions
  unchanged; `F049` and `F070` stay closed and unchanged. Frozen records
  `arcs/closure/ARC-PROPOSAL.md`,
  `arcs/closure/ARC-AMENDMENT.md`, `benchmarks/workloads/RESULTS.md`,
  `benchmarks/workloads/dir_walk/dir_walk.talma`, and
  `benchmarks/compiler/RESULTS.md` stay unchanged with their recorded sha256
  values.

## Rotation, copy identity, pins, and file list

`(measured)` `tiers/talma_k7/` is a byte-identical copy of baseline `current/`
(45 files, modes preserved): `cmp -s` exits 0 for all 45 files and every sha256
matches its pinned row (copy identity 45/45). All 27 `tiers/talma_h1/` files
match pinned h1 (27/27), 28 `tiers/talma_h2/` files match pinned h2 (28/28),
29 `tiers/talma_h3/` files match pinned h3 (29/29), 30 `tiers/talma_k1/` files
match pinned k1 (30/30), 35 `tiers/talma_k2/` files match pinned k2 (35/35), 39
`tiers/talma_k3/` files match pinned k3 (39/39), 40 `tiers/talma_k4/` files
match pinned k4 (40/40), 42 `tiers/talma_k5/` files match pinned k5 (42/42), 44
`tiers/talma_k6/` files match pinned k6 (44/44), and 45 `tiers/talma_k7/`
files match pinned k7 (45/45). The current file list is 47 files: the 45 copied
files plus `current/test/k8_compiler_probe.talma` and
`current/test/dir_walk_extended.py`. Historical tokens 56 previous retained
tiers, 57 previous retained tiers, 58 previous retained tiers, 59 previous
retained tiers, and 60 previous retained tiers stay in retained records, and
the current map holds 62 previous retained tiers. Retained records also include
the 61 previous retained tiers token. Falsifier: any extra or missing file, any
pinned hash change, or any seed byte change.

Pinned `tiers/talma_k7/` hashes:

```text
5a8cb249e0e374b46188e9bd676dccf1d3ae0861bfa08cfb80a9910ced7ecc18  tiers/talma_k7/BOTTLENECK_RESULTS.md
7d1be04c2905ea08f453aba6c8611759869771e1a80c903770a8bf4f6e28ee1f  tiers/talma_k7/COMPILER_BENCHMARK.md
1793e1ce9a77d3605daf78bc0a075ca418b441602873965d110f7b1046acc1a8  tiers/talma_k7/FREEZE_READINESS.md
19e14e020fd8585b5e721530803b34f8dc632ec6c8b2d9689162cb7b2203daa8  tiers/talma_k7/PROPOSAL.md
3d5f4f1ba4d774c6fc134c3ade4abd8897e3ee6e2f495162839311460dc753c2  tiers/talma_k7/check-docs.sh
e656b953ff09b5b09d37274db686e226d5f3b20f7e986986924536ccec96da14  tiers/talma_k7/check-step.sh
4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8  tiers/talma_k7/frozen.clif
939ecc67a61d1e698836a9b9e5627572ac76d40962a971c6f5aa2dd27207e12c  tiers/talma_k7/lib/cmp/base.talma
6b3b2b4ef126b2ad2cbc16fbe32cdabdae0f101adc254931b9bcb6dd4b41a5b6  tiers/talma_k7/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k7/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k7/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k7/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k7/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k7/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k7/lib/cmp/lexer.talma
eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71  tiers/talma_k7/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k7/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k7/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k7/lib/cmp/parser.talma
756f1bc2e19041878bf24954e7a6ccf1d477f2cc2ca58706b2384e9a0195cbf0  tiers/talma_k7/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k7/lib/cmp/rc.talma
0fc739ba14c91bb087d7a041875b512ef57aab7b071d5d30ca4bc1ffb179a538  tiers/talma_k7/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k7/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_k7/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k7/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k7/src/compiler.talma
285cdbf1797f4e4ae4b609403a7e8013816e71156077272171b2866d3071484d  tiers/talma_k7/test/bottleneck_policy.py
e76c29087ebef81151c7326a681aff07fa45a450db004359be1a6d3676c3c6da  tiers/talma_k7/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k7/test/ci_policy.py
58a9c2a8387fc8345a18f8324e0d4c33ea8c5f9c0a9376fee92e1a222c397d0c  tiers/talma_k7/test/closure_policy.py
86520529b0486c7d3073ca366e7970f8df37a7a881da30ea459afbd9894ab338  tiers/talma_k7/test/compiler_benchmark_policy.py
97f1b55119ffb9c2b36abf151e65918deae57c2039c67a86a0982eb7b876fc39  tiers/talma_k7/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k7/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k7/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k7/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k7/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k7/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k7/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k7/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k7/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k7/test/f078_stat_binding_drop.talma
5780b28445aa48d5710cf2d8ea42bcc84893f96da752f29722bceff8a7ed308d  tiers/talma_k7/test/findings_policy.py
b0455bd49f846bceaf107ab56e52e97900103752b86a2ec14f0870bfaed3498f  tiers/talma_k7/test/milestone_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k7/test/owned_diag_helper_param.talma
3340680a0848fc178cf36542ce62b77b034f5a77c03dcbe5fd6e436130ee7b45  tiers/talma_k7/test/workload_benchmark_policy.py
```

## Compiler benchmark and before/after evidence

`(measured)` Command
`bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k7/frozen.clif --out current/COMPILER_BENCHMARK.md`
on the same host/session with N=9, one warm-up, 4 GB vmem and 60 s compile
caps, quiet host check, and 0.001856 s empty-process floor records
parent-versus-child delta: self-compile median wall time 0.765946 vs 0.716012 s
(-6.52%), peak RSS 156992 vs 109680 KiB (-30.14%), malloc 3856972 vs 2308582
(-40.15%), free 55 vs 55 (0.00%), live 3856917 vs 2308527 (-40.15%),
requested bytes 120198960 vs 83115760 (-30.85%); six scaling medians within
-49.50% to +0.39%. No matched metric increases above the pre-stated 10% margin.
Maximum relative increase is +0.39% on single M=1000. Self-compile CLIF equals
the child seed byte-for-byte; each scaling fixture emits byte-identical CLIF
across two compiles. The separate parent full-statistics run
`/tmp/k8_parent_selfcompile.py` (sha256
`f497c18b647578abe560d8728ea16a4d21603ea8707b315fdc31af88bd886dc3`) recorded
parent minimum 0.765831 s, median 0.766223 s, maximum 0.818675 s, population
variance 4.575e-04 s^2, peak RSS 157312 KiB, and interposer
3856972/55/3856917/120198960. Within the same-session record, child min 0.715829
s, median 0.716012 s, max 0.716514 s, variance 5.991e-08 s^2, RSS 109680 KiB,
interposer 2308582/55/2308527/83115760. Falsifier: any matched relative
increase above 10% or any output-equality mismatch.

## Target outcomes and tradeoff

Outcomes recorded in `docs/PERFORMANCE_PROGRESS.md`: `T-C1` not met (child
median 0.716012 s against goal at or below 0.550 s; remaining gap 0.166012 s,
owner later compiler allocation/emit tier, trigger measured phase profile);
`T-C2` met (109680 KiB against at or below 140000 KiB); `T-C5` met (83115760
bytes against at or below 100000000 bytes). `T-C3` live 2308527 and `T-C4`
free 55 are not met; the explicit tradeoff is that closed `F049` and `F070`
retain process-lifetime buffer design (owner later compiler-buffer release tier
or broader compiler ownership/RC tier; trigger named tool compile-memory bound
or measured peak-RSS/live-bytes increase; closure criterion recorded in the
progress record). No timing threshold is asserted, no CI job gains a timing
assertion, and no phase-2 tool claim is made.

## Probe, helper, and policy evidence

`(measured)` `current/test/k8_compiler_probe.talma` has expected stdout
`K8 PROBE\n` (9 bytes) and exit 0; parent and child CLIF are equal (11772 bytes,
sha256 `4f1268fc5931f4e77197a81bcc3d0704a143ca6cce800d21ca320b9cb42fac28`);
interposer compile malloc count is 31434 parent vs 17881 child (child <
parent); Valgrind on the compiled probe reports `ERROR SUMMARY: 0 errors` and
no definite leak. Compiler-binary Valgrind host skip names identical parent and
child 51 errors from 12 contexts in pre-existing field reads plus
process-lifetime buffers. `current/test/dir_walk_extended.py` implements the
pre-stated extended `dir_walk` protocol (N=21, 16384 files, peer builds, caps,
floor, output `16384 40 802777`, `--check` mode) and is statically
syntax-checked without a timing run in CI. `bash benchmarks/workloads/run.sh
--check` exits 0 with five workloads at three sizes byte-equal. Policy and gate
evidence: `docs_policy.py` live-doc scan includes
`docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, and
`docs/PERFORMANCE_PROGRESS.md`; `milestone_policy.py` checks the progress
record, target outcomes, post-change baseline, tradeoff, and frozen records;
`compiler_benchmark_policy.py` checks parent/child seeds, changed source
allowlist, record rows, delta rows, and the 10% margin; root hygiene reports
`tiers=62 arcs=5`.

## Policies, fire-on-fault arms, local gate timing, and CI projection

Gate arms `K8a`, `K8b`, `K8c`, and `K8d` land in `current/check-step.sh` with
inherited assertions kept and expected-count/header adaptations recorded:
current file count 45 -> 47 in K1a/K2a/K3a/K4a/K5a/K6a/K7a/K8a, root-hygiene
tier count 61 -> 62 in K2f/K3f/K4d/K5c/K6d/K7d/K8d, current-tier symlink and
variables retargeted to `talma_k8`, parent seed retargeted to
`tiers/talma_k7/frozen.clif`, and 45 retained k7 pins added. K8a has 5
fire-on-fault arms (extra current file, missing current file, changed seed
byte, unexpected changed compiler source, retained k7 pin drift). K8b has a
before-failing baseline tree and 9 fire-on-fault arms (parent seed file, parent
hash in record, record row, delta row, source hash in record, changed source
file, frozen baseline, timing threshold injection, parent-equals-child). K8c
has probe parent/child CLIF equality, probe output, interposer allocation
reduction child < parent, before-failing parent-as-child assertion, Valgrind
clean compiled probe, and two fault-compiler arms that compile and link the
fault compiler before judging: reverted old buffer/list helpers fail the
allocation regression assertion, and a corrupted helper length update fails the
CLIF/output/compile correctness assertion. K8d has findings/docs/root/milestone
positive and 8 fire-on-fault arms (wrong `F079` status, mutated progress value,
mutated target outcome, mutated after-baseline value, forbidden role token in
a new doc, stale token in a docs-policy doc, mutated root layout token,
mutated frozen record pin); its docs-policy live-doc arm requires
`DOCS POLICY FAIL`. No timing run occurs in CI and no timing threshold is
asserted. `(measured)` Local gate timing: `/usr/bin/time -p bash
current/check-step.sh` exits 0 with final line `all checks passed (.clif size:
1278610 bytes)` and reports `real 292.26` s on the final run (an earlier
passing run reported `real 329.46` s); `bash current/check-docs.sh` reports
`real 0.31` s. The retained `talma_k7` local gate baseline is `real 305.50` s,
so the final k8 local addition is -13.24 s and the larger observed addition is
+23.96 s, both below the 30 s local addition target. `(derived)` Projection
from the k7 full-path CI baseline (`check` 526 s, `platform-arm64` 112 s) using
the larger observed addition: `check` 526 + 23.96 = 549.96 s, below the
13-minute (780 s) projected target and the 16-minute (960 s) 80% ceiling;
`platform-arm64` stays at 112 s plus under one second of static docs work,
below the 2-minute (120 s) projected target and the 12-minute (720 s) 80%
ceiling; the docs-only ledger fast path stays at static check duration. No CI
job runs N=9 timing or adds a timing assertion. Falsifier: any inherited
assertion dropped, any fault arm passing, or local gate addition above 30 s.

# talma_k7 freeze-readiness: pre-application performance milestone proposal and baseline record

Built from retained `tiers/talma_k6/frozen.clif`; inherited s1-s4, m1-m8,
c1-c7, o1-o6, r1-r10, x1, l1, x2-x7, d1, h1-k6 gates, model corpus, old-root
hashes, frozen records, `D1_HASHES rows=35`, pins, and fixed points stay green
on the x86_64 host. This is the as-built record for `current/PROPOSAL.md` and
`current/FREEZE_READINESS.md`. The tier rotates `talma_k6` to retained
`tiers/talma_k6/` (44 files, copy identity 44/44; 61 previous retained tiers in
the current map), changes no compiler source, seed, or workload timing
behavior (compiler source and seed copy identity 20/20 against
`tiers/talma_k6/`, seed delta 0; current tree 45 files), adds
`docs/PERFORMANCE_MILESTONE.md` and `docs/PERFORMANCE_BASELINE.md`, adds
`current/test/milestone_policy.py`, and adds gate arms `K7a`, `K7b`, `K7c`,
and `K7d`. Retained `talma_k1` through `talma_k6` gates and inherited `K1a`-`K1f`,
`K2a`-`K2f`, `K3a`-`K3f`, `K4a`-`K4d`, `K5a`-`K5c`, and `K6a`-`K6d` arms
remain green; `STATE.md` is not edited and no gate assertion reads its
contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline and current facts

- Baseline commit `0facd40edd2bea296cf62bb54cfbc51fac0d3d3b` on `main`, clean
  tree; `tiers/talma_k6/` did not exist; `tiers/` had 60 retained tiers;
  `current/` held `talma_k6` with 44 files; `current/frozen.clif` was 1277522
  bytes with sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`; `arcs/`
  had `closure`, `compiler`, `prereqs`, `strings`, and `surface`. CI runs from
  `gh run view`: merge run `51219988032` for `19ebecc` was green with `check`
  558 s (9m18s) and `platform-arm64` 112 s (1m52s); ledger run `51219999776`
  for `0facd40` took the docs-only fast path (5 s and 9 s). CI timeouts are 20
  minutes for `check` with a 16-minute 80% ceiling and 15 minutes for
  `platform-arm64` with a 12-minute 80% ceiling.
- Retained `tiers/talma_k6/` has 44 files: `tiers/talma_k6/frozen.clif` is
  1277522 bytes, sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`; its
  file list is the baseline `current/` tree with copy identity 44/44. Retained
  `tiers/talma_k5/frozen.clif` is 1277522 bytes, sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`; retained
  `tiers/talma_k4/frozen.clif` is 1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; retained
  `tiers/talma_k3/frozen.clif` is 1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; retained
  `tiers/talma_k2/frozen.clif` is 1266105 bytes, sha256
  `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`; retained
  `tiers/talma_k1/frozen.clif` is 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`.
  `tiers/talma_h1/` has 27 files, `tiers/talma_h2/` has 28 files,
  `tiers/talma_h3/` has 29 files, `tiers/talma_k1/` has 30 files,
  `tiers/talma_k2/` has 35 files, `tiers/talma_k3/` has 39 files,
  `tiers/talma_k4/` has 40 files, `tiers/talma_k5/` has 42 files, and
  `tiers/talma_k6/` has 44 files.
- Current tier `talma_k7` at `current/` has 45 files: the 44 files of retained
  `tiers/talma_k6/` with updated tier records, policies, and gates, plus
  `current/test/milestone_policy.py`. All nineteen compiler source files and
  `current/frozen.clif` stay byte-identical to `tiers/talma_k6/` (copy identity
  20/20, seed delta 0); the source root `current/src/compiler.talma` keeps
  sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` and
  `current/lib/cmp/borrow.talma` keeps sha256
  `6b3b2b4ef126b2ad2cbc16fbe32cdabdae0f101adc254931b9bcb6dd4b41a5b6`. The
  build chain `clif_B == clif_C` (`cmp` exit 0) and child self-emit equals
  `current/frozen.clif` byte-for-byte.
- Frozen closures `arcs/prereqs/ARC-CLOSURE.md` §7 (51 rows) and
  `arcs/compiler/ARC-CLOSURE.md` §7 (25 rows) stay unchanged;
  `docs/FINDINGS.md` stays unchanged at `rows=79` and `closure=3` with open
  row `F079` (`closure:3`), seven resolved `talma_k6` rows, and carried
  dispositions unchanged; `arcs/closure/ARC-PROPOSAL.md`,
  `arcs/closure/ARC-AMENDMENT.md`, `benchmarks/workloads/RESULTS.md`,
  `benchmarks/workloads/dir_walk/dir_walk.talma`, and
  `benchmarks/compiler/RESULTS.md` stay unchanged with sha256
  `3f98a657601d7d3051f2a004507555c41cad8b7ccea368b7d52e1c72612cff35`,
  `8da9be3b5810c97dd612a0ec8127f767b4030b5c029828f8f3ebfd05f00879a8`,
  `10240e074d43dfe69503d957e55c0a28915c2c01b3cf6e1eaa6b3261e3256d7e`,
  `03d33bc1016518a0a165aa919c365e6b9808f50064741dd5e16fbbc0c68d2af7`,
  and `4053e87d97bef6d9d24f1ada7e83c451981a4293b6ef0bdf82e3a482b67c793b`.

## Rotation, copy identity, pins, and file list

`(measured)` `tiers/talma_k6/` is a byte-identical copy of baseline `current/`
(44 files, modes preserved): `cmp -s` exits 0 for all 44 files and every sha256
matches its pinned row (copy identity 44/44). All 27 `tiers/talma_h1/` files
match pinned h1 (27/27), all 28 `tiers/talma_h2/` files match pinned h2
(28/28), all 29 `tiers/talma_h3/` files match pinned h3 (29/29), all 30
`tiers/talma_k1/` files match pinned k1 (30/30), all 35 `tiers/talma_k2/`
files match pinned k2 (35/35), all 39 `tiers/talma_k3/` files match pinned k3
(39/39), all 40 `tiers/talma_k4/` files match pinned k4 (40/40), all 42
`tiers/talma_k5/` files match pinned k5 (42/42), and all 44 `tiers/talma_k6/`
files match pinned k6 (44/44). The current file list is 45 files: the 44 copied
files plus `current/test/milestone_policy.py`. The historical 56 previous retained tiers, 57
previous retained tiers, 58 previous retained tiers, 59 previous retained
tiers, and 60 previous retained tiers tokens stay in their retained records, and the
current map holds 61 previous retained tiers. Falsifier: any extra or missing
file, any pinned hash change, or any seed byte change.

Pinned `tiers/talma_k6/` hashes:

```text
5a8cb249e0e374b46188e9bd676dccf1d3ae0861bfa08cfb80a9910ced7ecc18  tiers/talma_k6/BOTTLENECK_RESULTS.md
7d1be04c2905ea08f453aba6c8611759869771e1a80c903770a8bf4f6e28ee1f  tiers/talma_k6/COMPILER_BENCHMARK.md
486cfec6c30cbbe58381f86afa8d0acf5a64cf8a6b277858888424f16408b5ad  tiers/talma_k6/FREEZE_READINESS.md
3c7236be6bc865b08f27bf7a726be32f1918315a99157a36fe84b67b2ef18dc9  tiers/talma_k6/PROPOSAL.md
4b32423a3e6356f7655e807c12348919fafd169e66c53316d3ffba4678a88d28  tiers/talma_k6/check-docs.sh
b544faafcffba72ca6badbe81b9257827c2c83bc328d6885c62f2221dfbb0da6  tiers/talma_k6/check-step.sh
4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8  tiers/talma_k6/frozen.clif
939ecc67a61d1e698836a9b9e5627572ac76d40962a971c6f5aa2dd27207e12c  tiers/talma_k6/lib/cmp/base.talma
6b3b2b4ef126b2ad2cbc16fbe32cdabdae0f101adc254931b9bcb6dd4b41a5b6  tiers/talma_k6/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k6/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k6/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k6/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k6/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k6/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k6/lib/cmp/lexer.talma
eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71  tiers/talma_k6/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k6/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k6/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k6/lib/cmp/parser.talma
756f1bc2e19041878bf24954e7a6ccf1d477f2cc2ca58706b2384e9a0195cbf0  tiers/talma_k6/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k6/lib/cmp/rc.talma
0fc739ba14c91bb087d7a041875b512ef57aab7b071d5d30ca4bc1ffb179a538  tiers/talma_k6/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k6/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_k6/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k6/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k6/src/compiler.talma
285cdbf1797f4e4ae4b609403a7e8013816e71156077272171b2866d3071484d  tiers/talma_k6/test/bottleneck_policy.py
e76c29087ebef81151c7326a681aff07fa45a450db004359be1a6d3676c3c6da  tiers/talma_k6/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k6/test/ci_policy.py
58a9c2a8387fc8345a18f8324e0d4c33ea8c5f9c0a9376fee92e1a222c397d0c  tiers/talma_k6/test/closure_policy.py
86520529b0486c7d3073ca366e7970f8df37a7a881da30ea459afbd9894ab338  tiers/talma_k6/test/compiler_benchmark_policy.py
a2802afe82fbe3e30cdef90dd27299c64ab41df548a99b5f6c04a6f44aea5bf3  tiers/talma_k6/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k6/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k6/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k6/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k6/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k6/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k6/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k6/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k6/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k6/test/f078_stat_binding_drop.talma
5780b28445aa48d5710cf2d8ea42bcc84893f96da752f29722bceff8a7ed308d  tiers/talma_k6/test/findings_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k6/test/owned_diag_helper_param.talma
3340680a0848fc178cf36542ce62b77b034f5a77c03dcbe5fd6e436130ee7b45  tiers/talma_k6/test/workload_benchmark_policy.py
```

## No compiler source or seed change

`(measured)` The nineteen current compiler sources and `current/frozen.clif`
copy identity against `tiers/talma_k6/` is 20/20 with seed delta 0; the
current file list is 45 files. The fixed-point chain and child self-emit match
`current/frozen.clif`. `(derived)` Because source and seed are byte-identical
to retained `tiers/talma_k6/`, the parent-versus-child compiler benchmark
delta is 0 (derived), no compiler benchmark rerun is needed, and
`current/COMPILER_BENCHMARK.md` stays unchanged; falsifier: any source or seed
byte difference, any emitted CLIF sha difference, or any measured
matched-metric delta above 0. The compiler benchmark margin remains 10% and
`benchmarks/compiler/RESULTS.md` remains unchanged. Command
`bash benchmarks/compiler/run.sh --check` exits 0 with self-compile CLIF equal
to the seed and two fixture compiles byte-identical.

## Milestone proposal, targets, protocol, and baseline

`(measured)` `docs/PERFORMANCE_MILESTONE.md` states status and authority,
scope, the pre-application decision gate, non-claims, the measurement protocol,
13 recorded goals, instrument limits, falsifiers, and the CI non-assertion.
Targets T-W1 through T-W5 cover the five workloads at 256000000 bytes, 16384
files, 1600000 records, 8000000 groups, and 3200000 elements; T-C1 through T-C5
cover self-compile median wall time, peak RSS, live count, free count, and
requested bytes; T-D1 through T-D3 cover extended `dir_walk` N=21 at 16384
files. Each target names its baseline value, comparison, conditions, and
falsifier. No timing threshold is asserted, no CI timing assertion is added, no
phase-2 tool claim is made, and no performance improvement claim is made in
this increment.

`(measured)` `docs/PERFORMANCE_BASELINE.md` records the current-condition
baseline measured under that protocol: workload largest-size Talma medians
`literal_search` 0.465266 s, `dir_walk` 0.031886 s, `json_filter` 0.264774 s,
`expr_interp` 0.214826 s, and `sort_map` 0.415175 s with output equality `cmp`
exit 0 before timing and separate peak-RSS passes; self-compile median 0.765880
s, peak RSS 158624 KiB, interposer malloc/free/live/requested bytes
3849383/55/3849328/119980344, and self-compile CLIF equal to the seed; extended
`dir_walk` N=21 at 16384 files Talma median 0.020448 s against C-O2 0.010797 s
and Rust 0.012367 s (1.89x and 1.65x), output `16384 40 802777` with `cmp` exit
0, floor separation 26.37x. Exact commands, host conditions, caps, warm-up, N,
variance, floor, and instrument limits are in that record. Frozen
`benchmarks/workloads/RESULTS.md` and `benchmarks/compiler/RESULTS.md` stay
unchanged. `F079` stays open, the seven `talma_k6` rows stay resolved, and
`docs/FINDINGS.md` stays unchanged at `rows=79` and `closure=3`.

## Policies, gate arms, and gate timing

`(derived)` `current/test/milestone_policy.py` is a static checker wired into
`current/check-docs.sh`. It checks milestone and baseline sections and tokens,
all target rows, all five workloads, compiler metrics, extended `dir_walk`,
frozen record hashes, current record tokens, 44 retained k6 pin rows, open
`F079`, seven resolved k6 rows with unchanged carried dispositions, `rows=79`,
`closure=3`, no numeric timing threshold, no CI timing assertion, and no
performance improvement claim. Gate arms `K7a` through `K7d` cover rotation and
pins, policy positive, before-failing baseline reproducer and mutation faults,
bounded static baseline checks with no N=9 timing run in CI, and
findings/docs/root/milestone positive with fault arms. All inherited gate
blocks and assertions stay; expected current file counts change from 44 to 45
in K1a, K2a, K3a, K4a, K5a, K6a, and K7a, and root-hygiene tier counts change
from 60 to 61 in K2f, K3f, K4d, K5c, K6d, and K7d. Local `check-step.sh` took `real 305.50` s on the
final run (earlier full run 301.86 s) with exit 0 and final line `all checks
passed (.clif size: 1277522 bytes)`; against the latest k6 local baseline
292.47 s the final local addition is 13.03 s (within the 30 s local addition
target; the earlier k6 run was 322.29 s).
Local `check-docs.sh` took `real 0.29` s with exit 0 and prints `MILESTONE
POLICY OK`. Projected CI durations from the k6 full-path merge baseline
(`check` 558 s, `platform-arm64` 112 s) are `check` 571 s (9m31s), below the
13-minute 780 s projected target and the 16-minute 960 s 80% ceiling, and
`platform-arm64` 112 s (1m52s), below the 2-minute 120 s projected target and
the 12-minute 720 s 80% ceiling; the docs-only ledger fast path stays at its
static check duration with no timing run. `bash benchmarks/compiler/run.sh
--check` exits 0 with self-compile CLIF equal to the seed and two fixture
compiles byte-identical. The post-merge ledger commit CI check is merge
readiness and is not claimed before merge; no timing threshold is asserted and
no performance improvement claim is made.

# talma_k6 freeze-readiness: bottleneck measurement and closure record

Built from retained `tiers/talma_k5/frozen.clif`; inherited s1-s4, m1-m8,
c1-c7, o1-o6, r1-r10, x1, l1, x2-x7, d1, h1-k5 gates, model corpus, old-root
hashes, frozen records, `D1_HASHES rows=35`, pins, and fixed points stay green
on the x86_64 host. This is the as-built record for `current/PROPOSAL.md` and
`current/FREEZE_READINESS.md`. The tier rotates `talma_k5` to retained
`tiers/talma_k5/` (42 files, copy identity 42/42; 60 previous retained tiers in
the current map), changes no compiler source, seed, or workload timing
behavior (compiler source and seed copy identity 20/20 against
`tiers/talma_k5/`, seed delta 0; current tree 44 files), writes
`current/BOTTLENECK_RESULTS.md` and `arcs/closure/ARC-CLOSURE.md`, resolves or
re-justifies `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074`, adds
open tracking row `F079` (`closure:3`) for the measured 40-byte leak on
`reuse_buffer_nofire`, and adds gate arms `K6a`, `K6b`, `K6c`, and `K6d` plus
`current/test/bottleneck_policy.py`. Retained `talma_k1`, `talma_k2`,
`talma_k3`, `talma_k4`, and `talma_k5` gates and inherited `K1a`-`K1f`,
`K2a`-`K2f`, `K3a`-`K3f`, `K4a`-`K4d`, and `K5a`-`K5c` arms remain green;
`STATE.md` is not edited and no gate assertion reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

## Baseline and current facts

- Baseline commit `7fa8ada3a9f6cacf7ab22852ad566e7934f348e3` on `main`, clean
  tree; `tiers/talma_k5/` did not exist; `tiers/` had 59 retained tiers;
  `current/` held `talma_k5` with 42 files; `current/frozen.clif` was 1277522
  bytes with sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`; `arcs/`
  had `closure`, `compiler`, `prereqs`, `strings`, and `surface`. CI runs from
  `gh run view`: k5 merge run `51197663069` for `32df7a7` was green with
  `check` 2026-12-22T23:27:35Z to 23:37:37Z = 602 s (10m02s) and
  `platform-arm64` 23:27:34Z to 23:29:25Z = 111 s (1m51s); ledger run
  `51197675427` for `733378e` took the docs-only fast path (7 s and 7 s);
  baseline head run `51206474042` for `7fa8ada` took the docs-only fast path
  (8 s and 7 s); parent k4 merge run `51183798596` for `33a7f74` was green
  with `check` 520 s (8m40s) and `platform-arm64` 106 s (1m46s). CI timeouts
  are 20 minutes for `check` with a 16-minute 80% ceiling and 15 minutes for
  `platform-arm64` with a 12-minute 80% ceiling.
- Retained `tiers/talma_k5/` has 42 files: `tiers/talma_k5/frozen.clif` is
  1277522 bytes, sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`; its
  file list is the baseline `current/` tree with copy identity 42/42. Retained
  `tiers/talma_k4/frozen.clif` is 1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; retained
  `tiers/talma_k3/frozen.clif` is 1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; retained
  `tiers/talma_k2/frozen.clif` is 1266105 bytes, sha256
  `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`; retained
  `tiers/talma_k1/frozen.clif` is 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`.
  `tiers/talma_h1/` has 27 files, `tiers/talma_h2/` has 28 files,
  `tiers/talma_h3/` has 29 files, `tiers/talma_k1/` has 30 files,
  `tiers/talma_k2/` has 35 files, `tiers/talma_k3/` has 39 files,
  `tiers/talma_k4/` has 40 files, and `tiers/talma_k5/` has 42 files.
- Current tier `talma_k6` at `current/` has 44 files: the 42 files of retained
  `tiers/talma_k5/` with updated tier records, policies, and gates, plus
  `current/BOTTLENECK_RESULTS.md` and `current/test/bottleneck_policy.py`. All
  nineteen compiler source files and `current/frozen.clif` stay byte-identical
  to `tiers/talma_k5/` (copy identity 20/20, seed delta 0); the source root
  `current/src/compiler.talma` keeps sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b` and
  `current/lib/cmp/borrow.talma` keeps sha256
  `6b3b2b4ef126b2ad2cbc16fbe32cdabdae0f101adc254931b9bcb6dd4b41a5b6`. The
  build chain `clif_B == clif_C` (`cmp` exit 0) and child self-emit equals
  `current/frozen.clif` byte-for-byte.
- Frozen closures `arcs/prereqs/ARC-CLOSURE.md` §7 (51 rows) and
  `arcs/compiler/ARC-CLOSURE.md` §7 (25 rows) stay unchanged;
  `docs/FINDINGS.md` has `rows=79` and `closure=3` with open row `F079`; `arcs/closure/ARC-PROPOSAL.md`,
  `arcs/closure/ARC-AMENDMENT.md`, `benchmarks/workloads/RESULTS.md`,
  `benchmarks/workloads/dir_walk/dir_walk.talma`, and
  `benchmarks/compiler/RESULTS.md` stay unchanged.

## Rotation, copy identity, pins, and file list

`(measured)` `tiers/talma_k5/` is a byte-identical copy of baseline `current/`
(42 files, modes preserved): `cmp -s` exits 0 for all 42 files and every sha256
matches its pinned row (copy identity 42/42). All 27 `tiers/talma_h1/` files
match pinned h1 (27/27), all 28 `tiers/talma_h2/` files match pinned h2
(28/28), all 29 `tiers/talma_h3/` files match pinned h3 (29/29), all 30
`tiers/talma_k1/` files match pinned k1 (30/30), all 35 `tiers/talma_k2/`
files match pinned k2 (35/35), all 39 `tiers/talma_k3/` files match pinned k3
(39/39), all 40 `tiers/talma_k4/` files match pinned k4 (40/40), and all 42
`tiers/talma_k5/` files match pinned k5 (42/42). The current file list is 44
files: the 42 copied files plus `current/BOTTLENECK_RESULTS.md` and
`current/test/bottleneck_policy.py`. The historical 56 previous retained tiers
count stays in retained records, retained `tiers/talma_k3/` keeps the 57
previous retained tiers count, retained `tiers/talma_k4/` records the 58
previous retained tiers count at its freeze, retained `tiers/talma_k5/`
records the 59 previous retained tiers count at its freeze, and the current
map holds 60 previous retained tiers. Falsifier: any extra or missing file,
any pinned hash change, or any seed byte change.

Pinned `tiers/talma_k5/` hashes:

```text
7d1be04c2905ea08f453aba6c8611759869771e1a80c903770a8bf4f6e28ee1f  tiers/talma_k5/COMPILER_BENCHMARK.md
b9389c1544f8bd682583e390d139373c7af6fba77d8cac1b727049bf2609e798  tiers/talma_k5/FREEZE_READINESS.md
58a147402137e294572963447617a4ce63aede5f885eb5297911d96f4c73552d  tiers/talma_k5/PROPOSAL.md
c6d120c6bc5ff07a077692b58df172f52e78ebffec6a93a88f88666d1323fb6a  tiers/talma_k5/check-docs.sh
28e63859048b84f85c249d182125c7c6be8cb7ee4b7e34b7af8da9f49775cb2f  tiers/talma_k5/check-step.sh
4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8  tiers/talma_k5/frozen.clif
939ecc67a61d1e698836a9b9e5627572ac76d40962a971c6f5aa2dd27207e12c  tiers/talma_k5/lib/cmp/base.talma
6b3b2b4ef126b2ad2cbc16fbe32cdabdae0f101adc254931b9bcb6dd4b41a5b6  tiers/talma_k5/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k5/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k5/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k5/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k5/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k5/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k5/lib/cmp/lexer.talma
eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71  tiers/talma_k5/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k5/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k5/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k5/lib/cmp/parser.talma
756f1bc2e19041878bf24954e7a6ccf1d477f2cc2ca58706b2384e9a0195cbf0  tiers/talma_k5/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k5/lib/cmp/rc.talma
0fc739ba14c91bb087d7a041875b512ef57aab7b071d5d30ca4bc1ffb179a538  tiers/talma_k5/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k5/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_k5/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k5/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k5/src/compiler.talma
e76c29087ebef81151c7326a681aff07fa45a450db004359be1a6d3676c3c6da  tiers/talma_k5/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k5/test/ci_policy.py
36696f94dbd22a869120cfa09e1d84cd5d81fce0ce9a24ac3663612c1ae316e1  tiers/talma_k5/test/closure_policy.py
86520529b0486c7d3073ca366e7970f8df37a7a881da30ea459afbd9894ab338  tiers/talma_k5/test/compiler_benchmark_policy.py
cba930121a8cc4fa95bcff327ee44eacccde329e00376c4285989c937c826fc1  tiers/talma_k5/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k5/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k5/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k5/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k5/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k5/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k5/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k5/test/f077_tuple_no_malloc.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k5/test/f078_nested_let_control.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k5/test/f078_stat_binding_drop.talma
ac2d1611f43d392ecb561ea774eb5eb35624993fb1846d8aba53284815e91e01  tiers/talma_k5/test/findings_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k5/test/owned_diag_helper_param.talma
3340680a0848fc178cf36542ce62b77b034f5a77c03dcbe5fd6e436130ee7b45  tiers/talma_k5/test/workload_benchmark_policy.py
```

## No compiler source or seed change

`(measured)` The nineteen current compiler sources and `current/frozen.clif`
copy identity against `tiers/talma_k5/` is 20/20 with seed delta 0; the
current file list is 44 files. The fixed-point chain and child self-emit match
`current/frozen.clif`. `(derived)` Because source and seed are byte-identical
to retained `tiers/talma_k5/`, the parent-versus-child compiler benchmark
delta is 0 (derived), no compiler benchmark rerun is needed, and
`current/COMPILER_BENCHMARK.md` stays unchanged; falsifier: any source or seed
byte difference, any emitted CLIF sha difference, or any measured
matched-metric delta above 0. The compiler benchmark margin remains 10% and
`benchmarks/compiler/RESULTS.md` remains unchanged. Command
`bash benchmarks/compiler/run.sh --check` exits 0 with self-compile CLIF equal
to the seed and two fixture compiles byte-identical.

## Bottleneck measurement and closure evidence

`(measured)` and `(derived)` The seven bottleneck rows are recorded in
`current/BOTTLENECK_RESULTS.md` with disposition class, command, instrument,
caps, variance, instrument limits, owner, trigger, reopen condition, falsifier,
and smallest counterexample check; `arcs/closure/ARC-CLOSURE.md` records the
full carried closure-arc inventory (`F004`, `F008`, `F011`, `F029`, `F035`,
`F072`, `F074`, the 22 inventory rows, `F077`, `F078`, and open `F079`). Key evidence:

- `F004`: committed `tiers/talma_r5/RESULTS.md` largest-size deltas show
  B-tree set faster than AVL beyond the 10% margin in four of six
  configurations (-16.26%, -23.74%, -15.87%, -15.34%), CHAMP map slower than
  AVL by +37.60% to +52.74%, and B-tree map spanning -8.45% to +4.63%; a
  current-seed `R5-CANON` functional cross-check is byte-equal across shapes
  and control, interposer `MFL 607 607 0` on `avl_set_bench`, and Valgrind
  clean on `avl_map_bench`; AVL retained with no pinned `std/map` or `std/set`
  replacement and no phase-2 tool claim.
- `F008` and `F029`: `current/test/f078_stat_binding_drop.talma` records
  `MFL 1 1 0` and requested bytes 48; `current/frozen.clif` CLIF allocates
  `iconst.i64 48` for `MkStat`; `dir_walk` at 1024 files outputs
  `1024 40 50200` with `MFL 1108 1108 0` and requested bytes 1437844, and at
  4096 files outputs `4096 40 200677` with `MFL 4180 4180 0` and requested
  bytes 1585300 (delta `48 * 3072 = 147456`); `platform/lib/targets/linux-glibc-x86_64/std/os.talma`
  and the aarch64 counterpart declare module-private `osPathScratch` and
  `osStatScratch` single-threaded scratch bytes; no thread-safety claim.
- `F011`: `tiers/talma_c3/test/arr_rebuild.talma` records `MFL 4 4 0` and
  `tiers/talma_r8/test/reuse/reuse_buffer_nofire.talma` records `MFL 3 2 1`
  with Valgrind `definitely lost: 40 bytes in 1 blocks` and no invalid access;
  both emit zero in-place `store.i64` in `arrRebuild`/`bufRebuild` and exit 0;
  the positive control `reuse_fires_clean.talma` emits two `store.i64` in
  `mapId` and exits 7; the GATE-A raw `ptr` field exclusion in
  `current/lib/cmp/reuse.talma:66-106` is the recorded non-fire mechanism; no
  reuse claim. The measured 40-byte leak is a defect tracked by open finding
  `F079` (`closure:3`) with before-failing `MFL 3 2 1` and Valgrind
  `definitely lost: 40 bytes in 1 blocks`; its after-passing requirement is
  `MALLOC == FREE`, `LIVE == 0`, Valgrind clean, `MFL 3 3 0`, and a
  fire-on-fault arm, and it is not accepted under resolved `F011`, `F027`, or
  `F065`.
- `F035`: `format_ops` and `format_ops_raw` at 200000, 2000000, and 20000000
  records produce byte-equal outputs and a constant 1701.0 instructions/record
  delta (deltas 340200766, 3402000934, 34020033744); retained
  `tiers/talma_s4/RESULTS.md` records a constant 1725.000 instructions/record
  under s4 conditions; `w8_format_pure` allocates `0 0 0 0`; no formatting trap
  or emission change.
- `F072`: CI durations are recorded above; `.github/workflows/ci.yml`
  timeouts stay 20 minutes and 15 minutes; `current/test/ci_policy.py` rejects
  timing tokens and timeout mutations; no timing pass/fail rule is added.
- `F074`: `arcs/compiler/ARC-PROPOSAL.md` §4.4 derives `O(M^2)` graph and
  `O(N)` lookup/rewrite bounds with `18^2 = 324` for 18 `cmp/*` modules in
  `tiers/talma_x7/test/module_manifest.tsv`; fixed total N=1000 definitions at
  K=10, 20, and 40 modules gives medians 0.096290 s, 0.094073 s, and 0.096337 s
  with step ratios 0.98x and 1.02x; committed module and single-file rows close.

Instrument limits: the interposer counts libc `malloc`/`free` only and cannot
attribute sites, see overreads, or observe non-libc storage; Valgrind cannot
see live RC internals and its slowdown bars timing claims; `perf stat` has no
phase attribution and wall time includes process start; `dir_walk` is
filesystem and page-cache sensitive; `reuse_buffer_nofire` records the open
`F079` 40-byte definite-lost leak as before-failing evidence, not a reuse
fire; no timing threshold is asserted and no phase-2 tool benchmark is claimed.

## Policies, fire-on-fault arms, local gate timing, and CI projection

`(measured)` Static policy outputs: `DOCS POLICY OK`, `COMPILER BENCHMARK
POLICY OK`, `WORKLOAD BENCHMARK POLICY OK`,
`FINDINGS POLICY OK: rows=79 sources=prereqs=51,compiler=25,closure=3`,
`CLOSURE POLICY OK`, `BOTTLENECK POLICY OK`, and
`ROOT HYGIENE OK: ... tiers=60 arcs=5 ...`. Checkers are
`current/test/findings_policy.py`, `current/test/closure_policy.py`,
`current/test/bottleneck_policy.py`, `current/test/docs_policy.py`,
`current/test/compiler_benchmark_policy.py`,
`current/test/workload_benchmark_policy.py`, and `tools/root_hygiene.py`.

- `K6a` rotation/copy identity: retained `tiers/talma_k5/` 42/42 copy identity
  and 42 pinned hashes; h1 27, h2 28, h3 29, k1 30, k2 35, k3 39, k4 40, k5 42
  pins; current exact 44-file list/count; current seed 1277522 bytes sha256
  `4e13561d...`; compiler sources plus seed copy identity current-vs-k5 20/20
  with seed delta 0; `clif_B == clif_C` and self-emit equality; fire-on-fault
  arms reject extra and missing current files, changed seed, unexpected
  changed compiler source, and retained k5 pin drift.
- `K6b` bottleneck/closure/findings policy positive and fault arms: missing
  `BOTTLENECK_RESULTS.md` or `ARC-CLOSURE.md` section or finding row, wrong
  finding status (including wrong `F079` status), changed carried disposition,
  removed instrument-limit or falsifier token, injected numeric timing
  threshold, mutated frozen records (`ARC-PROPOSAL.md`, `ARC-AMENDMENT.md`,
  benchmark RESULTS, `dir_walk`), and mutated `ARC-CLOSURE.md` evidence row are
  rejected (14 mutation faults); before-failing reproducer against the
  baseline tree fails (missing records, missing `F079` row, and baseline
  statuses), then passes after the change.
- `K6c` bounded functional measurement arms: `f078_stat_binding_drop.talma`
  compiles and runs exit 0 with `MFL 1 1 0` and emitted CLIF `Stat` allocation
  size 48; `dir_walk` at 1024 files outputs `1024 40 50200` with balanced
  `MFL 1108 1108 0`; `reuse_buffer_nofire.talma` and `arr_rebuild.talma`
  compile and run exit 0 with no fired reuse and no invalid access, with the
  `reuse_buffer_nofire` `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in
  1 blocks` recorded as before-failing evidence for open finding `F079`
  (checked as an `open` row) rather than an accepted exception. The two
  fire-on-fault arms are: substitute the parent leaking compiler on the
  `f078_stat_binding_drop.talma` fixture and require `K6C BALANCE FAIL` on
  `MFL 1 0 1`; and apply `k6c_check_no_fire` to the firing control
  `reuse_fires_clean.talma` (`mapId` store.i64=2, exit 7) and require
  `K6C NOFIRE FAIL`. No timing run in CI.
- `K6d` findings/docs/root/closure positive and fault arms: findings policy
  `rows=79 sources=prereqs=51,compiler=25,closure=3`; docs policy positive;
  root hygiene positive with `tiers=60 arcs=5`; fault arms reject wrong
  `F008`/`F029` status, wrong `F079` status, missing `F004` evidence token,
  missing `F079` evidence token, changed carried disposition, mutated k6 docs
  token, mutated root layout token, and mutated frozen record pin (9 faults).

`(measured)` Local gate timings on this host:
`/usr/bin/time -p bash current/check-step.sh` exits 0 with final line
`all checks passed (.clif size: 1277522 bytes)` and reports `real 292.47`
seconds (an earlier passing run reported `real 322.29` seconds); `bash
current/check-docs.sh` reports `real 0.25` seconds.
The retained `talma_k5` local gate baseline is 293.90 s and retained `talma_k4`
is 281.41 s, so the latest `talma_k6` local full-gate addition is -1.43 seconds
against retained `talma_k5` and 11.06 seconds against retained `talma_k4`; the
earlier passing run was 28.39 seconds against k5 and 40.88 seconds against k4,
and both measured runs stay under the 30-second local-addition bound. Arm
counts: K6a has 5 fire-on-fault arms, K6b has 14 mutation faults plus 1
before-failing reproducer, K6c has 2 fire-on-fault arms, and K6d has 9
fire-on-fault arms. `(derived)` Projection: k5 merge `check` 602 s plus the
larger observed local addition (28.39 s) gives 630.39 s, staying at or below 13
minutes (780 s) under the 16-minute 80% ceiling; k5 merge `platform-arm64` 111
s plus the measured static docs addition stays at or below 2 minutes (120 s)
under the 12-minute 80% ceiling. No CI job runs N=9 timing or asserts a timing
pass/fail threshold.

## Carried notes and tracked findings

- `docs/FINDINGS.md` has 79 rows; `F004`, `F008`, `F011`, `F029`, `F035`,
  `F072`, and `F074` are resolved with recorded re-justification and reopen
  triggers; `F077` (`closure:1`) and `F078` (`closure:2`) stay resolved; open
  `F079` (`closure:3`, kind `leak`, owner compiler/RC ownership tier, status
  `open`) tracks the measured 40-byte leak on `reuse_buffer_nofire` with
  before-failing `MFL 3 2 1` and Valgrind `definitely lost: 40 bytes in 1
  blocks`, after-passing `MALLOC == FREE`/`LIVE == 0`/Valgrind clean/`MFL 3 3
  0`, and a fire-on-fault arm; it is not closed in `talma_k6`; all carried
  dispositions remain unchanged and no row is deleted or re-sourced.
- `arcs/closure/ARC-PROPOSAL.md`, `arcs/closure/ARC-AMENDMENT.md`,
  `benchmarks/workloads/RESULTS.md`,
  `benchmarks/workloads/dir_walk/dir_walk.talma`, and
  `benchmarks/compiler/RESULTS.md` remain unchanged with pinned sha256 values.
- No compiler runtime benchmark row is added; no performance claim is made
  beyond the recorded measurements and conditions; no timing threshold is
  asserted; no phase-2 tool benchmark is claimed.

## Retained talma_k5 baseline detail

> Historical snapshot of the retained `talma_k5` tier at its freeze. In this
> subsection, `current/`, `current tier`, and `current/...` paths refer to
> `talma_k5` as it stood at that freeze, not to the current `talma_k6` tier.
> Live retained evidence paths are under `tiers/talma_k5/`.

## talma_k5 freeze-readiness: compiler RC/drop-placement closure for F078

Built from `tiers/talma_k4/frozen.clif`; inherited s1-s4, m1-m8, c1-c7,
o1-o6, r1-r10, x1, l1, x2-x7, d1, h1, h2, h3, k1, k2, k3, and k4 gates, the
model corpus, old-root hashes, frozen records, `D1_HASHES rows=35`, pins, and
fixed points stay green on the x86_64 host. This is the as-built record for
`current/PROPOSAL.md` and `current/FREEZE_READINESS.md`. The tier rotates
`talma_k4` to retained `tiers/talma_k4/` (40 files, copy identity 40/40, 58
previous retained tiers at its freeze; the current map holds 59 previous
retained tiers), changes only `current/lib/cmp/borrow.talma` in the compiler
source, regenerates `current/frozen.clif`, adds the two `F078` fixtures,
records `F078` (`closure:2`) and `arcs/closure/ARC-AMENDMENT.md`, and adds
gate arms `K5a`, `K5b`, and `K5c`. `F008` and `F029` stay `documented` and
their one-cell `Stat` measurement/re-justification moves to `talma_k6`;
`talma_k6` resumes the bottleneck measurement and closure record stage with
`current/BOTTLENECK_RESULTS.md` and `arcs/closure/ARC-CLOSURE.md`. Retained
`talma_k1`, `talma_k2`, `talma_k3`, and `talma_k4` gates and inherited
`K1a`-`K1f`, `K2a`-`K2f`, `K3a`-`K3f`, and `K4a`-`K4d` arms remain green;
`STATE.md` is not edited and no gate assertion reads its contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

### Baseline and current facts

- Baseline commit `a4b08f61fe1d060c31d0c22248dbb8642a38f465` on `main`, clean
  tree; `tiers/talma_k4/` did not exist; local `current/` was `talma_k4` with
  40 files; `tiers/` had 58 retained tiers; `arcs/` had `closure`, `compiler`,
  `prereqs`, `strings`, and `surface`. Main CI for merge commit `33a7f74`
  was green (`check` 8m40s or 520 s, `platform-arm64` 1m46s or 106 s) and
  ledger commit `a4b08f6` was green on the docs-only fast path (9 s and 7 s).
  CI timeouts are 20 minutes for `check` with a 16-minute 80% ceiling and 15
  minutes for `platform-arm64` with a 12-minute 80% ceiling.
- Retained `tiers/talma_k4/` has 40 files: `tiers/talma_k4/frozen.clif` is
  1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; its
  file list is the baseline `current/` tree with copy identity 40/40. Retained
  `tiers/talma_k3/frozen.clif` is 1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`;
  retained `tiers/talma_k2/frozen.clif` is 1266105 bytes, sha256
  `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`;
  retained `tiers/talma_k1/frozen.clif` is 1232448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`.
  `tiers/talma_h1/` has 27 files, `tiers/talma_h2/` has 28 files,
  `tiers/talma_h3/` has 29 files, `tiers/talma_k1/` has 30 files,
  `tiers/talma_k2/` has 35 files, `tiers/talma_k3/` has 39 files, and
  `tiers/talma_k4/` has 40 files.
- Current tier `talma_k5` at `current/` has 42 files. Only
  `current/lib/cmp/borrow.talma` changes in the compiler source (sha256
  `6b3b2b4ef126b2ad2cbc16fbe32cdabdae0f101adc254931b9bcb6dd4b41a5b6`);
  the other eighteen compiler source files, including the source root
  `current/src/compiler.talma` (sha256
  `e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b`), stay
  byte-identical to `tiers/talma_k4/`. The new child seed
  `current/frozen.clif` is 1277522 bytes, sha256
  `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`,
  delta +2091 bytes against the parent seed. The build chain `clif_B == clif_C`
  (`cmp` exit 0) and child self-emit equals `current/frozen.clif`
  byte-for-byte.
- Frozen closures `arcs/prereqs/ARC-CLOSURE.md` §7 (51 rows) and
  `arcs/compiler/ARC-CLOSURE.md` §7 (25 rows) stay unchanged;
  `docs/FINDINGS.md` has `rows=78` and `closure=2`; `arcs/closure/ARC-PROPOSAL.md`,
  `benchmarks/workloads/RESULTS.md`,
  `benchmarks/workloads/dir_walk/dir_walk.talma`, and
  `benchmarks/compiler/RESULTS.md` stay unchanged.

### Rotation, copy identity, pins, and file list

`(measured)` `tiers/talma_k4/` is a byte-identical copy of baseline `current/`
(40 files, modes preserved): `cmp -s` exits 0 for all 40 files and every sha256
matches its pinned row (copy identity 40/40). All 27 `tiers/talma_h1/` files
match pinned h1 (27/27), all 28 `tiers/talma_h2/` files match pinned h2
(28/28), all 29 `tiers/talma_h3/` files match pinned h3 (29/29), all 30
`tiers/talma_k1/` files match pinned k1 (30/30), all 35 `tiers/talma_k2/`
files match pinned k2 (35/35), all 39 `tiers/talma_k3/` files match pinned k3
(39/39), and all 40 `tiers/talma_k4/` files match pinned k4 (40/40); the
current file list is 42 files: the 40 copied files plus
`current/test/f078_stat_binding_drop.talma` and
`current/test/f078_nested_let_control.talma`. The historical 56 previous
retained tiers count stays in retained records, retained `tiers/talma_k3/`
keeps the 57 previous retained tiers count, retained `tiers/talma_k4/` records
the 58 previous retained tiers count at its freeze, and the current map holds
59 previous retained tiers. Falsifier: any extra or missing file, any pinned
hash change, or any seed byte change.

Pinned `tiers/talma_k4/` hashes:

```text
4edc38aac0aebff215bc218a1882993a8c1bcd9b8eb526be23766b2237150569  tiers/talma_k4/COMPILER_BENCHMARK.md
7cb5721d062309af6f0da76bc077c3c3134ca518d45b95d668b76f59c52fe028  tiers/talma_k4/FREEZE_READINESS.md
752ca3027a968e46fedca89058b7cdcb14f858c54dfbb6fd779676a3c4e97efa  tiers/talma_k4/PROPOSAL.md
c6d120c6bc5ff07a077692b58df172f52e78ebffec6a93a88f88666d1323fb6a  tiers/talma_k4/check-docs.sh
024185bdc083ea4bfce6f4713fbe467ed97f568a3c5ab2d87d8ca26d8e9d00d2  tiers/talma_k4/check-step.sh
b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60  tiers/talma_k4/frozen.clif
939ecc67a61d1e698836a9b9e5627572ac76d40962a971c6f5aa2dd27207e12c  tiers/talma_k4/lib/cmp/base.talma
5213d0ab10b96e4569b1c132713fbde1dca590ad2ea644be3aefe826409b7058  tiers/talma_k4/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k4/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k4/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k4/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k4/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k4/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k4/lib/cmp/lexer.talma
eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71  tiers/talma_k4/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k4/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k4/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k4/lib/cmp/parser.talma
756f1bc2e19041878bf24954e7a6ccf1d477f2cc2ca58706b2384e9a0195cbf0  tiers/talma_k4/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k4/lib/cmp/rc.talma
0fc739ba14c91bb087d7a041875b512ef57aab7b071d5d30ca4bc1ffb179a538  tiers/talma_k4/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k4/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_k4/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k4/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k4/src/compiler.talma
e76c29087ebef81151c7326a681aff07fa45a450db004359be1a6d3676c3c6da  tiers/talma_k4/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k4/test/ci_policy.py
2b54f1a57047e56a7ba7817d8511fed262c2d881ad0a3b4ae63f2a484e0d7ed4  tiers/talma_k4/test/closure_policy.py
4da772cc09c298372c9840964b9d8decf7faa171da3b3615e7d97244604c00c8  tiers/talma_k4/test/compiler_benchmark_policy.py
d403cf80d375773d80d73067ed5cb25749935203ab91600cbf509d779f538343  tiers/talma_k4/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k4/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k4/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k4/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k4/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k4/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k4/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k4/test/f077_tuple_no_malloc.talma
96b1c8368cd76cbd0b1396808c46adc87cae84fb111cde88f8237644fd33dee2  tiers/talma_k4/test/findings_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k4/test/owned_diag_helper_param.talma
17b8d7ad29a34922ba40907b77e2a63f193d48860aecac10cfeb9a50cceb4c55  tiers/talma_k4/test/workload_benchmark_policy.py
```

### Compiler change, seed, and fixed point

`(measured)` The changed compiler source is `current/lib/cmp/borrow.talma`
(sha256 `6b3b2b4ef126b2ad2cbc16fbe32cdabdae0f101adc254931b9bcb6dd4b41a5b6`):
`incAliasOfVar` recognizes a direct `TCall` to `synthIncRc` with one bare
`TVar` argument matching the tracked binding, and the `TLet` arm of
`paramEscapesFix` returns `(paramEscapesFix body np nl sigs)` for that direct
incremented alias value instead of counting the alias as an escape; the `TCall`
arm and `paramEscapesFixArgsBorrow` are unchanged. The incremented alias
therefore does not make the original binding appear to escape, and dead-drop
placement drops the original `statPath` binding. The other eighteen compiler
source files match `tiers/talma_k4/`. The child seed `current/frozen.clif` is 1277522 bytes with
sha256 `4e13561dd208b31434ee0f7dd5334e45ef5b0c0915d3754f4664424a6c28c7d8`
(delta +2091 bytes from `tiers/talma_k4/frozen.clif`, 1275431 bytes). The
build chain yields `clif_B == clif_C` and child self-emit equals
`current/frozen.clif`. Falsifier: any other compiler source differs,
`clif_B != clif_C`, or the seed size or hash differs.

### Before-failing and after-passing F078 evidence

`(measured)` Parent compiler `P` built from `tiers/talma_k4/frozen.clif` and
child compiler `B` built from `current/frozen.clif` compiled and linked
fixtures with `-I stdlib/lib` and ran under the inline libc `malloc`/`free`
interposer and Valgrind 3.28.1 with 32 GB vmem and 60 s CPU caps on
`hakim-linux` (`Linux 7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core
Processor, 32 cores). Parent `current/test/f078_stat_binding_drop.talma`:
exit 0, `MFL 1 0 1`; Valgrind `definitely lost: 48 bytes in 1 blocks` and
`ERROR SUMMARY: 1 errors from 1 contexts`. Child minimal fixture: exit 0,
`MFL 1 1 0` (`MALLOC == FREE`, `LIVE == 0`, `MALLOC > 0`), Valgrind
`ERROR SUMMARY: 0 errors from 0 contexts`. Nested-let control
`current/test/f078_nested_let_control.talma`: `MFL 1 1 0` on both parent and
child, Valgrind `ERROR SUMMARY: 0 errors from 0 contexts` on both, no invalid
read or write, no double drop. Parent `dir_walk` at 1024 files:
output `1024 40 50200`, `MFL 1108 45 1063`, Valgrind
`definitely lost: 51,024 bytes in 1,063 blocks` and
`ERROR SUMMARY: 146 errors from 146 contexts`. Child `dir_walk` outputs
`1024 40 50200` with `MFL 1108 1108 0`, `4096 40 200677` with
`MFL 4180 4180 0`, and `16384 40 802777` with `MFL 16468 16468 0`;
Valgrind clean at 1024 files. The emitted CLIF before the fix shows
`v2 = call %D$$std_2fstat$$statPath`, `v3 = call %talmaIncRc(v2)`, field
reads and `talmaDropT$$std_2fstat$$Stat(v3)` using `v3` only, and no drop of
`v2`; after the fix the original binding drop is emitted alongside the alias
drop.

Instrument limits: the interposer counts libc `malloc`/`free` calls only and
cannot attribute allocation sites, see overreads, or observe non-libc storage;
Valgrind sees definite leaks and invalid memory accesses under its runtime,
not live compiler refcount internals. Falsifier: `LIVE > 0` on the child
minimal fixture or `dir_walk`, a nested-let control imbalance or invalid
access, or a `dir_walk` output mismatch.

### Compiler benchmark parent-versus-child delta

`(measured)` Command
`bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k4/frozen.clif --out current/COMPILER_BENCHMARK.md`
ran N=9 with one warm-up under 4 GB vmem and 60 s per-process caps on
`hakim-linux`, quiet-machine check passed. Self-compile median wall time
0.665385 s child versus 0.665533 s parent (-0.02%), peak RSS 158076 versus
158076 KiB (0.00%), interposer
malloc/free/live/requested bytes 3849383/55/3849328/119980344 versus
3849383/55/3849328/119980344 (0.00%, 0.00%, 0.00%, 0.00%). Six scaling
medians stay within -2.26% to +1.99%. No metric increases above the 10%
margin; `current/COMPILER_BENCHMARK.md` holds the full record. Command
`bash benchmarks/workloads/run.sh --check` exits 0 with five workloads and
three sizes byte-equal and no timing or record write. Falsifier: a matched
metric increase above 10%, missing benchmark field, or output mismatch.

### Policies, fire-on-fault arms, local gate timing, and CI projection

`(measured)` Static policy outputs: `DOCS POLICY OK`, `WORKLOAD BENCHMARK POLICY OK`,
`COMPILER BENCHMARK POLICY OK`,
`FINDINGS POLICY OK: rows=78 sources=prereqs=51,compiler=25,closure=2`,
`CLOSURE POLICY OK`, and `ROOT HYGIENE OK: ... tiers=59 arcs=5 ...`.
Checkers are `current/test/findings_policy.py`,
`current/test/closure_policy.py`, `current/test/docs_policy.py`,
`current/test/compiler_benchmark_policy.py`,
`current/test/workload_benchmark_policy.py`, and `tools/root_hygiene.py`.
`arcs/closure/ARC-AMENDMENT.md` records the stage split.

- `K5a` rotation/copy identity: retained `tiers/talma_k4/` 40/40 copy
  identity and 40 pinned hashes; h1 27, h2 28, h3 29, k1 30, k2 35, k3 39,
  k4 40 pins; current 42-file list; current seed 1277522 bytes sha256
  `4e13561d...`; changed-compiler-source allowlist limited to
  `current/lib/cmp/borrow.talma`; `clif_B == clif_C`; self-emit equality;
  fault arms reject extra or missing files, changed seed, unexpected changed
  compiler source, and pin drift.
- `K5b` closure/measurement policy: closure and measurement policy positive
  and frozen-record positive; fault arms reject missing `F078`, wrong `F078`
  status or source, dropped carried row, changed closure rows, mutated
  `arcs/closure/ARC-AMENDMENT.md`/`ARC-PROPOSAL.md`, mutated
  `benchmarks/workloads/RESULTS.md`, and mutated
  `benchmarks/workloads/dir_walk/dir_walk.talma`.
- `K5c` before/after `F078` fixture gate: parent minimal fixture `MFL 1 0 1`
  and Valgrind definite leak; child minimal fixture `MALLOC == FREE`,
  `LIVE == 0`, `MALLOC > 0` and Valgrind clean; nested-let control balanced;
  `dir_walk` 1024 child MFL balanced and output equal; fire-on-fault arms
  substitute the parent compiler or remove the assertion and require failure;
  findings/docs/root positive and fault arms plus frozen-record pins.

`(measured)` Local gate timings on this host:
`/usr/bin/time -p bash current/check-step.sh` exits 0 with final line
`all checks passed (.clif size: 1277522 bytes)` and reports `real 293.90`
seconds; `bash current/check-docs.sh` reports `real 0.20` seconds. The
recorded `talma_k4` local gate baseline in retained
`tiers/talma_k4/FREEZE_READINESS.md` is `real 281.41` seconds, so the
`talma_k5` local full-gate addition is +12.49 seconds, under the 30-second
local-addition bound. K5 arm counts: K5a has 6 fire-on-fault arms, K5b has 10
closure/findings/frozen mutation faults plus 1 frozen-pin fault, and K5c has
2 compiler fire-on-fault arms plus 4 policy/frozen faults. `(hypothesis)`
Projected `check` stays below 13 minutes under the 16-minute 80% ceiling and
projected `platform-arm64` stays near 1m46s under the 12-minute 80% ceiling
with under 5 seconds static addition. Falsifier: local gate addition over 30
seconds, projected `check` reaching 13 minutes, `platform-arm64` gaining more
than 5 seconds, or a wall-clock assertion in CI. No CI job runs N=9 timing or
asserts a timing pass/fail threshold.

### Carried notes and tracked findings

- `docs/FINDINGS.md` has 78 rows; `F078` (`closure:2`) is `resolved` with the
  recorded evidence; all 77 existing rows and the documented `F008`/`F029`
  statuses remain, and the one-cell `Stat` measurement/re-justification moves
  to `talma_k6` along with the bottleneck closure stage.
- `arcs/closure/ARC-PROPOSAL.md`, `benchmarks/workloads/RESULTS.md`,
  `benchmarks/workloads/dir_walk/dir_walk.talma`, and
  `benchmarks/compiler/RESULTS.md` remain unchanged; `talma_k6` resumes
  `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, `F074`,
  `current/BOTTLENECK_RESULTS.md`, and `arcs/closure/ARC-CLOSURE.md`.
- No compiler runtime benchmark row is added; no performance claim is made
  beyond the recorded compiler benchmark delta and the functional leak
  evidence; no timing threshold is asserted.

### Retained talma_k4 baseline detail

> Historical snapshot of the retained `talma_k4` tier at its freeze. In this
> subsection, `current/`, `current tier`, and `current/...` paths refer to
> `talma_k4` as it stood at that freeze, not to the current `talma_k5` tier.
> Live retained evidence paths are under `tiers/talma_k4/`.

#### talma_k4 freeze-readiness: tool-shaped pre-tool benchmark corpus

Built from `tiers/talma_k3/frozen.clif`; inherited s1-s4, m1-m8, c1-c7,
o1-o6, r1-r10, x1, l1, x2-x7, d1, h1, h2, h3, k1, k2, and k3 gates, the model
corpus, old-root hashes, frozen records, `D1_HASHES rows=35`, pins, and fixed
points stay green on the x86_64 host. This is the as-built record for
`current/PROPOSAL.md` and `current/FREEZE_READINESS.md`. The tier rotates
`talma_k3` to retained `tiers/talma_k3/` (39 files, 58 previous retained
tiers), changes no compiler source, loader, or seed (copy identity 20/20, seed
delta 0; current file count 40 files), adds the five committed pre-tool
workloads under `benchmarks/workloads/`, closes `F037` and `F051`, and adds
gate arms `K4a`, `K4b`, `K4c`, and `K4d` plus
`current/test/workload_benchmark_policy.py`. Retained `talma_k1`, `talma_k2`,
and `talma_k3` gates and inherited `K1a`-`K1f`, `K2a`-`K2f`, and `K3a`-`K3f`
arms remain green; `STATE.md` is not edited and no gate assertion reads its
contents.

**Evidence labels.** A claim is `(measured)` when it names the command,
instrument, conditions, and output; `(derived)` when it names premises and the
step; `(hypothesis)` when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

#### Baseline and current facts

- Baseline commit `2258c637d3cd977e498bb96436de089cb62e50f5` on `main`, clean
  tree; `tiers/talma_k3/` did not exist; local `current/` was `talma_k3` with
  39 files; `tiers/` had 57 retained tiers; `arcs/` had `closure`, `compiler`,
  `prereqs`, `strings`, and `surface`. Main CI for merge commit `8633464`
  was green (`check` 9m42s or 582 s, `platform-arm64` 1m52s or 112 s) and
  ledger commit `2258c63` was green on the docs-only fast path (5 s and 6 s).
  CI timeouts are 20 minutes for `check` with a 16-minute 80% ceiling and 15
  minutes for `platform-arm64` with a 12-minute 80% ceiling.
- Retained `tiers/talma_k3/` has 39 files: `tiers/talma_k3/frozen.clif` is
  1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`; its
  file list is the baseline `current/` tree with copy identity 39/39. Retained
  `tiers/talma_k2/frozen.clif` is 1266105 bytes, sha256
  `38a131d585b2b8f2dc6b996c701371f8df4ecbd826e08ec219eaab2c8c7a4e27`;
  `tiers/talma_k1/` copy identity against `tiers/talma_h3/` is 20/20 with seed
  delta 0 and seed 1232448 bytes sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`;
  `tiers/talma_h3/` has 29 files, `tiers/talma_h2/` has 28 files, and
  `tiers/talma_h1/` has 27 files.
- Current tier `talma_k4` at `current/` has 40 files. All nineteen compiler
  source files and `current/frozen.clif` are byte-identical to
  `tiers/talma_k3/` (copy identity 20/20, seed delta 0); `current/frozen.clif`
  is 1275431 bytes, sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`. The build
  chain `clif_A == clif_B` and `cmp` exit 0 between `clif_B` and `clif_C`; the
  child self-emit equals `current/frozen.clif` byte-for-byte.
- Committed `benchmarks/compiler/RESULTS.md`, `benchmarks/compiler/run.sh`,
  and `benchmarks/compiler/README.md` are unchanged; the baseline record's
  provenance is verified against retained `tiers/talma_k1/frozen.clif`
  (1232448 bytes, sha256 85ee...) and
  `tiers/talma_k1/src/compiler.talma` (sha256 e357...), not mutable `current/`.
  `benchmarks/strings/**` is unchanged (34 files). `current/COMPILER_BENCHMARK.md`
  is byte-identical to retained `tiers/talma_k3/COMPILER_BENCHMARK.md`.
- Frozen closures `arcs/prereqs/ARC-CLOSURE.md` §7 (51 rows) and
  `arcs/compiler/ARC-CLOSURE.md` §7 (25 rows) stay unchanged;
  `docs/FINDINGS.md` has `rows=77` and `closure=1`.

#### Rotation, copy identity, pins, and file list

`(measured)` `tiers/talma_k3/` is a byte-identical copy of baseline `current/`
(39 files, modes preserved): `cmp -s` exits 0 for all 39 files and every sha256
matches its pinned row (copy identity 39/39). All 27 `tiers/talma_h1/` files
match pinned h1 (27/27), all 28 `tiers/talma_h2/` files match pinned h2
(28/28), all 29 `tiers/talma_h3/` files match pinned h3 (29/29), all 30
`tiers/talma_k1/` files match pinned k1 (30/30), all 35 `tiers/talma_k2/`
files match pinned k2 (35/35), and all 39 `tiers/talma_k3/` files match
pinned k3 (39/39); `D1_HASHES rows=35` and 32 `talma_d1` files stay
unchanged, the model corpus stays green, and old-root hashes stay unchanged.
The current file list is 40 files: the 39 copied files plus
`current/test/workload_benchmark_policy.py`. The historical 56 previous
retained tiers count remains in retained records, retained `tiers/talma_k3/`
keeps the 57 previous retained tiers count, the retained `talma_k3` freeze had
39 files, the retained `talma_k2` freeze had 35 files, and the retained
`talma_k1` freeze had 30 files; the current map holds 58 previous retained
tiers. Falsifier: any extra or missing file, any pinned hash change, or any
seed byte change.

Pinned `tiers/talma_k3/` hashes:

```text
4edc38aac0aebff215bc218a1882993a8c1bcd9b8eb526be23766b2237150569  tiers/talma_k3/COMPILER_BENCHMARK.md
0cc8c10fff8f6233fd566af7f2d2a4d36d0d1f11d3aa43ba967c766a09019c1d  tiers/talma_k3/FREEZE_READINESS.md
fa21bcc8af921522746a86ce2acc30745ac3a5bc1e8b33e2045f1eedc90035f7  tiers/talma_k3/PROPOSAL.md
072d19b1f741f77a405d6626eb3e6cdd5fc83683f6bafcebb451af1df04cbc48  tiers/talma_k3/check-docs.sh
eaf677cf7167951b96954072a140dbb6550cc38aea78eb8e451d4cb7ff5022dd  tiers/talma_k3/check-step.sh
b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60  tiers/talma_k3/frozen.clif
939ecc67a61d1e698836a9b9e5627572ac76d40962a971c6f5aa2dd27207e12c  tiers/talma_k3/lib/cmp/base.talma
5213d0ab10b96e4569b1c132713fbde1dca590ad2ea644be3aefe826409b7058  tiers/talma_k3/lib/cmp/borrow.talma
0d89f49948afc290554dcd26aa26f98bdd968e0324405c74acfe10e94efc4610  tiers/talma_k3/lib/cmp/bytes.talma
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k3/lib/cmp/data.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k3/lib/cmp/diag.talma
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k3/lib/cmp/elab.talma
04e4d35455661901467ec266a452ddf18cd8ab803fd1045bc6a635a0b8513a99  tiers/talma_k3/lib/cmp/emit.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k3/lib/cmp/lexer.talma
eab561bfe3c22045063c828618e04f0e47d9981f5073bb27177d25b52512de71  tiers/talma_k3/lib/cmp/loader.talma
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k3/lib/cmp/mono.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k3/lib/cmp/names.talma
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k3/lib/cmp/parser.talma
756f1bc2e19041878bf24954e7a6ccf1d477f2cc2ca58706b2384e9a0195cbf0  tiers/talma_k3/lib/cmp/prelude.talma
6e063ad77cae354b40ccfe477147a335d7ec51c543c91fcd218970cdac0010a7  tiers/talma_k3/lib/cmp/rc.talma
0fc739ba14c91bb087d7a041875b512ef57aab7b071d5d30ca4bc1ffb179a538  tiers/talma_k3/lib/cmp/reuse.talma
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k3/lib/cmp/typecheck.talma
2b5f53db32f59626e1b13b908b6d403bb753f38487d5d3129302473294dbe86f  tiers/talma_k3/lib/cmp/types.talma
4111d668d83eafc461bb44e747a12af781b510f30e1a38b96edd9c354e5ba986  tiers/talma_k3/lib/cmp/unroll.talma
e357c7f28e857011c8a42244d5cbfba189acdee43dd3f11499a941148fc1510b  tiers/talma_k3/src/compiler.talma
e76c29087ebef81151c7326a681aff07fa45a450db004359be1a6d3676c3c6da  tiers/talma_k3/test/change_policy.py
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k3/test/ci_policy.py
519fc39658cb0a44f122885a9863f82ed45a392511036967931bbf40cca0be5c  tiers/talma_k3/test/closure_policy.py
28fc5195f6fb957025802a1942e7a6f3aa45ed699a8c01a66f560048260af899  tiers/talma_k3/test/compiler_benchmark_policy.py
2638a844aaa8cd6881ecc584d99b05b2067f7d06ca47adb9362afc7812d5e5ed  tiers/talma_k3/test/docs_policy.py
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k3/test/f013_data_no_malloc.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k3/test/f020_literal_temp.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k3/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k3/test/f045_tail_builder.talma
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k3/test/f061_raw_ptr_field.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k3/test/f069_i64min.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k3/test/f077_tuple_no_malloc.talma
f375472923780f547253a4f243783bea7bb29bd647613bbd560bf0be27d2837e  tiers/talma_k3/test/findings_policy.py
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k3/test/owned_diag_helper_param.talma
```

#### No compiler source or seed change

`(measured)` The nineteen current compiler sources and `current/frozen.clif`
copy identity against `tiers/talma_k3/` is 20/20 with seed delta 0; the
current file list is 40 files. The fixed-point chain and child self-emit match
`current/frozen.clif`. `(derived)` Because source and seed are byte-identical
to retained `tiers/talma_k3/`, the parent-versus-child compiler benchmark
delta is 0 (derived), no compiler benchmark rerun is needed, and
`current/COMPILER_BENCHMARK.md` stays byte-identical to
`tiers/talma_k3/COMPILER_BENCHMARK.md`; falsifier: any source or seed byte
difference, any emitted CLIF sha difference, or any measured matched-metric
delta above 0. The compiler benchmark margin remains 10% and
`benchmarks/compiler/RESULTS.md` remains unchanged.

#### Workload corpus, protocol, conditions, and results

`(measured)` `benchmarks/workloads/` holds `README.md`,
`benchmarks/workloads/run.sh` (executable, `bash -n` clean), and
`benchmarks/workloads/RESULTS.md`, plus `literal_search`, `dir_walk`,
`json_filter`, `expr_interp`, and `sort_map` with committed Talma, C, and
Rust sources. Coverage decisions: `wc_bytes` (`wc.talma`, `wc_str.talma`),
`build_fmt` (baseline and s4), and `format_ops` cover the existing byte/word
count and string building/formatting shapes with no duplicate; `str_ops/`,
`json_escape_ops/`, and `utf8_ops/` keep existing string coverage; the
historical five workloads (`list churn`, `fib`, `scalar loop`, `build+fold`,
`large live set`) are not recreated and remain in `tiers/talma_tier17`,
`tiers/talma_tier21`, `tiers/talma_tier22`, `tiers/talma_tier23`, and
`archive/arcs/talma_probe_churn/`. `sort_map` is not the `F004` map/set
comparison; each `statPath` call in `dir_walk` returns a one-cell `Stat` value
(recorded `F008`/`F029` observation for `talma_k5`, without closing either
row).

`(measured)` Command `bash benchmarks/workloads/run.sh --check` exits 0 with
all five workloads' Talma/C-O0/C-O2/Rust outputs byte-equal with `cmp` at three
sizes and performs no timing and no record write. Command
`bash benchmarks/workloads/run.sh` on `hakim-linux` (`Linux
7.3.8-378.current`, AMD Ryzen 9 9950X3D 16-Core Processor, 32 cores, Solus
4.9 Serenity, gcc 15.2.1 20260604, rustc 1.99.1, Python 3.14.11), quiet check
passed (no process above 5% CPU), seed `current/frozen.clif` (1275431 bytes,
sha256 `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`),
one warm-up and N=9 timed runs with `python3 time.perf_counter`, 32 GB vmem
run cap (`RLIMIT_AS`), 4 GB vmem compile cap, 60 s per-process cap
(`RLIMIT_CPU` and wall timeout), empty-process floor 0.001820 s, and a separate
`os.fork`/`os.wait4` `ru_maxrss` peak RSS pass at the largest size. At the
largest size (medians; ratios from medians):

| workload | size | Talma (s) | C-O0 (s) | C-O2 (s) | Rust (s) | T/C-O0 | T/C-O2 | T/Rust |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| literal_search | 256000000 | 0.415021 | 0.264815 | 0.114751 | 0.214980 | 1.57x | 3.62x | 1.93x |
| dir_walk | 16384 | 0.032148 | 0.016122 | 0.016053 | 0.016100 | 1.99x | 2.00x | 2.00x |
| json_filter | 1600000 | 0.264744 | 0.264793 | 0.114508 | 0.064543 | 1.00x | 2.31x | 4.10x |
| expr_interp | 8000000 | 0.164724 | 0.214912 | 0.114807 | 0.114839 | 0.77x | 1.43x | 1.43x |
| sort_map | 3200000 | 0.314836 | 0.414935 | 0.264699 | 0.264718 | 0.76x | 1.19x | 1.19x |

Peak RSS at largest size (KiB, Talma/C-O0/C-O2/Rust): literal_search
251508/252004/251756/252352; dir_walk 16680/16680/16680/16680; json_filter
107300/107848/107860/108168; expr_interp 501500/501764/502008/502364;
sort_map 26508/26760/26764/27348. Output equality holds at every workload and
size; scaling expectations and falsifiers, instrument limits, and non-claims
are in `benchmarks/workloads/RESULTS.md`. No timing threshold is a pass/fail
rule; `perf` and Valgrind are not used for the baseline timing claim.

#### Policies, fire-on-fault arms, local gate timing, and CI projection

`(measured)` `bash current/check-docs.sh` exits 0 and prints
`DOCS POLICY OK`, `WORKLOAD BENCHMARK POLICY OK`,
`COMPILER BENCHMARK POLICY OK`,
`FINDINGS POLICY OK: rows=77 sources=prereqs=51,compiler=25,closure=1`,
`CLOSURE POLICY OK`, and `ROOT HYGIENE OK: ... tiers=58 arcs=5 ...`.
The checker set is `current/test/findings_policy.py`,
`tools/root_hygiene.py`, `current/test/compiler_benchmark_policy.py`,
`current/test/closure_policy.py`, `current/test/docs_policy.py`, and
`current/test/workload_benchmark_policy.py`.

- K4a rotation/pin/copy/seed: retained `tiers/talma_k3/` copy identity 39/39
  and 39 pinned hashes; h1 27/27, h2 28/28, h3 29/29, k1 30/30, k2 35/35, k3
  39/39; current exact 40-file count and current seed 1275431 bytes sha256
  `b56c69f7190f5597d6987626d474bb840a538dd1fda1ea2d034d387026562f60`;
  compiler source and seed copy identity current-vs-k3 20/20 and seed delta 0;
  `clif_B == clif_C` and self-emit equality; faults mutate a retained k3 pin,
  add an extra file to retained k3 copy, add an extra current file, change a
  current seed byte, and mutate an unexpected compiler source in a scratch
  copy.
- K4b workload benchmark policy: `current/test/workload_benchmark_policy.py`
  checks runner presence/executable/`bash -n`/protocol tokens, README tokens,
  RESULTS `## At a glance` first and required sections/rows, all five
  Talma/C/Rust source sets, unchanged `benchmarks/strings/**` and
  `benchmarks/compiler/**` trees, current seed facts, and no numeric timing
  threshold; faults reject missing runner, README, RESULTS, misplaced
  `## At a glance`, missing peer source, missing workload row/size, missing
  output-equality token, missing N/variance/quiet token, and an injected
  numeric timing threshold.
- K4c output equality: `bash benchmarks/workloads/run.sh --check` exits 0 with
  byte-equal Talma/C-O0/C-O2/Rust outputs at three sizes and no timing or
  record write; a scratch-copy peer mutation passed with
  `--workloads-root` makes `--check` exit nonzero with a clear mismatch
  diagnostic.
- K4d findings/closure/docs/root/frozen-record checks: `F037` and `F051`
  resolved with evidence tokens to `benchmarks/workloads/README.md`,
  `benchmarks/workloads/RESULTS.md`, `benchmarks/workloads/run.sh`, the five
  workload paths, `current/FREEZE_READINESS.md`, and `K4b`/`K4c`; rows=77 with
  all carried source keys mapped once and other rows unchanged; docs and root
  tokens include `talma_k4`, `tiers/talma_k3/`, 58 retained tiers,
  `benchmarks/workloads/`, `F037`, `F051`, `K4a`-`K4d`,
  `current/test/workload_benchmark_policy.py`, current seed 1275431/b56...
  and retained k3 seed; frozen compiler benchmark/strings baseline trees stay
  unchanged; faults reject target status/evidence mutations, docs/root token
  mutations, and a mutated frozen baseline record.

`(measured)` Local gate timings on this host: `/usr/bin/time -p bash
current/check-step.sh` exits 0 with final line `all checks passed (.clif size:
1275431 bytes)` and reports `real 281.41` seconds; `bash current/check-docs.sh`
reports `real 0.18` seconds; the full same-host workload run reports `real
58.785` seconds. The recorded `talma_k3` local gate baseline in retained
`tiers/talma_k3/FREEZE_READINESS.md` is `real 276.87` seconds, so the
`talma_k4` local full-gate addition is +4.54 seconds, under the 30-second
local-addition bound. K4 arm counts: K4a has 5 fire-on-fault arms (k3 pin, k3
copy identity, current extra file, current changed seed, current unexpected
source), K4b has 9 workload policy faults, K4c has 1 peer mutation output
equality fault, and K4d has 4 target status/evidence faults, 3 docs token
faults, 2 root token faults, and 1 frozen-record fault. `(hypothesis)` With the baseline 9m42s (582 s) `check` and 1m52s
(112 s) `platform-arm64` and the measured local gate delta, projected `check`
is below 13 minutes and the 16-minute 80% ceiling (960 s), and projected
`platform-arm64` stays near 1m52s under the 12-minute ceiling (720 s) with
under 5 seconds static addition; no CI job runs N=9 timing, asserts a
wall-clock value, or asserts a timing pass/fail threshold.

#### Carried notes and tracked findings

`(measured)` Instrument references are `benchmarks/workloads/README.md`,
`benchmarks/workloads/RESULTS.md`, `benchmarks/compiler/README.md`, and
`benchmarks/compiler/RESULTS.md`; retained `talma_k2` fixtures keep
`MFL 5 1 4`, `MFL 1 0 1`, `MFL 17 1 16`, and `MFL 17 17 0` parent evidence,
and retained `talma_k3` fixtures keep `MFL 1 1 0`, `MFL 2 2 0`, and
`MFL 3 0 3`; these records are not phase-2 tool benchmarks.

`(derived)` This tier adds no compiler runtime benchmark row; the new
tool-shaped workload record is a separate pre-tool corpus record under
`benchmarks/workloads/` and makes no phase-2 tool claim. No performance claim
is made beyond the recorded measurements and their conditions.

- `F037` (`prereqs:7:37`) and `F051` (`prereqs:7:51`) are `resolved` in
  `docs/FINDINGS.md` with evidence pointers to `benchmarks/workloads/README.md`,
  `benchmarks/workloads/RESULTS.md`, `benchmarks/workloads/run.sh`, the five
  workload paths, `current/FREEZE_READINESS.md`, and `K4b`/`K4c`; all 76
  carried rows remain mapped exactly once and `F077` stays on source
  `closure:1`. `F004`, `F008`, `F011`, `F029`, `F035`, `F072`, and `F074`
  remain `talma_k5` scope.
- `arcs/closure/ARC-PROPOSAL.md`, existing `arcs/**`, `archive/**`,
  `STATE.md`, `.github/workflows/ci.yml`, `benchmarks/compiler/**`,
  `benchmarks/strings/**`, and frozen tiers other than the new
  `tiers/talma_k3/` copy are unchanged; no `ARC-AMENDMENT.md` is created.
- No compiler runtime benchmark row is added; no performance claim is made
  beyond the recorded workload and compiler baseline measurements; these
  records are not phase-2 tool benchmarks and assert no timing threshold.
- `DOCS POLICY OK`, `CLOSURE POLICY OK`, and `ROOT HYGIENE OK` are the static
  policy outputs; `benchmarks/compiler/RESULTS.md` stays unchanged.

#### Retained talma_k3 baseline detail

> Historical snapshot of the retained `talma_k3` tier at its freeze. In this
> subsection, `current/`, `current tier`, and `current/...` paths refer to
> `talma_k3` as it stood at that freeze, not to the live `talma_k5` tier.
> Live retained evidence paths are under `tiers/talma_k3/`.


Built from `tiers/talma_k2/frozen.clif`; inherited s1-s4, m1-m8, c1-c7,
o1-o6, r1-r10, x1, l1, x2-x7, d1, h1, h2, h3, k1, and k2 gates, the model
corpus, old-root hashes, frozen records, `D1_HASHES rows=35`, pins, and fixed
points stay green on the x86_64 host. At the talma_k3 freeze this was the as-built record for the then-current tier
records, retained as `tiers/talma_k3/PROPOSAL.md` and
`tiers/talma_k3/FREEZE_READINESS.md`. The tier rotates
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

##### Baseline facts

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
- At the talma_k3 freeze, current tier `talma_k3` at then-current `current/` had 39 files. The two changed compiler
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

##### Rotation, copy identity, pins, and file list

`(measured)` `tiers/talma_k2/` is a byte-identical copy of baseline `current/`
(35 files, modes preserved): `cmp -s` exits 0 for all 35 files and every sha256
matches its pinned row below (copy identity 35/35). All 27 `tiers/talma_h1/`
files match pinned h1 (27/27), all 28 `tiers/talma_h2/` files match pinned h2
(28/28), all 29 `tiers/talma_h3/` files match pinned h3 (29/29), all 30
`tiers/talma_k1/` files match pinned k1 (30/30), and all 35 `tiers/talma_k2/`
files match pinned k2 (35/35); `D1_HASHES rows=35` and 32 `talma_d1` files stay
unchanged, the model corpus stays green, and old-root hashes stay unchanged.
The talma_k3 file list at its freeze was 39 files: the 35 carried files plus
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

##### Before-failing and after-passing evidence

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

##### Fire-on-fault arms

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

##### Compiler benchmark parent-versus-child delta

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

##### Policies, docs, local gate timing, and CI projection

`(measured)` `bash current/check-docs.sh` exits 0 and prints
`DOCS POLICY OK`, `COMPILER BENCHMARK POLICY OK`,
`FINDINGS POLICY OK: rows=77 sources=prereqs=51,compiler=25,closure=1`,
`CLOSURE POLICY OK`, and `ROOT HYGIENE OK: ... tiers=57 arcs=5 ...` at the talma_k3 freeze.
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

##### Carried notes and tracked findings

`(measured)` Instrument references are `benchmarks/compiler/README.md` and
`benchmarks/compiler/RESULTS.md`; the retained `talma_k2` fixtures keep
`MFL 5 1 4`, `MFL 1 0 1`, `MFL 17 1 16`, and `MFL 17 17 0` parent evidence,
and the retained `talma_k3` fixtures record `MFL 1 1 0`, `MFL 2 2 0`, and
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

Rejected-design record reference: `rejected-design` limit recorded above.


## talma_k19 target revision, carried debt, and multi-compile baseline

The `talma_k19` tier with gate arms `K19a`, `K19b`, `K19c`, and `K19d` records the revised long-lived compiler ownership target before any release implementation at baseline commit `791eacca6a482a0f22971a2c8311e1f7ab39025a`. It rotates `talma_k18` into retained `tiers/talma_k18/` (62 files, copy identity 62/62, 62 pinned sha256 rows; 72 previous retained tiers in the current map), keeps 67 files in `current/`, and leaves `current/src/compiler.talma`, all 19 `current/lib/cmp/*.talma` modules, and `current/frozen.clif` byte-identical to `tiers/talma_k18/` (copy identity 20/20, seed delta 0). It adds `current/test/multi_compile_driver.talma`, `current/test/multi_compile_mark.c`, `current/test/multi_compile.py`, `current/test/multi_compile_policy.py` emitting `MULTI_COMPILE POLICY OK`, and `current/MULTI_COMPILE_BASELINE.md`. The replacement `T-C3` target is compiled-cycle steady state with zero per-cycle live and requested-byte growth, peak requested-byte and peak RSS stability against the same-binary control spread, byte-identical output, validity, positive allocation, and enumerated persistent state; `T-C4` is removed from the active target table while its not-met history is preserved. The measured baseline reports `OUTCOME T-C3=not met`; no target is marked met. `F049` and `F070` are `carried` open debt for the long-lived cleanup objective with reproducer pointers to `current/test/multi_compile_driver.talma`, `current/test/multi_compile.py`, and `current/MULTI_COMPILE_BASELINE.md`, and preserve historical `k1` and `k18` text, `current/BUFFER_RELEASE_PROPOSAL.md` pointer, measured baseline numbers, instrument limits, falsifier, and decision request. `F079` stays resolved with `closure:3`; `rows=79` and `closure=3` are retained; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; no timing threshold and no CI timing assertion are added. K19a checks rotation, retained `tiers/talma_k18/` copy identity 62/62 and 62 pinned sha256 rows, pin counts through k18, exact 67-file current list, seed and compiler copy identity 20/20 with `tiers/talma_k18/`, eight stdlib hashes unchanged, compiler and workload `--check`, fixed point, and fire-on-fault arms. K19b checks the revised target policy, carried F049/F070 rows, and fire-on-fault arms for active T-C4 row, old T-C3 magic wording, false T-C3 met claim, missing revision record field, missing carried field, dropped row, and reverted status. K19c checks the multi-compile tool positive, baseline report validation, expected `T-C3=not met`, output equality, positive per-cycle allocation, persistent-state enumeration, Valgrind result or named skip, and mutated report fire-on-fault arms. K19d checks findings, docs, root, milestone, progress, workload, license, instruction-cost, buffer-release, and multi-compile policies positive with `rows=79`, `closure=3`, `F079` resolved, `F049`/`F070` carried, tiers=72 arcs=5, current 67 files, K19 arms present, and fire-on-fault arms.

## Pinned `tiers/talma_k18/` hashes

024adfd9d4990691375a1e777155c7173c207ff1f8087fb24e0bcf91025039bb  tiers/talma_k18/test/instruction_cost_policy.py
04f5873202583576e849a50b53c371def72cfb5bd297218c6dd849d94d4ac212  tiers/talma_k18/src/compiler.talma
08aa972477468bb7c37f41d7db1a7be039114d98d1b102fd5daa3b051402cfaf  tiers/talma_k18/PROPOSAL.md
0d6e358a6f1131944ec27c3f3e66c6fb053c6b520d5d7d82a293911ceedb79f1  tiers/talma_k18/BUFFER_RELEASE_PROPOSAL.md
14002f417f832f8512d62f38f6ff61f171bb16d6c6e577fb4d4fdbe500befa39  tiers/talma_k18/test/compiler_benchmark_policy.py
14821207c3d7d4e7c67abbf24e721c03d9744f9065ff3c98d225903284bd7c0c  tiers/talma_k18/test/dir_walk_extended.py
175a8f7da75c3519d5b77d202b1f9dc3358ead7fb3ebd653b1393ebf621330f0  tiers/talma_k18/test/k9_compiler_probe.talma
1eb4d1579b5f53ef2eb6b20289078c7ca96a498780e35c121c2b315f4e5b400f  tiers/talma_k18/test/f078_nested_let_control.talma
2095cef793a92166c7723194f04c15e3671875c6326acc1c69df24e6bd314381  tiers/talma_k18/lib/cmp/loader.talma
24ecd9edb3e0f7166452d7e894a578274fcb5cf71a2ab75f7d28d732191e51f4  tiers/talma_k18/test/change_policy.py
255bbd337edd1e207f447077fa3b15dccfcca102d4e0c3763398f88e065ddb39  tiers/talma_k18/lib/cmp/typecheck.talma
26aa77a2798e4f7a6718ccf8bc642f26bae161374c8828cafd19debcfee0f7bb  tiers/talma_k18/lib/cmp/types.talma
26c47fbd7dc27faea69afb2fddc5cb51c5ad7fd4278af2c68ada749481286c1d  tiers/talma_k18/test/f079_buffer_rebuild_drop.talma
31d32789e6f80b0a7158a4fce96636d0c287276fed0f8aa2484ebf294e81a325  tiers/talma_k18/test/buffer_release_policy.py
32a9fce1e4d9aec39a37159a834ba45a4349c191fdbfcfeb7ea16d80d01b4cca  tiers/talma_k18/lib/cmp/rc.talma
3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495  tiers/talma_k18/lib/cmp/emit.talma
3bc7005c616a9c26fe7bb7ffcd1c1ba1fce6c352f467a0f4638ac62ad9c8b6d0  tiers/talma_k18/COMPILER_BENCHMARK.md
3cd84fa9fe7e09054431463c148bcc4a74db1e1a375eeaddca0240d7f4c01492  tiers/talma_k18/INSTRUCTION_COST.md
3dcd420f985613709491ebf38ebb523c5e07c62ed48235b21de010539b698459  tiers/talma_k18/test/heap_attribution.py
3de57d2491339c20dc489814acc12d954484b0f1c8b233354e3e2c12604231df  tiers/talma_k18/check-step.sh
3fb7311e45ae6133a70ac016496a917ed5726e9d3c04f5148ff3fe98fe466072  tiers/talma_k18/lib/cmp/mono.talma
4262dc8f40ec063ca57a161891a6384a23035735b0c1d8566ea1eeddc1c2294b  tiers/talma_k18/test/f013_data_no_malloc.talma
468b19bdf960f231f0b3e78e866fa771a9d420f68e8c31ce87e6323969a3a79d  tiers/talma_k18/lib/cmp/bytes.talma
5e1da1510666ed9890383ee86a36ae296d360b6f6e380d46b91bcbe95dd24d6b  tiers/talma_k18/test/k13_byte_mask_probe.talma
612a667630f313856d15c487a824345c65a28f905dea58fbfef9f7bf6e1f586b  tiers/talma_k18/FREEZE_READINESS.md
62bba88316dc60c3f845a211d5efda7d70e00b94840ba1a1a38601bdf16ba24f  tiers/talma_k18/test/owned_diag_helper_param.talma
67cbd44726e18bf6cb5e5ad8dda58b8f13713c72901f1f328cf82f04531b74d6  tiers/talma_k18/lib/cmp/names.talma
6bcf5391a9a900040504bc102ccd0358bf80b40ff7c2c8dd5ea3a6eb82dde382  tiers/talma_k18/test/k11_inline_probe.talma
72e494cc40fd544a99a3e17861ba3b0fbc3c56a409b074df743ab899892e584e  tiers/talma_k18/test/license_policy.py
87687403025b3e3ac5c4ddd64b96ddd311d54f9d5fdbd211cda52c3919aa5ffb  tiers/talma_k18/lib/cmp/elab.talma
887c940544d964d54b6f2681ed5b81a43cd9c0a16615ab498ebaa2bdb7ccfbc9  tiers/talma_k18/test/closure_policy.py
89c905759889ee5ae598318a56404255c38ed57c83e9eb9e6f396a7ed478d032  tiers/talma_k18/BOTTLENECK_RESULTS.md
8e5b075dee0edb5f556f915637a143ef04f7d98e45e056f1ffbcabcf5e99fb45  tiers/talma_k18/test/f061_raw_ptr_field.talma
95343d36053adadc3495cf310b846873ad1b1d3e47544d81cda75d247fafd233  tiers/talma_k18/test/f020_literal_temp.talma
98d290f84152dc1d87b329639d62711c47cb657cf1517666492d95835a1438cd  tiers/talma_k18/test/ci_policy.py
9a608d6c45d4c6309b299af760d1ab14b6dade60f9945a165a97080f29c3eb82  tiers/talma_k18/test/k10_dir_walk_probe.talma
9f7e7d74ac5e7514088c960e5b2eea5a138822b12afa3b94982c2c9c9fc8ddcc  tiers/talma_k18/frozen.clif
a9155a381766b4603ae025eb25b99e3db3c9d1ba8c9d4b4b82547033d02674e2  tiers/talma_k18/lib/cmp/data.talma
ab562bf6fe13344ab83a760e2d19402d31aba74cb5f2f6c58e13f302a3b184c5  tiers/talma_k18/lib/cmp/unroll.talma
adda038e39e06643a5c50b05a1612bcedd439e1cb548fc4d07b8d0725f494ffb  tiers/talma_k18/test/f077_tuple_no_malloc.talma
b3a02f44389cf9c064b1da9ef29430fda448ca24d3f980f80772f87324246fca  tiers/talma_k18/test/f027_errcode_min.talma
b689fc6d5cc070b325d664c5d944540694f02414fef7be82c42dbc6b760d15f6  tiers/talma_k18/test/f045_tail_builder.talma
b8e9ee9f02b6f3234399ddc94cefc2b2ed4526fcd1481342c04e61828a1e565f  tiers/talma_k18/lib/cmp/diag.talma
b9ad35bb0228276d50e215500289646bd47588f24fe8b5ef9b01c7366bb79837  tiers/talma_k18/test/docs_policy.py
c07afbe94171061a25b3bbbd905c44036eff68aebf680de86d2b7ed6352d9a7e  tiers/talma_k18/test/workload_benchmark_policy.py
c27942f00e65b6d7c45cb82ea7bc63027189b692b988d26528df13470bac95a2  tiers/talma_k18/test/k14_select_probe.talma
c32e6858755e51a247c21e0b0d6f5d58759ff48a67b85d17e0fb344435aafd41  tiers/talma_k18/test/findings_policy.py
c9d0117d35fab18e22b32d44e8b66dbbf772dd2782d0cb9654759fbb11fb4109  tiers/talma_k18/test/k8_compiler_probe.talma
cb2939fdc8670217c7c5fb26de176ce1b063e078e984c3337e2027727afda542  tiers/talma_k18/test/k12_inline_probe.talma
cd1036eb307b7f32814fb2a00bc956b1e8d16c68b7cb76a47192c5192a70f4e5  tiers/talma_k18/test/f069_i64min.talma
d65d8d8c15b9f43ab612848ebd35273924baf98fc91db595912530fd97319657  tiers/talma_k18/test/bottleneck_policy.py
d8aab439d5ccb4bbaa2fcf979c22795e9bfe6c13d3f0d6ceaf60e402418d1ef6  tiers/talma_k18/lib/cmp/base.talma
d99e7dec8300091d3e31f8b50628093043430e2558c4007c182711ede4d4185f  tiers/talma_k18/test/perf_instructions.py
daea4ce88fdcf0be4d861ca9b3f13d9ddaa05dcd44e5ff5720990f3d5f03d711  tiers/talma_k18/lib/cmp/reuse.talma
db9215b9ae0c6c445a22b8d90fe46609b64f58dfbea9f8c7d91fadf0a739cc39  tiers/talma_k18/test/f079_buffer_rebuild_control.talma
df76655638ec16613b42f82f685f859f4d38c2f553b46629aff2580ff16e16d1  tiers/talma_k18/lib/cmp/lexer.talma
e1611976168aeb9aeaf445f269696085a162ad5f6a7663a8817f3168e9e563de  tiers/talma_k18/check-docs.sh
e82828668de3de69e453e57e8621380763816326d4279a863da69d2cb97d788a  tiers/talma_k18/lib/cmp/parser.talma
ecac8bdfea8f130a1f75d654e4fdbe7bcfc5b760de55d3d62b263cf88e5c9160  tiers/talma_k18/lib/cmp/prelude.talma
f33770776bcd14a75c81aa0a5f3b0327828526b17e53fd89d5b86da17f852da5  tiers/talma_k18/test/f078_stat_binding_drop.talma
f7b21a7691a1dca64084d0d6d5616166bf4e725084ed3c8a2f14dc80ec8164b3  tiers/talma_k18/lib/cmp/borrow.talma
f9688a0dc190985992ee4848d9c18686a4d45e30552680502187f33962e4a32b  tiers/talma_k18/test/milestone_policy.py

## talma_k20 candidate 1 growth release

The `talma_k20` tier with gate arms `K20a`, `K20b`, `K20c`, and `K20d` rotates `talma_k19` into retained `tiers/talma_k19/` (67 files, copy identity 67/67, 67 pinned sha256 rows; 73 previous retained tiers in the current map), keeps 71 files in `current/`, changes only `current/lib/cmp/base.talma` (sha256 `3debe14c04366f145c0a6e76e6a15d014eea64d79f6539926b8ec1e927dea667`) among `current/src/compiler.talma` and the 18 `current/lib/cmp/*.talma` modules under the base-only source allowlist, and adds `current/OWNERSHIP_RELEASE.md`, `current/test/k20_growth_ownership.talma`, `current/test/k20_growth_release.py`, and `current/test/k20_growth_policy.py` emitting `K20 GROWTH POLICY OK`. `current/frozen.clif` is 1351978 bytes sha256 `70eb1ee96fda0a0a91e873054e61e83e2ca1042e400f43440615a71e3ff39240`; immediate-parent fixed point holds `clif_A == clif_B == clif_C == current/frozen.clif`; inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1350580 bytes sha256 `8c97d3301c673a29e0fb4a1cc1f553385057e08ed91c7e837a5807ef11ce2e92` and `clif_B == clif_C == current/frozen.clif`. Candidate 1 frees old backing blocks in `bufGrow` and `listGrow`; audit finds 0 live-alias and 0 source-alias sites; parent k19 fails and child k20 passes the growth fixture; measured release is 9180 blocks and 3949664 bytes on identical source, 9183 blocks and 3950016 bytes on current source inside the candidate 1 bound; replacement T-C3 is not met and no target is marked met. `F049` and `F070` remain `carried`, `F079` remains resolved with `closure:3`, `rows=79` and `closure=3` are retained, `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced, no timing threshold is asserted, and no CI timing assertion is added.

K20 compiler benchmark regeneration: `current/COMPILER_BENCHMARK.md` records parent `tiers/talma_k14/frozen.clif` and child `current/frozen.clif` with `bash benchmarks/compiler/run.sh --parent-seed tiers/talma_k14/frozen.clif --out current/COMPILER_BENCHMARK.md`, one warm-up, N=9, same host/session, measured self-compile median 0.187995 s to 0.171137 s (`-8.97%`), peak RSS 118380 KiB to 113632 KiB (`-4.01%`), malloc 2478907 to 2468146 (`-0.43%`), free 55 to 9239 (`+16698.18%`), live 2478852 to 2458907 (`-0.80%`), requested bytes 88921992 to 88876856 (`-0.05%`). The record asserts no timing threshold and no CI timing assertion. The policy special-cases only `self-compile free` to accept the intended free-count increase; all other matched metrics keep the 10% relative-increase check, the child median stays below the parent, and all benchmark fault arms remain.

## talma_k21 output and source-buffer release

The current tier is `talma_k21`, the output and source-buffer release tier. It rotates `talma_k20` into retained `tiers/talma_k20/` (71 files, copy identity 71/71, 71 pinned sha256 rows; 74 previous retained tiers in the repository), keeps 73 files in `current/`, changes exactly `current/src/compiler.talma` (sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), `current/lib/cmp/loader.talma` (sha256 `51c799b8892ef4527003e32f2565bdfd23af02e031e5678c2189249ec71707cb`), and `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`) among the compiler source (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `src/compiler.talma`), the other 16 modules are byte-identical to `tiers/talma_k20/`), and adds `current/test/k21_release.py` and `current/test/k21_release_policy.py` (emitting `K21 RELEASE POLICY OK`) plus the k21 section of `current/OWNERSHIP_RELEASE.md`. `current/frozen.clif` is 1354548 bytes sha256 `46bb9c9e3afca28518aabe55370bd8fc77760d659fd7ef3b14dfc9f2bd1d04d3`; the immediate-parent fixed point from `tiers/talma_k20/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, while the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1353150 bytes sha256 `af1ee3d94e6d297a68bfd64040d8e151504734641a9a40c82ea5d020040b2585` and `clif_B == clif_C == current/frozen.clif`. The output buffer state cell and final backing block are released by `mlFreeOutputBuffer` after the terminal write, the final source buffers and loader source list are released by `mlFreeSourceBuffers`, and `readAllGo` frees each abandoned growth buffer. Child-minus-all-removed self-compile release is 26 blocks and 3735856 bytes, with output 2 blocks and 2097176 bytes and source-side 24 blocks and 1638680 bytes; self-compile interposer totals move from parent k20 `malloc=2468146 free=9239 live=2458907 requested_bytes=88876856 freed_requested_bytes=3952256 live_requested_bytes=84924600` to child k21 `malloc=2474395 free=9276 live=2465119 requested_bytes=89077216 freed_requested_bytes=7688592 live_requested_bytes=81388624`. Fixed-input multi-compile releases 5 blocks and 98416 bytes per cycle, output sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), Valgrind `63 errors from 5 contexts`, and `OUTCOME T-C3=not met`. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k21 self-compile median 0.185792 s to 0.171022 s (`-7.95%`) and `self-compile free` 55 to 9276 (`+16765.45%`) under the single `self-compile free` exemption. `F049` and `F070` remain `carried` with k21 evidence while preserving historical k1, k18, k19, and k20 text and source keys; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` are retained; `LICENSE POLICY OK`, `BUFFER RELEASE POLICY OK`, and `MULTI_COMPILE POLICY OK` are enforced; gate arms `K21a`, `K21b`, `K21c`, and `K21d` cover the increment; no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.


## talma_k22 compiler invalid-read triage and guard fix

The `talma_k22` tier is the compiler invalid-read triage and guard-fix tier. It rotates `talma_k21` into retained `tiers/talma_k21/` (73 files, copy identity 73/73, 73 pinned sha256 rows; the map holds 75 retained tiers), keeps 76 files in `current/`, changes 3 changed modules `current/lib/cmp/borrow.talma` (`79f89ee386247c37c47207117138ed595b6af113008c9ba187c2f702eaa5e83c`), `current/lib/cmp/rc.talma` (`7adca05907cb4bc85f6ce0a95c349927e7f1730d9f5766296ae07012492c0f2d`), and `current/lib/cmp/reuse.talma` (`4c12e60900233c938610f3a33ba58bb59954a4dba221887b68ddc63786235f56`) among 19 compiler source files (18 `current/lib/cmp/*.talma` modules including `base.talma`), leaves 15 unchanged `lib/cmp/*.talma` modules and `current/src/compiler.talma`, `current/lib/cmp/base.talma`, and `current/lib/cmp/loader.talma` unchanged from `tiers/talma_k21/`, and adds `current/INVALID_READ_TRIAGE.md`, `current/test/k22_valgrind_triage.py`, and `current/test/k22_valgrind_policy.py` emitting `K22 INVALID READ POLICY OK`; the triage runner emits `K22 VALGRIND TRIAGE OK`. `current/frozen.clif` is 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`; the immediate-parent fixed point from `tiers/talma_k21/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and the inherited active-pass pair from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. Before-failing parent k21 reports 30772 errors from 52 contexts on k21 source and 30811 errors from 52 contexts on k22 source, and 63 errors from 5 contexts on the fixed-input driver; child k22 reports `0 errors from 0 contexts` on both self-compile sources and the fixed-input driver, and the seven compiled probes are clean under `--leak-check=full`. The reverted-fix fault compiler reports 30811 errors from 52 contexts with `TVarNl` and `DataTypeNl` invalid reads and is rejected by the clean `0/0` pin. Output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) and `OUTCOME T-C3=not met` remains. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21 text and source keys plus k22 reproducer pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, and no target is marked met.

## talma_k23 live-heap classification and root-drop readiness

The `talma_k23` tier is the live-heap classification and root-drop readiness tier. It rotates `talma_k22` into retained `tiers/talma_k22/` (76 files, copy identity 76/76, 76 pinned sha256 rows; the repository holds 76 retained tiers), keeps 78 files in `current/`, leaves 0 changed compiler-source files versus `tiers/talma_k22/` (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`), unchanged seed `current/frozen.clif` 1357044 bytes sha256 `c0b3f578a6202ee106b91fcdeb2d6ff678107c10c85b5afc41d5d8c269bea1b0`, source sha256 `12b77b61f6995e46ec1acebaaf2e7afd9e27be43bfed39e1d8405b25914e15f7`), and adds `current/LIVE_HEAP_CLASSIFICATION.md` and `current/test/k23_heap_classification.py` emitting `K23 HEAP CLASSIFICATION OK` or `K23 HEAP CLASSIFICATION FAIL`. The immediate-parent fixed point from `tiers/talma_k22/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and the inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1355646 bytes sha256 `618418e0b82ec6b4251989e62ce64e30ad4c34954ac223e8f942ad2843706334` and `clif_B == clif_C == current/frozen.clif`. Fresh heap attribution records `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384` with 69 size classes and 168 caller symbols, `unknown_blocks=0 unknown_bytes=0`, `t_c3_required_frees=2468148`, and `t_c4_infeasible=ok`; `current/LIVE_HEAP_CLASSIFICATION.md` classifies 377239 ADT blocks / 14857960 ADT bytes and 2091909 non-constructor blocks / 66658424 non-constructor bytes across 12 families and makes no source, seed, or release change. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21/k22 text plus k23 classification pointers, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `OUTCOME T-C3=not met` remains, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K23a`, `K23b`, `K23c`, and `K23d` cover the increment.

The `talma_k24` tier is the `vt_tables` raw-record release and candidate 2 slice 2 deferral tier. It rotates `talma_k23` into retained `tiers/talma_k23/` (78 files, copy identity 78/78, 78 pinned sha256 rows; the repository holds 77 retained tiers), keeps 80 files in `current/`, changes 2 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)): `current/lib/cmp/types.talma` (sha256 `1056bc17f8cf2500d7be0072ffb3344acbddd1c1f4b757d9309ecad628ccae16`) and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`), leaves 17 `current/lib/cmp/*.talma` modules byte-identical to `tiers/talma_k23/`, and adds `current/test/k24_release.py` (emitting `K24 RELEASE OK`) and `current/test/k24_release_policy.py` (emitting `K24 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1358090 bytes sha256 `7462c374b592b36a32a32426a4bacf1e2bae3eb7a3060c4ffa7b3f726aee1cf1`; immediate-parent fixed point from `tiers/talma_k23/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1356692 bytes sha256 `a817571dc7029dbf1020e0d3d21680c7f650cb6a0243a8cba1b56162ff91b7ee`. The `vt_tables` release reduces `D$$cmp_2ftypes$$vEntry` from 55 blocks / 3080 bytes to 0 blocks / 0 bytes; parent self-compile heap attribution is `malloc=2478444 free=9296 live=2469148 requested_bytes=89205616 freed_requested_bytes=7689232 live_requested_bytes=81516384`, child is `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864 freed_requested_bytes=7692632 live_requested_bytes=81596232`, and isolated release is 55 blocks / 3080 bytes with cross-pairs x1 2478444/9351/2469093 and x2 2480936/9299/2471637. Fault compilers for removed free, double free, and free before emit fail as expected; child Valgrind `--leak-check=no` reports `0 errors from 0 contexts`, the k14 probe parent pin retains `21 errors from 5 contexts`, and the k22 reverted-fix comparison retains `30811 errors from 52 contexts`. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) is explicitly deferred with rationale, owner long-lived compiler ownership, cleanup, and memory safety objective, trigger a bounded charter that introduces compiler-side transient-builder escape analysis or an explicit raw owner-handle contract, and remaining-debt note that non-escaping transient builders remain unreleased and candidate 2 is not closed; candidate 3 root-drop implementation has not started. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k24 self-compile median 0.189606 s to 0.172033 s (`-9.27%`), `self-compile free` 55 to 9354 (`+16907.27%`) under the single `self-compile free` exemption, and no non-free metric above 10%. Fixed-input output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) with `OUTCOME T-C3=not met`. `F049` and `F070` remain `carried` with historical k1/k18/k19/k20/k21/k22/k23/k24 text and deferral pointer, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure=3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K24a`, `K24b`, `K24c`, and `K24d` cover the increment.

The `talma_k25` tier is the borrow-signature table pass-lifetime release tier. It rotates `talma_k24` into retained `tiers/talma_k24/` (80 files, copy identity 80/80, 80 pinned sha256 rows; the repository holds 78 retained tiers), keeps 82 files in `current/`, changes 2 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules (17 others plus `base.talma`; 19 compiler source files with `current/src/compiler.talma`)): `current/lib/cmp/borrow.talma` (sha256 `819f544af6dd7714d5ac56a7f0490a75500c0dd4d99cac1d5a1eabf2ad6fac9a`) adds the raw `free` extern, exports `freeBorrowSigs`, adds `freeBorrowSigs`/`freeBorrowSigsGo` that free each entry's nonzero mask pointer and then the entry tuple cell, and frees the `arr` sort pointer array inside `sortBorrowSigs` after `sigArrToList` returns, and `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) calls `freeBorrowSigs borrows` once in `captureRewriteDefns` after `crwDefns` returns `newDefns` and before returning the program; leaves 16 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma` byte-identical to `tiers/talma_k24/`, and adds `current/test/k25_release.py` (emitting `K25 RELEASE OK`) and `current/test/k25_release_policy.py` (emitting `K25 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359508 bytes sha256 `a621f4bcf11fc5958e495d5e4cf9dc56e0ae54415c826815640b8964e4762b90`; immediate-parent fixed point from `tiers/talma_k24/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358110 bytes sha256 `23dcf2ed27a6fbc4694690b6b6fe2f4a605cdd8284df1366add0dfc6c5befd85`. The release reduces `borrow_reuse_tables` to 0 blocks / 0 bytes: parent k24 self-compile heap totals are `malloc=2480936 free=9354 live=2471582 requested_bytes=89288864 freed_requested_bytes=7692632 live_requested_bytes=81596232` with rows `borrowSigEntry` 1221/39072, `buildBorrowSigsZero` 1131/30184, and `sortBorrowSigs` 1/9768; child k25 self-compile heap totals are `malloc=2484236 free=11714 live=2472522 requested_bytes=89395592 freed_requested_bytes=7771896 live_requested_bytes=81623696` with all three caller rows 0 blocks / 0 bytes; isolated parent-source release is 2353/79024 and current-source release is 2357/79136. Cross-pairs are x1 `malloc=2480936 free=11707 live=2469229 requested_bytes=89288864 freed_requested_bytes=7771656 live_requested_bytes=81517208` with zero borrow rows and x2 `malloc=2484236 free=9357 live=2474879 requested_bytes=89395592 freed_requested_bytes=7692760 live_requested_bytes=81702832` with rows `borrowSigEntry` 1223/39136, `buildBorrowSigsZero` 1133/30216, and `sortBorrowSigs` 1/9784. The isolated good-versus-fault moved-release delta is 2356/69352 (entry tuples and masks) and the removed sort-array free delta is 1/9784, summing to 2357/79136. Fixed-input multi-compile releases 48 blocks / 1432 bytes per cycle (29 entries / 928 bytes, 18 masks / 272 bytes, 1 sort array / 232 bytes; 21 source probe definitions plus 8 injected prelude definitions); the removed-release fault delta is 47 / 1200 and the removed-sort-array fault delta is 1 / 232. Fault compilers for removed release, removed sort-array free, double free, and free before last read fail as expected; the free-before-read Valgrind pin is 281822 errors from 100 contexts. Child k25 self-compile and child fixed-input Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs inside `captureRewriteDefns` before the existing `talma_mc_cycle` mark so the pre-cleanup snapshot observes it, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k25 self-compile median 0.196529 s to 0.179630 s (`-8.60%`), `self-compile free` 55 to 11714 (`+21198.18%`) under the single `self-compile free` exemption, and no non-free metric above 10%. The open `raw_buf_list` debt remains: the two `listNew` list backings contain stale element pointers after the entry tuples are freed, no code reads them, owner is the `raw_buf_list` process-lifetime owner contract, and trigger is a later raw-buffer/list owner tier. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note recorded in `current/OWNERSHIP_RELEASE.md`; candidate 2 is not closed and candidate 3 root-drop implementation has not started. Fixed-input output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) with `OUTCOME T-C3=not met`; `F049` and `F070` remain `carried` with historical k1 and k18 through k25 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K25a`, `K25b`, `K25c`, and `K25d` cover the increment.


The `talma_k26` tier is the borrow-signature list backing and state release tier. It rotates `talma_k25` into retained `tiers/talma_k25/` (82 files, copy identity 82/82, 82 pinned sha256 rows; the repository holds 79 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `borrow.talma`, and `current/src/compiler.talma`): `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`) frees the original borrow-signature list backing block and state cell in `sortBorrowSigs` after `sigArrToList` returns and the returned list backing block and state cell in `freeBorrowSigs` after the entry and mask walk; `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`) and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k25/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k26_release.py` (emitting `K26 RELEASE OK`) and `current/test/k26_release_policy.py` (emitting `K26 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359822 bytes sha256 `eb39e50159712b304eb1eaddb7dac7554f21609618f7668c7877d413a16a21ed`; immediate-parent fixed point from `tiers/talma_k25/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358424 bytes sha256 `fbfbd1d699c7b954f92f3dce0718dafdfc300201eb0f5a878568e689238db861`. Parent k25 self-compile heap totals are `malloc=2484236 free=11714 live=2472522 requested_bytes=89395592 freed_requested_bytes=7771896 live_requested_bytes=81623696` with rows `listNew` 193455/5749512 and `listGrow` 7365/2074176; child k26 self-compile heap totals are `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544 freed_requested_bytes=7798112 live_requested_bytes=81628432` with rows `listNew` 193544/5742432 and `listGrow` 7364/2057792. Cross-pairs are x1 `malloc=2484236 free=11718 live=2472518 requested_bytes=89395592 freed_requested_bytes=7798112 live_requested_bytes=81597480` with rows 193452/5739680 and 7364/2057792 and x2 `malloc=2485215 free=11714 live=2473501 requested_bytes=89426544 freed_requested_bytes=7771896 live_requested_bytes=81654648` with rows 193547/5752264 and 7365/2074176. The isolated parent-source release and current-source release are both 4/26216; the three isolated good-versus-fault deltas are 4/26216 removed all, 2/16408 removed original, and 2/9808 removed returned; the two borrow-signature list backings and state cells no longer carry stale element pointers, and all three borrow caller rows remain at 0 blocks / 0 bytes. Fixed-input multi-compile releases 4 blocks / 536 bytes per cycle (listGrow 1/256, listNew 3/280 for 29 entries) with fault deltas 4/536 removed all, 2/280 removed original, and 2/256 removed returned, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`, and `OUTCOME T-C3=not met`. Fault compilers for removed all list frees, removed original free, removed returned free, double free, and free before last read fail as expected; the free-before-read Valgrind pin is 2446 errors from 3 contexts, the double-free fault reports 1/1, child k26 self-compile and child fixed-input Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs inside `captureRewriteDefns` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The remaining `raw_buf_list` debt stays open with owner the `raw_buf_list` process-lifetime owner contract and trigger a later raw-buffer/list owner tier. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k26 self-compile median 0.193663 s to 0.177332 s (`-8.43%`), peak RSS 118652 KiB to 113676 KiB, malloc 2496024 to 2485215, `self-compile free` 55 to 11718 (`+21205.45%`) under the single `self-compile free` exemption, live 2495969 to 2473497, and requested bytes 89471344 to 89426544, with no non-free metric above 10%; no compiler pass or translation rule changed. `F049` and `F070` remain `carried` with historical k1 and k18 through k26 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K26a`, `K26b`, `K26c`, and `K26d` cover the increment.

The `talma_k27` tier is the `readAll` result-tuple release tier. It rotates `talma_k26` into retained `tiers/talma_k26/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 80 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `23810542ddb1fe44be436d872a2f316c81799e6df2989d71039fb587e99dffa7`) frees the caller-owned raw 2-tuple result cell returned by `readAll` at `mlTryReadZ` and the stdin branch of `mlLoadProgram` after copying its scalar fields, and documents the caller-owns-return contract at both sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k26/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k27_release.py` (emitting `K27 RELEASE OK`) and `current/test/k27_release_policy.py` (emitting `K27 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1359982 bytes sha256 `7c007372cd79f3f5692a1b8d386462bd8f4225240fdffe7cf45206d71bf7d56c`; immediate-parent fixed point from `tiers/talma_k26/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358584 bytes sha256 `f64b5b742e90f93144fa2711b21f0d31ab41414d42b0ff7fecbbfa30704bab5e`. Parent k26 self-compile heap totals are `malloc=2485215 free=11718 live=2473497 requested_bytes=89426544 freed_requested_bytes=7798112 live_requested_bytes=81628432` with row `readAllGo` 19/304; child k27 self-compile heap totals are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584 freed_requested_bytes=7798448 live_requested_bytes=81672136` with `readAllGo` row 0/0. Cross-pairs are x1 `malloc=2485215 free=11737 live=2473478 requested_bytes=89426544 freed_requested_bytes=7798416 live_requested_bytes=81628128` with row 0/0 and x2 `malloc=2486446 free=11719 live=2474727 requested_bytes=89470584 freed_requested_bytes=7798144 live_requested_bytes=81672440` with row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304), and the isolated good-versus-fault deltas are 19/304 removed all, 19/304 removed file, and 0/0 removed stdin; the k26 `source_output_released` row `D$$cmp_2fbase$$readAllGo` 19/304 moves to 0 blocks / 0 bytes and family `source_output_released` moves to 0 blocks / 0 bytes. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault deltas 1/16 removed all, 1/16 removed file, and 0/0 removed stdin, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`. The stdin arm uses the good child compiler with `current/test/k14_select_probe.talma` on stdin and records stdin output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) with good-versus-fault output equality; the stdin `readAllGo` row is 0/0 for good, 1/16 for removed stdin, 1/16 for removed all, and 0/0 for removed file, with good-minus-fault delta 1/16 for removed stdin. Fault compilers for removed all frees, removed file-site free, removed stdin-site free, double free, and free before last read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/4, child k27 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the file-site release is exercised by the fixed input and the stdin site is covered by a separate stdin arm; no post-cleanup snapshot is added and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The benchmark host-row follow-up is fixed in k27: `benchmarks/compiler/run.sh` measures `/proc/loadavg` and `/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq` with `/proc/cpuinfo` `cpu MHz` fallback and emits both rows in the run that writes the record, with no manual post-edit; `current/COMPILER_BENCHMARK.md` was regenerated by the runner and the four host-row fault arms are covered by K27d; no finding row change is made. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k27 self-compile median 0.189790 s to 0.171655 s (`-9.56%`), peak RSS 119764 KiB to 114972 KiB, malloc 2497257 to 2486446, `self-compile free` 55 to 11738 (`+21241.82%`) under the single `self-compile free` exemption, live 2497202 to 2474708, and requested bytes 89515384 to 89470584, with no non-free metric above 10%; no compiler pass or translation rule changed. Remaining open debt: `transmutes` list and `ctNameCell` tuples, `loader_records` including `mlTryReadZ` 3-tuples and loader module/context records, the rest of `raw_buf_list`, the `vt` list, `raw_tuple_scratch`, `other_raw`, residual source buffer and other tuples, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. `F049` and `F070` remain `carried` with historical k1 and k18 through k27 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K27a`, `K27b`, `K27c`, and `K27d` cover the increment.

The `talma_k28` tier is the `mlTryReadZ` result-tuple release tier. It rotates `talma_k27` into retained `tiers/talma_k27/` (86 files, copy identity 86/86, 86 pinned sha256 rows; the repository holds 81 retained tiers), keeps 88 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`) frees the caller-owned raw 3-tuple `(found, len, src)` returned by `mlTryReadZ` at both consumer paths, freeing failed candidate tuples in `mlSearchRoots` before recursing and the successful or final tuple in `mlLoadModule` after copying `len` and `src` and before later use, with comments documenting the caller-owns-return contract at the definition and both consumer sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k27/`, the other 16 `current/lib/cmp/*.talma` modules are unchanged, and the tier adds `current/test/k28_release.py` (emitting `K28 RELEASE OK`) and `current/test/k28_release_policy.py` (emitting `K28 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, and `current/COMPILER_BENCHMARK.md`. `current/frozen.clif` is 1360245 bytes sha256 `fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`; immediate-parent fixed point from `tiers/talma_k27/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358847 bytes sha256 `b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5`. Parent k27 self-compile heap totals are `malloc=2486446 free=11738 live=2474708 requested_bytes=89470584 freed_requested_bytes=7798448 live_requested_bytes=81672136` with row `mlTryReadZ` 37/888 and `mlLoadProgram` 1/32; child k28 self-compile heap totals are `malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216` with `mlTryReadZ` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2486446 free=11775 live=2474671 requested_bytes=89470584 freed_requested_bytes=7799336 live_requested_bytes=81671248` with row 0/0 and x2 `malloc=2488148 free=11740 live=2476408 requested_bytes=89532712 freed_requested_bytes=7798608 live_requested_bytes=81734104` with row 37/888. The isolated parent-source release and current-source release are both 37 blocks / 888 bytes (compact 37/888); isolated good-versus-fault deltas are 37/888 removed all, 19/456 removed success-path, and 18/432 removed failed-path; the k27 `loader_records` row `D$$cmp_2floader$$mlTryReadZ` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuple remains 1/32 open debt. Fixed-input multi-compile releases 1 block / 24 bytes per cycle (compact 1/24) with fault deltas 1/24 removed all, 1/24 removed success-path, and 0/0 removed failed-path, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, `series_identical=yes`. The stdin control uses the good child compiler with `current/test/k14_select_probe.talma` on stdin and records stdin output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) with good-versus-fault output equality; stdin `mlTryReadZ` rows are 0/0 good and 0/0 for all faults with delta 0/0, `readAllGo` is 0/0, and stdin is a control only because the stdin path does not call `mlTryReadZ`. Fault compilers for removed all frees, removed success-path free, removed failed-path free, double free, and free before last read fail as expected; double-free Valgrind pin is 19/2, free-before-read Valgrind pin is 38/6, child k28 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, k14 probe parent pin retains 21 errors from 5 contexts, and k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in the loader before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k28 self-compile median 0.188849 s to 0.172731 s (`-8.53%`), peak RSS 118652 KiB to 114784 KiB, malloc 2498963 to 2488148, `self-compile free` 55 to 11777 (`+21312.73%`) under the single `self-compile free` exemption, live 2498908 to 2476371, and requested bytes 89577512 to 89532712, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. Remaining open debt: `transmutes` list and `ctNameCell` tuples, `mlLoadProgram` 4-tuples, `mlAlloc` records, `mlPair` tuples, `mlLoadModule` return records, other loader records, the rest of `raw_buf_list`, the `vt` list, `raw_tuple_scratch`, `other_raw`, and all ADT families; owner is the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract, and trigger is a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started. `F049` and `F070` remain `carried` with historical k1 and k18 through k28 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K28a`, `K28b`, `K28c`, and `K28d` cover the increment. `OUTCOME T-C3=not met`.

The `talma_k29` tier is the gate-cost reduction tier. It rotates `talma_k28` into retained `tiers/talma_k28/` (88 files, copy identity 88/88, 88 pinned sha256 rows; the repository holds 82 retained tiers), keeps 90 files in `current/`, and leaves 0 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `399d9410b34a5ae97f1ad5f076f7156ab4d5ce22a520b95bf7cb06630826d728`), `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) stay byte-identical to `tiers/talma_k28/`, `current/frozen.clif` is unchanged seed 1360245 bytes sha256 `fd4a916d80b6fa51bae5625698743f6c737dd699ac81cf5d600ceebe77cc6cf7`, immediate-parent fixed point from `tiers/talma_k28/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358847 bytes sha256 `b5742dddee6f0b4306549d1ff7815770286654c8e09fd275f1a0b7bc05779dd5`. The tier adds `current/GATE_COST.md` (timing record only, with instrument and conditions) and `current/test/k29_gate_cost_policy.py` (emitting `GATE COST POLICY OK`), and adds gate arms `K29a`, `K29b`, `K29c`, and `K29d`. The gate-cost mechanisms are `warm assembler target reuse` for O5b with scratch manifest provenance, a `bounded parallel release-runner group` for K24c, K25c, and K26c with deterministic output replay and child failure propagation, a `validated heap and multi-compile cache` with input-hash keys and sidecar report digest validation, and `immutable-report Valgrind pin reuse` verified by immutable tier and input hashes. In this tier no compiler pass or translation rule changed, `current/COMPILER_BENCHMARK.md` is unchanged, no new benchmark record or fixed input is added, no timing threshold is asserted, and no CI timing assertion is added. `F049` and `F070` remain `carried` with a k29 no-release statement, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, candidate 2 slice 2 stays deferred, and candidate 3 root-drop implementation has not started. `OUTCOME T-C3=not met`.

The `talma_k30` tier is the `mlLoadModule` label-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k29` into retained `tiers/talma_k29/` (90 files, copy identity 90/90, 90 pinned sha256 rows; the repository holds 83 retained tiers), keeps 92 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `b8ad2a3a047a673fd3c1f300e10d84a2dd468af97c97b28ae7b73917bb6b394d`) frees the caller-frame raw 2-tuple `lab` in `mlLoadModule` once after copying `labelP` and `labelL` and before `mlDiagSet` and later uses, with the caller-owned module record and frame-owned label tuple contract documented at the definition and release point; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k29/`, and the tier adds `current/test/k30_release.py` (emitting `K30 RELEASE OK`) and `current/test/k30_release_policy.py` (emitting `K30 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360269 bytes sha256 `0377f484e39e1a63289ab154d7a7d794a2f2ad3d9d701fad63ede8b9efa0ca75`; immediate-parent fixed point from `tiers/talma_k29/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358871 bytes sha256 `f414c481c329734b1212c1f164736141a07094ccb5de94064d1a0a03ac8b0628`. Parent k29 self-compile heap totals are `malloc=2488148 free=11777 live=2476371 requested_bytes=89532712 freed_requested_bytes=7799496 live_requested_bytes=81733216` with row `mlLoadModule` 19/304 and `mlLoadProgram` 1/32; child k30 self-compile heap totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with `mlLoadModule` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2488148 free=11796 live=2476352 requested_bytes=89532712 freed_requested_bytes=7799800 live_requested_bytes=81732912` with `mlLoadModule` row 0/0 and x2 `malloc=2489044 free=11777 live=2477267 requested_bytes=89567160 freed_requested_bytes=7799496 live_requested_bytes=81767664` with `mlLoadModule` row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304); isolated good-versus-fault deltas are 19/304 removed all, 1/16 removed direct-root only (1 block / 16 bytes), and 18/288 removed searched/import only (18 blocks / 288 bytes); the k29 `loader_records` row `D$$cmp_2floader$$mlLoadModule` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuples remain 1/32 and `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, other loader records, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault deltas 1/16 removed all, 1/16 removed direct-root, and 0/0 removed searched/import, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, `mlLoadModule` rows 0/0 for good and all faults, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call `mlLoadModule`. Fault compilers for removed all frees, removed direct-root free only, removed searched/import free only, double free, and free before read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/6, child k30 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k30 self-compile median 0.188042 s to 0.170889 s (`-9.12%`), peak RSS 118652 KiB to 114720 KiB, malloc 2499860 to 2489044, `self-compile free` 55 to 11796 (`+21347.27%`) under the single `self-compile free` exemption, live 2499805 to 2477248, and requested bytes 89611960 to 89567160, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k30 gate-cost reduction adds a `bounded parallel doc-policy group` for K8d through K10d and K11d through K14d with deterministic output replay, child failure propagation, and fault counts carried through files, plus a `concurrency-safe policy cache`; the inherited k29 mechanisms remain intact (`warm assembler target reuse`, bounded K21c-K23c and K24c-K26c groups, validated heap and multi-compile cache, and immutable-report Valgrind pin reuse), and `current/GATE_COST.md` records the k30 timing arithmetic without a timing threshold. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k30 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K30a`, `K30b`, `K30c`, and `K30d` cover the increment. `OUTCOME T-C3=not met`.

The `talma_k31` tier is the `mlEncodeId` result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k30` into retained `tiers/talma_k30/` (92 files, copy identity 92/92, 92 pinned sha256 rows; the repository holds 84 retained tiers), keeps 94 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `a036436732513d8837cf94bd3b76a8d60c825c505925991ebf66f12efa0b8835`) frees the caller-owned raw 2-tuple `enc` returned by `mlEncodeId` at its single call site in `mlLoadModule`, after copying `encP` and `encL` and before `mlModNew` and later uses, with the caller-owns-return contract documented at the definition and call site; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k30/`, and the tier adds `current/test/k31_release.py` (emitting `K31 RELEASE OK`) and `current/test/k31_release_policy.py` (emitting `K31 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360293 bytes sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`; immediate-parent fixed point from `tiers/talma_k30/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1358895 bytes sha256 `e22caa171cd708c1643c7117445a5e94f73ded8fabc42738b29d523c00781bfd`. Parent k30 self-compile heap totals are `malloc=2489044 free=11796 live=2477248 requested_bytes=89567160 freed_requested_bytes=7799800 live_requested_bytes=81767360` with row `mlEncodeId` 19/304 and `mlLoadProgram` 1/32; child k31 self-compile heap totals are `malloc=2489876 free=11815 live=2478061 requested_bytes=89598240 freed_requested_bytes=7800104 live_requested_bytes=81798136` with `mlEncodeId` row 0/0 and `mlLoadProgram` 1/32. Cross-pairs are x1 `malloc=2489044 free=11815 live=2477229 requested_bytes=89567160 freed_requested_bytes=7800104 live_requested_bytes=81767056` with `mlEncodeId` row 0/0 and x2 `malloc=2489876 free=11796 live=2478080 requested_bytes=89598240 freed_requested_bytes=7799800 live_requested_bytes=81798440` with `mlEncodeId` row 19/304. The isolated parent-source release and current-source release are both 19 blocks / 304 bytes (compact 19/304); isolated good-versus-fault delta is 19/304 removed all (19 blocks / 304 bytes); the k30 `loader_records` row `D$$cmp_2floader$$mlEncodeId` moves to 0 blocks / 0 bytes, while `mlLoadProgram` 4-tuples remain 1/32 and `mlAlloc` records, `mlPair` tuples, `mlLoadModule` module records, `mlFinishRoot`, `mlCollectDefnEntry`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 1 block / 16 bytes per cycle (compact 1/16) with fault delta 1/16 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, `mlEncodeId` rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call `mlLoadModule` or `mlEncodeId`. Fault compilers for removed all frees, double free, and free before read fail as expected; the double-free Valgrind pin is 19/2, the free-before-read Valgrind pin is 38/6, child k31 self-compile, child fixed-input, and child stdin Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed input; the release occurs in `mlLoadModule` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and no claim is made for data-bearing or multi-module fixed inputs beyond self-compile. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k31 self-compile median 0.189392 s to 0.174710 s (`-7.75%`), peak RSS 118652 KiB to 114872 KiB, malloc 2500693 to 2489876, `self-compile free` 55 to 11815 (`+21381.82%`) under the single `self-compile free` exemption, live 2500638 to 2478061, and requested bytes 89643040 to 89598240, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k31 gate-cost reduction adds a bounded parallel release-runner group for K27c, K28c, K30c, and K31c after the K24c-K26c group using immutable K26 report pins and file-propagated fault counts, while the inherited k29 and k30 mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k31 timing arithmetic without a timing threshold. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k31 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and gate arms `K31a`, `K31b`, `K31c`, and `K31d` cover the increment. `OUTCOME T-C3=not met`.

The `talma_k32` tier rotates `talma_k31` into retained `tiers/talma_k31/` (94 files, copy identity 94/94, 94 pinned sha256 rows; 85 retained tiers), keeps 96 files in `current/`, changes only `current/lib/cmp/loader.talma` (sha256 `fd25cdcac6cb54ecaf0269a52d82d7be95f133a0db750f2d54aabd2c197cf071`), and adds `current/test/k32_release.py` and `current/test/k32_release_policy.py`. `current/frozen.clif` is 1360608 bytes sha256 `ab236f009a97eebc7e62c9f862eaf0c0b86f15e99ea777b3f9a4d00314e63559`; gate arms `K32a`, `K32b`, `K32c`, and `K32d` cover rotation, policy, release, and docs/root checks. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `OUTCOME T-C3=not met`, no target is marked met, no timing threshold is asserted, and no CI timing assertion is added.

The `talma_k33` tier is the loader name-extractor result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k32` into retained `tiers/talma_k32/` (96 files, copy identity 96/96, 96 pinned sha256 rows; the repository holds 86 retained tiers), keeps 98 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `baff08bb00dbdd5234fdf723279d479ecc1a631412ef935c1d69a2beabfca171`) frees the caller-owned raw result tuples returned by `mlDefnName` (4-tuple), `mlBytesName` (4-tuple), and `mlDataTypeName` (5-tuple) at their six loader call sites in `mlCollectDefnEntry`, `mlCollectBytesEntry`, `mlCollectDataEntry`, `mlRewriteDefnForm`, `mlRewriteDataForm`, and `mlRewriteBytesForm`, with caller-owns-return contract comments at all three definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k32/`, and the tier adds `current/test/k33_release.py` (emitting `K33 RELEASE OK`) and `current/test/k33_release_policy.py` (emitting `K33 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1360923 bytes sha256 `dd5cc615b592edc0e826b20eaf88806ed5b957daf7ce08a9df2929fbf59dd6a1`; immediate-parent fixed point from `tiers/talma_k32/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359525 bytes sha256 `869c967e9d049e5cacd4474e5db21e6903dd518612bf7dab479841a65fbe46b3`. Parent k32 self-compile heap totals are `malloc=2491833 free=13219 live=2478614 requested_bytes=89667112 freed_requested_bytes=7822584 live_requested_bytes=81844528` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880, and `mlLoadProgram` 1/32; child k33 totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2491833 free=15915 live=2475918 requested_bytes=89667112 freed_requested_bytes=7909032 live_requested_bytes=81758080` with rows 0/0, and x2 is `malloc=2495803 free=13217 live=2482586 requested_bytes=89810064 freed_requested_bytes=7822520 live_requested_bytes=81987544` with rows `mlDefnName` 1946/62272, `mlBytesName` 728/23296, `mlDataTypeName` 22/880. The isolated good-versus-fault delta on the same current source is 2696 blocks / 86448 bytes (compact 2696/86448) for removed all, with per-site splits 973/31136 each for `removed_defn_collect` and `removed_defn_rewrite`, 364/11648 each for `removed_bytes_collect` and `removed_bytes_rewrite`, and 11/440 each for `removed_data_collect` and `removed_data_rewrite`; no other caller row changes and each fault emits current CLIF equal to the good child. The k32 `loader_records` rows `D$$cmp_2floader$$mlDefnName` 1946/62272, `D$$cmp_2floader$$mlBytesName` 728/23296, and `D$$cmp_2floader$$mlDataTypeName` 22/880 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier; stale element pointers remain in the open `raw_buf_list` allocations. Fixed-input multi-compile releases 44 blocks / 1408 bytes per cycle (compact 44/1408) with fault delta 44/1408 removed all, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 68/2208, removed_defn_collect 31/992, removed_defn_rewrite 31/992, removed_bytes_collect 1/32, removed_bytes_rewrite 1/32, removed_data_collect 2/80, and removed_data_rewrite 2/80, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the name extractors. Fault compilers for removed all frees, the six per-site removals, double free, and free before read fail as expected; the double-free Valgrind pin is 364/1, the free-before-read Valgrind pin is 1456/4, child k33 self-compile, child fixed-input, child stdin, and child k9 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; the data-bearing k9 arm covers the extractor sites for a single file compile, the release occurs in `mlLoadProgram` during `mlCollectLocalMappings` or `mlRewriteAllModules` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added (the existing snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`), and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 arm. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k33 self-compile median 0.194420 s to 0.175729 s (`-9.61%`), peak RSS 119164 KiB to 114952 KiB, malloc 2506630 to 2495803, `self-compile free` 55 to 15913 (`+28832.73%`) under the single `self-compile free` exemption, live 2506575 to 2479890, and requested bytes 89854864 to 89810064, with no non-free metric above 10%; runner-emitted host rows are present with no manual post-edit, and no compiler pass or translation rule changed. The k33 gate-cost section adds K33c to the bounded parallel release-runner group after the K24c-K26c group alongside K27c, K28c, K30c, K31c, and K32c with per-runner output paths and file-propagated fault counts, while inherited mechanisms remain intact (`warm assembler target reuse`, `bounded parallel release-runner group`, `validated heap and multi-compile cache`, `immutable-report Valgrind pin reuse`, `bounded parallel doc-policy group`, and `concurrency-safe policy cache`); `current/GATE_COST.md` records the k33 timing arithmetic without a timing threshold. Gate arms `K33a`, `K33b`, `K33c`, and `K33d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k33 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k34` tier is the loader rewrite-parameter result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k33` into retained `tiers/talma_k33/` (98 files, copy identity 98/98, 98 pinned sha256 rows; the repository holds 87 retained tiers), keeps 100 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `07b2e9e0268e37a409c5ec8db2f1898ed47aacadd22e22061c7ffb38ea59261c`) frees the caller-owned raw 2-tuple result cells returned by `mlRewriteParamsGo` and `mlRewriteParams` at their five consumer sites, with caller-owns-return contract comments at both definitions and all five sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k33/`, and the tier adds `current/test/k34_release.py` (emitting `K34 RELEASE OK`) and `current/test/k34_release_policy.py` (emitting `K34 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361279 bytes sha256 `41c2a46deb0cf5611dd7b6acf0a26aef0a63f82ce725c2d879d41e4fd13b4623`; immediate-parent fixed point from `tiers/talma_k33/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1359881 bytes sha256 `63e8a2cd3f91d912ca216842ba453f56cfa00eaa65d23b2f1c49e7f6d13c1259`. Parent k33 self-compile heap totals are `malloc=2495803 free=15913 live=2479890 requested_bytes=89810064 freed_requested_bytes=7908968 live_requested_bytes=81901096` with rows `mlRewriteParamsGo` 997/15952, `mlRewriteParams` 997/15952, and `mlLoadProgram` 1/32; child k34 totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with both rows 0/0 and `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2495803 free=17907 live=2477896 requested_bytes=89810064 freed_requested_bytes=7940872 live_requested_bytes=81869192` with rows 0/0 and 1/32, and x2 is `malloc=2499060 free=15913 live=2483147 requested_bytes=89927824 freed_requested_bytes=7908968 live_requested_bytes=82018856` with rows 997/15952 and 1/32. The isolated good-versus-fault delta on the same current source is 1994 blocks / 31904 bytes (compact 1994/31904) for removed all, with per-site splits removed_go 997/15952, removed_wrapper_fnrec 1/16, removed_wrapper_defn 973/15568, removed_wrapper_extern 23/368, and removed_wrapper_fn 0/0 on self-compile, exercised by the k11 inline probe at 1/16; no other caller row changes and each fault emits current CLIF equal to the good child. The k33 `loader_records` rows `D$$cmp_2floader$$mlRewriteParamsGo` 997/15952 and `D$$cmp_2floader$$mlRewriteParams` 997/15952 move to 0 blocks / 0 bytes; `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, `mlFinishRoot`, `mlMergeExternForm`, other `loader_records`, the rest of `raw_buf_list` with stale element pointers, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 48 blocks / 768 bytes per cycle (compact 48/768) with per-site fault deltas removed_all 48/768, removed_go 24/384, removed_wrapper_fn 0/0, removed_wrapper_fnrec 0/0, removed_wrapper_defn 21/336, and removed_wrapper_extern 3/48, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 78/1248, removed_go 39/624, removed_wrapper_defn 31/496, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fn and removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k9 Valgrind 0 errors from 0 contexts. The inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults, good rows 0/0, isolated fault deltas removed_all 106/1696, removed_go 53/848, removed_wrapper_fn 1/16, removed_wrapper_defn 44/704, removed_wrapper_extern 8/128, and 0/0 for removed_wrapper_fnrec, with zero invalid/double free reported by the arm and child k11 Valgrind 0 errors from 0 contexts. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32; stdin is a control only because the stdin path does not call the rewrite passes. Fault compilers for removed_all, removed_go, removed_wrapper_fn, removed_wrapper_fnrec, removed_wrapper_defn, removed_wrapper_extern, double_free, and before_read fail or are covered as expected; the double-free Valgrind pin is 973/1, the free-before-read Valgrind pin is 1946/2, child k34 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k9 and k11 are single-compile file arms, no single-file fixture with fn-rec exists, the mlRewriteFnRec wrapper site is covered by self-compile only and its per-site delta is 0/0 on k14, k9, and k11, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms. The k34 gate-cost section adds `bounded parallel policy group` groups for K24b-K34b and K24d-K28d and K29d-K33d plus K34c in the `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k34 timing arithmetic. Gate arms `K34a`, `K34b`, `K34c`, and `K34d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k34 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k35` tier is the `loader_records` helper result-tuple release tier with a bounded gate-cost reduction. It rotates `talma_k34` into retained `tiers/talma_k34/` (100 files, copy identity 100/100, 100 pinned sha256 rows; the repository holds 88 retained tiers), keeps 102 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 `current/lib/cmp/*.talma` modules, 17 `current/lib/cmp/*.talma` modules other than `loader.talma`, and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`) releases the fresh raw result tuples returned by `mlFinishRoot`, `mlExtractUsePath`, `mlExternNameOf`, and the per-iteration `mlBuildExportMap` pair at their six consumer sites with `caller-owns-return` contract comments at all four definitions and all six sites; `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k34/`, and the tier adds `current/test/k35_release.py` (emitting `K35 RELEASE OK`) and `current/test/k35_release_policy.py` (emitting `K35 RELEASE POLICY OK`). Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`. `current/frozen.clif` is 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; immediate-parent fixed point from `tiers/talma_k34/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1360300 bytes sha256 `3b1df0a9f2ca9e72521d68a4297d755a2b0530fb672a12ff8f3cadbc0b7c57dc`. Parent k34 self-compile heap totals are `malloc=2499060 free=17907 live=2481153 requested_bytes=89927824 freed_requested_bytes=7940872 live_requested_bytes=81986952` with rows `mlBuildExportMap` 454/7264, `mlExtractUsePath` 81/1296, `mlExternNameOf` 69/1104, `mlFinishRoot` 1/40, `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, and `mlLoadProgram` 1/32; child k35 totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` with all four helper rows 0/0 and stored `mlCollectExternName` 23/368, `mlMergeExternForm` 9/216, `mlLoadProgram` 1/32. Cross-pair x1 is `malloc=2499060 free=18512 live=2480548 requested_bytes=89927824 freed_requested_bytes=7950576 live_requested_bytes=81977248` with rows 0/0, and x2 is `malloc=2503394 free=17907 live=2485487 requested_bytes=90085344 freed_requested_bytes=7940936 live_requested_bytes=82144408` with rows 454/7264, 81/1296, 69/1104, 1/40. The isolated good-versus-fault delta on the same current source is 605 blocks / 9704 bytes (compact 605/9704) for removed all, with per-site splits removed_build_export 454/7264, removed_extract_use 81/1296, removed_extern_collect 23/368, removed_extern_rewrite 23/368, removed_extern_merge 23/368, and removed_finish_root 1/40; the three extern-name site deltas sum to 69/1104 and the six site deltas sum to 605/9704; no other caller row changes and each fault emits current CLIF equal to the good child. The k34 `loader_records` rows `D$$cmp_2floader$$mlBuildExportMap`, `D$$cmp_2floader$$mlExtractUsePath`, `D$$cmp_2floader$$mlExternNameOf`, and `D$$cmp_2floader$$mlFinishRoot` move to 0 blocks / 0 bytes; `mlCollectExternName` 23/368 and `mlMergeExternForm` 9/216 stored tuples, `mlLoadProgram` 1/32, `mlAlloc` records, `mlPair` tuples, other `loader_records`, the rest of `raw_buf_list` with `stale element pointers`, `raw_tuple_scratch`, `other_raw`, the `transmutes` list and `ctNameCell` tuples, and all ADT families remain open debt with owner the `raw_buf_list` process-lifetime owner contract and the relevant loader or process-lifetime owner contract and trigger a later raw-buffer/list or loader ownership tier. Fixed-input multi-compile releases 10 blocks / 184 bytes per cycle (compact 10/184) with per-site fault deltas removed_all 10/184, removed_build_export 0/0, removed_extract_use 0/0, removed_extern_collect 3/48, removed_extern_rewrite 3/48, removed_extern_merge 3/48, and removed_finish_root 1/40, per-cycle malloc equality `fault_per_cycle_malloc_equality=yes`, output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), zero invalid free and zero double free, and `series_identical=yes`. The data-bearing k9 file arm with `current/test/k9_compiler_probe.talma` records output sha256 `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; the inline-probe k11 file arm with `current/test/k11_inline_probe.talma` records output sha256 `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) equal for good and all faults and isolated fault delta removed_all 43/712 with good rows 0/0; k9 and k11 are single-compile file arms. The stdin control with `current/test/k14_select_probe.talma` on stdin records output sha256 `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), good-versus-fault output equality, rows 0/0 for good and removed all, and `mlLoadProgram` row 1/32. Fault compilers for removed_all, removed_build_export, removed_extract_use, removed_extern_collect, removed_extern_rewrite, removed_extern_merge, removed_finish_root, double_free, and before_read fail as expected; the double-free Valgrind pin is 23/1, the free-before-read Valgrind pin is 46/2, child k35 self-compile, child fixed-input, child stdin, child k9, and child k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 probe parent pin retains 21 errors from 5 contexts, and the k22 reverted-fix comparison retains 30811 errors from 52 contexts; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak-clean claim is made. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input; k14 does not exercise `mlBuildExportMap` or `mlExtractUsePath`, k9 and k11 are single-compile file arms, and no claim is made for multi-module fixed multi-compile inputs beyond self-compile and the k9 and k11 arms; the release occurs in `mlLoadProgram` before the existing `talma_mc_cycle` mark, no post-cleanup snapshot is added, and post-cleanup residual status is not measured by this rung. The k35 gate-cost section extends the `bounded parallel policy group` and `bounded parallel release-runner group`, keeps the `concurrency-safe policy cache`, asserts no timing threshold and no CI timing assertion, and records the k35 timing arithmetic. Gate arms `K35a`, `K35b`, `K35c`, and `K35d` cover rotation, policy, release, and docs/root fault arms. The `candidate 2 slice 2` deferral (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md` and is not completed and not waived; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k35 evidence and source keys `prereqs:7:49` and `compiler:7:19`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold is asserted, no CI timing assertion is added, and `OUTCOME T-C3=not met`.

The `talma_k36` tier is the gate architecture tier. It rotates `talma_k35` into retained `tiers/talma_k35/` as an exact copy with copy identity 102/102 and 102 pinned sha256 rows, leaving 89 retained tiers in `tiers/`, and keeps 82 files in `current/`. It changes 0 changed compiler-source files among 19 compiler source files (18 `current/lib/cmp/*.talma` modules and `current/src/compiler.talma`), and keeps `current/frozen.clif` at 1361698 bytes sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`; `current/src/compiler.talma` sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`, `current/lib/cmp/base.talma` sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`, `current/lib/cmp/borrow.talma` sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`, `current/lib/cmp/rc.talma` sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`, and `current/lib/cmp/loader.talma` sha256 `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f` stay byte-identical to `tiers/talma_k35/`, so no compiler source or seed changed and no compiler pass or translation rule changed. The tier adds `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`; the active gate runs the current behavioral regression suite, the frozen-history manifest audit `current/frozen_history_audit.py` with fixed-record evidence, the consolidated live policy suite, mechanism self-test `B-GATE-MECH`, and current-tier certification arm `K36a`; retired historical per-tier K1a-K35d arms leave the active path with one-to-one replacements recorded in `current/GATE_ARCHITECTURE.md`, and there is no ownership release rung. `F049` and `F070` remain `carried`, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, no target is marked met, `OUTCOME T-C3=not met`, and no timing threshold and no CI timing assertion are added.

## talma_k37 tier

The `talma_k37` tier is the stored loader record tuple cell release tier. It rotates `talma_k36` into retained `tiers/talma_k36/` (82 files, copy identity 82/82, 82 pinned sha256 rows; the repository holds 90 retained tiers), keeps 83 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 unchanged compiler source files and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`) adds `mlFreeStoredCellsGo`, `mlFreeStoredCells`, `mlFreeModuleStoredCellsGo`, and `mlReleaseStoredRecords` and calls `mlReleaseStoredRecords ctx` at the end of `mlLoadProgram` after the `tp`, `tl`, and `srcs` captures; the parent `tiers/talma_k36/lib/cmp/loader.talma` sha256 is `f3fae633e0b24ea7a4b9fd671d68db443299e76ddb2fe3bc128f4b64b309651f`. `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k36/`; the tier adds `current/test/loader_stored_records_release.py` (emitting `K37 RELEASE OK`), the capability-named runner carried by `B-STORED-RECORDS`, and gate certification `K37a`, with no per-tier release policy copy. `current/frozen.clif` is 1364180 bytes sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`; the immediate-parent fixed point from `tiers/talma_k36/frozen.clif` (1361698 bytes, sha256 `9081fdb3b71b63436052e7bc5055295b4274de900cecb4966d7f3e23545a06cd`) holds `clif_A == clif_B == clif_C == current/frozen.clif`. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. The stored export-name 4-tuple cells (`mlCollectExportNamesGo`) at `mod + 48`, extern-name 2-tuple cells (`mlCollectExternName`) at `mod + 80`, and external-table 3-tuple cells (`mlMergeExternForm`) at `ctx + 56` move from parent rows `454/14528`, `23/368`, and `9/216` (454 blocks / 14,528 bytes, 23 blocks / 368 bytes, 9 blocks / 216 bytes; 486 blocks / 15,112 bytes, compact 486/15112) to 0/0 with isolated same-input good-versus-fault delta 486/15112 and per-site deltas 454/14528, 23/368, and 9/216; parent self-compile totals are `malloc=2503394 free=18512 live=2484882 requested_bytes=90085344 freed_requested_bytes=7950640 live_requested_bytes=82134704` and child totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984`. Fixed-input `current/test/k14_select_probe.talma` releases 6 blocks / 120 bytes per cycle (compact 6/120; `mlCollectExternName` 3/48 and `mlMergeExternForm` 3/72; it exercises no export-name forms), the data-bearing k9 arm is 32/840, the inline k11 arm is 31/816, and the stdin control is 0/0; output equality is `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) for k14, `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) for stdin, `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) for k9, and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) for k11, with zero invalid free and zero double free, `series_identical=yes`, and `fault_per_cycle_malloc_equality=yes`. Fault compilers removed_all, removed_export_names, removed_extern_names, removed_extern_table, double_free (Valgrind 1/1), and before_read (Valgrind 2270/5) fail as expected; child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 parent pin is 21/5, and the k22 reverted-fix pin is 30811/52; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak cleanliness is asserted. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input, k9 and k11 are single-compile file arms, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k37 self-compile median 0.188478 s to 0.170555 s (`-9.51%`), peak RSS 120788 KiB to 115636 KiB, malloc 2519788 to 2508929, `self-compile free` 55 to 19031 (`+34501.82%`) under the single `self-compile free` exemption, live 2519733 to 2489898, and requested bytes 90309592 to 90264696, with no non-free metric above 10%; no compiler pass or translation rule changed. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md`; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k37 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not met`; no target is marked met; stale element pointers remain in the open `raw_buf_list` debt under the `raw_buf_list` process-lifetime owner contract; no timing threshold and no CI timing assertion are added.

## talma_k38 tier

The `talma_k38` tier is the loader allocation record release tier. It rotates `talma_k37` into retained `tiers/talma_k37/` (83 files, copy identity 83/83, 83 pinned sha256 rows; the repository holds 91 retained tiers), keeps 84 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files (18 unchanged compiler source files and `current/src/compiler.talma`): `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) adds `mlFreeEntryCellsGo`, `mlFreeEntryCells`, `mlFreeModuleAllocRecordsGo`, `mlFreeContextRecord`, and `mlReleaseAllocRecords`, frees each fresh mapping entry cell once from `mod + 56` and `mod + 64`, frees each module record once through the `ctx + 16` order list, and frees the context record once in both the file and stdin branches; the parent `tiers/talma_k37/lib/cmp/loader.talma` sha256 is `78c9db426dac96b5e68102259ac9e41d80133bdfe29a57618ef8b1f52fe9f02a`. `current/lib/cmp/base.talma` (sha256 `bc1f77bd3c0d79129d5f5181b628f7679ca9d4c516a9d7bd92b01679a635ea54`), `current/lib/cmp/borrow.talma` (sha256 `1ab86cdebce85c2578152bbb37eb36727027a282df23255cab4a0c96bcd19f77`), `current/lib/cmp/rc.talma` (sha256 `ac5155f03c006c57d6b93f5abef24ec7099fb3221c11a0992209594672b199b0`), and `current/src/compiler.talma` (sha256 `b326d3314b609ed8c531a207f955470da1b2216227f8cd2aba67d3141f672e8c`) remain byte-identical to `tiers/talma_k37/`; the tier adds `current/test/loader_alloc_records_release.py` (emitting `K38 RELEASE OK`), the capability-named runner carried by `B-LOADER-ALLOC-RECORDS`, and gate certification `K38a`, with no per-tier release policy copy. `current/frozen.clif` is 1366982 bytes sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`; the immediate-parent fixed point from `tiers/talma_k37/frozen.clif` (1364180 bytes, sha256 `1a7ad5c8ffc295a4dd3d0bcce57d4ec42fb953897a243e497d40753a3c9de53e`) holds `clif_A == clif_B == clif_C == current/frozen.clif`. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. Parent k37 stored loader record rows remain 0/0 and parent k37 `mlAlloc` row is 12792/1024144; child k38 `mlAlloc` row is 0/0 on the current source. The isolated same-input good-versus-fault release is 12797 blocks / 1024544 bytes (compact 12797/1024544), explained by 12792 parent-source entries plus 5 added loader definition entries (5 blocks / 400 bytes; `source_entry_growth=5/400`); per-class deltas are `removed_modules` 19/2280, `removed_entries` 12777/1022160, and `removed_context` 1/104, summing to 12797/1024544. Parent self-compile totals are `malloc=2508929 free=19031 live=2489898 requested_bytes=90264696 freed_requested_bytes=7966712 live_requested_bytes=82297984`; child totals are `malloc=2515635 free=31868 live=2483767 requested_bytes=90486688 freed_requested_bytes=8992288 live_requested_bytes=81494400`; cross-pairs x1 are `malloc=2508929 free=31823 live=2477106 requested_bytes=90264696 freed_requested_bytes=8990856 live_requested_bytes=81273840` and x2 are `malloc=2515635 free=19071 live=2496564 requested_bytes=90486688 freed_requested_bytes=7967744 live_requested_bytes=82518944`. Fixed-input `current/test/k14_select_probe.talma` releases 24 blocks / 1984 bytes per cycle (24/1984; per-class deltas removed_modules 1/120, removed_entries 22/1760, removed_context 1/104), the data-bearing k9 arm is 80/6504, the inline k11 arm is 87/7064, and the stdin control is 1/104; output equality is `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes) for k14, `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes) for stdin, `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes) for k9, and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes) for k11, with zero invalid free and zero double free, `series_identical=yes`, and `fault_per_cycle_malloc_equality=yes`. Fault compilers removed_all, removed_modules, removed_entries, removed_context, double_free (Valgrind 1/1), and before_read (Valgrind 1/1) fail as expected; child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts, the k14 parent pin is 21/5, and the k22 reverted-fix pin is 30811/52; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument, and no leak cleanliness is asserted. The single-input limitation is that `current/test/k14_select_probe.talma` is the only fixed multi-compile input, k9 and k11 are single-compile file arms, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, no post-cleanup snapshot is added, and post-cleanup residual status is not measured. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k38 self-compile median 0.188823 s to 0.172013 s (`-8.90%`), peak RSS 120980 KiB to 114668 KiB, malloc 2526516 to 2515635, `self-compile free` 55 to 31868 (`+57841.82%`) under the single `self-compile free` exemption, live 2526461 to 2483767, and requested bytes 90531640 to 90486688, with no non-free metric above 10%; no compiler pass or translation rule changed. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note in `current/OWNERSHIP_RELEASE.md`; candidate 3 root-drop implementation has not started; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k38 evidence and source keys `prereqs:7:49` and `compiler:7:19`; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure:3` remain; `OUTCOME T-C3=not met` and `T-C3 is not met`; no target is marked met; stale element pointers remain in the open `raw_buf_list` debt under the `raw_buf_list` process-lifetime owner contract; no timing threshold and no CI timing assertion are added.

## talma_k39 workload measurement record tier

The `talma_k39` tier is the measurement and docs tier that rotates `talma_k38` into retained `tiers/talma_k38/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 92 retained tiers), keeps 84 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files; all 19 compiler source files and `current/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) stay byte-identical to `tiers/talma_k38/`, so there is no compiler source or seed change, no compiler pass or translation rule changed, and no ownership release rung. `talma_k39` performs no workload rerun and no compiler benchmark rerun (only `bash benchmarks/compiler/run.sh --check`); `K39a` certifies the rotation copy, exact 84-file current list, unchanged source and seed, immediate-parent fixed point, and fire-on-fault arms. `K38a` is retired from the active path and preserved as manifest-verified frozen evidence for `tiers/talma_k38/` with its one-to-one replacement `K39a` and the consolidated policy suite.

The fresh k31 workload rerun is recorded in `benchmarks/workloads/RESULTS.md` and was measured on the merged `talma_k31` tree with seed `tiers/talma_k31/frozen.clif` (1360293 bytes, sha256 `7d249b2a21ae4c45983e02cf227a768ca78c172f48ba3ea78f13d0b32a5bcdaa`), not on the `talma_k39` or `talma_k38` seed; no later workload rerun through `talma_k39` exists. Conditions: host `hakim-linux`, AMD Ryzen 9 9950X3D, 32 cores, gcc 15.2.1, rustc 1.99.1, Python 3.14.11, N=9, one warm-up, quiet host, 4 GB compile and 32 GB run vmem caps, 60 s watchdog, output equality checked with `cmp` before timing. Largest-size Talma medians: `literal_search` 0.163000 s with T/C-O0 0.71x, T/C-O2 1.77x, and T/Rust 0.82x; `dir_walk` 0.011635 s with T/C-O0 1.22x, T/C-O2 1.22x, and T/Rust 1.04x; `json_filter` 0.140291 s with T/C-O0 0.58x, T/C-O2 1.98x, and T/Rust 2.81x; `expr_interp` 0.087715 s with T/C-O0 0.52x, T/C-O2 0.96x, and T/Rust 0.89x; `sort_map` 0.192703 s with T/C-O0 0.48x, T/C-O2 0.75x, and T/Rust 0.74x. Extended `dir_walk` N=21 at 16384 files: Talma min 0.011099 s, median 0.011309 s, max 0.012926 s, variance 2.067e-07 s^2, peak RSS 15764 KiB, C-O0 median 0.009567 s, C-O2 median 0.009406 s, Rust median 0.010974 s, ratios T/C-O0 1.18x, T/C-O2 1.20x, T/Rust 1.03x, empty-process floor min 0.000814 s and median 0.000827 s, floor separation 13.67x median and 13.90x min, output `16384 40 802777`, N=21 with one warm-up, quiet host, caps, and output equality.

Target outcomes under the unchanged protocol: `T-W1`, `T-W2`, `T-W4`, `T-W5`, `T-D1`, `T-D2`, and `T-D3` remain met; `T-W1` and `T-W2` remain met under their recorded thresholds while trailing C-O2 at 1.77x and 1.22x, and `T-W4` and `T-W5` beat C-O2 at 0.96x and 0.75x; `T-W3` is not met at 0.140291 s with ratios 1.98x/2.81x; `T-C3` is not met; `T-C4` stays dropped. No new target is marked met, no target is changed, no timing threshold is added, and no CI timing assertion is added. Instrument limits: timing includes process start and cannot separate generation, parsing, scanning, or transformation phases; `dir_walk` is filesystem and page-cache sensitive; peak RSS includes loader/runtime; the empty-process floor bounds the smallest rows; output equality is checked with `cmp` before timing; no phase-2 tool claim is made.

`OUTCOME T-C3=not met`; `F049` and `F070` remain `carried` with historical k1 and k18 through k38 evidence; `F079` remains `resolved` with `closure:3`; `rows=79` and `closure=3` remain. `mlPair` 8,267/132,272, `mlLoadProgram` 1/32, the rest of `raw_buf_list`, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families remain open debt. `candidate 2 slice 2` stays explicitly deferred; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. Commands: `bash benchmarks/workloads/run.sh --seed tiers/talma_k31/frozen.clif`, `python3 -B current/test/dir_walk_extended.py --seed tiers/talma_k31/frozen.clif`, `bash benchmarks/workloads/run.sh --check`, and `bash benchmarks/compiler/run.sh --check`.

## talma_k40 mlLoadProgram return tuple release

The `talma_k40` tier is the caller-owned mlLoadProgram return tuple release tier. It rotates `talma_k39` into retained `tiers/talma_k39/` (84 files, copy identity 84/84, 84 pinned sha256 rows; the repository holds 93 retained tiers), keeps 85 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) adds the raw `free` extern and binds the fresh raw 4-tuple returned by `mlLoadProgram`, copies fields 0 through 3 with `getField`, and frees the cell once with raw `free` after the four reads and before the compile body, with the caller-owns-return contract documented in a comment; `current/lib/cmp/loader.talma` (sha256 `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k39/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) applies the same bind, field-copy, free sequence in `compileOnce` with the same contract comment. The tier adds `current/test/loader_return_tuple_release.py` (emitting `K40 RELEASE OK`) as the capability-named runner carried by `B-LOADER-RETURN-TUPLE` and current-tier certification `K40a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1367066 bytes sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`; the immediate-parent fixed point from `tiers/talma_k39/frozen.clif` (1366982 bytes, sha256 `dd2808ac862215d2cdda22abd63c6b0b7c6c567c5d9b9e5ae43262c2f0144eae`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1365668 bytes sha256 `14f518ccad80d6a707a72f45493b5894eab2cb8dbfdefcea564b858eb0d9ac13`, `clif_B == clif_C == current/frozen.clif`.

Parent k39 self-compile `mlLoadProgram` is 1 block / 32 bytes (1/32); child k40 `mlLoadProgram` is 0/0; the isolated same-input good-versus-fault release is 1/32 with `removed_caller_free`, no other caller row changes, and `mlPair` grows from 8,267/132,272 to 8,269/132,304 (source-level loader env pair growth from the compiler main binding split), while `mlAlloc` and stored rows remain 0/0. Fault compilers `removed_caller_free`, `removed_driver_free`, `double_free`, and `before_read` are rejected as expected; fixed-input multi-compile per-cycle 1/32, the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` 1/32, the inline k11 arm on `current/test/k11_inline_probe.talma` 1/32, and the stdin control 1/32 preserve output equality at sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 1/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the caller free runs in compiler main or `compileOnce` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k40 self-compile median 0.190886 s to 0.177739 s (`-6.89%`), peak RSS 120420 KiB to 114528 KiB, malloc 2527391 to 2516509, `self-compile free` 55 to 31876 (`+57856.36%`) under the single `self-compile free` exemption, live 2527336 to 2484633, and requested bytes 90570392 to 90525440, with no non-free metric above 10%; no compiler pass or translation rule changed. The k23 hazard inventory argument for the release is that each `mlLoadProgram` call returns one fresh raw 4-tuple cell, the tuple cell pointer is never stored in the payload, callers copy scalar fields and lists, no tuple field is read after the free, the cell is freed once per call with raw `free`, and the cell is not a header or RC cell. Remaining open debt is `mlPair` 8,269/132,304 with transient env-list aliases, the rest of `raw_buf_list` with stale element pointers under the `raw_buf_list` process-lifetime owner contract, `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k39 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k40 occurs, and the k31 workload record preserved values and conditions stay unchanged.

## talma_k41 per-module localAll pair and list release

The `talma_k41` tier is the per-module localAll pair and list release tier. It rotates `talma_k40` into retained `tiers/talma_k40/` (85 files, copy identity 85/85, 85 pinned sha256 rows; the repository holds 94 retained tiers), keeps 86 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`) releases the per-module `mod + 72` `localAll` pair cells, final list backing block, and list state cell with `mlFreeLocalPairsGo` and `mlFreeLocalPairsList` called from `mlFreeModuleAllocRecordsGo` after `mlValidateRootMain` and after `mlReleaseStoredRecords`; the parent `tiers/talma_k40/lib/cmp/loader.talma` sha256 is `1a992e944a43b493a71bb2a8e7b74b834c7c95c17cb17c19a9101bc165df6609`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k40/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_local_pairs_release.py` (emitting `K41 RELEASE OK`) as the capability-named runner carried by `B-LOADER-LOCAL-PAIRS` and current-tier certification `K41a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1368403 bytes sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`; the immediate-parent fixed point from `tiers/talma_k40/frozen.clif` (1367066 bytes, sha256 `28fcc5daf9896ec311ab8376858423dba4d0ce4a018d8fae37cec1ea5fb026ce`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1367005 bytes sha256 `51d896f60f3b78081e52ff01cd8108b6c65a7f768d5dde6279d8ee8742003b69`, `clif_B == clif_C == current/frozen.clif`.

Parent k40 self-compile rows are `mlPair` 8,269/132,304, `listNew` 195,598/5,803,184, and `listGrow` 7,372/2,062,784; child k41 rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 1,683 blocks / 46,200 bytes (1683/46200): `removed_pair_frees` 1,645/26,320 on `mlPair`, `removed_list_frees` 38/19,880 with `listNew` 20/488 and `listGrow` 18/19392, and `removed_both` 1,683/46,200; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_list_frees`, `removed_both`, `double_free`, and `before_read` are rejected as expected; the pair fields are unowned source slices that are never freed. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 24 blocks / 632 bytes per cycle (24/632), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 47/1120, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 54/1360, and the stdin control is 0/0 with no modules; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free, and `OUTCOME T-C3=not met`. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; fault double-free and before-read pins are 19/1; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k41 self-compile median 0.224035 s to 0.211851 s (`-5.44%`), peak RSS 120700 KiB to 114124 KiB, malloc 2531914 to 2521020, `self-compile free` 55 to 33577 (`+60949.09%`) under the single `self-compile free` exemption, live 2531859 to 2487443, and requested bytes 90725448 to 90680472, with no non-free metric above 10%; no compiler pass or translation rule changed. The ownership and escape contract (`local_all_ownership`) is that each module created by `mlModNew` owns one fresh `localAll` list at `mod + 72` from `(listNew 4)`, each `mlPushLocalThen` pair cell is stored only in that distinct per-module list, `op` and `ol` are unowned source slices and are never freed, no list copy or `mlPushCopy` aliases these pairs, no pair or list escapes into Surface, `Program`, an emitted CLIF tuple, or a returned structure, the last read of `mod + 72` is `mlOtherLocalHasGo` during module rewriting, cleanup runs after `mlValidateRootMain` and after `mlReleaseStoredRecords`, and cleanup reads no module, pair, list state, or list backing field after its free. Remaining open debt includes the other `mlPair` sites: `mlParseCliArgs` include-dir pairs, `mlFinishRoot` root pairs, `mlEnvAdd` environment pairs, and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern; and the rest of `raw_buf_list` (other list backings/state cells, `bufNew`/`bufGrow` final buffers), plus `raw_tuple_scratch`, `other_raw`, `transmutes`/`ctNameCell`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `F049` and `F070` remain `carried` with historical k1 and k18 through k40 evidence, `F079` remains `resolved` with `closure:3`, `rows=79` and `closure:3` remain, `T-C3 is not met`, no target is marked met, no timing threshold and no CI timing assertion are added, no workload rerun in k41 occurs, and the k31 workload record preserved values and conditions stay unchanged.

## talma_k42 loader root and include-dir pair and list release

The `talma_k42` tier is the loader root and include-dir pair and list release tier. It rotates `talma_k41` into retained `tiers/talma_k41/` (86 files, copy identity 86/86, 86 pinned sha256 rows; the repository holds 95 retained tiers), keeps 87 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d`) releases the roots-list pair cells and the `idirs` and roots list state cells and final backing blocks; the parent `tiers/talma_k41/lib/cmp/loader.talma` sha256 is `238c6a5e49ddfa5fe14e20e62581792271af91814d10d1b53d8fc6baed9005c5`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k41/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_root_pairs_release.py` (emitting `K42 RELEASE OK`) as the capability-named runner carried by `B-LOADER-ROOT-PAIRS` and current-tier certification `K42a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1369806 bytes sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`; the immediate-parent fixed point from `tiers/talma_k41/frozen.clif` (1368403 bytes, sha256 `db4fc5ff1e08b9d5ae7218c4ea2ed6ee80bfd26b9f5b96962a68faae08ac68df`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1368408 bytes sha256 `d22489e6506be7ca5a79325245c24ce478abb8f4330eec4b5f0cc4a5839e6c41`, `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed.

The ownership and escape contract (`root_pairs_ownership`) is that `mlParseCliArgs` creates one fresh `mlPair` cell per `-I` include-dir entry and `mlFinishRoot` creates one fresh root `mlPair` cell; `mlAppendPairs` copies pair pointers by reference from the `idirs` list into the roots list, and after `mlAppendPairs` returns `mlFinishRoot` frees the `idirs` list state cell and final backing block once with `mlFreeListStateAndBacking`; pair cells are never freed through `idirs`; `ctx + 0` owns the roots list, which `mlFreeContextRecord` cleans after `mlReleaseStoredRecords` by freeing each roots pair cell once with `mlFreeRootPairsGo`, then reading `listData` and freeing the roots final backing block and state cell, then freeing the context record; the last roots reads are `mlRootsToDetail` and `mlSearchRoots` before `mlValidateRootMain`; pair fields are unowned source/argv slices and are never freed; the argc==1 stdin path has an empty roots list from `(listNew 4)` with zero pair cells and releases its backing and state cell; cleanup does not read a pair, roots list, or context field after its free. Remaining open debt stays open: `mlEnvAdd` environment pairs and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern, loader module list backings and states, other `raw_buf_list` backings and states, `bufNew`/`bufGrow` final buffers, `transmutes` list and `ctNameCell`, `raw_tuple_scratch`, `other_raw`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; no timing threshold and no CI timing assertion are added; no workload rerun in k42 occurs; the k31 workload record preserved values and conditions stay unchanged.

Parent k41 self-compile rows are `mlPair` 6,634/106,144, `listNew` 195,844/5,810,360, and `listGrow` 7,356/2,043,520; child k42 rows are `mlPair` 6,640/106,240, `listNew` 196,112/5,817,984, and `listGrow` 7,358/2,043,648, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 6 blocks / 208 bytes (6/208): `removed_pair_frees` 2/32 on `mlPair`, `removed_idirs_list_free` 2/88 on `listNew`, `removed_roots_list_free` 2/88 on `listNew`, and `removed_all` 6/208; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_pair_frees`, `removed_idirs_list_free`, `removed_roots_list_free`, `removed_all`, `double_free`, and `before_read` are rejected as expected; the double-free Valgrind pin is 2/1 and the before-read Valgrind pin is 1/1. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 6 blocks / 208 bytes per cycle (6/208), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 6/208, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 6/208, the single-file k14 arm releases 6/208, and the stdin control releases 2 blocks / 56 bytes (2/56) with zero `mlPair` delta; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k42 self-compile median 0.192757 s to 0.175919 s (`-8.74%`), peak RSS 120968 KiB to 114564 KiB, malloc 2538298 to 2527392, `self-compile free` 55 to 33603 (`+60996.36%`) under the single `self-compile free` exemption, live 2538243 to 2493789, and requested bytes 90954320 to 90909336, with no non-free metric above 10%; no compiler pass or translation rule changed.

## talma_k43 loader context internal-list release

The `talma_k43` tier is the loader context internal-list release tier. It rotates `talma_k42` into retained `tiers/talma_k42/` (87 files, copy identity 87/87, 87 pinned sha256 rows; the repository holds 96 retained tiers), keeps 88 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/loader.talma` (sha256 `711b6d81df2ce9ebd786568af35bde800068de8d30a29b2d1be02aafb8183bcc`) releases the four internal context lists (`ctx + 8` loaded, `ctx + 16` order, `ctx + 56` extTable, and `ctx + 72` formsOut) state cells and final backing blocks in `mlFreeContextRecord`; the parent `tiers/talma_k42/lib/cmp/loader.talma` sha256 is `2c858ebbffbf53e888e41f529f0598950947ffeeb187a248526c6e4e9d08fc9d`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k42/`, so 18 unchanged compiler source files keep their recorded hashes; `current/test/multi_compile_driver.talma` (sha256 `5478a20abb5df6d3d701f4c42a514e79236064d93ea23239191470477b5c4bec`) remains unchanged. The tier adds `current/test/loader_context_lists_release.py` (emitting `K43 RELEASE OK`) as the capability-named runner carried by `B-LOADER-CONTEXT-LISTS` and current-tier certification `K43a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1370177 bytes sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`; the immediate-parent fixed point from `tiers/talma_k42/frozen.clif` (1369806 bytes, sha256 `cd1b5ba588b4aaa2ea959de751abea61113b5636bc86540a761cbc649983c85a`) holds `clif_A == clif_B == clif_C == current/frozen.clif`, and inherited active-pass from `tiers/talma_k14/frozen.clif` keeps `clif_A != clif_B` with `clif_A` 1368779 bytes sha256 `f74f9203d6d05182409420cc2a6ff33960e1afb7aa97a8e7c8820124310f0167`, `clif_B == clif_C == current/frozen.clif`. No compiler pass or translation rule changed.

The ownership and escape contract (`context_lists_ownership`) is that `mlCtxNew` creates four fresh internal lists per context: `ctx + 8` loaded modules `(listNew 8)`, `ctx + 16` module order `(listNew 8)`, `ctx + 56` external table `(listNew 4)`, and `ctx + 72` formsOut `(listNew 16, unused)`. No list handle is copied to another context, module, entry, or returned structure. `ctx + 8` and `ctx + 16` hold shared module pointers and are never freed through these lists; `ctx + 56` element tuple cells are owned and freed once by `mlReleaseStoredRecords` through `mlFreeStoredCells`; `ctx + 72` has no elements. `ctx + 64 mergedExterns` is returned by `mlRewriteAllModules` as `forms2` and `ctx + 96 srcs` is returned and freed by `mlFreeSourceBuffers`; neither is freed by `mlFreeContextRecord`. Cleanup frees each of the four list state cells and final backing blocks once through `mlFreeListStateAndBacking`, never reads or frees element pointers, captures the handles from `ctx` before freeing `ctx`, and reads no list or context field after its free. The last reads of `ctx + 8` and `ctx + 56` are in `mlReleaseStoredRecords`, the last read of `ctx + 16` is in `mlReleaseAllocRecords`, and `ctx + 72` is never read. In the file branch `mlLoadProgram` runs `mlReleaseStoredRecords`, then `mlReleaseAllocRecords`, then `mlFreeContextRecord`; in the stdin branch `mlFreeContextRecord` runs directly. `listGrow` already freed earlier backing blocks. Remaining open debt stays open: `mlEnvAdd` environment pairs and `mlTypeParamEnvGo` type-parameter pairs including the `mlPushCopy` env-list alias pattern, loader module metadata list backings and states, other `raw_buf_list` backings and states, `bufNew`/`bufGrow` final buffers, `transmutes`/`ctNameCell`, `raw_tuple_scratch`, `other_raw`, and ADT families. `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced. `OUTCOME T-C3=not met`; `T-C3 is not met`; no target is marked met; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; no timing threshold and no CI timing assertion are added; no workload rerun in k43 occurs; the k31 workload record preserved values and conditions stay unchanged.

Parent k42 self-compile rows are `mlPair` 6,640/106,240, `listNew` 196,112/5,817,984, and `listGrow` 7,358/2,043,648; child k43 rows are `mlPair` 6,640/106,240, `listNew` 196,251/5,822,112, and `listGrow` 7,355/2,043,008, while `mlLoadProgram`, `mlAlloc`, and stored rows remain 0/0. The isolated same-input good-versus-fault release is 8 blocks / 864 bytes (8/864): `removed_loaded_order_list_frees` 4/560 with `listNew` 2/48 and `listGrow` 2/512; `removed_ext_forms_list_frees` 4/304 with `listNew` 3/176 and `listGrow` 1/128; and `removed_all` 8/864 with `listNew` 5/224 and `listGrow` 3/640, equal to the sum of the two site deltas; no other caller row changes and each fault emits current CLIF equal to the good child. Fault compilers `removed_loaded_order_list_frees`, `removed_ext_forms_list_frees`, `removed_all`, `double_free`, and `before_read` are rejected as expected; the double-free Valgrind pin is 3/3 and the before-read Valgrind pin is 22/6. Fixed-input multi-compile on `current/test/k14_select_probe.talma` releases 8 blocks / 384 bytes per cycle (8/384), the data-bearing k9 arm on `current/test/k9_compiler_probe.talma` releases 8/416 with `listNew` 7/352 and `listGrow` 1/64, the inline k11 arm on `current/test/k11_inline_probe.talma` releases 8/416, the single-file k14 arm releases 8/384, and the stdin control releases 8 blocks / 384 bytes (8/384) with only context list state/backing release and no module or pair cells; output equality is sha256 `3093e6d8d2a501de1d6ee90b06e71e5e1cbad3bd487f04c1ffa609a0dada2790` (16491 bytes), `280dc0abaaae19e6039c570e2a19bfaf07c915927812b7727eb47ba167487985` (15441 bytes), `b03d3c759dc7d4ae50a3aeaf334255311fb8f3ed5f1eebc6b49a1f7da6fa861d` (28776 bytes), and `f9a8b82b4f8e954007864a0b66751f6869218f950783b7c83eb02ddd24d24bd3` (28336 bytes), with `series_identical=yes`, `fault_per_cycle_malloc_equality=yes`, zero invalid free and zero double free. Child self-compile, fixed-input, stdin, k9, and k11 Valgrind `--leak-check=no` report 0 errors from 0 contexts; k14 parent pin 21/5 and k22 reverted-fix pin 30811/52 are preserved; the leak-check trigger is a later charter or named tool requirement for a leak-check-enabled instrument and no leak cleanliness is claimed. The single-input limitation is `current/test/k14_select_probe.talma` only, k9 and k11 are single-compile file arms, stdin is a control only, and no multi-module fixed multi-compile claim is made; the pre-cleanup snapshot occurs before `mlFreeOutputBuffer`, `mlFreeSourceBuffers`, and `freeVtEntries`, the cleanup runs inside `mlLoadProgram` before the snapshot so the snapshot observes it, no post-cleanup snapshot is added, and post-cleanup residual status is not measured.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k43 self-compile median 0.192666 s to 0.178312 s (`-7.45%`), peak RSS 121748 KiB to 114852 KiB, malloc 2541396 to 2530478, `self-compile free` 55 to 33611 (`+61010.91%`) under the single `self-compile free` exemption, live 2541341 to 2496867, and requested bytes 91067040 to 91021960, with no non-free metric above 10%; no compiler pass or translation rule changed.

## talma_k44 L2 byte-induction fill peephole

The `talma_k44` tier is the L2 byte-induction fill peephole tier. It rotates `talma_k43` into retained `tiers/talma_k43/` (88 files, copy identity 88/88, 88 pinned sha256 rows; the repository holds 97 retained tiers), keeps 89 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/emit.talma` (sha256 `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`) adds the L2 byte-induction fill peephole in the T22 loop lowering; the parent `tiers/talma_k43/lib/cmp/emit.talma` sha256 is `3617223fa3003283ac9234af6003bb706df97076d63e441527d56be40d2b7495`; `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) and the other 17 `current/lib/cmp/*.talma` modules remain byte-identical to `tiers/talma_k43/`, so 18 unchanged compiler source files keep their recorded hashes. The tier adds `current/test/byte_induction_fill.py` (emitting `K44 BYTE-INDUCTION OK`) as the capability runner carried by `B-BYTE-INDUCTION-FILL` and current-tier certification `K44a`, with no per-tier release policy copy. Records are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, and `current/GATE_COST.md`, with `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py` as the active gate. `current/frozen.clif` is 1408892 bytes sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`; the immediate-parent fixed point from `tiers/talma_k43/frozen.clif` (1370177 bytes, sha256 `a206f2eafd46e035a04da2f643a78425acbc9b8673e54a53eeb98f5f549cf9ef`) holds `clif_A == clif_B == clif_C == current/frozen.clif`.

The L2 conditions attributed to the 2026-12-25 study are binding: the loop accumulator initial value derives from the loop entry index, a constant initial value or an accumulator that ignores a nonzero entry index is not L2; band removal is valid only where the masked value is consumed as low 8 bits; low-byte equality holds under i64 wrap for entry index i0, constant stride C, offset K, and iteration count k as `((i0*C + K) + k*C) mod 256 == ((i0 + k)*C + K) mod 256`; the refuted masked accumulator `c2` variant is not selected, and the carried accumulator is not masked when the sole consumer is an `i8` store or reduce. The pass recognizes the conservative fill-loop shape with one low-8-bit `storeI8` consumer, derives `acc0 = i0*C + K` once at loop entry, carries the unmasked accumulator as an extra loop-header parameter, increments it by C per iteration, and leaves any non-matching loop on the unchanged T22 path with its band. Fault compilers `band_retained`, `c2_masked_accumulator`, `constant_entry_index`, and `full_width_band_removed` are rejected as expected, and report mutation arms reject missing CLIF size, false L2 positive, band-present claim, masked-accumulator claim, and output-mismatch claim. The study prototype numbers attributed to the 2026-12-25 peer-codegen study, not re-measured in this repository, are `literal_search` full 0.162947 s to 0.138334 s (-15.1%), fill-only 0.078294 s to 0.054350 s (-30.6%), CLIF -77 B, `.text` -8 B, output parity at 16M/64M/256M bytes, about 1.52x C-O2, with self-compile and fixed-point unmeasured in the study.

On this tree `literal_search` CLIF bytes change from 21193 to 21211 (+18), fillGo CLIF bytes from 688 to 706 (+18), and host `size` `.text` bytes from 4007 to 3999 (-8); the host `.text` delta matches the study -8 B while this tree's CLIF total differs from the study -77 B. Same-session `literal_search` 256000000-byte N=9 median is 0.170755 s parent to 0.139730 s child (-18.17%), with child C-O2 0.095306 s, T/C-O2 1.47x, T/Rust 0.67x, and output parity exact at 16M/64M/256M bytes; `T-W1` remains met; falsifier: matched improvement below 10%, any T-W1 failure, or output mismatch. Emits target-independent CLIF and compiles for `linux-glibc-x86_64` and `linux-glibc-aarch64` with identical body excluding the marker; aarch64 execution is not measured on the x86_64 host. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child k44 self-compile median 0.200397 s to 0.183567 s (-8.40%), peak RSS 123516 KiB to 118156 KiB, malloc 2606550 to 2595325, `self-compile free` 55 to 34105 (+61909.09%) under the single `self-compile free` exemption, live 2606495 to 2561220, and requested bytes 93093824 to 93047192, with no non-free metric above 10%; the same-session k43-parent to k44-child compiler self-compile median is 0.182881 s to 0.183620 s (+0.40%). Child Valgrind `--leak-check=no` reports 0 errors from 0 contexts and `no leak cleanliness is claimed`. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `rows=79` and `closure:3` remain; `candidate 2 slice 2` (`non-escaping transient builders` and escape analysis) stays explicitly deferred with rationale, owner, trigger, and remaining-debt note; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena is introduced; no timing threshold and no CI timing assertion are added; no committed workload record rewrite in k44 occurs; the matched parent/child literal_search rerun is recorded in this tier's evidence; the k31 workload record preserved values and conditions stay unchanged.

### K44 Phase 1 experiment table

| candidate or variant | mechanism | CLIF and .text delta | literal_search 256000000-byte N=9 median | output parity and guards | decision | warrant |
|---|---|---|---:|---|---|---|
| baseline k43 band-per-iteration fill (measured) | `fillGo` computes `(iand (iadd (imul i 37) 11) 255)` each iteration and stores `ireduce.i8`; parent seed `tiers/talma_k43/frozen.clif` | literal_search CLIF 21193 B, fillGo 688 B, host `.text` 4007 B | 0.170755 s, C-O2 0.094866 s, T/C-O2 1.80x, T/Rust 0.83x | exact at 16M/64M/256M bytes | baseline | measured in this session |
| refuted masked accumulator `c2` (derived and fault-compiler tested) | carries the accumulator with `band acc, 255` retained on it; study reports refuted and the invariant rejects carried band | fault compiler `c2_masked_accumulator` fails the invariant with band present in the fill loop; no timing claim | not selected for timing; study reports refutation | fails the carried-band invariant arm | rejected | 2026-12-25 study attribution plus measured fault-compiler rejection |
| selected L2 unmasked accumulator (measured) | derives `acc0 = i0*37 + 11` once at loop entry from the entry index, carries unmasked `acc` as an extra loop-header parameter, increments by 37 per iteration, and stores low 8 bits via `storeI8`'s `ireduce.i8`; non-matching loops keep T22 unchanged | literal_search CLIF 21211 B (+18 B), fillGo 706 B (+18 B), host `.text` 3999 B (-8 B) | 0.139730 s, C-O2 0.095306 s, T/C-O2 1.47x, T/Rust 0.67x | exact at 16M/64M/256M bytes; nonzero-entry-index probe exact; full-width consumer keeps band | selected | measured in this session; relative median change -18.17% |
| study prototype `c2b` (attributed to the 2026-12-25 peer-codegen study, not re-measured as landed evidence) | the study's hand-CLIF prototype reported the unmasked carried accumulator | study reported CLIF -77 B and `.text` -8 B | study reported full 0.162947 s to 0.138334 s (-15.1%) and fill-only 0.078294 s to 0.054350 s (-30.6%), about 1.52x C-O2 | study reported parity at 16M/64M/256M bytes; self-compile and fixed point unmeasured in the study | attributed target | 2026-12-25 peer-codegen study; this tree measured `.text` -8 B matching and CLIF +18 B differing, with median -18.17% |

Target implications: both `linux-glibc-x86_64` and `linux-glibc-aarch64` compiles succeeded with identical CLIF body excluding the `;@target` marker; aarch64 execution is not measured on the x86_64 host. Child Valgrind `--leak-check=no` reports 0 errors from 0 contexts; no leak cleanliness is claimed. Falsifier for the main claim: matched improvement below 10%, any `T-W1` failure (`literal_search` child median above 0.250 s, T/C-O2 above 2.00x, or T/Rust above 1.25x), or output mismatch; none occurred in this session.

## talma_k45 L4 STOP record and json_filter profiling tier

The `talma_k45` tier is the L4 STOP record and json_filter profiling tier. It rotates `talma_k44` into retained `tiers/talma_k44/` (89 files, copy identity 89/89, 89 pinned sha256 rows; the repository holds 98 retained tiers), keeps 89 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`), and `current/frozen.clif` (1408892 bytes, sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`) are byte-identical to `tiers/talma_k44/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k44/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K45a`, retires `K44a` with one-to-one replacement `K45a`, and keeps the three-layer gate architecture, `(B-BYTE-INDUCTION-FILL)`, the six `B-LOADER-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k44/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k45`; the `matched json_filter baseline is recorded in k45 evidence` and the `k31 workload record preserved` values and conditions stay unchanged. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`.

The L4 STOP Phase 1 evidence on `dir_walk` with output `16384 40 802777` is: baseline `v0` parent k44 CLIF `65,593` B, `.text` `11,387` B, matched N=9 median `0.011655` s, pinned interleaved median `10.591` ms, N=21 median `0.011534` s; `vA word-8 loops` CLIF `68,869` B (`+3,276 B`), `.text` `11,747` B (`+360 B`), matched N=9 median `0.010857` s (`-6.85%`), pinned median `10.081` ms (`-4.8%`), N=21 `0.010926` s (`-5.27%`), exact parity, rejected for missing the 10% payoff and for CLIF and `.text` moving opposite the study estimate; `vB` word loops with NUL scans disabled CLIF `+5,894 B`, `.text` `+152 B`, `-6.7%`, rejected for broken NUL semantics and still below 10%; `vC` 32-byte unrolled copies CLIF `+6,369 B`, `.text` `+568 B`, instruction count `25,826,253` vs `vA` `25,824,358`, unpinned `0.010337` s, rejected for no instruction reduction and no gain; `vH` skip stat copy CLIF `+2,966 B`, `.text` `+288 B`, pinned `10.080` vs `10.591` ms (`-4.8%`), rejected for API overreach and out-of-bounds write; `vMax` maximal broken diagnostic CLIF `+2,658 B`, `.text` `-8 B`, pinned `9.840` vs `10.738` ms (`-8.36%`), rejected as the semantics-breaking upper bound that still misses 10%; `vG` no-libc-stat floor CLIF `+2,074 B`, `.text` `+144 B`, pinned `1.964` ms, cycles `4.47M` vs `vA` `7.16M` and parent `9.68M`, instrument floor only with parity failing by construction. The `2026-12-25` study attribution records that `dir_walk` retires `12.3x` C-O2 user instructions (`44.7M` vs `3.63M`), identical libc call counts, warm-cache stat floor about `7.7 ms`, and the study gap decomposition; the study estimated CLIF `-2 to -5 KB` and `.text` `-150 to -400 B`, which the tested candidates did not reproduce. Falsifier result: matched `-6.85%` and pinned `-4.8%`, with the broken `vMax` upper bound at `-8.36%`, `refute` the pre-stated 10% payoff claim for the `tested stdlib-only candidates`. Conclusion: the tested stdlib-only candidates do not meet the `10% threshold` under the `M6/M7/API constraints` and `no talma_k45 performance tier landed`; this is `not a proof` that no stdlib-only design could ever pass. `untested legal candidates` are `Stat representation/allocation removal` (expected cost: a compiler data-layout/constructor or API change touching all callers and M6/M7 shape checks), `compiler-side RC/drop/accessor work` (expected cost: a compiler-source change with fixed-point and seed rebuild and possible effects on F049/F070 and other workloads), a `new stdlib API` (expected cost: a public export/API change with M6/M7/export guard updates and caller updates), and `relaxing M6/M7 declarations` (expected cost: a policy and structural-guard change with revalidation of the stat/dir fault tests); these require a `separate charter` and decision.

Fresh matched k44-tree `json_filter` baseline: commands `bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload json_filter --out /tmp/k45_json_baseline.md` and `bash benchmarks/workloads/run.sh --check`; conditions host `hakim-linux`, AMD Ryzen 9 9950X3D, 32 cores, gcc 15.2.1, rustc 1.99.1, Python 3.14.11, seed `current/frozen.clif`, N=9 with one warm-up, `quiet host` at start (no process above 5% CPU), caps `32 GB vmem` run and `4 GB compile`, `60 s watchdog`, `output equality` checked with `cmp` before timing, empty-process floor `0.000798` s, peak RSS at 1600000 Talma `107296` KiB, C-O0 `107792` KiB, C-O2 `107556` KiB, Rust `108160` KiB. Largest size 1600000 medians: Talma `0.140644` s, C-O0 `0.243268` s, C-O2 `0.070222` s, Rust `0.050229` s, ratios T/C-O0 `0.58x`, T/C-O2 `2.00x`, T/Rust `2.80x`, output `145600 39028`; min and variance rows: Talma min `0.137152` var `2.902e-06`; C-O0 min `0.241427` var `1.984e-06`; C-O2 min `0.069819` var `9.927e-08`; Rust min `0.049507` var `1.023e-07`. Size 400000 medians: Talma `0.034968`, C-O0 `0.061321`, C-O2 `0.018250`, Rust `0.013184`, ratios `0.57x`, `1.92x`, `2.65x`, output `36400 16383`, mins `0.033932`, `0.060292`, `0.017804`, `0.012652`, variances `3.286e-07`, `2.157e-07`, `4.890e-08`, `1.283e-07`. Size 100000 medians: Talma `0.009274`, C-O0 `0.016015`, C-O2 `0.005059`, Rust `0.003915`, ratios `0.58x`, `1.83x`, `2.37x`, output `9100 8082`, mins `0.009036`, `0.015780`, `0.004954`, `0.003805`, variances `4.213e-08`, `1.815e-08`, `3.099e-08`, `1.971e-08`. Scaling step ratios `3.77x` and `4.02x`.

Profiling with `perf version 7.3.9` and `perf_event_paranoid=2`: `LC_ALL=C perf stat -e instructions:u,cycles:u -- <binary> 1600000` on `/tmp/k45_prof/json_talma`, `/tmp/k45_prof/json_c2`, and `/tmp/k45_prof/json_rs` (five runs each) had no skip and no scaling metadata. Median counts: Talma `instructions:u` `3,172,584,692` and `cycles:u` `742,556,370`; C-O2 `instructions:u` `2,090,897,343` and `cycles:u` `360,612,526`; Rust `instructions:u` `1,397,727,920` and `cycles:u` `251,576,501`; ratios Talma/C-O2 `1.52x` instructions and `2.06x` cycles, Talma/Rust `2.27x` instructions and `2.95x` cycles; user/sys medians Talma `0.136432`/`0.002003` s, C-O2 `0.065400`/`0.004279` s, Rust `0.045519`/`0.004035` s; `page-faults:u` `446`, `452`, `465`. `LC_ALL=C perf record -o /tmp/k45_prof/talma.perf.data -- /tmp/k45_prof/json_talma 1600000` captured `563 samples`, event count approx `752,742,585`, lost samples 0; `perf report --stdio --no-children` shares: `jExpect` `21.10%`, `jNumGo` `17.11%`, `digGo` `16.56%`, `appStr` `16.07%`, `appNum` `8.67%`, `jRec` `5.59%`, `revRange` `3.90%`, `jStrGo` `3.43%`, `genGo` `3.32%`, `jHex4` `3.07%`, `jArrayGo` `0.72%`, giving generation `48.52%` and parse/filter `51.02%`. A scratch phase clock copy `/tmp/k45_prof/json_filter_phase2.talma` is a scratch instrument whose totals are `not production timing`; output parity is exact `145600 39028`, production median `0.139842` s, scratch median `0.138417` s (`-1.02%`), and `instrumentation overhead` is `+3,325` instructions; phase medians over 11 runs: init `0.000240` ms, alloc `0.003080` ms, `generation` `69.658059` ms, `parse/filter` `68.607643` ms, `output` `0.016110` ms, dealloc `0.164919` ms, total inside main `137.908784` ms, process start/loader about `0.508` ms. The `heap interposer` `HEAPCOUNT` run reports Talma `2 malloc` and `2 free`, `204,800,128` malloc bytes, C-O2 malloc=2 free=1, Rust malloc=10 free=11 calloc=1 realloc=2; allocation/drop is about 0.12% and no RC samples appear, so `allocation/RC/drop` is small in the split; `libc` and `syscall` work is bounded by the measured user/sys split and the heap call counts. Instruments `cannot see`: user instruction counts exclude `kernel time`; sampling gives no `line-level` cost without symbols and inlines C-O2/Rust phases; the scratch clock adds clock reads and code-layout change; the heap interposer sees libc malloc/free only and cannot see compiler-generated `scalar/stack` work, RC imbalance, or `overreads`. Ranked `dominant` components are `generation` (about half; digit conversion and string append) and `parse/filter` (about half; literal match and number parse), while start/loader, allocation, drop, and output are small and `not separated` page-touch cost inside generation remains mixed with byte-loop work; a future `T-W3` charter should target those two dominant components, with candidates: digit conversion/append lowering in `T-W3` (expected cost compiler or stdlib helper work, modest CLIF/.text change; falsifier: below 10% json_filter median reduction or instruction-count gain with output mismatch); literal match and number parse optimization in `T-W3` (expected cost parser/codegen work, higher complexity; falsifier: below 10% json_filter median reduction, regression on another workload, or output mismatch); allocation/RC/drop removal is not a ranked T-W3 candidate because the measured share is about 0.12% and its upper bound is far below the dominant gap. `no T-W3 code change in k45`.

### K45 Phase 1 L4 STOP experiment table

| variant | mechanism | CLIF bytes | .text bytes | matched N=9 median | pinned interleaved median | N=21 or instructions | output parity and guards | decision |
|---|---|---:|---:|---:|---:|---|---|---|
| `v0` baseline parent k44 | parent k44 seed and tree | `65,593` B | `11,387` B | `0.011655` s | `10.591` ms | N=21 `0.011534` s | output `16384 40 802777`, exact parity | baseline |
| `vA word-8 loops` | word-8 NUL scan and copy loops in stdlib path/stat/dir | `68,869` B (`+3,276 B`) | `11,747` B (`+360 B`) | `0.010857` s (`-6.85%`) | `10.081` ms (`-4.8%`) | N=21 `0.010926` s (`-5.27%`) | exact parity | rejected: below the 10% payoff and CLIF/.text moved opposite the study estimate |
| `vB` | word loops with NUL scans disabled | `+5,894 B` | `+152 B` | `-6.7%` | not recorded | not recorded | NUL semantics broken | rejected: broken NUL semantics and still below 10% |
| `vC` | 32-byte unrolled copies | `+6,369 B` | `+568 B` | unpinned `0.010337` s | not recorded | instruction count `25,826,253` vs `vA` `25,824,358` | same output | rejected: no instruction reduction and no gain |
| `vH` | skip stat copy | `+2,966 B` | `+288 B` | not recorded | `10.080` vs `10.591` ms (`-4.8%`) | not recorded | out-of-bounds write | rejected: API overreach and out-of-bounds write |
| `vMax` | maximal broken diagnostic | `+2,658 B` | `-8 B` | not recorded | `9.840` vs `10.738` ms (`-8.36%`) | not recorded | output parity yes; NUL/validation/API semantics broken by construction | rejected: semantics-breaking upper bound still misses 10% |
| `vG` | no-libc-stat floor | `+2,074 B` | `+144 B` | not recorded | `1.964` ms | cycles `4.47M` vs `vA` `7.16M` and parent `9.68M` | parity fails by construction | instrument floor only; not a legal candidate |

### K45 json_filter fresh baseline table

| size | Talma min/med/var | C-O0 min/med/var | C-O2 min/med/var | Rust min/med/var | T/C-O0 | T/C-O2 | T/Rust | output |
|--:|--:|--:|--:|--:|--:|--:|--:|---|
| 100000 | `0.009036` / `0.009274` / `4.213e-08` | `0.015780` / `0.016015` / `1.815e-08` | `0.004954` / `0.005059` / `3.099e-08` | `0.003805` / `0.003915` / `1.971e-08` | `0.58x` | `1.83x` | `2.37x` | `9100 8082` |
| 400000 | `0.033932` / `0.034968` / `3.286e-07` | `0.060292` / `0.061321` / `2.157e-07` | `0.017804` / `0.018250` / `4.890e-08` | `0.012652` / `0.013184` / `1.283e-07` | `0.57x` | `1.92x` | `2.65x` | `36400 16383` |
| 1600000 | `0.137152` / `0.140644` / `2.902e-06` | `0.241427` / `0.243268` / `1.984e-06` | `0.069819` / `0.070222` / `9.927e-08` | `0.049507` / `0.050229` / `1.023e-07` | `0.58x` | `2.00x` | `2.80x` | `145600 39028` |

Peak RSS at 1600000: Talma `107296` KiB, C-O0 `107792` KiB, C-O2 `107556` KiB, Rust `108160` KiB. Empty-process floor `0.000798` s. Quiet host at start, caps `32 GB vmem` run and `4 GB compile`, `60 s watchdog`, and byte-equal `cmp` output at all three sizes.

### K45 json_filter profiling table

| component | instrument | measured value | share or note |
|---|---|---:|---|
| generation | scratch phase clock / `perf report` | `69.658059` ms / `48.52%` | dominant; `digGo` `16.56%`, `appStr` `16.07%`, `appNum` `8.67%`, `revRange` `3.90%`, `genGo` `3.32%` |
| parse/filter | scratch phase clock / `perf report` | `68.607643` ms / `51.02%` | dominant; `jExpect` `21.10%`, `jNumGo` `17.11%`, `jRec` `5.59%`, `jStrGo` `3.43%`, `jHex4` `3.07%`, `jArrayGo` `0.72%` |
| output | scratch phase clock | `0.016110` ms | about 0.01% |
| allocation | scratch phase clock / heap interposer | `0.003080` ms / `2 malloc`, `2 free`, `204,800,128` bytes | about 0.002% call cost; page-touch cost inside generation not separated |
| deallocation / RC / drop | scratch phase clock / heap interposer / `perf report` | `0.164919` ms | about 0.12%; no RC samples; interposer sees libc malloc/free only |
| process start/loader | wall minus in-main total | about `0.508` ms | about 0.37% |
| libc or syscall | `perf stat` user/sys medians | `0.136432`/`0.002003` s; `page-faults:u` `446` | user instruction counts exclude kernel time; syscall work small |
| scratch overhead | wall comparison and perf count | scratch `0.138417` s vs production `0.139842` s (`-1.02%`); `+3,325` instructions | scratch totals are `not production timing` |

The scratch phase clock is `/tmp/k45_prof/json_filter_phase2.talma`; production output parity is exact `145600 39028`. The heap interposer output is `HEAPCOUNT` with C-O2 malloc=2 free=1 and Rust malloc=10 free=11 calloc=1 realloc=2. Instrument limits: user instruction counts exclude `kernel time`; sampling gives no `line-level` cost and inlines C-O2/Rust phases; the scratch clock adds clock reads and code-layout change; the heap interposer cannot see compiler-generated `scalar/stack` work, RC imbalance, or `overreads`; page-touch cost inside generation is `not separated` from byte-loop work. Ranked `dominant` components are `generation` and `parse/filter`; start/loader, allocation, drop, and output are small. Future `T-W3` candidates ranked by expected effect: digit conversion and append lowering, then literal match and number parse optimization; allocation/RC/drop removal is not ranked because its measured share is about 0.12%. No `T-W3` code change lands in k45.

## talma_k46 T-W3 append-copy unroll peephole

The `talma_k46` tier is the T-W3 append-copy unroll peephole increment. It rotates `talma_k45` into retained `tiers/talma_k45/` (89 files, copy identity 89/89, 89 pinned sha256 rows; the repository holds 99 retained tiers), keeps 90 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (`current/lib/cmp/emit.talma`, sha256 `ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99` replacing parent `1c95d0aed805ce453e1fd4afad7626af6f920cdcb9de6808945a360bda5a43bc`), leaves 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), and regenerates `current/frozen.clif` to `1439400` bytes sha256 `67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35` from parent `1408892` bytes sha256 `6e92554038a2a8edae011316bc512bc7882c61600af46d2dcfaed7472420fa70`; the immediate-parent fixed point from `tiers/talma_k45/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_digit_append.py` (emitting `K46 T-W3 DIGIT-APPEND OK`), adds the `B-DIGIT-APPEND-LOWERING` step, adds `K46a`, retires `K45a` one-to-one, and keeps the three-layer architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. Phase 1 tested candidate 1 constant-divisor strength reduction (rejected: no measurable gain; multiply-high/shift was already strength-reduced by Cranelift), candidate 2 shared quotient/remainder (rejected: already merged by Cranelift GVN) and selected candidate 3 append-copy unroll (8 byte lanes, no word-size read, no out-of-bounds read); the matched N=9 `json_filter` median moved from `0.140971` s parent to `0.124945` s child (`-11.37%`) with output parity `9100 8082`, `36400 16383`, `145600 39028` at 100000/400000/1600000 records; the interleaved prototype median moved from `0.139005` s to `0.123478` s (`-11.17%`), instructions:u from `3,172,584,692` to `2,943,784,665`, cycles:u from `742,960,209` to `656,172,619`; json_filter CLIF bytes `29,379` to `30,934` (`+1,555`), appStr `631` to `2,186`, host `.text` `6,087` to `6,287` (`+200`). Guards cover empty, one-byte, embedded-escape, long, non-NUL, `INT64_MIN`, and `INT64_MAX` probes; `T-W3` remains `not met` with thresholds unchanged (`1.77x` T/C-O2, `2.49x` T/Rust, median above 0.080 s). Other workload targets remain met (`T-W1`, `T-W2`, `T-W4`, `T-W5`); matched `literal_search`, `dir_walk`, `expr_interp`, and `sort_map` deltas are recorded. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile median `0.207853` s to `0.188251` s (`-9.43%`), peak RSS `126332` to `120452` KiB, malloc `2663086` to `2651623`, free `55` to `34517` (`self-compile free` exemption), live `2663031` to `2617106`, requested `95133680` to `95085944`, with no non-free metric above 10% and no scaling fixtures regression; the same-session k45 parent self-compile is `0.191173` s to `0.188135` s (`-1.59%`) with peak RSS `120216` to `120100` KiB. Valgrind `--leak-check=no` reports `0 errors from 0 contexts` and no leak cleanliness is claimed. `linux-glibc-x86_64` is assembled on this host; `linux-glibc-aarch64` is not assembled on this host and aarch64 execution is not measured on the x86_64 host; CLIF is target-independent. The falsifier is a matched `json_filter` median reduction below the 10% payoff, output mismatch, semantic edge-case failure, another workload target regression, self-compile strict child-below-parent failure, or fixed-point failure; none occurred. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena; no timing threshold; no CI timing assertion; no committed workload record rewrite in k46; matched parent/child json_filter rerun is recorded; k31 workload record preserved. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`.

The Phase 1 experiment table is:

| variant | mechanism | CLIF bytes | .text bytes | matched N=9 median | instructions:u and cycles:u | parity and guards | decision |
|---|---|---:|---:|---|---|---|---|
| parent k45 baseline | `tiers/talma_k45/frozen.clif` and pre-edit `current/` | `29,379` json_filter | `6,087` | `0.139005` s interleaved / `0.140971` s matched parent | `3,172,584,692` instructions, `742,960,209` cycles | output `9100 8082`, `36400 16383`, `145600 39028` exact | baseline |
| candidate 1 constant-divisor strength reduction | explicit signed multiply-high/shift with sign correction for constant `idiv`/`irem` in `digGo` and constant remainders in `genGo`, fallback for zero, ±1, powers of two, and non-constants | `30,840` json_filter (`+1,461`) | `6,087` (`0`) | `0.140149` s parent vs `0.141159` s variant (`+0.72%`) | `3,172,584,691` instructions, `746,185,781` cycles | exact output parity at 100000/400000/1600000 records | rejected: no measurable gain because the backend already emitted the same multiply-high/shift with sign correction |
| candidate 2 shared quotient/remainder | one shared `sdiv` quotient and `x - q*10` remainder for matched `idiv`/`irem` pair in `digGo`, fallback for unmatched shapes | `29,356` json_filter (`-23`) | `6,087` (`0`) | `0.138860` s parent vs `0.140126` s variant (`+0.91%`) | `3,172,584,697` instructions, `745,588,227` cycles | exact output parity at all three sizes; divisor-10 signed semantics exact including `INT64_MIN` | rejected: no measurable gain because Cranelift GVN already merged quotient and remainder |
| candidate 3 append-copy unroll hand-CLIF | 8-lane byte-copy unroll for the `appStr`-shaped NUL-terminated loop, sequential byte loads with terminator check before each store, no word-size read and no out-of-bounds read | `30,934` json_filter (`+1,555`), appStr `2,186` (`+1,555`) | `6,287` (`+200`) | `0.139923` s parent vs `0.124371` s variant (`-11.11%`) | `2,943,784,662` instructions, `657,580,522` cycles | exact output parity at all three sizes | selected: meets the 10% payoff and exact semantics |
| candidate 3 compiler-source lowering | conservative `k46AppendLoopInfo` precondition matcher and `k46EmitAppendLoop` emitter in `current/lib/cmp/emit.talma` with existing T22 fallback for any non-matching shape | `30,934` json_filter (`+1,555`), appStr `2,186` (`+1,555`) | `6,287` (`+200`) | `0.139005` s parent vs `0.123478` s variant (`-11.17%`) | `2,943,784,665` instructions, `656,172,619` cycles | exact output parity at all three sizes; empty/one-byte/escape/long/non-NUL/high-byte/alias probes exact; fallback unchanged | selected and landed |

The selected lowering emits eight sequential single-byte load lanes at source offsets 0..7 and tests each byte for zero before storing the previous byte and before any later lane load; no word-size or out-of-bounds read is added. The store block for byte k runs before the load for byte k+1, preserving overlap/alias behavior, and the stored value is the loaded `i8` preserving all eight bits. The exit for lane k returns `at + k` and stores only bytes 0..k-1; the back edge advances `at` and `s` by 8. The precondition requires exactly three parameters in order `(p, at, s)`, a `loadI8 s` let binder, `icmpEq b 0`, then branch returning `at`, and a store/self-tail-call body `storeI8 b (iadd p at)` with `(self p (iadd at 1) (iadd s 1))`; any other shape uses the existing T22 emission unchanged. The semantic edge-case probes compile and run parent and child: `DIGIT_PROBE` covers `0`, `1`, `9`, `10`, `99`, `100`, `12345`, `99999`, `-1`, `-9`, `-10`, `-12345`, `INT64_MIN`, and `INT64_MAX`; `APPEND_PROBE` covers empty, one-byte, multi-byte lanes 2/7/8/9/16, embedded escape bytes, a long 100-byte string, high-bit non-NUL bytes, and same-allocation disjoint alias; `GUARD` verifies the non-matching `copyFallback` with `at + 2` stays old-shape unchanged. The new runner `current/test/t_w3_digit_append.py` emits `K46 T-W3 DIGIT-APPEND OK`, records before-failing parent evidence `BEFORE parent=old_shape result=failed-as-expected diagnostic=appStr unroll lane loads=1 expected 8`, verifies the 8-lane positive invariant on child `appStr` and `copyGo`, and fires fault compilers `disabled` (old shape re-emitted), `wrong_exit` (exit offset wrong; append probe output mismatch), and `wrong_stride` (stride constant removed from unrolled loop). Its Valgrind child `--leak-check=no` arm reports `0 errors from 0 contexts` with leak cleanliness not asserted. The regenerated `current/COMPILER_BENCHMARK.md` uses `--parent-seed tiers/talma_k14/frozen.clif` and records parent k14 to child self-compile median `0.207853` s to `0.188251` s (`-9.43%`), peak RSS `126332` to `120452` KiB, malloc `2663086` to `2651623`, free `55` to `34517` under the `self-compile free` exemption, live `2663031` to `2617106`, requested bytes `95133680` to `95085944`, with no non-free metric above 10% and maximum scaling fixture increase `+3.34%` (single M=250); the same-session k45 parent run `--parent-seed tiers/talma_k45/frozen.clif` records self-compile `0.191173` s to `0.188135` s (`-1.59%`), peak RSS `120216` to `120100` KiB, identical malloc/free/live/requested counts, and maximum scaling fixture increase `+1.76%` (single M=500). The matched other-workload runs into `/tmp` show `literal_search` `0.138573` s parent to `0.139788` s child (`+0.88%`, `T-W1` met), `dir_walk` `0.011189` s to `0.011679` s (`+4.38%`, `T-W2` met), `expr_interp` `0.088235` s to `0.087782` s (`-0.51%`, `T-W4` met), and `sort_map` `0.233626` s to `0.203053` s (`-13.09%`, `T-W5` met); those four compiled CLIF outputs are byte-identical parent/child and the differences are run-to-run variance. `T-W3` remains `not met` at `0.124945` s with `1.77x` T/C-O2 and `2.49x` T/Rust; thresholds are unchanged. The new runner records `linux-glibc-x86_64` assembly on this host; `linux-glibc-aarch64` is not assembled on this host because the assembler requires a matching host architecture, and aarch64 execution is not measured on the x86_64 host; emitted CLIF has no target marker and is target-independent. The falsifier is a matched `json_filter` median reduction below 10%, output mismatch, semantic edge-case failure, another workload target regression, compiler self-compile strict child-below-parent failure, or fixed-point failure; none occurred in this session.

The k42 control-spread assertion correction is recorded in k46. The before literal was `parent_control_spread_kib=420 child_control_spread_kib=324`; the tier history: k42 428/552, k43 156/584, k44 420/324, k45 420/324 uses the fixed parent `tiers/talma_k41/frozen.clif`. The same-tree rerun evidence: spread 384 and 164 KiB with identical deterministic series in `multi_compile.py`; implementer observed samples: 300/452, 272/368, 460, 148, 268. Exact equality on these two fields is not a deterministic invariant; this correction is independent of the T-W3 lowering candidate. The replacement assertion is numeric presence in gate and validator: `parent_control_spread_kib=[0-9]+ child_control_spread_kib=[0-9]+` in `current/check-step.sh`, and validator diagnostic `FIXED line missing or non-numeric parent_control_spread_kib` or `FIXED line missing or non-numeric child_control_spread_kib` in `current/test/loader_root_pairs_release.py`. New fault arms missing_control_spread and nonnumeric_control_spread are added; k42faults count 9 -> 11. The peak_rss_growth_above_control_spread and series_identical remain unchanged and are still executed. The FIXED deterministic fields, cycle counts, release deltas, heap/source/isolated tokens, all other K42 tokens and fault arms remain byte-identical except the two new fault arms and count updates; no other inherited assertion, pin, or fault arm was changed except the two new arms and their counts. Frozen `tiers/talma_k45/check-step.sh` and earlier tiers retain the literal as historical evidence and were not rewritten.

## talma_k47 T-W3 literal-match lowering

The `talma_k47` tier is the T-W3 literal-match lowering increment. It rotates `talma_k46` into retained `tiers/talma_k46/` (90 files, copy identity 90/90, 90 pinned sha256 rows; the repository holds 100 retained tiers), keeps 91 files in `current/`, changes 1 changed compiler-source file among 19 compiler source files (`current/lib/cmp/emit.talma`, sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb` replacing parent `ee9a73efcfa1f7614064b87705b44081312e47ef3de7c955654e839c1486cd99`), leaves 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), and regenerates `current/frozen.clif` to `1478585` bytes sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46` from parent `1439400` bytes sha256 `67b1b573544f33221cf65ecf5a87fa1d2b7bc7855223b4fc012cb08a2744dd35`; the immediate-parent fixed point from `tiers/talma_k46/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_parse_lowering.py` (emitting `K47 T-W3 PARSE-LOWERING OK`), adds the `B-PARSE-LOWERING` step, adds `K47a`, retires `K46a` one-to-one, and keeps the three-layer architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The selected `literal-match loop lowering` recognizes the `jExpect`-shaped NUL-terminated literal-match loop and emits `8 sequential byte lanes` with each lane testing the literal byte for zero before the corresponding input load and before any later lane load, `no word-size read`, and `no read past the literal terminator`; the load order keeps `overlapping literal/input` behavior exact, and any shape outside the preconditions falls back to the existing T22 emission unchanged. Guards cover `empty`, `one-byte`, `seven`, `eight`, `nine`, `sixteen`, `long`, `NUL terminator`, `mismatch at each lane`, `overlapping literal/input`, and `high-bit bytes` probes.

Step 0 profile refresh on the merged k46 tree used `LC_ALL=C perf stat -e instructions:u,cycles:u -- /tmp/k47_prof/json_talma 1600000` five times and `LC_ALL=C perf record -o /tmp/k47_prof/talma.perf.data -- /tmp/k47_prof/json_talma 1600000`, with `perf version 7.3.9` and `perf_event_paranoid=2`. `488 samples` with `lost samples 0` gave `jExpect 23.09%`, `digGo 19.23%`, `jNumGo 15.68%`, `appStr 13.32%`, `jRec 7.84%`, `revRange 6.05%`, `appNum 5.06%`, `jStrGo 4.53%`, `genGo 2.95%`, `jHex4 2.04%`, and `jArrayGo 0.20%`, for `generation 46.61%` and `parse/filter 53.38%`; median instruction count was `2,943,784,662` and median cycle count was `657,411,682`. This profile is measurement evidence, not a production timing record; user instructions exclude kernel time, sampling has no line-level cost and inlines C peers, and the profile is x86_64 only.

| profile symbol | share |
|---|---:|
| jExpect | 23.09% |
| digGo | 19.23% |
| jNumGo | 15.68% |
| appStr | 13.32% |
| jRec | 7.84% |
| revRange | 6.05% |
| appNum | 5.06% |
| jStrGo | 4.53% |
| genGo | 2.95% |
| jHex4 | 2.04% |
| jArrayGo | 0.20% |
| generation total | 46.61% |
| parse/filter total | 53.38% |

The Step 0 profile refresh table is above.

The Phase 1 experiment table is:

| variant | mechanism | CLIF bytes | .text bytes | matched N=9 median | instructions:u and cycles:u | parity and guards | decision |
|---|---|---:|---:|---|---|---|---|
| parent k46 baseline | `tiers/talma_k46/frozen.clif` and pre-edit `current/` | `30,934` json_filter | `6,287` | `0.123934` s matched parent | `2,943,784,658` instructions, `656,693,281` cycles | output `9100 8082`, `36400 16383`, `145600 39028` exact | baseline |
| candidate 1 paired signed range-check lowering | exact `(isub x C1) ule (C2 - C1)` for `(iand (icmpGe x C1) (icmpLe x C2))`, signed constants in either operand order, `C1 <= C2` | `30,714` json_filter (`-220`) | `6,247` (`-40`) | `0.123876` s parent vs `0.125016` s variant (`+0.92%`) | `2,943,784,658` parent vs `2,836,020,884` variant instructions, `656,693,281` parent vs `662,776,876` variant cycles | exact output parity at all three sizes; wrap and boundary probes exact | rejected: `below 10%` payoff, median slightly above parent |
| candidate 2 literal-match loop lowering | 8-lane sequential byte unroll of the `jExpect`-shaped loop with literal zero test before input load and fallback unchanged | `33,228` json_filter (`+2,294`), jExpect `764` to `3,058` (`+2,294`) | `6,567` (`+280`) | `0.123836` s parent vs `0.105048` s variant (`-15.17%`) | `2,943,784,658` parent vs `2,759,784,624` variant instructions, `655,708,644` parent vs `547,536,074` variant cycles | exact output parity at all three sizes; empty/one-byte/seven/eight/nine/sixteen/long/mismatch/alias/high-bit probes exact; fallback unchanged | `selected` and landed |
| candidate 2 compiler-source lowering | conservative `k47mExpectLoopInfo` precondition matcher and `k47mEmitExpectLoop` emitter in `current/lib/cmp/emit.talma` with existing T22 fallback | `33,228` json_filter (`+2,294`) | `6,567` (`+280`) | `0.123934` s parent vs `0.104698` s child (`-15.52%`) | `2,943,784,662` parent vs `2,759,784,624` child instructions | exact output parity at 100000/400000/1600000 records; probes exact; fallback CLIF unchanged | `selected` and landed |


| matched run | parent k46 | child k47 | delta | note |
|---|---:|---:|---:|---|
| json_filter 1,600,000 Talma median | `0.123934` s | `0.104698` s | `-15.52%` | output byte-equal |
| json_filter 1,600,000 T/C-O2 | `1.78x` | `1.49x` | `-0.29x` | `T-W3` threshold `1.25x` |
| json_filter 1,600,000 T/Rust | `2.50x` | `2.10x` | `-0.40x` | `T-W3` threshold `1.50x` |
| json_filter CLIF bytes | `30,934` | `33,228` | `+2,294` | jExpect `764` to `3,058` |
| json_filter host .text bytes | `6,287` | `6,567` | `+280` | size command, host cc |

Matched N=9 `json_filter` runs at 1,600,000 records moved from `0.123934` s parent to `0.104698` s child (`-15.52%`) with byte-identical output `9100 8082`, `36400 16383`, and `145600 39028` at 100000/400000/1600000 records; ratios are `1.49x` T/C-O2 and `2.10x` T/Rust. `T-W3` remains `not met` with `thresholds unchanged`: median `0.104698` s is above `0.080` s, T/C-O2 is above `1.25x`, and T/Rust is above `1.50x`. The new runner emits `K47 T-W3 PARSE-LOWERING OK`, records before-failing parent evidence, checks the 8-lane positive invariant, covers the semantic edge probes above, runs the `json_filter` parity check at all three sizes, runs a `Valgrind` child `--leak-check=no` arm reporting `0 errors from 0 contexts` with `no leak cleanliness is claimed`, and fires fault compilers `disabled`, `wrong_exit`, and `wrong_stride`. The other workload matched runs into `/tmp` showed `literal_search` `0.136083` s to `0.136874` s (`+0.58%`, `T-W1` met), `dir_walk` `0.011603` s to `0.011378` s (`-1.94%`, `T-W2` met), `expr_interp` `0.088066` s to `0.087268` s (`-0.91%`, `T-W4` met), and `sort_map` `0.184741` s to `0.246127` s (`+33.20%`) with a rerun `0.194925` s to `0.226564` s (`+16.23%`) and identical compiled CLIF; direct interleaved timing of the two identical-code binaries gave medians `0.208793` s and `0.204825` s, so the sort_map difference is session noise and `T-W5` remains met. The four non-json_filter workloads compile to byte-identical CLIF parent and child. The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile median `0.207305` s to `0.187963` s (`-9.33%`), peak RSS `130744` to `123964` KiB, malloc `2737170` to `2725402`, free `55` to `35088` under the `self-compile free` exemption, live `2737115` to `2690314`, requested bytes `97470960` to `97421840`, with `no non-free metric above 10%` and all scaling fixtures within the margin; maximum scaling fixture increase `+1.03%`; the same-session k46 parent comparison records `0.189011` s to `0.187436` s (`-0.83%`), peak RSS `123528` to `123704` KiB, identical allocation counts, and maximum scaling increase `+4.44%`. `linux-glibc-x86_64` is assembled on this host; `linux-glibc-aarch64` is not assembled on this host and `aarch64 execution is not measured on the x86_64 host`; CLIF is target-independent. Instrument limits: workload timing includes process start and cannot separate generation, parsing, and output phases; the profile user instruction count excludes kernel time and sampling has no line-level cost and inlines C peers; Valgrind uses `--leak-check=no` and cannot assert leak cleanliness.

The falsifier is a matched `json_filter` median reduction below the `10% payoff`, output mismatch, semantic edge-case failure, another workload target regression, compiler self-compile strict child-below-parent failure, or fixed-point failure; none occurred. `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k47`; `matched parent/child json_filter rerun is recorded`; `k31 workload record preserved`. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, and `current/test/build_frozen_history_manifest.py`.

## talma_k48 STOP record and latency-bound analysis

The `talma_k48` tier is the record-only STOP record and latency-bound analysis tier. It rotates `talma_k47` into retained `tiers/talma_k47/` (91 files, copy identity 91/91, 91 pinned sha256 rows; the repository holds 101 retained tiers), keeps 91 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb`), and `current/frozen.clif` (1478585 bytes, sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46`) are byte-identical to `tiers/talma_k47/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k47/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K48a`, retires `K47a` with one-to-one replacement `K48a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-PARSE-LOWERING` and `current/test/t_w3_parse_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k47/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k48`; the `k31 workload record preserved` values and conditions stay unchanged.

Step 0 accepted post-k47 profile refresh used `perf version 7.3.9`, `perf_event_paranoid=2`, x86_64, 32 logical CPUs; five `LC_ALL=C perf stat -e instructions:u,cycles:u -- /tmp/k48_prof/json_talma 1600000` runs had median `instructions:u` `2,759,784,624` (runs `2759784614, 2759784620, 2759784624, 2759784626, 2759784638`) and median `cycles:u` `548,819,557` (runs `548466507, 548676009, 548819557, 552208950, 556215627`); `LC_ALL=C perf record -o /tmp/k48_prof/talma.perf.data -- /tmp/k48_prof/json_talma 1600000` captured `422 samples`, event count approx `551,152,856`, `Total Lost Samples: 0`. Accepted per-symbol shares are:

| profile symbol | share |
|---|---:|
| digGo | 21.07% |
| appStr | 17.40% |
| jNumGo | 16.57% |
| jExpect | 12.46% |
| jRec | 9.54% |
| appNum | 7.44% |
| revRange | 6.74% |
| jStrGo | 3.18% |
| jHex4 | 2.69% |
| genGo | 2.36% |
| jArrayGo | 0.49% |
| unknown | 0.06% |
| generation total | 55.01% |
| parse/filter total | 44.93% |

Sampling-noise caveat: per-symbol shares vary run-to-run at `422 samples`. An independent rerun with the same `422 samples` produced `digGo` `20.32%`, `appStr` `14.77%`, `jNumGo` `16.70%`, `jExpect` `12.99%`, `jRec` `6.17%`, `appNum` `11.08%`, `revRange` `5.43%`, `jStrGo` `3.93%`, `jHex4` `4.91%`, `genGo` `3.69%`, and `generation` about `55.3%` / `parse/filter` about `44.7%`. The robust conclusion is the ~55/45 generation/parse split and dominance of `digGo`, `appStr`, `jNumGo`, and `jExpect`, not individual percentages to 0.01%.

Parent baseline command `bash benchmarks/workloads/run.sh --seed current/frozen.clif --workload json_filter --out /tmp/k48_json_parent.md`; matched N=9 median `0.106065` s (min `0.105395`, var `8.392e-07`), T/C-O2 `1.48x`, T/Rust `2.06x`, byte-equal output `9100 8082`, `36400 16383`, `145600 39028` and byte-equal peers. The pre-stated 10% threshold corrected to `<= 0.0954585` s (`0.106065 * 0.9`); the rounded boundary `<= 0.095459` s differs by 0.5 µs and no decision changes.

| variant | mechanism | json_filter CLIF bytes | host `.text` bytes | matched N=9 median | instructions:u / cycles:u | parity and guards | decision |
|---|---|---:|---:|---|---|---|---|
| parent k47 baseline | `current/frozen.clif` and pre-edit `current/` | `33,228` | `6,567` | `0.106065` s | `2,759,784,624` / `548,819,557` | output `9100 8082`, `36400 16383`, `145600 39028`, byte-equal peers | baseline |
| candidate 1 `jNumGo` 8-lane unroll | `k48nNumParseLoopInfo` matcher and `k48nEmitNumParseLoop` emitter in scratch `emit.talma`; 8 sequential lanes, masked byte load per lane, 48..57 test before accumulate, per-lane finish path with `storeI64` to matched address, T22 fallback unchanged | `36,588` (`+3,360`); `jNumGo` `1,088` -> `4,448` | `7,695` (`+1,128`) | `0.107000` s (`+0.88%`) | `2,818,161,791` / `553,338,347` | exact parity at all three sizes; only `jNumGo` changed in CLIF; assembler accepted | rejected: median above parent; objdump shows five callee-saved register spills and duplicated per-exit accumulate sequences; instructions +2.12% |
| candidate 2 `digGo` 8-lane + pointer carry | `k48dDigitLoopInfo` matcher and `k48dEmitDigitLoop` emitter; 8 sequential lanes carrying `q = p+i`, `n==0` test before each store, same `srem`/`sdiv` by 10, `ireduce.i8`/`store.i8`, T22 fallback unchanged | `35,159` (`+1,931`); `digGo` `615` -> `2,546` | `7,063` (`+496`) | `0.101238` s (`-4.55%`) | `2,686,757,175` / `523,334,891` | exact parity at all three sizes; only `digGo` changed in CLIF; assembler accepted | rejected: below the 10% payoff |
| candidate 3 `appStr` 8->16 lane extension | extend k46 append-copy unroll in scratch `emit.talma` from 8 to 16 lanes; same zero-before-store and later-load order, no word-size read, no out-of-bounds read, T22 fallback unchanged | `35,129` (`+1,901`); `appStr` `2,122` -> `4,023` | `6,807` (`+240`) | `0.103923` s (`-2.02%`) | `2,745,384,618` / `541,101,587` | exact parity at all three sizes; only `appStr` changed in CLIF; assembler accepted | rejected: below the 10% payoff |

Each candidate was a scratch compiler under `/tmp/talma-k48/` compiled from modified `emit.talma` with the k47 compiler, assembled with the unmodified `assembler/target/release/talma_assembler`, and timed via `bash benchmarks/workloads/run.sh --seed <candidate_clif_A> --workload json_filter --out /tmp/k48_json_candN.md`; parity was checked via `cmp` before timing at all three sizes, the quiet-host check passed, and caps were `32 GB run / 4 GB compile / 60 s watchdog`. Per-candidate synthetic edge-probe suites were not run because no candidate passed the payoff gate. The prototype scratch trees were discarded and `no /tmp evidence remains`; `no PR or branch from the k48 attempt exists`. The discarded prototype CLIF/instruction claims are recorded as reported and verified by internal consistency and arithmetic; independent verification confirmed the baseline, profile split, corrected arithmetic, and internal consistency, but could not re-derive the discarded prototype CLIF/instruction claims because the scratch trees were discarded.

Instrument limits: single-host `time.perf_counter` process-lifecycle timings, one warm-up, N=9; perf excludes kernel time, has no line-level cost, inlines C peers, and is x86_64 only; the workload timing includes process start and cannot separate generation, parsing, and output phases; no leak-check or semantic-probe claim is made for the unlanded prototypes.

Falsifier result: all three tested candidates missed the 10% threshold; best was candidate 2 at `-4.55%` (`0.106065` -> `0.101238` s), so the pre-stated 10% payoff claim is `refute`d for the tested single-shape prototypes; a differently structured emission or a combined increment was not tested. Labeled latency-bound hypothesis: the surviving hot loops are latency-bound (`jNumGo` accumulator multiply chain, `digGo` divide-by-10 chain about `4-6 cycles per digit`) or close to the per-byte branch/store floor (`appStr` about `1.1 cycles per byte`); falsifier: a chartered exact implementation reaching `<= 0.0954585` s with byte parity and semantic probes passing. Conclusion: `no talma_k48 performance tier landed`; no compiler source, stdlib, seed, or benchmark source/runner/record change occurred; T-W3 remains `not met` at `0.104698` s with `thresholds unchanged`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k48`; `k31 workload record preserved`. Records and evidence are in `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/FREEZE_READINESS.md`, `current/PROPOSAL.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/gate_cost_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k49 T-W3 combined lowering

The `talma_k49` tier is the T-W3 combined lowering tier. It rotates `talma_k48` into retained `tiers/talma_k48/` (91 files, copy identity 91/91, 91 pinned sha256 rows; the repository holds 102 retained tiers), keeps 92 files in `current/`, and changes 1 changed compiler-source file among 19 compiler source files: `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`, parent k48 sha256 `875f142e4e3e323f64839bba5a5125ccb637af466a0305d1c01c8710988342fb`) adds `k49dDigitLoopInfo` and `k49dEmitDigitLoop` for the digGo 8 sequential lanes pointer-carry lowering, `k49rRevLoopInfo` and `k49rEmitRevLoop` for revRange 8-lane byte-swap loop unrolling, and extends the k46 append-copy unroll to 16 byte lanes; the other 18 unchanged compiler source files including `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`) are byte-identical to `tiers/talma_k48/`. `current/frozen.clif` is 1535983 bytes sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641` from parent seed `tiers/talma_k48/frozen.clif` (1478585 bytes sha256 `a0ec7c5e39023f10553c4539c12e0a69327ce71f83d342851edfff93052aba46`); the immediate-parent fixed point holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/test/t_w3_combined_lowering.py` emitting `K49 T-W3 COMBINED-LOWERING OK`, adds `B-COMBINED-LOWERING`, adds `K49a`, retires `K48a` one-to-one with replacement `K49a` (and preserves `K47a` ledger), keeps the three-layer gate architecture, all inherited `B-*` steps including `B-PARSE-LOWERING` and `B-DIGIT-APPEND-LOWERING`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

Phase 1 selected the combined T-W3 digit-conversion and append-copy lowering at the 6% threshold: json_filter CLIF bytes moved from 33,228 to 38,712 (delta 5,484; digGo 678 to 2,571, appStr 2,186 to 4,087, revRange 821 to 2,511), and host .text bytes moved from 6,567 to 7,575 (delta 1,008). Candidate 1 combined digGo plus appStr moved matched N=9 json_filter from 0.104724 s parent to 0.099709 s variant (-4.79%), instructions:u 2,759,784,620 to 2,672,357,180, cycles:u 551,562,190 to 522,717,259; candidate 2 added revRange and moved 0.104131 s parent to 0.095428 s variant (-8.36%), cycles median 498,421,988; the landed matched parent/child run moved 0.105498 s parent to 0.095273 s child (-9.69%) with the 6% payoff boundary <= 0.09916812 s, parity exact 9100 8082, 36400 16383, and 145600 39028 at 100000/400000/1600000 records. `T-W3` remains `not met` with `thresholds unchanged`: 0.095273 s is above 0.080 s, T/C-O2 is 1.36x, and T/Rust is 1.92x. Other matched workloads were literal_search 0.138943 s to 0.135792 s, dir_walk 0.011423 s to 0.011356 s, expr_interp 0.087922 s to 0.087720 s, and sort_map 0.193686 s to 0.183559 s, all with byte-equal output and changed compiled CLIF from the digGo lowering.

The regenerated `current/COMPILER_BENCHMARK.md` records parent k14 to child self-compile 0.217934 s to 0.197631 s (-9.32%), peak RSS 127872 KiB, no non-free metric above 10%, and scaling fixtures within the margin; the same-session k48 parent comparison records 0.198452 s to 0.198313 s (-0.07%). The runner covers positive digGo, appStr, and revRange invariants, k48 parent before-failing evidence, semantic edge probes, fallback guards, three fault compilers, json_filter parity, and a Valgrind `--leak-check=no` arm reporting `0 errors from 0 contexts` with `no leak cleanliness is claimed`; emitted CLIF is target-independent for `linux-glibc-x86_64` and `linux-glibc-aarch64`, and `aarch64 execution is not measured on the x86_64 host`. Instrument limits: single-host process-lifecycle timing and size command; perf excludes kernel time and has no line-level cost; Valgrind cannot assert leak cleanliness; the falsifier is a matched reduction below 6%, output mismatch, semantic failure, another workload target regression, compiler self-compile failure, or fixed-point failure. `OUTCOME T-C3=not met`; `T-C3 is not met`; `no target is marked met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; no process-exit registry or arena; no timing threshold; no CI timing assertion; `no committed workload record rewrite in k49`; `matched parent/child json_filter rerun is recorded`; `k31 workload record preserved`. Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k50 STOP record and root-cause analysis

The `talma_k50` tier is the record-only STOP record tier. It rotates `talma_k49` into retained `tiers/talma_k49/` (92 files, copy identity 92/92, 92 pinned sha256 rows; the repository holds 103 retained tiers), keeps 92 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k49/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no compiler benchmark rerun, and current/COMPILER_BENCHMARK.md stays unchanged from tiers/talma_k49/COMPILER_BENCHMARK.md. The tier adds current-tier certification `K50a`, retires `K49a` with one-to-one replacement `K50a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-COMBINED-LOWERING`, `B-PARSE-LOWERING`, and `B-DIGIT-APPEND-LOWERING`, `current/test/t_w3_combined_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged. The immediate-parent fixed point from `tiers/talma_k49/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier records `no committed workload record rewrite in k50`; the `k31 workload record preserved` values and conditions stay unchanged; `no matched parent/child json_filter rerun is recorded in k50`.

Root-cause experiment and STOP record. The rejected k50 implementation from unlanded PR #54 measured matched `json_filter` at 1,600,000 records from k49 parent `0.096175` s to candidate 3 `0.083319` s (`-13.37%`), with byte-equal output `9100 8082`, `36400 16383`, and `145600 39028`; candidate 1 `jNumGo` strength reduction measured `-0.61%` and candidate 2 with the 16-lane `jExpect` measured `-1.05%`; candidate 3 changed json_filter CLIF bytes from `38,712` to `53,486` and host `.text` bytes from `7,575` to `8,879`; matched other workloads were `literal_search` `0.135628` s to `0.134083` s, `dir_walk` `0.011482` s to `0.011441` s, `expr_interp` `0.088207` s to `0.088206` s, and `sort_map` `0.189516` s to `0.186513` s, all byte-equal with identical compiled CLIF and targets met. `T-W3` remains `not met` with `thresholds unchanged`: `0.083319` s is above `0.080` s, T/Rust is `1.68x` above `1.50x`, and T/C-O2 is `1.18x` below `1.25x`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met. The unlanded PR #54 `current/COMPILER_BENCHMARK.md` recorded parent k14 to child self-compile `0.232293` s to `0.209050` s (`-10.01%`), peak RSS `140180` to `133180` KiB, `no non-free metric above 10%`, and `scaling fixtures` within the margin; that cumulative k14 comparison does not discharge the charter's immediate-parent strict requirement. Same-session k49 strict child-below-parent checks failed: three benchmark-protocol runs measured `0.208568` s to `0.208361` s (`-0.10%`), `0.207700` s to `0.208862` s (`+0.56%`), and `0.208040` s to `0.210328` s (`+1.10%`); an interleaved 21-pair direct check measured `0.236475` s to `0.237635` s (`+0.49%`). The performance tier is not accepted or merged while this strict check fails, and `no talma_k50 performance tier landed`.

| variant | seed bytes | delta vs k49 | host `.text` bytes | `.text` delta vs k49 | benchmark protocol parent -> child median | interleaved 3-round deltas | overall interleaved |
|---|---:|---:|---:|---:|---|---|---|
| parent k49 | `1,535,983` | `0` | `323,551` | `0` | baseline | baseline | baseline |
| candidate 1 `jNumGo` only | `1,567,553` | `+31,570` | `332,055` | `+8,504` | `0.204296 -> 0.202712` s (`-0.78%`) | `-0.002%`, `-0.652%`, `-1.099%` | `-0.504%` |
| candidate 2 + 16-lane `jExpect` | `1,567,559` | `+31,576` (`+6` vs candidate 1) | `332,055` | `+8,504` (`+0` vs candidate 1) | `0.201480 -> 0.203102` s (`+0.81%`) | `-0.344%`, `+0.539%`, `-0.621%` | `-0.120%` |
| candidate 3 all three (`jRec`) | `1,599,409` | `+63,426` (`+31,850` vs candidate 2) | `338,983` | `+15,432` (`+6,928` vs candidate 2) | `0.206546 -> 0.208474` s (`+0.93%`) | `+1.676%`, `+1.247%`, `+0.752%` | `+1.146%` |
| compact emit-time `jRec` control | `1,582,591` | `+46,608` (`+15,032` vs candidate 2) | `335,247` | `+11,696` (`+3,192` vs candidate 2) | `0.206850 -> 0.207563` s (`+0.34%`) | `+0.729%`, `+0.716%`, `+0.047%` | `+0.348%` |

The k49 parent compiling each candidate source emits byte-identical compiler-source CLIF to that candidate seed (`cmp` exit 0; seed growth is helper source, not applied rewrites; growth splits `jNumGo +31,570`, `jExpect +6`, `jRec +31,850`). The `jRec` specialization layer adds `31,850` seed bytes and `6,928` host `.text` bytes and produces the `+0.93%` benchmark and `+1.146%` interleaved slowdown; the 16-lane `jExpect` layer adds 6 bytes and 0 `.text` bytes and is near parent at `-0.120%` interleaved; removing `jRec` drops the `json_filter` payoff to about 1%, below 6%; the compact `jRec` control still measures `+0.348%` interleaved because compiler-source codegen stays identical to k49 while the binary carries added helper code. No bounded precondition or emission change keeps the payoff at or above 6% while passing strict child-below-parent. Scope and uncertainty: a differently structured `jRec` implementation or another non-`jRec` combination reaching at least 6% is untested. Conclusion: `no talma_k50 performance tier landed`; compiler source, stdlib, seed, and benchmark corpus are unchanged from k49; `T-W3` remains `not met` with `thresholds unchanged`; `OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; objective 2 paused at `talma_k43`; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`; `no committed workload record rewrite in k50`; `k31 workload record preserved`.

Human immediate-parent concern and retrospective audit. Committed records k16 through k43 carry only the k14 comparison. Report-only same-session immediate-parent evidence records k44 `+0.40%` versus k43 with a retrospective 21-pair mixed result of `-0.09%` median delta, `+1.24%` mean pair, and `+0.54%` median pair (noise-level, unproven); k45 and k48 are record-only tiers that derive 0 by copy identity; k46 report `-1.59%` with retrospective median `-0.64%` and mean `-0.95%` negative; k47 report `-0.83%` with retrospective median `+0.89%` and mean `+1.55%` (sign flip; historical single-session result within noise and not robust); k49 report `-0.07%` with retrospective median `-0.54%` and mean `-0.28%` negative; k50 fails the strict check. Retrospective measurement limits: current host and session, both compilers compiling the child source and library, 21 alternating pairs, one warm-up, and no quiet-host gating or layout control. The durable immediate-parent policy strengthening and the full audit record are a separate bounded gate and policy charter to be chartered immediately after this k50 STOP record tier and before any further compiler-changing performance tier. Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/COMPILER_BENCHMARK.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k51 immediate-parent compiler benchmark policy

The `talma_k51` tier is a record-only gate/policy tier: an immediate-parent compiler benchmark policy tier that rotates `talma_k50` into retained `tiers/talma_k50/` (92 files, copy identity 92/92, 92 pinned sha256 rows; 104 retained tiers), keeps 94 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k50/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, no live timing run, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k50/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k50/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` in copy-identity mode, adds current-tier certification `K51a`, retires `K50a` with one-to-one replacement `K51a`, and keeps the three-layer gate architecture, all inherited `B-*` steps including `B-COMBINED-LOWERING`, `B-PARSE-LOWERING`, and `B-DIGIT-APPEND-LOWERING`, `current/test/t_w3_combined_lowering.py`, `(M1)`, `(P1)`, and `(B-GATE-MECH)` unchanged.

The copy-identity mode records `immediate_parent_tier=talma_k50`, `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, and `current/test/compiler_benchmark_policy.py` verifies the actual byte identity of the 19 compiler sources and `current/frozen.clif` against `tiers/talma_k50/` plus the byte identity of the k14 record. The numeric mode for future compiler-changing tiers requires `current/COMPILER_BENCHMARK_PARENT.md` generated by the unmodified runner `benchmarks/compiler/run.sh --parent-seed tiers/<immediate-parent>/frozen.clif --out current/COMPILER_BENCHMARK_PARENT.md --lib current/lib` and the evidence record in `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` with at least three independent same-session runs, at least 21 alternating interleaved pairs, and a variance/layout note naming seed size delta, compiler `.text` size delta, layout sensitivity, and instrument limits; the policy enforces strict child median below parent, non-free metrics at or below 10%, scaling rows at or below 10%, and rejects a sub-noise or positive result with no waiver. The policy is static with no live timing in CI, no timing threshold, and no CI timing assertion.

The historical audit of k44-k49 and k50 records that committed records k16 through k43 carry only the k14 comparison. Report-only same-session immediate-parent evidence records k44 +0.40% versus k43 with retrospective -0.09% median delta, +1.24% mean pair, and +0.54% median pair (noise-level, unproven); k45 and k48 record-only derived 0 by copy identity; k46 report -1.59% with retrospective -0.64% median and -0.95% mean; k47 report -0.83% with retrospective +0.89% median and +1.55% mean pair (sign flip, within noise, not robust); k49 report -0.07% with retrospective -0.54% median and -0.28% mean; k50 failed strict. Retrospective measurement limits are current host/session, both compilers compiling the child source/lib, 21 alternating pairs, one warm-up, and no quiet-host gating or layout control. This policy tier's own immediate-parent delta is derived 0 by copy identity, and the rule applies to all future compiler-changing tiers. The historical audit is recorded without rewriting historical tiers or claiming a tradeoff.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k52 gate-cost reduction

The `talma_k52` tier is a record-only gate-cost tier that rotates `talma_k51` into retained `tiers/talma_k51/` (94 files, copy identity 94/94, 94 pinned sha256 rows; 105 retained tiers), keeps 94 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k51/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k51/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k51/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K52a`, retires `K51a` with one-to-one replacement `K52a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

The gate-cost reduction adds bounded background gate-cost groups inside `current/check-step.sh`: the existing loader parallel groups `B-LOADER-PAR-1` and `B-LOADER-PAR-2` run in an isolated background pipeline, and the independent policy suite and lowering runners run in the bounded `K52-BG-SECTIONS` group, replayed at their original gate positions with deterministic output ordering, identical assertions, child failure propagation, and isolated scratch and cache paths. the record-only timing instrumentation is env-gated by `TALMA_GATE_TIMING_DIR` and writes timestamps only to scratch, with no default output change; no CI workflow, job, command, runner, or timeout changed. The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k51`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers; the policy is static with no live timing in CI, no timing threshold, and no CI timing assertion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

The `talma_k52` gate-cost measurement records bounded background gate-cost groups (`B-LOADER-PAR-1`, `B-LOADER-PAR-2`, `K52-BG-SECTIONS`) with deterministic output ordering, identical assertions, child failure propagation, and isolated scratch and cache paths; fire-on-fault arms cover `B-GATE-MECH` background replay, child failure, and isolated cache recovery plus `gate_policy_suite` and `gate_architecture_policy` arms. Same-session local full-gate `/usr/bin/time -v` moved from `380.18` s wall (`627.43` user, `51.36` sys) to `273.54` s wall (`664.76` user, `55.41` sys), a `28.05%` wall reduction; the largest profile gains were the policy suite `58.51` s step moving to a `67.27` s hidden background job and the loader group wait `47.11` s moving to hidden background group walls `23.03` s and `27.30` s, with the four lowering runner steps reduced from `2.41-2.83` s to `0.24-0.37` s validation. No timing pass/fail threshold or CI timing assertion is added. CI evidence from run `52159888336` on head `22bfdef6fd8ef1d6b98a05b3f4084294730d99e7` records `check` `739` s and `tier_gate` `499` s against merge baseline run `52152949918` head `32554f3a583dfdc3601ac460fadb4d40056a73ef` `check` `985` s and `tier_gate` `702` s, so `check` is `246` s (`24.97%`) lower and `221` s below the `960` s ceiling with unchanged CI jobs/commands/runners/timeouts.

## talma_k53 layout-sensitivity policy tier

The `talma_k53` tier is a record-only layout-policy tier that rotates `talma_k52` into retained `tiers/talma_k52/` (94 files, copy identity 94/94, 94 pinned sha256 rows; 106 retained tiers), keeps 95 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k52/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k52/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k52/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K53a`, retires `K52a` with one-to-one replacement `K53a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active.

The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k52`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers with the same strict child-below-parent rule.

The tier adds the layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and the static checker `current/test/layout_policy.py` (emitting `LAYOUT POLICY OK`), selected the layout padding-function insertion mechanism, and records the measured Phase 1 layout evidence. The numeric immediate-parent evidence requires `layout_method=`, `layout_address_shift_bytes=`, `layout_variants=`, `layout_output_equality=`, `layout_instructions_note=`, `layout_wall_spread_percent=`, `layout_cycles_spread_percent=`, `layout_seed_delta_bytes=`, `layout_text_delta_bytes=`, and `layout_instrument_limits=`. The strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, and the k14 record checks remain unchanged. The layout measurement is report-only evidence outside CI with no live timing in CI, no timing threshold, and no CI timing assertion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/layout_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.

## talma_k53 layout-sensitivity Phase 1 experiment and selected protocol

Phase 1 experiment table and measured evidence. Host conditions: `hakim-linux`, kernel `Linux 7.3.8-378.current`, `AMD Ryzen 9 9950X3D 16-Core Processor`, 32 cores, `cc (Solus) 15.2.1 20260604`, Python 3.14.11, loadavg `5.09 8.98 8.94`, quiet check passed at start (no process above 5% CPU). CPU frequency scaling observed 4289.928 MHz at start and 624.194 MHz idle after timing, maximum 5756.452 MHz; frequency is not pinned. Compiler self-compile caps are 4 GB vmem and 60 s per process; workload caps are 32 GB vmem and 60 s per process. All Phase 1 scratch files were under `/tmp/talma-k53-layout/` and no repository file was modified before selection.

Selected mechanism: padding-function insertion. Compiler seed scratch CLIF: insert an inert `k53LoadPadN` function before the first `function %` definition with N consecutive `load.i64 v0+offset` instructions; measured `.text` bytes and symbol addresses calibrate N. Workload scratch source: insert an inert `k53workpadN` function before `argLen` with N `storeI8` calls at controlled offsets; measured `.text` bytes and symbol addresses calibrate N. Mechanisms tested in fixed order: mechanism 1 padding-function insertion was tested and accepted; mechanism 2 function-order permutation and mechanism 3 link or alignment variation were not tested because mechanism 1 met the pre-stated threshold.

layout_phase=Phase 1
layout_host=hakim-linux kernel Linux 7.3.8-378.current AMD Ryzen 9 9950X3D 16-Core Processor 32 cores cc (Solus) 15.2.1 20260604 Python 3.14.11
layout_conditions=quiet host at start (no process above 5% CPU), 4 GB vmem and 60 s caps for compiler self-compile, 32 GB vmem and 60 s caps for workload runs, CPU frequency scaling observed 4289.928 MHz at start and 624.194 MHz idle, maximum 5756.452 MHz
layout_method=padding-function insertion
layout_address_shift_bytes=408
layout_variants=6
layout_output_equality=compiler self-compile CLIF byte-identical to current/frozen.clif for all six variants (cmp exit 0); scratch literal_search output byte-identical at 16000000, 64000000, and 256000000 bytes: 16000000 3907 123 31254480177; 64000000 15625 123 499969921875; 256000000 62500 123 7999879687500
layout_instructions_note=perf instructions:u constant across compiler variants within repeat spread: interleaved five-run medians 3420301321 to 3420301337 (spread 4.7e-9 relative, repeat spreads at most 1.2e-6 relative); scratch literal_search 256000000-byte medians 4613198294 baseline and 4613198341 shifted (47 instructions, 1.0e-6 relative)
layout_wall_spread_percent=4.03
layout_cycles_spread_percent=6.24
layout_seed_delta_bytes=0
layout_text_delta_bytes=408
layout_instrument_limits=single host and session; process-start timing includes startup and cannot separate phases; perf excludes kernel time and has no line-level cost; cycles show frequency and scheduling spread; address shift is not proof of a specific microarchitectural cause without measured spread; padding may shift multiple symbols and data addresses; report-only evidence outside CI
layout_falsifier=no tested mechanism produces a controlled at least 64-byte hot-function address shift with byte-identical output, or the measured wall spread is within repeat noise with constant instruction counts and no reproducible direction; falsifier not triggered for mechanism 1

Compiler padding-and-address table (all variants assembled from scratch CLIF copies, `cmp` self-compile output equal to `current/frozen.clif`):

| loads | .text bytes | .text delta | pad symbol bytes | fnFindGo address | sliceEq address | main address | fnFindGo shift | 3-run N=9 medians (s) | pooled min/median/max (s) | pooled population variance (s^2) | perf cycles:u median (5 runs) | perf instructions:u median (5 runs) |
|---:|---:|---:|---:|---|---|---|---:|---|---|---:|---:|---:|
| 0 | 325102 | 0 | 0 | 0000000000003e73 | 000000000000166c | 000000000004f185 | 0 | 0.202712, 0.205673, 0.205996 | 0.198399/0.204879/0.211536 | 8.051e-06 | 953537471 | 3420301333 |
| 2 | 325118 | 16 | 16 | 0000000000003e83 | 000000000000167c | 000000000004f195 | 16 | 0.198815, 0.198543, 0.199412 | 0.196312/0.198717/0.206128 | 5.127e-06 | 923258151 | 3420301321 |
| 8 | 325142 | 40 | 40 | 0000000000003e9b | 0000000000001694 | 000000000004f1ad | 40 | 0.202739, 0.203323, 0.203841 | 0.200070/0.203442/0.213296 | 6.335e-06 | 954897862 | 3420301334 |
| 16 | 325174 | 72 | 72 | 0000000000003ebb | 00000000000016b4 | 000000000004f1cd | 72 | 0.203395, 0.201946, 0.202722 | 0.199627/0.202436/0.208405 | 3.471e-06 | 956959490 | 3420301335 |
| 32 | 325286 | 184 | 184 | 0000000000003f2b | 0000000000001724 | 000000000004f23d | 184 | 0.201593, 0.206827, 0.207591 | 0.200701/0.204569/0.217219 | 2.567e-05 | 980862016 | 3420301336 |
| 64 | 325510 | 408 | 408 | 000000000000400b | 0000000000001804 | 000000000004f31d | 408 | 0.204791, 0.203487, 0.205177 | 0.201586/0.204802/0.213388 | 9.751e-06 | 960940507 | 3420301337 |

Compiler wall repeat spread: baseline three N=9 run medians 0.202712, 0.205673, and 0.205996 s (median 0.205673 s, spread 1.597%); shifted variant medians ranged from 0.198815 to 0.206827 s (spread 4.03%), above the baseline repeat spread. Interleaved 21 alternating baseline/most-shifted pairs: baseline median 0.209688 s, shifted median 0.207919 s, baseline mean 0.209220 s, shifted mean 0.208178 s, baseline variance 4.160e-06 s^2, shifted variance 3.258e-06 s^2, median pair delta -0.001617 s (-0.77%), mean pair delta -0.001042 s (-0.49%). Interleaved five-run perf cycles:u medians ranged from 923258151 to 980862016 (spread 6.24%) against baseline repeat spread 1.87%; baseline cycles median 953537471 and most-shifted cycles median 960940507. Instrument repeats for baseline and most-shifted five-run cycles showed spread 1.24% and 3.35% in the required two-variant pass and 6.37% and 8.42% in the equal-path pass, so cycle shifts are reported with the instrument noise.

Scratch workload padding-and-address table (output equality checked at all official tested sizes):

| stores | .text bytes | .text delta | scanGo address | matchAt address | fillGo address | main address | scanGo shift |
|---:|---:|---:|---|---|---|---|---:|
| 0 | 4775 | 0 | 0000000000001507 | 0000000000001476 | 0000000000001400 | 0000000000001ab2 | 0 |
| 4 | 4807 | 32 | 0000000000001522 | 0000000000001491 | 000000000000141b | 0000000000001ad2 | 27 |
| 8 | 4823 | 48 | 0000000000001532 | 00000000000014a1 | 000000000000142b | 0000000000001ae2 | 43 |
| 16 | 4855 | 80 | 0000000000001552 | 00000000000014c1 | 000000000000144b | 0000000000001b02 | 75 |
| 32 | 4919 | 144 | 0000000000001592 | 0000000000001501 | 000000000000148b | 0000000000001b42 | 139 |
| 64 | 5047 | 272 | 0000000000001612 | 0000000000001581 | 000000000000150b | 0000000000001bc2 | 267 |

Scratch workload wall at 256000000 bytes, three N=9 runs per binary: baseline run medians 0.139317, 0.139222, 0.137439 s (median 0.139222 s, spread 1.35%, pooled min/median/max 0.135812/0.139117/0.146241 s, population variance 8.576e-06 s^2); shifted run medians 0.164127, 0.165206, 0.164254 s (median 0.164254 s, spread 0.66%, pooled min/median/max 0.162653/0.164282/0.169320 s, population variance 2.324e-06 s^2); delta +17.98% above baseline spread. Scratch workload perf medians: baseline instructions:u 4613198307 and cycles:u 734384839; shifted instructions:u 4613198354 and cycles:u 851757482; instructions differ by 47 (1.0e-6 relative) and cycles differ by about 18%, while output is byte-identical.

Acceptance threshold result: the first mechanism in the order above produced a controlled hot-function address shift spanning at least 64 bytes (408 bytes compiler, 267 bytes scratch workload), byte-identical compiler self-compile output (`current/frozen.clif`, sha256 e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641), byte-identical scratch workload output at the official tested sizes, constant instructions:u across variants within repeat spread, and a same-session wall and cycle spread above the baseline repeat spread. mechanism 1 met the pre-stated threshold; mechanism 2 and mechanism 3 were not tested. Pre-stated 10% non-free margin and strict child-below-parent policy remain unchanged; no workload speedup is claimed and no target is marked met.

## talma_k54 record-only STOP tier

The `talma_k54` tier is a record-only STOP tier: the stopped L3 vectorized-fill tier is not accepted and no talma_k54 performance tier landed. It rotates `talma_k53` into retained `tiers/talma_k53/` (95 files, copy identity 95/95, 95 pinned sha256 rows; 107 retained tiers), keeps 95 files in `current/`, and changes 0 changed compiler-source files among 19 compiler source files: `current/src/compiler.talma` (sha256 `9af2da8e0d29a1de108caa91f2ce908ac31d483eb48eb0add7e2d757e1beb97f`), `current/lib/cmp/emit.talma` (sha256 `bf6389913b9898062d912cedf2acc785f2e0275a2c0f9ab58403e639167a9991`), and `current/frozen.clif` (1535983 bytes, sha256 `e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`) are byte-identical to `tiers/talma_k53/`, so all 19 unchanged compiler source files and the seed keep their hashes with no compiler source or seed change, no compiler pass or translation rule changed, no new B-* step, and current/COMPILER_BENCHMARK.md byte-identical to tiers/talma_k53/COMPILER_BENCHMARK.md. The immediate-parent fixed point from `tiers/talma_k53/frozen.clif` holds `clif_A == clif_B == clif_C == current/frozen.clif`. The tier adds current-tier certification `K54a`, retires `K53a` with one-to-one replacement `K54a`, and keeps the three-layer gate architecture, all inherited `B-*` steps, `(M1)`, `(P1)`, and `(B-GATE-MECH)` active. The parked PR #59 (`talma_k54-l3-vector-fill`, head `9f59449c600264a6955093aa78fac698fe623d86`) remains parked draft, unmerged, and is not used; no code from PR #59 is merged, cherry-picked, rebased, or copied.

The `current/COMPILER_BENCHMARK_PARENT.md` and `current/COMPILER_BENCHMARK_PARENT_EVIDENCE.md` records use copy-identity mode for `immediate_parent_tier=talma_k53`, with `compiler_sources_identical=19/19`, `changed_compiler_sources=0`, `immediate_parent_delta=0 (derived by copy identity)`, and `no_timing_run_required=yes`, enforced by `current/test/compiler_benchmark_policy.py`; numeric mode is required for future compiler-changing tiers with the same strict child-below-parent rule and layout-field validation. The strict child-below-parent rule, the 10% non-free margin, the 10% scaling margin, the k14 record checks, and the layout-sensitivity policy in `docs/PERFORMANCE_DISCIPLINE.md` and `current/test/layout_policy.py` remain unchanged, with no live timing in CI. The tier records eight fire-on-fault arms including retired `K53a` rejection labelled `retired_k53a`.

The stopped `talma_k54` L3 vectorized-fill performance candidate was parked as PR #59; the L3 vectorized-fill performance candidate is not accepted under the active immediate-parent and layout-sensitivity policies. The Phase 1 candidate table is:

| candidate | shape | literal_search CLIF / fillGo / .text | compiler .text / seed | fill-only median | matched literal_search 256M N=9 median | parity and probes | targets | Valgrind | outcome |
|---|---|---:|---:|---:|---:|---|---|---|---|---|
| 1 | 16-byte single vector store + scalar tail | 24,794 -> 25,317 (+523) / 706 -> 1,229 (+523) / 4,775 -> 4,871 (+96) | compiler `.text` and new seed not recorded; scratch binary only; seed delta not recorded | 0.057190 -> 0.013753 s (-75.95%) | 0.139529 -> 0.132082 s (-5.34%; ratio 0.9465x); interleaved -6.46% | matched 256M output byte-equal to parent (`cmp` exit 0); full edge/canary/fallback suite not run after payoff rejection | x86_64 scratch assembly recorded; no arm64 claim | not run | rejected: below 10% payoff, layout-sensitive |
| 2 | 32-byte loop, two `store.i8x16` stores, two `vconst.i8x16`, `splat.i8x16` low-byte broadcast, wrapping `iadd.i8x16`, signed `(n-i) >= 32` guard, exact scalar tail | 24,794 -> 25,451 (+657) / 706 -> 1,363 (+657) / 4,775 -> 4,903 (+128) | 325,102 -> 331,038 (+5,936) / seed 1,535,983 -> 1,560,078 (+24,095) | 0.056455 -> 0.011312 s (-79.96%) | 0.140605 -> 0.099504 s (-29.23%; ratio 0.7077x); T/C-O2 1.06x; T/Rust 0.48x | byte-equal output at 16,000,000, 64,000,000 and 256,000,000 bytes; 13 edge cases with canary, unaligned, nonzero index, negative and constant probes passed; fallback `fillOther`/`fullGo` unchanged | x86_64 native and explicit targets accepted; aarch64 assembled in Phase 1 with a scratch arm64-enabled assembler; in-repo x86_64 host contract rejects aarch64 execution with named `host-match-rejected`; no aarch64 execution or performance claim | local five arms `self`/`fixed`/`stdin`/`k9`/`k11` 0 errors from 0 contexts with `--leak-check=no` and `leak_cleanliness=not_asserted`; CI hosts have no Valgrind and exercised named skips | selected and landed on PR branch; acceptance criterion not met under layout rule |

Candidate 2 limitation to record: the fill-only reduction proves the lowering changes executed work, but the charter acceptance criterion applies to the `literal_search` total-wall payoff. The raw -29.23% payoff and the controlled -24.00% comparison do not satisfy the pre-stated layout rule.

Complete observed same-session self-compile trials, all observed same-host N=9 baseline/child self-compile medians from the scratch session, including trials 3 and 6 as positive/failed rows:

| trial | artifact | parent median s | child median s | delta s | relative | row status |
|---:|---|---:|---:|---:|---:|---|
| 1 | initial `COMPILER_BENCHMARK_PARENT.md` | 0.238658 | 0.227361 | -0.011297 | -4.73% | observed, not in passing rows |
| 2 | `cb_run1.md` | 0.205627 | 0.204470 | -0.001157 | -0.56% | observed, not in passing rows |
| 3 | `cb_run2.md` (positive, disclosed) | 0.205012 | 0.206247 | +0.001235 | +0.60% | positive/failed row |
| 4 | `cb_run3.md` | 0.205863 | 0.205815 | -0.000048 | -0.02% | observed, not in passing rows |
| 5 | `cb_new1.md` | 0.206241 | 0.206187 | -0.000054 | -0.03% | observed, not in passing rows |
| 6 | `cb_new2.md` (positive, disclosed) | 0.206502 | 0.209211 | +0.002709 | +1.31% | positive/failed row |
| 7 | `cb_new3.md` | 0.206610 | 0.204416 | -0.002194 | -1.06% | observed, not in passing rows |
| 8 | `cb_new4.md` (recorded row 1) | 0.208520 | 0.207181 | -0.001339 | -0.64% | recorded passing row |
| 9 | `cb_new5.md` (recorded row 2) | 0.206927 | 0.205303 | -0.001624 | -0.78% | recorded passing row |
| 10 | `cb_new6.md` (recorded row 3) | 0.215041 | 0.206500 | -0.008541 | -3.97% | recorded passing row |

The parked PR #59 evidence record retained only trials 8, 9, and 10 as its three passing rows and disclosed trials 3 and 6 as positive noise. The recorded `all_runs_reported=yes` and `sub_noise_or_positive_is_stop=yes` fields were false as written because trials 3 and 6 were excluded from the passing-row set. The passing self-compile improvements range only -0.64% to -3.97%, are sign-inconsistent, and are within measured compiler layout spreads (parent 13.62%, child 18.39% wall); positive same-session trials are present. Under the k53 layout policy this is STOP/sub-noise.

Interleaved pair result recorded in the parked evidence: `pairs=61`, `alternating_order=parent-child`, `parent_median_s=0.223469`, `child_median_s=0.221631`, `parent_mean_s=0.224192`, `child_mean_s=0.222222`, `parent_variance_s2=1.452e-4`, `child_variance_s2=1.393e-4`, `parent_interval_s=0.020000`, `child_interval_s=0.020000`, `median_pair_delta_s=-0.001990`, `child_wins=39/61`, `negative_median_pair_delta=yes`.

Full layout evidence tables. Padding method: padding-function insertion. `instructions:u` is a single perf user-only event; cycles are perf `cycles:u`.

Compiler padding variants (18 run medians: three N=9 runs per padding level):

| pad bytes | parent .text | parent median s | parent instructions:u | parent cycles:u | child .text | child median s | child instructions:u | child cycles:u |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 325,102 | 0.219007 | 3,495,197,105 | 1,036,353,099 | 331,038 | 0.205812 | 3,495,197,100 | 974,544,165 |
| 2 | 325,118 | 0.211557 | 3,495,197,093 | 983,216,529 | 331,054 | 0.202042 | 3,495,197,091 | 970,797,926 |
| 8 | 325,142 | 0.216547 | 3,495,197,107 | 1,001,894,579 | 331,078 | 0.223380 | 3,495,197,128 | 1,091,998,724 |
| 16 | 325,174 | 0.217947 | 3,495,197,117 | 1,094,289,507 | 331,110 | 0.220316 | 3,495,197,124 | 1,169,169,652 |
| 32 | 325,286 | 0.234066 | 3,495,197,134 | 1,117,006,084 | 331,222 | 0.222696 | 3,495,197,115 | 1,057,445,982 |
| 64 | 325,510 | 0.220160 | 3,495,197,099 | 999,556,093 | 331,446 | 0.219562 | 3,495,197,100 | 1,026,140,687 |

Workload `literal_search` padding variants and symbol addresses (`fillGo / matchAt / scanGo / main`):

| pad bytes | parent .text | parent addresses | parent median s | parent cycles:u | child .text | child addresses | child median s | child cycles:u |
|---:|---:|---|---:|---:|---:|---|---:|---:|
| 0 | 4,775 | 0x1400 / 0x1476 / 0x1507 / 0x1ab2 | 0.141880 | 700,216,066 | 4,903 | 0x1400 / 0x14f2 / 0x1583 / 0x1b32 | 0.099877 | 490,528,096 |
| 1 | 4,791 | 0x1410 / 0x1486 / 0x1517 / 0x1ac2 | 0.166349 | 847,768,752 | 4,919 | 0x1410 / 0x1502 / 0x1593 / 0x1b42 | 0.123151 | 623,576,970 |
| 4 | 4,807 | 0x141f / 0x1495 / 0x1526 / 0x1ad2 | 0.170755 | 893,660,135 | 4,935 | 0x1420 / 0x1512 / 0x15a3 / 0x1b52 | 0.130352 | 655,821,108 |
| 8 | 4,831 | 0x1433 / 0x14a9 / 0x153a / 0x1aea | 0.165735 | 847,086,598 | 4,967 | 0x1440 / 0x1532 / 0x15c3 / 0x1b72 | 0.097738 | 473,803,568 |
| 16 | 4,871 | 0x145b / 0x14d1 / 0x1562 / 0x1b12 | 0.171511 | 894,717,237 | 4,999 | 0x1460 / 0x1552 / 0x15e3 / 0x1b92 | 0.130234 | 652,951,128 |
| 64 | 5,111 | 0x154b / 0x15c1 / 0x1652 / 0x1c02 | 0.161840 | 849,914,394 | 5,239 | 0x1550 / 0x1642 / 0x16d3 / 0x1c82 | 0.119578 | 593,268,024 |

Spreads recomputed across all 18 run medians (not the six displayed level medians): compiler parent 13.62% wall and 13.61% cycles, compiler child 18.39% wall and 20.43% cycles; workload parent 23.53% wall and 27.78% cycles, workload child 33.72% wall and 38.42% cycles; compiler instructions range parent 3,495,197,093 to 3,495,197,134, child 3,495,197,091 to 3,495,197,128; workload instructions range parent 4,613,198,295 to 4,613,198,366, child 3,181,198,214 to 3,181,198,273. The parked PR #59 evidence reports a 13.52% parent compiler wall spread; the discrepancy is recorded here and the recomputed 13.62% is used in the durable record with the all-18-medians basis stated.

Controlled slow-`scanGo` comparison: parent padding 16 (`fillGo=0x145b`, `matchAt=0x14d1`, `scanGo=0x1562`, `main=0x1b12`, N=16 median 0.171511 s) versus child padding 4 (`fillGo=0x1420`, `matchAt=0x1512`, `scanGo=0x15a3`, `main=0x1b52`, N=4 median 0.130352 s), ratio 0.130352 / 0.171511 = 0.7599 (-24.00%).

Why the layout criterion is not met: child workload layout spread 33.72% exceeds both the -29.23% raw payoff and the -24.00% controlled comparison; the control used a deliberately slow parent padding variant at a different `scanGo` address (`0x1562` vs `0x15a3`, 65 bytes apart) with `fillGo`, `matchAt`, and `main` also shifted, so it is neither a matched-address nor a bracketed-address comparison; the study's stated falsifier "keep `scanGo` address fixed and remeasure" was not performed. Fill-only -79.96% supports that the lowering reduces executed fill work but does not establish the `literal_search` total-wall payoff under the pre-stated k53 layout rule.

Future L3 protocol requirements: any future L3 attempt needs a separate pre-registered bounded protocol from a clean baseline, not a retroactive rerun or selection of this session:

1. Fixed same-session run count and a pre-stated schedule before any trial is executed.
2. Every same-session trial counted and reported in the primary table, including failures and positive deltas; no exclusion of "exploratory" trials.
3. Pre-stated STOP on any positive or equal child self-compile trial, with no run-until-three-passes behavior.
4. A matched or bracketed layout control that holds or brackets `scanGo`, `matchAt`, `fillGo`, and `main` addresses, and whose result passes the k53 layout rule rather than using an unmatched slow-layout comparison.
5. Separate evaluation of executed-work reduction versus total-wall payoff so fill-only evidence is not substituted for the total-wall acceptance criterion.

`OUTCOME T-C3=not met`; `no target is marked met`; `T-C3 is not met`; `T-W1`, `T-W2`, `T-W4`, and `T-W5` remain met; `T-W3` remains `not met` with `thresholds unchanged`; `T-C4` dropped; `rows=79` and `closure:3` remain; `F049` and `F070` remain `carried`; `F079` remains `resolved`; `objective 2 paused at `talma_k43``; `candidate 2 slice 2` (`non-escaping transient builders`, `escape analysis`) stays `explicitly deferred` with `remaining-debt note`; `candidate 3 root-drop implementation has not started`; `no process-exit registry or arena`; `no timing threshold`; `no CI timing assertion`.

Records and evidence are in `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`, `current/GATE_COST.md`, `current/GATE_ARCHITECTURE.md`, `current/OWNERSHIP_RELEASE.md`, `current/LIVE_HEAP_CLASSIFICATION.md`, `current/MULTI_COMPILE_BASELINE.md`, `current/frozen_history_manifest.json`, `current/test/frozen_history_audit.py`, `current/test/gate_policy_suite.py`, `current/test/gate_architecture_policy.py`, `current/test/current_tier_policy.py`, `current/test/historical_evidence_policy.py`, `current/test/layout_policy.py`, `current/test/build_frozen_history_manifest.py`, `docs/PERFORMANCE_PROGRESS.md`, `docs/PERFORMANCE_MILESTONE.md`, `docs/PERFORMANCE_BASELINE.md`, `docs/FINDINGS.md`, `docs/TIERS.md`, `docs/INDEX.md`, `docs/START_HERE.md`, `docs/ARCHITECTURE.md`, `docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/PERFORMANCE_DISCIPLINE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, `BENCHMARKS.md`, and `README.md`.
