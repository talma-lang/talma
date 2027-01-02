# Talma architecture

## Direction and current tree

Talma is a self-hosting functional language compiled to native code through
Cranelift. The current source uses s-expressions. Compiler source is under
`current/src/compiler.talma` and `current/lib/cmp/`; the current seed is
`current/frozen.clif`.

The target surface recorded at `pre-cleanup` included brace-scoped syntax and
several deferred features. The first-tool decision keeps s-expressions and is
recorded in `arcs/surface/SURFACE-DECISION.md`. The historical design record is
at `pre-cleanup:DESIGN.md`; it is not a description of the current parser.

## Build and fixed-point gate

The permanent assembler is under `assembler/`. Build it with:

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
bash tests/check.sh
```

The check builds the current compiler at
`assembler/target/release/talma_compiler`, verifies the immediate-parent
fixed point and output parity, and runs the consolidated behavioral fixtures
under `tests/`.

The fixed-point comparison is:

```text
clif_A == clif_B == clif_C == current/frozen.clif
```

A is the parent compiler built from the parent seed and emitting the child
source with child include roots; B is the child compiler built from `clif_A`
and emitting the child source with child include roots; C repeats B. All three
outputs equal `current/frozen.clif`. `tests/parent.py` performs these emissions
and requires that equality.
The immediate parent is resolved through `tier/<parent>` at the merge commit.
The seed is `current/frozen.clif`, recorded by size and sha256 in `TIERS.md`;
when materializing a tier, use that tag commit's `current/frozen.clif`. The
ledger is `TIERS.md`.

When the compiler source or `current/frozen.clif` changes, a new ledger row is
required. A documentation-only change does not require a tier row or tag.

## Current compiler source

The compiler entry point is `current/src/compiler.talma`. Its modules are under
`current/lib/cmp/`, and the current seed is `current/frozen.clif`.

## Compiler module graph

The root plus the 19 modules form the source map below. Dependencies are the
direct `use "cmp/..."` declarations in the current files; the map does not
claim that each module is a separate binary.

| module | path | direct dependencies | responsibility |
|---|---|---|---|
| `cmp/base` | `current/lib/cmp/base.talma` | none | common definitions and compiler utilities |
| `cmp/bytes` | `current/lib/cmp/bytes.talma` | none | byte, string, view, and static-data primitives |
| `cmp/types` | `current/lib/cmp/types.talma` | `cmp/base`, `cmp/bytes` | type representation and type operations |
| `cmp/diag` | `current/lib/cmp/diag.talma` | `cmp/base`, `cmp/bytes` | diagnostics and source locations |
| `cmp/names` | `current/lib/cmp/names.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | name resolution |
| `cmp/lexer` | `current/lib/cmp/lexer.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | tokenization |
| `cmp/unroll` | `current/lib/cmp/unroll.talma` | `cmp/base`, `cmp/types` | eligible self-recursion and call rewriting |
| `cmp/borrow` | `current/lib/cmp/borrow.talma` | `cmp/base`, `cmp/bytes`, `cmp/types` | borrow and ownership classification |
| `cmp/emit` | `current/lib/cmp/emit.talma` | `cmp/base`, `cmp/bytes`, `cmp/types` | Cranelift emission and call/return lowering |
| `cmp/parser` | `current/lib/cmp/parser.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | s-expression parsing |
| `cmp/data` | `current/lib/cmp/data.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | data declaration expansion and accessors |
| `cmp/prelude` | `current/lib/cmp/prelude.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names`, `cmp/lexer`, `cmp/parser` | injected runtime and string support |
| `cmp/mono` | `current/lib/cmp/mono.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names` | monomorphization and instantiation |
| `cmp/reuse` | `current/lib/cmp/reuse.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names`, `cmp/borrow` | conservative reuse analysis |
| `cmp/typecheck` | `current/lib/cmp/typecheck.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag` | type checking and builtin signatures |
| `cmp/elab` | `current/lib/cmp/elab.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/names`, `cmp/data` | elaboration and lowering of source forms |
| `cmp/rc` | `current/lib/cmp/rc.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/names`, `cmp/borrow`, `cmp/reuse`, `cmp/typecheck` | deterministic reference-count insertion |
| `cmp/bounds` | `current/lib/cmp/bounds.talma` | `cmp/base`, `cmp/types` | typed core-IR bounds-check guard hoisting/elimination and checked call-graph size/replication inlining |
| `cmp/loader` | `current/lib/cmp/loader.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/lexer`, `cmp/parser`, `cmp/names` | source loading and module handling |
| `compiler` (root) | `current/src/compiler.talma` | `cmp/base`, `cmp/types`, `cmp/unroll`, `cmp/emit`, `cmp/data`, `cmp/prelude`, `cmp/mono`, `cmp/typecheck`, `cmp/elab`, `cmp/rc`, `cmp/loader`, `cmp/bounds` | driver and pipeline |

The entry point owns the pipeline that expands and monomorphizes forms, lowers
strings, injects reference-count and runtime preludes, elaborates and
type-checks the program, and emits Cranelift IR. The historical module
manifest and closure DAG are at `pre-cleanup:tiers/talma_x1/test/module_manifest.tsv`
and `pre-cleanup:arcs/compiler/ARC-CLOSURE.md`; the table above is derived from
the current files instead of copying the historical ranks.

### Bounds-check and checked call-graph pass destination

The recorded destination for general structural bounds-check hoisting/elimination and size/replication-cost-model inlining is the typed core-IR optimization pass between elaboration/RC/typecheck and `cmp/emit`, consumed by `cmp/emit` before CLIF emission (above the Cranelift CLIF backend). Tier `ir-bounds-inline` implemented the interim pass in the existing Term IR under `current/lib/cmp/bounds.talma`, called from `current/src/compiler.talma` after `typeCheck` and before `emitProgram`. Tier `waist-checked-inline` extends this same stage to all structurally checked call graphs without the earlier minimum expanded-size exclusion.

The pass recognizes guards and checked call graphs by term structure and dataflow. `irbIsGuardIf` matches any `TIf` with one trap arm that is a literal-136 noreturn extern call and a condition containing comparison builtins; a dominating memory access and exact lower/upper index/length bounds are checked in the later guard-elimination path (`irbGuardBounds`, `irbFactFromCond`, `irbOptIfGuard`), not in `irbIsGuardIf`. `irbBodyIsChecked` recurses to depth 3 and marks a defn checked when it contains a guard `TIf` or a call to a checked defn. Pure field accessors are scalar-returning non-noreturn defns with no closure/self/captures whose body is one parameter field read or parameter identity. Tier `waist-field-hoist` generalizes the pure-accessor lens rule into one structural pure field-projection rule over stable handle bindings: function parameters and unshadowed `TLet` binders are keys via `irbIsPureFieldAccessor` and term structure, with no function, module, or path recognizer; each distinct `(pure field accessor, stable handle)` projection is bound once by a fresh `TLet` at function entry or the earliest dominating point, existing top-level projection binders are reused, and uses outside handle-binder shadowing are substituted. Stable projection bindings survive stores and calls because handle fields are read-only; only a shadowing binder removes them, and the inner handle receives a fresh read. For tail-recursive functions the leading projection binders become added parameters of the original function (`irbSignatureExtend`) so the emitted loop header carries them unchanged; self calls recompute the extra projection arguments from each call's actual unshadowed handle arguments (reusing the current cached parameter only when the actual handle is that same unshadowed parameter, otherwise emitting a fresh pure projection on the actual handle), external call sites substitute the projections with the same shadow-aware reuse rule (`irbSubstLensShadowed` reuses a caller cached projection only for an unshadowed actual TVar and unshadowed cached binder), the original symbol and definition are preserved, and no wrapper or helper symbol is added. `irbReturnsParam` threads a shadowed-binder set through `TLet` bodies so a shadowed parameter name is not accepted as an identity return. The older guard-condition lens rule remains as a fallback for non-handle pure expressions with at least two valid non-invalidating uses (`irbCountOccValid`), invalidated by stores, non-accessor calls, unknown builtins, or shadowing binders. A later simple range guard is eliminated only when a dominating conjunction or dominating guard success arm proves the same index and length terms in range. Guard values are lifted out of `TLet` values and out of conditions, arguments, tuples, fields, and switch selectors with the continuation in the success arm; nested `TLet` values reassociate with fresh binders, and a completed non-invalidating guard propagates its in-range fact to the following `TLet` body (`irbFactsAfterTerm`). `irbFactsAfterTerm` applies `irbFactsShadow` before traversing a `TLet` body and after its result, so a fact about an inner binder named the same as an outer parameter cannot leak to the enclosing body, while earlier facts that do not mention the binder remain. A `TLet` with a compiler-generated fresh binder (`irbIsFreshName`) whose value is a `TVar` alias is substituted through its body (shadow-aware) and removed, keeping cached projection parameters and guard facts aligned across inlined callees; user surface `TVar` aliases stay in place, so cost-model sizes and the cost-rejected fixture boundary are preserved. No guard is removed without a proven range fact, and trap/exit 136, load/store order, evaluation order, and side effects are preserved.

The deterministic cost model uses expanded Term-node size, replication cost, per-function/global site and node budgets, and a 32-round progress bound: `MAX_CALLEE_NODES = 256`, `MAX_CALLEE_REPLICATION_NODES = 2048`, `MAX_TOTAL_SITES = 256`, `MAX_TOTAL_NODES = 8192`, `MAX_FUNCTION_NODES = 4096`. There is no minimum expanded-size threshold: structurally checked small accessors such as `arrGet`, `arrPut`, `bufByte`, and `bufPutByte` enter candidate consideration under the same rules. Checked callees require `irbBodyIsChecked` true (depth 3), no closure/captures/self-binding, no direct non-noreturn extern call, nonrecursive shape, non-drop-tracked non-noreturn return type, and a body limited to value/CFG/load/store/builtin terms plus externs, pure field accessors, or guarded callees already reduced in an earlier round. A checked defn whose return type is drop-tracked is admitted only when every returning path yields a parameter `TVar` or literal-136 noreturn exit (`irbRetParamIdentity`), so checked setters returning an identity handle (`arrSet`, `sortSetSlot` after it inlines) can enter the value-position checked inliner; other drop-tracked-return callees stay out of the cost model. Calls rewrite only `TCall` (not `TTailCall`), keep every out-of-line function and symbol with no DCE, and preserve `return_call` eligibility. Simple pure arguments (a `TVar`, `TLitInt`, or pure arithmetic recursively over simple arguments) are alpha-substituted; complex arguments are evaluated once in left-to-right order through fresh `TLet` binders. Tier `waist-field-hoist` extends guard-top checked-callee inlining from direct tail `TLet` values to all value-position `TCall` sites under the existing `irbCallerFirstParamOk` and cost-model/budget rules; existing guard lifting moves the inlined guard to a terminating branch while preserving evaluation, store, and exit-136 trap order, so the recorded guard-top value-position shape skip class is removed for long/ptr-first callers. A caller whose first emitted parameter is not i64/ptr is still skipped conservatively because emit's value-position trap placeholder uses vid 0; this is tracked as F090 and remains open.

Tier `waist-checked-inline` closes F091: safe `expr_interp` inlines `arrGet` and `arrPut` into `execGo` and `genGo` at direct tail `TLet` sites, and dominated repeated-index guards are eliminated. The deterministic smallest-size preflight records safe `expr_interp` 264,654,836 -> 252,154,842 `Ir` (-12,499,994, -4.7231%) with byte-equal output, `execGo` self 200,000,036 -> 187,500,038 and `genGo` self 64,500,009 -> 64,500,013, parent `execGo` 8 `arrGet`/7 `arrPut` and `genGo` 8 `arrPut` CLIF calls to child 0/0 calls with out-of-line definitions and symbols preserved, fixed point preserved, and seven engine rows within the +0.10% allowance (controlled-input +0.0057%, maximum +0.0457%). F090 remains open with owner `compiler/emission or waist-inliner follow-up`, trigger `next emit/core-IR tier`, closure criterion `emit uses a typed i64 placeholder or trap-terminated branch shape so a checked trap-bearing callee can inline into a narrow-first-parameter caller and assemble, run with matching output, and pass positive and fire-on-fault arms`, and falsifier unchanged. The narrow-first-parameter emit defect is not required for this tier because the F091 target callers `execGo`, `genGo`, `scanGo`, and `jRec` have long/ptr/data first parameters and are not skipped by `irbCallerFirstParamOk`; the compiler still skips narrow-first callers, and value-position guard shapes outside the lifted tail/direct-value set keep the existing emit placeholder.

`assembler/src/inline_pass.rs` and `assembler/src/main.rs` remain the CLIF inliner for unguarded and remaining CLIF-level call sites, with `MAX_CALLEE_INSTRUCTIONS = 64` unchanged, and add a bounded checked/unguarded decision boundary: a checked defn rejected by the compiler cost model (candidate size, replication, or a per-function/global call-site budget) is wrapped in an internal marker `TLet`; `current/lib/cmp/emit.talma` writes a structural `;@noinline <name>` directive before that function and strips the marker; the assembler scans the directive and skips that local callee while preserving every unmarked fixture. Cost-rejected checked call sites therefore cannot be re-decided by the assembler; value-position guard-top calls from long/ptr-first callers are now inlined by the compiler pass, while narrow-first callers remain skipped by `irbCallerFirstParamOk` and unguarded call sites remain with the unchanged assembler inliner. `BENCHMARKS.md` records `TALMA_ASM_INLINE_STATS` counts plus the `aliasSlot` cost-rejection fixture's 20 `aliasSlot` calls, `inlined_call_sites=4`, `inlined_instructions=113`, and 20 `$$aliasSlot` relocations, against 24/433 and 0 relocations when the marker is removed. The full move of general CLIF inlining into the compiler pass, assembler inliner removal, and removal of `MAX_CALLEE_INSTRUCTIONS = 64` remain the follow-on `waist-general-inline` tier and require a separate bootstrap/self-hosting decision because a general inliner rewrites compiler-source CLIF and breaks `clif_A == clif_B == clif_C == current/frozen.clif`.

Tier `waist-checked-range` extends this same pass with a bounded final post-fixpoint lowering that is interim debt, not the final semantic rule. It activates only when some definition body is itself a literal-136 guard `TIf` (`irbAnyTopGuard`); then a `TIf` whose trap-in-then arm is a literal-136 noreturn extern exit and whose condition is an `ior` tree of two or more pure nontrapping comparison builtins is decomposed in original left-to-right order into nested primitive-comparison trap branches that reuse one trap term pointer. `current/lib/cmp/emit.talma` emits that reused trap arm as one shared trap block, so the single body, evaluation order, and the existing `proven_range`/`facts_shadow` exit-136 counts are preserved. A literal-136 disjunction guard nested under a `TLet` or other term in a program with no top-level guard `TIf` is not lowered and keeps the combined `bor` guard with behavior and trap semantics unchanged. `iand` trap guards, non-136 traps, non-pure conditions containing calls, loads, or stores, and value-position `ior`/`iand` expressions stay unchanged; no function, module, or path name is consulted. `irbAnyTopGuard` is a program-shape proxy driven by the +0.10% engine allowance and passes the gate partly by not lowering programs without a top-level guard, including compiler source; do not widen the class without engine-gate evidence. Destination: the typed waist core-IR pass owns guard lowering without per-program activation walks. Owner: next waist core-IR / `waist-bulk-slice` or next safe-gap tier touching guard lowering. Trigger: next tier touching guard lowering or a named consumer needing nested guard lowering. Closure criterion: either the waist pass owns guard lowering without the per-program activation walk, or the bounded class is retired with recorded evidence, with nested lowering preserving negative/upper exit-136, in-range behavior, evaluation/store order, fixed point, byte-equal parity, and all seven engine rows `delta * 1000 <= parent`. This tier does not shrink the interim inventory: it adds one bounded activation class on top of the assembler-inlined guard-top class, and compiler source grows 1,056,331 -> 1,069,374 bytes and `.text` 483,263 -> 490,575 bytes. Measured tradeoff: four general nested-activation candidates converged at fixed point (best seed 2,297,207 bytes `e6f42186...`) but all seven engine rows failed the exact +0.10% allowance (best controlled-input +7,086,782 Ir / +0.1733%, minimum row +0.1284%); the bounded class is recorded as open debt F095.

The pass is structurally a no-op on a program with no top-level guard `TIf` whose branch is a noreturn extern call with literal 136, which keeps the compiler source self-compile fixed point and raw workload CLIF byte-identical. Tier `waist-bulk-slice` adds the checked slice/range and bulk-operation contract to the same typed core-IR pass in `current/lib/cmp/bounds.talma` after `irbLowerTrapChains`. The pass implements structural rewrites for checked copy and checked compare only. It matches extern bulk symbols `memcpy` and `memcmp` by extern symbol identity (`memchr` is declared but unused) and has no user function, module, or path recognizer. Checked scan, fold, and sort remain existing one-guard-per-range stdlib shapes preserved by the contract with no pass rewrite or firing claim; checked scan keeps its guard-before-bulk order and zero-length branch before `memchr` in `collections/lib/std/scan.talma` without a pass rewrite. For checked copy the pass hoists the base-identity check so the different-base path skips overlap arithmetic while the equal-base path keeps the overlap trap, the zero-length branch, and the `memcpy` order; for checked compare it lowers a literal 1/0 equality over a bulk `memcmp` to the direct equality result while keeping the range guards and zero-length branch before `memcmp`. Existing `current/lib/cmp/emit.talma` lowering emits the lowered terms. `collections/lib/std/num.talma` replaces its per-digit `bufPutByte` guards with one width guard per range, one buffer data read, and direct `storeI8` writes inside the validated range plus the 20-byte minimum path. The tier adds no new primitive, intrinsic, or recognizer and no workload-specific helper. Tier `waist-field-hoist` performs cleanup F096: the unused `wbsBiMemchr` constant and the scan-recognition header comment are removed; the pass comment records checked copy and checked compare only, matching `memcpy` and `memcmp` by extern symbol identity. The tier also adds value-position guard-top checked-callee inlining, structural pure field-projection hoisting with shadowing and stable projection bindings, compiler-generated fresh-binder `TVar` alias `TLet` elimination, identity-return checked setter admission, and projection parameter extension for tail-recursive loops (above). The pass remains inside the existing `irbAnyTopGuard` branch, so compiler source and raw workload CLIF remain byte-identical; F095, `irbLowerTrapChains`, `irbCallerFirstParamOk`, the assembler `MAX_CALLEE_INSTRUCTIONS = 64`, and `waist-general-inline` are untouched. The pass runs inside the existing `irbAnyTopGuard` branch so compiler source and raw workloads keep byte-identical CLIF and fixed point. Remaining interim pieces: this Term-IR pass implementation remains interim until the typed waist/core-IR extraction tier in Next work item 5; F095 `irbAnyTopGuard` guard-lowering bounded class stays open with owner the next waist core-IR or guard-lowering tier and is not edited by this tier; `waist-general-inline` and assembler `MAX_CALLEE_INSTRUCTIONS = 64` remain blocked pending the explicit human bootstrap/self-hosting decision; recognizers `K44`, `K46`, `K47`, `K49a`, `K49n`, static-bytes/static-app, range-check/ule, digit-fuse, wordlit, onepass, and vector fill remain with their named one-at-a-time removal tiers. The accepted 24% B confirmation threshold is 25,653,003 Ir; the actual safe smallest-size preflight reduces combined B self `Ir` by 26,064,115 Ir (24.3846%) with `json_filter` the largest row contributor and `bufRangeEq` unchanged at 21,000,035 Ir (0 reduction measured); the B-row table, L rows, and ten-row preflight are in `BENCHMARKS.md`. Safe workload CLIF changes through checked call graphs, hoisted `std/buffer` lengths, and ordered primitive trap chains; smallest-size preflight raw rows are delta 0 and safe rows are `literal_search` 20,887,611 -> 19,800,283, `dir_walk` 1,459,382 -> 1,458,809, `json_filter` 239,271,125 -> 209,791,724, `expr_interp` 252,154,819 -> 209,154,681, and `sort_map` 212,541,240 -> 171,620,361. The residual safe gap debt is tracked as F094.

Tier `waist-bulk-specialize` extends the same typed core-IR pass above `cmp/emit` (`current/lib/cmp/bounds.talma`) with call-site literal specialization of structurally checked bulk wrappers. Candidate admission keeps the existing structural checkedness, nonrecursion, capture/closure, return-type, and deterministic cost-model rules and admits a checked definition whose direct non-noreturn extern calls are exclusively the existing extern symbols `memcpy` and `memcmp` matched by extern symbol identity (`irbIsBulkExternSymbol`, `irbTermExternOk`); noreturn extern calls and local calls remain allowed, out-of-line definitions and symbols stay present, and no function, module, or path name is consulted. Specialized inlined bodies whose callee makes a direct bulk extern call or directly calls a local definition whose body makes one pass through a general pure literal fold (`irbFoldTerm`): comparisons, arithmetic, and boolean builtins over integer literal operands evaluate exactly; sound boolean identities apply where the result is known 0/1 or the dropped term is pure and nontrapping (`ior false x -> x`, `iand true x -> x`, `ior true x -> 1`, `iand false x -> 0`), and a `TIf` whose condition folds to a literal constant selects its arm in the optimize round (`irbSelectLitIf`). Loads, stores, calls, traps, and side-effecting terms are never dropped; runtime bounds checks, overlap guards, the zero-length branch for runtime zero, exit-136 traps, projection hoisting, signature extension, and `memcpy`/`memcmp` call order are preserved. The fold runs only inside the existing `irbAnyTopGuard` branch and only on specialized bulk-wrapper bodies, so raw workload CLIF remains byte-identical to parent and existing checked accessor inlining is untouched. F095 `irbAnyTopGuard`, `irbLowerTrapChains`, `irbCallerFirstParamOk` (F090), and assembler `MAX_CALLEE_INSTRUCTIONS = 64` remain unchanged; the Term-IR implementation remains interim until the typed waist/core-IR extraction tier.

### Views/slices and bulk operation destination

Tier `views-bulk-api` is runtime-only. Compiler source, assembler source, and `current/frozen.clif` stay byte-identical to parent `tier/waist-checked-inline`; no engine benchmark run applies. The tier records the concrete library API plan below before code changes and maps each operation to its interim library implementation and its typed core-IR/waist destination.

Module and exported signatures:

| module | exported signature | behavior |
|---|---|---|
| `stdlib/lib/std/view.talma` | `viewBoundaryAt (v StringView) (i i64) -> i64` | returns `1` for a valid UTF-8 scalar boundary and `0` for a negative, past-length, continuation-start, truncated-tail, invalid-UTF-8, or non-boundary index; no trap and no allocation |
| `stdlib/lib/std/view.talma` | `viewBoundaryScan (v StringView) -> i64` | returns the scalar count for a valid view, `0` for empty, and `-1` for invalid UTF-8, continuation start, truncated tail, or decode failure; no trap and no allocation |
| `stdlib/lib/std/view.talma` | `viewBoundarySlice (v StringView) (off i64) (len i64) -> StringView` | checks range and boundary order below, traps `exit 136` for negative offset, negative length, offset past view, length past remaining bytes, overflow, or non-boundary endpoint, traps `exit 137` for invalid UTF-8, then constructs an O(1) flat view |
| `collections/lib/std/scan.talma` | `bufFindByte (b Buffer) (off i64) (n i64) (byte i64) -> i64` | returns the absolute index of the first matching byte in `[off, off+n)` or `-1` for a zero-length or absent match; traps `exit 136` on negative offset/length, offset past length, length past remaining bytes, or byte outside `0..255`; calls `memchr` only after all guards |
| `collections/lib/std/num.talma` | `numParseI64 (b Buffer) (off i64) (n i64) -> (Result i64 Error)` | parses an optional `-` followed by one or more ASCII digits over a checked range; traps `exit 136` on negative offset/length, offset past length, or length past remaining bytes; returns `Err InvalidArgument` for empty, sign-only, invalid digit, trailing byte, or `i64` overflow; accepts `i64` minimum, maximum, zero, and negatives |
| `collections/lib/std/num.talma` | `numParseI64Trap (b Buffer) (off i64) (n i64) -> i64` | same accepted grammar and checked range as `numParseI64`, returns the parsed `i64`, and traps `exit 136` on range failure, empty, sign-only, invalid digit, trailing byte, or overflow |
| `collections/lib/std/num.talma` | `numFormatI64 (b Buffer) (pos i64) (n i64) -> i64` | writes signed decimal `n` at positions `[pos, pos+width)` inside the Buffer length bound, returns `pos+width`, and allocates nothing; traps `exit 136` on negative position, position past Buffer length, or insufficient remaining width before writing |

`stdlib/lib/std/view.talma` builds only on existing `StringView`/string builtins (`viewValid`, `viewLen`, `viewDecodeAt`, `viewSlice`, and `exit`). `collections/lib/std/buffer.talma` retains `bufSetRangeFrom` and `bufRangeEq`; both copy/compare operations keep their existing `memcpy`/`memcmp` guards. `collections/lib/std/scan.talma` builds on `std/buffer` and adds `bufFindByte`, which uses `memchr` only behind its guards. `collections/lib/std/num.talma` builds on `std/buffer`, `std/result`, and `std/error`. No new `CoreType`/`Type`, data tag, cell layout, owner rule, primitive, intrinsic, or compiler builtin is added.

Bounds-check order and overflow safety:

- `viewBoundaryAt` checks `0 <= i <= viewLen(v)` and `viewValid(v) == 1`, then accepts `0`, `viewLen(v)`, or a position whose `viewDecodeAt(v, i) >= 0`. It reads no byte past `view_len`.
- `viewBoundaryScan` checks `viewValid(v) == 1` first, walks from `0` while `i < view_len`, decodes with `viewDecodeAt`, requires `1 <= width <= view_len - i` using the remaining length, and advances by `width`.
- `viewBoundarySlice` checks in order: `off < 0` (`exit 136`), `len < 0` (`exit 136`), `off > viewLen(v)` (`exit 136`), `len > viewLen(v) - off` (`exit 136`), `viewValid(v) != 1` (`exit 137`), then both endpoints as scalar boundaries (`exit 136`). It computes the end as `viewLen - ((viewLen - off) - len)` after the remaining-length guard, so no `off + len` guard or end expression is formed. All failure checks precede `viewSlice` and its owner increment or 40-byte view cell allocation.
- `bufFindByte` checks `off < 0` or `n < 0` (`exit 136`), `off > bufLen(b)` (`exit 136`), `n > bufLen(b) - off` (`exit 136`), and `byte` outside `0..255` (`exit 136`), then returns `-1` for `n == 0` and calls `memchr` only on the checked range.
- `numParseI64` and `numParseI64Trap` check `off < 0` or `n < 0` (`exit 136`), `off > bufLen(b)` (`exit 136`), and `n > bufLen(b) - off` (`exit 136`), then compute the end from the remaining length. `numParseI64` returns `Result` cells; `numParseI64Trap` returns a scalar and traps `exit 136` on invalid, trailing, empty, or overflow input. Formatting allocates nothing.
- `numFormatI64` checks `pos < 0` (`exit 136`), `pos > bufLen(b)` (`exit 136`), computes the exact signed width, checks `width > bufLen(b) - pos` (`exit 136`), then writes digits with `bufPutByte`; the width guard precedes the first write.

One bounds check per range: `bufSetRangeFrom` and `bufRangeEq` each guard the full source and destination ranges once before the zero-length branch and one `memcpy`/`memcmp` call; `bufFindByte` in `std/scan.talma` guards its scan range once before the zero-length branch and one `memchr` call; `numFormatI64` guards the destination width once before the write loop. `viewBoundarySlice` validates the view and endpoints once before the O(1) `viewSlice`; `viewBoundaryScan` visits each scalar once in O(n) time and O(1) auxiliary space. Guard-before-bulk ordering is a source guard followed by the bulk call, verified by emitted-CLIF block-graph checks and guard-removal/reorder fire-on-fault arms.

Representation and ownership: flat 40-byte view cells, root-owner reference retention, no parent chain, borrowed lifetime, no payload copy, and nested-view behavior are preserved. Byte slicing through inherited `stringSlice`/`viewSlice` stays unchanged. `viewBoundarySlice` accepts RFC 3629 noncharacters and performs no normalization, case folding, locale comparison, or collation. Buffer bulk operations and numeric formatting mutate only existing Buffer storage; numeric parse returns `Result` cells and does not retain the Buffer.

Consumer mapping:

| safe workload | general API use | replaced local code |
|---|---|---|
| `benchmarks/workloads/literal_search/safe/literal_search.talma` | `numParseI64Trap`, `numFormatI64`, `bufFindByte`, `bufRangeEq` | local `parseDec`/`parseSize` decoding, `putDigits`/`countDigits`/`fmtNum`, and per-offset six-byte `bufByte` match checks |
| `benchmarks/workloads/json_filter/safe/json_filter.talma` | `numParseI64Trap`, `numFormatI64`, existing `bufSetRangeFrom`, `bufRangeEq` | local `parseDec`, `putDigits`/`countDigits`/`putNumAt`/`fmtNum` |
| `benchmarks/workloads/expr_interp/safe/expr_interp.talma` | `numParseI64Trap`, `numFormatI64` | local `parseDec`/`parseSize` decoding and `putDigits`/`countDigits`/`fmtNum` |
| `benchmarks/workloads/sort_map/safe/sort_map.talma` | `numParseI64Trap`, `numFormatI64` | local `parseDec`/`parseSize` decoding and `putDigits`/`countDigits`/`fmtNum` |
| `benchmarks/workloads/dir_walk/safe/dir_walk.talma` | `numFormatI64` | local `putDigits`/`countDigits`/`fmtNum` (its size argument already uses `argInto`) |

Safe workloads keep using only public stdlib/collections APIs; they contain no `extern` allocator/write declarations, `malloc`/`free`, raw pointer arithmetic, raw `load*`/`store*` kernels, or direct `memcpy`/`memcmp`/`memchr` calls. `std/view` has no safe-workload consumer in this tier; the `views-bulk` fixture suite consumes it.

Waist/core-IR destination: tier `waist-bulk-slice` landed the bounded checked-range and bulk-operation contract in the typed core-IR pass above `cmp/emit` (`current/lib/cmp/bounds.talma`, lowered by existing `current/lib/cmp/emit.talma`) through the existing public stdlib signatures: structural rewrites for checked copy overlap and checked compare direct-equality only, plus `std/num` range-validated direct writes. Checked scan, fold, and sort remain existing one-guard-per-range stdlib shapes preserved by the contract with no pass rewrite or firing claim. The `views-bulk-api` library model remains the public API; no second slice, view, bulk, or format API is added. The Term-IR pass implementation remains interim until the typed waist/core-IR extraction tier in Next work item 5; F095 `irbAnyTopGuard` guard-lowering bounded class stays open with owner the next waist core-IR or guard-lowering tier and is not edited by this tier. `waist-general-inline` (moving general CLIF inlining into the compiler pass and removing `MAX_CALLEE_INSTRUCTIONS = 64`) remains blocked pending an explicit human bootstrap/self-hosting decision because it changes compiler-source CLIF and breaks `clif_A == clif_B == clif_C == current/frozen.clif`.

Scope note after bounded preflight measurement: the pre-coding plan placed `bufFindByte` in `collections/lib/std/buffer.talma` and had safe workloads call `numParseI64` for `parseSize`. Placing `extern memchr` in `buffer.talma` imported `memchr` into every safe workload that loaded `std/buffer`; measured smallest-size Callgrind preflight raised safe `expr_interp` by 1,099 `Ir` and safe `sort_map` by 1,023 `Ir` from dynamic-loader symbol lookup. Moving `bufFindByte` to `collections/lib/std/scan.talma`, imported only by safe `literal_search` and the `views-bulk` fixtures, removed that import from the other safe workloads. Returning `Result` from `numParseI64` in `parseSize` allocated and dropped one result cell per parse; measured preflight still raised safe `expr_interp` by 203 `Ir` and `sort_map` by 127 `Ir`. Adding the scalar-trapping `numParseI64Trap` general API for the workloads removed that allocation; final preflight has every safe row non-increasing, with safe `literal_search` -322,837,909 `Ir`, safe `json_filter` -1,300,313 `Ir`, safe `dir_walk` -52 `Ir`, safe `expr_interp` -27 `Ir`, and safe `sort_map` -103 `Ir`. Both changes stay within the library/API scope and add no compiler feature.

Non-goals: representation/layout changes, new tags or types, floats or SIMD, F049/F070 lifetime work, compiler waist extraction, `waist-general-inline`, parser, regex, or grapheme work.

## Library and platform roots

- `stdlib/lib/std/`: arguments, bytes, directory, environment, input/output,
  paths, stat, system-call, and view boundary modules.
- `collections/lib/std/`: arrays, buffers, bulk byte scan, comparison, error and
  fallible wrappers, maps, numeric parse/format, options, results, sets, and
  sorting.
- `platform/lib/`: portable modules under `platform/lib/std/plat/` and target
  roots under `platform/lib/targets/linux-glibc-x86_64/` and
  `platform/lib/targets/linux-glibc-aarch64/`.
- `benchmarks/`: benchmark sources and records under `benchmarks/strings/`,
  `benchmarks/compiler/`, and `benchmarks/workloads/`.
- `arcs/prereqs/lib/std/pre/`: prototype prerequisite modules; the historical
  frozen records remain under `pre-cleanup:arcs/prereqs/`.

The platform gate is:

```sh
bash platform/check-platform.sh
```

## Ownership and runtime model

The current compiler uses deterministic reference counting with
compile-time reference-count elision. Conservative static in-place reuse is
subject to the gate in `arcs/prereqs/OWNERSHIP-MODEL.md`. The reuse rule is a
conservative gate: a fire result is a candidate for reuse, and a non-fire result
keeps the existing allocation and release path. It does not establish a general
performance claim.

Tail calls use loops or tail calls when the compiler can prove the required
conditions. Non-tail recursion can use the stack. Deep structural recursion
uses the worklist and release rules in `arcs/prereqs/DEEP-STACK.md`.

Public collections are immutable by default under `arcs/prereqs/POLICY.md`.
Internal transients may be mutable when they do not escape. Exposed mutable
types name their mutability. The ownership and drop-tracked storage contracts
are in `arcs/prereqs/OWNERSHIP-MODEL.md` and
`arcs/prereqs/OWNED-STORAGE.md`.

The collection failure contract is in `arcs/prereqs/FAILURE-CHANNEL.md`.
Checked accessors trap under the recorded conditions; missing keys and
membership use `Option` or `Result`; raw pointers and `extern` declarations are
confined to the FFI boundary as target intent recorded in
`docs/WAIST_TRUSTED_BOUNDARY_DESIGN.md`. The current boundary is unenforced
until the staged module marker and checked library migration land.

### Borrow-mutator convention

`collections/lib/std/array.talma` and `collections/lib/std/buffer.talma` expose
handle-returning alias mutators (`arrSet` at
`collections/lib/std/array.talma:45`; `bufSetByte` at
`collections/lib/std/buffer.talma:60`) and `i64`-status borrow mutators
(`arrPut` at `collections/lib/std/array.talma:51`; `bufPutByte` at
`collections/lib/std/buffer.talma:68`). The borrow mutators trap `exit 136` on an
invalid index or value. Callers that do not need the handle call the borrow
mutator directly. The compiler's general return-alias borrow/ownership rule
(`current/lib/cmp/borrow.talma:1195`, `current/lib/cmp/rc.talma:211`) keeps
non-escaping handles balanced and drops the source handle at scope exit; the
waist destination is the typed core-IR ownership/borrow analysis pass between
elaboration and RC/drop insertion, consumed by `cmp/rc` before `cmp/emit`. The
identity-drop binding idiom `(let name (if (icmpEq 1 1) h h) body)` is retired
from live collections stdlib and safe workloads. Falsifier: a live collections
stdlib or safe-workload site that needs the identity-drop binding or a local
`putB`/`putA` wrapper, or a leak or double free in the ownership tests.

### Compiler ownership and root-drop record

The remaining compiler lifetime classes after tier `compiler-lifetime-raw-scratch`
are recorded in `docs/OWNERSHIP_ROOT_DROP.md`. The record defines the owning root
graph, declared persistent roots with bounds, shared-handle and slice-lifetime
rules, safe release order and phase boundaries, cycle handling, staged release
projections, and the source-level interim release rules that the typed waist
ownership/borrow pass must later enforce.

Current source-level releases remain interim mechanisms; the general destination
remains the typed core-IR ownership/borrow analysis between elaboration and
RC/drop insertion above `cmp/emit`. F049 and F070 stay `carried`, and T-C3 stays
`not met`.

Trap-path policy is fixed: traps are noreturn process exits, including generated
`exit 136`/`exit 137` traps and fatal diagnostics. No owned-token drop is
required on a trap path, dead-arm drop placement applies only to non-trap arms,
and leak closure applies to normal-completing paths only. Revisit the policy
only if traps become recoverable or embeddable. The root-drop design adds no
language, compiler, or runtime change beyond the trusted base.

### Trusted boundary, effect/capability, and waist design record

The current-state design record is `docs/WAIST_TRUSTED_BOUNDARY_DESIGN.md`. The
current source has no `trusted` marker, `unsafe` keyword, effect label, or
capability check; raw pointers, pointer arithmetic, raw loads and stores,
`addrOf`, `extern`, `malloc`/`free`, and raw builtins are available in every
module. Safe Talma is an audited idiom and benchmark contract while safe Rust
is compiler-enforced with `#![forbid(unsafe_code)]`. The raw profile remains
the compiler diagnostic.

The staged boundary plan in the design record uses the first-form
`(trusted)` module marker, a trusted set of compiler, stdlib/collections
trusted modules, and platform roots, a pointer-free public-signature rule
with one named entry `argv` exception, checked library API migration before
enforcement, and stages (a) accept marker with migration allowance, (b) mark
trusted modules and migrate, (c) flip default enforcement, and (d) freeze
`clif_A == clif_B == clif_C == current/frozen.clif` under the fixed-point
protocol and seven-row engine gate with the new seed. Each stage requires the
explicit human bootstrap decision.

The design record also fixes the Layer 2 effect atoms (`raw`/`ffi`, `io`,
`alloc`, `block`, `pure`, `trap`, `read`, `write`), static capability
witnesses stored in module summaries and the canonical `TypeTable` (no runtime
token), a canonical closed row algebra, module summaries and core-IR effect
labels, the two open forks for higher-order effect polymorphism and
handlers/user-defined effects, and the Layer 3 audio RT entry bound of no
`alloc`, no `io`, no `block`, no `raw`, with traps as noreturn exits at exit
136/137.

Capability witnesses gate module implementation operations. An unmarked module
has no source-operation witness but may call pointer-free trusted wrappers;
their effect summaries propagate into the caller row and are checked at the
entry bound. The ordinary `main` entry bound is
`{trap, read, write, alloc, io, raw}` excluding `block`, with `pure` not a
bound member (a `{pure}` entry row satisfies the bound by subsumption) and a
scoped entry-boundary `raw` witness only for `argIntoBuffer`'s fixed `argv`
argument; no general `raw` or source-operation witness is granted to an
unmarked module.

The waist typed IR contract in the design record fixes explicit scalar widths;
checked-versus-raw memory operations with widths; calls and tail calls with
call convention and effect summaries; noreturn traps and ordering; ADT and
closure layout as explicit data with fields, tags, and offsets; fail-closed
errors for unsupported constructs, layouts, or effect mismatches; and one
canonical `TypeTable` holding types, layouts, and effect metadata.

`cmp/emit` remains the Cranelift backend that lowers explicit typed core IR to
CLIF and lowers explicit vector CLIF without auto-vectorizing. Source-level
ownership releases in `docs/OWNERSHIP_ROOT_DROP.md` remain interim mechanisms;
the typed waist ownership/borrow analysis between elaboration and RC/drop
insertion above `cmp/emit` remains the destination, and ownership/RC/drop
stays orthogonal to effects.

The second validation backend in the design record is an independent
one-time contract-completeness check on the typed waist IR, canonical
`TypeTable`, and emit lowering table. It is not a continuous gate replacement
and not a proof claim; the behavioral gate, output parity, fixed-point
protocol, and seven-row engine gate stay authoritative.

The design record carries the complete recognizer inventory with source
file:line, recognized shape, current effect, interim status, and one-at-a-time
removal tier or destination: K44 and vector fill (`waist-remove-k44`), K46
(`waist-remove-k46`), K47 and word-literal guard path (`waist-remove-k47`),
static-bytes/static-app (`waist-remove-static`), range-check/`ule` and masked
byte load (`waist-remove-range-check`, `waist-remove-masked-load`), K49d/K49r
(`waist-remove-k49d`, `waist-remove-k49r`), K49a with the one-pass decimal
form (`waist-remove-k49a`), and K49n (`waist-remove-k49n`).

Other interim items map to `waist-typed-extraction` (`bounds.talma` Term-IR
pass and F095 `irbAnyTopGuard`), `waist-general-inline` (assembler inliner
with `MAX_CALLEE_INSTRUCTIONS = 64` and `;@noinline`, blocked on the explicit
human bootstrap/self-hosting decision), `waist-views-slices` (`std/view`),
`waist-general-bulk` (`std/scan`, `std/num`), and `waist-emit-typed-trap`
(F090). No new primitive, intrinsic, recognizer, or workload-specific helper
enters without a named consumer and waist path.

The float/SIMD extension inputs in the design record are the verified Fortran
and C aliasing facts (non-aliasing assumption for conforming programs, with
read-only sharing, `pointer`/`TARGET`, `EQUIVALENCE`, and C/C++ `restrict`
exceptions; coarrays need runtime libraries; current Fortran defaults do not
generally reassociate floating-point math).

Extension prerequisites are a sound no-overlap or ownership fact or entry guard
before vectorization, because immutable inputs alone do not prove disjointness
and `bufSetRangeFrom` keeps its overlap guard; one entry range guard and
trap-free inner loops as core-IR preconditions; Cranelift lowering explicit
vector CLIF from the Talma pass without auto-vectorizing, with the existing
`i8x16` vector fill being K44 for the `tw3-static-app` shape and slated for
removal; default IEEE float semantics and byte-equal parity with reassociation
only through explicit reduction or intrinsic contracts with equivalent C/Rust
peers and never as a fast-math default; scalarized `(base, len, stride)` views
in the waist IR if strided views are added, with the current flat contiguous
40-byte view cell; and no coarrays or concurrency.

Adding float/SIMD is not assumed neutral on the engine gate and starts only
with the named audio RT consumer under the goal's pre-extension readiness
condition. No boundary, effect, waist, second-backend, or float/SIMD
implementation is authorized by the design record.

## Benchmark and measurement boundary

The workload and compiler benchmark runners are in `benchmarks/`. The root
summary is `BENCHMARKS.md`; the measurement protocol is
`docs/PERFORMANCE_DISCIPLINE.md`. The performance milestone and preserved
k39 outcomes are in `docs/PERFORMANCE_MILESTONE.md`.

Output equality is checked before timing. A benchmark result does not replace
the correctness, fixed-point, or memory gates. No timing threshold or CI timing
assertion is part of the current gate.

## Design records and history

Current decisions are in `arcs/`. The full historical arc proposal and closure
records are at:

- `pre-cleanup:arcs/compiler/ARC-PROPOSAL.md`
- `pre-cleanup:arcs/compiler/ARC-CLOSURE.md`
- `pre-cleanup:arcs/prereqs/ARC-PROPOSAL.md`
- `pre-cleanup:arcs/prereqs/ARC-CLOSURE.md`

The current tree keeps the compiler, libraries, workloads, and benchmark
protocol. Historical measurements and records remain at `pre-cleanup` and are
linked with that prefix.
