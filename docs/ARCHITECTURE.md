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

The root plus the 18 modules form the source map below. Dependencies are the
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
| `cmp/loader` | `current/lib/cmp/loader.talma` | `cmp/base`, `cmp/bytes`, `cmp/types`, `cmp/diag`, `cmp/lexer`, `cmp/parser`, `cmp/names` | source loading and module handling |
| `compiler` (root) | `current/src/compiler.talma` | `cmp/base`, `cmp/types`, `cmp/unroll`, `cmp/emit`, `cmp/data`, `cmp/prelude`, `cmp/mono`, `cmp/typecheck`, `cmp/elab`, `cmp/rc`, `cmp/loader` | driver and pipeline |

The entry point owns the pipeline that expands and monomorphizes forms, lowers
strings, injects reference-count and runtime preludes, elaborates and
type-checks the program, and emits Cranelift IR. The historical module
manifest and closure DAG are at `pre-cleanup:tiers/talma_x1/test/module_manifest.tsv`
and `pre-cleanup:arcs/compiler/ARC-CLOSURE.md`; the table above is derived from
the current files instead of copying the historical ranks.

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
