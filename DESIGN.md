# Talma design

## Direction

Talma is a self-hosting functional programming language. The current surface
uses s-expressions, the current compiler emits native code through Cranelift,
and the current seed is fixed-point checked by `bash tests/check.sh`.

The design restores the useful language and compiler decisions from
`pre-cleanup:DESIGN.md` while keeping the current tree authoritative. The
historical brace-scoped target is deferred. The first-tool surface decision is
in `arcs/surface/SURFACE-DECISION.md`.

## Premise

Build a compiler in small, reviewable increments. Each increment has a named
consumer or prerequisite, a regression test, and a fixed-point check when the
compiler source or seed changes. Performance work follows
`docs/PERFORMANCE_DISCIPLINE.md`; it does not replace correctness or memory
checks.

The current ledger is `TIERS.md`. A parent is named by its `tier/<parent>` tag
at the merge commit. Earlier design records remain at `pre-cleanup` and are not
live inputs.

## Target surface and featureset

The historical target recorded at `pre-cleanup` used brace-scoped syntax. It is
a deferred target, not the current parser surface. The current surface remains
s-expressions.

```talma
fn add((a i64) (b i64)) i64 {
  if (a > b) { a } else { b }
}
```

The historical target featureset included:

- algebraic data types and pattern matching;
- functions, first-class functions, closures, and tail calls;
- let bindings and lexical scope;
- tuples, records, and sum types;
- modules and imports;
- strings, bytes, views, and collections;
- deterministic reference counting and explicit ownership rules;
- native output through Cranelift.

The current tree implements the features listed in `README.md` and
`docs/ARCHITECTURE.md`. The historical target also listed deferred items:

- effect rows, HKTs, GADTs, and typeclasses with associated types;
- currying by default;
- a parser or surface rewrite;
- WASM, direct object emission, a Talma-written assembler, and a second backend.

Each deferred item needs a named tool requirement and a new recorded decision.
The current surface decision keeps s-expressions for the first tools.

### Historical target forms (deferred)

The following forms are restored from `pre-cleanup:DESIGN.md` as a design
record. They are not a description of the current parser.

```text
fun name(params): ReturnType { body }                          function definition
fun name[A: Constraint](params): T where A: ...                with constraints
external fun name(params): ReturnType                          FFI declaration
val name: Type = expr                                          immutable binding
type Alias = Existing                                          type alias
data Name = Variant1(...): Name | Variant2(...): Name          sum type
data Name { field1: T; field2: T }                             product type
typeclass Name[A] { fun method(...): ... }                     typeclass declaration
impl Name[T] { fun method(...) { body } }                      typeclass implementation
import Name.{a, b}                                             selective import
import Name.*                                                  wildcard import
import Name as Alias                                           aliased import

if cond { then } else { else }               if expression
match scrutinee { case Pat => body, ... }    pattern match
val name = expr; expr                        local binding
{ expr1; expr2; expr3 }                      block; last expression is value
(x: T) => body                               lambda
expr.field                                   field access
expr(args)                                   function application
```

The target used `:` for types, `->` for function types, `=>` for lambda and
match arms, `=` for bindings and sum variants, `|` for sum alternatives, and
`&` for constraint intersection. Patterns included wildcards, variant
constructors with positional binders, nested patterns, and tuple patterns.
Visibility was `public`, `internal`, or `private` (default).

The target featureset also recorded strong typing, immutable bindings,
algebraic data types, pattern matching, variance, higher-kinded types, GADT
refinement, typeclasses with associated types, effect rows, currying, and
constraint syntax. It deliberately omitted null, exceptions, unchecked casts,
class-based machinery, value-level union and intersection types, and monad
transformers. These are historical target options; each requires a named tool
requirement and a new decision before implementation.

## Engine commitments

The current engine makes these commitments:

- Deterministic compiler-managed reference counting. Allocation and release are
  visible in the compiler pipeline, and reference-count elision is a compiler
  optimization rather than an unrecorded runtime policy.
- Conservative static in-place reuse under a compile-time gate. The rule is in
  `arcs/prereqs/OWNERSHIP-MODEL.md`; a fire result is a candidate for reuse and
  a non-fire result keeps the existing path. No general reuse performance claim
  is made.
- Stack-safe tail calls when the required call and frame conditions hold.
  Non-tail recursion can use the stack. Deep structural recursion uses the
  worklist contract in `arcs/prereqs/DEEP-STACK.md`.
- Inspectable algebraic data types. Sum and product declarations and pattern
  matching are represented in the elaborated compiler IR.
- Native output. Cranelift code generation produces self-contained binaries
  with no host runtime.

Current measurements use `benchmarks/` and the root `BENCHMARKS.md` summary.

## Core invariants

The current invariants are:

1. The immediate parent is explicit in `TIERS.md` and named by a
   `tier/<parent>` tag.
2. A source or seed change uses the immediate parent for the parent-side
   emission and the new child seed for the child-side emission; the fixed-point
   outputs match the new frozen seed.
3. Output parity is checked before any benchmark timing.
4. Memory safety and non-leakage have their own checks; a timing result does
   not waive them.
5. Public collections are immutable by default; internal transients are allowed
   when they do not escape; exposed mutable types name their mutability.
6. Checked bounds are enforced for slices and arrays. Raw pointers and `extern`
   declarations are confined to the FFI boundary as target intent recorded in
   `docs/WAIST_TRUSTED_BOUNDARY_DESIGN.md`; the current boundary is unenforced,
   no module marker or effect system exists yet, and safe Talma is an audited
   idiom and benchmark contract.
7. A new feature names a tool requirement or a phase prerequisite.
8. A gate or test keeps a positive arm and a fire-on-fault arm.

## Self-hosting protocol

The current gate is:

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
bash tests/check.sh
```

The fixed-point comparison is:

```text
clif_A == clif_B == clif_C == current/frozen.clif
```

A is the parent compiler built from the parent seed and emitting the child
source with child include roots; B is the child compiler built from `clif_A`
and emitting the child source with child include roots; C repeats B. All three
outputs equal `current/frozen.clif`. `tests/parent.py` performs these emissions
and requires that equality.
The comparison is required when the compiler source or `current/frozen.clif`
changes.

The current seed is 1,535,983 bytes with sha256
`e5a6c6c4e672fc1372c804b872551a5e4f1d8f72ab15c19f04cc267015332641`.
The ledger records the parent and outcome. A documentation-only change does not
require a new tier row or tag.

## Bootstrap and build pipeline

The permanent assembler is under `assembler/`. The current pipeline is:

```text
current/frozen.clif
  -> assembler/target/release/talma_compiler
  -> current compiler executable
  -> emitted Cranelift IR and native binaries
```

The compiler entry point is `current/src/compiler.talma`. Its modules are under
`current/lib/cmp/`; `docs/ARCHITECTURE.md` records the module map. The current
libraries are under `stdlib/`, `collections/`, and `platform/`.

The historical Dart bootstrap and reference-project pipeline are retained only
as `pre-cleanup` history. The current build uses the locked assembler toolchain
in `rust-toolchain.toml` and `assembler/Cargo.toml`.

## Core calculus and T1 surface

The core calculus and T1 surface below are a historical design record from
`pre-cleanup:DESIGN.md`. The current compiler contains additional forms and
modules; `current/lib/cmp/` and `docs/ARCHITECTURE.md` are authoritative for the
live implementation. The current ownership, failure-channel, and fixed-point
rules take precedence over the historical runtime notes below.

### Core calculus (T1)

Seven AST nodes are recorded in the historical design. Every later language
feature is described as desugaring into these nodes in that record:

1. **`Let(name, value, body)`** — variable shadowing, no mutation.
2. **`If(cond, then, else)`** — branching, lowers to block-argument merge.
3. **`Call(func, args)`** — non-tail call, Cranelift `call`.
4. **`TailCall(func, args)`** — Cranelift `return_call`. Tail-position detection
   is a tree-walk, not CFG analysis.
5. **`Tuple(...)` / `GetField(tuple, idx)`** — unboxed memory aggregation with
   positional access. In the historical record, tuple construction lowers to a
   `malloc` call followed by per-slot `store.i64`; the program declares
   `(extern "malloc" ((size i64)) ptr)`. This is a historical T1 requirement,
   not a current linking requirement.
6. **`Switch(scrutinee, [(tag, body), ...], default)`** — integer-tag dispatch
   lowering to Cranelift `br_table`, with no fallthrough, string matching, or
   destructuring.
7. **`Builtin(op, args)`** — direct mapping to Cranelift numeric and comparison
   operations.

The historical record keeps `Switch` in the core IR rather than lowering it to
an `If` chain. It records closures, types, named fields, match expressions, and
primitive strings as later additions, not parts of the T1 core.

### T1 surface

The recorded T1 top-level forms and expressions are:

#### Top-level forms and expressions (historical)

The bootstrap grammar recorded at `pre-cleanup:DESIGN.md` is retained for
comparison with the current compiler IR. It is not a second live parser.

```text
(extern <c-name> (<param>...) <ret-type>)        ; libc function import
(extern-data <c-name> <type>)                    ; libc data symbol import
(data <name> <bytes>)                            ; static byte data
(defn <name> (<param>...) <ret-type> <body>)     ; function definition

<param>    ::= ( <ident> <type> )
<type>     ::= i64 | i32 | i8 | ptr | noreturn
<bytes>    ::= "..." (string literal) | [ <int>... ] (raw byte list)

<expr> ::= <integer-literal>
        |  <ident>
        |  (let <ident> <expr> <expr>)
        |  (if <expr> <expr> <expr>)
        |  (switch <expr> ((<int> <expr>)...) <expr>)
        |  (tuple <expr>...)
        |  (get-field <expr> <int>)
        |  (addr-of <data-name>)
        |  (<builtin> <expr>...)
        |  (<fn-name> <expr>...)
```

The recorded builtin groups were integer arithmetic (`iadd`, `isub`, `imul`,
`idiv`, `irem`, `ineg`), bitwise operations (`iand`, `ior`, `ixor`, `ishl`,
`ishr`, `iushr`), signed comparisons (`icmp-eq`, `icmp-ne`, `icmp-lt`,
`icmp-le`, `icmp-gt`, `icmp-ge`), and memory operations (`load-i8`,
`load-i32`, `load-i64`, `load-ptr`, `store-i8`, `store-i32`, `store-i64`,
`store-ptr`). Tail-position calls lowered to Cranelift `return_call`; external
calls used the platform calling convention. Static bytes were declared with
`data` and addressed with `addr-of`. String literals supported `\\n`, `\\0`,
`\\\\`, and `\\\"`; arbitrary bytes used the bracket form.

The historical runtime dependency table names `malloc`, `memcpy`, `memcmp`,
`read`, `write`, `open`, `close`, `exit`, `fputs`, `fprintf`, `stdout`, and
`stderr`. The current compiler has its own runtime and ownership rules in
`current/lib/cmp/`; this table is historical evidence, not a current linking
requirement.

`noreturn` is legal only as a return type on a function that must not return.
The historical elaborator recognizes the builtins above and treats any other
special form or name as a function call.

### Tail calls

The historical elaborator detects tail position in a function body, in the
`then` or `else` branch of an `if`, in the body of a `let`, and in a `switch`
arm or default when the enclosing result is in tail position. Tail calls lower
to Cranelift `return_call` with `CallConv::Tail`; non-tail calls lower to
`call`. Internal functions use `CallConv::Tail`, while external functions and
`main` use `CallConv::SystemV`. Cross-convention tail calls are not legal in
that record.

### Strings and byte data

Static bytes are declared with `(data <name> ...)` and addressed with
`(addr-of <name>)`. The historical string literal escapes are `\n`, `\0`,
`\\`, and `\"`; arbitrary bytes use the bracket form. The current strings
model and its validation rules are in `arcs/strings/`.

### Runtime dependencies and parser strategy

The historical T1 runtime table links libc and names `malloc`, `memcpy`,
`memcmp`, `read`, `write`, `open`, `close`, `exit`, `fputs`, `fprintf`,
`stdout`, and `stderr`. Its parser is a hand-rolled recursive-descent parser
for s-expressions, with decimal and hexadecimal integers, string literals,
byte-list brackets, identifiers, and `;` line comments. The current compiler
and runtime are described in `docs/ARCHITECTURE.md` and `arcs/strings/`.

### Size budget

The historical T1 estimate is 1500–2500 lines of compiler source with a hard
ceiling of 3000 lines. That estimate is a design constraint from
`pre-cleanup:DESIGN.md`, not a current source-size measurement.

## Rust assembler and Cranelift

The assembler is maintained in `assembler/`. Build and check it with:

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
bash assembler/check-step.sh
```

Cranelift is the current backend. The pinned toolchain is recorded in
`rust-toolchain.toml`. A later Cranelift upgrade requires a new toolchain
decision, a fixed-point check, and the behavioral suites. No upgrade is
scheduled by this documentation restoration.

The historical object-emission and Talma-written-assembler options remain at
`pre-cleanup:DESIGN.md`; they are unscheduled options, not current components.

Cranelift uses block parameters for SSA merges and supports `return_call` for
internal tail calls. The `.clif` text is target-independent; the assembler
selects the target ISA. Execution still requires a matching host or an
explicit cross-runner. The current platform gate is
`bash platform/check-platform.sh`; it does not infer execution coverage from
IR generation alone.

## Current layout

- `current/src/compiler.talma` and `current/lib/cmp/`: compiler source.
- `current/frozen.clif`: current seed.
- `assembler/`: Cranelift assembler and checks.
- `stdlib/`, `collections/`, `platform/`: live library roots.
- `tests/`: consolidated behavioral fixtures and gate runner.
- `benchmarks/`: workload and compiler benchmark sources and runners.
- `arcs/`: current design decisions and strings model corpus.
- `docs/`: design, measurement, findings, and provenance records.

## Open items

- Deep structural recursion: use `arcs/prereqs/DEEP-STACK.md`.
- Trusted/raw boundary, effect/capability contract, and waist typed IR: use
  `docs/WAIST_TRUSTED_BOUNDARY_DESIGN.md`; implementation waits on the explicit
  human bootstrap decision and the goal's pre-extension readiness condition.
- Owned storage and drop tracking: use `arcs/prereqs/OWNED-STORAGE.md`.
- Collection failures: use `arcs/prereqs/FAILURE-CHANNEL.md`.
- String views and slices: use `arcs/prereqs/VIEW-SEMANTICS.md`.
- Numeric and comparator boundaries: use `arcs/prereqs/NUMERIC-COMPARATOR.md`.
- Surface choice: s-expressions are retained for the first tools.
- Deferred general-purpose features: each needs a named tool requirement and a
  new decision.
- External tools: `tadu`, `tafind`, `tajq`, and `tagrep` remain in separate
  repositories and start only after the performance milestone and a recorded
  toolchain contract.
