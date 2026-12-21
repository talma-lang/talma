# OS/platform abstraction arc closure

**Status:** the OS/platform abstraction arc is closed at `talma_o6`. The arc
shape decision remains `talma_platform/ARC-PROPOSAL.md`. Both native targets
passed their host-target ABI probes and platform gates, and both CI jobs are
green on the functional head: run `50563856847` (`check` on `ubuntu-latest`,
`platform-arm64` on `ubuntu-24.04-arm`) with
`ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64` and `ABI MATCH
target=linux-glibc-aarch64 host=linux-glibc-aarch64`.

## Delivered tiers

The arc proposal and the six tiers delivered under `talma_platform/lib/` and
`talma_o1/` through `talma_o6/`. Merge commits are read from git history.

| tier | PR / merge commit | frozen seed | bytes | sha256 |
|---|---|---|---:|---|
| arc proposal | PR #34, commit `3be19730ce65dcf32803fb500e347ffe4d296eee` | none (proposal only) | - | - |
| `talma_o1` | PR #35, commit `c3bb9a01831cf11c9c6604781638adab7901119a` | `talma_o1/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_o2` | PR #36, commit `c5f7d68d123fad0be7215a12eb5ea6fc59daa4c5` | `talma_o2/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_o3` | PR #37, commit `480076b6cf1b4a601ba7110150f28eb8f80d7698` | `talma_o3/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_o4` | PR #38, commit `0d92288f6fd893f793ea53290881e80ffda213b4` | `talma_o4/frozen.clif` | 1104842 | `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c` |
| `talma_o5` | PR #39, commit `5ae5b3e4308715971b20fe1aa30faab531108bce` | `talma_o5/frozen.clif` | 1111902 | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |
| `talma_o6` | PR #41 (this PR), merge pending (ledger records the merge) | `talma_o6/frozen.clif` | 1111902 | `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b` |

Source identity chain:

- `talma_o1` through `talma_o4` copy `talma_c7/src/compiler.talma`
  byte-identically: 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.
- `talma_o5` changes the compiler source for `--target` and marker emission:
  12208 lines, 629075 bytes, sha256
  `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`;
  its frozen seed is 1111902 bytes, sha256
  `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`.
- `talma_o6` copies both `talma_o5/src/compiler.talma` and
  `talma_o5/frozen.clif` byte-identically; `cmp -s` exits 0 for each pair and
  the hashes above are rechecked in `talma_o6/check-step.sh`.

## What each tier delivered

- **`talma_o1`:** `std/os` boundary contract and
  `talma_platform/lib/targets/linux-glibc-x86_64/{target-id,std/os.talma,probe/target_abi.c}`;
  72 exports, 14 libc externs, two private scratch bytes, 73 defns, 52
  descriptor constants, wrapper signatures, fail-closed C/Talma ABI probe
  naming target and host.
- **`talma_o2`:** portable `std/plat/io` and `std/plat/env` over `std/os`,
  with read/write/open flags, `EINTR` retry, zero-progress limit, path
  capacity, environment sentinel and capacity arms, fd interposer, Valgrind
  host condition, and fire-on-fault arms.
- **`talma_o3`:** portable `std/plat/stat` and `std/plat/dir` over `std/os`
  and the boundary stat/dirent offsets; `Stat` cell, `stat`/`lstat`, directory
  traversal, `DT_UNKNOWN` fallback, dir-handle interposer, heap interposer, and
  stat/dirent mismatch arms.
- **`talma_o4`:** portable `std/plat/fallible` with the 21 wrappers, ordered
  prechecks, sentinel-to-`Error` mapping, errno pass-through, forced libc
  failure interposers, and `Stat` drop ownership.
- **`talma_o5`:** compiler `--target` CLI and one-line `;@target` marker,
  assembler target id/table/host check, driver `--target` host probe and exact
  root order, `talma_platform/probe/host_id.c`, the
  `talma_platform/lib/targets/linux-glibc-aarch64/` target root with staged
  hypothesis constants, new seed, and compile-time scaling record.
- **`talma_o6`:** two-job CI matrix (`check` on `ubuntu-latest`,
  `platform-arm64` on `ubuntu-24.04-arm`), standalone
  `talma_o6/check-platform.sh`, host-target platform and tail-call fixtures,
  host-specific Talma ABI probes, injected mismatch and fail-closed arms,
  `talma_o6/check-step.sh` cumulative gate, and this closure record.

## Gate, model corpus, and fixed-point coverage

- Inherited c1-c7 gates, O1a-O5d, and the model corpus run unchanged under
  `bash talma_o6/check-step.sh` on the x86_64 host, with the exact retarget
  lines recorded in `talma_o6/FREEZE_READINESS.md`. The model corpus is
  `talma_strings/model/run.sh`: six PASS cases and three rule-drops caught.
- Fixed point: the o6 gate runs P (o5) -> A (o6) -> B (o6) -> C (o6); gate (5)
  reports `same` because no-flag emission and the compiler source are unchanged
  from o5, and gate (8) proves `clif_B == clif_C`. The o6 seed equals the
  converged B emit and the B self-compile output, with zero prelude functions
  and no `;@target` marker on self-compile.
- Platform gate: `talma_o6/check-platform.sh` checks the host id, static
  contract for both targets, host-target fixtures, compile-time ABI probe,
  injected mismatch arm, and fail-closed arms. On the x86_64 host the gate
  printed `ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64`. The
  native arm64 job printed `ABI MATCH target=linux-glibc-aarch64
  host=linux-glibc-aarch64` and
  `(platform ABI measured) osWordSize=64 osPointerSize=8 osLongSize=8
  osIntSize=4 osPathMax=4096 osNameMax=255 osPipeBuf=4096 osPageSize=4096
  osStatSize=128 osStatOffDev=0 osStatOffIno=8 osStatOffMode=16
  osStatOffSize=48 osStatOffBlksize=56 osStatOffBlocks=64 osDirentSize=280
  osDirentOffType=18 osDirentOffName=19`; the 128-byte `osStatScratch`,
  `osStatSize=128`, and `osStatOffMode=16` matched. Both host-target fixtures
  (`platform.talma` with output `o6 platform ok
`, and `tailcall.talma` with
  1,000,000 direct tail-recursion steps) built and exited 0 under
  `preserve_frame_pointers=true`, so the aarch64 execution and tail-call
  hypotheses are measured and retained unchanged.
- Mismatch arm: a scratch copy of the host target `std/os.talma` changed
  `osPathMax` from 4096 to 4095; the comparator exited nonzero with
  `ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osPathMax actual=4096 expected=4095`.
- Fail-closed arms: driver unknown id `linux-glibc-riscv64`, driver host
  mismatch with the other supported id, assembler unknown id, and assembler
  non-host id exit nonzero, name the rejected id and host where the tool
  reaches the host check, invoke no compiler, create no output, and preserve a
  pre-existing output.
- CI matrix: `.github/workflows/ci.yml` has two active jobs, `check` on
  `ubuntu-latest` and `platform-arm64` on `ubuntu-24.04-arm`, both with
  `timeout-minutes: 15`, Rust 1.99.1, assembler build, assembler gate, and the
  o6 gate or platform gate. Both jobs are correctness gates with no
  quiet-machine wall-clock timing assertion. The parent o5 CI snapshot
  `talma_o6/test/parent/ci.yml` fails the two-job policy, and the three CI sed
  faults plus the target-naming fault fail the policy checks.

## Library and old-root hashes

The 13 pre-existing `talma_platform` files (the proposal, 5 portable modules,
6 target-root files, and host id probe):

```
1a4717d1d30bae87a5e4489cfa1af7d38509fdc70938d55c5b9e3fff05550902  ARC-PROPOSAL.md
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d  lib/std/plat/dir.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7  lib/std/plat/env.talma
491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b  lib/std/plat/fallible.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6  lib/std/plat/io.talma
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52  lib/std/plat/stat.talma
68a8066cafe5fbe432d28f332c07ecd3cb88e99b650c6b2614f1bff03886cc94  lib/targets/linux-glibc-aarch64/probe/target_abi.c
38cad9a4da9be2f755f4ee87ec3f1b0ffb78f69b6686ade2a499ac8b08c52477  lib/targets/linux-glibc-aarch64/std/os.talma
afe0e6b2cf3359081e221934a1eb7d7d39fb56d3d96dc29712c2c320894af67d  lib/targets/linux-glibc-aarch64/target-id
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6  lib/targets/linux-glibc-x86_64/probe/target_abi.c
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3  lib/targets/linux-glibc-x86_64/std/os.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5  lib/targets/linux-glibc-x86_64/target-id
9596570b94c1641ac29790ae108d0782dfa9e12e31844cf7ab3cba1465943a25  probe/host_id.c
```

Both target roots have exactly `target-id`, `std/os.talma`, and
`probe/target_abi.c`; the portable module set is `dir.talma`, `env.talma`,
`fallible.talma`, `io.talma`, `stat.talma`. The closure record hash is pinned
in `talma_o6/check-step.sh` (O5a, O5d, O6c) and recorded in
`talma_o6/FREEZE_READINESS.md`.

The eight unchanged `talma_stdlib/lib/std/` files:

```
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8  args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d  bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553  dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b  env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499  io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667  path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392  stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7  sys.talma
```

The ten unchanged `talma_collections/lib/std/` files:

```
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c  array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4  buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3  compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38  error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b  fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9  map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7  option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb  result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e  set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60  sort.talma
```

## Measurement and instrument limits

`talma_o6` makes no performance claim and adds no runtime benchmark row.
`talma_o6` changes no compiler source, so no compile-time scaling set
applies; the compiler source and frozen seed are byte-identical to o5. The
ABI probe compares compile-time C headers and constants against `std/os`
export values and does not exercise libc function behavior, syscall return
values, or kernel behavior. `talma_o6/check-platform.sh` is a correctness gate
and has no quiet-machine wall-clock timing assertion. Inherited Valgrind and
perf host conditions apply as recorded in earlier tier records: Valgrind runs
when present and prints an explicit skip when absent, perf records
availability where used, and neither instrument replaces the other. The fixed
point checks self-hosting correctness only. The aarch64 native arm64 CI job
is the only settlement instrument for the staged aarch64 descriptor values and
the `preserve_frame_pointers=true` direct tail-call path.

## Named tool readiness

A phase-2 cross-platform claim for `bdu`, `bfd`, `bjq`, or `bgrep` is allowed
only after both `linux-glibc-x86_64` and `linux-glibc-aarch64` pass their ABI
probes and platform correctness gates. `bdu` remains first in phase 2, with
the platform API requirements recorded in `talma_platform/ARC-PROPOSAL.md`
§3.9: argv/path bytes, file I/O, stat/lstat size/mode/blocks, directory
traversal, `DT_UNKNOWN` fallback to `lstat`, errno, path/name limits, and
`(device, inode)` only if a named workload counts hard links once. The Windows
trigger rule remains: a Windows implementation or Win32 binding enters only
with a named tool requirement or explicit user requirement naming the tool,
operations, workload, and CI runner/toolchain path. This record creates no
phase-2 tool baseline and no benchmark.

## Findings disposition

The findings disposition below covers every carried finding from
`talma_platform/ARC-PROPOSAL.md` §3.11 plus the o5 and o6 findings. No finding
is deleted.

| finding | source record | disposition | owner / pointer |
|---|---|---|---|
| `vtFindByTag` cross-type tag collision | `talma_collections/ARC-CLOSURE.md`; c5/c6/c7 records | Carried/open; new modules use ordinary `Option`/`Result`/`Error`/`Stat` shapes and fixtures define root match helpers; no new recursive/immediate tagged type | compiler/monomorphization tag lookup; `talma_c5`/`talma_c6` anchor arms, `talma_c7/PROPOSAL.md` §1 |
| c1 generic field-accessor direct surface calls | `talma_c1/FREEZE_READINESS.md`; collections closure | Carried/open; new modules read constructors through pattern matches | compiler/monomorphization; reproducer in `talma_c1/FREEZE_READINESS.md` |
| c1/c2 heap-data helper parameter and drop-placement behavior | `talma_c1`/`talma_c2/FREEZE_READINESS.md` | Carried/open; fixtures use alias binds and non-tail let shapes, `MALLOC == FREE`, `LIVE == 0` | compiler/RC ownership tier; `errCode` `MFL 1 0 1` reproducer in `talma_c1/FREEZE_READINESS.md` |
| c3 T18 reuse non-fire on nonrecursive single-variant cells | `talma_c3/FREEZE_READINESS.md` | Carried/open; platform arc claims no T18 reuse for new cells | compiler/reuse tier; `talma_c3/test/arr_rebuild.talma` |
| F3 data-without-malloc latent crash and `ptr` field drop rule | `talma_strings/ARC-PROPOSAL.md` §2.3; `talma_collections/ARC-PROPOSAL.md` §2.4 | Carried; new data modules import `std/os`, whose `malloc` extern deduplicates; `ptr` fields remain unowned | compiler/F3 tier; pointers strings proposal §2.3 and collections proposal §2.4 |
| `bufPushDec` i64-min literal defect | `talma_strings/ARC-CLOSURE.md`; `talma_c7/PROPOSAL.md` §7 | Carried; no lexer/literal change; fixtures use ASCII literals and runtime arithmetic/bytes | next lexer/literal tier; strings closure |
| F1 lexer `errNonAscii` unreachable | strings records; `talma_c7/PROPOSAL.md` §7 | Carried; no lexer change; fixtures use ASCII source literals | next lexer/literal tier; strings proposal §2.1 |
| F2 UTF-8-only byte transport | strings records; collections proposal §7 | Carried fixture constraint; path/name bytes built with runtime stores | assembler/lexer tier; strings proposal §2.2 |
| `stringCopy` API reconciliation | strings closure; collections proposal §7 | Carried; platform arc adds no String copy API | boundary/API later tier; `talma_s3/test/u12_trunc.talma`, `talma_s1/test/copy_valid.talma` |
| M9a poison byte-tail fix; M9b poison cost | strings closure; `talma_c7/PROPOSAL.md` §7 | Carried; no runtime prelude/poison change; raw libc backing stores remain outside Talma poison | runtime/perf tier; strings closure/s1/s4 pointers |
| G10 fault algebra | strings/stdlib/collections closures | Carried; no compiler cell/type/drop change; inherited G10/V9 fixtures stay green | RC/fault-test tier; inherited G10/V9 fixtures |
| prelude-scan conservatism (`formsUseString`/`View`/`S3`/`Fmt`) | strings/stdlib closures; `talma_c7/PROPOSAL.md` §7 | Carried; no new compiler prelude name or builtin | compiler/surface tier; scans at `talma_c7/src/compiler.talma:2555,2591,2629,2661` |
| String-literal Valgrind temporaries | strings closure; collections closure | Carried fixture discipline; fixtures bind string literals before calls and use byte buffers | compiler/literal temporary tier; reproducers s3 `u2_wrappers`/`u4_decode` |
| noncharacter/normalization/collation policy | strings closure; collections closure | Carried; platform paths/names are arbitrary non-NUL bytes; no Unicode normalization/collation | item 5/`bjq`/locale tier; s4 W1/noncharacter records |
| `Stat` allocation cost | stdlib closure; `talma_c7/PROPOSAL.md` §7 | Carried/documented; `std/plat/stat` keeps one 48-byte `Stat` cell per call; phase-2 `bdu` measurement or item 6 decides a non-allocating carrier | phase-2 `bdu` or item 6; `talma_m6`/`talma_c7` records |
| single-threaded static scratch (item 6) | stdlib closure; `talma_c7/PROPOSAL.md` §7 | Carried; new boundary owns one shared single-threaded path/stat scratch; item 6 threads must revisit or use caller buffers | item 6; pointers m4-m7 records |
| closed-handle UB | stdlib closure; `talma_c7/PROPOSAL.md` §7 | Carried/documented; fixtures use in-range closed fd 999 `EBADF` and do not double-close; no new guarantee | item 6/API later; `talma_c7/FREEZE_READINESS.md` |
| `envGetR` pointer lifetime | `talma_c7/PROPOSAL.md` §3.4 | Carried/documented; new `std/plat/env` keeps libc-owned pointer lifetime | item 6/API later; `talma_c7/PROPOSAL.md` §3.4 |
| `writeAll` zero-progress limit | `talma_c7/PROPOSAL.md` §3.4; collections closure | Carried/documented; `std/plat/io` keeps `EINTR` retry and zero-progress error; no partial byte count added | later I/O API tier; `talma_c7/PROPOSAL.md` §3.4 |
| c7 `free` extern return type | `talma_c7/FREEZE_READINESS.md` deviations | Carried/documented; new `std/os` binds `free` with `ptr` return; no `noreturn` binding | compiler extern specialization or docs; probe in c7 freeze readiness |
| c7 `exit` in non-tail if value with `i32` first parameter | `talma_c7/PROPOSAL.md` §7 | Carried/open; new portable modules avoid non-tail `exit` in `i32`-first-parameter function values | compiler/emitter/verifier lowering tier; reproducer in `talma_c7/PROPOSAL.md` §7 |
| G5 Valgrind host condition; perf record host limit | strings/stdlib closures; `talma_c7/FREEZE_READINESS.md` | Carried host conditions; gates run Valgrind when present and print explicit skip when absent; perf measurement records refusal/availability | CI/host and phase-2 measurement; `talma_c7/FREEZE_READINESS.md` |
| stdlib ARC §10 open item: platform scope beyond 64-bit Linux/glibc and `__errno_location` portability | `talma_stdlib/ARC-PROPOSAL.md` §10 | Resolved in design and delivered by o1/o5: `std/os` owns target errno binding and facts; second target `linux-glibc-aarch64` staged; further targets need a named need | o1/o5; probes in each tier |
| `-I` second-root contract and later build-driver default-root decision | collections proposal §3.7/§8; PR #26 review | Settled: old `-I` contract unchanged; platform roots explicit under `--target`; inherited default roots unchanged; default-root change deferred | o5/o6 driver tier; collections proposal §3.7/§8 and `talma_platform/ARC-PROPOSAL.md` §3.1 |
| inherited m6/m7 ABI probes pin x86_64 and do not name host/target | baseline inventory; `talma_c7/check-step.sh:4432-4473`, `:4795-4837` | Addressed for new layer by o1/o3/o5 probes naming target/host/field/actual/expected; inherited probes left unchanged; arm64 CI job runs platform gate | o1/o3/o5/o6; `talma_platform/ARC-PROPOSAL.md` §3.4/§3.8 |
| compiler CLI had no target option, assembler host ISA only, `.clif` had no target marker | baseline inventory; `talma_c7/src/compiler.talma:10688-10711`, `assembler/src/main.rs:484-529`, `talma_build.sh:76,109,122,134` | Resolved by o5 target selection (`--target` marker, assembler lookup, driver host==target check); o6 verifies on both targets | o5; probes in §3.3/§3.4 |
| baseline host lacks aarch64/musl cross/emulation toolchain | `talma_platform/ARC-PROPOSAL.md` §2.2 | Recorded; no cross/emulated execution claimed; native arm64 CI job settled second-target execution with `ABI MATCH target=linux-glibc-aarch64 host=linux-glibc-aarch64` on `ubuntu-24.04-arm` | o6; run `50563856847` |
| old OS modules duplicate platform facts across five files and scratch sizes | baseline inventory §2.4 | Resolved for new layer by one `std/os` boundary; old modules frozen with reconciliation trigger | o1 and later reconciliation tier; §3.1 |
| identifier grammar correction | `talma_o5/PROPOSAL.md` §2, §11 | Applied in compiler, assembler, and driver: three `<os>-<libc>-<arch>` components with lowercase ASCII, digit, underscore; no silent default target | o5; `talma_o5/PROPOSAL.md` §2 |
| compiler carries target marker only | `talma_o5/PROPOSAL.md` §3, §11 | Compiler validates syntax only and opens no target file; assembler and driver reject unknown ids; marker is one line `;@target <id>` before program emit | o5; o6 `--target` probes |
| explicit baseline ISA path versus default native path | `talma_o5/PROPOSAL.md` §4, §11 | Explicit `--target` path uses baseline target features, `is_pic=true`, `preserve_frame_pointers=true`; default path remains `cranelift_native` byte-identical; o6 arm64 job exercises explicit path and tail calls | o5 assembler; o6 arm64 job |
| host-arch-only lookup | `talma_o5/PROPOSAL.md` §4, §11 | Crate enables host architecture only; non-host ids fail at host check before `isa::lookup` naming target id and host | o5 assembler; o6 fail-closed assembler arm |
| `osPageSize` 64K-page condition | `talma_o5/PROPOSAL.md` §6, §11 | Measured on the native arm64 runner: `osPageSize=4096`, equal to the staged value; the 64K-page condition did not fire on this runner | o6 arm64 job; `talma_o6/FREEZE_READINESS.md` |
| aarch64 execution hypothesis | `talma_o5/PROPOSAL.md` §6; `talma_platform/ARC-PROPOSAL.md` §4 | Settled by the native arm64 job: host-target fixtures built and ran, and the ABI probe printed `ABI MATCH target=linux-glibc-aarch64 host=linux-glibc-aarch64`; x86_64 host has no aarch64 compiler or emulator | o6 arm64 job; `talma_o6/check-platform.sh` |
| parent snapshot duplication | `talma_o5/PROPOSAL.md` §11 | Retained: `talma_o5/test/parent/` and `talma_o6/test/parent/ci.yml` keep pinned snapshots for before-failing arms | o5/o6 gates; `talma_o6/FREEZE_READINESS.md` |
| arm64 runner availability | `talma_platform/ARC-PROPOSAL.md` §4; o6 finding | Settled: GitHub-hosted `ubuntu-24.04-arm` with Rust 1.99.1, host `cc`, glibc, assembler build, assembler gate, and platform gate ran green in 1m42s within the 15-minute timeout | o6; CI run `50563856847`, `platform-arm64` job |
| aarch64 measured values | o6 finding | Measured and retained unchanged: native arm64 ABI probe printed `ABI MATCH target=linux-glibc-aarch64 host=linux-glibc-aarch64`; all 52 staged values matched, including `osPageSize=4096`, `osStatSize=128`, `osStatOffMode=16`, `osDirentSize=280`, and 128-byte `osStatScratch`; no field was edited | o6 arm64 job; `talma_o6/FREEZE_READINESS.md` |
| tail-call frame-pointer result | o6 finding | Settled: existing `preserve_frame_pointers=true` built and ran `talma_o6/test/tailcall.talma` (1,000,000 direct tail-recursion steps) and `talma_o6/test/platform.talma` (direct tail recursion 200000 steps plus calls) on the arm64 host with exit 0; assembler/verifier passed | o6 arm64 job; `talma_o6/check-platform.sh` |
| inherited o5 historical gate status | o6 finding | `talma_o5/check-step.sh` stays an unchanged historical gate; its platform tree check expects the pre-o6 13-file tree and is not run after o6 adds `ARC-CLOSURE.md`; the current cumulative gate is `talma_o6/check-step.sh`, with inherited O5 checks adapted only for the 14-file tree and o6 doc/gate tokens, O5d current-doc/CI retargets, and the authorized O5a parent-target marker check replacing the stale o4-parent before-failing expectation | o6 gate; `talma_o6/FREEZE_READINESS.md` inherited adaptations |

## Closure criteria and falsifier

The closure criteria and falsifier below follow
`talma_platform/ARC-PROPOSAL.md` §5. The closure criteria are: all six tiers
`talma_o1` through `talma_o6` merged and frozen; o1-o4 and o6 source/seed
identity recorded; o5 fixed point green with new seed recorded; inherited
c1-c7 gates and the model corpus green on the baseline host; both target ABI
probes green with host/target naming; mismatch and fail-closed host/target/
unknown arms fired; both CI jobs green with the recorded runner; new-root
module hashes recorded; every carried and new finding has a disposition; no
performance claim without a per-platform measurement under
`docs/PERFORMANCE_DISCIPLINE.md`.

Closure falsifier: any tier `talma_o1` through `talma_o6` lacks a gate record,
any inherited gate or the model corpus fails on its host, any old stdlib or
collection hash differs from §2.1, either ABI probe fails or omits
host/target/field on mismatch, any host/target/unknown fail-closed arm exits
0, the second CI job is absent or fails to prove its runner/toolchain path,
any new-root module hash differs from its frozen value, or any carried or new
finding lacks a disposition.

## Plan pointer

The arc closes at `talma_o6`. The remaining objectives and phase order are
recorded in `docs/TOOL_LANGUAGE_PLAN.md`; this record adds no run-goal list
and no phase-2 baseline.
