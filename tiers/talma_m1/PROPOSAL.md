# talma_m1 proposal: whole-program modules and compiler file input

As-built tier record for the first tier of the phase 1 item 2 arc
(`talma_stdlib/ARC-PROPOSAL.md` §4.1, §4.2, §7). Baseline: `main` at
`a8a80afda403d14425672477dda464a9b050dba4`, with `talma_stdlib/ARC-PROPOSAL.md`
merged at `736a452` and the ledger commit `a8a80af`. Parent seed:
`talma_s4/frozen.clif`, 916453 bytes, sha256
`bfe002c852cf4773b8167d823833f01aeadd4da5c33de1e1600571032e6d248b`.

Evidence labels: **measured** claims name the command, conditions, and observed
output; **derived** claims name premises and the step; **hypothesis** claims
name the observation that would settle them. Every load-bearing claim names its
falsifier. Line numbers in `talma_s4/src/compiler.talma` cite the baseline
`a8a80af`; line numbers in `talma_m1/src/compiler.talma` cite this tier's
source.

---

## 1. Claim, scope, and what this tier does not change

**One feature.** `talma_m1` adds a whole-program source module system and the
compiler file/module command-line interface. The compiler loads a root
`.talma` file and every transitively imported file, checks visibility and
cycles, rewrites module-local names to deterministic internal names, removes
`use`/`export` forms, and hands one flat form list to the existing pipeline.
The compiler source stays one file with no top-level `use` or `export`.

**In scope.**

- File root plus repeatable `-I <dir>` search roots; no-argument stdin mode is
  preserved byte-for-byte for single-file input (measured, gate `M1a`).
- Top-level `(use "path")` and `(export name ...)` surface forms, parsed by
  the existing tokenizer/parser as ordinary identifier-headed lists.
- Module identities, path validation, search-root order, duplicate-import
  idempotence, cycle rejection, missing-module errors, duplicate local names,
  local/import collisions, private-name rejection, private extern rejection,
  identical extern deduplication, conflicting extern signatures.
- Export units for `defn`, `data` (type, variants, synthesized constructors,
  synthesized tags, synthesized accessors), and `bytes` (`addrOf`), plus
  explicit re-export through an acyclic import graph.
- `main` rules: the root's `main` remains the exported ELF symbol `main`; a
  non-root module that defines or exports `main` is rejected; duplicate root
  `main` is rejected; a root without `main` compiles; the root may list
  `main` in `(export ...)`.

**Out of scope.** Root `main` signature validation and `std/args` (`talma_m2`);
stdlib modules `std/bytes`, `std/path`, `std/io`, `std/sys`, `std/env`,
`std/stat`, `std/dir`; the build driver; separate compilation, object modules,
linker or assembler changes; migrating the compiler source to modules;
`Result`/`Option`; new lexer tokens; compiler `CoreType`/`Type`/prelude/drop
changes. No `talma_s1`-`talma_s4` tree or record is edited.

**Falsifier for scope.** A named tool requirement in the arc that needs
separate compilation, a linker/assembler change, a standard library module, or
a root `main` signature check. None appears in the m1 gate obligations of
`talma_stdlib/ARC-PROPOSAL.md` §7; those are assigned to m2-m8.

---

## 2. Command-line contract

Implemented in `mlParseCliArgs :10687`, `mlFinishRoot :10714`,
`mlParseCli :10735`, and `mlLoadProgram :11990`.

- **Stdin mode.** `argc == 1` reads fd 0 as a single file-mode-free unit.
  `(use ...)` in stdin is an error: exit 1, stderr
  `tier11: 1:1: use requires a file root`. Inherited stdin fixtures emit
  byte-identically to the s4 parent: gate `M1a` compares
  `$SCRATCH/P < stdin_repr.talma` with `$SCRATCH/B < stdin_repr.talma` and
  requires `cmp -s`.
- **File mode grammar.** `<compiler> [ -I <dir> ]... <root.talma>`. The root is
  the single non-option positional argument and must end `.talma`. `-I` takes
  one nonempty directory and may appear before or after the root (`M1b` runs
  `$SCRATCH/B root.talma -I dir`). Repeating `-I` appends roots in
  command-line order.
- **CLI errors.** Exit 1 with stderr prefix `tier11: 0:0:`. Observed messages
  (`M1h`): unknown option `unknown option`; missing `-I` value
  `option -I needs a directory`; `-I` without root
  `option -I requires a root file`; empty `-I` directory
  `invalid -I directory`; multiple roots `multiple root files`; non-`.talma`
  root `root file must end with .talma`; missing or unreadable root
  `cannot open root file`. Root open errors in file mode occur after the root
  file label is set, so the same message carries the root path after
  `tier11: `.
- **Search roots.** The first root is the root file's containing directory
  (`mlRootDirPrefixLen`), or the empty prefix (current working directory) when
  the root path has no `/`. `-I` directories follow in command-line order.
  `(use "id")` tries `<root>/id.talma` in each root in order and accepts the
  first file that opens; the search stops at the first containing file
  (`mlSearchRoots`, `mlSearchModuleFile :10842`). Gate `M1b` checks root-dir
  priority over `-I` (`mod_prio`) and first `-I` wins (`mod_search` with
  `d1` then `d2`).
- **Missing module.** Exit 1 with
  `module not found: module search: <id> searched:<roots>`, where an empty
  root directory is printed as `.`; observed `M1h` includes the importing file
  label and source line/column.

---

## 3. Module model and surface forms

### 3.1 Identity and path validation

A module identity is the string in `(use "...")`: a normalized relative path
without the `.talma` suffix. The root identity is the root file's basename
without `.talma` (the path relative to its containing directory, which is the
first search root). Import paths are validated by `mlValidModulePath`:
nonempty; no `.talma` suffix; no leading or trailing `/`; no empty segment
(`//`); no `.` or `..` segment; no backslash, NUL, or `$`; other bytes pass.
Gate `M1h` checks eleven rejected shapes with `invalid module path`: empty,
absolute, `.`, `..`, `a//b`, trailing `/`, leading `/`, backslash, embedded
NUL, `$`, and `.talma` suffix.

**Identity limit.** Identity comparison uses the normalized path string only;
the loader calls no `realpath`, does not inspect inodes or devices, and the
root identity is the root basename. Two use names that resolve to the same
physical file (for example symlink or hard-link aliases, or a file reachable
under two distinct identities) are distinct modules and load twice, each with
its own mangled names; callers that intend one translation unit must use one
identity. Importing the root by its own basename is rejected as a cycle
because the root module record is already on the load stack
(`mod_self/selfroot.talma`, gate `M1g`).

### 3.2 Surface forms

- `(use "relative/module")` is a top-level form with exactly two list items;
  the second must be a string literal. Zero or wrong arity and a non-string
  argument fail with `malformed use form` (`M1g`). A use form has no runtime
  effect and is removed before the existing pipeline.
- `(export name ...)` is a top-level form with at least one plain identifier;
  zero names fail with `export form needs at least one name`; duplicate names
  fail with `duplicate export name`; unknown names fail with
  `unknown export name`; non-identifier arguments fail with `malformed export
  form` (`M1g`). A module with no export form exports nothing.
- `(extern ...)`, `(defn ...)`, `(data ...)`, and `(bytes ...)` keep their
  existing syntax. An export unit is the whole top-level definition:
  - `defn`: the function name. A generic defn `(defn (lenL A) ...)` is
    collected and exported under its base identifier `lenL`.
  - `data`: the type name, every variant name, every synthesized constructor
    (`synthCtorName`), synthesized tag (`synthTagName`), and synthesized field
    accessor (`synthAccessorName`) for that type. A generic data declaration
    `(data (Lst A) ...)` is collected and exported under its base identifier
    `Lst`. `M1c` exercises construction, pattern matching, accessor use, tag
    use, type annotations, re-export, and generic `(Lst i64)` composition.
  - `bytes`: the data symbol and importer `(addrOf name)` references (`M1c`
    writes the exported bytes through `addrOf`).
  - `extern`: a C symbol private to its declaring module; never exported as a
    module binding. Identical extern declarations across modules deduplicate
    by C name and signature (return type and parameter types; parameter names
    ignored); differing signatures fail with `conflicting extern signature`
    (`M1e`); an importer using an unexported extern fails with
    `private extern name`. The compiler-prelude extern names `exit`, `free`,
    `malloc`, and `memcpy` are exempt from the private-extern error so a
    module can use them as in single-file input (`M1j` fixture
    `mod_prec_exit`).
  - `externData` is outside the m1 loader scope. The inherited compiler
    accepts top-level `(externData "name" type)` forms; the loader leaves
    them unchanged, so their type annotations are not module-rewritten,
    cross-module duplicate or conflicting declarations reach the inherited
    `collectHeader` duplicate-data error instead of loader diagnostics, and
    module-private access is not enforced for an `externData` symbol. No m1
    fixture or named workload uses `externData`; support is deferred until a
    named tool needs C data globals.
- **Explicit re-export.** An imported name listed in `(export ...)` is
  re-exported through the acyclic import graph; there is no implicit
  `export *`. `M1b` and `M1c` exercise re-export of `defn` and `data` through
  an intermediate module.

### 3.3 Visibility, collisions, and local scope

Each module has a local namespace of top-level names and imported bindings
(`mlBuildModuleMapping :11238`). Imported names bind only to exported targets.
Private names are rejected at reference sites with
`private or unimported name` (`M1d` checks private defn, bytes, and data
access); two imports binding the same local name and a local top-level name
colliding with an import fail with `import name collides with local or earlier
import`; duplicate `defn`, `data`, or `bytes` in one module fail with
`duplicate local name` (`M1d`). Local `let`, parameter, lambda, and `match`
binders shadow imports through the existing lexical scopes; `M1b` fixture `mod_shadow` exercises let, parameter, lambda, and match binders around
an imported `foo`.

**Single-file name precedence.** The loader preserves the precedence of the
inherited flat pipeline. A call head whose name satisfies `isBuiltin` resolves
as the builtin before any module-local or imported name:
`mlRewriteGenericList :11425` leaves the head unchanged for builtin names, so
a module `defn` named `formatInt` does not shadow the builtin in calls. A type
identifier that is a core type name (`i8`, `i32`, `i64`, `ptr`, `noreturn`,
`String`, `StringView`) resolves as the core type before type parameters or
module names (`mlIsCoreTypeName :11260`, `mlRewriteTypeExpr :11340`), and a
type list whose head is `FnType` keeps that surface head
(`mlIsFnTypeList :11280`). Cross-module private checks also exempt builtin
names, core type names, and the prelude extern names `exit`, `free`, `malloc`,
and `memcpy`: `mlIsReservedLookupName :11275` is checked by
`mlOtherExternHas :11288` and `mlOtherLocalHas :11305`, so a private
same-named definition in another module cannot turn a valid builtin, core
type, or prelude-extern use into a `private ... name` error. `M1j` covers
cross-module prelude `exit`, cross-module private `formatInt`, imported
exported `formatInt`, cross-module and within-module `String` annotations with
private `data String`, and a within-module `defn` named `formatInt`;
single-file parent and child stdin fixtures are byte-identical and exit 0.

### 3.4 Main rule

`mlCollectDefnEntry` leaves a root `defn main` target unchanged as `main`; all
other top-level names are mangled. A non-root module that defines `main` or
lists `main` in `(export ...)` fails with
`non-root module may not define or export main`; a root duplicate fails with
`duplicate main`. Gate `M1f` checks root `(export main)` positive, root-only
`foo` compiles without emitting `%main`, non-root define/export rejection, and
root duplicate rejection. Root signature validation belongs to `talma_m2`.

### 3.5 Deterministic mangling

`mlMangleName :10613` builds `<Cat>$$<encodedId>$$<name>`, where `<Cat>` is one
byte: `D` for defn, `B` for bytes, `T` for data type, `V` for data variant.
`$$` is the compiler-generated separator: `$` is not part of validated module
paths and is used by existing mono mangling as a suffix separator, so a module
mangled name cannot equal a surface name or a mono-suffixed name. The encoded
module identity (`mlEncodeId :10605`) keeps ASCII alphanumerics and writes
every other byte as `_XX` with lowercase hex; this is deterministic and
injective on validated paths. Constructors, tags, and accessors are derived by
applying the existing `synthCtorName :1589`, `synthTagName :1571`, and
`synthAccessorName :1614` to the original and mangled names (`M1c`; see §5).

Gate `M1b` fixture `mod_enc` imports both `a-b` and `a_b`; each defines a
private `helper`, and the gate requires `%D$$a_2db$$helper` and
`%D$$a_5fb$$helper` in the emitted CLIF. A collision in encoding would produce
a duplicate function error; the wildcard truncation fault arm
(`enc_collide`) truncates the encoded identity to one byte and the fixture
fails.

### 3.6 Cycles, duplicates, and load order

`mlLoadModule :10940` loads each canonical identity once. A duplicate import
in the same module returns the existing module record and imports its export
map once (`M1b` `mod_diamond` imports `a` twice). A module already on the
current DFS stack is rejected before parsing or elaboration with
`import cycle: <id>`; `M1g` covers root self-import, direct `a->b->a`, and
indirect `a->b->c->a`. `mlLoadModule` appends each module to the context order
after its dependencies, so mapping construction and rewriting visit
dependencies before importers.

---

## 4. Loader pass, placement, and diagnostics

### 4.1 Pipeline placement

`mlLoadProgram` runs at the start of `main :12010`, before the existing
`monoForms`/`expandDataDecls` sequence. It returns one flat form list for both
modes:

1. parse CLI (`mlParseCli`); no root => stdin branch; file mode derives root
   identity and roots list (`mlFinishRoot`);
2. DFS load and scan (`mlLoadModule`, `mlScanModuleForms`): read bytes with
   the existing `readAll`/`open`/`read`/`close` externs, tokenize with
   `tokenize`, parse with existing `parseUnit :1517`, record imports, exports,
   extern names, and reject cycles, malformed forms, non-root main, and
   duplicate local names;
3. build mapping per module in dependency order (`mlBuildMappings`);
   `data` entries include variants, constructors, tags, and accessors;
4. collect and deduplicate externs across all modules (`mlCollectExternsAll`);
   keep one identical declaration, reject signature conflicts;
5. rewrite every module's top-level forms and expressions (`mlRewriteAllModules`)
   using scope-aware resolution, drop `use`/`export` forms, and concatenate the
   rewritten forms into the output list consumed by the existing pipeline.

No later pipeline pass reads files. The compiler source uses no `use`/`export`
forms and stays single-file. Its fixed point therefore exercises only the
stdin no-op path and is **blind to multi-file resolution**; module semantics
are carried by external fixtures in gates `M1a`-`M1h`. Falsifier: a module
fixture compiling differently under child A and B, or a stdin single-file
fixture whose emitted CLIF differs from the s4 parent. `M1a` compares stdin
emit; `M1i` checks self-emit fixed point.

### 4.2 Reader enumeration

Baseline sites in `talma_s4/src/compiler.talma` were checked before editing
and all matched the line references in `talma_stdlib/ARC-PROPOSAL.md` §4.2:
`parseUnit :1517`, `collectHeader/Go :3000-3020`, `collectDefnSig :2983`,
`collectData :2962`, `collectExtern :2933`, `collectExternData :2949`,
`parseType :2730`, `parseTypeIdent :2735`, `elabVar :3051`,
`elabFormGo :3064-3085`, `elabLambda :3144`, `elabLambdaRec :3175`,
`elabLet :3241`, `elabDestructureLet :3207`, `elabCasesGo :3286`,
`elabOneCase :3294`, `elabMatchArm :3428`, `elabMatch :3504`,
`elabAddrof :3572`, `elabCall :3618`, `collectDataWithPayload :2973`,
`expandDataDeclsGo :1989`, `synthCtorName :1589`, `synthAccessorName :1614`,
`lowerStringLitsGo :2481`, `formsUseStringList :2524`, `formsUseViewList
:2560`, `formsUseS3List :2598`, `formsUseFmtList :2630`,
`appendDropWalkersGo :2291`, `mergePreludeForms :2275`, `externName :2248`,
`externDeclared :2257`, `collectRefs :7530`, `emitFnDecls :7871`,
`emitDataDirectives :9496`, `emitExtfnDirectives :9515`, `emitProgram :9481`.

Additional baseline sites checked and handled by the loader mirror:

- Synth and data-name construction: `synthTagName :1571`,
  `synthDropName :1582`, `synthDefnForm :1732`, `synthTagDefn :1743`,
  `synthCtorDefn :1763`, `synthFieldAccessor :1781`, `isPascal :1845`,
  `buildMatchBinds :3397`, `injectRcPrelude :2271`. The loader mirrors
  `synthCtorName`, `synthTagName`, and `synthAccessorName` over original and
  mangled variant names in `mlCollectDataVariants :11109`,
  `mlCollectDataFields`, and `mlExportDataUnit :11205`; because the later
  `expandDataDeclsGo` derives the same names from the already-renamed variant
  forms, constructor calls, patterns, tags, and accessors resolve to one name.
- `monoForms :10382` runs after the loader and appends mono `$` suffixes to
  loader-mangled names; generic data/defn tests in `M1c` exercise the
  composition (`V$$lib$$Cons$i64`, `D$$lib$$lenL$i64`).
- `lowerStringLitsGo :2481`, prelude scans, and `appendDropWalkers :2288` run
  after the loader on the merged flat forms; the loader adds no string literal
  lowering, no new prelude, and no new drop walker.
- `mlRewritePattern :11570` locates pattern constructor names through the
  module namespace; `mlRewriteExpr :11678` resolves calls, variables,
  constructors, and accessors; `mlRewriteAddrOf :11657` resolves bytes and
  data symbols; `mlRewriteTypeExpr :11340` resolves type annotations and
  `tenv` type parameters; local binders are recorded in `venv` and shadow
  imports (`mlEnvAdd :11369`, `mlRewriteParams :11402`, `mlRewriteLet
  :11471`, `mlRewriteFn :11489`, `mlRewriteMatch :11640`).
- Top-level rewriting in `mlRewriteDefnForm :11740`,
  `mlRewriteDataForm :11799`, `mlRewriteBytesForm :11814`,
  `mlRewriteExternForm :11826`, and `mlRewriteTopForm :11950` rewrites
  declarations to the same targets used at references and drops `use`/`export`
  to `0`.

### 4.3 Diagnostic file labels and their limit

`mlDiagState` (a 16-byte writable data area declared beside `errPrefix`, words
`path ptr`, `path len`) holds the current diagnostic file label. Helpers
`mlDiagClear :1197`, `mlDiagSet :1201`, `mlDiagSetMod :1205`, and
`mlDiagAppend :1208` are read by `lexDie :1216` and `mlDie :10495`. The loader
clears the state before CLI parsing; for file mode it sets the root file label
to the root path as given, and for an imported module sets the label to
`<identity>.talma` before tokenizing/parsing it; every scan, mapping, extern,
and rewrite loop resets the label from the current module record (`pathP/pathL`
at module offsets 104/112). Loader-stage errors (root/module read, path,
cycle, missing module, module parse, scan, mapping, extern conflict, private
name, collision, and rewrite errors) print
`tier11: <label>:<line>:<col>: <message>[: <detail>]`. Stdin mode and CLI
errors before a file is known keep the inherited
`tier11: <line>:<col>: <message>`.

**Post-loader limit.** Immediately before `mlLoadProgram :11990` returns the
merged forms, it clears `mlDiagState` (`mlDiagSet 0 0`). Every later pass
(`monoForms`, `expandDataDecls`, literal lowering, elaboration, typecheck,
emit) therefore prints `tier11: <line>:<col>: <message>` with no file label,
matching parent s4 single-file diagnostics; it does not identify which module
a later-pass position came from. `M1g`/`M1h`/`M1d`/`M1e` check loader-stage
file labels; `M1k` fixture `err_late_arity` checks a later-pass arity error
prints `tier11: 3:26: arity mismatch` with no root or module file label and
byte-identical to parent s4 on the same single-file source. The state is reset
at the start of every compile; no state survives a compiler process.

---

## 5. Export-unit rules and synthesized names

- **Data unit.** `mlCollectDataEntry` adds the type entry, then
  `mlCollectDataVariants` adds one variant entry, one constructor entry
  (`synthCtorName`), one tag entry (`synthTagName`), and one accessor entry
  per field (`synthAccessorName`). All share the type's original
  `(uP, uL)` unit key and module id. `mlExportDataUnit` publishes every
  namespace entry matching that key, so exporting the type publishes the whole
  unit; private data publishes none. Importer type annotations, constructor
  calls, `match` patterns, tags, and accessors rewrite through the same
  original-to-target entries. `M1c` covers `mod_data`, `mod_redata`, and
  `mod_gen`; `M1d` rejects private data use.
- **Bytes unit.** `mlCollectBytesEntry` adds one `bytes` entry; exporting it
  puts that entry in the export map; importer `(addrOf name)` rewrites to the
  mangled data symbol. `M1c` `mod_bytes` writes two bytes via the imported
  symbol (`addrOf msg`); `M1d` rejects private bytes.
- **Externs.** Extern forms are collected separately per module
  (`mlCollectExternsModule`), compared by C name and signature
  (`mlExternSigsEqual :11891`; parameter names are not part of the signature),
  deduplicated, and emitted once. A module's external declarations are not
  importable; another module using an external without its own declaration
  fails with `private extern name`. `M1e` checks dedup with differing parameter
  names, conflict rejection, and private extern rejection.
- **Re-export.** A module's export map contains its local namespace entries
  only; an imported exported name is visible in its namespace, so listing it
  in `(export ...)` republishes the resolved entry; chained re-export works
  because mappings are built in dependency order. No export map is copied
  implicitly.

---

## 6. Asymptotic analysis and measurement plan

### 6.1 Derived loader complexity (as built)

Let `S` be total source bytes, `A` AST nodes after parsing, `M` modules, `U`
`use` imports, `R` search roots, `N` namespace entries per module, and `B` the
total rewrites/reads of global names.

| pass or structure | derived time | derived space | falsifier |
|---|---|---|---|
| CLI parsing and path validation | O(argc + bytes in paths) | O(idirs + root path) | work grows with source size before files are read |
| module search and reading | O(R) path builds and open attempts per unresolved identity plus bytes read; `mlBuildPath` O(root dir + id length); `readAll` O(file bytes) | O(S) source bytes retained in module records | missing search root scanned after a match; file read more than once per canonical identity |
| graph find/cycle checks | O(M) linear scan per load/use (`mlFindModByIdentity`, stack find), worst O(M^2) across M modules; O(1) per duplicate identity after found | O(M) module records and O(M) stack/use lists | a size where graph operations exceed quadratic in M, or duplicate identity reloads a file |
| scan and local collection | O(A + N * lookups) per module; namespace find is linear (`mlNsFindList`), worst O(N) per name; data unit entries are O(fields + variants) | O(N) entries per module; each entry 10 words at baseline record size | a module where lookup work grows faster than entries times references |
| mapping, collision, and extern merge | O(N_i * N_j) worst for linear `mlNsFindList` collision/export lookups across imports; extern dedup linear per declaration; O(total exports) copied | O(exports + externs) | conflicting signatures missed at large extern count or superlinear beyond quadratic |
| rewrite pass | O(A) node copies plus O(N) namespace lookup per global reference, worst O(A * N) | O(A) rewritten forms + temporary Surface copies | reference rewrite cost independent of namespace size/linear; local binder shadowing not respected |
| merge and handoff | O(forms) list appends and one flat output list | O(total forms) | downstream pass sees a module form or a missing export |

**Loader throughput claim:** no throughput claim is made. The measured
scaling in `FREEZE_READINESS.md` times the whole compiler process, which
includes existing parse, elaboration, typecheck, and emit passes; the
instrument cannot separate loader time from the inherited pipeline. The
measured table shows the process wall time at three sizes and is labeled as a
compile-time observation, not a loader throughput claim. **Falsifier for any
future linear-loader claim:** a loader-only instrument (for example call
counts or a loader-only timing harness) showing superlinear module or
namespace work beyond the bounds above.

### 6.2 Measurement plan (executed; results in FREEZE_READINESS)

- Command: `python3 talma_m1/measure-scaling.py`.
- The script builds the frozen m1 seed compiler from `talma_m1/frozen.clif` via
  `assembler/target/release/talma_assembler` and `cc`, generates three
  single-file sources (`M = 250, 500, 1000` total defns) and three
  multi-module sources (`K = 10, 20, 40` modules of 25 defns each = 250, 500,
  1000 total defns), runs one warm-up compile per fixture, then `N = 9` timed
  compiles of each fixture root.
- Conditions: each compile runs under `ulimit -v 4000000` (4 GB vmem compile
  cap), `timeout 60 s` per run, clean output to a pipe; host and tool versions
  are recorded in `FREEZE_READINESS.md`.
- Reported statistics per fixture: min, median, max, variance, stdev, CLIF
  byte length, and CLIF sha256. The output equality check records a stable
  emit per fixture across runs.
- Instrument limits: wall time uses `python3 time.perf_counter()` around a
  `bash` exec of the compiler, so it includes process startup, Python/bash
  spawn, kernel file I/O, tokenize/parse/load/rewrite/elaboration/emit, and
  pipe writes; it does not isolate the loader pass, does not measure CPU
  cycles or instructions, has no empty-process floor measurement, and uses a
  warm filesystem cache on one machine. The three points support only the
  recorded compile-time observation.

---

## 7. Gate plan and fixtures

Command `bash talma_m1/check-step.sh` copies the s4 gate body with header path
and label changes, preserves all inherited gates, and appends gates
`M1a`-`M1k`. `W6`'s s4 before-failing premise is adapted to build the s3
grandparent compiler from `talma_s3/frozen.clif` because m1's parent P is now
s4; the W6 positive, identity, and fault arms are unchanged. All other
inherited gates run unchanged.

Fixtures live under `talma_m1/test/` (107 files). Each new gate has positive
and negative arms and fire-on-fault arms that sed-mutate the compiler source,
require a nonempty change, rebuild a fault compiler from parent s4 via the
inherited `s1faultcomp`, and require the gate to fail under the induced fault.

- **M1a** file-mode root, root `%main` symbol, stdin byte-identity with s4,
  stdin `(use)` rejection, before-failing s4 rejection of stdin `(use)` with
  `unknown top-level form`, and parent file-argument ignored with empty stdin.
  Faults: flip stdin/file guard; open root O_WRONLY.
- **M1b** chain, duplicate import idempotence, re-export defn, lexical
  shadowing of imports by let/parameter/lambda/match binders, root-dir
  priority, `-I` order, `-I` after root, encoded identities with private
  same-name helpers, extern dedup, empty module. Faults: reverse root order;
  disable duplicate-import reuse; truncate identity encoding.
- **M1c** data export unit (construct, pattern, accessor, tag, type
  annotation), re-export data, generic data + generic defn + mono composition,
  bytes export via `addrOf`. Faults: corrupt variant declaration rename;
  corrupt pattern constructor resolution; corrupt defn parameter rewrite;
  corrupt bytes declaration rename.
- **M1d** private defn/bytes/data rejection, local/import collision, two-import
  collision, duplicate defn/data/bytes. Faults: disable private check; disable
  import collision check.
- **M1e** extern dedup with differing parameter names, conflicting extern
  signature rejection, private extern rejection. Fault: accept conflict as
  duplicate.
- **M1f** root `(export main)`, root without `main` compiles without `%main`,
  non-root define/export `main` rejection, duplicate root `main` rejection.
  Fault: misroute non-root main rule.
- **M1g** root/direct/indirect import cycle rejection, malformed use/export
  forms with file-label checks. Faults: disable cycle check; stop stripping
  `(use ...)`.
- **M1h** eleven bad module paths, missing module with searched roots, parse
  error in imported module with file label, CLI errors (missing root,
  non-suffix root, unknown option, missing `-I` value, `-I` without root,
  multiple roots, empty `-I`), unreadable root (root host condition skip).
  Fault: break `-I` option recognition.
- **M1i** fixed point `clif_B == clif_C`, frozen seed equals converged B emit,
  own CLIF has zero format prelude functions, source top-level
  `use`/`export` scan, and static fault of that scanner on an injected
  top-level `(use ...)`.
- **M1j** name precedence: positive fixtures for cross-module prelude `exit`
  (`mod_prec_exit`), cross-module private `formatInt` (`mod_prec_builtin`),
  imported exported `formatInt` (`mod_prec_export`), cross-module and
  within-module `String` annotations with private `data String`
  (`mod_prec_type`), and within-module defn named `formatInt`
  (`mod_prec_local`). Single-file parent s4 and child m1 stdin fixtures
  (`prec_single_exit`, `prec_single_builtin`) emit byte-identical CLIF and
  exit 0; before-failing parent s4 rejects the module root with `unknown
  top-level form`. Faults: disable prelude-extern exemption
  (`prec_extern`), disable call-head builtin precedence (`prec_builtin`),
  disable core-type precedence (`prec_core`); each breaks its positive
  fixture. Single-file combined `data String` is rejected by parent s4 with
  duplicate function (inherited `talmaDropString` collision), so that fixture
  has no parent stdin baseline and is covered by the file-mode positive and
  fault arms.
- **M1k** later-pass diagnostic: `err_late_arity` imported module arity error
  exits nonzero with `tier11: 3:26: arity mismatch`, no root or module file
  label, and matches parent s4 on the same single-file source (export line
  blanked to keep line numbers). Fault `diag_stale` skips the post-loader
  clear and fails the label-free assertion.

---

## 8. Decisions recorded and open items

**Decisions fixed by this tier.**

- Whole-program source modules; no separate compilation; compiler source
  single-file and blind fixed point.
- File root plus `-I` roots; root-dir-first search; stdin unchanged.
- `(use "...")`/`(export name ...)` parsed as existing S-expressions; no new
  lexer tokens.
- Deterministic mangling `<Cat>$$<encodedId>$$<name>` with category bytes
  D/B/T/V and `_XX` identity encoding; `$` separator composes with mono's
  `$` suffix.
- Data export unit includes type, variants, synthesized constructors, tags,
  and accessors; bytes export includes `addrOf`; externs remain private and
  deduplicate by C name and signature.
- Root `main` keeps the ELF symbol `main`; non-root main definitions/exports
  and duplicate root main are rejected; root signature validation is deferred
  to m2.
- Loader-stage file-mode errors carry module-file labels (`root path as
  given` or `<identity>.talma`) and line/column; post-loader errors carry
  line/column only and match parent s4; stdin mode retains the inherited
  `tier11` format.
- Builtin/call, core-type/type, and prelude-extern precedence follows the
  single-file pipeline; cross-module private checks exempt builtin, core-type,
  and prelude-extern names.
- Generic `defn`/`data` exports use the base identifier in `(export ...)`;
  parenthesized generic export names are not accepted by m1.

**Open items for later tiers or the auditor.**

- `talma_m2` validates root `main () i32` and
  `main (argc i32) (argv ptr) i32`; m1 accepts any root `main` signature that
  compiles in the inherited pipeline.
- `std/bytes` zero-copy String access, stdlib APIs, ABI probes, and the
  `talma_build.sh` driver remain m2-m8.
- Module aliasing/qualified names and `export *` remain open per the arc.
- Same-file-via-distinct-identity canonicalization (symlink/hardlink/realpath)
  is not implemented; identity is the path string and root identity is the
  basename. A later tier that needs physical-file unification must name the
  workload and add realpath/inode canonicalization.
- `externData` forms remain outside the m1 loader scope (pass-through with
  no loader rewrite/dedup/privacy checks); support waits for a named tool
  that needs C data globals.
- A later compiler migration to modules would make the fixed point
  discriminating and needs its own parent-support check.
- `bufPushDec` i64-min literal defect and F1 `errNonAscii` remain inherited
  findings owned by the next lexer/literal tier; this tier changes no lexer or
  literal code.
- The F3 data-without-malloc constraint of the inherited pipeline requires
  fixtures containing `(data ...)` or lambdas to declare `extern "malloc"`;
  m1 test fixtures follow that inherited constraint and do not change it.
