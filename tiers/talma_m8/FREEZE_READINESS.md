# talma_m8 freeze-readiness: build driver and item 2 closure

Built, self-hosting, gates green from the `talma_m7` seed, with all inherited
gates and the model corpus green. This is the as-built record for
`talma_m8/PROPOSAL.md`, the m8 row of `talma_stdlib/ARC-PROPOSAL.md` §7, and
`talma_stdlib/ARC-CLOSURE.md`. Phase 1 item 2 is closed at `talma_m8`.

- Source: `talma_m8/src/compiler.talma`, 12153 lines, sha256
  `f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f`,
  byte-identical to `talma_m7/src/compiler.talma`.
- Parent/frozen seed: `talma_m8/frozen.clif`, 1104842 bytes, sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`,
  byte-identical to `talma_m7/frozen.clif`.
- Gate command: `bash talma_m8/check-step.sh` exits 0 with final line
  `all checks passed (.clif size: 1104842 bytes)`; its model corpus line is
  `(s1-model) talma_strings/model/run.sh: exit 0, six PASS, three rule-drops caught ok`.
- Driver: `talma_build.sh`, 167 lines, 4152 bytes, mode `755`, sha256
  `b9d67eb7f3224fc30202b62946a26f9ac195c675181186c998988c7acb8ea24c`.
- Closure: `talma_stdlib/ARC-CLOSURE.md`, 164 lines, 14336 bytes, sha256
  `c341d98b00cfcc0d91549bfc216b36594cb5a7789f0fc2aff2cb1ad2c143be36`.
- Gate: `talma_m8/check-step.sh`, 5903 lines, 327617 bytes, mode `755`, sha256
  `346b3b6fee46e91541a33ef295f3d7c7af5a5bccb75cdc76d62ce5bb60b4de92`.
- Records: `talma_m8/PROPOSAL.md` (234 lines, 13004 bytes).
- Fixtures (all committed, no binaries): `app/main.talma` (45 lines, 3227
  bytes, sha256 `53b59ba3...`); `lib/m8helper.talma` (2, 54,
  `abff0f3a...`); `inc_a/shadow.talma` (2, 50, `863a2b27...`);
  `inc_b/shadow.talma` (2, 50, `ab0548c3...`); `order_app/main.talma` (8, 177,
  `b2061a4b...`); `fail_missing.talma` (2, 39, `a390925f...`);
  `fail_syntax.talma` (2, 29, `8aaec84a...`); `fail_undefined.talma` (2, 42,
  `c1b0c33a...`); `fail_link.talma` (4, 130, `869b6cf9...`).
- Host: `uname -srm` = `Linux 7.3.8-378.current x86_64`; `ldd --version` =
  `ldd (Solus) 2.44` (glibc); `id -u` = `1000`; `umask` = `0022`;
  `/bin/sh -> bash`; `cc (Solus) 15.2.1 20260604`; scratch filesystem `tmpfs`.

## Baseline verification

```
$ git rev-parse HEAD
28200fb0fffa4ebf71583bfa812174d60cf7c04a
$ git status --short
(no output)
$ wc -c talma_m7/frozen.clif
1104842 talma_m7/frozen.clif
$ sha256sum talma_m7/frozen.clif talma_m7/src/compiler.talma
390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c  talma_m7/frozen.clif
f0b7c6acfb2b134f7b505bd9ba537f3c7e1a70fbf46824e64680e860a3aaee0f  talma_m7/src/compiler.talma
$ sed -n '17p' .github/workflows/ci.yml
      - run: bash talma_m7/check-step.sh
$ ls talma_stdlib/lib/std
args.talma bytes.talma dir.talma env.talma io.talma path.talma stat.talma sys.talma
$ ls talma_m8 talma_build.sh talma_stdlib/ARC-CLOSURE.md
ls: cannot access 'talma_m8': No such file or directory
ls: cannot access 'talma_build.sh': No such file or directory
ls: cannot access 'talma_stdlib/ARC-CLOSURE.md': No such file or directory
```

Baseline `bash talma_m7/check-step.sh` was independently verified green:
exit 0, `all checks passed (.clif size: 1104842 bytes)`. Baseline probes at the
m7 seed verified `fail_link.talma` compiles/assembles exit 0 and fails at `cc`
with `undefined reference to m8_link_missing_symbol`, and the compiler accepts
repeated `-I` roots after the root file's directory.

## Driver contract summary and policy

`talma_build.sh` is POSIX `sh` (`#!/bin/sh`, `sh -n` clean, mode 755) with no
Bash arrays, `[[`, `function` keyword, `declare `, or `eval`; every expansion
is quoted. Parsing accepts one root and options before/after it, repeatable
non-empty `-I` in order, one optional non-empty `-o`; usage errors print
`talma_build.sh: usage: ...`, exit 2, start no build, create no temp or
output. Default output is `./<root-stem>` (one trailing `.talma` removed);
default stdlib root is script-relative `$REPO/talma_stdlib/lib`. User roots
are stored newline-delimited and split under `IFS` newline with globbing off
after parse, then passed as `-I` roots in order followed by default root and
root file; spaces and shell metacharacters are preserved; newline paths are
untested. Compiler is `TALMA_COMPILER` if non-empty else `$REPO/M8`; assembler
is `$REPO/assembler/target/release/talma_assembler`; linker is `cc` from PATH.
Compiler and assembler run in subshells with `ulimit -v 4000000`. Work dir is
`mktemp -d "${TMPDIR:-/tmp}/talma-build.XXXXXX"`; traps for `EXIT` and
`HUP INT TERM` run guarded cleanup (`WORK`, `INSTALL_TMP`) with `rm -rf` only
when non-empty. Stages are compile (stdout to `out.clif`, stderr preserved),
assemble (`out.clif` -> `out.o`), link (`cc -o prog out.o`), and output install
(reject empty/ends-`/`/existing directory/missing parent; hidden `mktemp` in
target directory; `cp -p`; `mv -f`; cleanup on failure). Exit codes: 0 success,
1 stage/tool/output failure, 2 usage. Success emits nothing.

Policy check verifies executable, `#!/bin/sh`, `sh -n`, required tokens
`ulimit -v 4000000`, `mktemp -d`, `trap`, `rm -rf`, `TMPDIR`,
`TALMA_COMPILER`, `M8`, `assembler/target/release/talma_assembler`,
`talma_stdlib/lib`, `cc`, and forbids `#!/bin/bash`, `[[`, `function `,
`declare `.

## M8a evidence

- `[ -x talma_build.sh ]`, `sh -n` clean; `[ ! -e talma_m7/talma_build.sh ]`
  passed. Parent evidence: m7 has no driver, so driver acceptance fails before
  the tier because the command does not exist; the parent compiler P still
  builds `app/main.talma` directly with `-I talma_m8/test/lib -I
  talma_stdlib/lib`, assembles, links, and runs exit 0 exact output
  `m8 app ok`. Honest note: the parent has no runnable driver test, only the
  direct-build baseline.
- Positive acceptance with `TALMA_COMPILER=$SCRATCH/B`, fresh cwd/TMPDIR,
  `-I talma_m8/test/lib -o out/app1`: driver exit 0, stdout empty, stderr
  empty, output executable; fresh-cwd run exit 0 exact `m8 app ok`; TMPDIR
  empty and no `.talma-build*` in output directory.
- Default output/relative paths: copy app/lib to scratch, run from copy app
  directory with relative `main.talma -I ../lib`; `./main` executable, exit 0,
  run exact output. Root stem `my app.talma` produced `./my app` executable
  and exact output.
- Space-safe paths: workspace with spaces in root path, `-I` root, output
  directory and filename built with `-o "../out dir/out prog"` exit 0, output
  executable, run exact; default output in cwd with spaces produced `./main`
  exit 0 and exact; TMPDIR empty and no hidden temps.
- Default stdlib: all app builds above import `std/path`/`io`/`stat`/`dir`
  with no stdlib `-I`, proving default script-relative `talma_stdlib/lib`
  resolution including outside the repository.
- Default compiler mini-repo: `$SCRATCH/m8a/m8repo` has copied executable
  driver, copied `$SCRATCH/B` as `M8`, assembler symlink, `talma_stdlib`
  symlink; with `TALMA_COMPILER` unset it builds app exit 0, output exact
  `m8 app ok`, TMPDIR empty.
- `-I` order: inc_a-before-inc_b built exit 0 and program exit 0;
  inc_b-before-inc_a built exit 0 and program exited nonzero.
- TMPDIR cleanup success and overwrite: dedicated empty TMPDIR remained empty
  and no hidden temp; pre-existing output content `old output content` mode
  600 replaced by executable program that ran exact `m8 app ok`.
- Failure matrix all observed with stdout empty, TMPDIR empty, no hidden temp,
  pre-existing output content/mode unchanged where passed:
  - missing module `fail_missing`: exit 1; stderr contains `compile stage
    failed`, compiler path `$SCRATCH/B`, `module not found`, `m8missing`.
  - syntax `fail_syntax`: exit 1; stderr contains `compile stage failed`,
    `tier11:` and `(let <name> <value> <body>) -- wrong arity`.
  - undefined function `fail_undefined`: exit 1; stderr contains `compile
    stage failed`, `tier11:` and `unknown function` (m7 compiler does not
    include identifier; tracked finding).
  - linker `fail_link`: exit 1; stderr contains `link stage failed`, `cc`,
    `undefined reference`, `m8_link_missing_symbol`; output preserved.
  - assemble fake mini-repo: exit 1; stderr contains `assemble stage failed`,
    `talma_assembler`, and `unique-fake-assembler-diagnostic-m8`; output
    preserved.
  - missing compiler: `TALMA_COMPILER=$SCRATCH/m8a/no_such_compiler`, exit 1;
    stderr contains `compile stage failed` and path; no default `./main`;
    TMPDIR empty.
  - output missing parent `$SCRATCH/m8a/no_such_parent/out`: exit 1; stderr
    contains `output stage failed` and target path; parent not created; TMPDIR
    empty. Existing directory target `$SCRATCH/m8a/outdir`: exit 1; stderr
    contains `output stage failed` and path; directory intact; TMPDIR empty.
  - usage: no args, unknown `-Z`, missing `-I`, missing `-o`, duplicate `-o`,
    two positionals, empty `-I ""`, empty `-o ""` each exited 2 with stdout
    empty, stderr containing `usage`, no `./main`, TMPDIR empty, and pre-existing
    `$M8A/uspre` content `KEEP`/mode 600 unchanged.

## M8b fault outcomes

All copied driver faults verified `cmp -s` differs nonempty; copies lived in
scratch mini-repos with M8/assembler/stdlib resolution working.

- `drop_user_i` (`I_LIST` stops adding `-I`): local-module app driver exit 1,
  no output created; TMPDIR empty.
- `drop_default_i` (remove default stdlib roots from compiler args): std-import
  app driver exit 1, no output; TMPDIR empty.
- `ignore_compile` (compile status check inverted): `fail_missing` driver exit
  1 but compile-stage diagnostic contract broken (no `compile stage failed`);
  TMPDIR empty.
- `break_cleanup` (trap cleanup no longer `rm -rf "$WORK"`): successful app
  build exit 0 and TMPDIR contained leftover work dir(s)
  `.../m8b/break_cleanup/tmp/talma-build.<rand>/...` (dead-fault check passed
  because temp was under gate TMPDIR; removed only inside scratch TMPDIR, then
  verified empty).
- `policy_ulimit` (`ulimit -v 4000000` replaced by `:`): driver policy check
  failed.
- `syntax_shn` (`set -u` -> `set -u (`): `sh -n` failed.

## M8c evidence

- `cmp -s` m8/m7 source exit 0 and frozen exit 0; gate (5) `same` expected and
  gate (8) `clif_B == clif_C`; 24c/24d/24e byte identity pass; frozen equals
  converged `clif_B`; size 1104842; sha256
  `390b27a0593435feb9f0e9858c362c902dfa8bd46fe80167279779f929dcae3c`;
  own CLIF zero prelude; compiler source no top-level `use`/`export`; `B`
  self-reproduction equals `talma_m8/frozen.clif`; byte-check faults `%main`
  -> `%maiN` and `(defn main ` -> `(defn main!` matched nonempty and were
  detected by `cmp -s`.
- Library policy: `talma_stdlib/lib/std/` contains exactly `args.talma`,
  `bytes.talma`, `dir.talma`, `env.talma`, `io.talma`, `path.talma`,
  `stat.talma`, `sys.talma`; inherited M4e/M5c/M6c/M7c library policies green.
- Closure policy: `ARC-CLOSURE.md` nonempty and contains `talma_m1` through
  `talma_m8`, `item 2 is closed`, `remaining objectives`, and `findings
  disposition`; token-removal fault (`talma_m8` -> `talma_mX`) matched
  nonempty and policy check failed.
- Driver policy check passed; repeated policy fault (`ulimit` removed) and
  syntax fault (`set -u (`) matched nonempty and failed policy/`sh -n`.
- Inherited M3c/M4e/M5c/M6c/M7c historical identity/policy blocks unchanged
  byte-for-byte; M7a d_type Python conditional dot/dotdot lines unchanged;
  model corpus passed as `(s1-model)`.

## Inherited gate adaptation diff summary

`diff -u talma_m7/check-step.sh talma_m8/check-step.sh`: +689/-96 lines
(5903 lines vs 5310). Every changed hunk:

- `@@ -45,8 +45,8 @@`: header `SRC` to m8 and `PARENT_FROZEN` to m7.
- `@@ -60,46 +60,46 @@`: echo/step (1)-(7) labels and gate (5) `same` info
  parent m7/child m8.
- `@@ -3027,8 +3027,8 @@`: M1i frozen-seed paths to `talma_m8/frozen.clif`.
- `@@ -3151,9 +3151,9 @@`: M2a comment parent P m7 / child m8.
- `@@ -3165,20 +3165,20 @@`: M2a file/stdin parent/child failure labels.
- `@@ -3263,7 +3263,7 @@`, `@@ -3272,11 +3272,11 @@`: M2b comment and
  before-failing parent m7 labels.
- `@@ -3334,14 +3334,14 @@`, `@@ -3349,7 +3349,7 @@`: M2c label `m8 seed`
  and frozen seed/self-reproduction paths.
- `@@ -3389,16 +3389,16 @@`, `@@ -3408,16 +3408,16 @@`: M3a parent/child labels.
- `@@ -3447,16 +3447,16 @@`, `@@ -3465,16 +3465,16 @@`: M3b parent/child labels.
- `@@ -3571,10 +3571,10 @@`: M4 build helper parent/child labels.
- `@@ -3656,9 +3656,9 @@`, `@@ -3667,16 +3667,16 @@`,
  `@@ -3702,16 +3702,16 @@`: M4a parent/child labels.
- `@@ -4226,10 +4226,10 @@`, `@@ -4249,16 +4249,16 @@`: M5a parent/child labels.
- `@@ -4515,10 +4515,10 @@`: M6 helper parent/child labels.
- `@@ -4556,16 +4556,16 @@`: M6a parent/child labels.
- `@@ -4611,8 +4611,8 @@`: M6a stat_perm parent/child labels.
- `@@ -4961,10 +4961,10 @@`: M7 helper parent/child labels.
- `@@ -5036,16 +5036,16 @@`: M7a parent/child labels.
- `@@ -5121,8 +5121,8 @@`: M7a dir_perm parent/child labels.
- `@@ -5306,5 +5306,598 @@`: appended M8a-M8c block before final size lines.

No assertion, fixture, cap, timeout, threshold, ancestor build, historical
M3c/M4e/M5c/M6c/M7c block, M7a Python d_type lines, or model-corpus call was
changed. Diff was inspected hunk-by-hunk after generation.

## Manual README build verification

Using the exact README build commands from `main` with no `TALMA_COMPILER`:

```
$ ( ulimit -v 4000000; assembler/target/release/talma_assembler talma_m8/frozen.clif M8.o )
$ cc -o M8 M8.o
$ ./talma_build.sh talma_m8/test/app/main.talma -I talma_m8/test/lib -o /tmp/m8_manual/out/app
```

Observed: `M8` 351832 bytes, `M8.o` 539680 bytes; driver exit 0, stdout 0
bytes, stderr 0 bytes, output `/tmp/m8_manual/out/app` 48080 bytes executable;
running it from fresh `/tmp/m8_manual/run` exited 0 and printed exact
`m8 app ok\n` (`cmp` matched expected). Then `M8`, `M8.o`, and
`/tmp/m8_manual` were removed; no unintended untracked files remained (only
the intended m8 changes and new files).

## Deviations and limitations

- m7 compiler unknown-function diagnostic is `unknown function` without the
  identifier; failure matrix checks compile-stage failure and that diagnostic
  (plus `tier11:` location); recorded as tracked finding for a compiler
  diagnostic tier, not fixed here.
- `-I` roots are stored newline-delimited for POSIX shell portability; spaces
  and shell metacharacters are preserved and tested; paths containing newlines
  are documented untested.
- Driver test matrix runs 20+ shell-level builds plus inherited gates; a
  timed local gate run completed in 91 s (`RC=0`, final line `all checks
  passed (.clif size: 1104842 bytes)`), within the unchanged 15-minute CI
  timeout.
- No auto-build of M8, no output parent creation, shell-level instruments only;
  no performance claim and no `talma_m8/RESULTS.md`.

## Tracked findings carried

Full row-by-row disposition with evidence/reproducer and owner is in
`talma_stdlib/ARC-CLOSURE.md` § Findings disposition. Carried/recorded here:

- Stale docs/records: `assembler/README.md:11,33`; `BASELINE.md:35,49`;
  `talma_tier23/BENCHMARK_MATRIX.md:36,43`; `talma_strings/ARC-CLOSURE.md:16,76`;
  `docs/PERFORMANCE_DISCIPLINE.md:133`; `talma_m1/FREEZE_READINESS.md:243`.
- `build_fmt_s4` helper-liveness correction (all seven helpers live via
  `outGo`/`appNum`/`digGo`/`revRange` and `recGo`/`ckGo`/`appCstr` at
  baseline `85f5924`; handover dead-helper claim stale); `bufPushDec`
  `talma_s3/src/compiler.talma:962-967,969-975`; F1 `errNonAscii`
  `talma_m2/src/compiler.talma:212,1357`.
- m1 path identity/root basename, `externData` pass-through, post-loader
  diagnostics line/column only.
- ARC PR #13 low notes: cross-use wording; `argc` extern width wording;
  `dirNextInto` non-positive handles **resolved in m7** (`d <= 0` -> `-4`;
  ARC unchanged); deliberate i64/ptr handle bridge.
- m2 review low notes: M1i seed path per tier; M2b empty `-I` meaning;
  `argCount(-n) = -2`.
- m3 tuple/destructuring no-malloc segfault at
  `talma_m2/src/compiler.talma:7895` with minimal reproducer in closure.
- m4 conditions: `closeFd` no EINTR retry; single-threaded scratch;
  `/dev/full` arm not separately exercised.
- m5 conditions: empty name invalid; libc-owned pointer; single-threaded
  scratch; aliasing not relied on; fixture name lengths 11-14.
- m6 conditions: two scratches; one `Stat` cell per call; non-tail let-value
  drop pattern; ABI/tmpfs/st_blocks and root skip; PR #20 low note umask 0022
  assumption for m6 non-UTF-8 fixture mode-420 assertion (m6 not edited).
- m7 conditions: scratch; deduped `__errno_location`; non-positive handles;
  closed-handle UB; `-3` consumes entry; heap observes libc DIR;
  d_type/NAME_MAX/root skip; m7 low note `check-step.sh:4881-4882`
  conditional dot/dotdot assertions (not fixed in m7 or m8; owner later gate
  cleanup).
- Strings-arc carried items (M9a/M9b, F2/F3, Long bridge, G5 valgrind, perf
  host, direct String-literal temporaries, scan conservatism, G10, A7, view
  items, validator/JSON/Result, noncharacters, grapheme, stringCopy API, etc.)
  are listed with dispositions/pointers in `ARC-CLOSURE.md` and
  `talma_strings/ARC-CLOSURE.md`.
- New m8 findings/conditions: POSIX shell driver only; prebuilt `M8`/
  `TALMA_COMPILER`; no auto-build compiler; atomic install hidden temp in
  output directory; `output` stage rejects existing directory/missing parent;
  no output-directory creation; newline paths untested; shell-level
  instruments only; no runtime code/performance claim; gate runtime fits CI
  15-minute timeout; m7 compiler unknown-function diagnostic omits identifier.
- Phase 1 item 2 closes at `talma_m8/frozen.clif`; follow-on work is recorded
  in `docs/TOOL_LANGUAGE_PLAN.md`.
