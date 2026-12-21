# talma_o1 freeze-readiness: platform boundary contract and linux-glibc-x86_64 std/os

Built and self-hosting from the `talma_c7` seed, with all inherited c1-c7
gates and the model corpus green. This is the as-built record for
`talma_o1/PROPOSAL.md` and the `talma_o1` row of
`talma_platform/ARC-PROPOSAL.md` §3.7.

- Source: `talma_o1/src/compiler.talma`, 12153 lines, 626062 bytes, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_c7/src/compiler.talma` and its ancestors.
- Parent/frozen seed: `talma_o1/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_c7/frozen.clif` and prior seeds.
- Gate command: `bash talma_o1/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; local wall time 105.96s
  (`WALL=105.96`), within the unchanged 15-minute CI timeout.
- Gate: `talma_o1/check-step.sh`, 9496 lines, 534706 bytes, mode 755, sha256
  `3f2a8488162340c4615ca7f8b35fce6211087129dee29bc1e7d5037d1b2eab9e`,
  `bash -n` clean.
- Records: `talma_o1/PROPOSAL.md` and this file.
- New target root
  `talma_platform/lib/targets/linux-glibc-x86_64/`:
  - `target-id`, 1 line, 19 bytes, sha256
    `b541aef2478497f08650b31719bdddd7e461aa61b0e58839897c022f151305c5`,
    bytes `linux-glibc-x86_64\n`.
  - `std/os.talma`, 150 lines, 9164 bytes, sha256
    `6d5306d8ef9b2100fccfc04bf102a0ec03bb4306dc92547ee2cb10746a4366f3`.
  - `probe/target_abi.c`, 103 lines, 3440 bytes, sha256
    `d4113d235890a8e6c93f43fe6e7a503d458700d639bbe29487226a34f1a798b6`.
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd (Solus) 2.44`;
  `cc (Solus) 15.2.1 20260604`; `rustc 1.99.1`; `python3 3.14.11`;
  `valgrind-3.28.1`; seed-built compiler binary 351832 bytes.

## Baseline verification

```
$ git rev-parse HEAD
e72a51bcb5b1200a551ff350a8509136c3e6efb5
$ git status --short
(empty)
$ wc -l talma_c7/src/compiler.talma
12153 talma_c7/src/compiler.talma
$ stat -c '%s %n' talma_c7/src/compiler.talma talma_c7/frozen.clif
626062 talma_c7/src/compiler.talma
1104842 talma_c7/frozen.clif
$ sha256sum talma_c7/frozen.clif talma_c7/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_c7/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_c7/src/compiler.talma
$ ls talma_platform/lib
ls: cannot access 'talma_platform/lib': No such file or directory
$ ls talma_o1
ls: cannot access 'talma_o1': No such file or directory
```

Old stdlib and collection module sets and hashes matched the baseline lists
in `talma_platform/ARC-PROPOSAL.md` §2.1 and are rechecked in O1a and O1d as
well as in the inherited blocks. `talma_o1/src/compiler.talma` and
`talma_o1/frozen.clif` were copied from `talma_c7`; both `cmp -s` comparisons
exited 0.

A temporary C header probe compiled with host `cc` printed the baseline
values: widths/alignments 64/8/8/8/8/4/4/8/8/8/8/8/8/4/4/8/8, little
endian, limits 4096/255/4096/4096, errno 4/2/9/13/5, open flags 0/1/2/64/512/
1024, mode 420, `S_IF*` 61440/16384/32768/40960, `DT_*` 0/4/8/10, `struct
stat` 144 with offsets 0/8/24/48/56/64, and `struct dirent` 280 with offsets
18/19. The target `probe/target_abi.c` printed the same 52 keys in O1b.

## Module contract, compile/run, and emitted layout

`talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma` has one export
form equal to the settled 72-name list, zero `use` forms, 14 exact libc
externs, zero `data` forms, zero `Option`/`Result`/`Error` type mentions,
zero `loadPtr`/`storePtr` forms, two private scratch bytes
(`osPathScratch` 4096, `osStatScratch` 144), and the exact 73-function set:
the 72 exports plus private helper `osCopyGo`. Its 52 descriptor constants
match the literal x86_64 table in `PROPOSAL.md` §3.2, and its 20 wrapper
signatures match §3.3. `ptr` appears only in extern forms and `defn`
signature lines.

Measured with the seed-built compiler (`$SCRATCH/B` from
`talma_c7/frozen.clif`) and the target root:

| check | command condition | observed |
|---|---|---|
| standalone `std/os` compile | `B -I talma_platform/lib/targets/linux-glibc-x86_64 talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma` | exit 0, 19968-byte `.clif`, 81 functions (73 module defns plus 8 base prelude), export symbols `%D$$os$$<name>` and helper `%D$$os$$osCopyGo` |
| standalone base prelude | emitted `.clif` | exactly `talmaDecRc`, `talmaDropClosure`, `talmaFree`, `talmaIncRc`, `talmaPoison`, `talmaRcDebug`, `talmaRcGuard`, `talmaRcMax`; no format/string/view/UTF-8 prelude |
| `use_os.talma` | `B -I <target-root>`, run | compile exit 0, run exit 0; under old roots and an empty root: exit 1 `module not found` naming `std/os` |
| `os_abi_probe.talma` | `B -I <target-root>`, run | compile exit 0, 119520-byte `.clif`, run exit 0, 53 output lines (`target=...` plus 52 `key=value`); imported symbols `%D$$std_2fos$$<name>` for all 52 constants and `osWrite`; prelude set is the base eight plus the UTF-8/format/view names listed below |
| `os_boundary.talma` | `B -I <target-root>`, run in scratch cwd with `env -u O1UNSET O1VAL=v` | compile exit 0, run exit 0; imported `%D$$std_2fos$$...` symbols for all 20 wrappers; no data cells |
| descriptor constants vs headers | O1b compare of C probe output and Talma probe output | `ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64` |

Measured probe prelude set (sorted): `talmaBytesValid`, `talmaDecRc`,
`talmaDropClosure`, `talmaDropString`, `talmaFormatInt`, `talmaFormatScalar`,
`talmaFree`, `talmaIncRc`, `talmaPoison`, `talmaRcDebug`, `talmaRcGuard`,
`talmaRcMax`, `talmaStrByte`, `talmaStrCopy`, `talmaStrCopyValid`,
`talmaStrPoisonTail`, `talmaStrValid`, `talmaUtf8DecodeAt`, `talmaUtf8Encode`,
`talmaUtf8ScalarLen`, `talmaViewDecodeAt`, `talmaViewValid`. The probe uses
the existing `formatInt` builtin and `osWrite`; no compiler prelude or builtin
was added.

**Handle and width bridge.** `osOpendir` returns the `opendir` pointer as
`i64` through the same inherited branch shape as old `std/dir.dirOpen`;
`osReaddir` passes the `i64` handle to the `ptr` `readdir` extern;
`osClosedir` passes the `i64` handle and widens the `i32` result to `i64`.
`osOpen`/`osClose` narrow to `i32` and widen back; `osStatReadMode` loads
`i32` and masks with `4294967295`; `osDirentType` loads one byte and masks
`255`. The emitted standalone `.clif` shows `ireduce.i32`/`sextend.i64` on
open/close/closedir and direct `i64` pass-through on the directory handle,
matching old module shapes.

**Derived complexity and allocation.** Recorded in `PROPOSAL.md` §4.
Measured `os_boundary` heap interposer line `MFL 3 3 0` and fd/dir line
`FDIR OPEN=2 CLOSE=2 OLIVE=0 DIR=1 DCLOSE=1 DLIVE=0`. The fixture declares no
Talma data type and retains no raw pointer beyond its freed scratch buffers;
all opened fds and dir handles are closed.

## Gate evidence

`bash talma_o1/check-step.sh` ran from the repository root in 105.96s and
exited 0 with final line `all checks passed (.clif size: 1104842 bytes)`.
Inherited gates 1-24, R1/R2/T22/T23, P1a/P1b, s1-s4 G/V/U/W, the
`(s1-model)` model corpus, m1-m8, C1-C6, and C7 all passed unchanged. The O1
block printed (ANSI color escapes omitted):

```
  (O1a) o1 platform: new root, contracts, standalone, fixtures, before-failing(O1a before-failing old) tier11: <repo>/talma_o1/test/use_os.talma:1:1: module not found: module search: std/os searched: <repo>/talma_o1/test/ <repo>/talma_collections/lib <repo>/talma_stdlib/lib
(O1a before-failing empty) tier11: <repo>/talma_o1/test/use_os.talma:1:1: module not found: module search: std/os searched: <repo>/talma_o1/test/ /tmp/talma-t16i-step-EYvPRJ/o1_emptyI
(O1a) new-root set, target-id, old-root hashes/lists, std/os contract 72 exports/14 externs/2 bytes/52 constants/20 wrapper signatures/73 defns, base-prelude standalone, fixture runs and imported symbols, before-failing ok
ok
  (O1b) ABI probe: header vs std/os compare, mismatch/host/target/module arms(O1b) ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64
(O1b abi_talma_const) ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osStatOffMode actual=24 expected=25
(O1b abi_c_override) ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osPathMax actual=4095 expected=4096
(O1b abi_host_mismatch) ABI MISMATCH target=linux-glibc-aarch64 host=linux-glibc-x86_64 field=host actual=linux-glibc-x86_64 expected=linux-glibc-aarch64
(O1b malformed target-id) TARGET-ID INVALID rejected=Linux/glibc/x86_64
(O1b malformed target-id) TARGET-ID INVALID rejected=linux-glibc
(O1b missing module root) tier11: <repo>/talma_o1/test/use_os.talma:1:1: module not found: module search: std/os searched: <repo>/talma_o1/test/ /tmp/talma-t16i-step-EYvPRJ/o1_missing_root
(O1b missing target root) tier11: <repo>/talma_o1/test/use_os.talma:1:1: module not found: module search: std/os searched: <repo>/talma_o1/test/ <repo>/talma_platform/lib
(O1b) o5 note: compiler/assembler/driver CLI --target failure arms (unknown id, host != target, flag/directive mismatch before codegen/link) are o5 deliverables and out of o1 scope per ARC-PROPOSAL 3.3/3.7
ok
  (O1c) boundary wrappers: normal, interposers, Valgrind, fire-on-fault arms(O1c) os_boundary normal run exit 0 under scratch cwd and env -u O1UNSET O1VAL=v
o1_boundary MFL: MFL 3 3 0
valgrind valgrind-3.28.1 clean on os_boundary (==25254== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0))
o1_boundary FDIR: FDIR OPEN=2 CLOSE=2 OLIVE=0 DIR=1 DCLOSE=1 DLIVE=0
(O1c) instrument limits: heap interposer counts malloc/free calls and cannot attribute leaks to fields; Valgrind cannot see RC imbalance that nets to zero; fd/dir interposer sees libc open/close/opendir/closedir calls only; the o1 fixture closes handles and is single-threaded; the ABI probe reads compile-time headers and constants, not libc/kernel runtime behavior; o1 has no Talma RC cells beyond osMalloc/osFree; Stat data cell, portable logic, fd/dir error mapping, and fallible wrappers belong to o2-o4
(O1c fault copy_negative) os_boundary failed rc=32 under mutation
(O1c fault copy_cap) os_boundary failed rc=27 under mutation
(O1c fault copy_scratch) os_boundary failed rc=21 under mutation
(O1c fault errno_clear) os_boundary failed rc=57 under mutation
(O1c fault errno_read) os_boundary failed rc=55 under mutation
(O1c fault stat_size_offset) os_boundary failed rc=72 under mutation
(O1c fault stat_mode_mask) os_boundary failed rc=73 under mutation
(O1c fault dirent_type) os_boundary failed rc=96 under mutation
(O1c fault free_skip) os_boundary rc=0 LIVE=2
(O1c fault close_skip) os_boundary rc=0 OLIVE=2
(O1c fault closedir_skip) os_boundary rc=0 DLIVE=1
ok
  (O1d) identity, fixed point, seed, new-root hashes, policies(O1d) o1/c7 identity, fixed point (5)/(8), seed size/hash, zero prelude, no top-level use/export, self-reproduction, old-root hashes/lists, new-root files/hashes ok
ok
all checks passed (.clif size: 1104842 bytes)
WALL=105.96
```

**Before-failing diagnostics.** Under the old roots and an empty root,
`use_os.talma` failed with `module not found` naming `std/os`; under a scratch
target root without `std/os.talma` and with `-I talma_platform/lib` alone it
failed the same way. The gate's verbatim lines are in the O1 output above.

**ABI fail-closed arms.** The positive compare printed
`ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64`. The
`abi_talma_const` arm mutated scratch `std/os.talma` `osStatOffMode` from 24
to 25 and printed
`ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osStatOffMode actual=24 expected=25`.
The `abi_c_override` arm compiled a scratch C probe with `osPathMax` printed
as 4095 and printed
`ABI MISMATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64 field=osPathMax actual=4095 expected=4096`.
The `abi_host_mismatch` arm used a scratch `target-id` of
`linux-glibc-aarch64` against the x86_64 host and printed
`ABI MISMATCH target=linux-glibc-aarch64 host=linux-glibc-x86_64 field=host actual=linux-glibc-x86_64 expected=linux-glibc-aarch64`.
Malformed target ids `Linux/glibc/x86_64` and `linux-glibc` were rejected as
`TARGET-ID INVALID rejected=<id>`. All arms exited nonzero and no dependent
fixture ran after a failed arm.

**Interposers and Valgrind.** The heap interposer counted libc `malloc`/`free`
calls and printed `MFL 3 3 0` on the positive `os_boundary` run. Valgrind
3.28.1 with `--leak-check=full --error-exitcode=99` printed
`ERROR SUMMARY: 0 errors from 0 contexts`, no `Invalid read`/`Invalid write`,
and no definite leak on `os_boundary`; when absent the gate prints an explicit
skip. The fd/dir interposer printed
`FDIR OPEN=2 CLOSE=2 OLIVE=0 DIR=1 DCLOSE=1 DLIVE=0` on the positive run.

**Fire-on-fault arms.** Each arm copied the target root to scratch, applied a
match-nonempty `sed` mutation checked with `cmp -s` against the original, and
compiled `os_boundary` against the scratch root. All arms fired:

| fault | target | mutation | measured result |
|---|---|---|---|
| `copy_negative` | `os_boundary` | in `osCopyScratch`: `(if (icmpLt len 0) 0` to `(if (icmpLt len 0) (addrOf osPathScratch)` (safe branch-result mutation; no out-of-bounds store) | failed rc=32 under mutation |
| `copy_cap` | `os_boundary` | `(icmpGe len (osPathMax))` to `(icmpGe len (isub (osPathMax) 1))` (rejects 4095) | failed rc=27 under mutation |
| `copy_scratch` | `os_boundary` | `(storeI8 0 (iadd (addrOf osPathScratch) len))` to `(storeI8 65 ...)` | failed rc=21 under mutation |
| `errno_clear` | `os_boundary` | `(storeI32 0 (__errno_location))` to `(storeI32 1 ...)` | failed rc=57 under mutation |
| `errno_read` | `os_boundary` | in `osLastError`: `(loadI32 (__errno_location))` to `0` | failed rc=55 under mutation |
| `stat_size_offset` | `os_boundary` | in `osStatReadSize`: `(osStatOffSize)` to `(osStatOffBlocks)` | failed rc=72 under mutation |
| `stat_mode_mask` | `os_boundary` | in `osStatReadMode`: `4294967295` to `0` | failed rc=73 under mutation |
| `dirent_type` | `os_boundary` | in `osDirentType`: `(osDirentOffType)` to `(osDirentOffName)` | failed rc=96 under mutation |
| `free_skip` | `os_boundary` heap interposer | in `osFree`: `(free p)` to `p` | rc=0 LIVE=2 |
| `close_skip` | `os_boundary` fd interposer | in `osClose`: `(let r (close fd) r)` to `0` | rc=0 OLIVE=2 |
| `closedir_skip` | `os_boundary` fd interposer | in `osClosedir`: `(let r (closedir d) r)` to `0` | rc=0 DLIVE=1 |

**Inherited gate preservation.** `diff -u talma_c7/check-step.sh
talma_o1/check-step.sh` has three hunks: the `SRC`/`PARENT_FROZEN` hunk, the
header echo and steps (1)-(8)/(5) label hunk, and the appended O1a-O1d block
before the final size line. The 13 collection-list strings and two old-list
strings are unchanged; no inherited assertion, fixture, cap, timeout,
threshold, model-corpus call, or older-tier path reference changed. Old
stdlib and collection hashes and module sets matched in O1a and O1d. The
new-root file set is exactly `target-id`, `std/os.talma`, and
`probe/target_abi.c` under `talma_platform/lib/targets/linux-glibc-x86_64/`;
`talma_platform/lib/targets/` contains only `linux-glibc-x86_64`.

**Identity checks.** `cmp -s` verifies `talma_o1/src/compiler.talma` equals
`talma_c7/src/compiler.talma` and `talma_o1/frozen.clif` equals
`talma_c7/frozen.clif`; fixed-point gate (5) `clif_A == clif_B` and gate (8)
`clif_B == clif_C` match; `talma_o1/frozen.clif` equals converged `clif_B`,
size 1104842, sha256 `390b27a0...`; o1 source sha256 `f0b7c6ac...`; own
`.clif` has zero prelude functions; compiler source has no top-level
`use`/`export`; seed self-reproduction (`B` emitting `$SRC`) equals
`talma_o1/frozen.clif`; old stdlib and collection hashes match; new-root
hashes match the values in the header.

## What the o1 gate can and cannot see

The gate sees the 52 descriptor constants against the host C headers, the
`std/os` boundary wrapper behavior on the baseline host, libc
open/close/opendir/closedir balance, libc malloc/free balance, Valgrind
memory errors and leaks on `os_boundary`, module absence and root selection,
and the `std/os` contract shape. It cannot see portable module behavior (none
exist at o1), the second-target (`aarch64`) layout or runner behavior (o5/o6),
compiler/assembler/driver target selection or CLI `--target` failure arms
(o5), libc or kernel behavior beyond the exercised calls, or
dependency/protocol correctness of higher modules. The heap interposer
counts `malloc`/`free` calls and cannot attribute a leak to a field; Valgrind
cannot see RC imbalance that nets to zero; the fd/dir interposer sees libc
`open`/`close`/`opendir`/`closedir` calls only; the fixture is single-threaded
and closes its handles; the ABI probe reads compile-time headers and constants
plus `sysconf(_SC_PAGESIZE)`, not runtime libc or kernel behavior; o1 has no
Talma RC cells beyond `osMalloc`/`osFree`; the `Stat` data cell, portable
logic, fd/dir error mapping, and fallible wrappers belong to o2-o4.

## Fixture records

All fixtures are committed text; no binaries are committed.

| fixture | lines | bytes | sha256 |
|---|--:|--:|---|
| `test/use_os.talma` | 4 | 104 | `47ff1649c5f27da9e2ca688ea13d3176e4693b2c65cd89ff45a3d1755bd93d52` |
| `test/os_abi_probe.talma` | 201 | 14372 | `9efbbd79e64ff923df95bcae3d6c178c3cfa5867b58b3dbaeb71606474e9fc3e` |
| `test/os_boundary.talma` | 184 | 9915 | `0c9957c0b8d6defd9fb8ea657601899873a9c8cb4c2238716a817aef51791fc3` |

## Measurement evidence: commands and outputs

Representative direct checks with the seed-built compiler `M8`:

```
$ M8 -I talma_platform/lib/targets/linux-glibc-x86_64 \
    talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma \
    > /tmp/o1work/os_alone.clif
$ wc -c /tmp/o1work/os_alone.clif
19968 /tmp/o1work/os_alone.clif
$ M8 -I talma_platform/lib/targets/linux-glibc-x86_64 \
    talma_o1/test/os_abi_probe.talma > /tmp/o1work/probe.clif
$ wc -c /tmp/o1work/probe.clif
119520 /tmp/o1work/probe.clif
$ M8 -I talma_platform/lib/targets/linux-glibc-x86_64 \
    talma_o1/test/os_boundary.talma > /tmp/o1work/bnd.clif
$ assembler/target/release/talma_assembler /tmp/o1work/bnd.clif /tmp/o1work/bnd.o
$ cc -o /tmp/o1work/bnd /tmp/o1work/bnd.o
$ ( cd /tmp/o1work/work && env -u O1UNSET O1VAL=v /tmp/o1work/bnd ); echo $?
0
$ ( cd /tmp/o1work/work && env -u O1UNSET O1VAL=v \
    LD_PRELOAD=/tmp/o1work/mc.so /tmp/o1work/bnd ) 2>&1
MFL 3 3 0
$ ( cd /tmp/o1work/work && env -u O1UNSET O1VAL=v \
    LD_PRELOAD=/tmp/o1work/fd.so /tmp/o1work/bnd ) 2>&1
FDIR OPEN=2 CLOSE=2 OLIVE=0 DIR=1 DCLOSE=1 DLIVE=0
$ valgrind --leak-check=full --error-exitcode=99 /tmp/o1work/bnd
==...== ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)
```

The gate's O1 output records the exact positive and negative arms, the
compare diagnostics, the before-failing module lines, the interposer/Valgrind
lines, and every fault-arm result.

## Measurement statement

`talma_o1` makes no performance claim. The compiler source, seed, old stdlib
source, collection modules, and existing cell shapes are unchanged, so the
existing five workloads and the strings benchmarks are not affected and were
not rerun. No `talma_o1/RESULTS.md` is added. `BENCHMARKS.md` changes only
the current-gate sentence and adds the o1 no-performance-claim note; all
benchmark numbers and historical records are unchanged.

## Deviations and limitations

- The charter says "54 constants" but its enumerated descriptor-constant
  bullets list 52 keys; the other two names in the 54-name errno-inclusive
  descriptor group are `osLastError` and `osErrnoClear`, which are functions.
  The probes compare all 52 constant keys; the two accessors are exercised by
  `os_boundary`.
- `osPageSize` is read at probe run time via `sysconf(_SC_PAGESIZE)`; the
  other 51 constant keys come from compile-time header expressions.
- `copy_negative` mutates the negative-length branch result to a nonzero
  pointer rather than weakening the guard so `len = -1` reaches the body,
  which would store before the static scratch. `copy_cap` rejects `len = 4095`
  rather than accepting `len = 4096`, which would store past the static
  scratch. Both are safe match-nonempty mutations.
- `free_skip` is an added heap-interposer fault arm beyond the named list.
- Compiler/assembler/driver CLI `--target` failure arms are o5 deliverables
  and out of o1 scope per `talma_platform/ARC-PROPOSAL.md` §3.3 and §3.7.
- No compiler source, seed, assembler, `talma_build.sh`, old stdlib,
  collection module, prior tier, portable platform module, second target root,
  CI matrix, closure record, `RESULTS.md`, benchmark fixture, or Fungal file
  changed.

## Findings disposition

- **`vtFindByTag`, c1 field accessors, c1/c2 heap-data drop placement, c3 T18
  reuse, F3 data-without-malloc/`ptr` drop, `bufPushDec`/F1/F2,
  `stringCopy`, M9a/M9b, G10, prelude-scan conservatism, String-literal
  Valgrind temporaries, noncharacter/normalization** (carried, open):
  `std/os` and the fixtures add no tagged/data type, use ASCII literals and
  byte buffers, declare no `String` copy API, and change no compiler/runtime
  behavior; owners are as in `PROPOSAL.md` §8.
- **`Stat` allocation cost, single-threaded static scratch, closed-handle UB,
  `envGet` pointer lifetime, `writeAll` zero-progress limit** (carried):
  o1 adds no `Stat` cell, owns two shared static scratches, does not
  double-close, returns the libc `getenv` pointer unchanged, and leaves
  `writeAll` to o2; owners as in `PROPOSAL.md` §8.
- **c7 `free` extern return type and `exit` non-tail if with `i32` first
  parameter** (carried): `std/os` uses `(extern "free" ((p ptr)) ptr)`;
  fixtures avoid the non-tail `i32`-first-parameter `exit` shape; no compiler
  change.
- **G5 Valgrind host condition** (carried): valgrind-3.28.1 was present and
  clean on `os_boundary`; the gate prints an explicit skip when absent.
- **stdlib ARC §10 platform scope and `__errno_location` portability**
  (resolved for o1): `std/os` owns the glibc errno binding and target facts;
  second target and driver selection are o5.
- **`-I` second-root contract** (settled): old roots and default driver roots
  are unchanged; the new target root is explicit; driver `--target` is o5.
- **Inherited m6/m7 host/target naming, compiler CLI target selection,
  host toolchain gap, old OS module duplication** (baseline findings): new
  probe names target/host/field/actual/expected; CLI/assembler/driver target
  selection is o5; no cross/emulated claim; new boundary consolidates target
  facts in the new root.
- **New o1 findings/deviations**: the 54-versus-52 constant count, the
  `sysconf(_SC_PAGESIZE)` page-size source, the safe `copy_negative`/
  `copy_cap` mutations, and the added `free_skip` arm are recorded above and
  in `PROPOSAL.md` §8-§9.
- **No STOP condition fired**: C header values agreed with all enumerated
  constants; c7 compiled `std/os` without compiler changes; no driver or
  second expected table was needed; inherited assertions and old hashes held;
  interposers and Valgrind were clean; every fault arm fired; local wall time
  was 105.96s.
