# talma_o6 proposal: platform CI matrix and OS/platform arc closure

As-built record for the sixth tier of the OS/platform abstraction arc
(`talma_platform/ARC-PROPOSAL.md` §3.4, §3.6, §3.7, §3.8, §3.9, §3.10, §3.11,
§4, §5). Baseline `main`: `a20dab37223f3d83c69f7e147f1bac1dd214f0cf`, working
tree clean; PR #40 landed at `feba7eaa4fc47ed31eee4e1472b4cda110c76314`.
Parent seed: `talma_o5/frozen.clif`, 1111902 bytes, sha256
`2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`. Parent
compiler source: `talma_o5/src/compiler.talma`, 12208 lines, 629075 bytes,
sha256 `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`.

**Evidence labels.** A claim is measured when it names the command, instrument,
conditions, and output; derived when it names premises and the step; hypothesis
when it names the observation that would settle it. Load-bearing claims carry a
falsifier.

---

## 1. Claim, scope, and compiler decision

`talma_o6` adds the two-job platform CI matrix, the standalone platform gate
`talma_o6/check-platform.sh`, the cumulative gate `talma_o6/check-step.sh`, the
closure record `talma_platform/ARC-CLOSURE.md`, test fixtures, and front-door
documentation updates. It changes no compiler behavior, assembler behavior,
driver behavior, library module, or inherited assertion beyond the exact
retargets recorded in `FREEZE_READINESS.md`.

`talma_o6/src/compiler.talma` and `talma_o6/frozen.clif` are byte-identical
copies of the o5 files. No compiler change means no compile-time scaling set
applies; the o5 scaling record remains the latest compiler scaling record.
`talma_o6` makes no performance claim and adds no runtime benchmark row.

Scope as built: `talma_o6/{src/compiler.talma,frozen.clif,PROPOSAL.md,
FREEZE_READINESS.md,check-step.sh,check-platform.sh,test/}`,
`talma_platform/ARC-CLOSURE.md`, `.github/workflows/ci.yml`, `README.md`,
`BENCHMARKS.md`, `archive/README.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
`docs/BACKEND_ASSEMBLER_NOTE.md`, `docs/TOOL_LANGUAGE_PLAN.md`, and `STATE.md`
only for factual findings if any. `talma_o5/*`, `talma_platform/ARC-PROPOSAL.md`,
the 13 existing `talma_platform` files, assembler source, driver, and older
inherited gates are unchanged.

## 2. Baseline

Measured at baseline before changes:

```
$ git rev-parse HEAD
a20dab37223f3d83c69f7e147f1bac1dd214f0cf
$ git status --short
(empty)
$ sha256sum talma_o5/src/compiler.talma talma_o5/frozen.clif
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77  talma_o5/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b  talma_o5/frozen.clif
$ sha256sum talma_o6/test/parent/ci.yml
903b48517e4aaa471c0d11eed6d9118bea906cb04dfc091949106495218df5f9  talma_o6/test/parent/ci.yml
```

`talma_platform` had 13 files before this tier; adding `ARC-CLOSURE.md` makes
14. The inherited O5a and O5d platform hash lists in `talma_o6/check-step.sh`
are extended by the closure record hash and the O5a exact top-level name list
and file count are extended to 14, recorded in `FREEZE_READINESS.md`.

## 3. CI matrix

`.github/workflows/ci.yml` keeps the `push`/`pull_request` triggers and has
exactly two active jobs with `timeout-minutes: 15`, `actions/checkout@v4`,
Rust `1.99.1` through `dtolnay/rust-toolchain@master`, and
`cargo build --release --locked --manifest-path assembler/Cargo.toml`:

| job | runner | steps after setup |
|---|---|---|
| `check` | `ubuntu-latest` | `bash assembler/check-step.sh`, `bash talma_o6/check-step.sh` |
| `platform-arm64` | `ubuntu-24.04-arm` | `bash assembler/check-step.sh`, `bash talma_o6/check-platform.sh` |

Neither job uses `continue-on-error`, `if: false`, emulation, cross-compilation,
or a wall-clock timing assertion. The `ubuntu-24.04-arm` label and Rust 1.99.1
/ `cc` / glibc / assembler toolchain path were settled by the first green
`platform-arm64` run (CI run `50563856847`, 1m42s). The CI policy validator `talma_o6/test/ci_policy.py` enforces the two
jobs, runner labels, timeout, toolchain, build, gate steps, and absence of
disabled or timing-asserting steps. The parent o5 CI snapshot
`talma_o6/test/parent/ci.yml` fails the policy because it lacks
`platform-arm64` and `check-platform.sh`.

## 4. Standalone platform gate

`talma_o6/check-platform.sh` uses a scratch directory cleaned by trap and
fails closed on unsupported hosts. It runs:

1. Host id: compile and run `talma_platform/probe/host_id.c`; require exactly
   one canonical id line from `linux-glibc-x86_64` or `linux-glibc-aarch64`,
   with a fire-on-fault copy disabling both positive branches requiring
   nonzero exit and `UNSUPPORTED_HOST`.
2. Static contract for both targets: exact target root file sets, one-line
   `target-id`, 72 exports, 14 externs, 2 scratch bytes, 73 defns, 52 `i64`
   constants, equal wrapper bodies after normalizing constants and scratch
   literals, 52 matching probe keys and correct markers, pinned hashes for
   the 13 pre-existing platform files, portable module set, and target list.
3. Scratch compiler from `talma_o6/frozen.clif` under the 4 GB compile cap,
   then host-target `platform.talma` and `tailcall.talma` built through
   `talma_build.sh --target "$HOST_ID"`, run for exit 0 and exact output
   (`o6 platform ok\n`) or exit 0. `tailcall.talma` exercises 1,000,000-step
   direct tail recursion and a direct function call, exercising the aarch64
   `preserve_frame_pointers=true` path on the arm64 host.
4. Host-target C header probe against the host-specific Talma ABI probe over
   the target/platform/collections/stdlib roots with `--target "$HOST_ID"`;
   comparator checks all 52 keys and prints `ABI MATCH target=<id> host=<id>`
   or `ABI MISMATCH target=<id> host=<id> field=<name> actual=<header value>
   expected=<std/os value>`. The gate also prints the measured key values.
5. Injected mismatch arm: scratch copy of the host target `std/os.talma` with
   `osPathMax` changed from 4096 to 4095 by match-nonempty sed; require
   nonzero comparator exit with `ABI MISMATCH ... field=osPathMax actual=4096
   expected=4095`.
6. Fail-closed arms: driver unknown id `linux-glibc-riscv64` naming the id and
   missing target root before compiler invocation with no output; driver host
   mismatch naming `host=` and `target=` before compiler invocation with no
   output; assembler unknown id naming the id and `--target` and assembler
   non-host id naming both id and host, each nonzero, writing no object and
   preserving a pre-existing output. No fallback target or host ISA on failure.
7. Supported target table entry: both supported host ids require their target
   root and probes; a missing entry exits nonzero naming host and target with
   no fallback to `x86_64`.

## 5. Cumulative gate adaptations and O6 block

`talma_o6/check-step.sh` copies the `talma_o5/check-step.sh` body with the
exact inherited changes recorded in `FREEZE_READINESS.md`: source/seed path
and parent o5/child o6 labels, 37 seed comparison lines retargeted from o5 to
o6, O5a platform tree extension from 13 to 14 files plus `ARC-CLOSURE.md` and
its hash in O5a/O5d, O5a parent-target adaptation, and O5d current-doc/CI
retargets from o5 to o6 with an added negative o5 CI-gate check. No other
inherited assertion changes.

The historical o5 before-failing arm assumed an o4 parent that rejected
`--target`; in o6 the parent `P` is built from `talma_o5/frozen.clif` and
implements `--target`. The inherited block at
`talma_o6/check-step.sh:12251-12264` is therefore a positive parent target
marker check: `$SCRATCH/P --target linux-glibc-x86_64` must exit 0, emit a
nonempty file whose line 1 is `;@target linux-glibc-x86_64`, and contain
exactly one `^;@target ` line; the existing no-flag `$SCRATCH/o5_plain_P.clif`
check still requires no marker. The O5a info line at line 12316 names
`parent target marker`. No `talma_o5/*` file or historical o5 assertion
changed; the O5a marker fire-on-fault arm is unchanged.

The appended O6 block covers: source/seed identity and `cmp -s` byte mutation
arms; fixed point (5)/(8), seed equality to converged B emit, self-reproduction,
zero prelude/marker, no top-level use/export; `check-platform.sh` executable,
`bash -n` clean, and invocation requiring the x86_64 ABI MATCH line and all
platform checks; closure record token/hash checks with a match-nonempty token
mutation; CI policy positive, parent-CI before-failing, three CI sed faults,
target-naming policy positive/fault, fixture/parent-CI hashes, and executable/
`bash -n` checks. The gate ends with
`all checks passed (.clif size: 1111902 bytes)` on the x86_64 host.

## 6. Fixtures

`talma_o6/test/platform.talma`: host-target fixture importing `std/os`,
`std/plat/{io,env,stat,dir,fallible}`, `std/option`, `std/result`, and
`std/error`; direct tail recursion 200000 steps plus direct function call and
wrapper checks; writes `o6 platform ok\n`.
`talma_o6/test/tailcall.talma`: direct tail recursion 1,000,000 steps plus
direct call, exit 0 on match. Host-specific Talma ABI probes
`talma_o6/test/os_abi_probe_linux-glibc-x86_64.talma` and
`os_abi_probe_linux-glibc-aarch64.talma` print 52 `os*` constants and the
matching `target=` line. Policy validators `talma_o6/test/ci_policy.py` and
`talma_o6/test/platform_policy.py`; parent CI snapshot
`talma_o6/test/parent/ci.yml`. All hashes are recorded in
`FREEZE_READINESS.md` and pinned in O6d (parent CI snapshot) and the fixture
hash list.

## 7. Measurement and instruments

`talma_o6` changes no compiler source, so no compile-time scaling set applies;
the source is single-file with no top-level `use`/`export`. `talma_o6` makes
no performance claim and adds no benchmark row. The ABI probe compares
compile-time header constants against `std/os` exports and cannot see libc
function behavior, syscall return values, or kernel behavior. The platform
gate is a correctness gate with no quiet-machine timing assertion. Inherited
Valgrind/perf host conditions and instrument limits apply unchanged. The
arm64 CI run is the instrument that settles the staged aarch64 descriptor
values and the `preserve_frame_pointers=true` tail-call hypothesis.

## 8. Aarch64 hypothesis disposition

CI run `50563856847`, `platform-arm64` on `ubuntu-24.04-arm`, passed the
assembler gate and `talma_o6/check-platform.sh`. The native arm64 C/Talma ABI
probe printed `ABI MATCH target=linux-glibc-aarch64 host=linux-glibc-aarch64`
and all 52 staged values matched and were retained unchanged:
`osWordSize=64 osPointerSize=8 osLongSize=8 osIntSize=4 osPathMax=4096
osNameMax=255 osPipeBuf=4096 osPageSize=4096 osStatSize=128 osStatOffDev=0
osStatOffIno=8 osStatOffMode=16 osStatOffSize=48 osStatOffBlksize=56
osStatOffBlocks=64 osDirentSize=280 osDirentOffType=18 osDirentOffName=19`.
The 128-byte `osStatScratch`, `osStatSize=128`, and `osStatOffMode=16` matched.
`talma_o6/test/platform.talma` and `talma_o6/test/tailcall.talma` built and ran
exit 0 under `preserve_frame_pointers=true`, settling the aarch64 tail-call
hypothesis with no assembler or o5 artifact change.

## 9. Findings disposition and deviations

The full carried and new findings disposition is recorded in
`talma_platform/ARC-CLOSURE.md` and `FREEZE_READINESS.md`, including the o5
findings (identifier grammar correction, compiler target marker only, explicit
baseline ISA path, host-arch-only lookup, `osPageSize` 64K-page condition,
aarch64 execution hypothesis, parent snapshot duplication) and o6 findings
(arm64 runner availability, aarch64 measured values, tail-call frame-pointer
result, inherited o5 historical gate status). No finding is deleted.
