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

The recorded destination for general structural bounds-check hoisting/elimination and size/replication-cost-model inlining is the typed core-IR optimization pass between elaboration/RC/typecheck and `cmp/emit`, consumed by `cmp/emit` before CLIF emission (above the Cranelift CLIF backend). Tier `ir-bounds-inline` implements the interim pass in the existing Term IR under `current/lib/cmp/bounds.talma`, called from `current/src/compiler.talma` after `typeCheck` and before `emitProgram`; the follow-on `waist-inliner` tier replaces and extends this same stage rather than duplicating it.

The pass recognizes guards and checked call graphs by term structure and dataflow. `irbIsGuardIf` matches any `TIf` with one trap arm that is a literal-136 noreturn extern call and a condition containing comparison builtins; a dominating memory access and exact lower/upper index/length bounds are checked in the later guard-elimination path (`irbGuardBounds`, `irbFactFromCond`, `irbOptIfGuard`), not in `irbIsGuardIf`. `irbBodyIsChecked` recurses to depth 3 and marks a defn checked when it contains a guard `TIf` or a call to a checked defn. Pure field accessors are scalar-returning non-noreturn defns with no closure/self/captures whose body is one parameter field read or parameter identity. A pure-accessor length read is hoisted to the earliest dominated term boundary only when the eager subterm contains no invalidating operation and the lens occurs at least twice in the non-invalidating valid-use region (`irbCountOccValid`); the binding is invalidated by any store, non-accessor call, unknown builtin, or shadowing binder, and uses after invalidation are not substituted. A later simple range guard is eliminated only when a dominating conjunction or dominating guard success arm proves the same index and length terms in range. No guard is removed without a proven range fact, and trap/exit 136, load/store order, evaluation order, and side effects are preserved.

The deterministic cost model uses expanded Term-node size (callee body nodes plus 2 per parameter, plus one local callee expansion per call site), static call-site counts, duplication cost, per-callee/per-function/global budgets, and a 32-round progress bound: `irbCompilerMinExpandedNodes = 64`, `MAX_CALLEE_NODES = 256`, `MAX_CALLEE_REPLICATION_NODES = 2048`, `MAX_TOTAL_SITES = 256`, `MAX_TOTAL_NODES = 8192`, `MAX_FUNCTION_NODES = 4096`. Checked callees enter consideration only when `irbBodyIsChecked` is true (depth 3), their expanded checked size is greater than `irbCompilerMinExpandedNodes = 64`, and their body has no direct non-noreturn extern call, is nonrecursive, non-closure, and returns a non-drop-tracked non-noreturn type; this leaves small assembler-inlined accessors such as `arrGet`/`arrPut`/`bufByte` at or below 64 Term nodes to the unchanged assembler 64-instruction cap, while over-cap guarded call graphs such as `matchAt` into `scanGo`, `jExpect` into `jRec`, and `appFragGo` into `genGo` are decided in the compiler IR pass. Inlining alpha-substitutes simple arguments and binds complex arguments to fresh `TLet` names, rewrites only `TCall` (not `TTailCall`), keeps every out-of-line function and symbol with no DCE, and preserves `return_call` eligibility. A caller whose first emitted parameter is not i64/ptr (for example `main` with `argc i32`) is skipped conservatively because emit's value-position trap placeholder uses vid 0; this is tracked as F090.

Safe `expr_interp` is a recorded tier limit rather than a correctness defect: independent CLIF comparison shows the child differs from the parent only in `std/buffer` `bufSetRangeFrom` and `bufRangeEq` (hoisted length reads); `execGo`, `genGo`, and their assembler-inlined `arrGet`/`arrPut` guards are unchanged. The structural reason is that `arrGet` and `arrPut` expanded size is at or below `irbCompilerMinExpandedNodes = 64` and `execGo`/`genGo` are not inlinable candidates (tail calls and non-inlined bodies), so the pass leaves the guarded small accessors to the unchanged assembler inliner; the refreshed attribution names the `execGo`/`genGo` inlined `arrGet`/`arrPut` guards as the dominant safe-expr residual (51.77% safe/raw gap), while this tier's safe-expr executed code has delta 0. The remaining safe-expr guard residual is deferred to the follow-on `waist-inliner` or next bounds tier, owner `follow-on waist-inliner/next bounds tier`, trigger `waist-inliner moves general checked-accessor inlining above the assembler or the next bounds tier takes small-accessor guards`, closure criterion `safe expr_interp smallest preflight Ir strictly below parent and execGo/genGo inlined arrGet/arrPut guard cost reduced with byte-equal output, fixed point, and engine allowance preserved`; it is tracked as F091 and this tier does not claim to address it.

The pass is structurally a no-op on a program with no top-level guard `TIf` whose branch is a noreturn extern call with literal 136, which keeps the compiler source self-compile fixed point and raw workload CLIF byte-identical. Safe workload CLIF changes only through checked call graphs or hoisted `std/buffer` lengths; safe `literal_search` 16M and safe `json_filter` 100000 preflight totals decrease; safe `expr_interp`/`dir_walk`/`sort_map` remain delta 0, with safe-expr residual deferred as F091.

## Library and platform roots

- `stdlib/lib/std/`: arguments, bytes, directory, environment, input/output,
  paths, stat, and system-call modules.
- `collections/lib/std/`: arrays, buffers, comparison, error and fallible
  wrappers, maps, options, results, sets, and sorting.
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
confined to the FFI boundary.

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
