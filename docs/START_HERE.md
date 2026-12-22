# Start here

Talma is a small, self-hosting functional programming language. It combines
deterministic compiler-managed reference counting, stack-safe tail calls,
inspectable algebraic data types, and direct native code generation through
Cranelift into self-contained binaries with no runtime.

Memory management uses compile-time reference-count elision and conservative
static in-place reuse under a compile-time gate; the reuse contract is in
`arcs/prereqs/OWNERSHIP-MODEL.md` §5 and measured fire/non-fire results are in
`tiers/talma_r8/RESULTS.md`. No general reuse or performance claim is made.

The current plan is to build a family of command-line data tools (`bdu`, `bfd`,
`bjq`, `bgrep`) as the first practical target for library and performance work.
That tool family is the current practical target, not a definition of the
language.

## Read in this order

1. `docs/ARCHITECTURE.md`: current compiler source, compiler module DAG,
   library roots, and tier rotation.
2. `docs/TOOL_LANGUAGE_PLAN.md`: identity, phase order, scope decisions, and
   the direction of the project.
3. `docs/TIERS.md`: how `current/`, `tiers/`, `arcs/`, and `archive/` map to
   the tier ladder and what is current or archived.
4. `docs/PERFORMANCE_DISCIPLINE.md`: measurement rules, instruments, gates,
   and findings practice.
5. `docs/FINDINGS.md`: the tracked findings register.
6. `docs/PROVENANCE.md`: what this public snapshot contains and the scope of
   its sanitization.

The full document map is in `docs/INDEX.md`.

## What works today

- The compiler is self-hosting and fixed-point checked.
- Runtime strings and bytes, modules and the small standard library,
  collections and error paths, and the Linux/glibc platform layer are closed
  arcs.
- The compiler is split into an 18-module DAG with a root-only `main`; the
  loader is checked by the discriminating self-host fixed point. The current
  source is `current/src/compiler.talma`, with modules under
  `current/lib/cmp/`.
- The live library roots are `stdlib/lib/std/`, `collections/lib/std/`, and
  `platform/lib/`; benchmark sources and records live under `benchmarks/`,
  including `benchmarks/strings/` and `benchmarks/compiler/`.
- The current tier `talma_k1` rotates baseline `talma_h3` to `tiers/talma_h3/`
  and copies the `tiers/talma_h3/` compiler source and seed byte-identically
  (copy identity 20/20, seed delta 0); it opens `arcs/closure/ARC-PROPOSAL.md`,
  adds findings-register row `F077` (`closure:1`), retires the non-shipped CHAMP
  collision prototype findings with the shipped fail-closed `exit 136` guard,
  and closes the compiler-buffer findings by the recorded measured bound
  (151192 KiB peak RSS, 114703032 requested bytes, `bufGrow` and `listGrow`
  geometric growth). The retained `tiers/talma_h3/` tier holds the
  compiler-performance baseline at `benchmarks/compiler/RESULTS.md` with
  protocol `benchmarks/compiler/README.md`.
- The current frozen seed is `current/frozen.clif` (1,232,448 bytes, sha256
  `85ee4933482fa421602a4fe191dacf1e04ab7588e092c37f6dde64c05c4e49e4`).
- Current correctness gate: `bash current/check-step.sh`.
- Current static documentation, findings, and root-hygiene check:
  `bash current/check-docs.sh`.
- Current development focus: the closure arc `arcs/closure/ARC-PROPOSAL.md`
  (`talma_k1` through `talma_k5`) alongside phase 1 item 5, tool libraries
  only as needed by a named tool, followed by item 6 performance primitives
  when measured, and the phase-2 tool order `bdu`, `bfd`, `bjq`, `bgrep`.
- No performance claim is made; measured results and their conditions live in
  the tier and benchmark records.

## Build and run

Prerequisites: Rust 1.99.1 with `cargo` (`rust-toolchain.toml`) and `cc`.

```sh
cargo build --release --locked --manifest-path assembler/Cargo.toml
( ulimit -v 4000000; assembler/target/release/talma_assembler current/frozen.clif M8.o )
cc -o M8 M8.o
```

Then compile a root source file:

```sh
( ulimit -v 4000000; ./M8 path/to/root.talma > root.clif )
```

Run the correctness gate:

```sh
bash current/check-step.sh
```

The current gate finishes with `all checks passed (.clif size: 1232448 bytes)`.
The static check is `bash current/check-docs.sh`.

## Repository map

- `current/` holds the current tier: `current/src/compiler.talma`,
  `current/lib/cmp/`, `current/frozen.clif`, `current/check-step.sh`,
  `current/check-docs.sh`, `current/PROPOSAL.md`, `current/FREEZE_READINESS.md`,
  and `current/test/`.
- `tiers/` holds the 55 previous retained tiers, including `tiers/talma_h2/`
  and `tiers/talma_h3/`; `docs/TIERS.md` explains the prefixes and the current
  gate. Retired tiers are under `archive/tiers/`.
- Live library and benchmark roots are `stdlib/lib/std/`, `collections/lib/std/`,
  `platform/lib/`, and `benchmarks/`.
- Arc records and decision workspaces are under `arcs/`: `arcs/compiler/`,
  `arcs/prereqs/`, `arcs/strings/`, `arcs/surface/`, and `arcs/closure/` with
  `arcs/closure/ARC-PROPOSAL.md`.
- Supporting paths are `assembler/`, `docs/`, `tools/`, `.github/`, `archive/`,
  and the root files.
- Historical material is under `archive/` and `docs/history/`; see
  `archive/README.md` for the path mapping.
