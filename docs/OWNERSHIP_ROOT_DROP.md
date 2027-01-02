# Compiler ownership and root-drop design record

This document records the current-state ownership graph, shared-handle rules,
release order, trap-path policy, and staged release plan for the remaining
compiler lifetime classes after tier `compiler-lifetime-raw-scratch` (#126).
The record is documentation only. It changes no compiler source, seed, gate,
benchmark timing, tier row, or tier tag, and it decides no implementation.

| item | value |
|---|---|
| baseline commit | `a989c8d1bcdf778486118ff3a7ba567ee844dac4` |
| seed | `current/frozen.clif` 2,501,041 bytes sha256 `fa89062b703dcfaa5658bd5d505cd44efaf4e11f7445d30c894359be536892a3` |
| compiler root source | `current/src/compiler.talma` sha256 `88b334a5f5d8c90de521e0d7b93b9053f575d5183b315fd472493a8caeaeadb2` |
| fixed-probe live class total | 9,096 blocks / 322,392 requested bytes (recorded frontier) |
| multi-compile per-cycle growth | 9,095 blocks / 322,360 requested bytes (recorded frontier) |
| self-compile live total | 1,381,005 blocks / 51,274,392 requested bytes (recorded #126 child result) |
| tracked status | F049 `carried`; F070 `carried`; T-C3 `not met` |
| scope | design record for the six remaining fixed-probe classes and analogous self-compile classes |

Claim labels used in this record are listed below. A measured claim names its
instrument and conditions. A recorded value comes from a named earlier tier or
dispatch and was not re-measured in this increment.

A derived claim names its premises and arithmetic step. A source-read claim is
a code-reading fact with file and line references. A labeled hypothesis names
its falsifier. No retaining pointer path was traced by a runtime instrument for
this record.

## Scope and baseline

The baseline repository is clean at `a989c8d`, and the seed and root-source
hashes above match the dispatch baseline. The frontier partition below is the
recorded frontier measurement supplied by the architect dispatch, not a new
implementer measurement. The fixed-probe classes sum exactly to the measured
probe total; the six-class residual is 0 blocks / 0 bytes.

| fixed-probe class | blocks | bytes | share of bytes | label |
|---|---:|---:|---:|---|
| persistent ADT graph cells | 5,584 | 204,912 | 63.6% | recorded frontier measurement |
| list state and final backing | 2,708 | 96,296 | 29.9% | recorded frontier measurement |
| residual emit and raw-scratch pairs | 695 | 18,176 | 5.6% | recorded frontier measurement |
| buffer state and final backing | 56 | 2,144 | 0.7% | recorded frontier measurement |
| loader environment pairs | 52 | 832 | 0.3% | recorded frontier measurement |
| `main` | 1 | 32 | 0.0% | recorded frontier measurement |
| total | 9,096 | 322,392 | 100.0% | derived sum, reconciles exactly |
| residual after six classes | 0 | 0 | 0.0% | derived from exact reconciliation |

Reconciliation arithmetic: 5,584 + 2,708 + 695 + 56 + 52 + 1 = 9,096 blocks,
and 204,912 + 96,296 + 18,176 + 2,144 + 832 + 32 = 322,392 bytes. The
per-cycle growth 9,095 blocks / 322,360 bytes equals the fixed-probe total
minus the `main` class 1 block / 32 bytes (derived). The self-compile total
1,381,005 blocks / 51,274,392 bytes comes from the #126 record; no fresh
six-class self split was measured at `a989c8d`.

The self-compile class split below uses recorded buckets from the #126 record.
The ADT, list, buffer, and loader buckets were recorded at earlier tiers and
were not independently re-measured at `a989c8d`. Their sum leaves a derived
residual for the emit and raw-scratch class; the residual is a recorded-model
category, not a new measurement.

| self-compile class | blocks | bytes | label |
|---|---:|---:|---|
| persistent ADT graph cells | 719,094 | 28,059,896 | recorded bucket, not freshly re-measured |
| list state and final backing | 372,294 | 14,527,056 | recorded bucket, not freshly re-measured |
| buffer state and final backing | 101,534 | 4,406,976 | recorded bucket, not freshly re-measured |
| loader environment pairs | 13,046 | 208,736 | recorded bucket, not freshly re-measured |
| emit and raw-scratch residual | 175,037 | 4,071,728 | derived by subtraction from the recorded total |
| total | 1,381,005 | 51,274,392 | recorded #126 child self-compile result |

Derived arithmetic for the self residual: 1,381,005 - (719,094 + 372,294 +
101,534 + 13,046) = 175,037 blocks, and 51,274,392 - (28,059,896 + 14,527,056
+ 4,406,976 + 208,736) = 4,071,728 bytes. No measured claim is made for that
residual split at `a989c8d`.

F049 and F070 remain `carried`, and T-C3 remains `not met`, because the
recorded live totals and per-cycle growth are above zero and the remaining
classes are unreleased. The instrument behind the recorded partition is the
scratch libc `malloc`/`free` interposer with `nm -n` return-address
attribution.

That instrument records requested bytes and one return address per
allocation; it cannot see retaining pointer paths, stack or static storage,
non-libc allocators, or overreads. Source-read facts in this record come from
the named `current/` files; no DWARF or runtime ownership attribution was
used.

## Owning root graph and declared persistent root set

The source-read graph has two kinds of owner: roots reachable from the
surviving `Program` and variant table, and phase-local roots whose handles are
dropped before later phases. Edge orientation starts at `Program` -> `fns`,
`data`, and `defns` lists, then list elements -> `FnEntry`, `DataEntry`, and
`DefnEntry`.

From entries the edges are `FnEntry` -> `FnSig` -> `params` list and return
`Type`, and `DefnEntry` -> body `Term` and captures list. Interior `Term`
edges go to child `Term`, `Type`, args and cases arrays; `Surface` -> `items`
list -> child `Surface`; `Type FnType` -> params array and return `Type`.
Environment chains point to their parent chain, name slices, and borrowed
`Type`/`FnSig` cells; lists point to element handles; buffers hold bytes
viewed by name slices.

The table maps each remaining class to allocation sites, owning structure,
release owner, and the phase at which the last reader finishes. Line
references are source-read facts at `a989c8d`.

| class | allocation sites and modules | owning structure and root | release owner | phase of last reader |
|---|---|---|---|---|
| persistent ADT graph cells | `types.talma:33 Token`, `:44 Surface`, `:88 Term`, `:125 FnSig`, `:129 FnEntry`, `:133 DataEntry`, `:179 DefnEntry`, `:188 Program`, `:219 Type`, `:233 CoreType`, `:256 CallConv`; `names.talma:113 makeSList` | `Program` root, `vt` root, parse token root, and intermediate `Surface` roots; shared cells are borrowed except one declared owner | named root owner per declared root set; variant-aware root drop for graph cells | parse (`Token`), elaboration/typecheck/bounds, and emit (`Term`/`Type`/`Surface` and `vEntry` field cells) |
| list state and final backing | `base.talma:224 listNew` (state cell and backing), `:240 listGrow` (growth frees superseded backing); per-function `fnRefs`/`dataRefs`/`paramSigs` created by `emit.talma:5916-5922` | list handle stored in `Program`/`Term`/`Type`/`Surface`/`vt`/`DefnEntry`/`FnSig`/`FnEntry` fields, or a phase-local list handle | the single declared list owner; all list state/backing release belongs to stage 7 through the list owner registry | emit for graph lists; parse for token list; loader rewrite for env lists; emit for per-function lists; `freeVtEntries` for `vt` entries |
| residual emit and raw-scratch pairs | `emit.talma:385 nameref`, `:405 namerefAdd`, `:419 collectRefs`, `:582 emitCtx`, `:630 eenvExtend`, `:677 feenvExtend`, `:718 feenvExtendLet`, `:5849 emitFunction`; `rc.talma:511 m2Decide`, `:828 borrowEnvAdd`, `:1376 litCollect`, `:1839 crwTermArgs`, `:2175 collectLambdas`, `:2309 wrapRcIncTerm`; `prelude.talma:35 externName`, `:341 lowerExpr`, `:373 lowerStringLits`; `names.talma:57 synthTagName`, `:69 synthDropName`, `:77 synthCtorName`, `:104 synthAccessorName`; `elab.talma:59 parseFnTypeForm`, `:97 scopeExtend`, `:675 buildMatchBinds`; `unroll.talma:178 substArgs`, `:294 inlineLeafCalls`, `:521 leafTableBuild`, `:682 inlineRewriteArgsScan`, `:715 inlineRewriteCasesScan`; `data.talma:218 expandVariant`, `:309 expandDataDecls`, `:625 emitTagReadTerm`; `types.talma:421 param`, `:431 caseCell`, `:478 fnTableNew`, `:658 tEnvExtend`, `:854 fnSigToFnType` | phase-local tuple cells, emit ctx/environment chains, raw arrays; graph-owned arrays are owned by the containing `Term`, `Surface`, `Type`, or list element owner | phase frame owner for local tuples/chains; owning `Term`/`Surface`/`Type`/`entry` owner for graph-owned arrays | emit for emit locals and graph-owned arrays; loader/expansion/elab/RC/types phases for local chains and return tuples |
| buffer state and final backing | `base.talma:14 bufNew`, `:34 bufGrow`, `:278 readAll`; `loader.talma:144 mlEncodeId`, `:156 mlMangleName`, `:461 mlBuildPath`, `:475 mlMakeLabel`; `names.talma:57-107` synthesis buffers; `rc.talma:1332 ownedTempName` | surviving buffer state cell owns final backing; name and label slices in module, `Surface`, `Term`, `vEntry`, and environment fields are borrowed views | declared buffer owner for each surviving buffer; existing root owners for output and source buffers | post-emit after all slice readers; output/source buffers at existing root cleanup after terminal write |
| loader environment pairs | `loader.talma:1428 mlEnvAdd`, `:1484 mlTypeParamEnvList`, `:1492 mlTypeParamEnvGo`, `:195 mlPair`, `:1471 mlRewriteParams`, `:1418 mlPushCopy` | pair cells are created once and copied by reference into each `mlPushCopy` environment list; the same list handle can serve as value and type environment; pair fields are unowned source slices | module-rewrite pair owner registry records each pair allocation once (stage 1); stage 7 list owner registry records each list state cell once by handle value | loader module rewrite, after last value/type environment lookup, before `mlLoadProgram` returns |
| `main` | recorded `main` bucket 1 block / 32 bytes; `compiler.talma:18 main` has no direct `malloc` call in source-read | declared persistent process root with bound 1 block / 32 bytes | process owner; no release planned in this design | process exit; per-cycle growth excludes this 1 block / 32 bytes |

The 32-byte code-writer cell allocated at `emit.talma:23 cwMake` is already
released by `emit.talma:70 cwRelease` called at `compiler.talma:109`. It is an
existing root-cleanup owner and is not in the remaining residual class or any
release stage.

The declared persistent heap root set for the fixed probe is the recorded
`main` class with bound 1 block / 32 bytes per process and per multi-compile
cycle. The source-read model does not attribute that allocation to a direct
`malloc` site in `compiler.talma:18 main`; it is carried as a declared root
with an explicit unattributed-site category.

A labeled hypothesis is that the block is process startup or runtime state
outside the compiler source modules; its falsifier is an allocation-site
attribution at `a989c8d` that maps the block to a named compiler symbol and
allocation site. Non-heap static storage, including the 16-byte `mlDiagState`
at `diag.talma:11` and stack or read-only data, is outside the libc interposer
record and is not a heap root.

The `loader` class in the table covers only `mlEnvAdd`/`mlTypeParamEnvGo`
environment pair cells. Their environment list state and backing stay in the
list class and stage 7; stage 1 frees pair cells only and does not free list
state or backing.

Loader module records, context records, mapping entries, root and include-dir
pairs, stored export/extern tuple cells, and the stored loader list state and
backing have existing release sites at `loader.talma:2278 mlReleaseStoredRecords`,
`:2399 mlReleaseAllocRecords`, `:2336 mlFreeModuleAllocRecordsGo`,
`:2377 mlFreeContextRecord`, `:2354 mlFreeRootPairsGo`, and
`:2315 mlFreeLocalPairsList`. They contribute zero live blocks at exit in the
recorded attribution.

The recorded probe residual of 695 blocks / 18,176 bytes has no internal
split in the dispatch partition. The recorded sub-buckets below split it by
site and lifetime class; the split is derived from recorded values and is not
a fresh `a989c8d` measurement. The recorded sub-buckets sum to 695 blocks and
18,200 bytes, 24 bytes above the recorded 18,176-byte residual. The 24-byte
difference is recorded as an unresolved sub-class difference; stage
projections use the frontier arithmetic below and note the difference.

| residual sub-class | sites | blocks | bytes | lifetime class |
|---|---|---:|---:|---|
| emit phase-local residual | recorded #125 child emit residual: env/ctx, nameref, transient arrays, tiny lookup pairs, structural tuples, 4-tuple `k49aEmitFastRoot` | 247 | 7,056 | phase-local emit |
| other phase-local raw scratch | `elab.talma:97 scopeExtend` 75/1,800; `types.talma:658 tEnvExtend` 150/4,800; `prelude.talma:373 lowerStringLits` return pair 1/16; `data.talma:309 expandDataDecls` return tuple 1/16 | 227 | 6,632 | phase-local |
| graph-owned raw scratch | `rc.talma:1839 crwTermArgs` 143/2,672; `unroll.talma:682 inlineRewriteArgsScan` 4/64; `types.talma:421 param` 74/1,776 | 221 | 4,512 | graph-owned |
| derived sub-bucket sum | recorded values above | 695 | 18,200 | derived, 24 bytes above the 18,176 frontier bucket |

Names pairs, `emitTagReadTerm`, owned-temp tuples, and other recorded raw
scratch sub-buckets have no separate probe value in the dispatch partition;
the residual arithmetic leaves no unassigned blocks in the 695-block bucket
when the recorded sub-buckets above are used. Their self-compile recorded
values appear in the stage projections where available. A fresh
allocation-site attribution at a later implementation tier must resolve the
24-byte difference or state the source delta.

## Shared-handle, borrow, and slice-lifetime rules

A raw handle is an `i64` address of a cell, backing block, or tuple. Raw
handles in the compiler source carry no language-level ownership token; the
ownership rule in this record assigns one owner to each allocation and treats
every other copy as a borrow. A shared handle or borrowed slice is valid only
while its owning block is live. Release happens through one named owner, no
free occurs through a borrowed handle, no block is freed twice, and no block
is used after free.

- List handle rule: the owner is the binding, field, or root that holds the
  list state cell. The state cell owns the final backing block; list elements
  are handles owned by their own classes, not by the list. `listGrow` frees the
  superseded backing after copying and updating the state cell
  (`base.talma:240`). Any alias or element view into the old backing is stale
  after growth or final release. A list handle copied by value, including a
  list used as both value and type-parameter environment, is one allocation;
  the list owner registry records each state cell once by handle value and
  frees each backing and state cell once without reading or freeing elements.
- Buffer handle rule: the owner holds the buffer state cell, and the state
  cell owns the final backing block. A slice `(ptr, len)` stored in a module,
  `Surface`, `Term`, `vEntry`, or environment field is a borrowed view of that
  backing. The backing stays live until the last slice reader finishes; free
  of the state or backing invalidates every slice into it. `bufGrow` frees the
  superseded backing after copying and updating state (`base.talma:34`).
- ADT cell rule: one declared root or containing cell owns each ADT cell.
  `Term`, `Type`, `Surface`, `FnSig`, `FnEntry`, `DataEntry`, `DefnEntry`, and
  `Program` fields that hold handles are owned children when the field is a
  typed owned field in `types.talma`, and borrowed handles when the field is a
  raw `i64` copy. Shared `Type` cells, `Surface` field cells referenced by
  both a forms tree and `vEntry.fields`, and `Term` handles copied by rewrite
  passes are borrows except for the one declared owner. An eligible leaf ADT
  cell has no typed ADT child field and no raw array or list field that owns
  child handles or arrays; eligible leaf variants are enumerated under stage 5.
  Leaf ADT cells are released before full graph root drop, and parent slots are
  not dereferenced after their leaf child is released.
- Module and `Surface` slice rule: module label, encoded-id, mangled-name,
  namespace, export, and type-name slices are borrowed views into source
  buffers, argv, or loader and synthesis buffer backings. No code frees a
  slice. Loader cleanup frees stored loader tuple cells and records without
  dereferencing slice bytes (`loader.talma:2278`, `:2399`). A surviving buffer
  whose slices are stored in `Surface` or `Term` fields is released after all
  slice readers and before `Surface` or `Term` teardown.
- `nameref` and environment rule: a `nameref` tuple at `emit.talma:385` holds
  name slices borrowed from source or synthesis buffers. Its containing owner
  is the `fnRefs` or `dataRefs` list created in `emitFunction`
  (`emit.talma:5849`); stage 2 releases the tuple cells after `emitFunction`
  last read, and stage 7 releases that list state and backing.
  The `eenv`, `feenv`, and `emitCtx` chains at `emit.talma:582-718` own only
  their cons or tuple cells, not the borrowed `Term`, `Type`, `FnSig`, or name
  slices. `scopeExtend` (`elab.talma:97`), `tEnvExtend`
  (`types.talma:658`), and `borrowEnvAdd` (`rc.talma:828`) own only their
  chain cells; their parent pointers, name slices, and `Type` handles are
  borrowed.
- Loader environment pair rule: `mlEnvAdd` creates one fresh pair with
  `mlPair` and calls `mlPushCopy env (mlPair ...)`, and `mlPushCopyGo` copies
  existing pair handles by reference into the new list (`loader.talma:1418-1433`).
  A pair cell can appear in several descendant env lists, and one list handle
  can serve as both value and type-parameter environment. Pair cells are owned
  by one module-rewrite pair owner registry that records each allocation once;
  copied lists hold borrowed handles. Stage 1 frees each pair cell once from
  that registry, never by walking copied lists. Environment list state and
  backing cells belong to stage 7 and are recorded once by handle value in the
  list owner registry, then released without reading or freeing elements.
- Raw array rule: args arrays, cases arrays, `param` tuples, `caseCell`
  tuples, and Type-only arrays created by `crwTermArgs`, `substArgs`,
  `buildMatchBinds`, `parseFnTypeForm`, `fnSigToFnType`, `emitTagReadTerm`,
  and `expandVariant` are owned by the containing `Term`, `Surface`, `Type`,
  or list element owner when stored in a graph field. Their elements are
  borrowed or owned by their declared element owner; the array owner frees
  the array once after all readers finish and does not free borrowed
  elements through it. Stage 6 looks up each child handle from a raw array or
  list in the pre-release class/owner registry and never dereferences a leaf
  cell already freed in stage 5.

## Release order and phase boundaries

The pipeline phases are defined from `compiler.talma:18` and the module
entry points. Release points below preserve every shared-handle and
slice-lifetime rule above.

| phase | source-read boundary | permitted release point for each class |
|---|---|---|
| load | `mlLoadProgram` (`compiler.talma:22`); per-module `tokenize` (`lexer.talma:313`), `parseUnit` (`parser.talma:152`), module rewrite (`loader.talma:1428`, `:1492`); loader record cleanup at `loader.talma:2278`, `:2399` before return | loader env pair cells once through the module-rewrite pair owner registry and environment list state/backing once through the stage 7 list owner registry, after the last value/type lookup and before `mlLoadProgram` returns; parse token cells after `parseUnit`; stored loader records at existing loader cleanup |
| expansion, lowering, and prelude | `monoForms`, `expandDataDecls` (`data.talma:309`), `lowerStringLits` (`prelude.talma:373`), prelude injection, `appendDropWalkers` | phase-local return tuples and chains after their last read; synthesis buffer state and backing stay live while their slices are stored in `Surface`/`Term` fields; `vEntry` records stay live until `freeVtEntries` |
| elaboration and RC | `elaborate` (`elab.talma:1027`), `unrollDefns`, `captureRewriteDefns` (`rc.talma:13`), `inlineLeafCalls` (`unroll.talma:294`), `liftLambdas`; borrow-sig table freed at `rc.talma:34` | phase-local scope, type-environment, borrow-environment, and return-pair cells after their last read; graph-owned arrays stay with their containing graph cell; `borrowEnvAdd` cells released at the end of the RC frame that created them |
| typecheck | `typeCheck` (`typecheck.talma:14`) | type-check `tEnv` chain cells after the body walk returns; graph-owned `Type` cells stay in the graph |
| bounds | `irBoundsInline` (`compiler.talma:101`) | no new retained class is assigned here; existing phase-local release points remain |
| emit | `bufNew 4096`, `cwMake` (`emit.talma:23`), `emitTargetMarker`, `emitProgram` (`emit.talma:6066`), terminal `write` (`compiler.talma:107`) | per-function emit env/ctx/nameref/tuple/array cells after `emitFunction` last read; per-function `fnRefs`/`dataRefs`/`paramSigs` list state/backing only through the stage 7 list owner registry after `emitFunction` last read; surviving buffers after all slice readers; graph release starts only after `emitProgram` |
| root cleanup | `mlFreeOutputBuffer` (`loader.talma:2227`), `cwRelease` (`emit.talma:70`), `mlFreeSourceBuffers` (`loader.talma:2241`), `freeVtEntries` (`types.talma:342`), return 0 (`compiler.talma:108-112`) | existing output buffer, coder-writer cell, source buffers, and `vEntry` order preserved; surviving buffers before module/Surface/Term teardown; leaf ADT cells before full graph root drop; graph-owned arrays with their owning cells; list state/backing after graph traversal and after `freeVtEntries` for the `vt` list |

Ordering constraints are stated explicitly:

1. Buffers with slices stored in module or `Surface` fields are released after
   all slice readers finish and before module or `Surface` teardown. The
   current loader frees module records without reading slice bytes; graph
   teardown must likewise not dereference name, label, or type slices after
   buffer release.
2. List backings are released after all readers of list contents. A list
   backing used during graph root traversal stays live until the traversal has
   read its element handles; freeing a list backing does not free element
   cells and does not dereference stale element handles after release. Shared
   list handles are deduplicated by state-cell value in the list owner registry
   so each state cell and final backing is freed once.
3. Before any leaf release, a class/owner registry keyed by handle value is
   built while all graph cells are live; it records whether each cell is an
   eligible leaf or an interior cell and which reference owns release. Stage 5
   frees only eligible leaf cells after their last reader and before full graph
   root drop. Stage 6 consults the registry to skip freed leaf handles without
   reading or dereferencing them; it never calls tag or field accessors on a
   freed cell.
4. Graph-owned raw arrays and `param`/`caseCell` tuples are released once by
   their containing cell or list element owner after graph readers finish and
   before the owning cell is freed. Stage 6 reads child handles from those
   arrays while the array is live and skips entries the registry records as
   leaf-freed or already freed without dereferencing the child cell.
5. The existing root sequence `mlFreeOutputBuffer`, `cwRelease`,
   `mlFreeSourceBuffers`, `freeVtEntries` is preserved. Source-read
   `cwRelease` frees only the 32-byte coder-writer cell and does not read the
   output-buffer handle after `mlFreeOutputBuffer`; `mlFreeOutputBuffer` frees
   the backing before the state cell; `mlFreeSourceBuffers` frees each source
   buffer, then source-list backing, then source-list state cell;
   `freeVtEntries` frees `vEntry` cells without reading fields, leaving the
   `vt` list state/backing to the list stage.
6. A release point never runs before the last read of any handle, element,
   name slice, or type handle it invalidates. A stage that cannot identify a
   single owner for a shared cell or backing does not free it and treats it as
   a residual to resolve under the STOP condition.

## Acyclicity and declared cycle handling

Under the source-read ownership model the retained compiler graph is acyclic
for the `Program` root and the declared `vt`, parse-token, forms, and
phase-local roots. Edge orientation is `Program` -> `fns`/`data`/`defns`
lists -> `FnEntry`/`DataEntry`/`DefnEntry` -> `FnSig`/`Type`/`Term`/`Surface`
cells; `Type FnType` -> params array and return `Type`; `Surface` -> items
list -> child `Surface`.

Environment chains point to their parent chain and borrowed `Type`/`FnSig`
cells; lists point to element handles; buffers provide sliced bytes. Parent
pointers go only from child chain cells to earlier chain cells, and no child
`Term`, `Type`, `Surface`, list element, or buffer slice points back to its
parent. Loader module import edges are cycle-checked during load
(`mlFindModByIdentity` and `mlErrCycle` in `loader.talma`), and loader module
records are freed inside `mlLoadProgram`.

Sharing produces DAG nodes, not cycles, in the source-read model: `Type`
cells can be referenced by multiple environments or signatures; `Surface`
field cells can be referenced from a forms tree and `vEntry.fields`; `Term`
handles can be copied across rewrite passes; `nameref` tuples and env chains
hold borrowed slices. A shared cell's single owner is declared by root class;
other references are borrows and do not extend or end its lifetime. The
retaining pointer paths were not traced at runtime, so the acyclicity claim
is a source-read claim and the hidden-cycle risk is a labeled hypothesis.

Hypothesis: no retained block is kept alive by a reference cycle that
refcounting or owner-root traversal cannot collect. Falsifier: a later
retention-path trace or a fire-on-fault arm shows a cycle, a shared block with
no single owner, or a block unreachable from every declared root but still
live at exit.

Handling if the hypothesis fails: use declared root traversal with the owner
table per class and do not free shared cells through borrowed handles. If safe
release would require GC, arena allocation, a runtime change, or an owned
raw-handle type beyond the trusted base, STOP and report instead of adding
that machinery. This record adds no GC, arena, runtime, or language change.

## Trap-path policy

The fixed human decision for trap paths is recorded here. Traps are noreturn
process exits: generated `exit 136` / `exit 137` traps and fatal diagnostics
(`diag.talma:44 lexDie` and `:59 mlDie` call `exit 1` in source-read; emitted
trap blocks come from the `cwcTrap` path at `emit.talma:378`). No owned-token
drop is required on a trap path, and tokens live at halt are not a leak
because the process terminates.

Dead-arm drop placement applies only to non-trap arms. Leak closure applies to
normal-completing paths only, and a normal release stage does not add drop
code to a noreturn arm. Revisit this policy only if traps become recoverable
or embeddable.

## Staged candidate split

Each stage below is a separate later implementation tier; this document
decides no implementation. The order is chosen so every stage releases only
cells, arrays, backings, or chains whose last reader has finished and whose
owner is named, while lists and graph cells needed for traversal stay live
until their own stage. The split differs from a single residual stage by
separating phase-local residual scratch from graph-owned raw scratch because
graph-owned arrays cannot be released safely until the owning graph cells are
torn down.

Every stage uses the same bounded acceptance and measurement gate: before and
after fixed-probe attribution at the same normalized compiler path and caps;
before and after multi-compile N=6 on the fixed input with byte-identical CLIF
each cycle; fresh parent/child self-compile on the same child source with
byte-identical seed and exact attribution to the released code.

The gate also requires the engine gate seven rows with equal output hashes
within the existing allowance, and compiler cost metrics (`.text`, own-source
source bytes, own-source CLIF bytes, wall time, peak RSS). It requires zero
invalid free, zero double free, and zero invalid access from the interposer,
plus Valgrind `--leak-check=no` invalid-access evidence and a
`--leak-check=full` summary. Leak closure is claimed only for normal-completing
paths and declared roots.

Every stage requires fire-on-fault arms for removed free, double free, stale
slice or reference, and wrong release order; each fault arm must be rejected
by its expected observable, rather than only by a compile failure.

| stage | classes and ownership sites | release owner and phase boundary | preconditions | derived projection (fixed probe / self / per-cycle) |
|---:|---|---|---|---|
| 1 | loader environment pair cells: `loader.talma:1428 mlEnvAdd`, `:1492 mlTypeParamEnvGo`, `:195 mlPair`, `:1471 mlRewriteParams`, `:1484 mlTypeParamEnvList`; pair cells only, not list state/backing | module-rewrite pair owner registry records each pair allocation once; releases pair cells once after last value/type environment lookup and before `mlLoadProgram` returns | pair fields are unowned source slices and are not freed; no pair handle escapes into returned forms, `Surface`, `Term`, or `Program`; copied env lists hold borrowed pair handles and release never walks copied lists; env list state/backing is owned only by stage 7 | probe removes 52 blocks / 832 bytes (52 sixteen-byte pair cells); per-cycle removes 52 / 832; self recorded class removes 13,046 / 208,736 pair cells (derived from recorded buckets) |
| 2 | emit phase-local structures: `emit.talma:385 nameref`, `:405 namerefAdd`, `:419 collectRefs`, `:582 emitCtx`, `:630 eenvExtend`, `:677 feenvExtend`, `:718 feenvExtendLet`, `:5849 emitFunction`; recorded #125 emit residual env/ctx, nameref tuple elements, transient arrays, tiny lookup pairs, structural tuples, `k49aEmitFastRoot`. Per-function `fnRefs`/`dataRefs`/`paramSigs` list state and backing created at `emit.talma:5916-5922` are not in stage 2 and are owned only by stage 7. The `emit.talma:23 cwMake` coder-writer cell is listed for provenance only and is not released by this stage; `emit.talma:70 cwRelease` at `compiler.talma:109` owns it | emit owner; after each `emitFunction` body emit and after `emitProgram` last read; before root cleanup | borrowed `Term`/`Type`/`FnSig` pointees are not freed; output buffer and coder-writer cell retain their existing owners and are not freed again; no emit handle escapes into `Program`; no list state cell or backing is freed by this stage (list state/backing is owned only by stage 7) | probe derived removal 247 blocks / 7,056 bytes (recorded #125 emit residual: env/ctx 108/5,376, nameref 37/592, transient arrays 102/1,088; excludes the coder-writer cell and per-function list state/backing; not freshly measured at `a989c8d`); per-cycle same 247 / 7,056; self recorded removal 49,429 / 1,369,512 (recorded #125 child residual) |
| 3 | other phase-local raw scratch: `elab.talma:97 scopeExtend`, `types.talma:658 tEnvExtend`, `rc.talma:828 borrowEnvAdd`, `prelude.talma:373 lowerStringLits` final return pair, `names.talma:57-104` synthesis tuple cells, `data.talma:309 expandDataDecls` return tuples, `rc.talma:1331-1339 ownedTempName`/`ownedTempEntry` tuples | phase owner of the frame that created each chain or tuple; at the end of that phase after last read | chain/tuple cells are not stored in returned `Program`, `vt`, `Surface`, or `Term` fields; name slices remain owned by surviving buffers; synthesis buffers stay live for later readers; parent/name/type references are borrowed | probe derived removal 227 blocks / 6,632 bytes from recorded sub-buckets (scope 75/1,800; `tEnvExtend` 150/4,800; `lowerStringLits` 1/16; `expandDataDecls` 1/16); per-cycle same; self recorded removal 90,130 blocks / 2,009,576 bytes from recorded buckets (`scopeExtend` 13,586/326,064; `tEnvExtend` 28,492/911,744; `borrowEnvAdd` 259/6,216; names 47,618/761,888; owned-temp 108/2,592; data expand 67/1,072) |
| 4 | buffer state and final backing: `base.talma:14 bufNew`, `:34 bufGrow`; `loader.talma:144 mlEncodeId`, `:156 mlMangleName`, `:461 mlBuildPath`, `:475 mlMakeLabel`; `names.talma:57-107` synthesis buffers; `rc.talma:1332 ownedTempName`; existing output and source buffer owners remain at their current sites | declared buffer owner per surviving buffer; after emit and all slice readers, before `Surface`/`Term` teardown; output and source buffers at existing `mlFreeOutputBuffer`/`mlFreeSourceBuffers` order | every slice reader has finished; no buffer is freed through a slice or borrowed handle; no module or `Surface` teardown reads a slice after free; owner retains the state cell handle until release; `bufGrow` old-backing free preserved | probe removes 56 blocks / 2,144 bytes; per-cycle removes 56 / 2,144; self recorded removal 101,534 / 4,406,976 (recorded bucket) |
| 5 | leaf ADT cells only from the eligible variants: all `Token` variants; `Surface` `SInt`, `SIdent`, `SString`, `SByteList`; `Term` `TLitInt`, `TVar`, `TAddrOf`, `TFnRef`; `Type` `DataType`; all `CoreType` variants; all `CallConv` variants; `DataEntry`. Excluded as non-leaf because they hold typed ADT child fields or raw array/list fields: `Surface SList`; `Term TLet`, `TIf`, `TCall`, `TTailCall`, `TSwitch`, `TTuple`, `TGetField`, `TBuiltin`, `TCallIndirect`, `TTailCallIndirect`, `TLambda`; `Type Prim`, `Type FnType`; `FnSig`, `FnEntry`, `DefnEntry`, `Program` | token leaves owned by the parse token root and freed after `parseUnit`; graph leaf cells owned by declared root owners and a class/owner registry keyed by handle built while all reachable graph cells are live; graph leaf release after emit and buffer last reads, before stage 6 full graph root drop | an eligible leaf has no typed ADT child field and no raw array or list field that owns child handles or arrays; shared leaf cells have one registry owner and other references are borrows; stage 6 skips freed leaf handles by registry lookup without dereferencing them; graph registry stays live through stage 6 and is freed in stage 6 | probe removes only the eligible leaf subset of the 5,584 / 204,912 ADT bucket; the leaf/interior split is not freshly measured at `a989c8d`, so stage 5 projection is bounded at most 5,584 / 204,912 and stage 5 plus stage 6 combined remove the entire bucket with no double count; per-cycle same combined share; self stage 5 plus stage 6 combined remove the recorded ADT bucket 719,094 / 28,059,896 |
| 6 | remaining non-leaf ADT graph cells and graph-owned raw scratch: the excluded variants listed in stage 5 (`Surface SList`; `Term TLet`, `TIf`, `TCall`, `TTailCall`, `TSwitch`, `TTuple`, `TGetField`, `TBuiltin`, `TCallIndirect`, `TTailCallIndirect`, `TLambda`; `Type Prim`, `Type FnType`; `FnSig`, `FnEntry`, `DefnEntry`, `Program`) plus any reachable leaf cell not released in stage 5; `rc.talma:1839 crwTermArgs`, `unroll.talma:178 substArgs`, `:682 inlineRewriteArgsScan`, `:715 inlineRewriteCasesScan`, `elab.talma:59 parseFnTypeForm`, `:675 buildMatchBinds`, `data.talma:625 emitTagReadTerm` arrays/tuples, `types.talma:421 param`, `:431 caseCell`, `:854 fnSigToFnType` arrays/tuples, and other graph-owned raw scratch | root owner of `Program`, `vt`, and the class/owner registry built before stage 5; after emit, buffer release, and stage 5 leaf release; before stage 7 list state/backing release | every graph reader has finished; registry lookup by handle value skips stage 5 freed leaf handles and already-freed shared cells without reading or dereferencing them; traversal frees each remaining interior cell and attached raw array once; borrowed handles are not freed; list backings used for traversal stay live; existing `freeVtEntries` release of `vEntry` cells is preserved; registry is freed within this stage | stage 6 removes the complementary non-leaf share of the 5,584 / 204,912 ADT bucket plus 221 blocks / 4,488 bytes graph-owned raw scratch (frontier residual 695/18,176 minus recorded 247/7,056 emit and 227/6,632 phase-local shares); recorded sub-buckets sum 221/4,512, 24 bytes higher; stage 5 plus 6 combined probe removal is 5,805 blocks / 209,400 bytes with no double count; per-cycle same combined share; self stage 6 removes the complementary ADT share plus recorded graph-owned raw sub-buckets listing 22,742 blocks / 447,680 bytes (derived recorded sum; `crwTermArgs` self value not recorded), with stage 5 plus 6 combined recorded removal 741,836 / 28,507,576 |
| 7 | list state and final backing only: `base.talma:224 listNew`, `:240 listGrow`; phase-local token list, loader env list state/backing from the module-rewrite list owner registry (pair cells freed in stage 1; each shared list handle recorded once by value, including a list used as both value and type environment), per-function emit lists created by `emit.talma:5916-5922` through the emit list owner registry after `emitFunction` last read, transform lists; graph-owned lists in `Program`, `Term`, `Type`, `Surface`, `vt`, `FnEntry`, `FnSig`, `DefnEntry`; `vt` list after `freeVtEntries` | single declared list owner per list; list owner registry keyed by state-cell handle records each list allocation once; phase-local lists at their phase end after last read; loader env list state/backing at end of module rewrite after stage 1 pair free and before `mlLoadProgram` returns; per-function emit list state/backing after `emitFunction` last read; graph-owned lists after stage 6 root traversal has read elements; `vt` list after `freeVtEntries`; backing then state cell | all element readers have finished; element cells are owned by stages 1, 2, 5, 6 or separate declared owners and are not freed through the list; each shared list state cell appears once in the registry; no list element is dereferenced or freed by stage 7; final backing freed once and state cell freed once; existing `listGrow` old-backing free preserved | probe removes 2,708 blocks / 96,296 bytes (includes loader env list state/backing and per-function emit list state/backing, not double-counted in stage 1 or stage 2); per-cycle removes 2,708 / 96,296; self recorded removal 372,294 / 14,527,056 (recorded bucket) |

Stage 5 leaf release and stage 6 full graph root drop are separate tiers
because eligible leaf cells have no typed ADT child field and no raw array or
list field, while interior cells need a variant-aware root walk that also owns
attached raw arrays and shared-cell classification. Both stages use one
class/owner registry keyed by handle value, built while all reachable graph
cells are live before stage 5 release. The registry records class and owner,
marks freed handles, and lets stage 6 skip stage 5 freed leaves without
dereferencing them.

Stage 1 and stage 7 are aligned by class: stage 1 owns only loader env pair
cells through the module-rewrite pair registry, and stage 7 owns all list
state/backing through the list owner registry. Stage 2 owns only nameref tuple
elements, env/ctx cells, and transient arrays; per-function
`fnRefs`/`dataRefs`/`paramSigs` list state/backing created at
`emit.talma:5916-5922` belong only to stage 7.

Stage 7 list state/backing release is a separate tier because graph traversal
must read list element handles before the backing is freed, and phase-local
lists need release hooks at their own phase boundaries.

A stage tier may implement only its listed class and owner sites. The pair,
list, and class/owner registries use existing `list` and `malloc`/`free`
source mechanisms and add no language or runtime primitive; each registry is
bounded to its phase or release stage and is measured and freed in that
stage.

Every stage also has these fire-on-fault requirements stated explicitly:

- removed free: omitting one required `free` leaves the released class live
  and is rejected by the stage's interposer/attribution check;
- double free: freeing the same class twice, or freeing through both a list
  owner and an element owner, is rejected by Valgrind and the interposer;
- stale slice or reference: reading a name slice, leaf cell, list element, or
  borrowed handle after its owning block is freed is rejected by Valgrind
  `--leak-check=no` and the stage's behavioral arm;
- wrong release order: freeing a buffer before its slice reader, a list
  backing before its element reader, a leaf before its last reader, or an
  interior cell before its leaf or array owner is rejected by a targeted
  ordering arm and Valgrind.

## Expected effect on counts

All numbers in this section are derived projections from the recorded frontier
and recorded class buckets. They are not measurements and not a promise that
T-C3 becomes `met`. Each stage releases its listed bucket and leaves every
declared persistent root and unreleased class live. A later measured tier that
differs from a recorded bucket without a stated source delta falsifies the
projection.

| stage | probe removal | projected probe remaining | per-cycle removal | projected per-cycle remaining | self removal | projected self remaining |
|---:|---:|---:|---:|---:|---:|---:|
| baseline | none | 9,096 / 322,392 | none | 9,095 / 322,360 | none | 1,381,005 / 51,274,392 |
| 1 | 52 / 832 | 9,044 / 321,560 | 52 / 832 | 9,043 / 321,528 | 13,046 / 208,736 | 1,367,959 / 51,065,656 |
| 2 | 247 / 7,056 | 8,797 / 314,504 | 247 / 7,056 | 8,796 / 314,472 | 49,429 / 1,369,512 | 1,318,530 / 49,696,144 |
| 3 | 227 / 6,632 | 8,570 / 307,872 | 227 / 6,632 | 8,569 / 307,840 | 90,130 / 2,009,576 | 1,228,400 / 47,686,568 |
| 4 | 56 / 2,144 | 8,514 / 305,728 | 56 / 2,144 | 8,513 / 305,696 | 101,534 / 4,406,976 | 1,126,866 / 43,279,592 |
| 5 plus 6 | 5,805 / 209,400 | 2,709 / 96,328 | 5,805 / 209,400 | 2,708 / 96,296 | 741,836 / 28,507,576 | 385,030 / 14,772,016 |
| 7 | 2,708 / 96,296 | 1 / 32 | 2,708 / 96,296 | 0 / 0 | 372,294 / 14,527,056 | 12,736 / 244,960 |

Stage 5 and stage 6 projections are combined because the recorded frontier
partition does not split the ADT bucket into eligible leaf and non-leaf cells.
Stage 5 removes only the eligible leaf subset; stage 6 removes the
complementary non-leaf subset plus 221 blocks / 4,488 bytes graph-owned raw
scratch.

The two stages together remove 5,805 blocks / 209,400 bytes on the probe per
the combined row. A stage 5 implementation tier measures its own leaf/interior
split before claiming a separate numeric removal; stage 6 must not free a leaf
cell already freed by stage 5, and the combined projection is not credited
twice.

The cumulative probe projection after stage 7 is the declared `main` root 1
block / 32 bytes, and the cumulative per-cycle projection is 0 blocks / 0
bytes because the recorded per-cycle growth already excludes that process
root. The cumulative self projection after stage 7 leaves 12,736 blocks /
244,960 bytes derived from recorded-bucket arithmetic; that residual is not
attributed by the recorded self sub-buckets and must be measured and assigned
in a later tier.

The self residual is not a claim that only the `main` root remains on
self-compile. T-C3 requires zero per-cycle growth, stable peaks, positive
allocation, output equality, validity, and separately enumerated bounded
persistent state under `docs/PERFORMANCE_MILESTONE.md`; this record does not
claim T-C3 `met` or predict peaks.

The falsifier for each projection is a later measured tier whose fixed-probe,
per-cycle, or self-compile removal differs from the recorded bucket or
derived share without a recorded source delta, or whose measured result
leaves a block that the owner map cannot attribute to a declared root or
residual category.

## Relation to the typed waist ownership and drop contract

The general destination for compiler-owned lifetime handling remains the typed
core-IR ownership and borrow analysis between elaboration and RC/drop
insertion above `cmp/emit`, as recorded in `docs/ARCHITECTURE.md` and the
current `docs/PROFILE_COMPILER_LIFETIME.md` record. The source-level releases
described in this record are interim mechanisms on that path; they do not
replace the typed pass and add no compiler pass, core-IR change, primitive,
intrinsic, tag, type, or per-call-site ownership special case.

This record defines the rules a later typed pass must enforce: one declared
owner per allocation; borrow validity tied to owner liveness; slice validity
tied to owning backing liveness; no free through borrowed handles; no double
free; no use after free; phase-bounded last-reader release points;
leaf-before-root release order; trap paths excluded from owned-token drop; and
declared persistent roots with bounds and an explicit residual category.

Source-level stage implementations must not weaken these rules or add a second
ownership model. No language or runtime change beyond the trusted base is
required by this design. If a later stage requires GC, arena allocation,
recoverable traps, an owned raw-handle type, a new primitive or intrinsic, or
core-IR pass implementation, that stage stops and surfaces the requirement
instead of adding it under this record.

## Post-design attribution corrections (recorded/derived versus fresh)

The design values in this record are recorded or derived at `a989c8d` and are
not rewritten. The baseline table, self-compile class table, residual sub-bucket
table, owning-root graph, release order, trap-path policy, staged split,
expected-effect projections, and arithmetic text above stay unchanged. This
section records later fresh attribution and provenance corrections for F098,
F100, and F099, plus the stage 3c STOP status for F101.

### F098 loader environment pair self bucket

The loader environment pair self bucket 13,046 blocks / 208,736 bytes in the
self-compile class table is recorded/derived at `a989c8d` and is not a fresh
`a989c8d` measurement. Fresh `nm -n` source-read attribution is 12,592 blocks /
201,472 bytes on the pre-edit current tree, 12,593 / 201,488 with the elab
`extern "free"` line restored, and 12,638 / 202,208 on the edited loader
source at `85ff5aa`. The fresh-vs-recorded delta is derived from those values
and is not a change to the design bucket.

The 45-block / 1,536-byte elab extern-removal self-total offset is separate
from that attribution distinction. Restoring the removed elab `extern "free"`
line reproduces the recorded self-compile total 1,381,005 blocks / 51,274,392
bytes with a byte-identical seed.

### F100 scopeExtend self bucket

The `scopeExtend` self bucket 13,586 blocks / 326,064 bytes in the stage 3 row
is recorded/derived at `a989c8d` and is not a fresh `68af2f86` measurement.
Fresh parent-on-child-source attribution at `68af2f86` measures 13,738 blocks /
329,712 bytes pre-edit and 13,781 / 330,744 edited. The fresh-vs-recorded delta
is +152 blocks / +3,648 bytes (derived: 13,738 - 13,586 = 152; 329,712 -
326,064 = 3,648). Editing `elab.talma` adds scope-attributed source delta
+43 blocks / +1,032 bytes plus non-scope +2,063 blocks / +80,696 bytes; the
measured child is 1,316,320 blocks / 49,791,312 bytes. Stage 3a removal is
exactly 75 blocks / 1,800 bytes on the fixed probe. The recorded bucket
13,586 / 326,064 is not presented as a fresh measurement.

### F099 residual state

Fresh parent-probe attribution at `85ff5aa` lists
`D$$cmp_2ftypes$$fnTableNew` 1 block / 16 bytes in the graph/other raw residual
bucket, not in the design residual sub-buckets. The fresh non-stage-2 residual
total is 449 blocks / 11,160 bytes versus the 448 / 11,120 frontier residual
(1 block / 40 bytes above). The recorded 24-byte excess of the sub-bucket sum
over the 18,176-byte frontier residual remains unresolved. Stage 3a leaves
373 blocks / 9,320 bytes; stage 3b leaves the fixed-probe residual unchanged.
F099 remains open, and the 24-byte excess is not assigned to a class without
measured attribution.

### Stage 3c STOP status

Stage 3c `compiler-lifetime-t-env` at
`37b4622536c4511a7dc6909466679f8854cd3a4e` stays unmerged after failing the
seven-row engine gate; no post-measurement allowance is granted or implied; the
fixed design contract is unchanged. The STOP record, fresh `tEnvExtend`
attribution, seven failing engine rows, and F101 status are in
`docs/PROFILE_COMPILER_LIFETIME.md` and `docs/FINDINGS.md`.

## References and tracked status

- `docs/PROFILE_COMPILER_LIFETIME.md`: current stage 3c STOP status and
  historical tier records and remaining candidate lists; points here for the
  root-drop design.
- `docs/ARCHITECTURE.md`: ownership and runtime model, module map,
  borrow-mutator convention, and waist destination.
- `docs/FINDINGS.md`: F049 and F070 stay `carried`; F098 and F100 are resolved
  by `stage3c-stop-record`; F099 and F101 stay open; no closure claim for
  F049/F070.
- `docs/PERFORMANCE_MILESTONE.md`: T-C3 stays `not met`; steady-state
  definition and persistent-state enumeration requirement are unchanged.
- `arcs/prereqs/OWNERSHIP-MODEL.md` and `arcs/prereqs/OWNED-STORAGE.md`:
  current rule summaries for single-owner explicit release, borrowed raw
  pointers and slices, and drop-tracked storage.
- `docs/INDEX.md`: current documentation index entry for this design record,
  its post-design attribution corrections, and the stage 3c STOP pointer.
