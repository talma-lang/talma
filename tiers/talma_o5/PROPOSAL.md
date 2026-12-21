# talma_o5 proposal: target selection and linux-glibc-aarch64 target root

As-built record for the fifth tier of the OS/platform abstraction arc
(`talma_platform/ARC-PROPOSAL.md` §3.1, §3.2, §3.3, §3.4, §3.5, §3.6, §3.7,
§3.8, §3.10, §3.11, §4, §5). Baseline: `main` at
`2e50250b53b7c0fc90ce77c690aab80a1b7345db`, working tree clean. Parent seed:
`talma_o4/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.
Parent compiler source: `talma_o4/src/compiler.talma`, 12153 lines, 626062
bytes, sha256
`f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it.
Load-bearing claims carry a falsifier.

---

## 1. Claim, scope, and compiler decision

`talma_o5` changes the compiler CLI and `.clif` marker emission, adds target
selection to the assembler and the build driver, stages the second target
root `talma_platform/lib/targets/linux-glibc-aarch64/`, stages the host
identifier probe `talma_platform/probe/host_id.c`, extends the assembler gate,
and freezes a new compiler seed `talma_o5/frozen.clif`. The compiler source
uses only existing Talma surface: no new tagged type, no top-level `use` or
`export`, no new prelude name, and no new compiler primitive. The parent
`talma_o4/frozen.clif` compiler compiles the changed source, and the fixed
point converges. `talma_o5` is the only seed-changing tier in the platform
arc; o6 copies the o5 source and seed byte-identically.

Scope as built: `talma_o5/` (`src/compiler.talma`, `frozen.clif`,
`check-step.sh`, `test/`, `measure-scaling.py`, this file,
`FREEZE_READINESS.md`), `talma_platform/lib/targets/linux-glibc-aarch64/`
(three files), `talma_platform/probe/host_id.c`, `assembler/src/main.rs`,
`assembler/check-step.sh`, `assembler/README.md`,
`talma_o5/test/parent/{assembler_main.rs,talma_build.sh}`, `talma_build.sh`,
`.github/workflows/ci.yml` (gate line only), `README.md`, `BENCHMARKS.md`,
and `docs/PERFORMANCE_DISCIPLINE.md`. The aarch64 target values are staged
hypotheses until o6's native arm64 ABI probe settles them; the Linux x86_64
host cannot compile, link, or execute an aarch64 binary.

---

## 2. Baseline and identifier grammar correction

Measured at baseline before changes:

```
$ git rev-parse HEAD
2e50250b53b7c0fc90ce77c690aab80a1b7345db
$ sha256sum talma_o4/frozen.clif talma_o4/src/compiler.talma \
    assembler/src/main.rs talma_build.sh assembler/Cargo.toml assembler/Cargo.lock
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_o4/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_o4/src/compiler.talma
9e9eeb942eb8c0c3f510b60b97fd25054ba096b24c3ea605d8b5b5183f4a5419  assembler/src/main.rs
b9d67eb7f3224fc30202b62946a26f9ac195c675181186c998988c7acb8ea24c  talma_build.sh
20730ec11f107813a7aec64f7639df09ab77a3c31d1dbed38983db68f87e1ec9  assembler/Cargo.toml
aa51839fdcaf0dd02cedfc804dc95745d6ffe6e4b13c7338c71309e9744e3751  assembler/Cargo.lock
```

**Grammar correction.** Arc proposal §3.3 says the target value matches
`[a-z0-9-]+`. That class excludes `_`, so it rejects both settled identifiers
`linux-glibc-x86_64` and `linux-glibc-aarch64`. The settled grammar for
compiler, assembler, and driver is: exactly three nonempty components separated
by single hyphens; every component byte is lowercase ASCII `a-z`, digit
`0-9`, or underscore `_`; no leading or trailing hyphen, no consecutive
hyphens, no dot, slash, backslash, uppercase, space, or NUL. Both canonical
identifiers satisfy the grammar. The compiler validates syntax only and opens
no target files; the assembler maps the two identifiers to triples and fails
closed on unknown or non-host targets; the driver checks the target root and
host probe before compiler invocation. All three tools reject malformed
identifiers nonzero with a diagnostic naming the option or directive and the
rejected identifier.

The §3.3 correction is recorded here because the arc proposal is out of
scope for this tier.

---

## 3. Compiler contract

- File-mode CLI accepts optional `--target <id>` anywhere among file-mode
  arguments, at most once. It rejects missing value, duplicate `--target`,
  empty id, malformed id, and `--target` without a root file nonzero with a
  message naming `--target`.
- Syntactically valid unknown ids are accepted: the compiler carries no
  target table and opens no target files. The assembler and driver reject
  unknown ids.
- With `--target <id>`, emitted `.clif` starts with exactly one line
  `;@target <id>\n` before every `;@data`, `;@externfunc`, and function
  directive. Without `--target`, stdin and file-mode emission are
  byte-identical to the parent compiler for the same source and roots.
- The compiler's own self-compile runs without `--target` and carries no
  marker or target prelude.
- Implementation shape: `mlParseCliArgs` carries `targetP`/`targetL` and
  `seenTarget`; the context record grows from 10 to 12 words with target
  fields at offsets 80/88; `mlValidTarget` validates the grammar bytewise;
  `mlLoadProgram` returns `(forms targetP targetL)`; `main` writes the marker
  with `emitTargetMarker` before `emitProgram`. The marker string lives in
  `clDirTargetSp`. Source stays single-file with no top-level `use`/`export`.

Falsifier: any no-flag byte difference from parent P, any marker on
self-compile, a marker emitted without `--target`, a marker not on line 1 or
emitted more than once, a malformed id accepted, an unknown syntactically
valid id rejected, or a required new prelude name.

---

## 4. Assembler contract

Invocation: `talma_assembler [--target <id>] <input.clif> <output.o>`. The
flag is optional and may appear only in the leading position; any other
argument shape is a nonzero usage error naming `--target`. Duplicate
`--target`, missing value, empty id, and malformed id are errors naming
`--target` and the rejected id where present.

Directive: `;@target <id>` in `.clif` text, at most one line. A second
`;@target` line is an error naming `;@target` and the line number; a malformed
or empty directive id is an error naming `;@target` and the id. If both flag
and directive are present they must match; a mismatch exits nonzero naming
both ids and writes no object. Equal values are accepted.

Table:
`linux-glibc-x86_64` -> `x86_64-unknown-linux-gnu`;
`linux-glibc-aarch64` -> `aarch64-unknown-linux-gnu`, parsed through
`target_lexicon::Triple`. Resolution order: validate id and table membership,
parse the triple, check the triple's architecture and OS against
`Triple::host()`, then call `cranelift_codegen::isa::lookup(triple)`. A
non-host architecture or OS exits nonzero naming the requested id and the
host identifier/triple; a lookup failure exits nonzero naming the target id,
triple, and lookup error; no object is written and a pre-existing output path
is untouched. `cranelift-codegen`'s build enables only the host architecture
through `host-arch`, so a non-host id must fail at the host check rather than
with a generic lookup diagnostic.

Explicit path uses baseline target features, `is_pic=true`,
`preserve_frame_pointers=true`, and the existing `TALMA_ASM_OPT_LEVEL`
behavior. It need not be byte-identical to the default `cranelift_native`
path. Whether aarch64 tail calls need `preserve_frame_pointers=true` remains a
recorded hypothesis for the o6 native arm.

With neither flag nor directive, the assembler keeps
`cranelift_native::builder()`, the two-positional-argument grammar, and
byte-identical object output to the parent assembler for the same unmarked
`.clif`. `assembler/README.md` records the invocation, directive, conflict,
host, failure, and default rules.

Falsifier: default object bytes differ from the parent, parent accepts
`--target` or `;@target`, a conflict/unknown/malformed/non-host case exits 0
or writes an object, or a flag-only and directive-only object differ on the
same input path.

---

## 5. Driver and host probe contract

`talma_platform/probe/host_id.c` compiles with host `cc`, runs, and prints
exactly `linux-glibc-x86_64\n` or `linux-glibc-aarch64\n` from compile-time
markers `__linux__`, `__GLIBC__`, `__x86_64__`, and `__aarch64__`. An
unsupported host prints `UNSUPPORTED_HOST ...` to stderr and exits nonzero;
there is no default id.

`talma_build.sh` accepts optional `--target <id>` anywhere in the argument
list, at most once. Malformed id, empty id, missing option argument, duplicate
`--target`, `--target=<id>` form, and unknown option exit 2 with a diagnostic
naming `--target` or the option and `usage` in stderr, before creating a
temporary directory or output (inherited M8a usage convention).

With `--target <id>`:

1. Check `talma_platform/lib/targets/<id>/target-id` and `std/os.talma`
   exist; read `target-id` and require its single line to equal `<id>`.
   Missing or mismatching files exit 1 naming the target id and the missing
   path or mismatch, before any compile, assemble, or link.
2. Compile and run the host probe with host `cc` in the work directory.
   Probe compile failure, nonzero exit, empty or multi-line output, or
   unsupported host exits 1 naming the probe and the requested target before
   compiler invocation.
3. Require the printed host id to equal the requested target id; mismatch
   exits 1 with `host=<host-id> target=<target-id>` on stderr before compiler
   invocation.
4. Invoke the compiler with `--target <id>` and roots in this exact order:
   `-I talma_platform/lib/targets/<id>`, `-I talma_platform/lib`, user `-I`
   roots in command-line order, `-I talma_collections/lib`, `-I
   talma_stdlib/lib`, then the root file.
5. Invoke the assembler with `--target <id>` before the input and output
   paths.
6. Link with host `cc`; keep `ulimit -v 4000000` on compiler and assembler,
   stage diagnostics (`compile stage failed`, `assemble stage failed`, `link
   stage failed`, `output stage failed`), `TMPDIR` cleanup, atomic output
   install, pre-existing output preservation on failure, and default output
   path `./<basename>.talma`.

With `--target` absent, behavior, root order, diagnostics, and default path
stay the inherited contract; only the usage line gains `[--target <id>]`. The
driver stays POSIX `sh` with all inherited policy tokens and forbidden
constructs. Target errors resolve before compiler existence and invocation;
a host mismatch therefore reports `host=`/`target=` even when
`TALMA_COMPILER` points to a missing path. User `-I` roots come after the
target and platform roots, so a user module cannot shadow `std/os` or
`std/plat/*`; user modules resolve from user `-I` roots in order and
collections/stdlib resolve from their appended roots.

Falsifier: any mismatch exits 0 or omits `host=`/`target=`, a compiler runs
after a target/host error, usage creates temp or output, root order differs
from the stated sequence, default behavior differs from parent, or the
assembler flag is omitted.

---

## 6. `linux-glibc-aarch64` target root and hypothesis table

The target root contains three files: `target-id` (`linux-glibc-aarch64\n`),
`probe/target_abi.c` (same structure and 52 `os*` keys as the x86_64 probe,
marker guards `__linux__`, `__GLIBC__`, `__aarch64__`, `host=linux-glibc-aarch64`,
unsupported branch `UNSUPPORTED_HOST target=linux-glibc-aarch64 ...` exit 1,
no x86_64 marker in the positive branch), and `std/os.talma` (same 72 exports,
14 externs, 2 scratch bytes, 73 defn names/order, and wrapper bodies as
x86_64; `osPathScratch` length equals `osPathMax`, `osStatScratch` length
equals `osStatSize`).

Every staged value below is a **hypothesis** with its source. Native
settlement of every field is owned by o6's native arm64 ABI probe; if a field
differs, o6 records the actual value and updates `std/os` before freeze.
Values equal the x86_64 staged values except `osStatSize`, `osStatOffMode`,
and the 128-byte `osStatScratch`.

| field group | staged value | source | falsifier / settling probe |
|---|---|---|---|
| target id, OS, libc, arch | `linux-glibc-aarch64`; Linux, glibc, aarch64; little endian; 64-bit word/pointer | glibc aarch64 headers and Linux ABI conventions | `host_id.c` and `target_abi.c` markers on native arm64 runner |
| widths/alignments | `long=8`, `int=4`, `ptr=8`, `size_t=8`, `ssize_t=8`, `off_t=8`, `ino_t=8`, `dev_t=8`, `mode_t=4`, `time_t=8`; natural alignments equal sizes | glibc aarch64 headers (LP64) | `sizeof`/`_Alignof` in `target_abi.c` |
| `struct stat` | `osStatSize=128`, `osStatOffDev=0`, `osStatOffIno=8`, `osStatOffMode=16`, `osStatOffSize=48`, `osStatOffBlksize=56`, `osStatOffBlocks=64` | glibc aarch64 headers; Linux asm-generic stat layout hypothesis | `sizeof`/`offsetof` in `target_abi.c`; the x86_64 `osStatOffMode=24` is not portable |
| `struct dirent` | `osDirentSize=280`, `osDirentOffType=18`, `osDirentOffName=19`, `NAME_MAX=255` | glibc aarch64 headers | `target_abi.c` |
| limits | `osPathMax=4096`, `osNameMax=255`, `osPipeBuf=4096`; `osPageSize=4096` | glibc aarch64 headers and Linux limits; page size from kernel page size (64K-page arm64 kernels exist) | `osPageSize=4096` is explicitly a hypothesis that a 64K-page arm64 kernel can fail; probe compares actual `sysconf(_SC_PAGESIZE)` |
| errno/flags/mode/types | `osErrnoIntr=4`, `osErrnoNoEnt=2`, `osErrnoBadFd=9`, `osErrnoAcces=13`, `osErrnoEio=5`; `O_*` 0/1/2/64/512/1024; `osMode0644=420`; `S_IF*` 61440/16384/32768/40960; `DT_*` 0/4/8/10 | Linux asm-generic values and glibc headers | `target_abi.c` |
| toolchain and execution | native arm64 runner and aarch64 execution | o6 GitHub-hosted arm64 runner hypothesis | o6 CI matrix first green arm64 job; if unavailable, o6 stops |

The gate keeps no second hand-maintained expected-value table for the ABI
probe. O5a compares structure against the x86_64 module (exports, externs,
bytes names, defn order, wrapper bodies after stripping constant values and
scratch literals, and constants differing only at `osStatSize` and
`osStatOffMode`). Field truth is compared only by the C probe against the
Talma probe on a matching host in o6. The aarch64 execution hypothesis is
owned by o6; this host has no aarch64 compiler or emulator.

---

## 7. Inherited gate adaptations

`talma_o5/check-step.sh` copies `talma_o4/check-step.sh` with `SRC` set to
`talma_o5/src/compiler.talma`, `PARENT_FROZEN` set to
`talma_o4/frozen.clif`, the header/echo, the steps (1)-(8)/(5) tier labels,
and the informational tier labels updated (the O2d/O3d/O4d "five-file"/
"seven-file"/"eight-file" count text now says twelve-file, with no assertion
text changes).

Inherited list lines extended (14 total):

- Eight `NEWFILES` lines (O1a, O1d, O2a, O2d, O3a, O3d, O4a, O4d) to the
  twelve-file string:
  `talma_platform/lib/std/plat/dir.talma talma_platform/lib/std/plat/env.talma talma_platform/lib/std/plat/fallible.talma talma_platform/lib/std/plat/io.talma talma_platform/lib/std/plat/stat.talma talma_platform/lib/targets/linux-glibc-aarch64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-aarch64/std/os.talma talma_platform/lib/targets/linux-glibc-aarch64/target-id talma_platform/lib/targets/linux-glibc-x86_64/probe/target_abi.c talma_platform/lib/targets/linux-glibc-x86_64/std/os.talma talma_platform/lib/targets/linux-glibc-x86_64/target-id `
- Six target-list lines (O1a, O1d, O3a, O3d, O4a, O4d) to
  `linux-glibc-aarch64 linux-glibc-x86_64 `.

Seed retargeting (37 lines total):

- 19 `cmp ... "$SCRATCH/clif_B"` frozen-seed comparisons (M1i, M2c, M3c,
  M4e, M5c, M6c, M7c, M8c, C1d-C7d, O1d-O4d) now compare
  `$ROOT/talma_o5/frozen.clif` against converged B emit.
- 18 self-reproduction comparisons (M2c-M8c, C1d-C7d, O1d-O4d) now compare
  `$SCRATCH/<tier>_self.clif` against `$ROOT/talma_o5/frozen.clif`.

The 25 `clif_A == clif_B` comparisons remain unchanged and are expected equal
because no-flag emission is unchanged. No other inherited assertion, hash
list, old-root list, policy block, or model-corpus call changes. The exact
list and retarget lines are recorded in `FREEZE_READINESS.md`.

---

## 8. Gate plan, fixtures, and scan order

O5a covers the platform root set and 13 pinned files, the aarch64 static
contract, hypothesis doc tokens, compiler marker line/order/placement, no-flag
byte identity on plain and platform fixtures (file mode and stdin), malformed/
empty/missing/duplicate/no-root CLI errors, unknown valid id acceptance,
parent before-failing, compile-only aarch64 symbols and x86_64 host rejection,
marker fire-on-fault, and the carried o4 `errno_opencreate` arm. O5b builds
the parent assembler from the snapshot `talma_o5/test/parent/assembler_main.rs`
in scratch with the current manifest/lock, checks snapshot hash, default
byte-identical objects, parent before-failing, positive flag/directive/equal
arms, the failure matrix, and a table-swap fire-on-fault mutant. O5c checks
the host probe positive and unsupported mutation, parent driver
before-failing, real driver positive/default path/space paths/shadowing/-I
order, spy compiler/assembler argument order, compile/assemble/unknown/usage/
host-mismatch failure arms, five minirepo target/probe failures, and three
driver fire-on-fault copies (break host check, break root order, drop
assembler `--target`). O5d checks source/seed difference, fixed point, new
seed size/hash, self-reproduction, no top-level use/export, pinned hashes,
documentation tokens, README/BENCHMARKS/PERFORMANCE links, and the CI gate
line.

Fixtures under `talma_o5/test/`: `plain.talma` (no modules, marker and
byte-identity arms), `platform.talma` (imports `std/os`,
`std/plat/{io,env,stat,dir,fallible}`, `std/option`, `std/result`,
`std/error`; concrete `errCode`/`resI64` helpers; drop-friendly non-tail let
shapes; writes `o5 platform ok\n`), and `usermod/{main.talma,lib/m.talma}`
(user module order and `-I` shadowing arms). Fixtures avoid new tagged types,
new prelude names, hardcoded platform numbers, and non-tail `exit` in
`i32`-first-parameter function values. Hashes are recorded in
`FREEZE_READINESS.md`.

---

## 9. Derived complexity and allocation

Derived from the source edits and module shapes; no timing claim is made.

| item | derived complexity and allocation | falsifier |
|---|---|---|
| target id validation | O(len) byte scan in compiler, assembler, and shell loop; no allocation in compiler/assembler (slice/string only); driver loops over identifiers | any parse branch beyond linear scan or hidden default id |
| compiler marker emission | O(1) writes before program emit; no extra allocation beyond existing CodeWriter buffer; `mlCtxNew` 10 -> 12 words (two extra i64 slots per compile context) | marker allocation per directive, or no buffer change |
| assembler directive scan | O(lines) scan added before existing directive scan; table lookup O(1); `Triple` parse/lookup only in explicit path | extra pass beyond linear lines or table lookup |
| assembler ISA path | default path unchanged; explicit path adds table/parse/host-check/lookup; flags built once | default object bytes change, or lookup before host check |
| driver target path | constant number of file checks, one host probe compile/run, one extra subshell assembly branch; target root/check order is linear in arguments | compiler invocation before target checks, or temporary directory on usage error |
| aarch64 `std/os` | same 72 exports/14 externs/2 scratch/73 defns as x86_64; constant values differ only at two fields and 128-byte stat scratch | any structural difference or third constant difference |
| fixtures | no new tagged types; platform fixture calls existing wrappers and matches through concrete helpers; user fixture is two tiny modules | new prelude name or hardcoded platform number in fixtures |

---

## 10. Measurement statement

`talma_o5` makes no performance claim. Existing benchmarks and benchmark
fixtures were not rerun, and `BENCHMARKS.md` historical numbers are
unchanged. `talma_o5/measure-scaling.py` records compile-time wall times on
one host at single-file sizes 250/500/1000 defns and module sets K=10/20/40
with 25 defns each, passing `--target linux-glibc-x86_64` in file mode, one
warm-up then N=9 runs per fixture under `ulimit -v 4000000` and a 60 s
timeout, with min/median/max/variance/stdev, CLIF bytes/sha256, host, commands,
caps, and instrument limits. No timing value is gated. The scaling table and
gate wall time are recorded in `FREEZE_READINESS.md`.

---

## 11. Findings disposition and deviations

- **Identifier grammar correction** (new o5 finding): §3.3's `[a-z0-9-]+`
  excludes `_`, so the settled grammar allows underscore in three
  `<os>-<libc>-<arch>` components. Applied consistently in all three tools and
  recorded in §2.
- **Compiler carries no target table** (o5 finding): syntactically valid
  unknown ids are accepted by the compiler and rejected by the assembler and
  driver. Falsifier: compiler checks membership or opens a target file.
- **Explicit baseline ISA versus default native path** (o5 finding): the
  explicit `isa::lookup` path uses baseline target features and is not
  required to match the default `cranelift_native` bytes; only the default
  path is byte-identical to the parent assembler.
- **Host-arch-only lookup** (o5 finding): the crate enables only the host
  architecture through `host-arch`; non-host ids fail at the host check
  before `isa::lookup`, with a message naming the target id and host.
- **`osPageSize` 64K-page risk owned by o6** (hypothesis): staged
  `osPageSize=4096` can fail on a 64K-page arm64 kernel; o6's native ABI
  probe settles the actual page size and updates `std/os` before freeze.
- **Aarch64 execution hypothesis owned by o6** (hypothesis): no aarch64
  compiler or emulator is present on the x86_64 baseline host; aarch64
  compile-only structure is checked in O5a, while native execution and ABI
  field truth are o6's native arm64 probe.
- **Parent snapshot duplication** (o5 record): the assembler and driver
  parent snapshots are committed under `talma_o5/test/parent/` with pinned
  hashes so before-failing and default byte-identity arms remain reproducible
  if the parent files move later.
- **Parent assembler scratch build time** (measured): building the parent and
  mutant assemblers in scratch with the shared cargo target directory takes
  time recorded in `FREEZE_READINESS.md`; the gate stays below the 15-minute
  CI timeout.
- **`errno_opencreate` closed** (carried o4 nit): the new `openCreateR`
  errno-capture fault arm is added in O5a via the inherited
  `o4_expect_fail` helper and fires.
- **Old/new OS duplication unchanged** (carried): old `std/io`, `std/env`,
  `std/stat`, `std/dir`, `std/sys`, `std/fallible` and old collections stay
  byte-identical; reconciliation remains a later tier decision.
- **Carried c1-c7/o1-o4 findings** remain as recorded in their records; o5
  changes no old module, adds no tagged type, keeps the single-threaded
  boundary scratch, and makes no reuse or performance claim.
- **Deferrals**: no CI matrix, `check-platform.sh`, or `ARC-CLOSURE.md` (o6),
  no aarch64 native settlement (o6), no performance benchmark rerun.
