# Talma modules and standard library arc proposal

**Status:** staged 2026-12-19. This is an arc proposal for
`docs/TOOL_LANGUAGE_PLAN.md` phase 1, item 2 (modules and a small standard
library). It is not a tier implementation and is not yet cleared; no compiler,
gate, fixture, benchmark, assembler, or CI change belongs to this increment.

**Evidence labels.** A claim is *measured* when it names the command,
instrument, conditions, and output; *derived* when it names premises and the
step; *hypothesis* when it names the observation that would settle it. Every
load-bearing claim carries a falsifier. Line numbers in
`talma_s4/src/compiler.talma` and `assembler/src/main.rs` cite the baseline
`d7fb322a93ef9a7a9da10ee1559237eca9750d2d`.

---

## 1. Claim, scope, and what this increment is

**Claim.** Phase 1, item 2 delivers one whole-program module system, a small
standard library over the existing FFI boundary, and one user-facing build
driver. The arc is staged as bounded tiers under a fresh prefix `talma_m1`
through `talma_m8`, with `talma_s4/frozen.clif` as the parent seed of `talma_m1`.

**In scope for the arc.**

- A source-file module model: multiple `.talma` source units, import/export
  surface forms, name resolution and visibility, duplicate and cyclic import
  handling, and compiler file input with module search paths.
- Program arguments and the entry contract for `main`.
- A small standard library covering standard input/output, arguments,
  environment, file read/write, paths, directory traversal, and stat, with
  an explicit error-channel convention and resource rules.
- A user-facing build driver that compiles a root module with its module
  graph, assembles the emitted `.clif`, and links an executable.

**Explicitly excluded from this arc.**

- Item 3 (`docs/TOOL_LANGUAGE_PLAN.md:75-77`): arrays, growable byte buffers,
  maps, sets, sorting library functions, and `Result`/`Option`.
- Item 4 (`docs/TOOL_LANGUAGE_PLAN.md:78-80`): brace-scoped surface or a
  decision to keep s-expressions for the first tools.
- Item 5 (`docs/TOOL_LANGUAGE_PLAN.md:81-83`): floats, numeric parsing and
  formatting, JSON, regex, glob.
- Item 6 (`docs/TOOL_LANGUAGE_PLAN.md:84-86`): T24 unroll depth, memchr/SIMD,
  threads.
- Phase 2 tool implementations (`tadu`, `tafind`, `tajq`, `tagrep`), separate
  compilation or object-file modules, compiler self-migration to modules,
  package management, dynamic libraries, networking, and cross-platform
  support.

This increment adds only `talma_stdlib/ARC-PROPOSAL.md` and two `README.md`
updates. It makes no filesystem, compiler, or build change.

---

## 2. Findings and what they change

### 2.1 Measured current-state facts

All probes ran in a temporary directory with the seed compiler built from
`talma_s4/frozen.clif` (916453 bytes, sha256
`bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b`)
using `( ulimit -v 4000000; assembler/target/release/talma_assembler
talma_s4/frozen.clif S4.o ) && cc -o S4 S4.o`, and compiles under the 4 GB
vmem cap. The temporary directory was removed after the probes.

| probe | command (abbreviated) | observed result |
|---|---|---|
| compile/link flow | `S4 < basic.talma > basic.clif; talma_assembler basic.clif basic.o; cc -o basic basic.o; ./basic` | compile, assemble, link exit 0; stdout `ok` |
| stdin-only input | `S4 < basic.talma > stdin_run.clif`; `S4 basic.talma < basic.talma > arg_run.clif`; `cmp -s ...` | identical emit; the filename argument is ignored; source is read from fd 0 |
| extern I/O + env | `PROBE2=wxyz ./io_env` (program declares extern `write`, `read`, `malloc`, `free`, `getenv`, `open` 3-arg, `close`) | stdout `wxyzabc`, exit 0; opened file size 3 bytes |
| getenv states | `env -u PGONE ./getenv_probe`; `PGONE= ./getenv_probe`; `PGONE=x ./getenv_probe` | exit 1 (unset, null pointer), exit 2 (set-empty, first byte 0), exit 0 (set to `x`) |
| stat fields | `stat_probe` with `struct stat` size 144, `st_mode` at 24, `st_size` at 48; file `abcdef` | exit 0: `stat` returned 0, size 6, mode mask 32768 (`S_IFREG`) |
| directory calls | `dir_probe`: extern `opendir`, `readdir`, `closedir` on a temp directory | exit 0: open, two reads, close all nonzero/0 as expected |
| C ABI probe | `cc -O0 -o /tmp/abi_probe /tmp/abi_probe.c && /tmp/abi_probe` | `sizeof(struct stat)=144`; `st_mode=24`, `st_size=48`, `st_blksize=56`, `st_blocks=64`; `sizeof(struct dirent)=280`, `d_type=18`, `d_name=19`; `O_RDONLY=0`, `O_WRONLY=1`, `O_RDWR=2`, `O_CREAT=64`, `O_TRUNC=512`, `O_APPEND=1024`; `DT_UNKNOWN=0`, `DT_DIR=4`, `DT_REG=8`, `DT_LNK=10`; `S_IFMT=170000`, `S_IFDIR=40000`, `S_IFREG=100000`, `S_IFLNK=120000` (octal constants as printed by C `%o`) |
| argv via custom main | `(defn main ((argc i32) (argv ptr)) i32 ...)` compiled with `S4`; `./argv_probe hello world`; `./argv_ret foo bar; echo $?` | compile/assemble/link exit 0; first prints `h` exit 0; second exits 3 (argc) with two arguments plus program name |
| unknown top-level form | `S4 < use_probe.talma` where form 1 is `(use "foo")` | compile exit 1; stderr `tier11: 1:2: unknown top-level form` |
| concatenation | `cat a.talma b.talma > concat.talma`; `S4 < concat.talma ...` | compile/assemble/link/run exit 0; `add` from file 1 called by `main` from file 2 |
| duplicate definition | two `(defn f ...)` forms in one stdin unit | compile exit 1; stderr `tier11: 2:7: duplicate function` |

### 2.2 Compiler and toolchain sites at `d7fb322`

- **Single-file stdin input.** `readAll :10403-10406` and `readAllGo
  :10408-10419` read fd 0; `main :10421` begins with `(readAll 0)` at
  `:10422`. The compiler accepts no source-file argument; its own `main` has
  the zero-argument entry shape. *Derived consequence:* module loading needs a
  file-input CLI that preserves the stdin path used by every inherited gate.
- **Flat whole-program pipeline.** `main :10474-10501` runs `parseUnit` ->
  `monoForms` -> `expandDataDecls` -> `lowerStringLits` -> string/view/s3/fmt
  scans -> `injectRcPrelude`/conditional preludes -> `appendDropWalkers` ->
  `elaborate` -> `unrollDefns` -> `captureRewriteDefns` -> `liftLambdas` ->
  `typeCheck` -> `emitProgram`. All passes consume one flat form list;
  `collectHeaderGo :3007-3020` rejects every top-level head except `extern`,
  `externData`, `bytes`, and `defn` with `errUnknownForm` at `:3019-3020`.
  *Derived consequence:* module resolution must happen before
  `monoForms`/`expandDataDecls` and produce one flat form list; no downstream
  pass reads files.
- **Global names and duplicate rejection.** `collectDefnSig :2983-2995`
  rejects duplicate function names with `errDupFn :2989-2990`; `collectExtern
  :2933-2947` rejects duplicate extern names; `collectData :2962-2971`
  rejects duplicate data names; `mergePreludeForms :2275-2285` deduplicates
  prelude externs by name (`externDeclared :2257-2266`). *Derived
  consequence:* concatenating unnamespaced modules collides on duplicate
  names; module identity needs deterministic name mangling and explicit
  visibility.
- **Extern path already works.** The compiler source declares libc externs
  `malloc`, `free`, `memcpy`, `memcmp`, `read`, `write`, `open`, `close`,
  `exit`, `fputs` at `:164-176`. User programs declare their own externs:
  `collectExtern :2933-2947` parses the name string, `parseParams :2855-2866`,
  and `parseType :2730`/`parseTypeIdent :2735-2744` accept `i8`, `i32`,
  `i64`, `ptr`, `String`, `StringView`, `noreturn`, or a user `data` type;
  extern signatures use `ccSysv` at `:2946`. `emitExtfnDirectives
  :9515-9533` writes `;@externfunc` lines. In the assembler,
  `parse_ctype :336-355` accepts `i8`, `i16`, `i32`, `i64`, `f32`, `f64`,
  `noreturn`, `void`, and `ptr` (sugar for i64); `FFI_CALL_CONV` is SystemV at
  `:52`; extern functions are declared `Linkage::Import` at `:535-545`.
  *Measured:* all probes in §2.1 compiled, linked against libc, and ran.
  *Derived consequence:* the arc does not need a new syscall mechanism; it
  needs a checked library layer over the existing extern boundary.
- **Entry convention has no signature validation.** `defnConv :2928-2931`
  returns `ccSysv` when the function name is `main`, and `ccTail` otherwise.
  No other compiler site checks `main` arity or parameter/return types:
  `collectDefnSig :2983-2995` accepts any parameter list and return type.
  *Measured:* `main ((argc i32) (argv ptr)) i32` compiles and receives argc 3
  and argv[1]'s first byte `h`; `main () i32` continues to work. *Derived
  consequence:* arguments are reachable today only through an unformalized,
  unchecked raw-pointer entry shape; the arc can formalize the two entry
  shapes without a startup wrapper, and must choose whether raw `argv` is the
  public boundary or a stdlib wrapper over it.
- **String bytes are length-prefixed, not NUL-terminated.** The string prelude
  helper `talmaStrCopy` in `strPrelude :884` stores the length at payload
  offset 0 and copies bytes at payload+8 (allocation `24+len`); `talmaStrByte
  :884` masks `loadI8 (iadd s (iadd 8 i))`; `parseTypeIdent :2743` maps
  `String` to `Prim(String)`. *Derived consequence:* libc `open`, `stat`,
  `opendir`, and `getenv` require NUL-terminated byte pointers; stdlib path
  functions must copy bytes into a caller buffer or an internal bounded
  scratch and append NUL, and must reject embedded NUL rather than truncating
  silently.
- **Monomorphization, literal lowering, and prelude scans are global.**
  `monoForms :10382` runs before `expandDataDecls :1986`; `lowerStringLits
  :2499` lowers literals; `formsUseString :2531`, `formsUseView :2567`,
  `formsUseS3 :2605`, and `formsUseFmt :2637` scan the whole form list;
  `appendDropWalkers :2288` synthesizes global drop walkers; `collectRefs
  :7530` registers helper/data/function references; `emitFnDecls :7871`
  writes declarations for referenced functions. *Derived consequence:* module
  merging must complete before these scans, and mangled names must remain
  valid byte names through `Surface`, `Term`, mono `$`-mangling, and emit.
- **Assembler constraints.** `assembler/src/main.rs:142-186` reads one
  `<input.clif>` path with `fs::read_to_string` (`:144`), scans
  `;@data`/`;@externfunc`/`;@externdata` directives (`:264-380`), rewrites
  `%name` references (`:406+`), and writes one object path (`:186`).
  `parse_args :190-198` requires exactly two paths; there is no stdin mode,
  object input, module directive, or search path. Local functions are
  `Linkage::Export` (`:584-596`). *Derived consequence:* module loading belongs
  in the compiler front end; the assembler and linker stay unchanged, and one
  program still links from one object file with `cc`.
- **Build/link flow is manual.** The measured flow is three user steps plus
  `cc`: compile Talma source to `.clif`, assemble `.clif` to `.o`, link `.o`
  with `cc`. The compiler binary itself is built with the same seed
  assemble-and-link pair. *Derived consequence:* a driver needs only to
  orchestrate these tools and pass file/search-path arguments; it needs no
  new assembler or linker feature.
- **Current OS host assumptions are Linux x86_64 glibc.** The C ABI probes
  measured the `struct stat`/`struct dirent` layouts and `O_*`/`DT_*`/`S_IF*`
  constants above. *Derived consequence:* the first implementation of
  `std/stat` and `std/dir` must pin these offsets and fail the host gate when
  a host differs, rather than silently reading the wrong fields.

### 2.3 What the findings change for the design

1. **Whole-program modules first.** Module loading runs as a front-end pass
   over a root source file and its imported files, produces one flat form list,
   and leaves every later pipeline pass unchanged in its input shape. Separate
   compilation and assembler changes are excluded.
2. **Compiler source stays single-file through this arc.** The s4 parent
   rejects `(use ...)` (`errUnknownForm`, measured above), so a tier written in
   the parent's language cannot yet use module forms in its own source. The
   compiler source therefore remains one file with no `use`/`export` forms.
   Module syntax is exercised by external fixtures; fixed-point gates remain
   blind to multi-file resolution while still exercising the module pass's
   single-file no-op path.
3. **Compiler file CLI is part of the module tier.** Because the compiler
   currently ignores argv and reads fd 0 only, the module tier must add a file
   root and module search paths while keeping no-argument stdin mode for all
   inherited gates and `talma_strings/model/run.sh`.
4. **Arguments are formalized, not invented.** The measured custom-main
   behavior lets an early tier use `main (argc i32) (argv ptr) i32` without a
   startup shim. The language contract will accept the existing `main () i32`
   and the explicit two-argument form, reject other `main` signatures, and
   place argv byte access in the `std/args` module rather than in unchecked
   user pointer arithmetic.
5. **Stdlib APIs use caller buffers and byte views, no growable storage.**
   Item 3 owns growable byte buffers, arrays, sorting, and `Result`/`Option`.
   Item 2 exposes streaming reads/writes, bounded path conversions into caller
   buffers, and status/sentinel returns. `Stat` is an ordinary user-level
   `data` type in the stdlib, not a new compiler cell or `CoreType` variant.
6. **Carried findings remain carried.** Item 2 adds no lexer token or literal
   syntax; `use`/`export` are ordinary identifier-headed forms parsed by the
   existing parser. The inherited `bufPushDec` i64-min literal defect and F1
   `errNonAscii` stay owned by the next lexer/literal tier, with their
   reproducers unchanged. `Result` interaction waits for item 3. F3's
   data-without-malloc constraint applies to stdlib `data Stat` and its
   fixtures, which declare `extern malloc` or rely on the string prelude's
   deduplicated `malloc` extern.

### 2.4 Carried findings that touch this arc

The detailed disposition is in §11. Item 2 carries `bufPushDec`
and F1 (no lexer/literal change), carries M9a/M9b (no runtime prelude or drop
walker change), defers the growable builder and sorting/collections/`Result`
to item 3, keeps `stringCopy` reconciliation and boundary-aware slicing out of
the stdlib API, keeps noncharacter/normalization policy out of path/argv byte
handling, records F3 for `Stat`, records the deliberate i32↔i64 width
convention and its reliance on the carried numeric Long bridge at the entry
and libc boundaries, and records G5 valgrind and perf-record host conditions in each tier's
verification. The arc does not add a new cell/type/drop to the compiler.

---

## 3. Named tool workloads and requirements

The plan names the tools in order: `tadu` first, `tafind` next, `tajq` optional
later, `tagrep` last (`docs/TOOL_LANGUAGE_PLAN.md:158-164`). The build driver
is the other workload in item 2. The decisions below are driven by these named
needs.

| named workload | requirements relevant to item 2 | owned by item 2 or later |
|---|---|---|
| `tadu` (phase 2, first) | argv and program-name/argument bytes; byte paths; directory traversal; `stat`/`lstat` size, blocks, and type; output to stdout; error reporting for unreadable entries; fixed-buffer formatting of counts and names; sorting entries by output mode; collections for holding entries | Item 2 supplies argv, paths, traversal, stat, I/O, status channel; item 3 owns arrays/byte buffers/sorting/`Result` and `tadu`'s sorted output; phase 2 owns output equality with GNU `du`/Rust `du` and thresholds |
| `tafind` (phase 2, second) | argv; path join/base/dir; traversal and stat; file read and streaming search; stdout/exit status for matches and errors | Item 2 supplies argv/paths/traversal/stat/I/O; item 3 supplies collections if collecting results; item 5 owns glob/regex only if the chosen search needs them; phase 2 owns the tool |
| `tajq` (phase 2, optional) | stdin/file read, stdout write, argv, path; JSON parser/serializer and number handling | Item 2 supplies I/O/argv; item 5 owns JSON and numeric tool library; s3/s4 already supply `\u` parsing and scalar/int formatting; phase 2 owns the tool |
| `tagrep` (phase 2, last) | argv; file/stdin read; paths; stdout/exit; possibly regex/glob or SIMD | Item 2 supplies byte I/O/argv/paths; item 5 owns regex/glob only if required; item 6 owns memchr/SIMD only with a named measurement; phase 2 owns the tool |
| build driver | compiler file input and module search paths; module graph resolution; assembler and `cc` invocation; temp files; error propagation; output executable | Item 2 m1 supplies compiler file/module CLI; m8 supplies the shell driver; assembler and linker stay unchanged |

**`tadu` dependency, recorded explicitly.** `tadu` as defined in
`docs/TOOL_LANGUAGE_PLAN.md:160` includes sorting and output. Item 2 does not
provide arrays, growable byte buffers, maps/sets, sorting library functions, or
`Result`/`Option`; those belong to item 3 (`:75-77`). Therefore `tadu` cannot be
completed on item 2 alone. No plan reorder is proposed: item 3 is the next
phase-1 item and precedes phase 2. The item 2 tiers supply the syscall and
path/argv capabilities that `tadu` will use, and the phase-2 `tadu` tier owns the
comparison against GNU `du`/Rust `du`. Falsifier for this boundary: a `tadu`
workload whose output can be produced without ordering entries and without
holding per-entry data, which would remove the sorting/collection dependency;
the plan's own requirement at `:160` lists sorting, so the dependency stays.

**No early move of item 3 or item 4.** Item 3 stays the owner of arrays, byte
buffers, maps/sets, sorting, and `Result`/`Option`. Item 4 stays the owner of
the brace-scoped surface decision. Item 5 stays the owner of floats, numeric
parse/format libraries, JSON, regex/glob. Item 6 stays the owner of
performance primitives. A later tool that cannot meet its requirement with
these boundaries must name the missing feature and bring it back as a new
decision, as `docs/TOOL_LANGUAGE_PLAN.md:64-65` allows.

---

## 4. Module model decision

### 4.1 Chosen model: whole-program source modules

**Decision.** Modules are source files compiled together to one whole program.
There is no separate compilation, no object-module ABI, and no linker change.
The compiler loads a root module and every transitively imported module,
resolves names, and produces one flat form list for the existing pipeline.

- **File convention.** Every module is a UTF-8 `.talma` file; source bytes are
  read by the compiler as today. A module's identity is its normalized
  relative path without the `.talma` suffix, using `/` separators, for example
  `std/io` for `talma_stdlib/lib/std/io.talma`. Absolute paths, empty paths,
  `.`/`..` segments, backslashes, NUL bytes, and `$` in a module identity are
  rejected at import resolution. Source files are ordinary text; the existing
  lexer/parser remains the only source grammar.
- **Search roots.** The compiler's file mode gets a root file and one or more
  `-I <dir>` search roots. The root file's containing directory is the first
  search root; `-I` roots follow in command-line order. `(use "std/io")`
  resolves `<root>/std/io.talma` in the first root that contains it. A
  duplicate canonical module identity is resolved once; roots are consulted
  in order and the first containing file wins deterministically. The build
  driver supplies `talma_stdlib/lib` as a default `-I` root; the compiler
  itself has no hardcoded repository path.
- **Stdin compatibility.** With no positional root argument, the compiler
  keeps the current stdin behavior and treats the input as a single root unit
  with no imports; `(use ...)` in stdin mode is a compile error naming the
  missing file context. All inherited gates and `talma_strings/model/run.sh`
  continue to feed stdin and see unchanged single-unit behavior.
- **Surface forms in the s-expression surface.**
  - `(use "relative/module")` is a top-level form. It has one string-literal
    argument, imports the named module's exported names into the current
    module's top-level scope, and has no runtime effect.
  - `(export name ...)` is a top-level declaration. It names top-level
    definitions or imported names visible in the module; those names become
    the module's public interface. A module with no `export` form exports
    nothing. The root program does not need exports.
  - `(defn ...)`, `(data ...)`, `(bytes ...)`, and `(extern ...)` keep their
    current syntax. `extern` names are C symbols and are not exported as
    module bindings; an `extern` declaration is private to its module, with
    identical extern declarations across modules deduplicated by C name and
    signature and conflicting signatures rejected.
  - Both forms are plain S-expressions in the current surface. Item 4 may
    change their token spelling or brace-delimited presentation; it does not
    change the resolution graph, export/import rules, or mangling scheme.
- **Name resolution and visibility.** Every module top-level `defn`, `data`,
  or `bytes` name is module-local and is renamed to an internal name that
  includes the module identity, using a compiler-generated `$` separator in
  the style of the existing mono mangling (`Lst$i64`, `mapInc$i64`) and not a
  user-lexable character. The root's `main` remains the exported symbol `main`
  for `cc`; `talma_m1` rejects any non-root module that defines or exports
  `main`, and rejects duplicate `main` definitions in the root or any module.
  `talma_m2` validates the root `main` signature only: it accepts
  `() -> i32` or `(argc i32) (argv ptr) -> i32` and rejects other root
  signatures. Imported names bind locally to the imported module's exported
  targets; a local top-level name and an imported name cannot collide
  silently, and two imports that bind the same local name are a compile error.
  Local `let`, parameter, lambda, and match binders shadow imports according
  to existing lexical scope rules. Private names are inaccessible to
  importers.
- **Export units for `data` and `bytes`.** Exporting a `data` name exposes the
  type name, its variants and constructors (including synthesized
  constructors), its synthesized field accessors, and the constructor names
  used in `match`/`switch` patterns as one export unit; a private `data`
  declaration keeps all of those names private. Because `expandDataDecls`
  synthesizes constructors and accessors after the loader runs, the loader
  computes the same synthesized names (`synthCtorName :1589`,
  `synthAccessorName :1614`, tag/constructor/accessor naming in
  `expandDataDeclsGo :1989`) during resolution, includes them in the rename
  table, and rewrites importer type annotations, constructor calls and
  patterns, and accessor calls to the mangled names. Exporting a `bytes` name
  exposes that data symbol and importer `(addrOf name)` references, rewritten
  to the mangled symbol; a private `bytes` name is inaccessible and its
  `addrOf` references are rejected in importers. Extern C names are never
  exported as module bindings. Re-export is explicit: an imported `defn`,
  `data`, or `bytes` name listed in `(export ...)` is re-exported, resolved
  through the acyclic import graph; there is no implicit `export *`.
- **Duplicates and cycles.** A module imported twice through different paths
  is the same canonical identity and is loaded once. A cycle of any length
  (including direct self-import) is a compile error before elaboration; no
  cyclic-initialization semantics are introduced. A missing module, malformed
  import path, duplicate local definition, conflicting extern signature, or
  private-name reference is a compile error with module file and source
  position where available.
- **Why whole-program rather than separate compilation.** The current
  compiler, monomorphizer, literal lowering, drop-walker synthesis, and
  `collectRefs` all operate on one global form list (`main :10474-10501`);
  separate object modules would require a symbol/ABI design, mangled linkage
  across `.o` files, and assembler/linker changes, none of which the named
  tools require at this scale. Whole-program compilation keeps one `.clif`,
  one object, and one `cc` link, and preserves the existing fixed-point and
  freeze artifacts. Alternative rejected: concatenating source files in the
  driver without namespaces, because it collides on duplicate top-level names
  and cannot express private helpers or exports. Alternative deferred:
  separate compilation with object modules, only if a named tool's build or
  scale requirement needs incremental linking.

### 4.2 Loader pass and reader enumeration

**Decision.** A new front-end pass `resolveModules` runs after source bytes
are read and parsed, before `monoForms`/`expandDataDecls` at `main :10474`.
It: (1) reads the root and recursively reads `use`d files under the 4 GB
compile cap; (2) builds a module graph, rejects cycles and bad paths;
(3) parses each file with `parseUnit :1517`; (4) collects top-level names and
`export`/`use`/`extern` forms, checks duplicates and visibility; (5) performs
a scope-aware alpha-renaming pass over every `Surface` node to map module
top-level names and imported aliases to their mangled internal names, leaving
local binders shadowed and leaving `extern` C name strings untouched;
(6) merges forms into one flat list, deduplicates identical externs, removes
`use`/`export` declaration forms, and returns the list to the existing
pipeline. The module graph and rename table are per-compilation state; no
state survives between compiler runs.

**Reader enumeration (mirror-hunt rule).** The new pass must read or rewrite
every site that creates or consumes a global or local name. The baseline sites
are listed here so the first module tier can check each one before editing:

- **Parsing and top-level collection:** `parseUnit :1517-1525`;
  `collectHeader`/`collectHeaderGo :3000-3020` (top-level form dispatch);
  `collectDefnSig :2983-2995`; `collectData :2962-2981`; `collectExtern
  :2933-2947`; `collectExternData :2949-2960`; `parseType :2730-2733`;
  `parseTypeIdent :2735-2750` (type-name references).
- **Term binders and references:** `elabVar :3051` (variable references and
  unbound errors); `elabFormGo :3064-3085` (`addrOf` and call heads);
  `elabLambda :3144`, `elabLambdaRec :3175` (parameter lists and self-name);
  `elabLet :3241` and `elabDestructureLet :3207` (binders and shadowing);
  `elabCasesGo :3286` and `elabOneCase :3294` (case binders/constructors);
  `elabMatchArm :3428` and `elabMatch :3504` (match pattern binders and
  constructor names); `elabAddrof :3572` and call forms in `elabCall :3618`
  reached through `elabFormGo`.
- **Data and constructed-name sites:** `collectDataWithPayload :2973`;
  `expandDataDeclsGo :1989` and `synthCtorName :1589`/`synthAccessorName
  :1614` (synthesized tag/constructor/accessor names; the loader mirrors these
  names when a `data` export unit is renamed); `monoForms :10382` (mints
  `$`-mangled names and rewrites use sites). Pattern constructor names and
  accessor references reach `elabCasesGo :3286`, `elabOneCase :3294`,
  `elabMatchArm :3428`, `elabMatch :3504`, and `elabCall :3618`; data symbol
  references reach `elabAddrof :3572`. Module mangling must compose with
  mono's `$` separator without creating collisions; the loader uses a distinct
  prefix/index that cannot be an existing surface name.
- **Literal lowering, prelude scans, and drop synthesis:** `lowerStringLitsGo
  :2481`; `formsUseStringList :2524`/`formsUseString :2531`;
  `formsUseViewList :2560`/`formsUseView :2567`; `formsUseS3List
  :2598`/`formsUseS3 :2605`; `formsUseFmtList :2630`/`formsUseFmt :2637`;
  `appendDropWalkersGo :2291`; `mergePreludeForms :2275`;
  `externName :2248`/`externDeclared :2257`.
- **Emission/reference sites:** `collectRefs :7530`; `emitFnDecls :7871`;
  `emitDataDirectives :9496`; `emitExtfnDirectives :9515`; `emitProgram
  :9481`. Extern C names must not be mangled; local function/data names must be
  emitted in their mangled form and data directive names must match references.

**Cycles, timing, and fixed point.** Cycle detection and resolution run before
elaboration; no module-loading code runs during later passes. Because the
compiler source stays single-file and uses no `use`/`export` forms, the
self-compile fixed point exercises only the single-file no-op path and is
**blind to multi-file imports, exports, and mangling collisions**. The first
module tier declares that blindness and carries module correctness on external
fixtures; a later tier that migrates the compiler itself to modules would
become discriminating and requires its own parent-support check. **Falsifier:**
a module fixture that compiles differently under compiler A and B, or a
single-file program whose emitted `.clif` differs between parent and child.

---

## 5. OS/FFI boundary and stdlib surface

### 5.1 Boundary rule, types, and ownership

- **Existing types only.** The stdlib APIs use `i64`, `ptr`, `String`, and
  `StringView` from `talma_s4`; no new compiler `CoreType`/`Type` variant is
  proposed. `std/stat` defines one ordinary user-level `data` type `Stat` with
  four `i64` fields; it is compiled by the existing data/drop machinery, not a
  new compiler cell kind. `String` remains a UTF-8-validated literal/runtime
  type where boundary validation applies; path and argv APIs take byte
  slices `(ptr, i64 len)` because POSIX paths and arguments are arbitrary
  non-NUL byte strings, not necessarily UTF-8. Callers with a `String` pass
  its bytes through `std/bytes.stringToBytes (s String) (out ptr) (cap i64)
  -> i64` into a caller buffer; the helper copies raw bytes through the
  existing `stringLen`/`stringByte` accessors, returns the byte length on
  success, returns `-1` for negative cap, and returns `-2` on insufficient cap
  without a partial write, adding no trailing NUL. Zero-copy String-to-pointer
  conversion is deliberately excluded: no Talma primitive exposes a `String`
  payload as a raw pointer, and adding one would require a new compiler
  builtin and reader enumeration; callers with argv or `bytes` pass those
  bytes directly. No API assumes a trailing NUL in a `String` or `StringView`.
- **Width convention.** Public stdlib functions use `i64` for counts,
  lengths, file descriptors, offsets, and handles; libc externs keep their C
  widths (`i32` for `argc`, `fd`, flags, `open`/`close`/`stat` returns).
  Wrappers adapt between them through the existing emitter narrow-to-wide/narrow
  prologue and the carried numeric Long bridge, a deliberate tested convention
  covered by the m2/m4 fixtures; `i64`/`String`/`ptr` cross-use remains
  unrelied in stdlib code.
- **FFI/unsafe marking.** Raw `(extern ...)` declarations remain the marked
  unsafe boundary (`docs/TOOL_LANGUAGE_PLAN.md:90-96`). Only stdlib modules
  declare libc externs; tool code imports safe stdlib functions. Each stdlib
  module's public functions document ownership, NUL/path rules, status
  sentinels, and whether they allocate. Because `std/stat` contains a
  `(data Stat ...)`, it declares `(extern "malloc" ((size i64)) ptr)` as F3
  requires, and the loader deduplicates that C extern against other modules. No raw pointer returned by a stdlib
  function may be retained after the next call that invalidates it. Directory
  and file handles are caller-owned `i64` values with explicit close calls.
- **Exact libc set assumed on Linux x86_64 glibc.** `read`, `write`, 3-arg
  `open(path, flags, mode)`, `close`, `malloc`, `free`, `memcpy`, `getenv`,
  `stat`, `lstat`, `opendir`, `readdir`, `closedir`, `__errno_location`.
  `std/io` declares the 3-arg `open` extern (the probe in §2.1 used it); the
  compiler's own 2-arg `open` at `talma_s4/src/compiler.talma:171` belongs to
  the compiler program, not the stdlib. The compiler's own extern list
  (`:164-176`) already has `read`, `write`, `close`, `malloc`, `free`, and
  `memcpy`; `std/sys`/`std/io` declare the remaining names once and the loader
  deduplicates them. Host assumptions: 64-bit little-endian
  Linux, glibc `struct stat` size 144 with measured offsets, glibc `struct
  dirent` size 280 with `d_type` at 18 and `d_name` at 19, `O_*`/`DT_*`/`S_IF*`
  values in §2.1. Non-Linux, musl, 32-bit, and cross-platform ABIs are
  deferred; the host gate checks the layout/constant probe and fails explicitly
  when it differs.
- **NUL conversion and bounded scratch.** Path/name wrappers validate
  `len >= 0`, reject embedded NUL with an invalid-input sentinel, check a
  caller or module scratch capacity before writing, copy bytes, and append one
  NUL. `std/io`/`std/stat`/`std/dir`/`std/env` use one module-private
  single-threaded scratch buffer of `PATH_MAX` bytes (4096 on Linux) and
  reject inputs that need more, returning the insufficient-capacity sentinel
  without truncating silently. Single-threaded use is an explicit item 2
  assumption; item 6 threads must revisit or replace this scratch. Public
  path functions also provide caller-buffer variants so callers can avoid the
  shared scratch where needed.
- **No new cell, type, or drop walker in the compiler.** File descriptors are
  nonnegative `i64` values and directory handles are positive pointer values
  returned as `i64`, with no finalizer; `closeFd`/`dirClose` are explicit
  caller calls (returns in §5.2). The `Stat` data cell is an ordinary ADT
  value with a synthesized drop walker.
- **OS-handle leak observable.** The heap interposer and valgrind cannot see
  file descriptors or directory handles. `talma_m4` gates compile an
  `LD_PRELOAD` fd interposer wrapping `open`/`openat`/`close` and require a
  positive arm with an N-iteration temp-file open/create/close loop (including
  error-path iterations) to report `OPEN == CLOSE` and `LIVE == 0`; a
  fire-on-fault arm mutates a scratch copy of the `std/io` close wrapper to
  skip the libc `close` call and requires `LIVE > 0`. `talma_m7` gates compile
  an `LD_PRELOAD` dir-handle interposer wrapping `opendir`/`closedir` and
  require a positive arm with an N-iteration `dirOpen`/`dirClose` loop to
  report `LIVE == 0`; a fire-on-fault arm mutates a scratch copy of
  `std/dir` to skip `closedir` and requires `LIVE > 0`. The interposers report
  call counts and live handles only; the heap interposer and valgrind cannot
  see these handles, and valgrind cannot see RC imbalance.

### 5.2 Error-channel decision

**Decision.** Item 2 uses a status/sentinel error channel and adds no
`Result` or `Option` type. Fallible external operations return a status
value: file descriptors are `i64 >= 0` or `-1` on libc error; `closeFd`
returns `0` on success and `-1` on libc error or an invalid fd; directory
handles are positive pointer values returned as `i64`, with `dirOpen` mapping
libc `opendir` failure (`0`) to `-1` (negative handles are never valid), and
`dirClose` returns `0` on success and `-1` on libc error or an invalid handle;
`dirNextInto` returns `-4` for an invalid handle (`-1` or `0`) without calling
libc; `readOnce` returns byte count `>= 0`, `0` at EOF, or `-1` on error;
`writeAll` returns `0` on complete write or `-1` on error; `stat`/`lstat`
return a `Stat` with `status` `0` or `-1`; `dirNextInto` returns packed
`(len << 8) | d_type` for an entry, `-1` at end, `-2` on error, `-3` for
insufficient capacity, and `-4` for an invalid handle. Stdlib input-validation
errors (negative length/capacity, embedded NUL, bad indices) return documented
negative sentinels and write nothing; they do not add new trap codes. Existing
s1-s4 structural traps remain unchanged for their own primitives. libc error
detail is available through `lastError () -> i64` reading
`__errno_location`; constants such as `EINTR=4` live in `std/sys` and the
Linux/glibc scope is recorded. `writeAll` loops on partial progress and
retries `EINTR`; zero progress from `write` is treated as an error to prevent
an unbounded loop. Alternates rejected: trapping every failure, because a
tool must report missing paths/permissions and continue; returning `Result`
now, because item 3 owns `Result`/`Option` and the item 2 boundary should not
pre-empt its representation. **Migration path:** item 3 adds `Result`/`Option`
wrappers around the same status-returning primitives and error constants; it
does not change syscall bytes, handle integers, or successful output bytes.
**Falsifier:** a tool that must distinguish two error causes that the sentinel
plus `lastError` cannot distinguish without parsing strings, or a successful
operation that returns a value colliding with an error sentinel.

### 5.3 Capability surface

The standard library source lives under `talma_stdlib/lib/std/` and is
distributed as modules; each module exports a small public set and keeps
helpers and externs private. Proposed modules and APIs:

| capability | module / exports (shape) | rules and failure modes |
|---|---|---|
| arguments | `std/args`: `argCount (argc i64) -> i64`; `argInto (argc i64) (argv ptr) (index i64) (out ptr) (cap i64) -> i64` | `argc` is the formal entry's `i32` passed to the `i64` parameter through the existing numeric Long bridge and the emitter's narrow-to-wide prologue (deliberate width convention, tested in m2); index in `0..argc-1`; returns byte length `>=0`, `-1` out of range, `-2` invalid argument/handle, `-3` insufficient capacity with no partial write; copies arbitrary bytes, no UTF-8 conversion; program name is index 0 |
| string/byte conversion | `std/bytes`: `stringToBytes (s String) (out ptr) (cap i64) -> i64` | copies raw `String` bytes via `stringLen`/`stringByte` into caller buffer; returns byte length `>=0`; `-1` negative cap; `-2` insufficient capacity with no partial write; adds no trailing NUL; preserves arbitrary bytes; no allocation; zero-copy String-to-pointer conversion excluded (no compiler primitive; would need a new builtin and reader enumeration) |
| standard streams and files | `std/io` + `std/sys`: `readOnce (fd i64) (buf ptr) (cap i64) -> i64`; `writeAll (fd i64) (buf ptr) (n i64) -> i64`; `openRead`, `openCreate`, `openAppend` taking `(path ptr, len)` byte slices, converting through bounded NUL scratch, and returning fd `i64` (`>=0` or `-1`); `closeFd (fd i64) -> i64` (`0` success, `-1` error/invalid fd); constants `fdStdin=0`, `fdStdout=1`, `fdStderr=2`; `std/io` declares the 3-arg libc `open(path, flags, mode)` extern | binary-safe streaming; short reads return the bytes read; `writeAll` loops partial writes and retries `EINTR`, treats zero progress as error; structural negative length/cap or embedded path NUL returns a negative sentinel and writes nothing; no growable allocation; `openRead=O_RDONLY`, `openCreate=O_WRONLY|O_CREAT|O_TRUNC` mode `0644`, `openAppend=O_WRONLY|O_CREAT|O_APPEND` mode `0644`; caller closes every fd |
| environment | `std/env`: `envGet (name ptr) (nameLen i64) -> ptr` (thin view of libc string or 0); `envGetInto (name ptr) (nameLen i64) (out ptr) (cap i64) -> i64` | names from `String` are converted with `std/bytes.stringToBytes` first; unset returns `-1`; set-empty returns `0`; nonempty returns byte length `>=0`; `-2` invalid name/NUL, `-3` insufficient cap with no partial write; copies arbitrary non-NUL value bytes; no UTF-8 normalization; value pointer lifetime documented only for the thin form |
| paths | `std/path`: `pathJoin`, `pathNormalize`, `pathBase`, `pathDir`, `pathToCString` each taking input slice(s) `(ptr,len)` and an output `(ptr,cap)` and returning new length `>=0` or negative sentinel | `String` path inputs pass through `std/bytes.stringToBytes` (no raw String payload pointer); pure byte operations; preserve arbitrary non-UTF-8 bytes; reject embedded NUL (`-2`); `-3` insufficient capacity with no partial write; `pathToCString` writes readable result plus NUL and returns content length or error; POSIX `/` separator; `..` normalization textual and documented with symlink caveat; no filesystem lookup in path library |
| stat | `std/stat`: `statPath (path ptr) (len i64) -> Stat`; `lstatPath`; `data Stat (MkStat (status i64) (size i64) (mode i64) (blocks i64))`; predicates `statIsDir`, `statIsReg`, `statIsLink` over `mode` | `status=0` copies `st_size` at offset 48, `st_mode` at 24 masked to 32 bits, raw `st_blocks` at 64 into `Stat.blocks` in 512-byte units (item 2 does not scale; a later byte-count API may multiply by 512); `status=-1` on error with other fields 0; `stat` follows symlinks, `lstat` does not; missing path/ENOTDIR return `-1`; uses one static 144-byte scratch and allocates one `Stat` cell per call; ABI probe gate checks host layout |
| directory traversal | `std/dir`: `dirOpen (path ptr) (len i64) -> i64` (positive pointer handle on success, `-1` on error with libc `0` mapped to `-1`); `dirNextInto (d i64) (out ptr) (cap i64) -> i64`; `dirClose (d i64) -> i64` (`0` success, `-1` error/invalid handle) | `dirNextInto` returns `-4` for invalid handle (`-1` or `0`) without calling libc; otherwise writes entry name bytes into caller buffer, returns `(len << 8) | d_type` (`len >= 1`, `d_type` `0..255`), `-1` end, `-2` error, `-3` insufficient cap with no partial write; `.`/`..` are returned unfiltered; no ordering assumed; `d_type` from ABI offset 18, `d_name` from 19, max name 255; `DT_UNKNOWN=0` callers use `lstat`; caller closes with `dirClose` |

**Build/driver and library ownership.** Pure library code and data declarations
live in `talma_stdlib/lib/std/*.talma`; a tier that adds a module also adds
hermetic fixtures under its `test/` directory and gates in its `check-step.sh`.
The standard library is not embedded in the compiler; the module loader reads
it from the `-I` search path supplied by the driver or caller. No `talma_s*`
library is modified.

### 5.4 Fixture and test strategy for OS operations

- **Hermetic directories.** Every OS fixture creates its own directory under
  `mktemp -d`, writes only inside it, records the path in the fixture or
  passes it via a temp source generated by the gate, and removes it via a
  gate `trap`. No fixture writes outside its temp directory or to tracked
  repository files. Fixtures run with the project's compile/run caps from
  `docs/PERFORMANCE_DISCIPLINE.md` and the existing gate script conventions.
- **Determinism.** Directory tests do not assume readdir order; fixtures check
  for expected names by membership while iterating and count entries, or use a
  single-entry directory when order is irrelevant. Timestamps are not
  asserted. Sizes, modes, symlink kinds, and file bytes are asserted exactly.
  Environment tests invoke the binary with explicit `env -u NAME` and
  `NAME=value` so the parent environment cannot leak in.
- **Boundary and failure matrix.** Empty directory; directory containing only
  `.`/`..`; nested directories; a 255-byte name; path length at and above the
  scratch limit; empty path; missing path; non-directory passed to `dirOpen`;
  permission-denied directory (tested only when the runner is non-root; the
  gate records an explicit info skip on a root host); unreadable file; file
  size 0, small, and larger than a read buffer; short reads and looped
  `writeAll`; open/create/truncate/append semantics; write to a closed or
  invalid fd; read from a closed fd; embedded NUL in path bytes; arbitrary
  non-UTF-8 path/argument bytes; env unset, empty, long, and with bytes that
  are not UTF-8; `stat` versus `lstat` on a symlink; `d_type=DT_UNKNOWN`
  fallback path; invalid/closed directory handle; buffer cap 0 and too-small
  cap with output sentinel unchanged.
- **Handle leaks.** `talma_m4` and `talma_m7` use the `LD_PRELOAD` fd and
  dir-handle interposers described in §5.1. Positive arms run N-iteration
  open/close and dirOpen/dirClose loops (including error paths) and require
  `LIVE == 0`; fire-on-fault arms mutate scratch copies of the stdlib close
  wrappers to skip the libc close call and require `LIVE > 0`. These
  interposers count OS handles only; the heap interposer and valgrind cannot
  see fd or directory handles.
- **Host conditions.** The stat/dir tier gate compiles a small C ABI probe
  with `cc` and asserts the measured `sizeof`/`offsetof`/constant values
  against the expected Linux x86_64 glibc values; on a differing host the gate
  fails with an explicit message naming the host as unsupported rather than
  misreading memory. Valgrind and perf conditions follow the inherited s4
  pattern: run when present, record an explicit info skip when absent, and
  record perf record PMU refusal when the host refuses it. No permission test
  depends on running as root, and no test requires a quiet machine for timing.

---

## 6. Build driver decision

**Decision.** The first user-facing build driver is a POSIX shell script at
repository root, `talma_build.sh`, delivered by `talma_m8`. It is not written
in Talma in this arc.

**Invocation contract.**

```
./talma_build.sh <root.talma> [-I <module-root>]... [-o <output>]
```

- Default output path is `./<root-stem>` when `-o` is absent. Default module
  root is `talma_stdlib/lib` relative to the script's repository root; each
  `-I` root is passed to the compiler in order before the default root.
- The script uses a temporary directory created with `mktemp -d` and a cleanup
  trap. It applies the project compile cap (`ulimit -v 4000000`) to compiler
  and assembler invocations, runs the compiler on `<root.talma>` with the
  module roots to produce `.clif`, runs
  `assembler/target/release/talma_assembler` on the `.clif` to produce `.o`,
  and links with `cc -o <output> <obj>`. It checks every command's exit status,
  prints the failing stage and tool diagnostics to stderr, removes the temp
  directory on success or failure, and exits nonzero on any failure.
- It needs no process spawning inside Talma and no argv feature beyond the
  compiler file mode delivered by `talma_m1`; `cc` remains the system linker.
  The compiler, assembler, and linker command lines stay visible and
  reproducible from the script. The assembler CLI and directives are unchanged
  (`assembler/src/main.rs:190-198`, `:264-380`).

**Why not a Talma-written driver now.** A Talma-written driver would need
process launch, working-directory or temp-file management, and a
command-line parser in Talma; none of the named tools needs a Talma process
spawner, and the shell script uses the existing toolchain with less surface
area. A later Talma-written driver is deferred until a named tool or
self-hosting requirement justifies process primitives; such primitives would
become a separate proposed tier, not a silent addition to item 2.

**Acceptance test.** `talma_m8` gates: (1) before-failing: parent `talma_m7`
has no `talma_build.sh`, so the driver test fails before the tier; (2) positive:
the driver builds a multi-module sample that imports `std/path`, `std/io`, and
`std/stat`/`std/dir` (available from earlier tiers), runs the resulting
executable in a hermetic temp directory, and checks exact output and exit 0;
(3) `-I` path and default stdlib path cases; (4) failure cases: missing
module, syntax error, undefined function, and linker failure each exit
nonzero, print the failing stage, and leave the temp directory cleaned;
(5) fire-on-fault: a sed mutation that drops `-I` or ignores a compiler exit
status makes the corresponding gate fail; (6) inherited gates and model
corpus stay green. The driver does not change assembler, linker, or compiler
behavior.

---

## 7. Tier ladder

The fresh tier prefix is `talma_m1` through `talma_m8`. Existing directories
were checked at baseline: no `talma_m*` path exists; the existing prefixes are
`talma_tier*`, `talma_p*`, `talma_s*`, `talma_strings`, `talma_benchmarks`,
`talma_probe_churn`, and (after this proposal) `talma_stdlib`. Rule: an arc
chooses a fresh `talma_<letter><n>` prefix and never reuses a tier name; the
arc's own proposal/closure files live under `talma_<arcname>/`.

Every tier has `talma_mN/src/compiler.talma`, `talma_mN/check-step.sh`,
`talma_mN/frozen.clif`, `talma_mN/PROPOSAL.md` (the cleared tier charter or an
as-built proposal record), `talma_mN/FREEZE_READINESS.md`, and `test/`; tiers
that add library source also add `talma_stdlib/lib/std/*.talma` and any
`RESULTS.md` their measurement obligations require. Every tier copies the
previous tier's `check-step.sh` body with only header path/label changes and
appends its own gates; inherited gates and `talma_strings/model/run.sh` stay
unmodified and green. The compiler source stays single-file and uses no
`use`/`export` forms throughout this arc; library-only tiers copy the parent
compiler source byte-identically, so their frozen seed equals the parent seed
by construction and the gate still runs the full chain to verify that the
library and fixture additions perturb nothing. Each tier's freeze requires its
gate, fixed-point chain, model corpus, inherited gates, and its own positive,
fire-on-fault, before-failing, boundary, and failure checks to pass.

| tier | feature (one feature) | parent seed | fixed-point expectation | gates and fixtures (beyond inherited) | measurement obligation |
|---|---|---|---|---|---|
| `talma_m1` | **Whole-program module system and compiler file input:** file root + `-I` search roots, stdin compatibility, `use`/`export`, visibility/mangling, cycles/duplicates/missing path errors, module/root `main` rule | `talma_s4/frozen.clif` | gate (5) same and gate (8) same expected for the single-file path; **blind to multi-file resolution** because compiler source has no `use`/`export`; module semantics carried by external fixtures | positive multi-file, re-export, duplicate-import idempotence, private-name invisibility, mangling non-collision; data-type export fixture importing/constructing/pattern-matching/accessor-using a data type across modules and a `bytes` export via `addrOf`; private data/bytes rejection fixture; non-root/exported `main` rejection and duplicate-`main` rejection (m1 rule); before-failing parent s4 rejects `use` with `unknown top-level form`; failure cases missing module/cycle/bad path/duplicate local/conflicting extern/stdin use; fault arm mutates module mangling, synthesized-name export rename, or visibility check; existing single-file emit equals parent; token scan for new compiler keywords if introduced | compile-time scaling at three source sizes/module counts in `FREEZE_READINESS` with commands, caps, and variance; no throughput claim without conditions |
| `talma_m2` | **Entry contract and arguments:** accept root `main () i32` and root `main (argc i32) (argv ptr) i32`, reject other root `main` signatures (non-root/duplicate `main` is m1's rule); add `std/args` over the passed argc/argv with caller buffers | `talma_m1/frozen.clif` | compiler source uses the accepted argv entry shape; fixed point exercises root-signature validation on self-compile (discriminating for acceptance; external fixtures cover rejected forms); blind to stdlib-only code | positive `main ()` and two-arg `main`; dedicated fixture passing the formal `i32` entry `argc` to `std/args` `argc i64` through the numeric Long bridge/narrow-parameter widening; `std/args` index/empty/long/non-UTF8/buffer boundary tests; before-failing parent m1 rejects `std/args` missing module while child passes, and parent accepts a wrong-signature root `main` that child rejects; fault arm mutates entry validator, width-conversion fixture, or arg bounds; stdin/file compile unchanged | no performance claim; derived O(arg bytes) copy; if a claim is made, measure with discipline |
| `talma_m3` | **Byte-slice conversion and path library:** `std/bytes.stringToBytes` plus `std/path` join/normalize/base/dir/toCString with caller buffers and NUL rules | `talma_m2/frozen.clif` | compiler source copied unchanged; frozen seed equals parent; parent==child fixed point identical | positive `stringToBytes` tests (empty, ASCII, multi-byte UTF-8, raw unchecked String bytes, negative cap `-1`, exact/too-small cap `-2` no partial write, no trailing NUL, no allocation) plus path matrix including empty, `.`, `..`, multiple/trailing slashes, root, absolute/relative, arbitrary non-UTF8 bytes, embedded NUL rejection, exact/too-small cap with sentinel unchanged; before-failing parent m2 lacks `std/bytes`/`std/path`; fault arm mutates copy/cap check or normalize/NUL check; valgrind/interposer no heap allocation | derived O(n) byte work; no performance claim without conditions |
| `talma_m4` | **Standard streams and file I/O:** `std/sys` libc/host wrapper constants and `std/io` readOnce/writeAll/3-arg-open/close/stream descriptors | `talma_m3/frozen.clif` | compiler source copied unchanged; frozen seed equals parent; parent==child fixed point identical | positive stdin/stdout/stderr and temp-file read/write/create/truncate/append loops; short reads, zero/negative/beyond-cap lengths, closed/invalid fd, missing path, read-only error, writeAll error/progress guard; `i32` libc fd/status to `i64` wrapper width-boundary fixture; before-failing parent lacks `std/io`; fault arm mutates EINTR/partial-write/error-sentinel logic; `LD_PRELOAD` fd interposer positive N-iteration loop `OPEN == CLOSE`, `LIVE == 0` and fault arm skipping `close` in a scratch stdlib copy requires `LIVE > 0`; valgrind clean, no new compiler cell/drop | derived O(n) byte work and syscall count; no throughput claim; any claim uses discipline commands/conditions |
| `talma_m5` | **Environment variables:** `std/env` getenv wrappers with unset/empty/non-UTF8/buffer rules | `talma_m4/frozen.clif` | compiler source copied unchanged; frozen seed equals parent; parent==child fixed point identical | positive `env -u`, empty, value bytes, long value, embedded-NUL name rejection, cap boundary no partial write; before-failing parent lacks `std/env`; fault arm mutates missing-vs-empty or cap/name check; valgrind clean | derived O(name+value) copy; no performance claim without conditions |
| `talma_m6` | **Stat:** `std/stat` `statPath`/`lstatPath`, `Stat` ADT, mode/size/blocks mapping, symlink behavior | `talma_m5/frozen.clif` | compiler source copied unchanged; frozen seed equals parent; parent==child fixed point identical | positive temp file/dir/symlink/empty/large file fields, missing path, long path, symlink `stat` vs `lstat`, `Stat` drop flat; ABI probe asserts measured Linux x86_64 layout/constants and fails explicitly on mismatch; before-failing parent lacks `std/stat`; fault arm mutates field offset/error mapping; valgrind/interposer | derived O(1) syscall plus one `Stat` cell allocation; no throughput claim; tadu baseline deferred |
| `talma_m7` | **Directory traversal:** `std/dir` `dirOpen`/`dirNextInto`/`dirClose`, packed name/type return, `.`/`..` and `DT_UNKNOWN` semantics, `-1`-on-error/positive-handle convention | `talma_m6/frozen.clif` | compiler source copied unchanged; frozen seed equals parent; parent==child fixed point identical | positive temp dir entries/no-order membership/empty/nested/long name/buffer cap/symlink/d_type; missing/non-dir/permission-denied host-condition skip/close/invalid handle (`-1`/`0` rejected by `dirNextInto` as `-4`); ABI probe for `dirent`; `LD_PRELOAD` dir-handle interposer positive N-iteration `dirOpen`/`dirClose` loop `LIVE == 0` and fault arm skipping `closedir` in a scratch stdlib copy requires `LIVE > 0`; before-failing parent lacks `std/dir`; fault arm mutates name/type offset/cap/close; valgrind/interposer | derived O(entries) traversal with one syscall per next; no throughput claim; tadu baseline deferred |
| `talma_m8` | **Build driver:** `talma_build.sh` root shell driver integrating compiler file/module CLI, assembler, and `cc` | `talma_m7/frozen.clif` | compiler source copied unchanged; frozen seed equals parent; parent==child fixed point identical | before-failing parent lacks `talma_build.sh`; positive multi-module build/run using stdlib modules, `-I` and default stdlib path; missing module/syntax/undefined/linker failure returns nonzero and cleans temp; fault arm drops `-I` or ignores status; README/BENCHMARKS updated per rule | no new runtime measurement; driver adds no runtime code; integration acceptance only |

**Why this order.** `talma_m1` changes the compiler's own `main` to the
measured `(argc i32) (argv ptr)` form so it can read the root file and `-I`
roots; the s4 parent compiler compiles that form (measured in §2.1), and
`talma_m2` then makes it a validated public contract. The m1 loader uses the
compiler's existing `open`/`read`/`close` externs (`talma_s4/src/compiler.talma:169-172`)
and its internal buffers, so m1 does not depend on any stdlib module.
m1 is the smallest first tier that enables multiple
source units and a stdlib module layout; it enables all later library modules.
m2 formalizes the argv entry that m1's compiler CLI already needs and makes
arguments a supported library capability. m3 paths are pure and have no OS
dependency, so they can settle byte/NUL/caller-buffer conventions before I/O
and filesystem calls. m4 file/stream I/O uses path conversion; m5 environment
reuses the bounded byte/NUL pattern; m6 stat and m7 traversal are the
filesystem pair needed by `tadu`/`tafind`; m8 integrates the build driver over the
finished module/stdlib surface. Choosing I/O before stat/traversal lets the
filesystem tiers' fixtures use file creation/cleanup through the same stdlib;
choosing m1 before m2 keeps the compiler file mode independent of the public
argument library.

**Deferred, not precluded.** Growth of the stdlib beyond named needs;
networking; threads/async; cross-platform or Windows support; package
management and dynamic libraries; globbing/regex (item 5 when a tool needs
it); floats, numeric parse/format, JSON tooling (item 5); arrays, growable
byte buffers, maps/sets, sorting, `Result`/`Option` (item 3); brace-scoped
surface or surface replacement (item 4); performance primitives such as T24,
memchr/SIMD, threads (item 6); and anything the plan parks (P2, GADTs,
typeclasses, effect rows, refinement types).

**Arc completion and closure.** The arc closes when all eight tiers are merged
and frozen with `talma_m8/frozen.clif` as the final seed; every tier's
inherited s4 gates and model corpus are green; the build driver builds a
multi-module program using the stdlib and runs its acceptance output; and the
findings disposition/closure record is written at
`talma_stdlib/ARC-CLOSURE.md` with merged PR/commit, seed sizes and sha256s,
gate and model-corpus coverage, benchmark/measurement pointers, and a tadu
readiness statement naming what item 3 (sorting/collections/`Result`), item 5
(JSON/regex if needed), and phase 2 still owe. Closure falsifier: a named tool
workload that cannot be expressed with the delivered surface without a
deferred feature; that feature is recorded as a new proposal, not silently
added.

---

## 8. Gates and tier mechanics

- **Gate shape.** Each `talma_mN/check-step.sh` copies the parent tier's
  `check-step.sh` body with only header path/label changes (`SRC`,
  `PARENT_FROZEN`, echo, step labels) and appends its own gate block. The
  inherited gates 1-24, R1/R2/T22/T23, P1a, P1b, `(s1-model)`, s1-s4 G/V/U/W
  gates and the model corpus remain unmodified and green. Every new gate has
  a positive arm, a fire-on-fault arm with a match-nonempty `sed` assertion
  that rebuilds from the parent compiler, and a before-failing demonstration
  against the parent compiler/source state where the parent can run the
  fixture; a parent that lacks a module or rejects the old syntax is reported
  as the observed before-failing result. Entry-mismatch/rejection features
  also record the parent-accepts/child-rejects direction.
- **Boundaries and instruments.** Each tier covers its boundary and failure
  matrix from §5.4 as well as the happy path. Ownership/RC changes are fired
  under the interposer, poison/dec-below-zero, and valgrind as appropriate;
  item 2's stdlib adds one user-level `Stat` data cell and no compiler cell,
  type, or drop walker, so those instruments verify that no new imbalance was
  introduced. OS fixtures are hermetic and cleaned by traps. No tier in this
  arc adds a quiet-machine timing assertion to required CI; compile-time
  scaling measurements and any performance claim are recorded in
  `FREEZE_READINESS.md` with command, machine, caps, N, variance, and
  instrument limits, not in `check-step.sh`.
- **Fixed point.** Each tier runs the build chain P (parent seed) -> A -> B ->
  C with gate (5) `same` and gate (8) `clif_B == clif_C`; inherited 24c/d/e
  identity checks stay green. Because compiler source remains single-file and
  has no module forms, module resolution is blind to self-compile; m1/m2
  declare the exact blind/discriminating boundary in their tier records and
  use external fixtures for feature coverage. The compiler's own `.clif` is
  scanned for zero prelude functions and no unintended module syntax.
- **CI.** The workflow remains one `check` job with the existing 15-minute
  timeout: assembler build, then the current tier's `check-step.sh`. Each tier
  repoints the CI gate line only at its implementation/freeze PR. The inherited
  s4 gate is measured at about 3m42s in CI; item 2 tiers add small compiler
  builds and short hermetic fixtures, expected to stay within the existing
  timeout, with m1/m2 compiler builds being the largest additions. This
  proposal does not change the timeout; if a tier cannot fit, the gate is
  reduced/split and the constraint is reported, not hidden.
- **Freeze artifacts.** Each tier freezes `PROPOSAL.md` (as built), its
  `check-step.sh`, `frozen.clif` (byte size and sha256 recorded),
  `FREEZE_READINESS.md` (what landed, gates/faults, fixed-point evidence,
  measurements and limits, deviations, tracked findings), and any required
  `RESULTS.md`. The root `README.md` and `BENCHMARKS.md` update rule is carried
  into each tier when a merged tier changes the current gate, build/run
  commands, or headline numbers; docs claims match code and gates.

---

## 9. Asymptotic analysis and measurement plan

### 9.1 Derived complexity and falsifiers

| feature or pass | derived time | derived space | falsifier |
|---|---|---|---|
| module discovery/read | O(total source bytes + modules) file bytes read; linear scan for `use`/`export` | O(total source bytes + form count) source and parsed forms | compile time or memory superlinear in source bytes/module count at three sizes; missing or duplicate module |
| import graph/resolution | O(V + E) over modules/import edges; cycle detection linear in V+E | O(V + E) graph and name tables | superlinear graph phase; cycle accepted or false cycle rejected |
| scope-aware name rewrite/merge | O(AST nodes + identifier occurrences) over all module forms | O(AST nodes) plus rename table | per-node cost grows with module count or output changes for single-file no-op |
| compiler single-file path | same as s4 plus O(1) loader branch | unchanged forms/emit buffers | parent/child non-module emit differs |
| streaming read/write | `readOnce` O(bytes copied up to cap); `writeAll` O(n) total bytes and syscall count proportional to partial writes | O(1) extra; caller buffer; no allocation | time grows with file size beyond O(n); `writeAll` loops forever or drops bytes on short write |
| path operations | O(len(a)+len(b)+cap) bytes per join/normalize/base/dir/toCString | O(1) extra; caller output buffer; no allocation | output or time depends on data outside input/cap; partial write on insufficient cap |
| environment access | O(nameLen + valueLen) copy; `envGetInto` scans NUL once | O(1) extra; caller buffer/scratch; no allocation | unbounded scan beyond value or quadratic per call |
| stat/lstat | O(1) syscall plus O(1) field extraction; one `Stat` cell allocation per call | O(1) stack/handle state; one `Stat` cell | extra syscalls per call; allocation count grows without drop; wrong field |
| directory traversal | O(1) libc opendir/readdir/closedir per handle/entry plus O(nameLen) copy | O(1) extra; caller buffer; handle held by caller | hidden per-entry allocation or O(n) work per next beyond name copy; handle leak |
| build driver | O(number of tool invocations + source compile/link time) shell work; no runtime library | temp directory and tool outputs | driver reports success on tool failure or leaves temp/output artifacts |

No derived complexity claim is a measured throughput claim. Any tier that
records a performance claim must follow `docs/PERFORMANCE_DISCIPLINE.md` with
exact command, machine, flags, caps, N, min/median/variance, baseline, and
instrument limits.

### 9.2 Measurement plan

- **Per-tier measurement obligations.** `talma_m1` records compile-time
  scaling for single-file and multi-module sources at three sizes/module
  counts in its `FREEZE_READINESS.md`: commands, host machine/conditions,
  4 GB compile cap, best-of-N with N and min/median/variance, and instrument
  limits. `talma_m2`-`talma_m7` record their derived complexity and any
  functional measurement in `FREEZE_READINESS.md`; they make no throughput
  claim unless they run a properly conditioned measurement. `talma_m8` adds no
  runtime behavior and records only driver acceptance. No numbers are
  invented in this proposal.
- **Named `tadu` benchmark.** The phase-2 `tadu` tier owes the baseline and
  comparison defined in `docs/TOOL_LANGUAGE_PLAN.md:166-181` and
  `docs/PERFORMANCE_DISCIPLINE.md`: workloads and command lines/corpora
  stated in advance; GNU `du` or Rust `du` peer with version and flags;
  machine; best-of-N with N; output equality byte-for-byte before timing;
  wall time, peak RSS, and binary size; `perf stat`/`perf record`, valgrind,
  interposer, and peak-RSS instruments with their limits. No Talma `tadu`
  baseline exists before the `tadu` tier and item 3's sorting/collections, so
  this proposal names the phase-2 `tadu` tier as the owner of that baseline
  rather than inventing one here.
- **Syscall-bound attribution.** `tadu`'s wall time includes kernel syscall
  time and process start; `perf stat` retired user instructions exclude
  kernel time and cannot separate syscall service from language overhead;
  `perf record` samples hot user sites and misses short syscalls; valgrind
  cannot see RC imbalance and its slowdown bars timing claims; peak RSS
  includes loader/runtime and does not attribute phases. The `tadu` measurement
  must state these limits and, if available, record a syscall-level instrument
  (for example `strace -c`, with version and ptrace overhead limits) or a
  C/Rust peer comparison that isolates kernel work; without such an
  instrument the claim is limited to wall time plus user-instruction and
  memory evidence. A measurement that cannot separate them must say so.
- **Falsifier for the syscall-bound hypothesis.** `docs/TOOL_LANGUAGE_PLAN.md:178-181`
  predicts wall time near parity with GNU `du` because syscall time dominates
  the runtime. A measured `tadu` wall-time gap not explained by syscall count
  or process start, or a language-overhead share large enough to prevent the
  recorded comparison, refutes that prediction and sends the missing
  feature/optimization back to item 3, item 5, or item 6 with the measurement.

---

## 10. Open items

**Decisions made by this proposal:** whole-program source modules with
`use`/`export`, deterministic mangling and explicit visibility; compiler
single-file through the arc; file-root CLI plus `-I` roots preserving stdin
mode; two accepted `main` entry shapes with `std/args`; byte-slice path/argv
handling and NUL conversion; status/sentinel error channel without
`Result`/`Option`; Linux x86_64 glibc host scope with ABI probe; standard
library under `talma_stdlib/lib/std/`; caller-buffer APIs and one `Stat` ADT;
POSIX shell `talma_build.sh` driver; tier ladder `talma_m1`-`talma_m8` with
compiler-source copies on library-only tiers.

**Open for the auditor, architect, or later items:**

- Item 3's `Result`/`Option` migration: exact constructor names, whether
  stdlib functions gain parallel `Result` wrappers or replace statuses,
  and when arrays/growable byte buffers/sorting land; `tadu` cannot complete
  before item 3's sorting/collections.
- Item 4's surface decision: `use`/`export` spelling and brace-scoped syntax;
  the module resolution graph and semantics are fixed here, but token/surface
  presentation is item 4's call.
- Platform scope beyond 64-bit Linux/glibc: musl, BSD/macOS, 32-bit, Windows,
  and whether `__errno_location` is replaced by a portability module. The host
  ABI probe fails explicitly on a differing host; a support tier would name
  the platform workload.
- `tadu` workloads, peer version/flags, exact comparison thresholds, and
  whether `-L`/symlink modes need additional stat/flag APIs; phase-2 `tadu`
  defines these before its baseline.
- Whether a later tier migrates the compiler itself to modules and/or adds
  separate compilation or object modules; this would be discriminating and
  requires a parent-support check.
- Whether a Talma-written build driver or process-spawning primitives are
  ever needed; no named tool in this arc needs them, so they remain deferred.
- `Stat` allocation cost in `tadu`: whether one ADT cell per stat is acceptable
  or item 3/6 should add a non-allocating field carrier; the `tadu` measurement
  settles it.
- Import aliasing/qualified names and `export *`: the first module model uses
  unqualified imports with explicit exports and rejects collisions; a named
  tool need can justify adding aliases without changing resolution semantics.
- Zero-copy String-to-pointer access: `std/bytes.stringToBytes` copies into a
  caller buffer because no existing primitive exposes a String payload as a
  raw pointer; if a measured tool workload needs zero-copy access, adding a
  builtin would require its own reader enumeration and proposal.
- Whether path normalization needs filesystem symlink resolution (`realpath`)
  in item 2; textual normalization is chosen now, and `tadu`/`tafind` must name
  the need if symlink resolution is required.
- `bufPushDec` and F1 remain unfixed and owned by the next lexer/literal tier;
  item 2 adds no lexer/literal changes, so their ownership does not move.
- Permission-denied OS tests on root CI runners and exact host conditions for
  stat/dir ABI probes on future runners; record as an explicit condition when
  encountered.
- Root README/BENCHMARKS update details when m1 changes compiler build/run
  commands and m8 adds the build driver; update in the merged tier, not in
  this proposal.

---

## 11. Findings disposition

This table covers the carried findings from `talma_strings/ARC-CLOSURE.md`
that touch this arc. Earlier tier records are not deleted or rewritten.

| carried finding | source record | disposition for this arc | owner / reproducer |
|---|---|---|---|
| `bufPushDec` i64-min literal emission defect | `talma_strings/ARC-CLOSURE.md`; s4 proposal §14 | **Carried**; item 2 adds no lexer/literal syntax and no signed i64-min literal; `use`/`export` are identifier-headed forms; stdlib/path code uses runtime arithmetic where needed | Next lexer/literal tier. Reproducer remains the s4 compiler signed `-9223372036854775808` literal: compile exit 0, malformed CLIF line `v0 = iconst.i64 -'..--).0-*(+,))+(0(`, assembler error `parse: 8: expected immediate 64-bit integer operand`; `talma_strings/ARC-CLOSURE.md` and `talma_s4/FREEZE_READINESS.md` carry the exact commands |
| F1 lexer `errNonAscii` unreachable | s1-s4 records; `ARC-CLOSURE.md` | **Carried**; no lexer change in item 2; module paths are source string literals validated as today, OS paths are runtime bytes | Next lexer/literal tier. Reproducer: `talma_strings/ARC-PROPOSAL.md` §2.1 two measurements |
| M9a general `talmaPoison` byte-tail fix | s1-s4 records; `ARC-CLOSURE.md` | **Carried**; no runtime prelude or poison change; `Stat` is an ordinary user `data` cell using existing drop synthesis | Runtime/perf tier; see s1/s4 freeze records for reproducer/paths |
| M9b poison cost (`talmaRcDebug=1`) | s1-s4 records; `ARC-CLOSURE.md` | **Carried**; item 2 does not change `talmaRcDebug` or drop policy; per-stat `Stat` cell drop is ordinary ADT drop and measured in m6 | Runtime/perf decision |
| growable string builder | s4 proposal §14; ARC §6/§10 | **Deferred** to item 3/later library; item 2 uses fixed caller buffers and streaming I/O | Item 3/later stdlib tier |
| in-place String reuse/transmute | s4 proposal §14; ARC §4.4/§10 | **Excluded/deferred**; no change | Future reuse tier |
| `stringCopy` API reconciliation | s3/s4 records; `ARC-CLOSURE.md` | **Carried**; stdlib path/argv APIs take byte slices and caller buffers; no new `stringCopy` reliance; raw unchecked constructor remains | Boundary/API later tier |
| boundary-aware views/slicing | s2-s4 records; `ARC-CLOSURE.md` | **Deferred**; path normalization is byte-level and does not change `stringSlice`/`viewSlice` | `tajq`/later library |
| noncharacter/normalization/collation policy | s3/s4 records; `ARC-CLOSURE.md` | **Carried**; paths/argv/env are raw non-NUL bytes; no Unicode normalization/collation | `tajq`/locale tier |
| `Result` interaction / error channel | s3/s4 records; `ARC-CLOSURE.md` | **Carried** with explicit migration path: item 2 status sentinels, item 3 adds `Result`/`Option` wrappers | Phase 1 item 3; reproducer: item 2 status/sentinel matrix in m4-m7 fixtures |
| F3 data-without-malloc latent crash | s2-s4 records; `ARC-CLOSURE.md` | **Carried constraint**; `std/stat` `data Stat` and its fixtures declare/obtain `extern "malloc"` (loader deduplicates), and no new data form is added to compiler fixtures without the extern | Compiler/F3 fix tier; fixtures record the declaration |
| Long-as-universal bridge | s1-s4 records; `ARC-CLOSURE.md` | **Carried and deliberately used for numeric width only**; public stdlib APIs use `i64` for counts/lengths/fds/offsets while the formal entry `argc` and libc externs use `i32`; passing `argc i32` to `std/args` `i64` and libc `i32` fd/status values into `i64` wrappers relies on the existing numeric Long bridge and emitter narrow-to-wide/narrow prologue, tested in m2/m4. `i64`/`String`/`StringView` cross-use remains unrelied in stdlib code. | Type-checker tier; width convention recorded and covered by m2/m4 fixtures |
| direct String-literal valgrind temporaries | s3/s4 records; `ARC-CLOSURE.md` | **Carried**; item 2 OS/stdlib valgrind fixtures bind literals and avoid direct String-literal argument temporaries | Compiler/literal temporary tier |
| G5 valgrind host condition | s2-s4 records; `ARC-CLOSURE.md` | **Carried as host condition**; each tier runs valgrind when present and prints an explicit info skip when absent | CI/host |
| perf record host limit | s2-s4 records; `ARC-CLOSURE.md` | **Carried as host condition**; any perf measurement records the exact refusal/availability message; tadu measurement records it too | Host/CI and phase 2 tadu tier |
| F2 UTF-8-only byte transport constraint | s2-s4 records; `ARC-CLOSURE.md` | **Carried constraint**; module source/paths in source are UTF-8 literals; runtime OS path/argv bytes are constructed/passed at runtime, never invalid UTF-8 source literals | Assembler/lexer tier |
| scan conservatism (`usesString`/`usesView`/`usesS3`/`usesFmt`) | s1-s4 records; `ARC-CLOSURE.md` | **Carried**; module loader merges forms before the existing prelude scans; false positives add prelude, false negatives require a new surface spelling/list update; item 2 adds no new prelude scan names until a tier adds compiler builtins | Compiler/surface tier; scans at `talma_s4/src/compiler.talma:2531,2567,2605,2637` |
| G10 fault algebra | s1-s3 records; `ARC-CLOSURE.md` | **Carried**; item 2 adds no new heap cell/type to compiler, and `std/stat` is an ordinary user data type whose drop is synthesized by existing machinery | RC/fault-test owner; inherited G10/V9 fixtures stay green |
| s4 formatting completion (`formatInt`/`formatScalar`) | `talma_s4/FREEZE_READINESS.md` | **Resolved in s4**; item 2 reuses `formatInt` for numeric output formatting where tools need it and adds no new formatting builtins | Already closed; no action |

**Ownership record.** `bufPushDec` and F1 are carried, unfixed, and owned by
the next lexer/literal tier; this arc does not edit the lexer, literal
lowering, `bufPushDec`, or any `talma_s*` source. No finding is deleted from
`talma_strings/ARC-CLOSURE.md` or prior tier records.

---

## Discipline carried into the arc implementation

- Every tier gate has positive and fire-on-fault arms, a before-failing check
  against the parent compiler/source state, and boundary/failure cases; a
  fault arm that still passes is fixed before freeze.
- Every compiler reader change in m1/m2 re-runs the mirror enumeration and
  proves the preserved inherited target lines; library-only tiers still run
  the full inherited gate and fixed-point chain.
- Every measured claim names command, machine, caps, N, variance, and
  instrument limits; no performance claim is recorded without them.
- OS fixtures are hermetic, deterministic where the OS permits, cleaned by
  traps, and explicit about root/CI/ABI conditions.
- Inherited gates, thresholds, cases, and `talma_strings/model/run.sh` are not
  weakened, skipped, or deleted; the README/BENCHMARKS update rule and
  findings-disposition recording continue through closure.
