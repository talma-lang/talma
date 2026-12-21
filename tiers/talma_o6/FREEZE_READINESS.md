# talma_o6 freeze-readiness: platform CI matrix and arc closure

Built and self-hosting from the `talma_o5` seed, with inherited c1-c7,
O1a-O5d gates and the model corpus green on the x86_64 host. This is the
as-built record for `talma_o6/PROPOSAL.md` and the `talma_o6` row of
`talma_platform/ARC-PROPOSAL.md` §3.7. Both CI jobs passed on the functional
head (CI run `50563856847`, head
`d51fc8befc088a98ea6261be0924b49b4f6061d5`), and the native arm64 ABI probe
measured and retained all 52 staged aarch64 values unchanged.

- Source: `talma_o6/src/compiler.talma`, 12208 lines, 629075 bytes, sha256
  `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`,
  byte-identical to `talma_o5/src/compiler.talma` (`cmp -s` exit 0).
- Frozen seed: `talma_o6/frozen.clif`, 1111902 bytes, sha256
  `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`,
  byte-identical to `talma_o5/frozen.clif` (`cmp -s` exit 0); parent seed
  `talma_o5/frozen.clif` has the same size and hash.
- Gate command: `bash talma_o6/check-step.sh` on the x86_64 host; final line
  `all checks passed (.clif size: 1111902 bytes)`.
- Platform gate: `bash talma_o6/check-platform.sh` on any supported host.
- Closure record: `talma_platform/ARC-CLOSURE.md`, 25096 bytes, sha256
  `e0fec004d4abbce27e73f13bc2cff4b0217fe710fa50293ef6f691d43468704d`,
  pinned in `talma_o6/check-step.sh` (O5a, O5d, O6c).
- Gate artifacts: `talma_o6/check-step.sh`, 13369 lines, 754333 bytes, mode
  755, `bash -n` clean, sha256
  `87d58ecff7e74a616192c4eb3493e10572459886efa849fe45215f260e20dc43`;
  `talma_o6/check-platform.sh`, 29577 bytes, mode 755, `bash -n` clean,
  sha256 `db6ce7d191c556dbad9de0d41c3eaa9ceaaadfa2bad1b4477077eb2ff3fc1eea`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `cc (Solus) 15.2.1
  20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`; `ldd (Solus) 2.44`;
  `Python 3.14.11`.

## Baseline verification

```
$ git rev-parse HEAD
a20dab37223f3d83c69f7e147f1bac1dd214f0cf
$ git status --short
(empty)
$ stat -c '%s %n' talma_o5/src/compiler.talma talma_o5/frozen.clif
629075 talma_o5/src/compiler.talma
1111902 talma_o5/frozen.clif
$ sha256sum talma_o5/frozen.clif talma_o5/src/compiler.talma \
    talma_o6/frozen.clif talma_o6/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b  talma_o5/frozen.clif
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77  talma_o5/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b  talma_o6/frozen.clif
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77  talma_o6/src/compiler.talma
```

## Exact inherited adaptations in `talma_o6/check-step.sh`

Compared with `talma_o5/check-step.sh`, these are the only inherited changes:

1. Header paths and labels:
   - `SRC="$ROOT/talma_o5/src/compiler.talma"` ->
     `SRC="$ROOT/talma_o6/src/compiler.talma"`.
   - `PARENT_FROZEN="$ROOT/talma_o4/frozen.clif"` ->
     `PARENT_FROZEN="$ROOT/talma_o5/frozen.clif"`.
   - banner `talma_o5 step check (target selection and linux-glibc-aarch64
     target root; bootstrap from talma_o4/frozen.clif)` ->
     `talma_o6 step check (platform CI matrix and closure; bootstrap from
     talma_o5/frozen.clif)`.
   - steps (1)-(4), (6)-(7) parent/child labels changed from o4/o5 to o5/o6:
     `(1) build P (o5) from talma_o5/frozen.clif`, assembler fail message
     `talma_o5/frozen.clif`, `(2) P (o5) emits o6 source -> clif_A`,
     `(3) build A (o6) from clif_A`, `(4) A (o6) emits o6 source -> clif_B`,
     `(6) build B (o6) from clif_B`, `(7) B (o6) emits o6 source -> clif_C`.
   - gate (5) info: `same (EXPECTED for o6 — no-flag emission and compiler
     source unchanged from o5; parent==child fixed point on the same source)`;
     differing-path info says `changed o5 emit path`.
2. Thirty-seven seed comparison lines retargeted from
   `$ROOT/talma_o5/frozen.clif` to `$ROOT/talma_o6/frozen.clif`:
   - 19 frozen-seed comparisons against `$SCRATCH/clif_B`: M1i, M2c, M3c,
     M4e, M5c, M6c, M7c, M8c, C1d, C2d, C3d, C4d, C5d, C6d, C7d, O1d, O2d,
     O3d, O4d.
   - 18 self-reproduction comparisons `$SCRATCH/<tier>_self.clif`: M2c, M3c,
     M4e, M5c, M6c, M7c, M8c, C1d-C7d, O1d-O4d.
   - The `O5SEED="$ROOT/talma_o5/frozen.clif"` assignment and O5d o5
     source/seed checks stay on o5.
3. Inherited O5a platform tree extension:
   - exact top-level list line `[ "$O5PLAT" = "ARC-PROPOSAL.md lib probe " ]`
     -> `[ "$O5PLAT" = "ARC-CLOSURE.md ARC-PROPOSAL.md lib probe " ]`.
   - count line `[ "$o5_platform_files" -eq 13 ]` /
     `expected 13` -> `-eq 14` / `expected 14`.
   - added exact line to `O5A_PLATHASHES`:
     `<closure-sha256> talma_platform/ARC-CLOSURE.md`.
   - info line `platform root 13 files/hashes` -> `14 files/hashes`.
   - added the same exact line to `O5D_HASHES`.
4. Inherited O5a parent-target adaptation at
   `talma_o6/check-step.sh:12251-12264` and its O5a info line at line 12316:
   - The historical o5 before-failing arm assumed an o4 parent that rejected
     `--target` and emitted no marker; in o6 the parent `P` is the o5 seed
     compiler (`PARENT_FROZEN="$ROOT/talma_o5/frozen.clif"`), which implements
     `--target`.
   - The replaced block runs `"$SCRATCH/P" --target linux-glibc-x86_64
     "$O5T/plain.talma"` to `$SCRATCH/o5_p_target.clif` /
     `$SCRATCH/o5_p_target.err` under `ulimit -c 0; ulimit -v 4000000`, and
     requires exit 0, a nonempty emit, line 1 equal to
     `;@target linux-glibc-x86_64`, exactly one line matching `^;@target `,
     and no `^;@target ` line in the existing no-flag
     `$SCRATCH/o5_plain_P.clif`. Old `unknown option` rejection and
     `--target` failure expectations are removed.
   - The O5a info line changed `parent before-failing` to
     `parent target marker`. The O5a marker fire-on-fault arm (disabled
     `emitTargetMarker`) is unchanged.
   - No `talma_o5/*` file or historical o5 assertion changed.
5. Inherited O5d current-doc/current-gate retargets:
   - `README.md`: `talma_o6/check-step.sh` and `talma_o6/frozen.clif` checks
     (messages `missing o6 gate`/`missing o6 seed`); `linux-glibc-aarch64`
     check unchanged.
   - `BENCHMARKS.md` and `docs/PERFORMANCE_DISCIPLINE.md`:
     `talma_o6/check-step.sh` checks.
   - CI: `bash talma_o6/check-step.sh` check; inherited
     `bash talma_o4/check-step.sh` negative check kept; added negative
     `bash talma_o5/check-step.sh` check.

No other inherited assertion, hash list, old-root list, policy block, or
model-corpus call changes. The o5 `PROPOSAL.md`/`FREEZE_READINESS.md` token
and hash checks stay unchanged.

## Fixture hashes and baseline snapshots

| file | sha256 |
|---|---|
| `talma_o6/test/platform.talma` | `98633249a419ede2c7415eda5b7db49efb90ef113d436dc999a0b76ace9f4453` |
| `talma_o6/test/tailcall.talma` | `7ca34f5f6fed613a241b944459d5fcedf3dde5354a217a9015a5dc74f61f721f` |
| `talma_o6/test/os_abi_probe_linux-glibc-x86_64.talma` | `9efbbd79e64ff923df95bcae3d6c178c3cfa5867b58b3dbaeb71606474e9fc3e` |
| `talma_o6/test/os_abi_probe_linux-glibc-aarch64.talma` | `613984c566144c4674a96e14d086b2012208fe51000b1f65c8968576fd15e579` |
| `talma_o6/test/ci_policy.py` | `9cb2e0d43c153dff3975a048937d17ef205780b8fe88346fa3a33715371e169d` |
| `talma_o6/test/platform_policy.py` | `0d7d1a3b55a92c5db3d86adf49301d8359cf75212ac6e09407b5f3a279db15ae` |
| `talma_o6/test/parent/ci.yml` | `903b48517e4aaa471c0d11eed6d9118bea906cb04dfc091949106495218df5f9` |

The parent CI snapshot is the baseline o5 `.github/workflows/ci.yml` (one
job, `bash talma_o5/check-step.sh`). `talma_o5/check-platform.sh` is absent.

## Platform gate evidence

On the x86_64 host (`Linux 7.3.8-378.current x86_64`), `bash
talma_o6/check-platform.sh` exited 0 with:

```
(platform host) ok (linux-glibc-x86_64)
(platform host fault) unsupported host id arm exited 1 with UNSUPPORTED_HOST ...
static-contract-ok
(platform static) both targets 72 exports/14 externs/2 scratch bytes/73 defns/52 constants, wrapper bodies, 52 probe keys/markers, pinned 13 platform hashes ok
(platform fixtures) host-target platform and direct tail-call fixtures built and ran ok
ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64
(platform ABI measured) osWordSize=64 osPointerSize=8 osLongSize=8 osIntSize=4 osPathMax=4096 osNameMax=255 osPipeBuf=4096 osPageSize=4096 osStatSize=144 osStatOffDev=0 osStatOffIno=8 osStatOffMode=24 osStatOffSize=48 osStatOffBlksize=56 osStatOffBlocks=64 osDirentSize=280 osDirentOffType=18 osDirentOffName=19
ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osPathMax actual=4096 expected=4095
(platform fail-closed driver unknown) talma_build.sh: compile stage failed: target linux-glibc-riscv64 missing .../talma_platform/lib/targets/linux-glibc-riscv64/target-id
(platform fail-closed driver mismatch) talma_build.sh: compile stage failed: host=linux-glibc-x86_64 target=linux-glibc-aarch64 host probe .../talma_platform/probe/host_id.c
(platform fail-closed assembler unknown) talma_assembler: --target: unknown target id: linux-glibc-riscv64
(platform fail-closed assembler non-host) talma_assembler: --target: target linux-glibc-aarch64 (aarch64-unknown-linux-gnu) does not match host linux-glibc-x86_64 (x86_64-unknown-linux-gnu)
(platform fail-closed) unknown target, host mismatch, and assembler arms ok
check-platform: all checks passed host=linux-glibc-x86_64
```

## Aarch64 hypothesis disposition

Measured on CI run `50563856847`, `platform-arm64` job `156020279107` on
`ubuntu-24.04-arm`. Both `bash assembler/check-step.sh` and `bash
talma_o6/check-platform.sh` exited 0 in 1m42s. The native arm64 C header probe
and Talma `std/os` probe matched all 52 keys and the host/target markers:

```
ABI MATCH target=linux-glibc-aarch64 host=linux-glibc-aarch64
(platform ABI measured) osWordSize=64 osPointerSize=8 osLongSize=8 osIntSize=4 osPathMax=4096 osNameMax=255 osPipeBuf=4096 osPageSize=4096 osStatSize=128 osStatOffDev=0 osStatOffIno=8 osStatOffMode=16 osStatOffSize=48 osStatOffBlksize=56 osStatOffBlocks=64 osDirentSize=280 osDirentOffType=18 osDirentOffName=19
(platform fixtures) host-target platform and direct tail-call fixtures built and ran ok
check-platform: all checks passed host=linux-glibc-aarch64
```

Every staged `linux-glibc-aarch64` descriptor value is measured and retained
unchanged: all 52 values matched, including `osPageSize=4096`,
`osStatSize=128`, `osStatOffMode=16`, the 128-byte `osStatScratch`,
`osDirentSize=280`, and `osDirentOffType=18`/`osDirentOffName=19`. The direct
tail-call fixture `talma_o6/test/tailcall.talma` (1,000,000 steps) and
`talma_o6/test/platform.talma` (200000-step tail recursion plus direct calls)
built and exited 0 under `preserve_frame_pointers=true`; the assembler and
verifier passed, so no assembler setting or o5 artifact changed. No ABI
mismatch occurred and no pinned aarch64 `std/os.talma` hash changed.

## Gate, CI, and findings evidence

Local x86_64 gates:

```
$ time bash assembler/check-step.sh
assembler checks passed
real 0m33.907s
$ time bash talma_o6/check-platform.sh
check-platform: all checks passed host=linux-glibc-x86_64
real 0m0.415s
$ time bash talma_o6/check-step.sh
all checks passed (.clif size: 1111902 bytes)
real 2m33.346s
```

`talma_o6/check-step.sh` evidence lines from the accepted run:

```
(O5a) compiler marker/CLI, no-flag byte identity (plain+platform, file+stdin), placement, malformed/unknown/duplicate/no-root, parent target marker, aarch64 compile-only symbols/host reject, marker fault, errno_opencreate ok
(O6a) o6/o5 source+seed identical, fixed point (5)/(8), seed 1111902 bytes sha256 2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b, source sha256 f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77, self-reproduction, zero marker/prelude, source/seed mutations detected ok
(O6b) check-platform.sh exit 0: ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64
(O6c) closure record tokens, sha256 e0fec004d4abbce27e73f13bc2cff4b0217fe710fa50293ef6f691d43468704d, match-nonempty token mutation detected ok
(O6d) CI policy two jobs/runner labels/timeout/toolchain/build/gates, parent before-failing, three CI sed faults, target-naming fault, fixtures/parent CI hashes, executable/bash -n ok
all checks passed (.clif size: 1111902 bytes)
```

CI run `50563856847` on functional head
`d51fc8befc088a98ea6261be0924b49b4f6061d5`, URL
`https://github.com/hakimjonas/talma/actions/runs/50563856847`:

| job | runner label | result | started | completed | duration |
|---|---|---|---|---|---|
| `check` | `ubuntu-latest` | success | 2026-12-20T01:15:29Z | 2026-12-20T01:26:24Z | 10m55s |
| `platform-arm64` | `ubuntu-24.04-arm` | success | 2026-12-20T01:15:27Z | 2026-12-20T01:17:09Z | 1m42s |

The `platform-arm64` job log shows `assembler checks passed`, both host-target
fixtures running, `ABI MATCH target=linux-glibc-aarch64
host=linux-glibc-aarch64`, the measured values above, and `check-platform:
all checks passed host=linux-glibc-aarch64`. The final docs/closure evidence
update reruns CI for the reported PR head.
