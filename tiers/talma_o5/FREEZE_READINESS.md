# talma_o5 freeze-readiness: target selection and linux-glibc-aarch64 target root

Built and self-hosting from the `talma_o4` seed, with inherited c1-c7,
O1a-O1d, O2a-O2d, O3a-O3d, and O4a-O4d gates and the model corpus green.
This is the as-built record for `talma_o5/PROPOSAL.md` and the `talma_o5` row
of `talma_platform/ARC-PROPOSAL.md` §3.7.

- Source: `talma_o5/src/compiler.talma`, 12208 lines, 629075 bytes, sha256
  `f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77`.
- New frozen seed: `talma_o5/frozen.clif`, 1111902 bytes, sha256
  `2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b`.
  Parent seed `talma_o4/frozen.clif` remains 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
- Gate command: `bash talma_o5/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1111902 bytes)`; local gate wall time was
  158 s on the x86_64 host (156-158 s across two accepted runs), within the 15-minute CI timeout. CI duration was 9m3s
  on the first accepted PR run (GitHub Actions run 50555942525, head
  `46e686e`); the docs-only evidence update reruns CI for the reported head.
- Gate: `talma_o5/check-step.sh`, 13130 lines, 740049 bytes, mode 755,
  `bash -n` clean, sha256
  `2e5eb493e9b6be5e01df2f776c4dee317e3cff2ff17ec6929e102be42e5adde7`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd (Solus) 2.44`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1 (58cf8f9c3 2026-10-13)`;
  `Python 3.14.11`; `valgrind-3.28.1`; `id -u` = 1000.

## Baseline verification and parent snapshot provenance

```
$ git rev-parse HEAD
2e50250b53b7c0fc90ce77c690aab80a1b7345db
$ git status --short
(empty)
$ stat -c '%s %n' talma_o5/src/compiler.talma talma_o5/frozen.clif
629075 talma_o5/src/compiler.talma
1111902 talma_o5/frozen.clif
$ sha256sum talma_o5/frozen.clif talma_o5/src/compiler.talma
2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b  talma_o5/frozen.clif
f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77  talma_o5/src/compiler.talma
```

Parent snapshot provenance (exact parent commit `0d92288f`, baseline
`2e50250b` tree):

```
$ git show 0d92288f:assembler/src/main.rs | sha256sum
9e9eeb942eb8c0c3f510b60b97fd25054ba096b24c3ea605d8b5b5183f4a5419  -
$ git show 0d92288f:talma_build.sh | sha256sum
b9d67eb7f3224fc30202b62946a26f9ac195c675181186c998988c7acb8ea24c  -
$ sha256sum talma_o5/test/parent/assembler_main.rs talma_o5/test/parent/talma_build.sh
9e9eeb942eb8c0c3f510b60b97fd25054ba096b24c3ea605d8b5b5183f4a5419  talma_o5/test/parent/assembler_main.rs
b9d67eb7f3224fc30202b62946a26f9ac195c675181186c998988c7acb8ea24c  talma_o5/test/parent/talma_build.sh
```

Unchanged parent manifest and lock hashes:

```
20730ec11f107813a7aec64f7639df09ab77a3c31d1dbed38983db68f87e1ec9  assembler/Cargo.toml
aa51839fdcaf0dd02cedfc804dc95745d6ffe6e4b13c7338c71309e9744e3751  assembler/Cargo.lock
```

Parent snapshot duplication is recorded in `PROPOSAL.md` §11. The assembler
scratch build in the o5 gate builds the parent snapshot and the table-swap
mutant with the current manifest/lock, `--offline --locked`, a scratch
`CARGO_TARGET_DIR`, and a 180 s timeout. Measured scratch build times under
those conditions (fresh scratch target directory, rustc 1.99.1, one shared
`CARGO_TARGET_DIR`): parent snapshot 22.15 s, table-swap mutant 10.53 s.

## New platform files and hashes

The `talma_platform` tree has 13 files: `ARC-PROPOSAL.md`, 11 files under
`lib/` (5 portable modules, 3 x86_64 target files, 3 aarch64 target files),
and `probe/host_id.c`. All 13 hashes are pinned in O5a and O5d.

```
1a4717d1d30bae87a5e4489cfa1af7d38509fdc70938d55c5b9e3fff05550902  talma_platform/ARC-PROPOSAL.md
819712f59a00a035324ca199f16bb2976f143bcd354ce629d7a332bc995dba0d  talma_platform/lib/std/plat/dir.talma
fd25dc3808caece434901269193854ecfca2185b699899ec65caa41535eb9ab7  talma_platform/lib/std/plat/env.talma
491ce41c5395cd3e54e12312e747d68fecc502b8cccafe946bca5e9463845d5b  talma_platform/lib/std/plat/fallible.talma
ff00aeac4c6d1504a5d7f97e6e30bb7ebbdc192b7679a68d251c951214fa6db6  talma_platform/lib/std/plat/io.talma
8237669c68ae2aa3cb2f93515b349cac51036cbf9d5a508d83c7099cec215c52  talma_platform/lib/std/plat/stat.talma
68a8066cafe5fbe432d28f332c07ecd3cb88e99b650c6b2614f1bff03886cc94  talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c
38cad9a4da9be2f755f4ee87ec3f1b0ffb78f69b6686ade2a499ac8b08c52477  talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma
afe0e6b2cf3359081e221934a1eb7d7d39fb56d3d96dc29712c2c320894af67d  talma_platform/lib/targets/linux-glibc-aarch64/target-id
d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6  talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3  talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5  talma_platform/lib/targets/linux-glibc-x86_64/target-id
9596570b94c1641ac29790ae108d0782dfa9e12e31844cf7ab3cba1465943a25  talma_platform/probe/host_id.c
```

## Aarch64 hypothesis record

Every staged `linux-glibc-aarch64` descriptor value is a hypothesis with its
source. All values equal the x86_64 values except `osStatSize=128`,
`osStatOffMode=16`, and the 128-byte `osStatScratch`. Sources are glibc
aarch64 headers, Linux asm-generic values, and the kernel page size.
`osPageSize=4096` is explicitly a hypothesis that a 64K-page arm64 kernel can
fail. Native settlement of every field is owned by o6's arm64 ABI probe; if
a field differs, o6 records the actual value and updates `std/os` before
freeze. The x86_64 host cannot execute or compile an aarch64 binary, so the
aarch64 execution claim remains an o6 hypothesis. O5a checks structure
(72 exports, 14 externs, 2 scratch bytes, 73 defn names/order, wrapper bodies
after stripping constants/scratch literals) and the two staged constant
differences; it keeps no hand-maintained ABI expected-value table.

## Compiler, assembler, and driver evidence

- Compiler marker: `B --target linux-glibc-x86_64` emits `;@target
  linux-glibc-x86_64` on line 1 exactly once; no-flag file and stdin emission
  equal parent P byte-for-byte on plain and platform fixtures; options work
  before/after root and `-I`; malformed/empty/missing/duplicate/no-root cases
  fail naming `--target`; unknown valid `linux-glibc-riscv64` compiles with a
  marker; parent P fails `--target` with `unknown option` and has no marker;
  compile-only aarch64 fixture emits the marker and `std/os` symbols and its
  clif fails the assembler host check on x86_64. Marker fire-on-fault builds
  a fault compiler from P with a match-nonempty sed disabling
  `emitTargetMarker` and requires the marker check to fail.
- Assembler: parent snapshot scratch build and sha256 verified; default
  objects byte-identical to parent on an unmarked clif; parent rejects
  `--target` and `;@target`; positive flag/directive/equal arms succeed with
  byte-equal objects and one linked program runs; failure matrix covers
  unknown/malformed/empty/missing/duplicate/wrong-argc/directive/conflict/
  non-host with no object and pre-existing output preserved; table-swap
  match-nonempty mutant fails the positive host arm.
- Driver and host probe: probe positive prints the canonical host id; mutated
  probe forces the unsupported branch and exits nonzero with `UNSUPPORTED_HOST`;
  parent snapshot driver rejects `--target` with exit 2 and `usage`; real
  driver positive is quiet and runs the platform fixture; default output
  path, space paths, `TMPDIR` cleanup, no hidden temp, user `-I` cannot shadow
  `std/os` or `std/plat/*`, user module order and collections/stdlib
  resolution are checked; spy minirepo proves compiler `--target` and exact
  root order `targets/<id>, platform, user -I..., collections, stdlib, root`
  and assembler `--target`; compile/assemble/unknown/usage/host-mismatch
  failures preserve output and clean `TMPDIR`; target-id mismatch, missing
  `std/os.talma`, probe compile failure, probe nonzero exit, and probe wrong
  id exit 1 naming target/probe before compiler invocation; three driver
  match-nonempty fire-on-fault copies break the host check, break root order,
  and drop the assembler `--target` flag, and each is detected.
- Carried o4 `errno_opencreate` arm fires through inherited `o4_expect_fail`.

## Inherited hunks

Fourteen inherited list lines were extended (no assertion text changes):

- O1a, O1d, O2a, O2d, O3a, O3d, O4a, O4d `NEWFILES` lines changed to the
  twelve-file string: `talma_platform/lib/std/plat/dir.talma
  talma_platform/lib/std/plat/env.talma
  talma_platform/lib/std/plat/fallible.talma
  talma_platform/lib/std/plat/io.talma
  talma_platform/lib/std/plat/stat.talma
  talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c
  talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma
  talma_platform/lib/targets/linux-glibc-aarch64/target-id
  talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c
  talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma
  talma_platform/lib/targets/linux-glibc-x86_64/target-id `.
- O1a, O1d, O3a, O3d, O4a, O4d `TARGETS` lines changed to
  `linux-glibc-aarch64 linux-glibc-x86_64 `.

Thirty-seven seed comparison lines were retargeted to
`$ROOT/talma_o5/frozen.clif`:

- 19 frozen-seed comparisons against `$SCRATCH/clif_B`: M1i, M2c, M3c, M4e,
  M5c, M6c, M7c, M8c, C1d, C2d, C3d, C4d, C5d, C6d, C7d, O1d, O2d, O3d,
  O4d.
- 18 self-reproduction comparisons `$SCRATCH/<tier>_self.clif`: M2c, M3c,
  M4e, M5c, M6c, M7c, M8c, C1d-C7d, O1d-O4d.

The 25 `clif_A == clif_B` comparisons remain unchanged and are expected
equal because no-flag emission is unchanged. Header/echo, steps (1)-(8)/(5)
tier labels, and informational tier labels were updated; O2d/O3d/O4d info
count text now says twelve-file. No other inherited assertion, hash list,
old-root list, policy block, or model-corpus call changed.

## Fixture hashes

| fixture | sha256 |
|---|---|
| `test/plain.talma` | `7038cb61a1dfd27bc53eadba88bd4610d929f28b475cd8ea9141cdecdabe5328` |
| `test/platform.talma` | `008b1979743e88efe5ba7a63ed67a669c2af52a028f32cd91134acc2e438a302` |
| `test/usermod/main.talma` | `4daa174bef8626c24aed28495dd31e99a57c185cab3d951452fee8832ca5534c` |
| `test/usermod/lib/m.talma` | `fcbee352108f4336429463c80a6a7176f80a6eb1268b809d0e190838a30ce2e1` |
| `test/parent/assembler_main.rs` | `9e9eeb942eb8c0c3f510b60b97fd25054ba096b24c3ea605d8b5b5183f4a5419` |
| `test/parent/talma_build.sh` | `b9d67eb7f3224fc30202b62946a26f9ac195c675181186c998988c7acb8ea24c` |

## Fire-on-fault table

| arm | mechanism | required result |
|---|---|---|
| marker | scratch copy of o5 source with `emitTargetMarker` replaced by `cw0`, built from P | marker check fails |
| errno_opencreate | inherited `o4_expect_fail` mutating `openCreateR` `(ioError (osLastError))` -> `(ioError 0)` | `fplat_io` fails under mutation |
| assembler table swap | scratch mutant of o5 `assembler/src/main.rs` swapping the two triples | positive `--target <host-id>` arm fails |
| driver host check break | scratch copy of driver with mismatch condition never true | spy compiler invoked on mismatch |
| driver root order break | scratch copy replacing target-branch platform root with stdlib root | spy compiler argument check fails |
| driver assembler flag drop | scratch copy removing `--target "$TARGET"` from assembler call | spy assembler argument check fails |
| host probe unsupported | scratch mutation disabling both positive marker branches | exits nonzero with `UNSUPPORTED_HOST` |

Skip conditions: on the supported Linux x86_64 host used for the acceptance
run there are zero host-condition skips in O5a-O5d and zero in the assembler
gate; on an aarch64 host the explicit aarch64-on-x86 host-check arm prints a
host-condition skip naming the host, and on an unsupported host the gate
prints explicit host-condition skip lines naming the host for host-dependent
arms and uses no fallback.

## Compile-time scaling record

`python3 talma_o5/measure-scaling.py` was run after the fixed point and
assembler build. The script builds the frozen o5 seed compiler with the
assembler and `cc`, generates single-file sizes 250/500/1000 defns and module
sets K=10/20/40 with 25 defns each, passes `--target linux-glibc-x86_64` in
file mode, and records one warm-up plus N=9 runs per fixture under
`ulimit -v 4000000` and a 60 s timeout. The compiler source is single-file
with no top-level `use`/`export`. Scaling table (min/median/max/variance/
stdev and CLIF bytes/sha256) is filled from the accepted run below.

```
$ python3 talma_o5/measure-scaling.py
host uname=uname_result(system='Linux', node='hakim-linux', release='7.3.8-378.current', version='#1 SMP PREEMPT_DYNAMIC 2026-12-06', machine='x86_64') python=3.14.11
compiler_source=<repo>/talma_o5/src/compiler.talma bytes=629075 lines=12208 single_file=1 top_level_use_export_forms=0 sha256=f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77
seed=<repo>/talma_o5/frozen.clif sha256=2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b assembler=<repo>/assembler/target/release/talma_assembler
target=linux-glibc-x86_64 runs=9 warmup=1 vmem_cap_kb=4000000 timeout_s=60 output=pipe command=talma/talma_o5/frozen.clif-built compiler --target linux-glibc-x86_64 <root>
single M=250 total_defs=250 runs=9 min=0.011700 median=0.012062 max=0.012504 variance=0.000000070631 stdev=0.000266 clif_bytes=55492 sha256=8dff1dfc906f68f3f386974f4a1bd141d5fef17f1ea8e63c54952ed435b8f4c6
single M=500 total_defs=500 runs=9 min=0.032925 median=0.033342 max=0.033833 variance=0.000000104187 stdev=0.000323 clif_bytes=106742 sha256=9be08f16636a343517bca4fcdde887272a871d2a9e2872fdb5b428272af4cbf9
single M=1000 total_defs=1000 runs=9 min=0.108393 median=0.109511 max=0.121565 variance=0.000016773468 stdev=0.004096 clif_bytes=211242 sha256=a0610ad0a2664710db2cdea9ff19efc867f7ad2a642b3589e2cffef67e3ebb56
modules K=10 per=25 total_defs=250 runs=9 min=0.011426 median=0.011848 max=0.012432 variance=0.000000079254 stdev=0.000282 clif_bytes=52065 sha256=1df9c440bddd504639ab5ef050b6070c4ff9f75b504889eda3570ba8f308d8f8
modules K=20 per=25 total_defs=500 runs=9 min=0.032129 median=0.032622 max=0.033708 variance=0.000000230202 stdev=0.000480 clif_bytes=100785 sha256=938c04a26ef043bf94ce706e202163146a80fcdc269a40054b8f52694be21b13
modules K=40 per=25 total_defs=1000 runs=9 min=0.101697 median=0.102907 max=0.104276 variance=0.000000685662 stdev=0.000828 clif_bytes=198278 sha256=751be15f2a081794ee69274d133c01850412942ed8fabffcf992a12450c6bea3
instrument_limits: wall time covers process start, file read, module load, parse, typecheck, and emit; output is CLIF to a pipe; a single host and single session; variance and stdev are reported; no performance claim is made and no timing value is gated
```

Instrument limits: wall time covers process start, file read, module load,
parse, typecheck, and emit; output is CLIF to a pipe; one host and one
session; variance and stdev are reported; no performance claim is made and no
timing value is gated. The compiler source is single-file (12208 lines,
629075 bytes) with no top-level `use`/`export` and no module loader for its
own source.

## Gate evidence and wall time

Local gate wall time: 158 s (`date +%s` before/after
`bash talma_o5/check-step.sh` on `Linux 7.3.8-378.current x86_64`). Final
line: `all checks passed (.clif size: 1111902 bytes)`. Model corpus line:
`(s1-model) talma_strings/model/run.sh: exit 0, six PASS, three rule-drops
caught`. Gate (5) line: `same (EXPECTED for o5 — no-flag emission unchanged
from o4; parent==child fixed point on the same source)`. Gate (8) hard gate
passed. Harness failure checks fail on fault and pass on clean in the runs
below (the first full run caught a driver inherited-sed mismatch and a spy
script escape; both were fixed before the accepted run).

ANSI-stripped O5 gate evidence lines from the accepted run:

```
  (O5a) platform root, aarch64 static contract, compiler CLI/markerstatic-contract-ok
(O5a) platform root 13 files/hashes, aarch64 target-id/72 exports/14 externs/2 bytes/73 defns/52 constants (only osStatSize=128, osStatOffMode=16), wrapper bodies, 52 probe keys/markers, hypothesis docs ok
(O5a) aarch64 clif rejected on x86_64 host: talma_assembler: ;@target: target linux-glibc-aarch64 (aarch64-unknown-linux-gnu) does not match host linux-glibc-x86_64 (x86_64-unknown-linux-gnu)
(O5a fault marker) marker check failed under disabled-emission fault (rc=0, first=';@externfunc exit (i32) -> noreturn')
(O4b fault errno_opencreate) fplat_io failed rc=1 under mutation
(O5a) compiler marker/CLI, no-flag byte identity (plain+platform, file+stdin), placement, malformed/unknown/duplicate/no-root, parent before-failing, aarch64 compile-only symbols/host reject, marker fault, errno_opencreate ok
  (O5b) assembler target selection, parent before-failing, default preservation, fault(O5b fault table) positive --target linux-glibc-x86_64 failed under table swap (rc=1): talma_assembler: --target: target linux-glibc-x86_64 (aarch64-unknown-linux-gnu) does not match host linux-glibc-x86_64 (x86_64-unknown-linux-gnu)
(O5b) parent scratch build+sha, default byte identity, parent before-failing (--target/;@target), positive flag/directive/equal (objects byte-equal, links/runs), failure matrix (unknown/malformed/empty/missing/duplicate/wrong-argc/directive/conflict/non-host), table-swap fault ok
  (O5c) driver --target, host probe, root order, failure matrix, faults(O5c positive) driver --target linux-glibc-x86_64 platform fixture exit 0, quiet, output runs, TMPDIR clean
(O5c shadow/order) user -I cannot shadow std/os or std/plat/*; user modules resolve in -I order; collections/stdlib resolve
(O5c fault host) break host check fired: spy compiler invoked on host mismatch
(O5c fault order) break root order fired: spy compiler arg order differs
(O5c fault asmflag) drop assembler --target fired: spy assembler arg check fails
(O5c) host probe positive/unsupported fault, parent before-failing, real driver positive/default/space/shadow/order, spy compiler root order + assembler flag, compile/assemble/unknown/usage/host-mismatch/minirepo failures, three driver faults ok
  (O5d) fixed point, seed, identity, hashes, docs, CI(O5d) o5/o4 source+seed differ, fixed point (5)/(8), seed 1111902 bytes sha256 2ac2c6d12ebc7c51012838361dfbf6036eb09ba4fd194c27a0c552f74701a31b, source sha256 f6f836b833c8acb2d4b10a84a2f32f22b98d6ac05af01016091aec76af5e8d77, self-reproduction, no top-level use/export, zero marker/prelude, pinned hashes (assembler/driver/snapshots/fixtures/o4/old roots/platform/aarch64), docs/README/BENCHMARKS/PERFORMANCE/CI ok
all checks passed (.clif size: 1111902 bytes)
```

Assembler gate (`bash assembler/check-step.sh`) ran separately and exited 0
with steps (1)-(9) ok in 34 s; host-dependent checks ran on
`linux-glibc-x86_64` with zero skips. CI duration was 9m3s on the
first accepted PR run (GitHub Actions run 50555942525); the docs-only
evidence update reruns CI for the reported head.
