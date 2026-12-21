# talma_m8 proposal: build driver `talma_build.sh` and item 2 closure

As-built record for the final tier of the phase 1 item 2 arc
(`talma_stdlib/ARC-PROPOSAL.md` §7 m8 row). Baseline: `main` at
`28200fb0fffa4ebf71583bfa812174d60cf7c04a`, working tree clean. Parent seed:
`talma_m7/frozen.clif`, 1104842 bytes, sha256
`390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`.

Evidence labels: **measured** names command, conditions, and output;
**derived** names premises and step; **hypothesis** names the settling
observation. Load-bearing claims state a falsifier.

---

## 1. Claim, scope, and compiler decision

`talma_m8` adds the executable POSIX shell build driver `talma_build.sh`,
driver fixtures, gate M8a-M8c, and the item 2 closure record
`talma_stdlib/ARC-CLOSURE.md`. It is a driver/documentation tier: the compiler
source and frozen seed remain byte-identical to m7
(`talma_m8/src/compiler.talma` 12153 lines sha256 `f0b7c6ac...`;
`talma_m8/frozen.clif` 1104842 bytes sha256 `390b27a0...`). No builtin,
type, cell, prelude, drop, loader, emitter, stdlib module, assembler, linker,
or prior-tier change is made.

**Compiler decision.** The m7 seed already provides the compiler file/module
CLI, repeated `-I` roots in command order, compiler diagnostics on stderr,
and the link-failure mechanism (`extern "m8_link_missing_symbol"` compiles
and assembles, then `cc` fails with `undefined reference`). The driver adds
shell-level orchestration only. Falsifier: a required driver scenario needs a
compiler or assembler change; none observed. The parent m7 tree has no
`talma_build.sh`, so the driver acceptance test fails before this tier
because the command does not exist; the parent compiler can already build
the app fixture directly.

**Scope.** Create `talma_build.sh` (executable), `talma_m8/src/compiler.talma`,
`talma_m8/frozen.clif`, `talma_m8/check-step.sh`, `talma_m8/PROPOSAL.md`,
`talma_m8/FREEZE_READINESS.md`, fixtures under `talma_m8/test/`, and
`talma_stdlib/ARC-CLOSURE.md`. Modify only `README.md`, `BENCHMARKS.md`,
`docs/PERFORMANCE_DISCIPLINE.md:132`, and `.github/workflows/ci.yml:17`.
**Out of scope:** compiler/stdlib/assembler/linker changes, automatic compiler
build, parent-directory creation for output, process spawning in Talma,
new subsystem, prior-tier edits, `ARC-PROPOSAL.md` edits, `RESULTS.md`,
benchmark runs.

---

## 2. Baseline verification

Commands and outputs recorded in `talma_m8/FREEZE_READINESS.md`:
`main` HEAD `28200fb0fffa4ebf71583bfa812174d60cf7c04a`, clean tree;
`talma_m7/frozen.clif` 1104842 bytes / `390b27a0...`; `talma_m7/src/compiler.talma`
12153 lines / `f0b7c6ac...`; `.github/workflows/ci.yml:17` ran m7 gate;
`talma_stdlib/lib/std/` contained exactly `args.talma`, `bytes.talma`,
`dir.talma`, `env.talma`, `io.talma`, `path.talma`, `stat.talma`,
`sys.talma`; `talma_m8/`, root `talma_build.sh`, and
`talma_stdlib/ARC-CLOSURE.md` were absent. Baseline `bash
talma_m7/check-step.sh` was reported green at exit 0 with final line
`all checks passed (.clif size: 1104842 bytes)`. Host measured:
`Linux 7.3.8-378.current x86_64`, glibc `ldd (Solus) 2.44`, uid 1000,
umask 0022, `/bin/sh -> bash`, `cc (Solus) 15.2.1 20260604`, scratch
filesystem `tmpfs`.

---

## 3. Driver contract as built (`talma_build.sh`)

`talma_build.sh` is 167 lines / 4152 bytes, mode 755, sha256
`b9d67eb7f3224fc30202b62946a26f9ac195c675181186c998988c7acb8ea24c`,
first line `#!/bin/sh`, `sh -n` clean. It uses only POSIX shell features:
quoted expansions, `set -u`, functions with the `name() {` form, `case`,
`set --`, `ulimit -v 4000000`, `mktemp -d`, `trap`, `rm -rf`. No Bash arrays,
`[[`, `function` keyword, `declare`, or `eval`. All tool invocations run in
the caller's current directory; the only `cd` is `REPO=$(cd "$(dirname "$0")
&& pwd)` for script-root resolution.

**Invocation and parsing.** `./talma_build.sh <root.talma> [-I <module-root>]...
[-o <output>]`. Exactly one positional root; options may appear before or
after it; any other argument beginning with `-` is an unknown option.
`-I <dir>` is repeatable, non-empty, order-preserved. `-o <path>` is once,
non-empty; duplicate `-o` is usage error. Usage errors (no root, extra
positional, unknown option, missing `-I`/`-o` argument, empty `-I`/`-o`
value, duplicate `-o`, empty root) print `talma_build.sh: usage: ...` to
stderr, exit 2, start no build, touch no output, and create no temp directory.
User `-I` roots are stored in a newline-delimited list during parsing and
split only with `IFS` set to newline and globbing disabled, preserving spaces
and shell metacharacters; paths with newlines are documented as untested.

**Defaults and paths.** Default output is `./<root-stem>` in caller cwd;
`<root-stem>` is `basename "$ROOT" .talma` (one trailing `.talma` removed).
Default module root is `$REPO/talma_stdlib/lib`, resolved from the script's
repository root independent of caller cwd. User `-I` roots are passed to the
compiler in command-line order, then `-I "$REPO/talma_stdlib/lib"`, then the
root file; the driver does not pass the root directory itself. Relative
root/`-I`/`-o` paths stay relative to caller cwd.

**Tools and cap.** Compiler is `TALMA_COMPILER` when set and non-empty,
otherwise `$REPO/M8`; missing/non-executable is compile stage failure exit 1
with path in stderr. Assembler is
`$REPO/assembler/target/release/talma_assembler`; missing/non-executable is
assemble stage failure exit 1 naming path. Linker is `cc` from `PATH`; missing
or exec failure is link stage failure exit 1. Compiler and assembler run in a
subshell after `ulimit -v 4000000`; linker is uncapped. The literal
`ulimit -v 4000000` appears twice.

**Temp and cleanup.** Work directory is created with
`mktemp -d "${TMPDIR:-/tmp}/talma-build.XXXXXX"`; failure exits 1 with output
stage diagnostic. `cleanup` traps `EXIT`, and `HUP INT TERM` trap cleanup +
exit 1; guard variables `WORK=` and `INSTALL_TMP=` with `${VAR:-}` so `set -u`
is safe and empty paths are never removed. All intermediates (`out.clif`,
`out.o`, `prog`) live in the work directory; cleanup removes work and any
pending install temp on success and every failure path.

**Stages and exit codes.**
- Compile: run compiler with user roots then default root then root file,
  stdout to `$WORK/out.clif`, compiler stderr preserved. Nonzero prints
  `talma_build.sh: compile stage failed: <compiler> (status <rc>)` and exits
  1; no later stage runs.
- Assemble: run assembler `$WORK/out.clif` `$WORK/out.o`; nonzero prints
  `talma_build.sh: assemble stage failed: <assembler> (status <rc>)`, preserves
  stderr, exits 1.
- Link: `cc -o "$WORK/prog" "$WORK/out.o"`; nonzero prints
  `talma_build.sh: link stage failed: cc (status <rc>)`, preserves linker
  stderr, exits 1.
- Output/install: runs only after all three stages exit 0. Rejects empty
  target, target ending in `/`, existing directory, or missing parent
  directory with `talma_build.sh: output stage failed: ...` naming target and
  exit 1. Installs atomically within target directory: hidden temp via
  `mktemp "$OUT_PARENT/.talma-build-install.XXXXXX"`, `cp -p "$WORK/prog"`
  preserving executable mode, `mv -f` over target; install temp removed on
  failure. Pre-existing output remains unchanged in content and mode on all
  failures before/during install; no partial output or hidden temp remains on
  failure.
- Exit codes: 0 success; 1 compile/assemble/link/output or missing tool; 2
  usage. Success prints nothing to stdout and no diagnostics.
- Documented out-of-scope: no automatic compiler build, no output-parent
  creation, paths containing newlines untested.

---

## 4. Fixtures under `talma_m8/test/`

No generated binaries are committed.

- `app/main.talma` (45 lines): imports `std/path`, `std/io`, `std/stat`,
  `std/dir`, `std/sys`, and local `m8helper`; creates `m8data` with `hello`
  via `openCreate`/`writeAll`/`closeFd`, reads back and checks bytes/EOF,
  calls `statPath` checking `Stat` in a non-tail let-value pattern (status 0,
  size 5, reg, not dir/link, blocks >=0), opens `.` and scans for the created
  entry via `dirNextInto` (raw bytes/name match, closes handle), checks
  `pathJoin` `"a/"`+`"./b"` -> `"a/./b"` and `pathNormalize` -> `"a/b"` with
  exact bytes/length/sentinels (inputs/outputs distinct), calls
  `m8HelperValue` == 42, writes exactly `m8 app ok\n` to stdout via
  `writeAll`, exits 0 only on all checks. No String data, tuples, lambdas, or
  invalid UTF-8 source literal.
- `lib/m8helper.talma` (2 lines): exports `m8HelperValue () i64` returning 42.
- `inc_a/shadow.talma` (2 lines) and `inc_b/shadow.talma` (2 lines): same
  module identity `shadow`, returning 17 and 29.
- `order_app/main.talma` (8 lines): imports `std/io` and `shadow`; exits 0
  only when `shadowValue` is 17.
- `fail_missing.talma` (2 lines): `(use "m8missing")`.
- `fail_syntax.talma` (2 lines): malformed `(let x)` form (parse wrong arity).
- `fail_undefined.talma` (2 lines): calls undefined `m8NoSuchFunction`.
- `fail_link.talma` (4 lines): declares and calls extern
  `m8_link_missing_symbol`; compile/assemble succeed, `cc` fails link.

---

## 5. Gate plan M8a-M8c

`talma_m8/check-step.sh` copies `talma_m7/check-step.sh` with only header,
seed-path, and parent/child label adaptations through M7b; historical
M3c/M4e/M5c/M6c/M7c identity/policy blocks remain byte-for-byte unchanged,
including the inherited M7a d_type Python conditional dot/dotdot lines. All
inherited fixtures, assertions, caps, timeouts, thresholds, ancestors, and
model corpus calls remain unchanged. M8a-M8c append before final size line.

- **M8a:** executable/sh -n; parent m7 lacks `talma_build.sh`, parent P
  builds app directly exit 0 exact output; positive acceptance from fresh
  hermetic cwd/TMPDIR with empty stdout/stderr/executable output/run exact
  output; default output/relative paths and space-containing root stem; space
  paths (`-I`, output directory/name, default output); default stdlib with no
  stdlib `-I` outside repo; default compiler mini-repo with copied script,
  `$SCRATCH/B` as M8, assembler symlink, stdlib symlink, `TALMA_COMPILER`
  unset; `-I` order inc_a-before-inc_b exit 0 vs reversed program nonzero;
  TMPDIR cleanup and no hidden temp; overwrite pre-existing output; failure
  matrix (missing module, syntax, undefined function, linker failure, fake
  assembler failure mini-repo, missing compiler, output missing parent,
  existing directory output, eight usage errors) with exit/stderr/stdout,
  TMPDIR empty, output preservation, no hidden temps; driver policy check.
- **M8b:** copied driver faults with match-nonempty sed and contract failure:
  drop user `-I` forwarding; drop default stdlib root; ignore compiler exit
  status; break cleanup (work dir survives in TMPDIR, dead-fault check,
  cleanup only inside scratch TMPDIR); policy fault removing `ulimit -v
  4000000`; syntax fault breaking `sh -n`.
- **M8c:** m8/m7 source/frozen identity; gate (5)/(8), 24c/24d/24e, size/hash,
  zero prelude, self-reproduction, byte-check faults; stdlib exactly eight
  modules; `ARC-CLOSURE.md` policy tokens `talma_m1`..`talma_m8`,
  `item 2 is closed`, `remaining objectives`, `findings disposition` with
  match-nonempty token-removal fault; driver policy and syntax/policy faults
  repeated under policy section.

---

## 6. Host assumptions, derived complexity, and instruments

Host scope is Linux x86_64 with glibc, POSIX `sh`, `mktemp`, `cc`, assembler
and compiler; host measured in `FREEZE_READINESS.md`. Driver derived
complexity is O(tool invocations + compiler/assembler/linker time) shell work
plus linear work over path/argument lists; it emits no runtime code and adds
no performance claim. Instruments are shell-level acceptance, failure, and
fault arms only; no heap/valgrind/performance obligation for the driver
itself; inherited tier heap/valgrind/dir instruments remain green. No
`talma_m8/RESULTS.md`.

---

## 7. Deviations and follow-on work

**Deviations/limitations:** the m7 compiler's unknown-function diagnostic is
`tier11: <line>:<col>: unknown function` and omits the identifier; the
failure matrix checks compile-stage failure plus the `unknown function`
diagnostic and source location, and records the omission as a tracked finding
rather than editing the compiler. Driver stores `-I` roots newline-delimited
for POSIX portability; spaces/metacharacters are preserved and newline paths
are documented untested. No API or gate assertion weakening otherwise.

**Follow-on work:** phase 1 item 2 closes at `talma_m8/frozen.clif`.
Follow-on work is recorded in `docs/TOOL_LANGUAGE_PLAN.md` and
`talma_stdlib/ARC-CLOSURE.md`.
