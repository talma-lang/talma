# Talma tool-language plan

## Status and authority

This plan is the direction for the compiler, libraries, workloads, and
benchmark protocol. `docs/PERFORMANCE_DISCIPLINE.md` is authoritative for
measurement rules. `docs/PERFORMANCE_MILESTONE.md` records the current
pre-application performance target and its preserved measurements.

Performance work comes before downstream applications. The planned external
command-line data tools are `tadu`, `tafind`, `tajq`, and `tagrep`, in that order.
They live in separate repositories and start only after the pre-application
performance milestone or an explicit recorded decision. This repository keeps
the compiler, libraries, workloads, and benchmark protocol.

The named-tool-need rule applies to every feature: a feature enters the plan
with a named tool requirement or as a prerequisite for a phase-1 item. Resuming
parked features requires a new decision naming the tool and the requirement.
The first tools keep s-expressions; no parser or surface rewrite is scheduled.

## Identity

Talma is a small, self-hosting functional programming language. It combines
deterministic compiler-managed reference counting, stack-safe tail calls,
inspectable algebraic data types, and direct native code generation through
Cranelift into self-contained binaries with no runtime.

The current practical focus is compiler and library performance. The
downstream command-line data tools remain the planned first external consumers,
but they live in separate repositories and do not begin until the performance
milestone and toolchain contract are recorded.

The properties that define the language are:

- Deterministic memory without a garbage collector. Memory is managed by
  compiler-inserted reference counting, with compile-time reference-count
  elision and conservative static in-place reuse under a compile-time gate.
  The reuse contract is in `arcs/prereqs/OWNERSHIP-MODEL.md` §5. Historical
  fire/non-fire results are at `pre-cleanup:tiers/talma_r8/RESULTS.md`; no
  general reuse or performance claim is made.
- Stack-safe tail calls. Tail calls compile to loops or tail calls. Non-tail
  recursion can still use the stack; deep structural recursion needs an
  explicit worklist or a recorded compiler decision.
- Inspectable algebraic data types. Sum and product types and pattern matching
  are visible in declarations and diagnostics.
- Native output. Cranelift code generation produces self-contained binaries
  with no host runtime.

Talma is not shaped around another project or tool. When a design question has
two defensible answers and neither a tool requirement nor an invariant settles
it, the decision records the tool workload that decides it.

## Phase order

Phase 1 produces the prerequisites for the named tools. An item can move
earlier when a named tool needs it, and its proposal must record that reason.
The current order is:

1. **Runtime strings and bytes.** Length-prefixed immutable strings, slices or
   byte views, checked indexing, and UTF-8 scalar validation are in the
   strings model under `arcs/strings/`. Grapheme behavior remains an open
   decision; it is not silently inferred from scalar iteration.
2. **Modules and a small standard library.** Standard input/output,
   arguments, environment, file read/write, paths, directory traversal, stat,
   and a build driver that compiles, assembles, and links a program. The live
   roots are `stdlib/lib/std/`, `collections/lib/std/`, and `platform/lib/`.
3. **Collections and error paths.** Arrays, byte buffers, maps, sets, sorting,
   and `Result`/`Option` error paths for fallible file access and parsing.
   The structure and failure contracts are in `arcs/prereqs/`.
4. **Surface decision.** Keep s-expressions for `tadu`, `tafind`, `tajq`, and
   `tagrep`; no parser or surface rewrite is scheduled. The decision and its
   falsifiers are in `arcs/surface/SURFACE-DECISION.md`.

Phase 2 remains ordered `tadu`, `tafind`, `tajq`, `tagrep`. General-purpose ML
features outside the named need, including GADTs, typeclasses, typed effects,
and refinement types, remain deferred. The current backend is Cranelift with
the pinned assembler toolchain. Detailed current decisions are in `arcs/` and
source bytes remain under `current/`, `stdlib/`, `collections/`, and
`platform/`.

### Prerequisites before item 5

The live prerequisite rule documents are in `arcs/prereqs/`. The full historical
proposal and closure records are at `pre-cleanup:arcs/prereqs/ARC-PROPOSAL.md`
and `pre-cleanup:arcs/prereqs/ARC-CLOSURE.md`.

- Structure and mutability policy: public collections are immutable by default;
  internal transients that never escape are allowed; exposed mutable types name
  their mutability explicitly. See `arcs/prereqs/POLICY.md`.
- Structure registry: each row records the role, name contract, algorithm
  verdict, evidence, and replacement trigger. See
  `arcs/prereqs/STRUCTURE-REGISTRY.md`.
- Map and set alternatives: AVL remains the pinned baseline; B-tree and CHAMP
  prototype results and their replacement triggers are in
  `arcs/prereqs/MAP-SET-VERDICT.md`.
- Owned and drop-tracked element storage: the alias, move, borrow, drop,
  transient-builder, and pinned `Array`/`Buffer` migration contracts are in
  `arcs/prereqs/OWNED-STORAGE.md`.
- Collection failure channel: trapping accessors retain their recorded exit
  behavior; missing keys and membership use `Option`/`Result`; the fallible
  wrapper precondition order is in `arcs/prereqs/FAILURE-CHANNEL.md`.
- StringView and slice semantics: borrowed lifetime, alias, checked bounds,
  copy-versus-view, and representation rules are in
  `arcs/prereqs/VIEW-SEMANTICS.md`.
- Numeric and comparator model: signed `i64` boundary conventions and the
  total-order contracts over integers, bytes, and strings are in
  `arcs/prereqs/NUMERIC-COMPARATOR.md`. Floats remain deferred until a named
  tool needs them.
- Deep-stack safety: explicit heap worklist or flat walker with explicit
  release, plus the recorded recursion bound and guard, are in
  `arcs/prereqs/DEEP-STACK.md`.
- Single-sourced ownership model: public persistent values, private
  transients, single-owner raw backing release, borrowed `StringView` owner
  references, error-path ADTs, and conservative reuse gates are in
  `arcs/prereqs/OWNERSHIP-MODEL.md`.
- Compiler as a customer: the compiler consumes the same ownership and drop
  rules for its records, helpers, prelude injections, drop synthesis, and reuse
  paths. The current module graph is in `docs/ARCHITECTURE.md`.

Item 5 starts only after these prerequisites have a named consumer, the
pre-application performance milestone is recorded, and the named-tool-need
rule is satisfied.

5. **Tool libraries as needed.** Floats and numeric parsing/formatting, a
   JSON parser and serializer, and regex or glob libraries enter only when a
   named consumer needs each one. Item 5 also requires the recorded
   pre-application performance milestone and the named-tool-need decision.
6. **Performance primitives only when needed.** Candidates include T24 unroll
   depth, `memchr` or SIMD primitives, and threads. Each enters only with a
   named workload or tool need and a recorded measurement showing the need.

## Cross-cutting arcs and maintenance

These arcs are separate from the phase-1 feature order.

- OS and platform abstraction: the stdlib owns host constants and errno;
  `std/stat` and `std/dir` record measured layouts and fail closed on an ABI
  mismatch. Portable modules stay above the platform boundary. The current
  target roots are `platform/lib/targets/linux-glibc-x86_64/` and
  `platform/lib/targets/linux-glibc-aarch64/`; the platform gate is
  `bash platform/check-platform.sh`. Target selection is explicit in the
  compiler, assembler, and build driver; higher-level modules do not carry
  platform conditionals.
- Compiler modularization: the current compiler entry point is
  `current/src/compiler.talma`, with 18 modules under `current/lib/cmp/`.
  `docs/ARCHITECTURE.md` records every direct dependency. The historical
  compiler proposal and closure records remain at
  `pre-cleanup:arcs/compiler/ARC-PROPOSAL.md` and
  `pre-cleanup:arcs/compiler/ARC-CLOSURE.md`; they are not current gate inputs.
- Backend and assembler maintenance: `assembler/` contains the Cranelift
  assembler. `rust-toolchain.toml` pins Rust 1.99.1, and
  `assembler/Cargo.toml` pins the Cranelift 0.138.2 modules and
  `target-lexicon` 0.13. Builds use `assembler/check-step.sh`. A later
  Cranelift or toolchain upgrade requires a new toolchain decision, a CLIF
  drift check, a fixed-point check, and the behavioral suites; no upgrade is
  scheduled.

## Scope decisions

- Checked bounds are in scope. Slices and arrays are bounds-checked; safe
  operations cannot read or write out of bounds. Raw pointers and `extern`
  declarations are confined to the FFI boundary as target intent recorded in
  `docs/WAIST_TRUSTED_BOUNDARY_DESIGN.md`; the current boundary is unenforced
  and safe Talma is an audited idiom and benchmark contract. The design record
  fixes the module marker, trusted set, public-signature rule, and staged
  bootstrap plan.
- The effect/capability design in `docs/WAIST_TRUSTED_BOUNDARY_DESIGN.md` uses a
  closed atom set (`raw`/`ffi`, `io`, `alloc`, `block`, `pure`, `trap`,
  `read`, `write`), static capability witnesses, a canonical closed row
  algebra, module summaries, and core-IR effect labels, with the two open
  forks for higher-order effect polymorphism and handlers/user-defined effects.
  The waist typed IR contract and the one-time second validation backend role
  are part of the same record. No implementation is authorized yet.
- Typed effects, refinement types, HKTs, GADTs, and typeclasses remain deferred
  unless a named tool requirement and a new decision bring them back. The
  trusted-boundary, effect/capability, and waist design record exists; its
  implementation waits on the explicit human bootstrap/self-hosting decision
  and the goal's pre-extension readiness condition.
- Unicode strings use UTF-8 scalar validation and iteration. Grapheme
  behavior remains deferred; the strings model corpus is in `arcs/strings/`.
- WASM, direct object emission, a Talma-written assembler, and a second backend
  are unscheduled options. Each needs a named toolchain or backend requirement.
- No general-purpose feature enters the plan without a named tool requirement
  or a phase-1 prerequisite.

## Working principles and regression tests

Correctness, performance, memory safety, and non-leakage are separate
obligations. Passing one instrument does not discharge the others.

- Every behavior change lands with a regression test in `tests/` or the
  appropriate existing suite. The test must fail on the previous compiler or
  source state and pass after the change.
- Every new gate or test keeps a positive arm and a fire-on-fault arm. A fault
  arm that accepts the induced fault must be fixed.
- Cover boundaries and failure modes: empty, minimum, maximum, malformed,
  overflow, out-of-bounds, leak, use-after-free, and poison where applicable.
- Correctness tests do not replace memory or performance evidence. Ownership
  and RC changes use the interposer, poison, dec-below-zero, or Valgrind as
  appropriate. Performance claims follow `docs/PERFORMANCE_DISCIPLINE.md`.
- Do not delete, skip, weaken, or loosen an existing behavioral or fault arm.
- Boundary and effect checks are compiler checks, not source grep or regex
  audits. Every forbidden raw form needs a compile-fail arm, the marker a
  positive arm, and the check a fire-on-fault arm. A claim that the boundary
  is enforced needs those arms plus the staged human bootstrap decision; until
  then every safe-profile claim states safe Talma is an audited subset and safe
  Rust is compiler-enforced.
- Run `bash tests/check.sh`, the affected benchmark checks, and the relevant
  platform checks before claiming readiness. Report the commands and observed
  outputs.

### Documentation rules

The root `README.md` is the front door. `BENCHMARKS.md` holds the current
compiler and workload summary. The root README and benchmark summary are
updated when the current gate, build commands, or headline records change.
Every documentation claim matches the code, gate, or recorded measurement it
names.

Open and carried findings live in `docs/FINDINGS.md`. The document map is in
`docs/INDEX.md`, and history pointers are in `docs/PROVENANCE.md`. Historical
records remain at `pre-cleanup`; they are not live gate inputs.

## Phase 2 competitor

Phase 2 defines the downstream `tadu` tool family. The applications live in
separate repositories and own their source, tests, CI, releases, and benchmark
records. They start only after the pre-application performance milestone and a
recorded Talma toolchain or bootstrap contract. This repository keeps the
benchmark workloads, peers, and protocol that support those comparisons.

The phase-2 order is `tadu`, `tafind`, `tajq`, `tagrep`:

1. `tadu`: directory traversal, stat, sizes, sorting, and output.
2. `tafind`: the next named tool in the recorded order.
3. `tajq`: optional later work under the named-tool-need rule.
4. `tagrep`: last in the recorded order.

A phase-2 comparison records workloads, command lines, input corpora, peer
version and flags, machine, N, output equality, wall time, peak RSS, and binary
size. The benchmark result is the falsifier. A result that misses the recorded
comparison names the missing feature and returns it to the phase order.

## Performance milestone and deferred consumers

### Pre-application performance milestone

`docs/PERFORMANCE_MILESTONE.md` defines the targets, protocol, instrument
limits, and falsifiers. `BENCHMARKS.md` holds the preserved k39 measurements.
The current outcome labels are:

| target | outcome | preserved result |
|---|---|---|
| T-W1 | not met | `literal_search` trails C-O2 and Rust |
| T-W2 | beat both | `dir_walk` beats C-O2 and Rust |
| T-W3 | semi-met | `json_filter` trails Rust |
| T-W4 | beat both | `expr_interp` beats C-O2 and Rust |
| T-W5 | semi-met | `sort_map` trails Rust |

No target is marked met. There is no wall-time threshold or CI timing
assertion, and no waiver is recorded. The compiler-performance gate uses the
deterministic Callgrind `Ir` engine gate and records wall medians and own-source
cost as described in `docs/PERFORMANCE_DISCIPLINE.md`.

### Downstream applications

The downstream command-line tools and later applications live in separate
repositories. They consume a pinned Talma toolchain or commit. The exact
external toolchain contract is recorded in `docs/TADU-TOOLCHAIN-CONTRACT.md`
before the relevant work starts. No application source is added to this
repository before the performance milestone and that contract are recorded.

### Self-hosted developer tooling

The Python checkers and benchmark runners in `tests/`, `tools/`, and
`benchmarks/` are candidates for a later Talma rewrite. That rewrite is
deferred and is not scheduled. Its prerequisites are a named consumer, the
required text, digest, JSON, process, clock, resource-limit, and RSS support,
and a parent-seed build path that keeps the host implementation authoritative
until a deliberate switch.

## Keep and retire

Keep:

- Self-hosting and the fixed-point gate.
- The immediate-parent ledger and `tier/<parent>` tags.
- Runtime instruments: poison traps, dec-below-zero traps, the malloc/free
  interposer, and header guards.
- Static reuse, tail calls, and the recorded data layouts where they help.
- The current benchmark workloads and their C and Rust peers.

Retire:

- Working-tree copies of earlier design records and archive directories.
- The unneeded general-purpose target items: effect rows, HKTs, GADTs,
  typeclasses with associated types, currying by default, and the full
  brace-scoped surface as an unconditional destination.

## Measurement

`docs/PERFORMANCE_DISCIPLINE.md` is required for every compiler or runtime
change. A proposal records the asymptotic analysis and the measurements that
the change requires, or states why no measurement applies. The required
record includes:

- the immediate parent named by `TIERS.md` and materialized through its
  `tier/<parent>` tag;
- the child and parent seeds, compiler sources, peer versions, flags, host,
  caps, warm-up, N, every trial, and population variance;
- byte-identical output on the fixed probe and all five workloads at all
  three sizes before timing;
- the deterministic Callgrind `Ir` engine gate on controlled-input
  self-compile and the six fixed scaling fixtures when source or seed changes,
  at one normalized compiler pathname with `delta * 1000 <= parent` (+0.10%
  allowance) per row and no waiver;
- recorded wall medians, own-source self-compile time, compiler `.text`,
  source bytes, CLIF bytes, and peak RSS as cost, with no absolute rejection
  for added compiler code;
- instrument limits and a falsifier that names the observation which would
  refute the claim.

Use one warm-up and N=9 for the workload and compiler protocols unless a
separate approved protocol records a different N. Apply the recorded memory
and CPU caps. A source-and-seed identical change records that identity and
runs no benchmark. There is no timing threshold, CI timing assertion, or
waiver. `docs/PERFORMANCE_MILESTONE.md` and `BENCHMARKS.md` contain the
preserved target definitions and k39 record.

## Open items

- Unicode scalar and grapheme behavior: UTF-8 scalar validation and iteration
  are present in the strings model; graphemes remain deferred.
- Surface choice: s-expressions are retained for the first tools. No parser or
  surface rewrite is scheduled.
- WASM timing and backend portfolio: Cranelift is the current backend. Direct
  emission, a Talma-written assembler, and a WASM backend are unscheduled.
- OS and platform scope: 64-bit Linux/glibc x86-64 and aarch64 have target
  roots under `platform/lib/targets/` and are checked by the platform gate.
- Compiler modularization: the current module graph is in
  `docs/ARCHITECTURE.md`; full historical closure records remain at
  `pre-cleanup:arcs/compiler/ARC-CLOSURE.md`.
- Resuming parked features: P2, GADTs, HKTs, typeclasses, typed effects, and
  refinement types need a named tool requirement and a new decision.
- Trusted/raw boundary, effect/capability contract, waist typed IR, second
  validation backend, recognizer removal, and float/SIMD inputs:
  `docs/WAIST_TRUSTED_BOUNDARY_DESIGN.md` records the current-state design;
  implementation tiers wait on the explicit human bootstrap/self-hosting
  decision and the goal's pre-extension readiness condition. No boundary,
  effect, waist, or float/SIMD support is implemented or enforced.
- Deep structural recursion: the worklist and bounded-recursion contracts are
  in `arcs/prereqs/DEEP-STACK.md`.
- Pre-application performance and the external contract: use
  `docs/PERFORMANCE_MILESTONE.md`, `BENCHMARKS.md`, and
  `docs/PERFORMANCE_DISCIPLINE.md`. The external toolchain contract is recorded
  in `docs/TADU-TOOLCHAIN-CONTRACT.md`.
- Self-hosted developer tooling: no rewrite is scheduled; the prerequisites
  are listed above.
- License evolution: `AGPL-3.0-only` is the current license. A replacement
  requires a mature, reviewable text and a recorded decision.
- Host measurement tooling: the Python runners remain authoritative. A
  replacement must preserve output equality, resource caps, timeouts, host
  metadata, and the allocation interposer.
