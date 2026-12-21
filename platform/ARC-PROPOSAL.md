# Talma OS/platform abstraction arc proposal

**Status:** staged 2026-12-20. This is an arc proposal for the cross-cutting
"OS/platform abstraction" arc in `docs/TOOL_LANGUAGE_PLAN.md` (`:98-110`,
`:274-275`). It is not a tier implementation and is not cleared; no compiler,
seed, assembler, toolchain, `talma_build.sh`, stdlib, collection, fixture,
gate, tier directory, or CI change belongs to this increment.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it. Every
load-bearing claim carries a falsifier. Source line numbers cite the baseline
`073b13303777210d8360ce7c55446c45982abc15` unless a prior tier record is
named. The baseline tree has no `talma_platform` directory and no `talma_o*`
tier directory.

---

## 1. Claim, scope, and what this increment is

**Claim.** The OS/platform abstraction arc settles one OS boundary module,
`std/os`, per target; portable OS-facing modules above it under
`talma_platform/lib/std/plat/`; target identifiers and descriptors; target
selection in compiler, assembler, and build driver; two platform
implementations (`linux-glibc-x86_64` and `linux-glibc-aarch64`); a platform
CI matrix with fail-closed ABI probes; and a six-tier ladder `talma_o1`
through `talma_o6` with `talma_c7/frozen.clif` as the parent seed of `talma_o1`.
The old eight-file `talma_stdlib/lib/std/` root and the ten-file
`talma_collections/lib/std/` root stay byte-identical, and all inherited
c1-c7 gates and the model corpus stay unchanged and green.

**In scope for the arc.**

- One boundary module per target, `std/os`, that owns all target facts and
  libc bindings: OS/libc/architecture identifier, widths and alignments,
  endianness, limits, errno values and errno accessor, open/mode constants,
  mode/dirent type constants, `struct stat` and `struct dirent` sizes and
  offsets, and target-sized scratch storage.
- Portable OS-facing modules above the boundary: `std/plat/io`,
  `std/plat/env`, `std/plat/stat`, `std/plat/dir`, and `std/plat/fallible`.
- Reuse of the existing portable pure modules and collections unchanged:
  `std/args`, `std/bytes`, `std/path`, `std/option`, `std/result`,
  `std/error`, `std/buffer`, `std/array`, `std/compare`, `std/sort`,
  `std/map`, `std/set`.
- Target model and selection: target identifiers, descriptor ownership,
  compiler `--target` marker, assembler target selection, driver `--target`
  with fail-closed host-equals-target check, native-only first
  implementations.
- Two platform implementations, fail-closed ABI probes, platform CI matrix,
  tier ladder `talma_o1` through `talma_o5` (implementation) plus `talma_o6`
  (CI matrix and closure), measurement obligations, findings disposition, and
  closure record `talma_platform/ARC-CLOSURE.md`.

**Explicitly excluded from this arc.**

- Phase 1 item 4 (surface decision), item 5 (floats, numeric parsing,
  JSON, regex, glob), and item 6 (T24, memchr/SIMD, threads) as features.
  This arc carries the existing item 6 single-threaded scratch constraint.
- Phase 2 tool implementations, workloads, peers, and comparison thresholds.
- Windows, macOS, musl, 32-bit, or big-endian targets. Any entry needs a
  named tool requirement and a new bounded tier or arc decision.
- Cross-compilation or emulated target execution in the first
  implementations. No qemu/emulation fallback is proposed.
- Any change to existing compiler, seed, assembler, driver, stdlib,
  collection module, tier directory, fixture, gate, CI file,
  `docs/TOOL_LANGUAGE_PLAN.md`, `docs/PERFORMANCE_DISCIPLINE.md`,
  `docs/AUDITOR_HANDOVER.md`, `BENCHMARKS.md`, `RESULTS.md`, or `STATE.md`
  in this increment.

**This increment adds only** `talma_platform/ARC-PROPOSAL.md` and a minimal
`README.md` status/layout update. It commits no probe binaries and leaves
the tree clean.

**Load-bearing constraints measured at baseline.** The old module root
`talma_stdlib/lib/std/` is pinned to eight exact filenames and eight hashes
(`talma_c7/check-step.sh:5859-5861`, `:5963-5964`, hash lists at `:5971`,
`:6294`, `:6558`, `:6695`, `:6899`, `:6947`, `:7069`, `:7323`, `:7436`,
`:7706`, `:7821`, `:8187`, `:8380`, `:8698`). The collection root
`talma_collections/lib/std/` is pinned to ten exact filenames in 13 exact list
strings (`talma_c7/check-step.sh:5957`, `:6279`, `:6579`, `:6679`, `:6968`,
`:7052`, `:7344`, `:7416`, `:7727`, `:7800`, `:8208`, `:8358`, `:8719`) and
its hashes (`:7063`, `:7315`, `:7427`, `:7697`, `:7811`, `:8177`, `:8369`,
`:8687` and later lists). Adding any file to either root, or editing any old
module, breaks inherited gates. The new root `talma_platform/lib/` avoids
both pinned roots.

---

## 2. Baseline, measurements, and platform-coupled surface

### 2.1 Baseline identity, seed, modules, and CI file

Measured in the repository root at the start of this increment:

```
$ git rev-parse HEAD
073b13303777210d8360ce7c55446c45982abc15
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
$ ls talma_stdlib/lib/std
args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma
$ ls talma_collections/lib/std
array.talma buffer.talma compare.talma error.talma fallible.talma map.talma option.talma result.talma set.talma sort.talma
$ sha256sum .github/workflows/ci.yml
374d456a76b9d8b42602c43633f7034a9c107b46071dd205b85d9fcb2d61cffe  .github/workflows/ci.yml
$ ls talma_platform talma_o1
ls: cannot access 'talma_platform': No such file or directory
ls: cannot access 'talma_o1': No such file or directory
```

Old stdlib hashes measured unchanged:

```
fb625fb9ae1aaca289c56dbd06d5fd10179be6018311022373b96e8714dd31f8  talma_stdlib/lib/std/args.talma
23240caab31a6a20589cc394d92bec079d0367bf10d7ea50f2711b87705b6b8d  talma_stdlib/lib/std/bytes.talma
0a4ff38004514918e600b06957dc876fff63590a8a9079c6b9ea1b23b4627553  talma_stdlib/lib/std/dir.talma
3712355acf7ed89c6074e4ffde0e645906cc0fe53370909d3d2ceb8c29cac21b  talma_stdlib/lib/std/env.talma
fff1138aa8f2f89b5f733b718d7506b2e0f4fade4b715053ac57422bab1fa499  talma_stdlib/lib/std/io.talma
8a242a37bcf2faf3d5259e951721683a6459054b49b20719744ae29ea680f667  talma_stdlib/lib/std/path.talma
8d5f4d14c0e6462c01ea114a5fb083ff76a68d58d1f78d625b66831b75446392  talma_stdlib/lib/std/stat.talma
1f231c90128dfb33d2fcaec62ae13a10d1fe66ed03ac1464ddef2d02ff6ee0e7  talma_stdlib/lib/std/sys.talma
```

Collection hashes measured unchanged:

```
9c1d140dad678e8a54bceea35b7d5a82749881701fc116e33d740fbf64262d9c  talma_collections/lib/std/array.talma
6957ae3f20e5085bac384f28183badda97106c762c5d334e9728d5d0b89116d4  talma_collections/lib/std/buffer.talma
98647fbc567227c32765a9ad4dfb9d0dd35e02f73a4dbfe18d498656b8b4e0a3  talma_collections/lib/std/compare.talma
195f8cae3ffe90609748fdc95c4f437a95874a1f547f7296331ff7f9509ccf38  talma_collections/lib/std/error.talma
52addbe1535c16b675af82abd2637a4ef10c3898434cf4ed054f6b50d1f2a02b  talma_collections/lib/std/fallible.talma
e811ea2ce7b27b2443c7a275fc1e4cdaa63e082ec871d24f0b4c5fe88455ffa9  talma_collections/lib/std/map.talma
69e38f583c1678e04503b6a14b9f25f7f077ce104bbb109ce073a135d9203bf7  talma_collections/lib/std/option.talma
35dd3b440c65577cb11c9decec1e8646ee459cf53d032fe83b961e763d9c43eb  talma_collections/lib/std/result.talma
d55677f5fe15a4889b7d7de1ee66209fcc1a5ea31cb35bd506465bdc8f34d38e  talma_collections/lib/std/set.talma
f6f0f826ddba63d222dbcf57cf78eff7e2f83b25630eb96700eefaa4a88dee60  talma_collections/lib/std/sort.talma
```

The current CI file has one `check` job and no matrix (measured content,
`.github/workflows/ci.yml:1-20`):

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  check:
    name: check
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@master
        with:
          toolchain: 1.99.1
      - run: cargo build --release --locked --manifest-path assembler/Cargo.toml
      - run: bash assembler/check-step.sh
      - run: bash talma_c7/check-step.sh
```

The current gate `bash talma_c7/check-step.sh` was not rerun in this
proposal increment because no gate, fixture, seed, or code changed. The
prior freeze record reports exit 0 with final line `all checks passed (.clif
size: 1104842 bytes)` and local wall time 1m44.46s
(`talma_c7/FREEZE_READINESS.md:15-17`); the charter baseline records CI
`check` at about 3m55s on `ubuntu-latest`, which this increment did not
independently measure.

### 2.2 Host, toolchain, and candidate second-platform tooling

Measured on the baseline host in a trap-cleaned temporary directory outside
the tree (the probe source was compiled with `cc` and removed):

```
$ uname -srm
Linux 7.3.8-378.current x86_64
$ uname -m
x86_64
$ getconf LONG_BIT
64
$ getconf PATH_MAX .
4096
$ getconf NAME_MAX .
255
$ getconf PAGESIZE
4096
$ ldd --version | head -1
ldd (Solus) 2.44
$ cc --version | head -1
cc (Solus) 15.2.1 20260604
$ rustc --version
rustc 1.99.1 (58cf8f9c3 2026-10-13)
$ python3 --version
Python 3.14.11
$ valgrind --version
valgrind-3.28.1
$ id -u
1000
$ umask
0022
$ readlink -f /bin/sh
/usr/bin/bash
$ command -v for qemu-aarch64 qemu-aarch64-static aarch64-linux-gnu-gcc musl-gcc docker clang podman
qemu-aarch64: absent
qemu-aarch64-static: absent
aarch64-linux-gnu-gcc: absent
musl-gcc: absent
docker: /usr/bin/docker
clang: /usr/bin/clang
podman: absent
```

Host `getconf` probe commands used the current directory for `PATH_MAX` and
`NAME_MAX`; `PAGESIZE` used the `getconf PAGESIZE` form.

**What this host can and cannot verify.** The baseline host can compile,
assemble, link, and run native `linux-glibc-x86_64` artifacts through `cc`,
Rust 1.99.1, and the existing assembler. It has no `aarch64` compiler,
emulator, or musl compiler, so it cannot execute a second-platform binary or
measure second-platform syscall behavior. `docker` and `clang` are present,
but no container image or clang cross-target execution was run or verified
in this increment; Docker presence alone is not evidence that an arm64
container or qemu-user execution path exists. Any aarch64 layout, libc
value, or runner claim below is therefore labeled a hypothesis with its
settling tier and probe.

### 2.3 Baseline ABI probe measurements

A temporary C probe (`cc -o probe probe.c && ./probe`) compiled and ran with
the baseline `cc` and glibc headers. Observed output:

```
stat sizeof=144 st_dev=0 st_ino=8 st_mode=24 st_size=48 st_blksize=56 st_blocks=64
dirent sizeof=280 d_type=18 d_name=19
limits NAME_MAX=255 PATH_MAX=4096 PIPE_BUF=4096 PAGE_SIZE=4096
S_IFMT=61440 S_IFDIR=16384 S_IFREG=32768 S_IFLNK=40960
DT_UNKNOWN=0 DT_DIR=4 DT_REG=8 DT_LNK=10
O_RDONLY=0 O_WRONLY=1 O_RDWR=2 O_CREAT=64 O_TRUNC=512 O_APPEND=1024
errno EINTR=4 ENOENT=2 EBADF=9 EACCES=13 EIO=5
width long=8 int=4 ptr=8 size_t=8 ssize_t=8 off_t=8 ino_t=8 dev_t=8 mode_t=4 time_t=8
align long=8 int=4 ptr=8 off_t=8 ino_t=8 dev_t=8 mode_t=4 time_t=8
endian=little
__x86_64__=1
__WORDSIZE=64
__GLIBC__=2 __GLIBC_MINOR__=44
__linux__=1
```

The probe used `sizeof`, `offsetof`, `_Alignof`, the `<sys/stat.h>`,
`<dirent.h>`, `<fcntl.h>`, `<errno.h>`, `<limits.h>`, `<unistd.h>`,
`<time.h>`, and `<sys/types.h>` headers, and a one-byte endianness test.
The measured values agree with the recorded m6/m7/stdlib facts:

| recorded fact | record pointer | baseline probe value | agreement |
|---|---|---|---|
| `sizeof(struct stat)=144`, `st_mode=24`, `st_size=48`, `st_blocks=64` | `talma_m6/PROPOSAL.md:106-116`; `talma_c7/check-step.sh:4432-4473` | `144`, `24`, `48`, `64` | measured match |
| `sizeof(struct dirent)=280`, `d_type=18`, `d_name=19`, `NAME_MAX=255` | `talma_m7/PROPOSAL.md:107-118`; `talma_c7/check-step.sh:4795-4837` | `280`, `18`, `19`, `255` | measured match |
| `S_IFMT=61440`, `S_IFDIR=16384`, `S_IFREG=32768`, `S_IFLNK=40960` | `talma_m6/PROPOSAL.md:106-116`; `talma_c7/check-step.sh:4447-4450` | same | measured match |
| `DT_UNKNOWN=0`, `DT_DIR=4`, `DT_REG=8`, `DT_LNK=10` | `talma_m7/PROPOSAL.md:107-112`; `talma_c7/check-step.sh:4811-4814` | same | measured match |
| `O_RDONLY=0`, `O_WRONLY=1`, `O_CREAT=64`, `O_TRUNC=512`, `O_APPEND=1024`, `mode0644=420` | `talma_stdlib/lib/std/sys.talma:12-17`; `talma_c7/check-step.sh:4048-4099` | same (`mode0644` from `sys.talma`) | measured match |
| `EINTR=4`, `ENOENT=2`, `EBADF=9`, `EACCES=13` | `talma_stdlib/lib/std/sys.talma:8-11`; `talma_c7/check-step.sh:4048-4099` | same | measured match |

No STOP condition fired from a baseline probe disagreement. The new fields
measured here beyond the prior records are `PIPE_BUF=4096`, `PAGE_SIZE=4096`,
`st_dev=0`, `st_ino=8`, `st_blksize=56`, `O_RDWR=2`, `EIO=5`, the type
widths, alignments, endianness, and preprocessor markers.

### 2.4 Platform-coupled surface inventory

**Old stdlib modules (`talma_stdlib/lib/std/`).** Line citations are baseline
file lines.

| module | platform-coupled surface | file:line |
|---|---|---|
| `std/args` | no externs, no data, no bytes; `argc`/argv pointer arithmetic, 8-byte pointer slot load (`imul index 8`) | `args.talma:1-34`, slot load `:28` |
| `std/bytes` | no externs, no data, no bytes; `String` access via compiler builtins | `bytes.talma:1-23` |
| `std/path` | no externs, no data, no bytes; portable byte operations using `/` separator | `path.talma:1-242` |
| `std/sys` | extern `__errno_location`; errno, open flags, mode constants hardcoded for x86_64 Linux glibc | `sys.talma:3`, `:5-17` |
| `std/io` | imports `std/sys`; externs `read`, `write`, 3-arg `open`, `close`; `fdValid` bound 2147483647; 4096-byte static `ioPathScratch`; path length check 4095; flags/mode from `std/sys` | `io.talma:3-10`, `:12-13`, `:74`, `:83-90` |
| `std/env` | extern `getenv`; 4096-byte `envNameScratch`; name length check 4095; libc-owned value pointer | `env.talma:3-5`, `:41`, `:60`, `:64-65` |
| `std/stat` | externs `malloc`, `stat`, `lstat`; 4096-byte path scratch and 144-byte struct scratch; loads `st_size` at 48, `st_mode` at 24, `st_blocks` at 64; mode masks 61440/16384/32768/40960; one 48-byte `Stat` cell per call | `stat.talma:3-10`, `:35`, `:43-46`, `:55-62` |
| `std/dir` | externs `opendir`, `readdir`, `closedir`, `__errno_location`; 4096-byte path scratch; path check 4095; dirent `d_type` at 18, `d_name` at 19; positive pointer handle returned as `i64` | `dir.talma:3-8`, `:44`, `:60-67`, `:74-78` |

**Collection modules (`talma_collections/lib/std/`).** All ten are portable
byte/cell logic except `std/fallible`, which imports the old OS modules and
hardcodes the 4095 path/name limit.

| module | platform coupling |
|---|---|
| `std/option`, `std/result`, `std/error` | no OS facts; `malloc` extern for ordinary data cells (`option.talma:2`, `result.talma:2`, `error.talma:2`); `Error.IoError (errnoValue i64)` carries an errno number (`error.talma:4`) |
| `std/buffer`, `std/array` | `malloc`, `free`, `memcpy`, `exit` externs; 8-byte element/slot arithmetic; no OS platform constants (`array.talma:2-6`, `buffer.talma:6-10`) |
| `std/compare`, `std/sort` | byte/i64 logic; `exit` extern in `compare.talma:2`; no OS facts (`sort.talma:1-108`) |
| `std/map`, `std/set` | ordinary data cells with `malloc` extern; no OS facts (`map.talma:1-4`, `set.talma:1-3`) |
| `std/fallible` | imports `std/args`, `std/bytes`, `std/io`, `std/env`, `std/path`, `std/stat`, `std/dir`, `std/sys` and `std/option`/`result`/`error` (`fallible.talma:2-12`); hardcodes path/name capacity `len > 4095` in eight wrappers (`:77`, `:89`, `:101`, `:121`, `:137`, `:206`, `:222`, `:238`); reads errno through old `std/sys.lastError`; no externs, data, or bytes forms |

**Compiler externs, CLI, and emitter.** The compiler source declares libc
externs `malloc`, `free`, `memcpy`, `memcmp`, `read`, `write`, `open` with
two arguments, `close`, `exit`, and `fputs`
(`talma_c7/src/compiler.talma:164-176`); the two-argument compiler `open` at
`:171` differs from the stdlib three-argument `open`
(`talma_stdlib/lib/std/io.talma:7`). The compiler CLI parser accepts `-I`
directories and one `.talma` root, or stdin when `argc == 1`
(`talma_c7/src/compiler.talma:10456-10464`, `:10688-10711`, `:10736-10739`);
it has no `--target` option. Emitted `.clif` text has no target marker
directive. The compiler's own emitted code uses `i8`/`i32`/`i64`/`ptr` and
SystemV extern signatures; no target descriptor exists in source.

**Assembler (`assembler/src/main.rs`).** The assembler reads two positional
paths only (`parse_args :190-196`, `USAGE :40`); it has no target-triple or
target-id flag. `make_isa :484` uses `cranelift_native::builder()` at `:526`
for host ISA detection, sets `opt_level` (default `speed` via
`TALMA_ASM_OPT_LEVEL`) at `:495-505`, sets `is_pic` at `:513-518`, and sets
`preserve_frame_pointers` at `:519-524` with an x86_64 tail-call rationale in
the comment. `CType::Ptr` is sugar for `i64` at `:346`. `FFI_CALL_CONV` is
`CallConv::SystemV` at `:52`. `.clif` directives parsed are `;@data`,
`;@externfunc`, and `;@externdata`; `;@target` does not exist.

**Build driver (`talma_build.sh`).** The POSIX shell driver parses one root,
repeatable `-I`, and one `-o`
(`talma_build.sh:25-60`); it appends the default
`$REPO/talma_stdlib/lib` after user `-I` roots and before the root file
(`:76`); it invokes the compiler with no target flag under
`ulimit -v 4000000` (`:109`), invokes
`assembler/target/release/talma_assembler` with the `.clif` and `.o` paths
and no target flag (`:122`), and links with host `cc` and no target flags
(`:134`). It has no `--target` option and no host-target check.

**Existing ABI probes (m6/m7) and what they can see.** `talma_c7/check-step.sh`
compiles a C probe with host `cc` and compares against fixed Linux x86_64
glibc constants: m6 at `:4432-4473` checks `sizeof(struct stat)` 144,
`st_mode=24`, `st_size=48`, `st_blocks=64`, `S_IF*=...`; m7 at `:4795-4837`
checks `sizeof(struct dirent)` 280, `d_type=18`, `d_name=19`, `NAME_MAX=255`,
`DT_*=...`. Both probes print `actual:` and `expected:` and exit nonzero with
`MISMATCH`, but neither prints host or target identifiers, and neither is
driven by the target descriptor. A mismatch on another host stops the gate
as a failure without identifying whether the host is unsupported or the
module regressed. No gate script runs `uname` or `getconf` to name the host
or target (grep over `talma_c7/check-step.sh` found no `uname`/`getconf`
call). The probes cover only the old x86_64 constants and do not see compiler
target selection, assembler ISA selection, driver target mismatch, or any
other target's layout.

**Inherited gate coupling points.** The old module-set assertion is
`M8MOD=$(ls "$ROOT/talma_stdlib/lib/std" | sort | tr '\n' ' ')` followed by
the exact string `"args.talma bytes.talma dir.talma env.talma io.talma
path.talma stat.talma sys.talma "` at `talma_c7/check-step.sh:5859-5861`,
and the same eight-file list in `C1OLDMOD` at `:5963-5964`. The ten-file
collection list string appears in 13 inherited list lines: `C1MOD` `:5957`,
`C2MOD` `:6279`, `C2DMOD` `:6579`, `C3MOD` `:6679`, `C3DMOD` `:6968`,
`C4MOD` `:7052`, `C4DMOD` `:7344`, `C5MOD` `:7416`, `C5DMOD` `:7727`,
`C6MOD` `:7800`, `C6DMOD` `:8208`, `C7MOD` `:8358`, and `C7DMOD` `:8719`.
Policy blocks assert exact exports, externs, data declarations, scratch byte
counts, and absence of forbidden forms: `:3534-3545` (bytes/path),
`:4048-4099` (sys/io), `:4330-4355` (env), `:4668-4714` (stat),
`:5218-5255` (dir). Fault arms mutate scratch copies of the old modules with
`sed` and rebuild, for example `:3318`, `:3375-3379`, `:3587-3589`,
`:4300-4302`, `:4637-4639`, `:5147-5149`, `:8315-8325`. The model corpus
`talma_strings/model/run.sh` runs in every gate as `(s1-model)`. These
coupling points are load-bearing for any new module root.

### 2.5 What the measurements change for the design

1. **New module root required.** Editing `talma_stdlib/lib/std/` or
   `talma_collections/lib/std/` or adding files there would require changing
   inherited exact lists, hashes, policy blocks, and fault-arm source text.
   The arc therefore uses `talma_platform/lib/`, leaving both pinned roots
   byte-identical.
2. **One boundary module per target required.** Old `std/sys`, `std/io`,
   `std/env`, `std/stat`, and `std/dir` spread target facts across five
   files, with `std/stat` and `std/dir` hardcoding measured offsets and
   `std/io`/`std/env`/`std/stat`/`std/dir` hardcoding 4096-byte scratches.
   The new boundary module `std/os` owns all facts and libc bindings in one
   target-specific module; portable modules contain no platform names and no
   offsets.
3. **Second target cannot be assumed from this host.** The host lacks an
   aarch64 compiler and emulator; the second target's descriptor values and
   runner availability are hypotheses to settle at o5/o6 with a native
   arm64 job, not facts copied from x86_64.
4. **Existing ABI probes need host/target naming and a single expected
   source.** The current mismatch arms name `actual` and `expected` only.
   The arc's probe compares the target's C headers against the target's own
   `std/os` exports and prints `target=`, `host=`, and `field=` on mismatch.
5. **Target selection crosses compiler, assembler, and driver.** The compiler
   has no target option, the assembler detects only the host ISA, and the
   driver invokes both without target flags. `.clif` has no target marker.
   Target selection therefore needs a compiler/assembler/driver tier (o5)
   with its own fixed-point and gate work, not a library-only tier.
6. **Inherited m6/m7 assertions are x86_64-host-bound.** They assert baseline
   x86_64 glibc offsets and fail closed on a different host by design. The
   second platform job therefore runs the platform correctness gate and the
   assembler gate; the cumulative inherited gate runs on the baseline host
   unchanged. Editing inherited m6/m7 assertions to make them pass on
   aarch64 is out of scope and violates the inherited-gate preservation rule.

---

## 3. Decisions

### 3.1 Platform boundary, module layout, and the `-I` contract

**Decision: new root and one boundary module.** The platform implementation
lives under a new root `talma_platform/lib/`:

- Per-target root `talma_platform/lib/targets/<target-id>/` containing
  `target-id` (one line, the canonical identifier), `std/os.talma` (the only
  per-platform module), and `probe/target_abi.c` (the C header probe source,
  staged by the tiers that implement that target).
- Portable modules under `talma_platform/lib/std/plat/`:
  `io.talma`, `env.talma`, `stat.talma`, `dir.talma`, and `fallible.talma`.
- Pure modules and collections are reused unchanged from the pinned roots:
  `std/args`, `std/bytes`, `std/path` from `talma_stdlib/lib/std/`, and
  `std/option`, `std/result`, `std/error`, `std/buffer`, `std/array`,
  `std/compare`, `std/sort`, `std/map`, `std/set` from
  `talma_collections/lib/std/`. They contain no OS platform facts except the
  ordinary data-cell `malloc` externs and `fallible`'s hardcoded 4095 limit;
  the new `std/plat/fallible` replaces the old wrapper module on the new
  layer and uses `osPathMax` instead of 4095.

**Choice of `std/os`.** The plan names `std/sys` or `std/os` as the boundary
(`docs/TOOL_LANGUAGE_PLAN.md:108-111`). `std/os` is chosen because
`std/sys` already exists in the pinned old root with an exact export list
and policy assertions, and cannot gain target facts or libc bindings without
editing those assertions. `std/os` is a new module identity in a new root.

**No conditionals in higher modules; selection by module root.** Talma has
no conditional-compilation surface. The compiler resolves `(use "std/os")`
by searching `-I` roots in order and taking the first containing file. The
target root supplies exactly one `std/os.talma`; portable modules above it
import `std/os` and contain no OS or architecture names, no layout offsets,
and no platform conditionals. Selection is entirely which target root is
placed on the compiler search path. Falsifier: a platform identifier
(`linux`, `glibc`, `x86_64`, `aarch64`, `musl`), a raw errno/O_*/S_IF*/
DT_* numeric literal, a `struct stat`/`struct dirent` offset literal, or a
target-scratch byte size appears in any `talma_platform/lib/std/plat/*.talma`
file, a portable module declares a libc `extern` or names another target
root, or one compile needs two target roots simultaneously.

**Existing callers and old `-I` contract.** Inherited fixtures and programs
that import old `std/io`, `std/env`, `std/stat`, `std/dir`, `std/sys`, or
`std/fallible` keep the exact baseline roots and contract:
`-I talma_collections/lib -I talma_stdlib/lib` for direct compiler use, and
`talma_build.sh <root> -I talma_collections/lib` for the driver, which
appends the default old stdlib root. No inherited fixture is edited. New
platform programs use direct roots in this order:
`-I talma_platform/lib/targets/<id> -I talma_platform/lib -I
talma_collections/lib -I talma_stdlib/lib`; the compiler still searches the
root file's directory first. The new driver contract with `--target <id>`
(§3.3) places the target root first, the portable platform root second, then
user `-I` roots in command-line order, then the old collections and stdlib
roots. When `--target` is absent, the driver keeps its inherited behavior
and root order byte-for-byte, so all inherited M8a-M8c driver gates stay
unchanged and green.

**Old modules versus the new boundary: reuse and reconciliation rule.** The
old OS-facing modules (`std/sys`, `std/io`, `std/env`, `std/stat`, `std/dir`,
and old `std/fallible`) remain frozen as the reference layer for inherited
gates and inherited callers. The new portable modules are the maintained
platform layer. There are therefore two implementations of the surviving
OS-facing operations during the arc. To prevent uncontrolled divergence:

1. The old modules receive no new feature and no edit; their eight hashes
   and ten collection hashes remain pinned.
2. The new modules must preserve the old module's fixture-visible behavior
   on the baseline target for the overlapping exports (`openRead`/
   `openCreate`/`openAppend`/`closeFd`/`readOnce`/`writeAll`, `envGet`/
   `envGetInto`, `statPath`/`lstatPath`/predicates, `dirOpen`/`dirNextInto`/
   `dirClose`, and the 21 `fallible` wrappers); each new tier's gate records
   the equivalence fixtures.
3. The old and new modules are alternative layers; a root imports one layer
   or the other, not both, because exported local names (`Stat`, `statPath`,
   `openRead`, wrapper names) collide by design.
4. Reconciliation trigger and owner: a later tier that is permitted to
   update the inherited pinned lists and policy blocks (the mechanism c5-c7
   used for the 13 list strings) switches inherited fixtures and
   `talma_build.sh` defaults to the new root and removes or repoints the old
   OS-facing modules, recording the exact inherited list lines changed. Until
   that trigger, new platform features land only in the new root.

Falsifier for the reconciliation claim: any old `std/*.talma` hash differs
from §2.1, or the new modules accept a fixture-visible behavior that the old
modules reject on the baseline target, or both layers are imported in one
root and the compiler's import-collision diagnostic is suppressed.

### 3.2 Compile target versus host, target descriptors, and identifiers

**Definitions.** Host is the machine, OS, libc, and architecture that runs
the compiler, assembler, linker, and resulting test binary. Target is the
platform descriptor for which the boundary module and emitted binary are
built. The first two implementations are native-only: host target must equal
compile target. Cross-compilation is not supported by o1-o6.

**Target identifier spelling.** Identifiers are lowercase
`<os>-<libc>-<arch>` with hyphen separators and no other characters:
`linux-glibc-x86_64` and `linux-glibc-aarch64`. The identifier is the
directory name under `talma_platform/lib/targets/`, the single line in that
directory's `target-id` file, the value of `--target`, and the `.clif`
directive value. A target id with an empty component, path separator, dot,
or other character is rejected before any compile, assemble, or link step.

**Where the descriptor lives.** The target's `std/os.talma` is the single
source for all Talma-visible descriptor constants and libc bindings. The
target's `target-id` file is the canonical identifier string for the driver
and gate. The target's `probe/target_abi.c` reads the target's C headers
and prints actual values; a Talma descriptor probe importing `std/os` prints
expected values from the same constants that portable modules call. The gate
compares the two outputs field-by-field. No second hand-maintained expected
table is kept in the gate. The assembler owns the mapping from the two
canonical ids to target-lexicon triples (`x86_64-unknown-linux-gnu`,
`aarch64-unknown-linux-gnu`); an unmapped id is a fail-closed error.

**Descriptor fields.** Every target `std/os` exports the following groups
(implementation names fixed here; values are target-specific):

| group | fields / exports |
|---|---|
| widths and alignment | `osWordSize`, `osPointerSize`, `osPointerAlign`, `osLongSize`, `osLongAlign`, `osIntSize`, `osIntAlign`, `osSizeTSize`, `osSsizeTSize`, `osOffTSize`, `osOffTAlign`, `osInoTSize`, `osDevTSize`, `osModeTSize`, `osModeTAlign`, `osTimeTSize`, `osTimeTAlign`, `osEndianLittle` |
| limits | `osPathMax`, `osNameMax`, `osPipeBuf`, `osPageSize` |
| errno | `osErrnoIntr`, `osErrnoNoEnt`, `osErrnoBadFd`, `osErrnoAcces`, `osErrnoEio`, `osLastError`, `osErrnoClear` |
| open and mode | `osORdOnly`, `osOWrOnly`, `osORdWr`, `osOCreat`, `osOTrunc`, `osOAppend`, `osMode0644` |
| file and dirent types | `osSIfmt`, `osSIfdir`, `osSIfreg`, `osSIfsym`, `osDtUnknown`, `osDtDir`, `osDtReg`, `osDtLnk` |
| `struct stat` layout | `osStatSize`, `osStatOffDev`, `osStatOffIno`, `osStatOffMode`, `osStatOffSize`, `osStatOffBlksize`, `osStatOffBlocks` |
| `struct dirent` layout | `osDirentSize`, `osDirentOffType`, `osDirentOffName` |
| libc bindings and target storage | `osRead`, `osWrite`, `osOpen`, `osClose`, `osGetenv`, `osMalloc`, `osFree`, `osMemcpy`, `osCopyScratch`, `osStatCall`, `osStatReadSize`, `osStatReadMode`, `osStatReadBlocks`, `osOpendir`, `osReaddir`, `osDirentType`, `osDirentName`, `osClosedir` |

The OS/libc/architecture tuple is the target identifier itself; the
descriptor probe prints it with `target=` and the host probe prints `host=`.
The descriptor probe also prints every field above; all fields are compared,
including `osPathMax`, `osNameMax`, `osPipeBuf`, `osPageSize`, widths,
alignments, endianness, errno, flags, mode, type constants, and layout sizes
and offsets.

**Target-vs-host fail-closed rule.** Native-only means:

- Unknown or malformed target id: driver, compiler, or assembler exits
  nonzero with a message naming the rejected id; no fallback to the baseline
  root or host ISA.
- Missing `talma_platform/lib/targets/<id>/std/os.talma` or `target-id`:
  driver exits nonzero naming target and missing path; compiler `-I` search
  reports `module not found`.
- Host target differs from requested target: driver exits nonzero before
  compile/assemble/link with `host=<id>` and `target=<id>`; assembler rejects
  a target triple whose architecture or OS differs from the host; no codegen
  or link occurs.
- Host probe cannot compile, run, or print an identifier: driver exits
  nonzero; no default target is assumed.
- ABI probe field mismatch: gate exits nonzero printing
  `ABI MISMATCH target=<id> host=<id> field=<name> actual=<value>
  expected=<value>`; no silent fallback.

Falsifier: any of these cases exits 0, omits host/target/field names, or
falls back to the host ISA or baseline root.

### 3.3 Target selection in compiler, assembler, and build driver

**Compiler (tier o5, compiler source change).** The compiler gains optional
`--target <id>` in its file-mode CLI parser next to `-I` and the root path.
The value must match `[a-z0-9-]+`; an empty or malformed value is a CLI error
naming the option. With `--target`, the compiler emits a `.clif` marker line
`;@target <id>` before all function directives. Without `--target`, stdin and
file-mode emitted `.clif` are byte-identical to the parent compiler for the
same source, preserving every inherited gate and `.clif` comparison. The
compiler carries no target facts table and does not open target files: target
facts stay in `std/os` and the target root; the compiler records the
identifier as a marker. Unknown ids are rejected by the assembler and the
driver. The compiler source remains single-file with no `use`/`export`; the
new CLI branch changes `talma_o5/src/compiler.talma` and therefore o5 is a
compiler tier with the standard P -> A -> B -> C fixed-point chain, gate (5)
signal recording, gate (8) hard equality `clif_B == clif_C`, and a new frozen
seed `talma_o5/frozen.clif`. The compiler's own self-compile has no
`--target` marker. Its emitted `.clif` target dependence is carried only by
the marker line.

**Assembler (tier o5, assembler source change).** `talma_assembler` gains an
optional leading `--target <id>` and recognizes a `;@target <id>` directive
in the `.clif` text. With neither flag nor directive, it keeps
`cranelift_native::builder()` and the inherited two-positional-argument
behavior. With the flag or directive, it maps the canonical id to its
target-lexicon triple and uses Cranelift ISA lookup for that triple instead
of `cranelift_native::builder()`. If both flag and directive are present they
must match; a mismatch exits nonzero naming both ids. An unknown id, a
failed ISA lookup, a missing triple, or a triple whose OS/architecture
differs from the host exits nonzero and writes no object. `is_pic=true`,
`preserve_frame_pointers=true`, and the `TALMA_ASM_OPT_LEVEL` behavior stay
for both targets; the x86_64 tail-call rationale for frame pointers is a
known comment, and whether aarch64 tail calls also need it is a hypothesis
settled by the o5 aarch64 assembler/verifier arm (the default remains true
for both targets). The assembler gate `assembler/check-step.sh` is extended
in o5 with positive `--target`/directive arms, unknown-id and mismatch
failure arms, and before-failing against the parent assembler. Falsifier:
without flag and directive the assembler output or `make_isa` behavior
changes, or a mismatch/unknown target exits 0.

**Build driver (tier o5, shell source change).** `talma_build.sh` gains
optional `--target <id>`; omitted behavior is byte-for-byte the inherited
contract (`:64-76`, `:98-139`), with no new default root and no new target
flags. With `--target <id>`:

1. Driver validates id syntax, checks
   `talma_platform/lib/targets/<id>/target-id` and `std/os.talma` exist, and
   reads the canonical id from `target-id`.
2. Driver compiles and runs a host identifier probe with host `cc` in the
   work directory (source staged under `talma_platform/probe/host_id.c` by
   o5; it checks compile-time OS/libc/architecture markers and prints the
   host canonical id or exits nonzero). The probe must compile, run, exit 0,
   and print the identical target id; otherwise the driver fails with
   `host=<host-id> target=<target-id>` and performs no compile, assemble, or
   link.
3. Driver passes `--target <id>` and the ordered roots from §3.1 to the
   compiler, passes `--target <id>` to the assembler, and links with host
   `cc` (native-only). It keeps `ulimit -v 4000000` on compiler and
   assembler and the existing stage diagnostics, temp cleanup, and atomic
   output install. A missing or failed host probe is a compile-stage
   failure; an assembler unknown/mismatch is an assemble-stage failure.

The driver stays POSIX `sh` with the inherited policy tokens (`ulimit -v
4000000`, `mktemp -d`, `trap`, `rm -rf`, `TMPDIR`, `TALMA_COMPILER`, `M8`,
`assembler/target/release/talma_assembler`, `talma_stdlib/lib`, `cc`) and
forbidden constructs unchanged. o5 extends M8-style policy/fault checks with
`--target` positive and failure arms; inherited M8a-M8c arms run unchanged
because the default path is unchanged.

**How `.clif` target dependence is handled.** The compiler emits no target
metadata beyond the optional `;@target <id>` line. The assembler resolves
the target from the directive or its flag and fails closed on conflict,
unknown id, or non-host target. The driver checks host equals target before
invoking either tool. A `.clif` with no marker assembled without `--target`
keeps the inherited host-native path used by every inherited gate. No
target-specific code generation or conditional source is added to `.clif`
content.

**Changes requiring their own tiers.** o1-o4 are library-only: compiler
source and frozen seed are byte-identical copies of `talma_c7` and
`talma_o1` through `talma_o4`, so the fixed point runs but is blind to the
new library modules. o5 changes compiler source, assembler source, and the
driver: it is a compiler/assembler/driver tier with the fixed-point chain,
assembler gate extension, driver gate extension, and a new frozen seed. o6
changes only CI and records the closure; it copies `talma_o5` compiler source
and seed byte-identically. The 4 GB compile cap and existing gate mechanics
are unchanged.

### 3.4 Two platform implementations and fail-closed ABI probes

**Target 1: `linux-glibc-x86_64`.** This is the baseline host and is
measured here (§2.2, §2.3). Descriptor values:

```
target=linux-glibc-x86_64
word=64 pointer=8 pointer_align=8 endian=little
long=8 align=8 int=4 align=4 size_t=8 ssize_t=8 off_t=8 align=8
ino_t=8 dev_t=8 align=8 mode_t=4 align=4 time_t=8 align=8
PATH_MAX=4096 NAME_MAX=255 PIPE_BUF=4096 PAGE_SIZE=4096
EINTR=4 ENOENT=2 EBADF=9 EACCES=13 EIO=5
O_RDONLY=0 O_WRONLY=1 O_RDWR=2 O_CREAT=64 O_TRUNC=512 O_APPEND=1024
mode0644=420
S_IFMT=61440 S_IFDIR=16384 S_IFREG=32768 S_IFLNK=40960
DT_UNKNOWN=0 DT_DIR=4 DT_REG=8 DT_LNK=10
stat sizeof=144 st_dev=0 st_ino=8 st_mode=24 st_size=48 st_blksize=56 st_blocks=64
dirent sizeof=280 d_type=18 d_name=19
```

Toolchain measured present: `cc (Solus) 15.2.1`, `rustc 1.99.1`, glibc
`ldd (Solus) 2.44`, `valgrind 3.28.1`, Python 3.14.11. Settling tier and
probe: o1 (descriptor and C/Talma ABI probe), o2-o4 portable modules, o5
target selection.

**Target 2: `linux-glibc-aarch64`.** No aarch64 cross compiler, emulator,
or native runner was measured on this host (§2.2). Every value below is a
hypothesis, not a measured fact; o5 stages the target module from these
expectations, and the o5/o6 native aarch64 probe settles each field before
its value is accepted. If a field differs, the ABI probe fails and the
implementer records the actual value and updates `std/os` before freeze; no
value is silently accepted.

| field group | expected hypothesis | settling probe |
|---|---|---|
| target id, OS, libc, arch | `linux-glibc-aarch64`; Linux, glibc, aarch64; little endian; 64-bit word/pointer | `host_id.c` on native arm64 runner plus `target_abi.c` preprocessor markers |
| widths/alignments | `long=8`, `int=4`, `ptr=8`, `size_t=8`, `ssize_t=8`, `off_t=8`, `ino_t=8`, `dev_t=8`, `mode_t=4`, `time_t=8`; natural alignments equal sizes | `target_abi.c` `sizeof`/`_Alignof` |
| `struct stat` | size 128, `st_dev=0`, `st_ino=8`, `st_mode=16`, `st_size=48`, `st_blksize=56`, `st_blocks=64` | `target_abi.c` `sizeof`/`offsetof` against aarch64 glibc headers |
| `struct dirent` | size 280, `d_type=18`, `d_name=19`, `NAME_MAX=255` | `target_abi.c` |
| limits | `PATH_MAX=4096`, `NAME_MAX=255`, `PIPE_BUF=4096`, `PAGE_SIZE=4096` (page size depends on runner kernel; probe compares actual) | `target_abi.c` and `sysconf`/`getconf` on the runner |
| errno/flags/mode/types | Linux generic values: `EINTR=4`, `ENOENT=2`, `EBADF=9`, `EACCES=13`, `EIO=5`; `O_*` 0/1/2/64/512/1024; mode 0644=420; `S_IF*` 61440/16384/32768/40960; `DT_*` 0/4/8/10 | `target_abi.c` |
| toolchain and runner | GitHub-hosted arm64 runner label `ubuntu-24.04-arm` with Rust 1.99.1, host `cc`, glibc, and assembler build succeeds | o6 CI matrix first green `platform-arm64` job; if runner or toolchain is unavailable, o6 stops and surfaces the gap |

**Why this second target.** It shares the Linux glibc libc family with the
baseline, exercises a different architecture and a different measured
`struct stat` layout/mode offset (the x86_64 offsets are not portable), and
has a native runner path hypothesized through GitHub-hosted arm64 runners.
Rejected alternatives: Linux musl x86_64 has `musl-gcc` absent on this host,
shares the x86_64 kernel layout values with the baseline, and gives a weaker
layout test; macOS arm64/x86_64 has no measured toolchain or runner path and
would add a different libc, errno accessor, `O_*` flags, and dirent model
without a named tool need; Windows is excluded by the plan until a named
tool need (`docs/TOOL_LANGUAGE_PLAN.md:113-114`). A later third target needs
a named tool or arc requirement, a recorded runner/toolchain path, and its
own probe. Falsifier for the second-target choice: no arm64 runner/toolchain
path can be verified at o6, or a feature of the second target requires
cross-compilation/emulation (neither is proposed).

**Fail-closed ABI probe design.**

1. For a target under test, the gate runs on a host whose identifier matches
   the target (the driver's host-id check enforces this). It compiles the
   target's `probe/target_abi.c` with the target's `cc` and runs it. The C
   probe prints one `key=value` line for each descriptor field from the
   target's C headers and preprocessor markers (including `sizeof`, `offsetof`,
   `_Alignof`, constants, and the endianness/word checks).
2. The gate compiles a small Talma probe program that imports `std/os` from
   the selected target root and prints the same keys with values returned by
   the `std/os` exports. It compiles with the target compiler and runs under
   the host execution path.
3. The gate compares the two maps key by key. On any mismatch, or on a
   missing key, C compile failure, Talma compile failure, or nonzero probe
   run, it prints `ABI MISMATCH target=<id> host=<id> field=<name>
   actual=<value> expected=<value>` (where actual comes from the target
   headers and expected from `std/os`), exits nonzero, and runs no dependent
   fixture. On success it prints `ABI MATCH target=<id> host=<id>`.
4. The gate has a mismatch arm that perturbs one expected field through a
   scratch copy of `std/os` (a match-nonempty `sed` mutation that changes one
   exported constant) or a probe expected override, and requires the probe
   to exit nonzero with `ABI MISMATCH`, `target=`, `host=`, `field=`,
   `actual=`, and `expected=` in the diagnostics. A gate that still exits 0
   under the perturbed field is dead and fails freeze.
5. Fail-closed host/target arms invoke the driver, compiler, and assembler
   with a mismatched target, an unknown target id, and a missing target
   root, and require nonzero exit with the host/target/id named before any
   codegen or link.
6. No silent fallback exists: a failed probe stops the fixture, a failed
   host check stops the build, and an unknown target stops the driver. The
   probe covers `std/os` only and cannot see portable module logic; portable
   fixtures cover that logic, and the probe cannot see a codegen bug outside
   the descriptor, which the fixed point and fixtures cover.

Measurement limits of this probe: it reads compile-time C headers and runs
constant expressions; it does not exercise libc function behavior, syscall
return values, or kernel behavior. Runtime behavior is covered by o2-o4
fixtures and the fd/dir interposers. The probe reports only values it prints;
a missing header or compile failure is a probe failure, not evidence of match.

### 3.5 Per-platform and portable module table

**Per-platform module: `std/os` only.** The target root contains one module,
`std/os.talma`. It declares the target's libc externs (`malloc`, `free`,
`memcpy`, `read`, `write`, 3-argument `open`, `close`, `getenv`, `stat`,
`lstat`, `opendir`, `readdir`, `closedir`, `__errno_location` on glibc; the
target may declare only the bindings its wrapper set uses), its fixed-size
target scratch bytes (`osPathScratch` of `PATH_MAX` bytes and
`osStatScratch` of `sizeof(struct stat)` bytes), and the descriptor exports
in §3.2. It owns all target facts, width adaptations, errno accessor
binding, mode/flags, stat/dirent offsets, and scratch storage. It exports
wrapper functions that portable modules call; no higher module declares a
libc `extern`. Because `std/os` declares `malloc`, the loader's extern
deduplication satisfies the F3 data-without-malloc requirement for new data
modules that import `std/os` (`talma_collections/ARC-PROPOSAL.md` §2.4).

Boundary wrapper semantics:

- `osRead(fd i64, buf ptr, n i64) -> i64` and `osWrite(...) -> i64` adapt
  to C `read`/`write` with `fd i32`, `n i64` (LP64 `size_t`/`ssize_t` are
  8 bytes; a future non-LP64 target changes this wrapper and its descriptor
  must record it).
- `osOpen(path ptr, flags i64, mode i64) -> i64` narrows `flags`/`mode` to
  `i32`, calls 3-argument `open`, and widens the `i32` result to `i64`.
  `osClose(fd i64) -> i64`, `osStatCall(path ptr, follow i64) -> ptr`
  (follow selects `stat` or `lstat`), and `osClosedir(d i64) -> i64`
  similarly widen C `i32` returns to `i64`.
- `osGetenv(name ptr) -> ptr` returns the libc pointer unchanged.
- `osErrnoClear() -> i64` and `osLastError() -> i64` write/read the target
  errno location through the target binding (`__errno_location` on both
  glibc targets).
- `osCopyScratch(src ptr, len i64) -> ptr` copies up to `osPathMax - 1`
  bytes into the target-owned `osPathScratch`, appends NUL, and returns the
  scratch pointer; `len < 0`, `src == 0`, or `len >= osPathMax` returns `0`.
  The portable caller validates its own sentinel order and embedded NUL
  before calling. The scratch is single-threaded and shared per process, as
  the old module scratches were.
- `osStatCall(path ptr, follow i64) -> ptr` calls `stat` or `lstat` into
  the target-owned `osStatScratch` and returns its pointer on success or `0`
  on libc failure. `osStatReadSize`, `osStatReadMode`, and
  `osStatReadBlocks` load from the target offsets with width `i64` for size
  and blocks and `i32` masked to 32 bits for mode, matching the old mapping.
- `osOpendir(path ptr) -> i64` returns the pointer value as `i64` or `0`;
  `osReaddir(d i64) -> ptr`; `osDirentType(e ptr) -> i64` loads one byte at
  `osDirentOffType` masked 0..255; `osDirentName(e ptr) -> ptr` adds
  `osDirentOffName`; `osClosedir(d i64) -> i64` narrows the handle to `ptr`
  and returns the libc result widened to `i64`.
- `osMalloc`, `osFree`, and `osMemcpy` are the ordinary allocator and copy
  bindings for portable modules; no new compiler primitive is added.

**Portable modules above the boundary.** Their public surface is the same
shape as the old OS modules, with all platform facts replaced by `std/os`
calls:

| module | exports | platform facts used | ownership and constraints |
|---|---|---|---|
| `std/plat/io` | `fdStdin`, `fdStdout`, `fdStderr`, `readOnce`, `writeAll`, `openRead`, `openCreate`, `openAppend`, `closeFd` | `osRead`, `osWrite`, `osOpen`, `osClose`, `osLastError`, `osErrnoIntr`, `osORdOnly`, `osOWrOnly`, `osOCreat`, `osOTrunc`, `osOAppend`, `osMode0644`, `osPathMax`, `osCopyScratch` | caller-owned fds; `fdValid` 0..2147483647; path validation null/negative/NUL/capacity with capacity from `osPathMax`; `writeAll` keeps `EINTR` retry and zero-progress error; no allocation; single-threaded scratch |
| `std/plat/env` | `envGet`, `envGetInto` | `osGetenv`, `osPathMax`, `osCopyScratch`, `osLastError` | libc-owned `getenv` pointer lifetime; unset `-1`, empty `0`, value length `>=1`, invalid `-2`, capacity `-3`; no allocation; single-threaded scratch |
| `std/plat/stat` | `Stat`, `statPath`, `lstatPath`, `statIsDir`, `statIsReg`, `statIsLink` | `osStatCall`, `osStatReadSize`, `osStatReadMode`, `osStatReadBlocks`, `osSIfmt`, `osSIfdir`, `osSIfreg`, `osSIfsym`, `osPathMax`, `osCopyScratch`, `osLastError` | one 48-byte `Stat` cell per call; `status=0` success, `-1` validation/libc failure; mode mask/type constants from `std/os`; field widths from boundary; no raw pointer retained |
| `std/plat/dir` | `dirOpen`, `dirNextInto`, `dirClose` | `osOpendir`, `osReaddir`, `osDirentType`, `osDirentName`, `osClosedir`, `osErrnoClear`, `osLastError`, `osPathMax`, `osCopyScratch` | positive pointer handle as `i64`, `d <= 0` rejected without libc; packed `(len << 8) | d_type`; `.`/`..` unfiltered; no order assumed; caller closes; no allocation |
| `std/plat/fallible` | 21 wrappers with the same names as old `std/fallible`: `argCountR`, `argIntoR`, `stringToBytesR`, `readOnceR`, `writeAllR`, `openReadR`, `openCreateR`, `openAppendR`, `closeFdR`, `envGetR`, `envGetIntoR`, `pathJoinR`, `pathNormalizeR`, `pathBaseR`, `pathDirR`, `pathToCStringR`, `statPathR`, `lstatPathR`, `dirOpenR`, `dirNextIntoR`, `dirCloseR` | `std/os` path limit/errno through `std/plat/*` and old `std/path`/`std/args`/`std/bytes`; old collections `std/option`, `std/result`, `std/error` | ordered prechecks and sentinel-to-`Error` mapping as settled in `talma_collections/ARC-PROPOSAL.md` §3.6 and `talma_c7/PROPOSAL.md` §3; path/name capacity from `osPathMax`; no extern, data, or bytes forms; `Err (IoError errnoValue)` carries platform errno number verbatim |

**Dependency direction.** `std/os` depends on no Talma module and only on its
target's libc externs. Pure modules `std/args`, `std/bytes`, `std/path` and
collections have no dependency on `std/os` or `std/plat/*`. `std/plat/io`,
`env`, `stat`, and `dir` depend on `std/os`. `std/plat/fallible` depends on
`std/os`, `std/plat/io`, `env`, `stat`, `dir`, and the reused pure modules
and collections. No portable module imports another target root; no portable
module contains a platform conditional.

**Width convention.** Public APIs keep `i64` for counts, lengths, fds,
offsets, modes, errno values, and handles. Libc externs keep C widths:
`i32` for fd, flags, mode, `open`/`close`/`stat`/`lstat`/`closedir` returns;
`i64` for `read`/`write` counts on LP64; `ptr` for pointers. The boundary
adapts through the existing narrow-to-wide emitter convention and the carried
numeric Long bridge (`talma_stdlib/ARC-PROPOSAL.md` §5.1). No new compiler
primitive is added. The descriptor records `long`, `int`, `ptr`, `size_t`,
`ssize_t`, `off_t`, `ino_t`, `dev_t`, `mode_t`, `time_t` widths and
alignments; a target where a width differs from the wrapper assumption fails
the ABI probe and requires an o-tier wrapper change, not a silent cast.

**Errno mapping per platform.** All target errno numbers live in `std/os`.
Portable code compares only `osErrnoIntr` in `writeAll`'s retry; every other
libc failure is carried verbatim in `Error.IoError (errnoValue i64)`. Precheck
failures map to the non-OS `Error` variants (`InvalidArgument`, `EmbeddedNul`,
`InvalidHandle`, `OutOfRange`, `InsufficientCapacity`) in the same order as
old `std/fallible`. No portable module hardcodes `2`, `4`, `5`, `9`, or `13`.
A future target with different errno numbers changes `std/os` only, and the
probe verifies the constants.

**Carried constraints.** Single-threaded shared boundary scratch (`osCopyScratch`,
`osStatScratch`) is explicit; item 6 threads must revisit it. `Stat` still
allocates one 48-byte cell per call; the phase-2 `bdu` measurement or item 6
owns a non-allocating carrier decision. Closed-handle behavior remains UB;
fixtures use an in-range closed fd (999) for `EBADF` and do not double-close.
`envGet` returns a libc-owned pointer with existing lifetime. `writeAll`
preserves the zero-progress error and does not expose a partial byte count.
T18 reuse is not claimed for new cells; all new data cells are ordinary
library ADTs.

### 3.6 Inherited gates, current seed, and old stdlib preservation

**Preservation rule.** The eight old stdlib files and ten collection files
keep the §2.1 hashes byte-identically. No file is added to
`talma_stdlib/lib/std/` or `talma_collections/lib/std/`. Every inherited
c1-c7 gate block, policy block, hash list, fault-arm `sed`, and model corpus
call stays unmodified and green. The 13 exact collection-list strings and
the two exact old-list strings remain at their baseline lines and values.
Any new tier gate lives in its own `talma_oN/check-step.sh` appended block
and checks the new root
`talma_platform/lib/targets/<id>/std/os.talma` and
`talma_platform/lib/std/plat/*.talma`; it records its own exact new-root
lists separately. If a later tier extends an inherited exact list, it must
record the exact list lines and change no other inherited assertion, as
`talma_c7/FREEZE_READINESS.md` and `talma_collections/ARC-CLOSURE.md` did
for c5-c7; this arc proposes no such inherited-list edit.

**Compiler source and seed identity per tier.** o1, o2, o3, and o4 are
library-only. Each copies `talma_c7/src/compiler.talma` byte-identically to
`talma_oN/src/compiler.talma` and `talma_c7/frozen.clif` byte-identically to
`talma_oN/frozen.clif`; each `frozen.clif` is 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`. Their
fixed points are blind to the new library modules and are run as the
gate-too-loose backstop; external fixtures carry feature correctness. o5
changes compiler source (CLI `--target` and marker emission), assembler
source, and the driver; its parent seed is `talma_o4/frozen.clif` (same bytes
as c7), and its fixed-point chain P -> A -> B -> C uses the standard gates
(5) signal and (8) hard equality `clif_B == clif_C`, plus new seed
`talma_o5/frozen.clif` with its frozen size and sha256 recorded. The parent
compiler can compile the new o5 source because the new source uses only
existing Talma surface; the fixpoint chain proves self-hosting. o6 copies
`talma_o5/src/compiler.talma` and `talma_o5/frozen.clif` byte-identically.
Assembler and driver changes do not alter the compiler seed.

**What may change the seed.** Only a tier that changes
`talma_oN/src/compiler.talma` (o5 in this ladder) changes the seed. Library,
fixture, gate, assembler-only, driver-only, and CI changes leave the seed
byte-identical. Falsifier for seed identity: any `cmp -s` between a
library-only tier's source/seed and its parent fails, or o5's gate (8)
differs, or an o5/o6 source hash differs from its recorded value.

### 3.7 Tier ladder

Fresh prefix `talma_o1` through `talma_o6`; no `talma_o*` directory exists at
baseline (measured §2.1). Tier directories sit at repository root; arc source
lives under `talma_platform/lib/`; arc records live in `talma_platform/`.
Each tier freezes `PROPOSAL.md`, `FREEZE_READINESS.md`, `check-step.sh`,
`test/`, `src/compiler.talma`, and `frozen.clif`, with the exact size/sha256
recorded. Every tier's `check-step.sh` copies the parent tier's body with
only header path/label changes and appends its own gate block. Every gate
keeps the inherited arms green and adds positive, before-failing, boundary,
failure, and match-nonempty `sed` fire-on-fault arms.

| tier | one feature | parent seed | appended gate plan | freeze artifacts and measurement obligation |
|---|---|---|---|---|
| `talma_o1` | Platform boundary contract and `linux-glibc-x86_64` `std/os` descriptor/libc-boundary module with fail-closed ABI probe. Library-only. | `talma_c7/frozen.clif` | Positive: compile/run Talma descriptor probe importing target `std/os`; compile/run C header probe; compare all descriptor fields; require `ABI MATCH target=linux-glibc-x86_64 host=linux-glibc-x86_64`. Match/mismatch arms: mutate one `std/os` constant in a scratch copy with match-nonempty `sed` and require nonzero `ABI MISMATCH` naming target/host/field/actual/expected; a second mismatch arm overrides an expected field. Boundary/failure: missing `std/os`, bad target dir, malformed id; `osCopyScratch`/`osMalloc` basic positive and invalid-length failure; no new compiler/extern outside boundary. Before-failing: parent c7 has no `talma_platform`/`std/os` (`module not found`). Fault arms: mutate scratch/descriptor export, require probe fail. | `talma_o1/PROPOSAL.md`, `FREEZE_READINESS.md`, `check-step.sh`, `test/`, `src/compiler.talma` and `frozen.clif` byte-identical to c7; `talma_platform/lib/targets/linux-glibc-x86_64/{target-id,std/os.talma,probe/target_abi.c}`. Derived width/limit/offset table; ABI probe instrument limits; no performance claim. |
| `talma_o2` | Portable stream and environment layer over the boundary: `std/plat/io`, `std/plat/env`; reuse `std/bytes`, `std/args`, `std/path`. Library-only. | `talma_o1/frozen.clif` | Positive matrix like old M4/M5 over new modules: read/write/open/create/append/close, short reads, partial writes, `EINTR` retry, zero-progress error, invalid fd/args/NUL, cap boundary, env unset/empty/value/long/NUL, output untouched on error, equivalence with old behavior on baseline target. Before-failing: parent o1 lacks `std/plat/io`/`env` (`module not found`). Fire-on-fault: match-nonempty `sed` on scratch module copies for flags/mode, `writeAll` `EINTR`/zero-progress, path capacity/NUL, env unset/empty and capacity branches; require fixture failure or interposer delta. Boundary/failure and interposer/Valgrind: fd `LD_PRELOAD` interposer positive N-iteration `OPEN == CLOSE`, `LIVE == 0`, fault skipping close requires `LIVE > 0`; Valgrind clean where present with explicit host skip; no handle/RC leak. | `talma_o2/` records; new `talma_platform/lib/std/plat/{io,env}.talma`; source/seed byte-identical to o1; derived O(n) copy/syscall bounds; no performance claim. |
| `talma_o3` | Portable filesystem layer over the boundary: `std/plat/stat`, `std/plat/dir`; boundary-owned stat/dirent layouts and accessors. Library-only. | `talma_o2/frozen.clif` | Positive matrix like old M6/M7: file/dir/symlink/empty/large fields, `stat`/`lstat`, missing path, long path, directory entries membership/count, `.`/`..` unfiltered, `DT_UNKNOWN` fallback documented, buffer cap, handle close, packed name/type. ABI probe reads `std/os` stat/dirent fields against target headers with mismatch arm naming target/host/field/actual/expected. Before-failing: parent o2 lacks `std/plat/stat`/`dir`. Fire-on-fault: match-nonempty `sed` on scratch copies for field-offset selection, mode masks, capacity/NUL, `d_type`/`d_name` accessor use, error mapping, close; require fixture failure. Interposer/Valgrind: dir-handle `LD_PRELOAD` positive `LIVE == 0`, fault skipping `closedir` requires `LIVE > 0`; heap interposer `Stat` allocation count; Valgrind clean where present; root/unknown filesystem conditions explicitly skipped or recorded. | `talma_o3/` records; new `talma_platform/lib/std/plat/{stat,dir}.talma`; source/seed byte-identical to o2; derived O(1) syscall + one `Stat` cell; no performance claim. |
| `talma_o4` | Portable fallible wrappers `std/plat/fallible` over the new layer, with precheck order and errno pass-through from `std/os`. Library-only. | `talma_o3/frozen.clif` | Positive matrix for all 21 wrappers over success and every sentinel/status arm on new modules, including unset/empty env, EOF/error, end/error, invalid handle, capacity, invalid path/NUL, errno values read via `std/os`, `Stat` success/error/drop; equivalence with old wrapper mapping on baseline target. Before-failing: parent o3 lacks `std/plat/fallible`. Fire-on-fault: match-nonempty `sed` on scratch wrapper copies for mappings, precheck order, capacity boundary via `osPathMax`, errno capture; require fixture failure. Interposer/Valgrind: `MALLOC == FREE`, `LIVE == 0`, `Stat` drop; Valgrind clean where present; forced libc error interposer arms for `EACCES`/`EIO` as in c7. | `talma_o4/` records; new `talma_platform/lib/std/plat/fallible.talma`; source/seed byte-identical to o3; derived wrapper allocation/precheck table; no performance claim. |
| `talma_o5` | Target selection (compiler `--target` marker, assembler target selection, driver `--target` and host check) and second platform implementation `linux-glibc-aarch64`. Compiler/assembler/driver tier. | `talma_o4/frozen.clif` (same bytes as c7) | Positive: x86_64 target selection end-to-end through driver `--target linux-glibc-x86_64`; compiler `--target` emits marker, no-flag emit byte-identical to parent; assembler `--target`/directive match; aarch64 `std/os` static contract and descriptor source checks; when host is aarch64, positive aarch64 fixtures and C/Talma ABI probe with `ABI MATCH target=linux-glibc-aarch64 host=linux-glibc-aarch64`; when host is x86_64, the aarch64 positive execution arm prints explicit host-condition skip naming host/target and is settled in o6. Before-failing: parent o4 compiler rejects `--target` and parent has no aarch64 target root; assembler parent rejects `--target`; driver parent rejects `--target`. Fire-on-fault: match-nonempty `sed` on scratch compiler copy for marker emission, assembler copy for triple/id map, driver copy for host-equals-target check, aarch64 `std/os` constant for ABI mismatch; require failure. Failure arms: unknown/malformed target id, missing target root, host != target (`host=linux-glibc-x86_64 target=linux-glibc-aarch64`), flag/directive mismatch, unknown id -> nonzero with names before codegen/link. Fixed point P -> A -> B -> C; gate (8) hard equality; new seed `talma_o5/frozen.clif`; assembler gate extended and green; inherited M8a-M8c green. | `talma_o5/` records; `src/compiler.talma` changed, `frozen.clif` new size/sha; new `talma_platform/lib/targets/linux-glibc-aarch64/{target-id,std/os.talma,probe/target_abi.c}`, `talma_platform/probe/host_id.c`, modified compiler/assembler/driver; compile-time scaling at three source sizes/module counts for compiler CLI change with commands, caps, N, variance, limits; no performance claim; aarch64 execution hypothesis owned by o6 job. |
| `talma_o6` | Platform CI matrix (two jobs) and arc closure record `talma_platform/ARC-CLOSURE.md`. CI/closure tier; compiler source/seed copied byte-identically from o5. | `talma_o5/frozen.clif` | Positive: x86_64 cumulative gate includes new platform gate; `talma_o6/check-platform.sh` runs on any host whose target id is in the supported table, static contract checks both targets, positive host-target fixtures and ABI probe; x86_64 job runs full inherited cumulative gate + platform gate; arm64 job runs assembler gate + platform gate; fail-closed arms unknown target/host mismatch; mismatch arm injected expected field; before-failing against o5 checks CI file has no matrix and arm64 gate absent; fire-on-fault `sed` on scratch CI/gate copy for matrix job/target naming, require check failure. | `talma_o6/` records; `check-step.sh` and `check-platform.sh`; CI file two jobs; `talma_platform/ARC-CLOSURE.md`; source/seed byte-identical to o5; no runtime performance claim; records first matrix results and runner availability evidence. |

**Why this order.** o1 settles the boundary and proves its facts against the
measured baseline headers before any portable module calls it. o2 settles
stream and environment behavior with target facts; o3 adds the layout-heavy
stat/dir pair after the boundary's layout accessors are proven; o4 settles
the fallible wrappers after the underlying modules exist and preserves the
c7 mapping contract. o5 introduces target selection and the second target
after the portable layer is target-independent and the x86_64 path works, so
a target-selection failure cannot be confused with a portable logic failure.
o6 adds the matrix and records closure after both targets have a verified
native path. Each tier's parent seed chain is `talma_c7 -> talma_o1 ->
talma_o2 -> talma_o3 -> talma_o4 -> talma_o5 -> talma_o6`.

**Closure record and criteria.** The closure record is
`talma_platform/ARC-CLOSURE.md`, matching the `talma_collections/ARC-CLOSURE.md`
shape: delivered tiers with PR/merge commits, frozen seed sizes and sha256s,
what each tier delivered, gate/model-corpus/fixed-point coverage, library
module hashes for the new root, old root hashes, measurement pointers and
instrument limits, named tool readiness, findings disposition, and remaining
objectives. Closure criteria: all six tiers merged and frozen; o1-o4 and o6
source/seed identity recorded; o5 fixed point green with new seed recorded;
inherited c1-c7 gates and model corpus green on the baseline host; both
target ABI probes green with host/target naming; mismatch and fail-closed
host/target/unknown arms fired; both CI jobs green with the recorded runner;
new-root module hashes recorded; every carried and new finding has a
disposition; no performance claim without a per-platform measurement under
`docs/PERFORMANCE_DISCIPLINE.md`. Closure falsifier: any tier lacks a gate
record, any inherited gate or model corpus fails on its host, any old stdlib
or collection hash differs from §2.1, either ABI probe fails or names no
host/target/field on mismatch, a fail-closed arm exits 0, the second CI job
does not exist or cannot build/run the platform gate, or any carried finding
has no disposition.

### 3.8 CI matrix and fail-closed probes

At o6 (not in this increment), `.github/workflows/ci.yml` becomes two jobs,
both with the existing `timeout-minutes: 15`, checkout, Rust 1.99.1, and
`cargo build --release --locked --manifest-path assembler/Cargo.toml`:

| job | runner | timeout | steps |
|---|---|---|---|
| `check` | `ubuntu-latest` (x86_64 glibc; existing) | 15 minutes | checkout, Rust 1.99.1, assembler build, `bash assembler/check-step.sh`, `bash talma_o6/check-step.sh` |
| `platform-arm64` | `ubuntu-24.04-arm` (aarch64 glibc; hypothesis, settled by o6 first run) | 15 minutes | checkout, Rust 1.99.1, assembler build, `bash assembler/check-step.sh`, `bash talma_o6/check-platform.sh` |

Both jobs run the assembler gate, build the assembler, and run their host's
correctness gate with the platform ABI probe and host/target naming. The
x86_64 job's `talma_o6/check-step.sh` runs the inherited cumulative c1-c7
gates and model corpus unchanged plus the platform gate. The arm64 job's
`talma_o6/check-platform.sh` runs the platform gate: static descriptor
checks for both targets, host-target positive portable fixtures, the
fail-closed ABI probe with `ABI MATCH target=linux-glibc-aarch64
host=linux-glibc-aarch64`, the mismatch arm, and unknown/host-mismatch
failure arms. The inherited cumulative gate is not run on arm64 because its
m6/m7 ABI assertions pin x86_64 glibc offsets and fail closed on aarch64 by
design; editing those inherited assertions is forbidden by the preservation
rule. Falsifier for the CI shape: the arm64 job is absent, uses a runner
that cannot build the assembler or execute aarch64 binaries, has no
host/target naming, or adds a quiet-machine timing assertion. If
`ubuntu-24.04-arm` or its toolchain is unavailable at o6, the tier stops and
surfaces the gap instead of claiming matrix coverage. No required CI job
asserts wall-clock timing; `check-step.sh` and `check-platform.sh` are
correctness gates.

### 3.9 Named tool requirements and phase-2 claims

The plan requires this arc before any phase-2 cross-platform claim
(`docs/TOOL_LANGUAGE_PLAN.md:103-114`). The derived requirement is:
"cross-platform" or multi-platform claims for `bdu`, `bfd`, `bjq`, or `bgrep`
are allowed only after both `linux-glibc-x86_64` and `linux-glibc-aarch64`
pass their ABI probes and platform correctness gate, and any performance
comparison on a platform follows `docs/PERFORMANCE_DISCIPLINE.md` on that
platform. The platform arc supplies no benchmark and makes no performance
claim.

| named tool | platform facts its API needs | owner |
|---|---|---|
| `bdu` | argv and path bytes (`std/args`, `std/bytes`, `std/path`); `open`/`read`/`write`/`close` flags and mode; `stat`/`lstat` size, mode, blocks and mode predicates; `opendir`/`readdir`/`closedir`, `d_type`/`d_name`, `DT_UNKNOWN` fallback to `lstat`; errno for unreadable entries; path/name limits for scratch; `(device, inode)` membership only if a named workload counts hard links once (offsets are in the descriptor; an API addition needs that named need) | o1-o4 platform layer; item 3 collections/sort; item 2 args/path; phase 2 owns workload, peer, output equality, thresholds |
| `bfd` | path join/base/dir; directory traversal and stat; streaming file read and write; errno for errors; glob/regex only if item 5 adds it | o1-o4 platform layer; item 2 path/I/O; item 5 for matcher; phase 2 owns tool |
| `bjq` | stdin/file read, stdout write, argv/path, errno for I/O errors; JSON/number handling item 5 | o1-o4 platform layer; item 2 I/O/argv/path; item 5 owns JSON; phase 2 owns tool |
| `bgrep` | argv/path, file/stdin read, stdout/exit, errno; memchr/SIMD item 6 only with a measured need | o1-o4 platform layer; item 2 I/O/argv/path; item 5 regex/glob if needed; item 6 only with measurement; phase 2 owns tool |

**Windows trigger rule.** Windows stays out of this arc. A Windows
implementation or Win32 binding enters only with a named tool requirement or
explicit user requirement that names the tool, the required operations, the
workload, and a CI runner/toolchain path; it then gets its own bounded tier
or arc proposal. A general "cross-platform" wish is not a named tool need.
New platform features (a third target, a new syscall/API, a new flag family)
need either a named tool requirement or an explicit arc-tier requirement; no
platform name, conditional, or speculative binding is added to portable
modules.

**Readiness claim and falsifier.** After closure, a phase-2 tool can use the
portable OS layer on both first targets for the operations in the table,
subject to item 5/6 and phase-2 obligations. Falsifier: a phase-2 tool
operation in the table has no boundary export or no target implementation on
a required target; a platform ABI probe or platform fixture fails; a tool
needs a platform-specific API not named here; or a cross-platform claim is
made before both targets pass their probes and platform gate.

### 3.10 Measurement obligations

- **Per tier.** Every tier records derived complexity and allocation for its
  new or changed modules in `FREEZE_READINESS.md`: boundary wrappers are
  `O(1)` plus one libc call; copy/path/env/name/stat/dir operations are
  `O(len)` or `O(entries)` with no hidden allocation beyond the stated cells
  and `Stat` cell; `std/plat/fallible` preserves the c7 precheck and cell
  allocation table. Each derived claim states premises, step, and falsifier.
- **No performance claim without per-platform measurement.** Any timing or
  allocation-rate claim must follow `docs/PERFORMANCE_DISCIPLINE.md`:
  exact command, machine, compiler/linker flags, memory/time caps, best-of-N
  with N, minimum/median/variance, baseline, instrument limits, and what the
  instrument cannot see. No cross-platform performance comparison is recorded
  until both platforms are measured with the same protocol, workloads, flags,
  caps, and instrument set. Falsifier: any recorded claim lacks one of these
  fields, compares platforms before both measurements exist, or presents a
  single run as a finding.
- **Compile-time scaling.** o5 changes compiler source (CLI parser and marker
  emission). Its `FREEZE_READINESS.md` records compile-time scaling at three
  or more source sizes/module counts with commands, 4 GB compile cap, host
  conditions, N, variance, and limits; the compiler's own source size and
  module-free structure are recorded. o1-o4 and o6 have no compiler change
  and record that no compile-time scaling set applies. o5 assembler changes
  run the assembler gate and build/run checks; no assembler performance claim
  is made without measurement.
- **Existing five workloads and strings benchmarks.** No tier changes
  `String`/`StringView`/`Stat` layout, compiler emission for non-platform
  code, or old stdlib/collection modules, so the existing five workloads and
  strings fixtures are unaffected unless a tier claims an effect; a tier
  claiming an effect must run the affected suite under the discipline.
  `BENCHMARKS.md` stays unchanged for this proposal and unless a merged tier
  changes a headline number.
- **Instruments and limits.** Use `perf stat`/`perf record`, Valgrind
  memcheck, callgrind or heaptrack where relevant, the heap interposer,
  poison/dec-below-zero traps, and the fd and dir-handle `LD_PRELOAD`
  interposers. State each instrument's limits: memcheck does not see RC
  imbalance that nets to zero; the heap interposer counts `malloc`/`free`
  calls and cannot attribute a leak to a field; fd/dir interposers see libc
  handle calls only; poison does not cover raw libc backing stores; perf
  samples miss phases shorter than the window; the fixed point measures
  correctness only; the ABI probe sees compile-time header values and does
  not exercise libc/kernel runtime behavior. Valgrind and perf availability
  are host conditions recorded in each tier; gates print an explicit skip
  message when an instrument is absent. No quiet-machine timing assertion
  enters shared CI.

### 3.11 Findings disposition

Every carried finding named in the charter baseline that touches this arc,
plus new findings from the baseline inventory:

| finding | source record | disposition for this arc | owner / pointer |
|---|---|---|---|
| `vtFindByTag` cross-type tag collision | `talma_collections/ARC-CLOSURE.md`; c5/c6/c7 records | Carried/open; new modules use ordinary `Option`/`Result`/`Error`/`Stat` shapes and fixtures define root match helpers; no new recursive/immediate tagged type is added without a collision arm | owner compiler/monomorphization tag lookup; pointers `talma_c5`/`talma_c6` anchor arms, `talma_c7/PROPOSAL.md` §1 |
| c1 generic field-accessor direct surface calls | `talma_c1/FREEZE_READINESS.md`; `talma_collections/ARC-CLOSURE.md` | Carried/open; new modules read constructors through pattern matches, not direct generic accessor calls | owner compiler/monomorphization; reproducer in `talma_c1/FREEZE_READINESS.md` |
| c1/c2 heap-data helper parameter and drop-placement behavior | `talma_c1`/`talma_c2/FREEZE_READINESS.md` | Carried/open; new fixtures use alias binds and non-tail let shapes, and each tier verifies `MALLOC == FREE`, `LIVE == 0` | owner compiler/RC ownership tier; reproducer `errCode` `MFL 1 0 1` in `talma_c1/FREEZE_READINESS.md` |
| c3 T18 reuse non-fire on nonrecursive single-variant cells | `talma_c3/FREEZE_READINESS.md` | Carried/open; platform arc claims no T18 reuse for new cells; new data cells follow library shapes | owner compiler/reuse tier; reproducer `talma_c3/test/arr_rebuild.talma` |
| F3 data-without-malloc latent crash and `ptr` field drop rule | `talma_strings/ARC-PROPOSAL.md` §2.3; `talma_collections/ARC-PROPOSAL.md` §2.4 | Carried; designed around: new data modules import `std/os`, whose `malloc` extern deduplicates for F3; `ptr` fields remain unowned; gate checks every new data module's compile | owner compiler/F3 tier; pointers strings proposal §2.3 and collections proposal §2.4 |
| `bufPushDec` i64-min literal defect | `talma_strings/ARC-CLOSURE.md`; `talma_c7/PROPOSAL.md` §7 | Carried; no lexer/literal change; fixtures use ASCII literals and runtime arithmetic/bytes | owner next lexer/literal tier; reproducer in strings closure |
| F1 lexer `errNonAscii` unreachable | strings records; `talma_c7/PROPOSAL.md` §7 | Carried; no lexer change; fixtures use ASCII source literals | owner next lexer/literal tier; reproducer strings proposal §2.1 |
| F2 UTF-8-only byte transport | strings records; `talma_collections/ARC-PROPOSAL.md` §7 | Carried fixture constraint; arbitrary path/argv/name bytes are built with runtime stores, never invalid UTF-8 source literals | owner assembler/lexer tier; reproducer strings proposal §2.2 |
| `stringCopy` API reconciliation | strings closure; `talma_collections/ARC-PROPOSAL.md` §7 | Carried; platform arc adds no String copy API and does not change the boundary copy primitive | owner boundary/API later tier; reproducers `talma_s3/test/u12_trunc.talma`, `talma_s1/test/copy_valid.talma` |
| M9a poison byte-tail fix; M9b poison cost | strings closure; `talma_c7/PROPOSAL.md` §7 | Carried; no runtime prelude/poison change; raw libc backing stores remain outside Talma poison | owner runtime/perf tier; strings closure/s1/s4 pointers |
| G10 fault algebra | strings/stdlib/collections closures | Carried; no compiler cell/type/drop change; inherited G10/V9 fixtures stay green | owner RC/fault-test tier; inherited G10/V9 fixtures |
| prelude-scan conservatism (`formsUseString`/`View`/`S3`/`Fmt`) | strings/stdlib closures; `talma_c7/PROPOSAL.md` §7 | Carried; no new compiler prelude name or builtin; new portable modules use existing surface and `std/os` defns | owner compiler/surface tier; scans at `talma_c7/src/compiler.talma:2555,2591,2629,2661` |
| String-literal Valgrind temporaries | strings closure; collections closure | Carried fixture discipline; platform fixtures bind string literals before calls and use byte buffers | owner compiler/literal temporary tier; reproducers s3 `u2_wrappers`/`u4_decode` |
| noncharacter/normalization/collation policy | strings closure; `talma_collections/ARC-CLOSURE.md` | Carried; platform paths/names are arbitrary non-NUL bytes; no Unicode normalization/collation added | owner item 5/`bjq`/locale tier; reproducer s4 W1/noncharacter records |
| `Stat` allocation cost | stdlib closure; `talma_c7/PROPOSAL.md` §7 | Carried/documented; `std/plat/stat` keeps one 48-byte `Stat` cell per call; phase-2 `bdu` measurement or item 6 decides a non-allocating carrier | owner phase-2 `bdu` or item 6; pointer `talma_m6`/`talma_c7` records |
| single-threaded static scratch (item 6) | stdlib closure; `talma_c7/PROPOSAL.md` §7 | Carried; new boundary owns one shared single-threaded path/stat scratch; item 6 threads must revisit or use caller buffers | owner item 6; pointers m4-m7 records |
| closed-handle UB | stdlib closure; `talma_c7/PROPOSAL.md` §7 | Carried/documented; fixtures use in-range closed fd 999 `EBADF` and do not double-close; no new guarantee | owner item 6/API later; `talma_c7/FREEZE_READINESS.md` |
| `envGetR` pointer lifetime | `talma_c7/PROPOSAL.md` §3.4 | Carried/documented; new `std/plat/env` keeps libc-owned pointer lifetime, does not copy/retain | owner item 6/API later; `talma_c7/PROPOSAL.md` §3.4 |
| `writeAll` zero-progress limit | `talma_c7/PROPOSAL.md` §3.4; collections closure | Carried/documented; `std/plat/io` keeps loop, `EINTR` retry, zero-progress error; no partial byte count added | owner later I/O API tier; `talma_c7/PROPOSAL.md` §3.4 |
| c7 `free` extern return type | `talma_c7/FREEZE_READINESS.md` deviations | Carried/documented; new `std/os` binds `free` with `ptr` return as existing modules do; no `noreturn` binding | owner compiler extern specialization or docs; probe in c7 freeze readiness |
| c7 `exit` in non-tail if value with `i32` first parameter | `talma_c7/PROPOSAL.md` §7 | Carried/open; new portable modules avoid non-tail `exit` in `i32`-first-parameter function values; fixtures use tail helper if needed | owner compiler/emitter/verifier lowering tier; reproducer `talma_c7/PROPOSAL.md` §7 |
| G5 Valgrind host condition; perf record host limit | strings/stdlib closures; `talma_c7/FREEZE_READINESS.md` | Carried host conditions; gates run Valgrind when present and print explicit skip when absent; any perf measurement records refusal/availability | owner CI/host and phase-2 measurement; `talma_c7/FREEZE_READINESS.md` |
| stdlib ARC §10 open item: platform scope beyond 64-bit Linux/glibc and `__errno_location` portability | `talma_stdlib/ARC-PROPOSAL.md` §10 | Resolved in design: `std/os` owns the target errno binding (`__errno_location` on both glibc targets) and all platform facts; second target `linux-glibc-aarch64` selected; further targets need a named need. Implementation staged in o1/o5. | o1 boundary/o5 second target; probe in each tier |
| `-I` second-root contract and later build-driver default-root decision | `talma_collections/ARC-PROPOSAL.md` §3.7/§8; PR #26 review | Settled: old `-I` contract unchanged; new platform roots explicit and composed by driver only under `--target`; inherited default roots unchanged; platform default-root change deferred to reconciliation trigger | owner o5/o6 driver tier; pointers collections proposal §3.7/§8 and §3.1 here |
| new finding: inherited m6/m7 ABI probes pin x86_64 and do not name host/target | baseline inventory `talma_c7/check-step.sh:4432-4473`, `:4795-4837` | Addressed for new layer by o1/o3/o5 probes naming target/host/field/actual/expected; inherited probes left unchanged; arm64 CI job runs platform gate, not inherited x86_64-pinned gate | owner platform tiers o1/o3/o5/o6; pointers §3.4/§3.8 |
| new finding: compiler CLI has no target option, assembler uses host ISA only, `.clif` has no target marker | baseline `talma_c7/src/compiler.talma:10688-10711`, `assembler/src/main.rs:484-529`, `talma_build.sh:76,109,122,134` | Resolved by o5 target selection design (`--target` compiler marker, assembler target lookup, driver host==target check); implementation staged in o5 | owner o5; probes in §3.3/§3.4 |
| new finding: baseline host lacks aarch64/musl cross/emulation toolchain | measured §2.2 | Recorded; no cross/emulated execution claimed; second-target execution settled by native arm64 CI job hypothesis at o6 | owner o6; if runner unavailable, stop and surface |
| new finding: old OS modules duplicate platform facts across five files and scratch sizes | baseline inventory §2.4 | Resolved for new layer by one `std/os` boundary; old modules frozen with reconciliation trigger in §3.1 | owner o1 and later reconciliation tier |

No finding is deleted from any prior arc or tier record.

---

## 4. Open items and triggers

All load-bearing decisions for this arc are settled above. The following are
bounded future items with named owners and triggers:

- **Arm64 runner availability.** Hypothesis: GitHub-hosted `ubuntu-24.04-arm`
  with Rust 1.99.1, host `cc`, glibc, and assembler build works within the
  15-minute timeout. Settled by o6 first green `platform-arm64` job. If the
  runner label or toolchain is unavailable, o6 stops and surfaces the gap
  rather than claiming matrix coverage or substituting emulation.
- **Third target or non-Linux target.** Owner: future proposal. Trigger: a
  named tool requirement with a required platform, workload, toolchain, and
  runner path. Reason: no named need at baseline; Windows, macOS, and musl
  are excluded by §1 and §3.9.
- **Cross-compilation.** Owner: future proposal. Trigger: a named tool build
  workload that cannot use a native target runner. Reason: native-only first
  implementations keep host/target checks and ABI probes verifiable; o5
  fails closed on host != target.
- **Reconciliation and removal of old OS-facing modules.** Owner: later
  gate-permitted tier. Trigger: a tier allowed to update inherited exact list
  strings and policy blocks, or a user-facing default build that must use
  the new layer without explicit `--target`. Reason: old modules are pinned
  by inherited gates.
- **Non-allocating `Stat` carrier and threads/scratch.** Owner: phase-2
  `bdu` measurement or item 6. Trigger: measured need or threads feature;
  reason: item 3/item 6 ownership, carried constraint recorded in §3.11.
- **Compiler target facts beyond marker.** Owner: future compiler tier.
  Trigger: a target where the driver cannot select the correct `std/os` root
  and assembler triple by id, or a compiler pass needs target widths. Reason:
  current compiler only records the id; facts stay under the boundary.
- **Assembler aarch64 `preserve_frame_pointers` question.** Hypothesis: the
  existing `true` setting is valid and sufficient for aarch64 tail calls.
  Settled by o5 assembler/verifier arm on the arm64 host; if it fails, record
  the actual requirement and gate change in o5, not silently in o6.

---

## 5. Closure criteria

The arc closes at `talma_o6` with `talma_platform/ARC-CLOSURE.md`. Closure is
refuted if any tier `talma_o1` through `talma_o6` lacks a gate record, any
inherited gate or the model corpus fails on its host, any old stdlib or
collection hash differs from §2.1, either target ABI probe fails or omits
host/target/field on mismatch, any host/target/unknown fail-closed arm exits
0, the second CI job is absent or fails to prove its runner/toolchain path,
any new-root module hash differs from its frozen value, or any carried or new
finding lacks a disposition. Closure creates no performance claim and no
phase-2 tool baseline; those remain with `bdu`/phase 2 and
`docs/PERFORMANCE_DISCIPLINE.md`.
